# Architecture technique — QuietLibrary

Ce document décrit l'organisation du code, les responsabilités de chaque couche
et les choix techniques du prototype. Il complète le cahier des charges et sert de
référence pour la maintenance.

> **Note :** conformément à la consigne, aucun diagramme UML (cas d'utilisation,
> classes, séquence) n'est inclus ici. Ces diagrammes seront réalisés séparément.

---

## 1. Vue d'ensemble

QuietLibrary est une application web monolithique organisée en **trois couches** :

| Couche | Rôle | Emplacement principal |
|---|---|---|
| Présentation | Afficher les pages, recevoir les formulaires, produire le JSON | `app/routes/`, `app/templates/`, `app/static/` |
| Logique métier | Valider, appliquer les règles, orchestrer les opérations | `app/services/`, `app/validators.py`, `app/models/`, `app/security.py` |
| Accès aux données | Exécuter les requêtes SQL, gérer les transactions | `app/repositories/`, `database/` |

Le sens des dépendances est strict :

```text
Routes  ->  Services  ->  Repositories  ->  SQLite
   |            |
   |            +--> Validators, Models
   +--> Templates, Static
```

Une route ne doit pas contenir de SQL. Un repository ne doit pas contenir de règle
métier. Les services ne connaissent ni Flask `request` ni les templates : ils
reçoivent des données simples et retournent des objets métier.

## 2. Point d'entrée et fabrique d'application

Le fichier `run.py` crée l'application avec `create_app()` puis lance le serveur de
développement Flask. Le fichier `wsgi.py` expose la même application (`app`) pour
un serveur WSGI de production : Gunicorn sur Render/Linux, Waitress pour les
vérifications locales sous Windows.

`app/__init__.py` joue le rôle de **composition root** :

1. charge la configuration (`config.py`) et les éventuelles surcharges de test ;
2. crée le dossier `instance/` et initialise la base SQLite ;
3. insère les données de démonstration si la base est vide et hors mode test ;
4. branche la fermeture des connexions et la protection CSRF ;
5. enregistre les blueprints public, authentification, salles, réservations,
   étudiant, administration et API ;
6. déclare les gestionnaires d'erreurs 400, 403, 404, 405, 413 et 500 ;
7. ajoute les filtres Jinja de formatage français et les variables globales.

Cette approche « application factory » facilite les tests : chaque test crée une
application avec sa propre base temporaire, sans variable globale partagée.

### Blueprints

| Blueprint | Préfixe | Responsabilité |
|---|---|---|
| `main` | `/` | Accueil, mentions, pages publiques simples |
| `auth` | `/` | Inscription, connexion, déconnexion |
| `rooms` | `/salles` | Liste et fiche des salles |
| `reservations` | `/reservations`, `/mes-reservations` | Réservation étudiante et annulation |
| `student` | `/tableau-de-bord` | Tableau de bord étudiant |
| `admin` | `/admin` | Tableau de bord, salles, réservations, étudiants |
| `api` | `/api` | Disponibilité JSON |

## 3. Couche présentation

### 3.1 Routes Flask

Les routes assurent uniquement :

- la lecture de la requête (`request.form`, `request.args`) ;
- l'appel au service compétent ;
- la transformation du résultat en rendu HTML ou JSON ;
- la redirection et les messages flash ;
- la traduction des exceptions métier en réponses HTTP.

Elles ne manipulent pas directement `sqlite3` et ne recalculent pas les règles
métier. Les décorateurs `@student_required` et `@admin_required` sont appliqués
avant le corps de la vue.

### 3.2 Templates Jinja2

- `base.html` définit la structure commune : navigation, messages flash, pied de
  page, chargement de Bootstrap et des scripts.
- Les dossiers `auth/`, `rooms/`, `reservations/`, `student/`, `admin/` et `errors/`
  contiennent les pages spécialisées.
- `partials/` regroupe les fragments réutilisables : carte de salle, messages,
  macros d'état vide.
- Les templates n'accèdent qu'aux données fournies par la route. Les calculs
  lourds restent dans les services.

### 3.3 Ressources statiques

