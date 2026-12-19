# catalogue/forms.py
from django import forms
from .models import Livre,Auteur

class LivreForm(forms.ModelForm):
    class Meta:
        model = Livre
        fields = ["titre", "auteur", "annee","picture","genre"]

class AuteurForm(forms.ModelForm):
    class Meta:
        model = Auteur
        fields = ["nom","prenom","biographie","date_naissance","date_mort","nationalite","site_web","pseudonyme","photo"]
