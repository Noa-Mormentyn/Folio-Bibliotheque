# catalogue/models.py
from django.db import models
from simple_history.models import HistoricalRecords
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
import uuid

class Auteur(models.Model):
    nom = models.CharField(max_length=100,blank = False, null = False)
    prenom = models.CharField(max_length=100,blank = False, null = False)
    biographie = models.CharField(max_length=1000,blank = True,null = True)
    date_naissance = models.PositiveIntegerField(null=True, blank=True)
    date_mort = models.PositiveIntegerField(null=True, blank=True)
    nationalite = models.CharField(max_length=60, blank=True)
    site_web = models.URLField(blank=True)
    pseudonyme = models.CharField(max_length=100, blank=True)
    photo = models.ImageField(upload_to="auteurs/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    historique = HistoricalRecords()

    def __str__(self):
        return self.nom

class Genre(models.Model):
    nom = models.CharField(max_length=50)
    historique = HistoricalRecords()

    def __str__(self):
        return self.nom
    
class Livre(models.Model):
    titre = models.CharField(max_length=200)
    auteur = models.ForeignKey(Auteur, on_delete=models.CASCADE, related_name="livres")
    annee = models.PositiveIntegerField()
    disponible = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    picture = models.ImageField(upload_to="livres/", blank=True, null=True)
    genre = models.ManyToManyField(Genre)
    historique = HistoricalRecords()

    class Meta:
        ordering = ["titre"]

    def __str__(self):
        return self.titre

class Reservation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reservations")
    livre = models.ForeignKey(Livre, on_delete=models.CASCADE, related_name="reservations")
    created_at = models.DateTimeField(auto_now_add=True)
    historique = HistoricalRecords()

    class Meta:
        ordering = ["created_at"]
        constraints = [
            models.UniqueConstraint(fields=["user", "livre"], name="unique_reservation_user_livre"),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.livre.titre}"

    @property
    def rang(self):
        """Position dans la file d'attente, calculée à partir de la date de réservation."""
        return Reservation.objects.filter(
            livre=self.livre, created_at__lt=self.created_at
        ).count() + 1

class SecuriteUtilisateur(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="securite")
    a2f_active = models.BooleanField(default=False)

class LienConnexion(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="liens_connexion")
    token = models.UUIDField(default=uuid.uuid4, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    utilise = models.BooleanField(default=False)

    def est_valide(self):
        expire = self.created_at + timedelta(minutes=15)
        return not self.utilise and timezone.now() < expire

class Preferences(models.Model):
    CHOIX_PAGE = [(10, "10 livres"), (20, "20 livres"), (50, "50 livres")]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="preferences")
    elements_par_page = models.PositiveSmallIntegerField(choices=CHOIX_PAGE, default=20)
    notifications_email = models.BooleanField(default=True)

    def __str__(self):
        return f"Préférences de {self.user.username}"

    @staticmethod
    def pour(user):
        """Renvoie les préférences de l'utilisateur, sans rien créer en base.

        Un compte qui n'a jamais ouvert sa page de préférences n'a pas de ligne :
        on renvoie alors une instance non sauvegardée avec les valeurs par défaut.
        """
        if not user.is_authenticated:
            return Preferences()
        try:
            return user.preferences
        except Preferences.DoesNotExist:
            return Preferences(user=user)