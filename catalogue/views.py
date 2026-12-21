# catalogue/views.py
import io

from django.contrib.auth import login
from django.contrib.auth.decorators import permission_required,login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from catalogue.models import Auteur, Livre,Reservation,LienConnexion,SecuriteUtilisateur
from django.contrib import messages
from tableau_bord.models import Emprunt
from .form import AuteurForm, ImportLivresForm, LivreForm
from .services import import_livre

from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.views import LoginView
from .form import ProfilForm

TRIS_AUTEURS = {
    "nom": ["nom", "prenom"],
    "naissance": ["date_naissance"],
    "livres": ["-nb_livres"],
}

# ========== GESTION DU USER =============

class ConnexionView(LoginView):
    def form_valid(self, form):
        user = form.get_user()           # mot de passe déjà vérifié
        if user.securite.a2f_active:     # adapte à ta relation
            lien = LienConnexion.objects.create(user=user)
            # envoyer le mail avec le lien (étape 4)
            return redirect("catalogue:verification_envoyee")
        return super().form_valid(form)  # connexion normale
    
def inscription(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("catalogue:liste_livre")
    else:
        form = UserCreationForm()
    return render(request, "registration/inscription.html", {"form": form})

def menu_compte(section_active):
    return {
        "sections": [
            {"nom": "profil", "libelle": "Profil", "icone": "bi-person", "url": "catalogue:compte_profil"},
            {"nom": "emprunts", "libelle": "Mes emprunts", "icone": "bi-bookmark", "url": "catalogue:compte_emprunts"},
            {"nom": "réservation", "libelle": "Mes réservations", "icone": "bi-bookmark", "url": "catalogue:compte_reservations"},
            {"nom": "securite", "libelle": "Sécurité", "icone": "bi-shield-lock", "url": "catalogue:compte_securite"},
        ],
        "section_active": section_active,
    }

@login_required
def compte_emprunts(request):
    contexte = menu_compte("emprunts")
    contexte.update({
        "titre_section": "Mes emprunts",
        "emprunts": Emprunt.objects.filter(utilisateur=request.user).select_related("livre"),
    })
    return render(request, "compte/emprunts.html", contexte)

@login_required
def compte_profil(request):
    utilisateur = request.user
    form = ProfilForm(instance=utilisateur)
    form_mdp = PasswordChangeForm(utilisateur)

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "profil":
            form = ProfilForm(request.POST, instance=utilisateur)
            if form.is_valid():
                form.save()
                messages.success(request, "Votre profil a été mis à jour.")
                return redirect("catalogue:compte_profil")

        elif action == "mot_de_passe":
            form_mdp = PasswordChangeForm(utilisateur, request.POST)
            if form_mdp.is_valid():
                form_mdp.save()
                update_session_auth_hash(request, utilisateur)
                messages.success(request, "Votre mot de passe a été modifié.")
                return redirect("catalogue:compte_profil")

    contexte = menu_compte("profil")
    contexte.update({
        "titre_section": "Mon profil",
        "form": form,
        "form_mdp": form_mdp,
    })
    return render(request, "compte/profil.html", contexte)

@login_required
def compte_reservations(request):
    contexte = menu_compte("reservation")
    contexte["titre_section"] = "Mes réservations"
    contexte["reservations"] = Reservation.objects.filter(user=request.user).select_related("livre")
    return render(request, "compte/reservations.html", contexte)

@login_required
def compte_securite(request):
    securite, _ = SecuriteUtilisateur.objects.get_or_create(user=request.user)

    if request.method == "POST":
        activer = request.POST.get("a2f_active") == "on"
        if activer and not request.user.email:
            # Sans adresse e-mail, le lien de connexion ne pourrait jamais arriver
            messages.error(request, "Ajoutez une adresse e-mail dans votre profil avant d'activer l'A2F.")
        else:
            securite.a2f_active = activer
            securite.save()
            messages.success(request, "Paramètres de sécurité mis à jour.")
        return redirect("catalogue:compte_securite")

    contexte = menu_compte("securite")
    contexte.update({
        "titre_section": "Sécurité",
        "securite": securite,
    })
    return render(request, "compte/securite.html", contexte)

def verification_envoyee(request):
    return render(request, "registration/verification_envoyee.html")

# ============= GESTION DES LIVRES ===============

@permission_required("catalogue.add_livre", raise_exception=True)
def creer_livre(request):
    if request.method == "POST":
        form = LivreForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("catalogue:liste_livre")
    else:
        form = LivreForm()
    return render(request, "catalogue/form.html", {"form": form})


@permission_required("catalogue.add_livre", raise_exception=True)
def importer_livres(request):
    bilan = None
    erreur = None
    lignes_erreur = []

    if request.method == "POST":
        form = ImportLivresForm(request.POST, request.FILES)
        if form.is_valid():
            fichier = form.cleaned_data["fichier"]
            try:
                contenu = fichier.read().decode("utf-8")
            except UnicodeDecodeError:
                form.add_error("fichier", "Le fichier doit être encodé en UTF-8.")
            else:
                resultat = import_livre(io.StringIO(contenu))
                if isinstance(resultat, str):
                    erreur = resultat
                else:
                    bilan = resultat
                    lignes_erreur = [i + 1 for i in bilan["erreur"]]
    else:
        form = ImportLivresForm()

    return render(request, "catalogue/import.html", {
        "form": form,
        "bilan": bilan,
        "erreur": erreur,
        "lignes_erreur": lignes_erreur,
    })


def detail_livre(request, pk):
    livre = get_object_or_404(Livre, pk=pk)
    return render(request, "catalogue/detail.html", {"livre": livre})


def liste_livres(request):
    q = request.GET.get("q", "").strip()
    livres = Livre.objects.select_related("auteur")
    if q:
        livres = livres.filter(Q(titre__icontains=q) | Q(auteur__nom__icontains=q))
    return render(request, "catalogue/liste_livre.html", {"livres": livres, "q": q})


def liste_disponible(request):
    livres = Livre.objects.select_related("auteur").filter(disponible=True)
    return render(request, "catalogue/liste_livre.html", {"livres": livres})

@login_required
def reserver_livre(request, pk):
    livre = get_object_or_404(Livre, pk=pk)
    if request.method == "POST":
        Reservation.objects.get_or_create(user=request.user, livre=livre)
        messages.success(request, f"« {livre.titre} » est réservé.")
    return redirect("catalogue:detail", pk=pk)

# ================ GESTION DES AUTEURS ===================

@permission_required("catalogue.add_livre", raise_exception=True)
def creer_auteur(request):
    if request.method == "POST":
        form = AuteurForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("catalogue:liste_auteur")
    else:
        form = AuteurForm()
    return render(request, "catalogue/form.html", {"form": form})


def liste_auteur(request):
    auteurs = Auteur.objects.select_related()
    return render(request, "catalogue/liste_auteur.html", {"auteurs": auteurs})


def fiche_auteur(request, pk):
    auteur = get_object_or_404(Auteur, pk=pk)
    livres = auteur.livres.all()
    return render(request, "catalogue/auteur.html", {"auteur": auteur, "livres": livres})


def liste_auteurs(request):
    tri = request.GET.get("tri", "nom")
    auteurs = Auteur.objects.annotate(nb_livres=Count("livres"))
    auteurs = auteurs.order_by(*TRIS_AUTEURS.get(tri, ["nom", "prenom"]))
    return render(request, "catalogue/liste_auteur.html", {"auteurs": auteurs, "tri": tri})