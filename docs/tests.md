# Stratégie et résultats de tests — QuietLibrary

Ce document présente la démarche de test, les cas couverts et les résultats réellement
obtenus. Il ne s'agit pas d'une estimation : la suite a été exécutée sur le projet
livré.

---

## 1. Objectifs des tests

Les tests poursuivent quatre buts :

1. vérifier les **règles métier critiques** (conflits, horaires, propriété,
   disponibilité) ;
2. vérifier les **parcours HTTP** (inscription, connexion, réservation, annulation,
   administration) ;
3. vérifier la **sécurité** (rôles, CSRF, hachage, confidentialité) ;
4. vérifier la **protection en base** contre les chevauchements, indépendamment de
   l'interface.

## 2. Stratégie

Le projet utilise une approche pragmatique, adaptée à un prototype académique :

| Niveau | Outil | Ce qui est vérifié |
|---|---|---|
| Tests d'intégration HTTP | `unittest` + client de test Flask | Routes, formulaires, sessions, rôles, redirections |
| Tests de logique métier | `unittest` + services/repositories | Validation, conflits, annulation, statistiques |
| Tests de la base | `sqlite3` direct | Contraintes, triggers, cascade, requêtes |
| Tests de l'API | Client Flask + JSON | Disponibilité, créneaux occupés, erreurs |
| Contrôle de fumée manuel | Client Flask + navigateur | Rendu des pages, cohérence visuelle, captures |
| Tests de charge | Non réalisés | Hors périmètre de cette version |

La suite ne lance pas de navigateur automatisé. Les parcours visuels ont été
contrôlés manuellement et par capture d'écran ; les comportements fonctionnels
sont couverts par les tests HTTP.

## 3. Environnement d'exécution

| Élément | Valeur |
|---|---|
| Système | Windows |
| Python | 3.14.3 |
| Flask | 3.1.3 |
| SQLite | module `sqlite3` de Python |
| Framework de test | `unittest` |
| Navigateur de vérification | Chrome / navigateur intégré |
| Date d'exécution | 16 décembre 2026 |

## 4. Isolation des tests

Chaque test hérite de `QuietLibraryTestCase` (`tests/base.py`) :

- création d'un dossier temporaire ;
- création d'une base SQLite dédiée ;
- `TESTING=True`, `DEBUG=False` ;
- `AUTO_SEED_DEMO_DATA=False` ;
- `CSRF_ENABLED=False` par défaut ;
- création de trois comptes (un administrateur, deux étudiants) ;
- création d'une salle de test ;
- suppression de la base et du dossier à la fin du test.

Ainsi, aucun test ne modifie la base de démonstration et les tests peuvent être
exécutés dans n'importe quel ordre.

### Commandes

```bash
python -m unittest discover -s tests -v
```

Pour un fichier précis :

```bash
python -m unittest tests.test_reservations -v
```

## 5. Résultat réel

Exécution complète du **16 décembre 2026** :

```text
Ran 44 tests in 78.083s

OK
```

Le journal brut est conservé dans [`test_results.txt`](test_results.txt).

### Répartition

| Fichier | Nombre de tests | Thèmes |
|---|---|---|
| `tests/test_auth.py` | 12 | Inscription, connexion, session, rôles, CSRF |
| `tests/test_rooms.py` | 11 | Consultation, ajout, modification, suppression, validations |
| `tests/test_reservations.py` | 21 | Réservation, conflits, annulation, API, trigger |
| **Total** | **44** | |

## 6. Détail des cas testés

### 6.1 Authentification et sécurité (`test_auth.py`)

| # | Test | Comportement vérifié | Résultat |
|---|---|---|---|
| A01 | Inscription valide | Compte créé, rôle étudiant, mot de passe haché, session non ouverte | OK |
| A02 | Email déjà utilisé | Refus, message explicite, aucun doublon | OK |
| A03 | Mots de passe différents | Refus, compte non créé | OK |
| A04 | Mot de passe trop simple | Refus sous 8 caractères, compte non créé | OK |
| A05 | Connexion valide | Session ouverte, tableau de bord accessible | OK |
| A06 | Mauvais mot de passe | Refus, message générique, pas de session | OK |
| A07 | Déconnexion | Session vidée, pages protégées inaccessibles | OK |
| A08 | Étudiant vers `/admin` | Réponse 403 | OK |
| A09 | Administrateur vers espace étudiant | Réponse 403 | OK |
| A10 | Administrateur vers son tableau de bord | Réponse 200 | OK |
| A11 | Visiteur vers réservation | Redirection vers `/connexion` | OK |
| A12 | CSRF absent puis valide | POST sans jeton rejeté en 400, POST avec jeton accepté | OK |

