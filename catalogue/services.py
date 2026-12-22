from .form import LivreForm
from .models import Auteur,Livre
from .wikipedia import resume_wikipedia
from django.db.models import Q
from django.db import transaction
from json import load

from datetime import date
from .wikipedia import resume_wikipedia


def date_depuis_wikidata(texte):
    """'1802-02-26' -> date. Une année seule ('1802') n'est pas une date complète."""
    if not texte:
        return None
    try:
        d = date.fromisoformat(texte)
        print("d =", repr(d), "| type =", type(d))
        return d.year
    except ValueError:
        return None


def creer_auteur_depuis_wikipedia(nom, prenom, donnees):
    """Crée un Auteur à partir du dictionnaire renvoyé par resume_wikipedia."""
    nationalites = donnees.get("nationalite") or []
    pseudonymes = donnees.get("pseudonyme") or []
    return Auteur.objects.create(
        nom=nom,
        prenom=prenom,
        biographie=(donnees.get("resume") or "")[:1000],
        date_naissance=date_depuis_wikidata(donnees.get("date_naissance")),
        date_mort=date_depuis_wikidata(donnees.get("date_mort")),
        nationalite=nationalites[0][:60] if nationalites else "",
        pseudonyme=pseudonymes[0][:100] if pseudonymes else "",
        site_web=donnees.get("url") or "",
    )

@transaction.atomic
def import_livre(fichier):
    """Lit un JSON de livres, valide chaque entrée et renvoie un bilan."""
    try:
        resultat = load(fichier)
        if resultat and type(resultat) == list:                      # non vide + c'est une liste
            bilan = {"livre": len(resultat), "succes": 0, "erreur": [],"deja_presents" : 0}  # total / succes / erreur
            for i in range(len(resultat)):
                if type(resultat[i]) != dict:                        # entrée qui n'est pas un objet
                    bilan["erreur"].append(i)
                    continue

                auteur = resultat[i].get("auteur")
                if isinstance(auteur, str):
                    morceaux = auteur.strip().split(" ", 1)
                    if len(morceaux) != 2:
                        bilan["erreur"].append(i)
                        continue

                    nom, prenom = morceaux
                    trouves = Auteur.objects.filter(Q(nom__iexact=nom), Q(prenom__iexact=prenom))

                    if trouves.count() == 1:
                        resultat[i]["auteur"] = trouves.first().pk

                    elif trouves.count() == 0:
                        donnees = resume_wikipedia(f"{prenom} {nom}")
                        if donnees is None or donnees.get("type") == "disambiguation":
                            bilan["erreur"].append(i)
                            print(f"Ligne {i + 1} (auteur) : {auteur!r}")
                            continue
                        auteur_cree = creer_auteur_depuis_wikipedia(nom, prenom, donnees)
                        resultat[i]["auteur"] = auteur_cree.pk

                    else:
                        bilan["erreur"].append(i)
                        continue

                livre = Livre.objects.filter(titre__iexact=resultat[i].get("titre"), auteur_id=resultat[i]["auteur"]).exists()     # Si le livre déja présent : continue  
                if livre:
                    bilan["deja_presents"] += 1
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