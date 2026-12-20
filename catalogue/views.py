# catalogue/views.py
import io

from django.contrib.auth import login
from django.contrib.auth.decorators import permission_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from catalogue.models import Auteur, Livre
from .form import AuteurForm, ImportLivresForm, LivreForm
from .services import import_livre

TRIS_AUTEURS = {
    "nom": ["nom", "prenom"],
    "naissance": ["date_naissance"],
    "livres": ["-nb_livres"],
}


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