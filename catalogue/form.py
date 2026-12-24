from django import forms
from .models import Livre, Auteur,Preferences
from django.contrib.auth.models import User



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

class ProfilForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email"]
        labels = {
            "username": "Nom d'utilisateur",
            "first_name": "Prénom",
            "last_name": "Nom",
            "email": "Adresse e-mail",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].required = True
        for champ in self.fields.values():
            champ.widget.attrs["class"] = "form-control"

class PreferencesForm(forms.ModelForm):
    class Meta:
        model = Preferences
        fields = ["elements_par_page", "notifications_email"]
        widgets = {
            "elements_par_page": forms.Select(attrs={"class": "form-select"}),
            "notifications_email": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }