from django import forms

from catalogue.models import Livre
from .models import Emprunt


class EmpruntForm(forms.ModelForm):
    class Meta:
        model = Emprunt
        fields = ["livre", "utilisateur"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["livre"].queryset = Livre.objects.filter(disponible=True)