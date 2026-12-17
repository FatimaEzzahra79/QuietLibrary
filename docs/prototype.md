# Prototype et extraits de code — QuietLibrary

Ce document présente le prototype livré, les parcours couverts et quelques
extraits significatifs du code. Il sert de support de démonstration et de point
d'entrée pour comprendre l'implémentation.

> Conformément à la consigne, aucun diagramme UML n'est inclus. Les diagrammes de
> cas d'utilisation, de classes et de séquence seront produits séparément.

---

## 1. Ce que couvre le prototype

Le prototype est une application Flask complète, exécutable localement, avec :

- un site public de consultation ;
- des comptes étudiants et administrateur ;
- un parcours de réservation complet ;
- un back-office de gestion ;
- une base SQLite créée automatiquement (mode WAL) ;
- 73 tests automatisés ;
- des données de démonstration réalistes.

### Comptes de démonstration

| Rôle | Email | Mot de passe |
|---|---|---|
| Administrateur | `admin@quietlibrary.fr` | `Admin123!` |
| Étudiant | `etudiant@quietlibrary.fr` | `Etudiant123!` |

### Lancement rapide

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```

Puis ouvrir <http://127.0.0.1:5000>.

## 2. Aperçu visuel

### Accueil

![Accueil QuietLibrary](screenshots/accueil.png)

### Fiche d'une salle

![Fiche de la salle Silencieuse](screenshots/salle_detail.png)

### Tableau de bord étudiant

![Tableau de bord étudiant](screenshots/etudiant_tableau_de_bord.png)

### Tableau de bord administrateur

![Tableau de bord administrateur](screenshots/admin_tableau_de_bord.png)

Les autres captures sont disponibles dans `docs/screenshots/` :

| Fichier | Contenu |
|---|---|
| `salles.png` | Liste des salles |
| `connexion.png` | Page de connexion |
| `inscription.png` | Page d'inscription |
| `reservation_form.png` | Formulaire de réservation |
| `mes_reservations.png` | Réservations de l'étudiant |
| `admin_salles.png` | Gestion des salles |
| `admin_reservations.png` | Gestion des réservations |

## 3. Parcours de démonstration

### 3.1 Parcours visiteur

1. Ouvrir `/`.
2. Cliquer sur « Consulter les salles ».
3. Rechercher une salle par nom ou localisation.
4. Ouvrir la fiche d'une salle.
5. Choisir une date et un créneau, puis vérifier la disponibilité.

### 3.2 Parcours étudiant

1. Se connecter avec `etudiant@quietlibrary.fr` / `Etudiant123!`.
2. Observer le tableau de bord et les prochains créneaux.
3. Cliquer sur « Réserver une salle ».
4. Choisir une salle, une date et un horaire libre.
5. Vérifier la disponibilité, puis confirmer.
6. Observer la page de confirmation.
7. Retrouver la réservation dans « Mes réservations ».
8. Annuler la réservation et vérifier que le créneau est de nouveau disponible.

### 3.3 Parcours administrateur

1. Se déconnecter, puis se connecter avec `admin@quietlibrary.fr` / `Admin123!`.
2. Observer le tableau de bord, les statistiques et les réservations du jour.
3. Ajouter une salle, la modifier, puis tenter de la supprimer.
4. Consulter toutes les réservations et appliquer un filtre.
5. Annuler une réservation future.
6. Consulter la liste des étudiants.
7. Vérifier qu'un compte étudiant ne peut pas accéder à `/admin`.

## 4. Structure du code

```text
app/
├── __init__.py          # fabrique Flask
├── security.py          # CSRF et décorateurs de rôle
├── validators.py        # validation des formulaires
├── models/              # objets métier et exceptions
├── repositories/        # SQL
├── services/            # règles métier
├── routes/              # blueprints
├── templates/           # Jinja2
└── static/              # CSS, JS, logo
database/
├── database.py          # connexion et transactions
├── schema.sql           # tables, contraintes, triggers
└── seed.py              # données de démonstration
tests/                   # 73 tests unittest
docs/                    # documentation et captures
```

## 5. Extraits de code

### 5.1 Fabrique d'application

`app/__init__.py` construit l'application et branche les dépendances :

```python
def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    database_path = Path(app.config["DATABASE"])
    database_path.parent.mkdir(parents=True, exist_ok=True)

    database.init_db(app)
    if app.config.get("AUTO_SEED_DEMO_DATA") and not app.config.get("TESTING"):
        seed_demo_data(database_path)
    database.init_app(app)

    from app import security
    security.init_app(app)

    from app.routes import admin, api, auth, main, reservations, rooms, student
    app.register_blueprint(main.bp)
    app.register_blueprint(auth.bp)
    # ... autres blueprints
    return app