**Preuve de hachage :** le test compare le mot de passe stocké avec la valeur
d'origine, vérifie qu'ils sont différents, puis utilise `check_password_hash()`
pour confirmer la correspondance.

### 6.2 Salles (`test_rooms.py`)

| # | Test | Comportement vérifié | Résultat |
|---|---|---|---|
| S01 | Liste publique | Salle, localisation et statut affichés sans connexion | OK |
| S02 | Fiche détaillée | Nom, capacité et localisation présents | OK |
| S03 | Ajout par admin | Salle créée, capacité et statut corrects | OK |
| S04 | Ajout par étudiant | Réponse 403, aucune salle créée | OK |
| S05 | Modification | Nom, capacité et statut mis à jour | OK |
| S06 | Suppression sans réservation | Salle supprimée | OK |
| S07 | Suppression avec réservation active | Refus, salle et réservation conservées | OK |
| S08 | Suppression avec seulement une annulée | Suppression autorisée, réservation cascadée | OK |
| S09 | Capacité invalide | Refus avec message, aucune salle créée | OK |
| S10 | Nom déjà pris (casse différente) | Refus, aucune création | OK |
| S11 | Salle indisponible | Visible dans la liste, signalée, non réservable | OK |

### 6.3 Réservations (`test_reservations.py`)

| # | Test | Comportement vérifié | Résultat |
|---|---|---|---|
| R01 | Réservation d'une salle disponible | Réservation confirmée, propriétaire et horaires corrects | OK |
| R02 | Conflit partiel | Refus, une seule réservation en base | OK |
| R03 | Créneau identique | Refus | OK |
| R04 | Réservations consécutives | 09:00–10:00 puis 10:00–11:00 acceptées | OK |
| R05 | Début après la fin | Refus avec message sur l'ordre des heures | OK |
| R06 | Horaire hors ouverture | Refus avant 08:00 | OK |
| R07 | Date passée | Refus | OK |
| R08 | Salle indisponible | Refus | OK |
| R09 | Page de réservation | Les salles indisponibles ne sont pas proposées | OK |
| R10 | Annulation | Statut `annulee`, créneau libéré pour un autre étudiant | OK |
| R11 | Réservation annulée | Ne bloque pas un créneau identique | OK |
| R12 | Annulation d'un autre étudiant | Réservation introuvable pour l'attaquant, statut inchangé | OK |
| R13 | Annulation après début | Refus, réservation conservée | OK |
| R14 | « Mes réservations » | Seules les réservations de l'utilisateur apparaissent | OK |
| R15 | Confirmation d'un autre étudiant | Réponse 404 | OK |
| R16 | Réservations admin | Toutes les réservations et emails visibles ; étudiant refusé en 403 | OK |
| R17 | Annulation admin | Statut passé à `annulee` | OK |
| R18 | Filtre admin par statut | Seules les réservations annulées sont affichées | OK |
| R19 | API de disponibilité | Créneau libre, conflit et créneaux occupés corrects | OK |
| R20 | API avec paramètres invalides | Réponse 400 avec message | OK |
| R21 | Trigger SQLite | Insertion directe en chevauchement bloquée par `CONFLIT_RESERVATION` | OK |

## 7. Cas critiques expliqués

### 7.1 Anti double réservation

Le test R21 contourne volontairement le service et insère directement dans la
table `reservations`. Le trigger SQLite doit lever une `sqlite3.IntegrityError`
contenant `CONFLIT_RESERVATION`. C'est la preuve que la protection ne dépend pas
uniquement de l'interface ou des routes.

### 7.2 Réservations consécutives

Le test R04 vérifie explicitement qu'une réservation `09:00–10:00` et une
réservation `10:00–11:00` sont acceptées. Les comparaisons des triggers sont
strictes (`<` et `>`), ce qui autorise le contact aux bornes.

### 7.3 Annulation et libération du créneau

Le test R10 annule une réservation, se reconnecte avec un autre étudiant et
réserve le même créneau. La réservation annulée ne doit plus compter dans la
recherche de conflit.

### 7.4 Confidentialité

Les tests R12 et R15 vérifient qu'un étudiant ne peut ni annuler ni consulter la
confirmation d'une réservation appartenant à un autre. La réponse choisie est
`404` plutôt que `403`, afin de ne pas révéler l'existence de la réservation.

### 7.5 CSRF

