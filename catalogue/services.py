from .form import LivreForm,AuteurForm
from .models import Auteur
from .wikipedia import resume_wikipedia
from django.db.models import Q
from django.db import transaction
from json import load


@transaction.atomic
def import_livre(fichier):
    """Lit un JSON de livres, valide chaque entrée et renvoie un bilan."""
    try:
        resultat = load(fichier)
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
                    if trouves.count() == 1:                         # Si un auteur alors celui là
                        resultat[i]["auteur"] = trouves.first().pk

                    elif trouves.count() == 0:                       # Si aucun auteur alors recherche wikipedia
                        data = resume_wikipedia(auteur)


                        bilan["erreur"].append(i)
                        continue
                    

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