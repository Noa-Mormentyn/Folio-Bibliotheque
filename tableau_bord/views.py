from datetime import timedelta
from django.contrib.auth.decorators import permission_required
from django.db.models import Q
from django.shortcuts import render,redirect
from django.utils import timezone
from django.contrib.auth.models import User
from catalogue.models import Livre,Auteur
from tableau_bord.models import Emprunt
from django.db.models import Count
from django.http import Http404
from django.db.models.functions import TruncMonth
from .form import EmpruntForm

from django.shortcuts import render
from django.utils import timezone

from catalogue.models import Livre, Auteur


@permission_required("auth.view_user")
def accueil(request):
    maintenant = timezone.now()
    debut_mois = maintenant.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    il_y_a_30_jours = maintenant - timedelta(days=30)

    nouveaux_30j = User.objects.filter(date_joined__gte=il_y_a_30_jours).count()

    cartes = [
        {
            "libelle": "Total membres",
            "valeur": User.objects.count(),
            "sous_titre": f"{nouveaux_30j} nouveaux",
            "icone": "bi-people",
            "couleur": "primary",
        },
        {
            "libelle": "Ce mois",
            "valeur": User.objects.filter(date_joined__gte=debut_mois).count(),
            "icone": "bi-activity",
            "couleur": "success",
        },
        {
            "libelle": "Nouveaux (30j)",
            "valeur": nouveaux_30j,
            "icone": "bi-graph-up-arrow",
            "couleur": "info",
        },
        {
            "libelle": "Livres",
            "valeur": Livre.objects.count(),
            "icone": "bi-book",
            "couleur": "warning",
        },
    ]

    q = request.GET.get("q", "").strip()
    membres = User.objects.order_by("-date_joined")
    if q:
        membres = membres.filter(
            Q(username__icontains=q)
            | Q(email__icontains=q)
            | Q(first_name__icontains=q)
            | Q(last_name__icontains=q)
        )

    return render(request, "dashboard/accueil.html", {
        "cartes": cartes,
        "membres": membres,
        "q": q,
    })

def creer_emprunt(request):
    if request.method == "POST":
            form = EmpruntForm(request.POST)
            if form.is_valid():
                form.save()
                return redirect("tableau_bord:accueil")
    else:
        form = EmpruntForm()
    return render(request, "dashboard/form.html", {"form": form})

from datetime import timedelta

MOIS = ["Jan", "Fév", "Mar", "Avr", "Mai", "Juin",
        "Juil", "Août", "Sep", "Oct", "Nov", "Déc"]


def valeurs_par_mois(queryset, champ, annee):
    """Renvoie 12 valeurs (une par mois) avec 0 pour les mois sans donnée."""
    par_mois = {
        m["mois"].month: m["total"]
        for m in queryset.filter(**{f"{champ}__year": annee})
        .order_by()  # évite que le tri par défaut du modèle fausse le GROUP BY
        .annotate(mois=TruncMonth(champ))
        .values("mois")
        .annotate(total=Count("id"))
    }
    return [par_mois.get(n, 0) for n in range(1, 13)]


def _stats_livres(annee):
    return {
        "titre": "Statistiques des livres",
        "lien_liste": "catalogue:liste_livre",
        "cartes": [
            {"libelle": "Livres au total", "valeur": Livre.objects.count(),
             "icone": "bi-book", "couleur": "primary"},
            {"libelle": "Disponibles", "valeur": Livre.objects.filter(disponible=True).count(),
             "icone": "bi-bookmark-check", "couleur": "success"},
            {"libelle": "Empruntés", "valeur": Emprunt.objects.filter(date_retour=None).count(),
             "icone": "bi-arrow-left-right", "couleur": "warning"},
            {"libelle": f"Ajoutés en {annee}",
             "valeur": Livre.objects.filter(created_at__year=annee).count(),
             "icone": "bi-plus-circle", "couleur": "info"},
        ],
        "graphiques": [
            {"id": "g-ajouts", "type": "bar", "titre": "Livres ajoutés par mois",
             "labels": MOIS, "valeurs": valeurs_par_mois(Livre.objects, "created_at", annee)},
            {"id": "g-dispo", "type": "doughnut", "titre": "Disponibilité",
             "labels": ["Disponibles", "Empruntés"],
             "valeurs": [Livre.objects.filter(disponible=True).count(),
                         Livre.objects.filter(disponible=False).count()]},
        ],
    }


