from django.db import models

# Create your models here.

class Emprunt(models.Model):
    livre = models.ForeignKey('catalogue.Livre', on_delete=models.CASCADE)
    utilisateur = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    date_emprunt = models.DateTimeField(auto_now_add=True)
    date_retour = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.utilisateur.username} - {self.livre.titre}"
    
