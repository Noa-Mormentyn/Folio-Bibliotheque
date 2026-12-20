import requests

URL_WIKIPEDIA = "https://fr.wikipedia.org/api/rest_v1/page/summary/{}"
URL_WIKIDATA = "https://www.wikidata.org/wiki/Special:EntityData/{}.json"
URL_LABELS = "https://www.wikidata.org/w/api.php?action=wbgetentities&ids={}&props=labels&languages=fr&format=json"
HEADERS = {"User-Agent": "Folio/0.1 (ton.email@exemple.com)"}
TIMEOUT = 5

# Longueur de la date à garder selon la précision Wikidata
# 9 = année, 10 = mois, 11 = jour
LONGUEUR_PAR_PRECISION = {9: 4, 10: 7, 11: 10}


def lire_json(url):
    """Seule fonction qui fait les appels HTTP. Renvoie None en cas d'échec."""
    try:
        reponse = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        reponse.raise_for_status()
        return reponse.json()
    except (requests.RequestException, ValueError) as e:
        print(f"Erreur lors de l'appel à {url} : {e}")
        return None


def valeurs(claims, propriete):
    """Toutes les valeurs d'une propriété (P569, P27...), dans l'ordre."""
    resultat = []
    for declaration in claims.get(propriete, []):
        valeur = declaration.get("mainsnak", {}).get("datavalue", {}).get("value")
        if valeur is not None:
            resultat.append(valeur)
    return resultat


def valeur_premiere(claims, propriete):
    """La première valeur d'une propriété, ou None."""
    liste = valeurs(claims, propriete)
    return liste[0] if liste else None


def formater_date(valeur):
    """Transforme {"time": "+1802-02-26T00:00:00Z", "precision": 11} en '1802-02-26'."""
    if not isinstance(valeur, dict) or "time" not in valeur:
        return None
    date = valeur["time"].lstrip("+")
    longueur = LONGUEUR_PAR_PRECISION.get(valeur.get("precision"))
    if longueur is None:
        return None
    return date[:longueur]


def ids_pays(claims):
    """Les identifiants Wikidata des pays (P27), ex. ['Q142']."""
    return [v["id"] for v in valeurs(claims, "P27") if isinstance(v, dict) and "id" in v]


def noms_pays(ids):
    """Transforme des identifiants de pays en noms français."""
    if not ids:
        return []
    donnees = lire_json(URL_LABELS.format("|".join(ids)))
    if not donnees:
        return []
    entites = donnees.get("entities", {})
    noms = []
    for identifiant in ids:
        libelle = entites.get(identifiant, {}).get("labels", {}).get("fr", {}).get("value")
        if libelle:
            noms.append(libelle)
    return noms


def resume_wikipedia(titre):
    resume = lire_json(URL_WIKIPEDIA.format(titre.replace(" ", "_")))
    if not resume:
        return None

    qid = resume.get("wikibase_item")
    resultat = {
        "titre": resume.get("title"),
        "resume": resume.get("extract"),
        "type": resume.get("type"),
        "url": resume.get("content_urls", {}).get("desktop", {}).get("page"),
        "wikidata_id": qid,
        "date_naissance": None,
        "date_mort": None,
        "nationalite": [],
        "pseudonyme": [],
    }
    if not qid:
        return resultat

    entite = lire_json(URL_WIKIDATA.format(qid))
    if not entite:
        return resultat
    claims = entite.get("entities", {}).get(qid, {}).get("claims", {})

    resultat["date_naissance"] = formater_date(valeur_premiere(claims, "P569"))
    resultat["date_mort"] = formater_date(valeur_premiere(claims, "P570"))
    resultat["pseudonyme"] = [v for v in valeurs(claims, "P742") if isinstance(v, str)]
    resultat["nationalite"] = noms_pays(ids_pays(claims))
    return resultat


if __name__ == "__main__":
    print(resume_wikipedia("Victor Hugo"))
    print(resume_wikipedia("Xyzabc qui n'existe pas"))