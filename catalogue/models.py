# catalogue/models.py
from django.db import models
from simple_history.models import HistoricalRecords
from django.contrib.auth.models import User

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
    user = models.ForeignKey(User,on_delete=models.CASCADE,related_name="reservation")
    livre = models.ForeignKey(Livre,on_delete=models.CASCADE,related_name="livre")
    created_at = models.DateTimeField(auto_now_add=True)
    historique = HistoricalRecords()