| Fichier | Rôle |
|---|---|
| `static/css/style.css` | Design system complet : palette, composants, responsive |
| `static/js/main.js` | Validation Bootstrap, confirmation, recherche, mots de passe |
| `static/js/availability.js` | Vérification de disponibilité et créneaux occupés |
| `static/images/logo.svg` | Logo de l'application |

Bootstrap 5.3.3, Bootstrap Icons et les polices sont chargés par CDN. Le CSS
personnalisé surcharge les variables Bootstrap pour obtenir une identité visuelle
marine, blanche et bleu clair.

### 3.4 JavaScript

Le JavaScript reste progressif : les formulaires fonctionnent même si un script
échoue. Il ajoute :

- la validation visuelle Bootstrap ;
- la confirmation avant une action destructive ;
- l'affichage/masquage des mots de passe ;
- la recherche instantanée dans la liste des salles ;
- l'appel asynchrone à `/api/disponibilite` pour afficher le résultat et les
  créneaux occupés.

L'API est interrogée avec `fetch`, en même origine, et les données renvoyées sont
insérées avec `textContent` ou via des éléments construits, afin d'éviter
l'injection HTML.

## 4. Couche logique métier

### 4.1 Services

| Service | Responsabilités |
|---|---|
| `auth_service` | Inscription, authentification, recherche d'utilisateur |
| `room_service` | Liste publique, CRUD des salles, garde-fou de suppression |
| `reservation_service` | Création, disponibilité, annulation, recherche admin |
| `stats_service` | Indicateurs du tableau de bord et statistiques d'usage |

Les services sont les seuls à connaître l'enchaînement complet d'une opération.
Ils appellent les validateurs, puis les repositories, et lèvent des exceptions
métier explicites (`ValidationError`, `ConflictError`, `NotFoundError`,
`BusinessError`).

### 4.2 Validation

`app/validators.py` centralise la validation et la normalisation :

- inscription : nom, email, longueur et complexité du mot de passe, confirmation ;
- connexion : présence des identifiants ;
- salle : nom unique, capacité entière entre 1 et 100, localisation, statut ;
- réservation : identifiant de salle, date ISO, heures `HH:MM`, ordre des heures,
  horaires d'ouverture, date non passée, créneau futur ;
- disponibilité : paramètres optionnels, cohérence des heures ;
- filtres administrateur : date, salle, statut.

Les erreurs sont cumulées pour informer l'utilisateur en une seule fois. Les
valeurs sont normalisées (espaces compactés, email en minuscules, dates ISO).

### 4.3 Modèles

Les modèles sont des objets simples, sans dépendance à Flask :

- `User` : identifiant, nom, email, hash, rôle, date de création ;
- `Room` : identifiant, nom, capacité, localisation, description, statut ;
- `Reservation` : identifiant, étudiant, salle, date, horaires, statut, dates de
  création ; propriétés calculées `is_cancelled`, `has_started`, `is_active`.

Ils exposent des propriétés utilitaires (`is_student`, `is_admin`,
`is_available`) utilisées par les services et les templates. Les conversions de
`sqlite3.Row` vers ces objets sont faites dans les repositories.

### 4.4 Sécurité applicative

`app/security.py` contient :

- la génération et la vérification du jeton CSRF ;
- les décorateurs `student_required` et `admin_required` ;
- la fonction `home_for()` qui choisit l'accueil selon le rôle ;
- la protection des méthodes `POST`, `PUT`, `PATCH`, `DELETE`.

La fonction `safe_redirect_target()` de `app/utils.py` empêche les redirections
vers un domaine externe après connexion.

## 5. Couche d'accès aux données

### 5.1 Connexion SQLite

`database/database.py` :

- ouvre une connexion avec `sqlite3.connect(..., isolation_level=None)` ;
- active `PRAGMA foreign_keys = ON` ;
- configure `busy_timeout` à 5 secondes ;
- utilise `sqlite3.Row` pour accéder aux colonnes par nom ;
- stocke la connexion dans `g.db` pour la durée de la requête ;
- ferme la connexion à la fin de la requête via `teardown_appcontext`.

Le mode autocommit est volontaire : les écritures sensibles sont encadrées
explicitement par le context manager `transaction()`.

### 5.2 Transactions

```python
@contextmanager
def transaction():
    connection = get_db()
    try:
        connection.execute("BEGIN IMMEDIATE")
        yield connection
    except Exception:
        connection.execute("ROLLBACK")
        raise
    else:
        connection.execute("COMMIT")
```