```

Cette fabrique permet aux tests de fournir une base temporaire et de désactiver
le seed ou CSRF sans toucher au code de production.

### 5.2 Transaction et création d'une réservation

`app/services/reservation_service.py` vérifie la salle, le conflit et insère dans
la même transaction :

```python
with transaction() as connection:
    room = room_repository.get_by_id(data["salle_id"], connection)
    if room is None:
        raise NotFoundError("La salle sélectionnée est introuvable.")
    if not room.is_available:
        raise BusinessError(
            "Cette salle est actuellement indisponible et ne peut pas "
            "être réservée. Choisissez une autre salle."
        )

    if reservation_repository.has_overlap(
        salle_id=data["salle_id"],
        date_reservation=data["date_reservation"],
        heure_debut=data["heure_debut"],
        heure_fin=data["heure_fin"],
        connection=connection,
    ):
        raise ConflictError(CONFLICT_MESSAGE)

    try:
        reservation_id = reservation_repository.create(
            utilisateur_id=user_id,
            salle_id=data["salle_id"],
            date_reservation=data["date_reservation"],
            heure_debut=data["heure_debut"],
            heure_fin=data["heure_fin"],
            connection=connection,
        )
    except sqlite3.IntegrityError as exc:
        if "CONFLIT_RESERVATION" in str(exc):
            raise ConflictError(CONFLICT_MESSAGE) from exc
        raise BusinessError(
            "La réservation n'a pas pu être enregistrée. "
            "Vérifiez les informations saisies."
        ) from exc
```

La transaction est ouverte par `database.database.transaction()` avec
`BEGIN IMMEDIATE`.

### 5.3 Trigger SQLite anti-chevauchement

`database/schema.sql` :

```sql
CREATE TRIGGER IF NOT EXISTS trg_reservations_chevauchement_insert
BEFORE INSERT ON reservations
WHEN NEW.statut = 'confirmee'
BEGIN
    SELECT RAISE(ABORT, 'CONFLIT_RESERVATION')
    WHERE EXISTS (
        SELECT 1
        FROM reservations AS existante
        WHERE existante.salle_id = NEW.salle_id
          AND existante.date_reservation = NEW.date_reservation
          AND existante.statut = 'confirmee'
          AND existante.heure_debut < NEW.heure_fin
          AND existante.heure_fin > NEW.heure_debut
    );
END;
```

Un trigger équivalent existe pour les mises à jour. Les comparaisons strictes
autorisent les créneaux consécutifs.

### 5.4 Contrôle de rôle

`app/security.py` :

```python
def student_required(view):
    """Réserve une vue aux étudiants connectés."""

    @wraps(view)
    def wrapped_view(**kwargs):
        user: User | None = g.get("user")
        if user is None:
            flash("Veuillez vous connecter pour accéder à cette page.", "warning")
            next_url = request.full_path.rstrip("?")
            return redirect(url_for("auth.login", next=next_url))
        if not user.is_student:
            abort(403)
        return view(**kwargs)

    return wrapped_view
```

Le décorateur `admin_required` suit le même principe pour les routes
d'administration.

### 5.5 Protection CSRF

Le jeton est généré dans la session et vérifié avant chaque requête
modificatrice :

```python
def protect_csrf() -> None:
    """Vérifie le jeton CSRF de toutes les requêtes modificatrices."""
    if not current_app.config.get("CSRF_ENABLED", True):
        return
    if request.method not in METHODES_PROTEGEES:
        return

    expected = session.get("csrf_token")
    submitted = request.form.get("csrf_token") or request.headers.get(
        "X-CSRF-Token", ""
    )
    if not expected or not submitted or not hmac.compare_digest(
        str(expected), str(submitted)
    ):
        abort(
            400,
            description=(
                "Jeton de sécurité absent, invalide ou expiré. "
                "Rechargez la page puis recommencez."
            ),
        )
```

### 5.6 API de disponibilité

`app/routes/api.py` :

```python
@bp.get("/api/disponibilite")
def availability():
    try:
        resultat = reservation_service.check_availability(request.args)
    except ValidationError as error:
        return jsonify({
            "erreur": "Paramètres invalides.",
            "messages": error.messages,
        }), 400
    except NotFoundError as error:
        return jsonify({"erreur": str(error)}), 404

    return jsonify(resultat)
