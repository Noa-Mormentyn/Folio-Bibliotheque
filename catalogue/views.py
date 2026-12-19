# catalogue/views.py
from django.db.models import Q
from django.shortcuts import redirect,render,get_object_or_404
from catalogue.models import Livre,Auteur
from .form import LivreForm,AuteurForm
from django.db.models import Count
from django.contrib.auth.decorators import permission_required
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm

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
        form = LivreForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("catalogue:liste_livre")
    else:
        form = LivreForm()
    return render(request, "catalogue/form.html", {"form": form})

def detail_livre(request, pk):
    livre = get_object_or_404(Livre, pk=pk)
    return render(request, "catalogue/detail.html", {"livre": livre})

def liste_livres(request):
    q = request.GET.get("q", "").strip()
    livres = Livre.objects.select_related("auteur")
    if q:
        livres = livres.filter(
            Q(titre__icontains=q) | Q(auteur__nom__icontains=q)
        )
    return render(request, "catalogue/liste_livre.html", {"livres": livres, "q": q})

def liste_disponible(request):
    livres = Livre.objects.select_related("auteur").filter(disponible=True)
    return render(request, "catalogue/liste_livre.html", {"livres": livres})

def liste_livres_tri(request):
    tri_annee = {"auteur" : request.GET.get("auteur","").strip(),"titre" : request.GET.get("titre","").strip(),"annee" : request.GET.get("annee","").strip()}
    livres = Livre.objects.select_related("auteur")
    for param in tri_annee.keys():
        if tri_annee[param]:
            livres.order_by(param)
    return render(request, "catalogue/liste_livre.html", {"livres" : livres})

def nbr_livre(request):
    livres = Livre.objects.select_related("auteur")
    return render(request, "catalogue/liste_livre.html", {"livre" : livres.count(),"dispo" : livres.filter(disponible = True).count()})


### VIEW SUR LES AUTEURS 
@permission_required("catalogue.add_livre", raise_exception=True)
def creer_auteur(request):
    if request.method == "POST":
        form = AuteurForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("catalogue:liste_auteur")
    else:
        form = AuteurForm()
    return render(request, "catalogue/form.html", {"form": form})

def liste_auteur(request):
    auteur = Auteur.objects.select_related()
    return render(request, "catalogue/liste_auteur.html", {"auteurs": auteur})


def fiche_auteur(request, pk):
    auteur = get_object_or_404(Auteur, pk=pk)
    livres = auteur.livres.all()
    return render(request, "catalogue/auteur.html", {"auteur": auteur, "livres": livres})

def liste_auteurs(request):
    tri = request.GET.get("tri", "nom")
    auteurs = Auteur.objects.annotate(nb_livres=Count("livres"))
    auteurs = auteurs.order_by(*TRIS_AUTEURS.get(tri, ["nom", "prenom"]))
    return render(request, "catalogue/liste_auteur.html", {"auteurs": auteurs, "tri": tri})

        