`BEGIN IMMEDIATE` prend immédiatement le verrou d'écriture. Deux réservations
simultanées sont donc sérialisées : la seconde attend la fin de la première et
voit son résultat avant de vérifier les conflits.

### 5.3 Repositories

| Repository | Fonctions principales |
|---|---|
| `user_repository` | `create`, `get_by_email`, `get_by_id`, `list_students`, `email_exists` |
| `room_repository` | `create`, `update`, `delete`, `get_by_id`, `get_by_name`, `list_all`, `list_available`, `has_active_reservations` |
| `reservation_repository` | `create`, `get_by_id`, `list_for_user`, `list_all`, `has_overlap`, `booked_slots`, `cancel`, `stats` |

Toutes les requêtes utilisent des paramètres `?`. Aucune valeur utilisateur n'est
concaténée dans le SQL. Les jointures nécessaires aux tableaux d'administration
sont faites dans les repositories, pas dans les templates.

### 5.4 Schéma et intégrité

Le schéma est défini dans `database/schema.sql` et appliqué par `init_db()`.

#### Table `utilisateurs`

| Colonne | Type | Contrainte |
|---|---|---|
| `id` | INTEGER | PK, auto-incrément |
| `nom` | TEXT | NOT NULL, longueur 3–80 |
| `email` | TEXT | NOT NULL, UNIQUE, `COLLATE NOCASE`, longueur 5–120 |
| `mot_de_passe` | TEXT | NOT NULL (hash) |
| `role` | TEXT | `etudiant` ou `administrateur` |
| `date_creation` | TEXT | datetime locale par défaut |

#### Table `salles`

| Colonne | Type | Contrainte |
|---|---|---|
| `id` | INTEGER | PK, auto-incrément |
| `nom` | TEXT | NOT NULL, UNIQUE, `COLLATE NOCASE` |
| `capacite` | INTEGER | NOT NULL, entre 1 et 100 |
| `localisation` | TEXT | NOT NULL, longueur 2–120 |
| `description` | TEXT | NOT NULL, ≤ 600 caractères |
| `statut` | TEXT | `disponible` ou `indisponible` |

#### Table `reservations`

| Colonne | Type | Contrainte |
|---|---|---|
| `id` | INTEGER | PK, auto-incrément |
| `utilisateur_id` | INTEGER | FK vers `utilisateurs`, `ON DELETE CASCADE` |
| `salle_id` | INTEGER | FK vers `salles`, `ON DELETE CASCADE` |
| `date_reservation` | TEXT | NOT NULL, date valide |
| `heure_debut` | TEXT | NOT NULL, format `HH:MM` |
| `heure_fin` | TEXT | NOT NULL, format `HH:MM` |
| `statut` | TEXT | `confirmee` ou `annulee` |
| `date_creation` | TEXT | datetime locale par défaut |

Contraintes complémentaires :

- `CHECK (heure_debut < heure_fin)` ;
- index sur `(salle_id, date_reservation, statut)` ;
- index sur `(utilisateur_id, date_reservation)` ;
- index sur `(date_reservation, statut)`.

### 5.5 Triggers anti-chevauchement

Deux triggers complètent la vérification applicative :

- `trg_reservations_chevauchement_insert` ;
- `trg_reservations_chevauchement_update`.

Ils s'appliquent aux réservations confirmées et lèvent :

```sql
RAISE(ABORT, 'CONFLIT_RESERVATION')
```

lorsqu'une autre réservation confirmée de la même salle et de la même date vérifie :

```sql
existante.heure_debut < NEW.heure_fin
AND existante.heure_fin > NEW.heure_debut
```

Les inégalités strictes autorisent les créneaux consécutifs.

### 5.6 Données de démonstration

`database/seed.py` insère six salles, trois étudiants et un administrateur, puis
des réservations passées, en cours et futures calculées à partir de la date du
jour. Le mot de passe des comptes de démonstration est haché à l'insertion.

Le remplissage automatique n'a lieu que si la table `utilisateurs` est vide et si
`AUTO_SEED_DEMO_DATA` est actif. Les tests désactivent ce remplissage.

## 6. Cycle d'une requête

