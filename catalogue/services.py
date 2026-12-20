from .form import LivreForm
from .models import Auteur
from django.db.models import Q
from django.db import transaction
from json import load


@transaction.atomic
def import_livre(fichier):
    """Lit un JSON de livres, valide chaque entrée et renvoie un bilan."""
    try:
        with open(fichier, "r", encoding="utf-8") as fic:           # ouverture du fichier
            resultat = load(fic)
        if resultat and type(resultat) == list:                      # non vide + c'est une liste
            bilan = {"livre": len(resultat), "succes": 0, "erreur": []}  # total / succes / erreur
            for i in range(len(resultat)):
                if type(resultat[i]) != dict:                        # entrée qui n'est pas un objet
                    bilan["erreur"].append(i)
                    continue

                auteur = resultat[i].get("auteur")
                if isinstance(auteur, str):                          # nom prenom -> on cherche l'id
                    morceaux = auteur.strip().split(" ", 1)
                    if len(morceaux) != 2:
                        bilan["erreur"].append(i)
                        continue
                    nom, prenom = morceaux
                    trouves = Auteur.objects.filter(Q(nom__iexact=nom), Q(prenom__iexact=prenom))
                    if trouves.count() != 1:                         # aucun ou plusieurs : on ne devine pas
                        bilan["erreur"].append(i)
                        continue
                    resultat[i]["auteur"] = trouves.first().pk

                form = LivreForm(resultat[i])
                if form.is_valid():
                    bilan["succes"] += 1
                    form.save()
                else:
                    bilan["erreur"].append(i)
            return bilan
        else:
            return "ERROR : json is empty or is not a list"
    except Exception as e:
        return f"ERROR : {e!r}"