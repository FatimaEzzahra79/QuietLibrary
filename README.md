# QuietLibrary

**QuietLibrary** est une application web de réservation de salles de travail pour une
bibliothèque universitaire. Les étudiants consultent les salles, vérifient les
disponibilités et réservent un créneau en quelques clics. Les administrateurs gèrent
les salles, suivent les réservations et consultent des statistiques d'utilisation.

Le projet a été réalisé dans un cadre académique avec une architecture en trois
couches : présentation, logique métier et accès aux données.

![Page d'accueil de QuietLibrary](docs/screenshots/accueil.png)

---

## Sommaire

- [Fonctionnalités](#fonctionnalités)
- [Technologies](#technologies)
- [Installation et lancement](#installation-et-lancement)
- [Déploiement](#déploiement)
- [Comptes de démonstration](#comptes-de-démonstration)
- [Tests automatisés](#tests-automatisés)
- [Structure du projet](#structure-du-projet)
- [Documentation](#documentation)
- [Règles métier et sécurité](#règles-métier-et-sécurité)
- [Limites connues](#limites-connues)

---

## Fonctionnalités

### Espace visiteur

- Page d'accueil présentant le service et les salles disponibles.
- Consultation de la liste des salles avec recherche par nom ou localisation.
- Fiche détaillée d'une salle : capacité, localisation, description, horaires.
- Vérification publique de la disponibilité d'un créneau (API JSON).
- Inscription et connexion.

### Espace étudiant

- Tableau de bord personnel avec les prochains créneaux et des indicateurs.
- Réservation d'une salle avec date, heure de début et heure de fin.
- Vérification de la disponibilité et affichage des créneaux déjà occupés.
- Confirmation immédiate après enregistrement.
- Liste de ses réservations à venir et de son historique.
- Annulation d'une réservation qui n'a pas encore commencé.
- Changement de mot de passe depuis l'espace personnel.
- Messages explicites en cas de conflit, d'horaire invalide ou de salle indisponible.

### Espace administrateur

- Tableau de bord avec indicateurs et activité des salles.
- Ajout, modification et suppression de salles.
- Suppression bloquée lorsqu'une réservation active existe pour la salle.
- Consultation de toutes les réservations avec filtres (date, salle, statut).
- Annulation d'une réservation future.
- Consultation des étudiants inscrits et de leur nombre de réservations.
- Réinitialisation du mot de passe d'un étudiant (mot de passe temporaire affiché une seule fois).
- Téléchargement d'une sauvegarde cohérente de la base SQLite.
- Statistiques simples d'utilisation des salles.

### Règles principales

- La réservation nécessite une connexion avec le rôle `etudiant`.
- L'heure de début doit être strictement antérieure à l'heure de fin.
- Les réservations d'une même salle ne peuvent pas se chevaucher.
- Deux réservations consécutives sont autorisées : 09:00–10:00 puis 10:00–11:00.
- Une réservation annulée libère immédiatement son créneau.
- Les contrôles sont effectués côté serveur et renforcés par des triggers SQLite.
- Une salle indisponible ne peut pas être réservée.
- Un étudiant ne peut voir et annuler que ses propres réservations.
- Les pages étudiantes et administrateur sont protégées par rôle.
- Les mots de passe sont hachés avec Werkzeug ; les emails sont uniques.
- Les formulaires POST sont protégés par un jeton CSRF.
- La connexion est limitée après plusieurs échecs (protection contre la force brute).
- Les en-têtes de sécurité (CSP, HSTS en HTTPS, `X-Frame-Options`, etc.) sont ajoutés à chaque réponse.
- La base SQLite fonctionne en mode WAL avec des sauvegardes vérifiées.

---

## Technologies

| Élément | Choix |
|---|---|
| Langage | Python 3.14.3 |
| Framework web | Flask 3.1.3 |
| Base de données | SQLite (module `sqlite3` de la bibliothèque standard) |
| Accès aux données | Requêtes SQL paramétrées, sans ORM |
| Templates | Jinja2 |
| Interface | HTML5, CSS3, JavaScript, Bootstrap 5.3.3 |
| Icônes et polices | Bootstrap Icons 1.11.3, Inter et Sora (fichiers locaux) |
| Tests | `unittest` de la bibliothèque standard, GitHub Actions |
| Sécurité | Werkzeug (hachage), CSRF maison, décorateurs de rôle, limitation de connexion, CSP |
| Production | PythonAnywhere (site en ligne), Gunicorn (Render/Linux), Waitress (vérification locale Windows) |
| Configuration | `python-dotenv`, variables d'environnement, `ProxyFix` |

Bootstrap, Bootstrap Icons et les polices sont **hébergés localement** dans
`app/static/` : l'interface ne dépend d'aucun CDN et reste complète hors ligne.
Les licences correspondantes sont conservées dans `app/static/vendor/` et
`app/static/fonts/`.

---

## Installation et lancement

### Prérequis

- Python 3.10 ou plus récent (le projet a été validé avec Python 3.14.3).
- `pip`.
- Un terminal PowerShell, Bash ou équivalent.

### Windows (PowerShell)

```powershell
cd QuietLibrary
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python run.py
```

Si l'activation de l'environnement virtuel est bloquée par la stratégie
d'exécution PowerShell, utiliser :

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### macOS / Linux

```bash
cd QuietLibrary
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python run.py
```

Ouvrir ensuite <http://127.0.0.1:5000>.

Au premier lancement, la base `instance/quietlibrary.db` est créée automatiquement
et remplie avec des données de démonstration si elle est vide. Les dates des
réservations de démonstration sont calculées par rapport à la date du jour.

### Réinitialiser les données de démonstration

```bash
python -m database.seed --force
```

Cette commande recrée le schéma et réinsère les salles, les comptes et les
réservations de démonstration. Elle supprime donc les données existantes.

### Variables d'environnement utiles

| Variable | Valeur par défaut | Rôle |
|---|---|---|
| `SECRET_KEY` | aucune (clé temporaire en développement, obligatoire en production) | Signature des sessions et jetons CSRF |
| `ENVIRONMENT` | `development` | Mettre `production` sur l'hébergeur (contrôles de sécurité, `DEBUG=False`) |
| `DATABASE_PATH` | `instance/quietlibrary.db` | Emplacement de la base SQLite |
| `AUTO_SEED_DEMO_DATA` | `1` | Remplissage automatique d'une base vide |
| `CSRF_ENABLED` | `1` | Activation de la protection CSRF |
| `LIBRARY_OPENING_TIME` | `08:00` | Ouverture des réservations |
| `LIBRARY_CLOSING_TIME` | `20:00` | Fermeture des réservations |
| `SESSION_COOKIE_SECURE` | `0` | Cookie `Secure` (à activer en HTTPS) |
| `TRUST_PROXY_HEADERS` | `0` | Active `ProxyFix` derrière un proxy inverse (Render) |
| `LOGIN_MAX_ATTEMPTS` | `5` | Échecs autorisés par compte avant verrouillage temporaire (`0` désactive) |
| `LOGIN_MAX_ATTEMPTS_PER_IP` | `20` | Échecs autorisés par adresse IP (`0` désactive) |
| `LOGIN_WINDOW_SECONDS` | `900` | Fenêtre d'observation des échecs (15 min) |
| `LOGIN_LOCKOUT_SECONDS` | `900` | Durée du verrouillage après dépassement (15 min) |
| `LOG_LEVEL` | `INFO` | Niveau des journaux applicatifs |
| `LOG_TO_FILE` | `1` en production | Écrit aussi les journaux dans `instance/logs/quietlibrary.log` (rotation) |
| `TRUSTED_HOSTS` | vide | Hôtes autorisés séparés par des virgules ; vide = contrôle désactivé |
| `FLASK_DEBUG` | `0` | Mode debug Flask (toujours désactivé en production) |
| `HOST` / `PORT` | `127.0.0.1` / `5000` | Adresse d'écoute du serveur de développement |

Un modèle commenté est fourni dans [`.env.example`](.env.example). Copiez-le vers
`.env` (non versionné) pour un développement local stable.

Exemple PowerShell :

```powershell
$env:SECRET_KEY = "une-cle-longue-et-aleatoire"
$env:FLASK_DEBUG = "1"
python run.py
```

> Le serveur intégré de Flask (`python run.py`) est prévu pour le développement.
> Pour la production, le projet fournit `wsgi.py`, `Procfile` et `render.yaml` :
> Gunicorn sur Render/Linux, Waitress pour une vérification locale sous Windows.
> Voir le guide complet **[DEPLOYMENT.md](DEPLOYMENT.md)**.

---

## Déploiement

L'application est **en ligne sur PythonAnywhere** (offre gratuite, sans carte
bancaire, HTTPS fourni par la plateforme) :

- URL publique : <https://quietlibrary.pythonanywhere.com>
- point d'entrée WSGI : `pythonanywhere_wsgi.py`
- base SQLite persistante : `~/QuietLibrary/instance/quietlibrary.db`
- sonde de supervision : <https://quietlibrary.pythonanywhere.com/healthz>

Le guide complet (création du compte, téléversement de l'archive, virtualenv,
fichier WSGI, mappage statique, sauvegardes, mise à jour, dépannage) se trouve
dans **[DEPLOYMENT_PYTHONANYWHERE.md](DEPLOYMENT_PYTHONANYWHERE.md)**. L'archive
prête à téléverser est `C:\Users\hp\Desktop\QuietLibrary\QuietLibrary_pythonanywhere.zip`.

Une variante **Render** (Gunicorn, disque persistant) reste documentée dans
**[DEPLOYMENT.md](DEPLOYMENT.md)**. Pour une vérification HTTP de bout en bout
d'un site déployé (sans modifier les données) :

```bash
python scripts/smoke_test.py --base-url https://quietlibrary.pythonanywhere.com
```

---

## Comptes de démonstration

| Rôle | Email | Mot de passe |
|---|---|---|
| Administrateur | `admin@quietlibrary.fr` | `Admin123!` |
| Étudiante | `etudiant@quietlibrary.fr` | `Etudiant123!` |
| Étudiante | `alice.martin@universite.fr` | `Etudiant123!` |
| Étudiant | `karim.benali@universite.fr` | `Etudiant123!` |

Ces comptes sont créés uniquement avec les données de démonstration. Ils ne doivent
pas être utilisés tels quels dans un déploiement réel.

---

## Tests automatisés

```bash
python -m unittest discover -s tests -v
```

Résultat réel obtenu le **17 décembre 2026** :

```text
Ran 73 tests in 53.298s

OK
```

Les tests couvrent l'inscription et la connexion, le hachage des mots de passe, la
protection CSRF, les rôles, la consultation et la gestion des salles, la création
et l'annulation de réservations, les conflits, les réservations consécutives, les
horaires invalides, les salles indisponibles, l'API de disponibilité et le trigger
SQLite anti-chevauchement. Depuis cette version, ils couvrent aussi :

- la limitation des tentatives de connexion (verrouillage, `Retry-After`, remise à zéro après succès) ;
- le changement de mot de passe et la réinitialisation par un administrateur ;
- les en-têtes de sécurité, la CSP, les hôtes autorisés et la page 404 ;
- la sonde `/healthz` et le mode WAL ;
- la création, la vérification et la rétention des sauvegardes ;
- le téléchargement de sauvegarde réservé aux administrateurs ;
- l'absence de CDN et le bon service des ressources locales.

La même suite s'exécute automatiquement dans **GitHub Actions**
(`.github/workflows/tests.yml`) sur Python 3.10 et 3.13.

Une vérification complémentaire en mode production (Waitress) avec
`scripts/smoke_test.py` a validé **34 contrôles HTTP** : pied de page sur toutes
les pages, en-têtes de sécurité, sonde `/healthz`, parcours étudiant et
administrateur, changement de mot de passe, refus 403, page 404 et téléchargement
d'une sauvegarde SQLite valide.

Un test de charge local (`scripts/load_test.py`, 200 requêtes, concurrence 10)
a obtenu **200/200 réponses HTTP 200**, un débit d'environ **244 req/s** et une
latence p95 de **69 ms** sur la page d'accueil. Un contrôle d'accessibilité de
base (`scripts/accessibility_check.py`) ne signale aucun problème sur `/`,
`/salles`, `/connexion` et `/inscription`.

Chaque test utilise une base SQLite temporaire isolée. Les données de démonstration
ne sont pas chargées et CSRF est désactivé uniquement pendant les tests. Le journal
complet est disponible dans [`docs/test_results.txt`](docs/test_results.txt) et le
détail pédagogique dans [`docs/tests.md`](docs/tests.md).

### Sauvegardes

```bash
# Sauvegarde par défaut dans instance/backups/ (14 dernières conservées)
python -m database.backup

# Dossier et rétention personnalisés
python -m database.backup --output C:\sauvegardes --keep 30
```

La copie utilise l'API de sauvegarde SQLite (cohérente même en mode WAL), puis
vérifie son intégrité. Un administrateur peut aussi télécharger une sauvegarde
depuis `/admin/sauvegarde`.

---

## Structure du projet

```text
QuietLibrary/
├── app/
│   ├── __init__.py              # Fabrique Flask, erreurs, en-têtes, journaux
│   ├── rate_limit.py            # Limitation en mémoire des tentatives de connexion
│   ├── security.py              # CSRF, décorateurs de rôle, redirections
│   ├── validators.py            # Validation et normalisation des formulaires
│   ├── utils.py                 # Formatage français et helpers
│   ├── models/                  # Objets métier et exceptions
│   ├── repositories/            # Accès SQL (couche données)
│   ├── services/                # Règles métier (couche logique)
│   ├── routes/                  # Blueprints Flask (couche présentation)
│   ├── templates/               # Pages Jinja2
│   └── static/                  # CSS, JavaScript, logo, Bootstrap et polices locales
├── database/
│   ├── database.py              # Connexion, transactions, WAL, initialisation
│   ├── schema.sql               # Tables, contraintes, index, triggers
│   ├── seed.py                  # Données de démonstration
│   └── backup.py                # Sauvegarde cohérente et rétention (CLI)
├── docs/                        # Cahier des charges, backlog, tests, etc.
├── scripts/
│   ├── smoke_test.py            # Contrôle HTTP de bout en bout d'un site déployé
│   ├── load_test.py             # Test de charge sans dépendance externe
│   └── accessibility_check.py   # Contrôle d'accessibilité de base
├── tests/                       # 73 tests unittest
├── .github/workflows/tests.yml  # Intégration continue (GitHub Actions)
├── config.py                    # Configuration centralisée
├── wsgi.py                      # Point d'entrée WSGI (Gunicorn, Waitress)
├── Procfile                     # Commande de démarrage Render
├── render.yaml                  # Blueprint Render
├── .python-version              # Version Python pour Render (3.14)
├── .env.example                 # Modèle de variables d'environnement
├── DEPLOYMENT.md                # Guide de déploiement Render
├── DEPLOYMENT_PYTHONANYWHERE.md # Guide du déploiement actuellement en ligne
├── pythonanywhere_wsgi.py       # Configuration WSGI PythonAnywhere
├── requirements.txt
├── run.py                       # Point d'entrée de développement
└── README.md
```

### Pages principales

| URL | Description |
|---|---|
| `/` | Accueil public |
| `/salles` | Liste des salles |
| `/salles/<id>` | Fiche détaillée et vérification de disponibilité |
| `/inscription` | Création d'un compte étudiant |
| `/connexion` | Connexion |
| `/compte/mot-de-passe` | Changement du mot de passe connecté |
| `/healthz` | Sonde de santé (JSON, sans cache) |
| `/tableau-de-bord` | Tableau de bord étudiant |
| `/reservations/nouvelle` | Formulaire de réservation |
| `/mes-reservations` | Réservations de l'étudiant connecté |
| `/reservations/<id>/confirmation` | Confirmation d'une réservation |
| `/admin` | Tableau de bord administrateur |
| `/admin/salles` | Gestion des salles |
| `/admin/reservations` | Gestion de toutes les réservations |
| `/admin/etudiants` | Liste des étudiants et réinitialisation de mot de passe |
| `/admin/sauvegarde` | Téléchargement d'une sauvegarde SQLite (admin) |
| `/api/disponibilite` | API JSON de disponibilité |

---

## Documentation

La documentation détaillée est dans le dossier [`docs/`](docs/) ; le guide de
déploiement est à la racine du projet :

| Document | Contenu |
|---|---|
| [`cahier_des_charges.md`](docs/cahier_des_charges.md) | Contexte, besoins, contraintes et critères d'acceptation |
| [`user_stories.md`](docs/user_stories.md) | Récits utilisateurs et critères de satisfaction |
| [`architecture.md`](docs/architecture.md) | Architecture en trois couches et choix techniques |
| [`product_backlog.md`](docs/product_backlog.md) | Backlog priorisé et Definition of Done |
| [`plan_sprints.md`](docs/plan_sprints.md) | Organisation des sprints et livrables |
| [`tests.md`](docs/tests.md) | Stratégie de test et résultats réels |
| [`rapport_reflexion.md`](docs/rapport_reflexion.md) | Bilan technique et pistes d'amélioration |
| [`prototype.md`](docs/prototype.md) | Extrait de code, parcours et captures |
| [`guide_utilisation.md`](docs/guide_utilisation.md) | Prise en main étudiante et administrateur |
| [`test_results.txt`](docs/test_results.txt) | Journal brut de l'exécution des tests |
| [`DEPLOYMENT.md`](DEPLOYMENT.md) | Guide français de déploiement sur Render |
| [`DEPLOYMENT_PYTHONANYWHERE.md`](DEPLOYMENT_PYTHONANYWHERE.md) | Alternative gratuite sans carte sur PythonAnywhere |

Conformément à la consigne du projet, **aucun diagramme UML** (cas d'utilisation,
classes, séquence) n'est inclus dans ces livrables. Ces diagrammes seront réalisés
séparément.

---

## Règles métier et sécurité

### Contrôles côté serveur

Les services vérifient systématiquement :

- l'existence de la salle et son statut `disponible` ;
- une date valide, non passée, et un créneau dont le début est futur ;
- `heure_debut < heure_fin` et le respect des horaires d'ouverture ;
- l'absence de chevauchement avec une réservation confirmée de la même salle ;
- l'appartenance d'une réservation à l'étudiant connecté ;
- l'impossibilité d'annuler un créneau déjà commencé.

### Double barrière contre les doubles réservations

1. **Transaction `BEGIN IMMEDIATE`** : la vérification de conflit et l'insertion
   sont sérialisées. SQLite prend immédiatement le verrou d'écriture.
2. **Triggers SQLite** : `trg_reservations_chevauchement_insert` et
   `trg_reservations_chevauchement_update` lèvent `CONFLIT_RESERVATION` si une
   réservation confirmée chevauche une autre, même en cas d'insertion directe.

Les comparaisons sont strictes : une réservation qui se termine à 10:00 et une
autre qui commence à 10:00 ne se chevauchent pas.

### Authentification et rôles

- Hachage des mots de passe avec `generate_password_hash` (Werkzeug).
- Vérification avec `check_password_hash`.
- Messages de connexion volontairement génériques.
- Session Flask signée, cookie `HttpOnly` et `SameSite=Lax`.
- Décorateurs `student_required` et `admin_required`.
- Redirection des visiteurs vers la connexion, avec retour à la page demandée.
- CSRF vérifié sur toutes les requêtes `POST`, `PUT`, `PATCH` et `DELETE`.
- Limitation des tentatives de connexion par compte et par IP, avec réponse `429`
  et en-tête `Retry-After`.
- Changement de mot de passe en connaissance de l'ancien, puis déconnexion ;
  réinitialisation d'un étudiant par un administrateur.
- En-têtes `Content-Security-Policy`, `X-Content-Type-Options`,
  `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy` et HSTS en HTTPS.
- Contrôle de l'en-tête `Host` via `TRUSTED_HOSTS` en production.
- Journalisation des connexions, réinitialisations et erreurs internes, sans
  jamais écrire de mot de passe en clair.
- Sauvegardes SQLite vérifiées et base en mode WAL pour limiter les blocages.

---

## Limites connues

- Les confirmations sont affichées dans l'application : aucun email n'est envoyé.
- La réinitialisation par email en libre-service n'existe pas : un étudiant qui a
  oublié son mot de passe doit demander à un administrateur de le réinitialiser.
  Il n'y a pas non plus de connexion SSO.
- La limitation des tentatives de connexion est stockée **en mémoire du
  processus** : elle protège une instance unique (PythonAnywhere, Waitress,
  Gunicorn avec un seul worker), mais pas plusieurs processus ou serveurs. Une
  version distribuée utiliserait SQLite, Redis ou un pare-feu applicatif.
- Les réservations sont limitées à une plage horaire par jour et à une seule
  bibliothèque ; pas de gestion multi-sites.
- Pas de liste d'attente, de rappels automatiques ni de synchronisation d'agenda.
- La suppression d'une salle supprime en cascade ses réservations passées ou
  annulées ; c'est un choix assumé pour ce prototype.
- Les tests sont des tests d'intégration HTTP et de logique ; il n'y a pas encore
  de test de bout en bout dans un navigateur (Playwright/Selenium) ni d'audit
  WCAG complet avec lecteur d'écran. Le contrôle d'accessibilité fourni reste
  volontairement basique.
- Les sauvegardes doivent être planifiées par l'exploitant (cron PythonAnywhere
  ou tâche équivalente) ; l'application fournit l'outil, pas la planification.
- Les diagrammes UML sont volontairement laissés à la charge de l'étudiante.

---

## Auteur et contexte

Projet académique de développement web et de gestion de projet réalisé par
**Fatima Ezzahra HIBAT ALLAH**. Il illustre une démarche complète : cadrage,
récits utilisateurs, backlog, architecture, réalisation, tests automatisés et
documentation.

Le pied de page de l'application affiche la mention :
*Created by Fatima Ezzahra HIBAT ALLAH*.

Le code est fourni à des fins pédagogiques. Toute réutilisation doit tenir compte
des limites de sécurité et d'exploitation décrites ci-dessus.
