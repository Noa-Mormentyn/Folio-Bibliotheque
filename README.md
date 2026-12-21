# Folio : gestion de bibliothèque

Application web de gestion de bibliothèque, développée avec Django. Elle permet de consulter et rechercher un catalogue, d'importer des livres en masse, de gérer les emprunts et les réservations, de sécuriser les connexions par lien e-mail, et de suivre l'activité à travers un tableau de bord.

> Projet personnel réalisé pour apprendre Django dans le cadre de ma formation en BUT Informatique, et pour préparer une recherche d'alternance.

## Fonctionnalités

**Catalogue**
- Liste des livres avec titre, auteur, année, disponibilité et couverture
- Recherche par titre ou par nom d'auteur, insensible à la casse
- Fiche détaillée d'un livre, avec réservation si le livre est sorti
- Liste des auteurs et fiche d'auteur avec ses livres
- Complément des fiches auteurs depuis Wikipédia et Wikidata (date de naissance et de décès, nationalité, pseudonyme)

**Gestion**
- Ajout de livres et d'auteurs avec formulaires Django (validation côté serveur)
- Téléversement de couvertures et de photos d'auteurs
- Import de livres en masse depuis un fichier JSON, avec bilan ligne par ligne
- Création automatique des auteurs inconnus lors de l'import, à partir de Wikipédia
- Restriction des actions selon les permissions de chaque utilisateur
- Historique des modifications des livres, auteurs et genres (via `django-simple-history`)

**Emprunts**
- Enregistrement d'un emprunt, qui rend le livre indisponible
- Retour d'un livre : la date de retour remet le livre en disponibilité, et la suppression d'un emprunt aussi
- Règle de retard : un emprunt est en retard après 14 jours sans retour
- Statut de chaque emprunt : en cours, à échéance, en retard, rendu

**Réservations**
- Réservation d'un livre sorti, avec un rang calculé dans la file d'attente
- Liste « Mes réservations » dans le compte, avec suppression par son propriétaire
- Notification par e-mail au premier de la file dès que le livre est rendu

**Tableau de bord (membres du personnel)**
- Cartes de statistiques : membres, livres, emprunts
- Liste des membres avec recherche par nom ou e-mail
- Statistiques par section (livres, auteurs, utilisateurs, emprunts) avec graphiques Chart.js
- Liste des emprunts avec recherche, mise en évidence des retards, et actions de modification et suppression

**Comptes et sécurité**
- Inscription, connexion et déconnexion
- Page « Mon compte » avec menu latéral : profil (nom, prénom, e-mail, mot de passe), emprunts, réservations, sécurité
- Authentification à deux facteurs par e-mail, activable par l'utilisateur : après le mot de passe, un lien à usage unique valable 15 minutes est envoyé
- Délai minimal entre deux liens de connexion pour limiter le spam
- Affichage conditionnel des actions selon les droits de l'utilisateur

## Technologies

- **Python 3.12** et **Django 6.1**
- **Bootstrap 5** et **Bootstrap Icons** pour l'interface
- **Chart.js** pour les graphiques
- **SQLite** en développement (la configuration est prête pour PostgreSQL)
- **Pillow** pour la gestion des images
- **django-simple-history** pour la traçabilité
- **python-dotenv** pour les variables d'environnement
- **requests** pour les appels aux API Wikipédia et Wikidata

## Architecture

Le projet suit la structure de Django, avec deux applications :

```
Folio/
├── biblio/              # configuration du projet (settings, urls racine)
├── catalogue/           # livres, auteurs, genres, réservations, comptes, sécurité, import
│   ├── models.py        # Livre, Auteur, Genre, Reservation, SecuriteUtilisateur, LienConnexion
│   ├── form.py
│   ├── views.py
│   ├── services.py      # import de livres depuis un fichier JSON
│   ├── wikipedia.py     # appels aux API Wikipédia et Wikidata
│   ├── notifications.py # e-mail au premier de la file d'attente
│   ├── urls.py
│   └── templates/
└── tableau_bord/        # emprunts, statistiques et tableau de bord
    ├── models.py        # modèle Emprunt, ses requêtes et la synchronisation du livre
    ├── form.py
    ├── views.py
    ├── urls.py
    └── templates/dashboard/
```

Les vues restent fines : elles reçoivent la requête, appellent les formulaires ou les services, puis renvoient une réponse. La logique métier vit dans les modèles quand elle doit toujours s'appliquer, quelle que soit la source de la modification.

Quelques règles sont placées dans les modèles, pour ne pas dépendre de la vue qui les déclenche :
- la disponibilité d'un livre est mise à jour à chaque sauvegarde ou suppression d'un emprunt, y compris depuis l'administration ;
- les règles de retard sont écrites dans un QuerySet personnalisé (`Emprunt.objects.en_retard()`), réutilisables dans les vues et les statistiques.

