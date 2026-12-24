from django.urls import path
from . import views

app_name = "catalogue"

urlpatterns = [
    path("login/", views.ConnexionView.as_view(), name="login"),
    path("verification/", views.verification_envoyee, name="verification_envoyee"),
    path("valider/<uuid:token>/", views.valider_lien, name="valider_lien"),
    path("inscription/", views.inscription, name="inscription"),
    path("compte/", views.compte_profil, name="compte"),
    path("compte/profil/", views.compte_profil, name="compte_profil"),
    path("compte/preferences/", views.compte_preferences, name="compte_preferences"),
    path("compte/emprunts/", views.compte_emprunts, name="compte_emprunts"),
    path("compte/reservations/", views.compte_reservations, name="compte_reservations"),
    path("compte/reservations/<int:pk>/supprimer/", views.supprimer_reservation, name="supprimer_reservation"),
    path("compte/securite/", views.compte_securite, name="compte_securite"),

    path("", views.liste_livres, name="liste_livre"),
    path("livre/<int:pk>/", views.detail_livre, name="detail"),
    path("ajouter/", views.creer_livre, name="ajouter"),
    path("importer/",views.importer_livres, name="importer"),
    path("livre/<int:pk>/reserver/", views.reserver_livre, name="reserver"),

    path("liste_auteur", views.liste_auteur, name="liste_auteur"),
    path("auteur/<int:pk>/", views.fiche_auteur, name="auteur"),
    path("auteur/ajouter/", views.creer_auteur, name="ajouter_auteur"),
]