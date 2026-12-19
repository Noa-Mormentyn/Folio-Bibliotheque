# Folio : gestion de bibliothèque

Application web de gestion de bibliothèque, développée avec Django. Elle permet de consulter et rechercher un catalogue de livres et d'auteurs, de gérer les ajouts selon les droits de chaque utilisateur, et de suivre l'historique des modifications.

> Projet personnel réalisé pour apprendre Django dans le cadre de ma formation en BUT Informatique, et pour préparer une recherche d'alternance.

## Fonctionnalités

**Catalogue**
- Liste des livres avec titre, auteur, année, disponibilité et couverture
- Recherche par titre ou par nom d'auteur, insensible à la casse
- Fiche détaillée d'un livre
- Liste des auteurs et fiche d'auteur avec ses livres

**Gestion**
- Ajout de livres et d'auteurs avec formulaires Django (validation côté serveur)
- Téléversement de couvertures et de photos d'auteurs
- Restriction de l'ajout aux utilisateurs ayant la permission correspondante
- Historique des modifications des livres, auteurs et genres (via `django-simple-history`)

**Comptes**
- Inscription, connexion et déconnexion
- Affichage conditionnel des actions selon les droits de l'utilisateur

**En cours**
- Tableau de bord d'administration (statistiques, inscriptions, emprunts)
- Gestion des emprunts et des retours
- Import de livres depuis un fichier JSON

## Technologies

- **Python 3.12** et **Django 6.1**
- **Bootstrap 5** pour l'interface
- **SQLite** en développement (la configuration est prête pour PostgreSQL)
- **Pillow** pour la gestion des images
- **django-simple-history** pour la traçabilité

## Architecture

Le projet suit la structure de Django, avec deux applications :

```
Folio/
├── biblio/              # configuration du projet (settings, urls racine)
├── catalogue/           # livres, auteurs, genres, recherche, comptes
│   ├── models.py
│   ├── form.py
│   ├── views.py
│   ├── urls.py
│   └── templates/catalogue/
└── tableau_bord/        # tableau de bord d'administration
    ├── views.py
    ├── urls.py
    └── templates/dashboard/
```

Les vues restent fines : elles reçoivent la requête, appellent les modèles ou les formulaires, puis renvoient une réponse. Les requêtes de recherche et de filtrage sont isolées dans la vue, et les templates ne contiennent que de l'affichage.

## Installation

Prérequis : Python 3.12 ou plus récent, et Git.

```bash
# 1. Cloner le projet
git clone https://github.com//folio.git
cd folio

# 2. Créer et activer l'environnement virtuel
python -m venv venv
source venv/bin/activate          # Linux / macOS
venv\Scripts\activate             # Windows (PowerShell : .\venv\Scripts\Activate.ps1)

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Appliquer les migrations
python manage.py migrate

# 5. Créer un compte administrateur (facultatif, pour accéder à /admin/)
python manage.py createsuperuser

# 6. Lancer le serveur
python manage.py runserver
```

Ouvre ensuite `http://127.0.0.1:8000/` dans ton navigateur.

## Utilisation

| Page | Adresse | Accès |
|---|---|---|
| Catalogue des livres | `/` | Tous |
| Fiche d'un livre | `/livre/<id>/` | Tous |
| Liste des auteurs | `/liste_auteur` | Tous |
| Fiche d'un auteur | `/auteur/<id>/` | Tous |
| Ajouter un livre | `/ajouter/` | Utilisateurs avec la permission `add_livre` |
| Ajouter un auteur | `/auteur/ajouter/` | Utilisateurs avec la permission `add_auteur` |
| Inscription | `/inscription/` | Tous |
| Connexion | `/login/` | Tous |
| Administration | `/admin/` | Superutilisateurs |

Pour donner une permission à un utilisateur, passe par l'administration, dans la fiche de l'utilisateur, section « Permissions utilisateur ».

## Tests

```bash
python manage.py test
```

## Roadmap

- [X] Tableau de bord avec statistiques des emprunts et des inscriptions
- [X] Modèle `Emprunt`, emprunt et retour d'un livre, liste des retards
- [ ] Import de livres depuis un fichier JSON, avec validation et transaction
- [ ] Couverture de tests des vues principales
- [ ] Exposition d'une API REST avec Django REST Framework
- [ ] Conteneurisation avec Docker

## Auteur

**Noa**, étudiant en BUT Informatique (Littoral Côte d'Opale).
Recherche d'une alternance développeur. [Profil LinkedIn](https://linkedin.com/in/noa-mormentyn-794099398)