```

Le service retourne notamment :

```json
{
  "disponible": true,
  "message": "Ce créneau est disponible. Vous pouvez poursuivre la réservation.",
  "creneaux_occupes": [
    {"debut": "09:00", "fin": "10:00"}
  ]
}
```

### 5.7 Vérification asynchrone côté navigateur

`app/static/js/availability.js` :

```javascript
const requestAvailability = async function (params) {
    const response = await fetch(apiUrl + "?" + params.toString(), {
        headers: { Accept: "application/json" },
        credentials: "same-origin"
    });
    const data = await response.json().catch(function () {
        return {};
    });
    if (!response.ok) {
        const messages = data.messages || [data.erreur || "La vérification a échoué."];
        throw new Error(messages.join(" "));
    }
    return data;
};
```

Les résultats sont affichés avec des éléments créés en JavaScript, sans injecter
de HTML non maîtrisé.

### 5.8 Test du trigger

`tests/test_reservations.py` :

```python
def test_trigger_sqlite_bloque_un_chevauchement_direct(self):
    self.create_reservation(
        user_id=self.student.id,
        reservation_date=future_date(),
        start="09:00",
        end="10:00",
    )
    connection = connect_database(self.database_path)
    try:
        with self.assertRaises(sqlite3.IntegrityError) as context:
            connection.execute(
                """
                INSERT INTO reservations
                    (utilisateur_id, salle_id, date_reservation,
                     heure_debut, heure_fin, statut)
                VALUES (?, ?, ?, ?, ?, 'confirmee')
                """,
                (
                    self.other_student.id,
                    self.room.id,
                    future_date(),
                    "09:30",
                    "10:30",
                ),
            )
        self.assertIn("CONFLIT_RESERVATION", str(context.exception))
    finally:
        connection.close()
    self.assertEqual(self.count("reservations"), 1)
```

## 6. Routes principales

| Méthode | URL | Accès | Rôle |
|---|---|---|---|
| GET | `/` | Public | Accueil |
| GET | `/salles` | Public | Liste des salles |
| GET | `/salles/<id>` | Public | Fiche salle |
| GET/POST | `/inscription` | Public | Création de compte |
| GET/POST | `/connexion` | Public | Connexion |
| POST | `/deconnexion` | Connecté | Déconnexion |
| GET | `/tableau-de-bord` | Étudiant | Tableau de bord |
| GET/POST | `/reservations/nouvelle` | Étudiant | Réservation |
| GET | `/reservations/<id>/confirmation` | Étudiant propriétaire | Confirmation |
| GET | `/mes-reservations` | Étudiant | Liste personnelle |
| POST | `/reservations/<id>/annuler` | Étudiant propriétaire | Annulation |
| GET | `/admin` | Administrateur | Tableau de bord admin |
| GET/POST | `/admin/salles/nouvelle` | Administrateur | Ajout d'une salle |
| GET/POST | `/admin/salles/<id>/modifier` | Administrateur | Modification |
| POST | `/admin/salles/<id>/supprimer` | Administrateur | Suppression |
| GET | `/admin/reservations` | Administrateur | Toutes les réservations |
| POST | `/admin/reservations/<id>/annuler` | Administrateur | Annulation |
| GET | `/admin/etudiants` | Administrateur | Liste des étudiants |
| GET | `/api/disponibilite` | Public | Disponibilité JSON |

## 7. Résultats réels des tests

Commande :

```bash
python -m unittest discover -s tests -v
```

Extrait du journal :

```text
test_inscription_valide_cree_un_compte_et_hash_le_mot_de_passe ... ok
test_post_sans_jeton_csrf_est_rejete ... ok
test_deux_reservations_consecutives_autorisees ... ok
test_annulation_libere_le_creneau ... ok
test_trigger_sqlite_bloque_un_chevauchement_direct ... ok
...
----------------------------------------------------------------------
Ran 73 tests in 53.298s

OK
```

Le journal complet est dans `docs/test_results.txt`.

## 8. Ce que le prototype ne fait pas

- Il n'envoie pas d'email.
- La réinitialisation en libre-service par email n'existe pas : l'étudiant connecté
  peut changer son mot de passe et l'administrateur peut réinitialiser un compte
  étudiant.
- Il n'expose pas d'API CRUD complète pour les développeurs.
- Il ne propose pas de réservation récurrente ni de liste d'attente.
- Il est déployé sur PythonAnywhere à l'adresse
  <https://quietlibrary.pythonanywhere.com> (guide
  `DEPLOYMENT_PYTHONANYWHERE.md`) ; le guide Render reste une variante.
- Il ne contient pas de diagrammes UML.

Ces limites sont assumées et documentées. Le prototype se concentre sur le
parcours de réservation, la fiabilité des créneaux et la séparation des rôles.

## 9. Conclusion

Le prototype illustre un produit fonctionnel de bout en bout, avec une interface
soignée, une architecture explicite et des tests reproductibles. Les extraits
ci-dessus montrent les points techniques essentiels : fabrique d'application,
transaction, trigger, contrôle de rôle, CSRF et vérification asynchrone. Ils
peuvent servir de support à la soutenance ou à une démonstration guidée.
