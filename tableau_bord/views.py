from datetime import timedelta
from django.contrib.auth.decorators import permission_required
from django.db.models import Q
from django.shortcuts import render
from django.utils import timezone
from django.contrib.auth.models import User
from catalogue.models import Livre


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

def stats_livres(request):
    annee = int(request.GET.get("annee", timezone.now().year))
    par_mois = (
        Livre.objects.filter(created_at__year=annee)
        .annotate(mois=TruncMonth("created_at"))
        .values("mois")
        .annotate(total=Count("id"))
        .order_by("mois")
    )
    donnees = {
        "titre" : "Livre ajoutés par mois",
        "labels": [m["mois"].strftime("%b") for m in par_mois],
        "valeurs": [m["total"] for m in par_mois],
    }
    return render(request, "dashboard/stats.html", {"donnees": donnees, "annee": annee})

def stats_auteurs(request):
    annee = int(request.GET.get("annee", timezone.now().year))
    par_mois = (
        Auteur.objects.filter(created_at__year=annee)
        .annotate(mois=TruncMonth("created_at"))
        .values("mois")
        .annotate(total=Count("id"))
        .order_by("mois")
    )
    donnees = {
        "titre" : "Auteur ajoutés par mois",
        "labels": [m["mois"].strftime("%b") for m in par_mois],
        "valeurs": [m["total"] for m in par_mois],
    }
    return render(request, "dashboard/stats.html", {"donnees": donnees, "annee": annee})

def stats_inscrits(request):
    annee = int(request.GET.get("annee", timezone.now().year))
    par_mois = (
        User.objects.filter(date_joined__year=annee)
        .annotate(mois=TruncMonth("date_joined"))
        .values("mois")
        .annotate(total=Count("id"))
        .order_by("mois")
    )
    donnees = {
        "titre": "Inscriptions par mois",
        "labels": [m["mois"].strftime("%b") for m in par_mois],
        "valeurs": [m["total"] for m in par_mois],
    }
    return render(request, "dashboard/stats.html", {"donnees": donnees, "annee": annee})

