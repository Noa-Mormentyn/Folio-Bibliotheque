from django.urls import path
from . import views

app_name = "catalogue"

urlpatterns = [
    path("inscription/", views.inscription, name="inscription"),

    path("", views.liste_livres, name="liste_livre"),
    path("livre/<int:pk>/", views.detail_livre, name="detail"),
    path("ajouter/", views.creer_livre, name="ajouter"),
    path("importer/",views.importer_livres, name="importer"),

    path("liste_auteur", views.liste_auteur, name="liste_auteur"),
    path("auteur/<int:pk>/", views.fiche_auteur, name="auteur"),
    path("auteur/ajouter/", views.creer_auteur, name="ajouter_auteur"),
]