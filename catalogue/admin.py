# catalogue/admin.py
from django.contrib import admin
from .models import Auteur, Genre, Livre

@admin.register(Livre)
class LivreAdmin(admin.ModelAdmin):
    list_display = ["titre", "auteur", "annee", "disponible"]
    list_filter = ["disponible", "annee"]
    search_fields = ["titre"]

admin.site.register(Auteur)

admin.site.register(Genre)