def _stats_auteurs(annee):
    top = Auteur.objects.annotate(nb=Count("livres")).order_by("-nb")[:5]
    return {
        "titre": "Statistiques des auteurs",
        "lien_liste": "catalogue:liste_auteur",
        "cartes": [
            {"libelle": "Auteurs au total", "valeur": Auteur.objects.count(),
             "icone": "bi-person-lines-fill", "couleur": "primary"},
            {"libelle": "Avec des livres",
             "valeur": Auteur.objects.filter(livres__isnull=False).distinct().count(),
             "icone": "bi-book-half", "couleur": "success"},
            {"libelle": "Sans livre",
             "valeur": Auteur.objects.filter(livres__isnull=True).count(),
             "icone": "bi-dash-circle", "couleur": "warning"},
            {"libelle": f"Ajoutés en {annee}",
             "valeur": Auteur.objects.filter(created_at__year=annee).count(),
             "icone": "bi-plus-circle", "couleur": "info"},
        ],
        "graphiques": [
            {"id": "g-ajouts", "type": "bar", "titre": "Auteurs ajoutés par mois",
             "labels": MOIS, "valeurs": valeurs_par_mois(Auteur.objects, "created_at", annee)},
            {"id": "g-top", "type": "bar", "horizontal": True,
             "titre": "Top 5 : nombre de livres",
             "labels": [a.nom for a in top], "valeurs": [a.nb for a in top]},
        ],
    }


def _stats_utilisateurs(annee):
    maintenant = timezone.now()
    il_y_a_30j = maintenant - timedelta(days=30)
    return {
        "titre": "Statistiques des utilisateurs",
        "lien_liste": "tableau_bord:accueil",
        "cartes": [
            {"libelle": "Inscrits", "valeur": User.objects.count(),
             "icone": "bi-people", "couleur": "primary"},
            {"libelle": "Nouveaux (30j)",
             "valeur": User.objects.filter(date_joined__gte=il_y_a_30j).count(),
             "icone": "bi-graph-up-arrow", "couleur": "success"},
            {"libelle": "Connectés (30j)",
             "valeur": User.objects.filter(last_login__gte=il_y_a_30j).count(),
             "icone": "bi-activity", "couleur": "info"},
            {"libelle": "Personnel",
             "valeur": User.objects.filter(is_staff=True).count(),
             "icone": "bi-person-gear", "couleur": "warning"},
        ],
        "graphiques": [
            {"id": "g-inscriptions", "type": "line", "titre": f"Inscriptions en {annee}",
             "labels": MOIS, "valeurs": valeurs_par_mois(User.objects, "date_joined", annee)},
            {"id": "g-roles", "type": "doughnut", "titre": "Répartition des rôles",
             "labels": ["Adhérents", "Personnel", "Administrateurs"],
             "valeurs": [
                 User.objects.filter(is_staff=False, is_superuser=False).count(),
                 User.objects.filter(is_staff=True, is_superuser=False).count(),
                 User.objects.filter(is_superuser=True).count(),
             ]},
        ],
    }


STATS = {
    "livres": _stats_livres,
    "auteurs": _stats_auteurs,
    "utilisateurs": _stats_utilisateurs,
}


def statistiques(request, section):
    if section not in STATS:
        raise Http404("Section inconnue")
    try:
        annee = int(request.GET.get("annee", timezone.now().year))
    except ValueError:
        annee = timezone.now().year
    contexte = STATS[section](annee)
    contexte.update({"annee": annee, "section": section})
    return render(request, "dashboard/statistiques.html", contexte)
