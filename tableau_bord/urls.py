from django.urls import path
from catalogue import views as catalogue_views
from . import views

app_name = "tableau_bord"

urlpatterns = [
    path("", views.accueil, name="accueil"),
    path("livres-disponibles/", catalogue_views.liste_disponible, name="livres_disponibles"),
    path("auteurs/", catalogue_views.liste_auteur, name="auteurs"),
]