Les notifications partent après validation de la transaction (`transaction.on_commit`), pour ne jamais annoncer un changement qui n'a pas été enregistré.

## Installation

Prérequis : Python 3.12 ou plus récent, et Git.

```bash
# 1. Cloner le projet
git clone https://github.com/TON_PSEUDO/folio.git
cd folio

# 2. Créer et activer l'environnement virtuel
python -m venv venv
source venv/bin/activate          # Linux / macOS
venv\Scripts\activate             # Windows (PowerShell : .\venv\Scripts\Activate.ps1)

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Configurer l'environnement
cp .env.example .env              # Windows : copy .env.example .env
# Puis renseigner DJANGO_SECRET_KEY dans le fichier .env

# 5. Appliquer les migrations
python manage.py migrate

# 6. Créer un compte administrateur
python manage.py createsuperuser

# 7. Lancer le serveur
python manage.py runserver
```

Ouvre ensuite `http://127.0.0.1:8000/` dans ton navigateur.

Pour générer une clé secrète :

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### Configuration des e-mails

En développement, les e-mails s'affichent dans le terminal grâce au backend `console`, qui est configuré par défaut. Aucune configuration externe n'est nécessaire pour tester l'A2F ou les notifications.

Pour un envoi réel, configure le SMTP dans le fichier `.env` (par exemple avec un mot de passe d'application Gmail), sans jamais écrire le mot de passe dans le code.

## Utilisation

| Page | Adresse | Accès |
|---|---|---|
| Catalogue des livres | `/` | Tous |
| Fiche d'un livre | `/livre/<id>/` | Tous |
| Réserver un livre | `/livre/<id>/reserver/` | Utilisateurs connectés |
| Liste des auteurs | `/liste_auteur` | Tous |
| Fiche d'un auteur | `/auteur/<id>/` | Tous |
| Ajouter un livre | `/ajouter/` | Permission `add_livre` |
| Importer des livres (JSON) | `/importer/` | Permission `add_livre` |
| Ajouter un auteur | `/auteur/ajouter/` | Permission `add_auteur` |
| Inscription | `/inscription/` | Tous |
| Connexion | `/login/` | Tous |
| Mon compte (profil, emprunts, réservations, sécurité) | `/compte/` | Utilisateurs connectés |
| Tableau de bord | `/dashboard/` | Permission `view_user` |
| Statistiques | `/dashboard/statistiques/<section>/` | Permission `view_user` |
| Nouvel emprunt | `/dashboard/ajouter-emprunt/` | Permission `add_emprunt` |
| Administration | `/admin/` | Superutilisateurs |

Pour donner une permission à un utilisateur, passe par l'administration, dans la fiche de l'utilisateur, section « Permissions utilisateur ».

### Activer la double authentification

Dans « Mon compte », section « Sécurité », active l'option. Une adresse e-mail doit être renseignée dans le profil. Lors de la connexion suivante, le mot de passe est vérifié, puis un lien est envoyé par e-mail : c'est lui qui ouvre la session.

### Format du fichier d'import

Le fichier doit contenir une liste d'objets JSON :

```json
[
  {"titre": "Les Misérables", "auteur": "Hugo Victor", "annee": 1862, "genre": [4]},
  {"titre": "Berserk-T1", "auteur": "Miura Kentaro", "annee": 1990, "genre": [1]}
]
```

- `auteur` : « Nom Prénom » (le nom en premier). Si l'auteur n'existe pas, l'application tente de le créer à partir de Wikipédia.
- `genre` : liste des identifiants de genres existants.
- Une ligne en erreur est signalée dans le bilan, les autres sont importées.

## Tests

```bash
python manage.py test
```

## Roadmap

- [x] Catalogue, recherche et fiches
- [x] Comptes, inscription et permissions
- [x] Tableau de bord avec statistiques et graphiques
- [x] Gestion des emprunts, des retards et du retour
- [x] Import de livres depuis un fichier JSON
- [x] Réservations avec file d'attente et notification
- [x] Authentification à deux facteurs par lien e-mail
- [x] Page « Mon compte » avec profil et sécurité
- [ ] Champs `wikidata_id` et `url_wikipedia` sur les auteurs, et bouton de complément depuis Wikipédia
- [ ] Expiration des réservations non retirées
- [ ] Scan de code-barres (ISBN) pour le retour
- [ ] Autres sections du compte (préférences)
- [ ] Tests automatisés des permissions, des emprunts, de l'import et de l'A2F
- [ ] Exposition d'une API REST avec Django REST Framework
- [ ] Conteneurisation avec Docker
- [ ] Déploiement en ligne

## Auteur

**Noa**, étudiant en BUT Informatique (Littoral Côte d'Opale).
Recherche d'une alternance développeur. [Profil LinkedIn](https://www.linkedin.com/in/noa-mormentyn-794099398/)