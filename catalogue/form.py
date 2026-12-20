from django import forms
from .models import Livre, Auteur


class LivreForm(forms.ModelForm):
    class Meta:
        model = Livre
        fields = ["titre", "auteur", "annee", "picture", "genre"]


class AuteurForm(forms.ModelForm):
    class Meta:
        model = Auteur
        fields = [
            "nom", "prenom", "biographie", "date_naissance", "date_mort",
            "nationalite", "site_web", "pseudonyme", "photo",
        ]


class ImportLivresForm(forms.Form):
    fichier = forms.FileField(
        label="Fichier JSON",
        help_text="Une liste de livres au format .json (1 Mo maximum)",
    )

    def clean_fichier(self):
        fichier = self.cleaned_data["fichier"]
        if not fichier.name.lower().endswith(".json"):
            raise forms.ValidationError("Le fichier doit être au format .json.")
        if fichier.size > 1024 * 1024:
            raise forms.ValidationError("Le fichier ne doit pas dépasser 1 Mo.")
        return fichier