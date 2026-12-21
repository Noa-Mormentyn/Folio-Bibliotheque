from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone
from django.db import transaction

DUREE_EMPRUNT_JOURS = 14
ALERTE_JOURS = 4


class EmpruntQuerySet(models.QuerySet):
    def en_cours(self):
        return self.filter(date_retour__isnull=True)

    def en_retard(self, jours=DUREE_EMPRUNT_JOURS):
        limite = timezone.now() - timedelta(days=jours)
        return self.en_cours().filter(date_emprunt__lt=limite)

    def a_echeance(self, jours=DUREE_EMPRUNT_JOURS, alerte=ALERTE_JOURS):
        maintenant = timezone.now()
        debut = maintenant - timedelta(days=jours)
        fin = maintenant - timedelta(days=jours - alerte)
        return self.en_cours().filter(date_emprunt__gte=debut, date_emprunt__lte=fin)


class Emprunt(models.Model):
    livre = models.ForeignKey("catalogue.Livre", on_delete=models.CASCADE, related_name="emprunts")
    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="emprunts"
    )
    date_emprunt = models.DateTimeField(auto_now_add=True)
    date_retour = models.DateTimeField(null=True, blank=True)

    objects = EmpruntQuerySet.as_manager()

    class Meta:
        ordering = ["-date_emprunt"]

    def __str__(self):
        return f"{self.utilisateur.username} - {self.livre.titre}"

    def save(self, *args, **kwargs):
        with transaction.atomic():
            super().save(*args, **kwargs)
            disponible = self.date_retour is not None
            if self.livre.disponible != disponible:
                self.livre.disponible = disponible
                self.livre.save(update_fields=["disponible"])
                                                                            # ajouter un truc en lien avec la liste d'attente

    def delete(self, *args, **kwargs):
        livre = self.livre
        with transaction.atomic():
            resultat = super().delete(*args, **kwargs)
            encore_sorti = Emprunt.objects.filter(
                livre=livre, date_retour__isnull=True
            ).exists()
            if not encore_sorti and not livre.disponible:
                livre.disponible = True
                livre.save(update_fields=["disponible"])
                                                                            # ajouter un truc en lien avec la liste d'attente
        return resultat

    @property
    def date_echeance(self):
        return self.date_emprunt + timedelta(days=DUREE_EMPRUNT_JOURS)

    @property
    def est_en_retard(self):
        return self.date_retour is None and timezone.now() > self.date_echeance