### 6.1 Affichage d'une page

1. Le navigateur appelle une URL.
2. Flask charge l'utilisateur depuis la session (`before_request`).
3. Le décorateur de rôle vérifie les droits si nécessaire.
4. La route appelle un service.
5. Le service appelle les repositories et retourne des objets métier.
6. La route transmet les données au template.
7. Jinja produit le HTML, qui référence le CSS et les scripts.
8. La connexion SQLite est fermée en fin de requête.

### 6.2 Création d'une réservation

1. L'étudiant soumet le formulaire `POST /reservations/nouvelle`.
2. La protection CSRF vérifie le jeton.
3. Le décorateur `student_required` vérifie le rôle.
4. Le service valide les champs (salle, date, heures, ouverture, futur).
5. Une transaction `BEGIN IMMEDIATE` est ouverte.
6. Le service vérifie que la salle existe et qu'elle est disponible.
7. `has_overlap()` recherche une réservation confirmée qui chevauche le créneau.
8. En l'absence de conflit, le repository insère la réservation.
9. Le trigger SQLite vérifie une dernière fois l'absence de chevauchement.
10. La transaction est validée.
11. La route redirige vers la page de confirmation.
12. En cas d'erreur, un message flash explique le refus et le formulaire est
    réaffiché avec les valeurs saisies.

### 6.3 Vérification asynchrone de disponibilité

1. Le script `availability.js` lit la salle, la date et les heures.
2. Il appelle `GET /api/disponibilite?salle_id=...&date=...&debut=...&fin=...`.
3. La route API valide les paramètres via le service.
4. Le service retourne `disponible`, `message` et `creneaux_occupes`.
5. Le script met à jour le bandeau de résultat et les puces de créneaux.
6. Une erreur 400/404 est affichée sans casser la page.

## 7. Sécurité

| Risque | Mesure |
|---|---|
| Injection SQL | Requêtes paramétrées, aucun SQL concaténé |
| Mots de passe volés | Hachage Werkzeug, jamais de mot de passe en clair |
| Accès non autorisé | Décorateurs de rôle et contrôle de propriété |
| CSRF | Jeton de session vérifié sur les méthodes modificatrices |
| Redirection ouverte | `safe_redirect_target` limite les destinations internes |
| Double réservation | Transaction immédiate + triggers SQLite |
| Énumération d'emails | Message de connexion générique |
| Fuite d'informations | 404 pour les réservations d'autres étudiants |
| Cookies | `HttpOnly`, `SameSite=Lax`, `Secure` configurable |
| XSS | Échappement Jinja par défaut, `textContent` en JS |

La clé `SECRET_KEY` par défaut est prévue pour le développement. En production,
elle doit être fournie par l'environnement et être longue et aléatoire.

## 8. Gestion des erreurs

Les exceptions métier sont traduites dans les routes :

- `ValidationError` → messages de formulaire ;
- `ConflictError` → message de conflit ;
- `NotFoundError` → 404 ;
- `BusinessError` → règle métier non satisfaite ;
- erreurs HTTP → pages d'erreur cohérentes.

Un gestionnaire global intercepte les codes 400, 403, 404, 405, 413 et 500 et
affiche un template commun avec un message adapté et un lien de retour.

## 9. Configuration

| Paramètre | Usage |
|---|---|
| `SECRET_KEY` | Signature de session et jetons CSRF |
| `DATABASE` | Chemin de la base SQLite |
| `AUTO_SEED_DEMO_DATA` | Remplissage initial |
| `CSRF_ENABLED` | Activation de la protection CSRF |
| `SESSION_COOKIE_HTTPONLY` | Protection du cookie de session |
| `SESSION_COOKIE_SAMESITE` | Politique SameSite |
| `SESSION_COOKIE_SECURE` | Cookie HTTPS uniquement |
| `LIBRARY_OPENING_TIME` | Heure d'ouverture des réservations |
| `LIBRARY_CLOSING_TIME` | Heure de fermeture |
| `MAX_CONTENT_LENGTH` | Limite de taille des formulaires (1 Mo) |
| `DEBUG` | Mode debug Flask |

La classe `TestingConfig` désactive le seed, CSRF et le debug pour les tests.

## 10. Front-end et design system

Le design repose sur :