Le test A12 active temporairement `CSRF_ENABLED=True`, envoie un POST sans jeton
et vérifie une réponse `400`, puis récupère un jeton depuis la page de connexion
et vérifie qu'il est accepté. Le mécanisme est donc testé dans les deux sens.

## 8. Contrôles de fumée

En complément des tests automatisés, les pages ont été parcourues avec le client
de test Flask et dans un navigateur :

| Page ou action | Résultat observé |
|---|---|
| `/` | 200, accueil rendu |
| `/salles` | 200, liste rendue |
| `/salles/<id>` | 200, fiche rendue |
| `/connexion`, `/inscription` | 200 |
| `/tableau-de-bord` sans session | 302 vers la connexion |
| `/admin` sans session | 302 vers la connexion |
| `/tableau-de-bord` avec étudiant | 200 |
| `/admin` avec étudiant | 403 |
| `/admin` avec administrateur | 200 |
| `/reservations/nouvelle` avec étudiant | 200 |
| `/reservations/nouvelle` avec administrateur | 403 |
| `/page-inconnue` | 404 avec page d'erreur |
| `/api/disponibilite` avec paramètres invalides | 400 JSON |
| `/api/disponibilite` avec salle inexistante | 404 JSON |

Les captures de l'accueil, des salles, de la fiche salle, de la connexion, de
l'inscription, du tableau de bord étudiant, du formulaire de réservation, de
« Mes réservations » et des écrans d'administration sont disponibles dans
`docs/screenshots/`.

### 8.1 Vérification du mode production et du pied de page

L'application a été lancée localement avec le serveur WSGI de production
**Waitress** (`wsgi:app`) et les variables `ENVIRONMENT=production`,
`FLASK_DEBUG=0`, `TRUST_PROXY_HEADERS=1` et une `SECRET_KEY` temporaire. Un script
HTTP réel (cookies et jetons CSRF compris) a exécuté **27 contrôles, tous
réussis** :

- pages publiques `/`, `/salles`, `/salles/1`, `/connexion`, `/inscription`,
  `/page-inexistante` (404) ;
- pages étudiantes `/tableau-de-bord`, `/reservations/nouvelle`,
  `/mes-reservations`, confirmation de réservation et refus `403` sur `/admin` ;
- pages administrateur `/admin`, `/admin/salles`, `/admin/salles/nouvelle`,
  `/admin/salles/1/modifier`, `/admin/reservations`, `/admin/etudiants` et refus
  `403` sur les pages étudiantes ;
- API `/api/disponibilite` en JSON ;
- présence sur **chaque page** d'un unique `<footer>` contenant exactement le texte
  visible : **Created by Fatima Ezzahra HIBAT ALLAH & Amira AIT EL KADI**.

Le démarrage en production sans `SECRET_KEY` a également été vérifié : il échoue
avec un message explicite, tandis que `FLASK_DEBUG=1` est ignoré
(`DEBUG=False`).

## 9. Ce qui n'est pas testé

- Tests de bout en bout dans un navigateur automatisé (Playwright, Selenium).
- Tests de charge, de montée en charge et de concurrence multi-processus.
- Audit d'accessibilité automatisé (WCAG).
- Envoi réel d'emails (fonctionnalité absente).
- Compatibilité avec plusieurs navigateurs et systèmes.
- Analyse de couverture de code chiffrée.
- Tests de sécurité intrusifs (fuzzing, scan de vulnérabilités).

Ces limites sont cohérentes avec le périmètre académique du prototype et sont
listées dans le rapport de réflexion.

## 10. Reproductibilité

```bash
# Se placer dans le dossier du projet
cd QuietLibrary

# Environnement virtuel
python -m venv .venv
.\.venv\Scripts\Activate.ps1     # Windows
# source .venv/bin/activate      # macOS / Linux

pip install -r requirements.txt

# Suite complète
python -m unittest discover -s tests -v
```

Les tests ne nécessitent aucune base préexistante et ne modifient pas
`instance/quietlibrary.db`.

## 11. Conclusion

Les 44 tests passent et couvrent les parcours fonctionnels et les règles de
sécurité les plus sensibles. Les cas critiques — conflit, réservations
consécutives, annulation, propriété, CSRF et trigger SQLite — sont vérifiés de
manière reproductible. La suite constitue un filet de sécurité utile pour les
évolutions futures. Le démarrage en mode production et l'affichage du pied de
page sur toutes les pages ont été contrôlés séparément (27 vérifications HTTP
réussies avec Waitress).