- une palette `--ql-navy-950` à `--ql-blue-soft` ;
- une typographie Sora pour les titres, Inter pour le texte ;
- des cartes de salle colorées par thème (`room-theme-1` à `room-theme-6`) ;
- des composants réutilisables : `panel`, `stat-card`, `status-badge`,
  `availability-result`, `empty-state`, `booking-card` ;
- des points de rupture à 1200, 992, 768 et 576 px ;
- une navigation qui se replie en menu hamburger sur petit écran.

L'interface ne dépend pas de données fictives : les chiffres affichés proviennent
des services et de la base.

## 11. Tests

Les tests sont organisés par domaine :

- `tests/base.py` : application temporaire, comptes, salles et helpers ;
- `tests/test_auth.py` : comptes, sessions, rôles, CSRF ;
- `tests/test_rooms.py` : consultation et CRUD des salles ;
- `tests/test_reservations.py` : réservations, conflits, API, triggers.

Chaque test ouvre une base SQLite temporaire, désactive CSRF, crée ses données et
la supprime à la fin. Aucun test ne touche la base de démonstration.

## 12. Déploiement et évolutions

Le projet inclut désormais les éléments nécessaires à un déploiement public sur
Render :

- `wsgi.py` : point d'entrée WSGI (`app = create_app()`) ;
- `Procfile` et `render.yaml` : démarrage Gunicorn avec un seul worker et quatre
  threads, adapté aux limites d'écriture concurrente de SQLite ;
- `requirements.txt` : Flask, python-dotenv, Gunicorn (hors Windows), Waitress
  (Windows local) ;
- `.env.example` et `.python-version` (Python 3.14) ;
- configuration par variables d'environnement : `ENVIRONMENT=production`,
  `SECRET_KEY` obligatoire (aucune clé secrète dans le code), `FLASK_DEBUG=0`,
  `SESSION_COOKIE_SECURE=1` en HTTPS, `TRUST_PROXY_HEADERS=1` pour activer
  `ProxyFix` derrière le proxy Render ;
- en production, l'application refuse de démarrer sans `SECRET_KEY` et force
  `DEBUG=False` ;
- guide français complet : [`DEPLOYMENT.md`](../DEPLOYMENT.md).

L'application crée automatiquement le dossier et le schéma de la base SQLite au
démarrage. Sur l'offre gratuite de Render, le système de fichiers est éphémère :
la base de démonstration est recréée à chaque redémarrage. Une conservation réelle
des données SQLite nécessite un disque persistant payant
(`DATABASE_PATH=/var/data/quietlibrary.db`).

Points encore ouverts pour une exploitation réelle :

- limitation de débit sur la connexion ;
- politique de sauvegarde et surveillance de la base ;
- changement des mots de passe de démonstration avant ouverture au public ;
- emails transactionnels ;
- supervision et journaux structurés ;
- migration éventuelle vers PostgreSQL pour un usage multi-utilisateurs intensif.

L'architecture en couches permet de remplacer SQLite par un autre SGBD en
réécrivant principalement les repositories, sans modifier les vues ni les règles
métier.

## 13. Choix techniques et justifications

| Choix | Justification |
|---|---|
| Flask | Léger, lisible, adapté à un projet académique et à une architecture explicite |
| SQLite | Aucun serveur à installer, fichier unique, transactions et contraintes suffisantes |
| Sans ORM | Montrer la maîtrise du SQL, des jointures et des requêtes paramétrées |
| Bootstrap 5 | Base responsive solide, rapide à personnaliser |
| Blueprints | Découpage clair des domaines et des rôles |
| Services + repositories | Séparation testable entre métier et SQL |
| Triggers | Protection au niveau de la base, complémentaire au code |
| `unittest` | Standard Python, aucune dépendance supplémentaire |
| API JSON | Vérification de disponibilité fluide sans rechargement |

## 14. Conclusion

L'architecture retenue privilégie la clarté et la fiabilité. Chaque couche a une
responsabilité identifiable, les règles critiques sont vérifiées à plusieurs
niveaux et les tests automatisés protègent les parcours essentiels. Cette base est
suffisamment simple pour être expliquée à l'oral et suffisamment structurée pour
accueillir les évolutions décrites dans le rapport de réflexion.
