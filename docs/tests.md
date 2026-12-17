# Stratégie et résultats de tests — QuietLibrary

Ce document présente la démarche de test, les cas couverts et les résultats réellement
obtenus. Il ne s'agit pas d'une estimation : la suite a été exécutée sur le projet
livré le 17 décembre 2026.

---

## 1. Objectifs des tests

Les tests poursuivent cinq buts :

1. vérifier les **règles métier critiques** (conflits, horaires, propriété,
   disponibilité) ;
2. vérifier les **parcours HTTP** (inscription, connexion, réservation, annulation,
   administration, changement et réinitialisation de mot de passe) ;
3. vérifier la **sécurité** (rôles, CSRF, hachage, confidentialité, limitation
   des tentatives, en-têtes HTTP, hôtes autorisés) ;
4. vérifier la **protection en base** contre les chevauchements, indépendamment de
   l'interface, ainsi que le mode WAL et les sauvegardes vérifiées ;
5. vérifier l'**exploitation** : sonde de santé, absence de dépendance à un CDN,
   structure d'accessibilité de base, test de charge local.

## 2. Stratégie

Le projet utilise une approche pragmatique, adaptée à un prototype académique :

| Niveau | Outil | Ce qui est vérifié |
|---|---|---|
| Tests d'intégration HTTP | `unittest` + client de test Flask | Routes, formulaires, sessions, rôles, redirections |
| Tests de logique métier | `unittest` + services/repositories | Validation, conflits, annulation, statistiques, mots de passe |
| Tests de la base | `sqlite3` direct | Contraintes, triggers, cascade, mode WAL, sauvegardes |
| Tests de l'API | Client Flask + JSON | Disponibilité, créneaux occupés, erreurs |
| Tests de sécurité applicative | Client Flask + limiteur unitaire | En-têtes/CSP, HSTS, hôtes autorisés, limitation de connexion, 429 |
| Contrôle de fumée HTTP | `scripts/smoke_test.py` (bibliothèque standard) | Site local ou déployé : pages, en-têtes, santé, parcours, sauvegarde |
| Test de charge | `scripts/load_test.py` (bibliothèque standard) | Débit, latences, taux de succès HTTP |
| Contrôle d'accessibilité | `scripts/accessibility_check.py` | Langue, titre, lien d'évitement, labels, `alt`, noms de boutons, `id` uniques |

La suite ne lance pas de navigateur automatisé. Les parcours visuels ont été
contrôlés manuellement et par capture d'écran ; les comportements fonctionnels
sont couverts par les tests HTTP. Le contrôle d'accessibilité reste basique et ne
remplace pas un audit RGAA/WCAG complet.

## 3. Environnement d'exécution

| Élément | Valeur |
|---|---|
| Système | Windows |
| Python | 3.14.3 |
| Flask | 3.1.3 |
| SQLite | module `sqlite3` de Python |
| Framework de test | `unittest` |
| Intégration continue | GitHub Actions (`ubuntu-latest`, Python 3.10 et 3.13) |
| Serveur de vérification production | Waitress (local), PythonAnywhere (en ligne) |
| Date d'exécution | 17 décembre 2026 |

## 4. Isolation des tests

Chaque test hérite de `QuietLibraryTestCase` (`tests/base.py`) :

- création d'un dossier temporaire ;
- création d'une base SQLite dédiée ;
- `TESTING=True`, `DEBUG=False` ;
- `AUTO_SEED_DEMO_DATA=False` ;
- `CSRF_ENABLED=False` par défaut ;
- `LOG_TO_FILE=False`, `LOG_LEVEL="ERROR"` ;
- `TRUSTED_HOSTS=None` ;
- création de trois comptes (un administrateur, deux étudiants) ;
- création d'une salle de test ;
- suppression de la base et du dossier à la fin du test.

Ainsi, aucun test ne modifie la base de démonstration et les tests peuvent être
exécutés dans n'importe quel ordre. Le compteur de limitation de connexion est
attaché à chaque instance d'application : chaque test repart d'un compteur vide.

### Commandes

```bash
python -m unittest discover -s tests -v
```

Pour un fichier précis :

```bash
python -m unittest tests.test_security -v
```

## 5. Résultat réel

Exécution complète du **17 décembre 2026** :

```text
Ran 73 tests in 53.298s

OK
```

Le journal brut est conservé dans [`test_results.txt`](test_results.txt).

### Répartition

| Fichier | Nombre de tests | Thèmes |
|---|---|---|
| `tests/test_auth.py` | 12 | Inscription, connexion, session, rôles, CSRF |
| `tests/test_rooms.py` | 11 | Consultation, ajout, modification, suppression, validations |
| `tests/test_reservations.py` | 21 | Réservation, conflits, annulation, API, trigger |
| `tests/test_security.py` | 10 | En-têtes/CSP, HSTS, hôtes, `/healthz`, 404, assets locaux, accessibilité, limitation de connexion |
| `tests/test_accounts.py` | 10 | Changement de mot de passe, réinitialisation par l'administrateur |
| `tests/test_operations.py` | 9 | WAL, sauvegarde, rétention, CLI, téléchargement admin |
| **Total** | **73** | |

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

### 6.4 Sécurité et exploitation (`test_security.py`)

| # | Test | Comportement vérifié | Résultat |
|---|---|---|---|
| Séc01 | En-têtes de sécurité | `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy`, `Permissions-Policy`, `COOP` et CSP `default-src 'self'` présents | OK |
| Séc02 | HSTS en production HTTPS | Pas de HSTS en HTTP ; `Strict-Transport-Security` et `upgrade-insecure-requests` en production HTTPS | OK |
| Séc03 | Hôtes autorisés | `Host` autorisé accepté (200), hôte étranger refusé (400) | OK |
| Séc04 | Assets locaux sans CDN | Aucune URL CDN dans la page ; chaque `/static/...` référencé répond 200 ; `fonts.css` pointe vers les polices locales | OK |
| Séc05 | Sonde `/healthz` | JSON `{"status":"ok","database":"ok"}` en 200 avec `Cache-Control: no-store` | OK |
| Séc06 | Accessibilité de base | `<html lang="fr">`, lien d'évitement, `aria-current="page"` présents | OK |
| Séc07 | Page 404 | Statut 404, gabarit commun, mentions de pied de page, aucun ancien nom | OK |
| Séc08 | Blocage après 5 échecs | 5 mauvais mots de passe → 429, `Retry-After`, même le bon mot de passe est refusé pendant le verrouillage | OK |
| Séc09 | Remise à zéro après succès | 4 échecs, connexion réussie, puis 4 nouveaux échecs ne bloquent pas | OK |
| Séc10 | Limiteur unitaire | Compteur à 2 essais, verrouillage 30 s, expiration à l'horloge simulée | OK |

### 6.5 Comptes et mots de passe (`test_accounts.py`)

| # | Test | Comportement vérifié | Résultat |
|---|---|---|---|
| C01 | Visiteur sur `/compte/mot-de-passe` | Redirection 302 vers la connexion | OK |
| C02 | Page connectée | 200 et titre « Changer mon mot de passe » | OK |
| C03 | Mot de passe actuel incorrect | Refus, hash inchangé | OK |
| C04 | Nouveau mot de passe trop simple | Refus avec message sur les 8 caractères minimum | OK |
| C05 | Confirmation différente | Refus avec message | OK |
| C06 | Nouveau identique à l'actuel | Refus avec message | OK |
| C07 | Changement valide | Message de succès, session vidée, ancien mot de passe refusé, nouveau accepté | OK |
| C08 | Réinitialisation admin | Mot de passe temporaire affiché, ancien refusé, temporaire accepté | OK |
| C09 | Étudiant tente une réinitialisation | 403, mot de passe de la cible inchangé | OK |
| C10 | Admin cible un administrateur | Refus « Étudiant introuvable », hash inchangé | OK |

### 6.6 Sauvegardes et exploitation (`test_operations.py`)

| # | Test | Comportement vérifié | Résultat |
|---|---|---|---|
| O01 | Mode WAL | `PRAGMA journal_mode` renvoie `wal` | OK |
| O02 | Sauvegarde complète | Fichier créé, `PRAGMA integrity_check` à `ok`, 3 utilisateurs et 1 salle présents | OK |
| O03 | Rétention | 3 sauvegardes créées, `--keep 2` en supprime 1 et en conserve 2 | OK |
| O04 | Base absente | `create_backup` lève `FileNotFoundError` | OK |
| O05 | CLI nominale | Code 0, message « Sauvegarde créée », fichier présent | OK |
| O06 | CLI base absente | Code 1, message d'erreur sur la sortie standard d'erreur | OK |
| O07 | Téléchargement par visiteur | Redirection 302 vers la connexion | OK |
| O08 | Téléchargement par étudiant | Réponse 403 | OK |
| O09 | Téléchargement par admin | 200, type SQLite, `Content-Disposition` en pièce jointe, en-tête `SQLite format 3` valide | OK |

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

### 7.6 Limitation des tentatives de connexion

Les tests Séc08 et Séc09 passent par les routes HTTP réelles : quatre échecs
laissent le formulaire réaffiché, le cinquième déclenche un `429` avec
`Retry-After`, et le bon mot de passe reste refusé pendant le verrouillage. Après
une connexion réussie, le compteur est effacé. Le test Séc10 isole le composant
`LoginRateLimiter` avec une horloge simulée pour vérifier l'expiration sans
attendre 15 minutes.

Le stockage étant en mémoire du processus, les tests vérifient le comportement
d'une instance unique — ce qui correspond au déploiement PythonAnywhere
(virtualenv unique, un processus WSGI).

### 7.7 Sauvegarde vérifiée et rétention

Le test O02 ne se contente pas de vérifier que le fichier existe : il l'ouvre
avec `sqlite3` et exécute `PRAGMA integrity_check`, puis recompte les lignes
métier. Les tests O05 et O06 couvrent l'interface en ligne de commande
(`python -m database.backup`) et ses codes de sortie. Le test O09 vérifie que la
route admin renvoie un vrai fichier SQLite en pièce jointe, et non une page HTML.

### 7.8 CSP et ressources locales

Le test Séc04 analyse le HTML rendu, vérifie l'absence de `cdn.jsdelivr.net`,
`fonts.googleapis.com` et `fonts.gstatic.com`, puis demande chaque ressource
`/static/...` référencée et contrôle une réponse 200 non vide. La CSP peut donc
rester strictement limitée à `'self'`, sans exception CDN.

## 8. Contrôles hors suite unitaire

### 8.1 Contrôle de fumée HTTP (`scripts/smoke_test.py`)

L'application a été lancée localement avec le serveur WSGI de production
**Waitress** (`wsgi:app`) et les variables `ENVIRONMENT=production`,
`FLASK_DEBUG=0`, `AUTO_SEED_DEMO_DATA=1`, `TRUSTED_HOSTS=127.0.0.1,localhost`
et une `SECRET_KEY` temporaire. Le script `scripts/smoke_test.py` a exécuté
**34 contrôles, tous réussis** :

- pages publiques `/`, `/salles`, `/connexion`, `/inscription` : statut 200,
  pied de page **Created by Fatima Ezzahra HIBAT ALLAH**, absence de l'ancien
  nom « Amira », absence de CDN, CSP et `X-Content-Type-Options` présents ;
- `/healthz` : 200 et JSON `{"status":"ok","database":"ok"}` ;
- page inexistante : 404 avec gabarit complet et pied de page ;
- connexion étudiante : tableau de bord, page de changement de mot de passe
  accessible, `/admin` refusé en 403, déconnexion ;
- connexion administrateur : tableau de bord, liste des étudiants, téléchargement
  d'une sauvegarde SQLite valide, déconnexion.

Le même script, sans modification de données, peut viser le site en ligne :

```powershell
.\.venv\Scripts\python.exe scripts\smoke_test.py --base-url https://quietlibrary.pythonanywhere.com
```

### 8.2 Test de charge local (`scripts/load_test.py`)

Premier palier réalisé contre Waitress en local (`--threads=8`), page d'accueil :

```text
URL              : http://127.0.0.1:5003/
Requêtes         : 200 (concurrence 10)
Durée totale     : 0.82 s
Débit            : 243.7 req/s
Latence moyenne  : 37.4 ms
Latence médiane  : 31.4 ms
Latence p95      : 68.8 ms
Latence p99      : 173.0 ms
Latence max      : 188.4 ms
Codes HTTP       : 200=200
Succès HTTP 200  : 200/200 (100.0 %)
```

Ce résultat mesure une page publique en lecture sur un poste local ; il ne
préjuge pas des performances de l'offre gratuite PythonAnywhere (CPU partagé,
démarrage à froid) ni d'une charge d'écriture concurrente.

### 8.3 Contrôle d'accessibilité de base (`scripts/accessibility_check.py`)

Sur `/`, `/salles`, `/connexion` et `/inscription` : aucun problème détecté
(langue française, titre non vide, lien d'évitement, labels associés aux champs,
`alt` sur les images, noms accessibles des boutons, identifiants uniques).

```text
[OK] / : aucun problème détecté
[OK] /salles : aucun problème détecté
[OK] /connexion : aucun problème détecté
[OK] /inscription : aucun problème détecté

Résultat : OK sur 4 page(s).
```

### 8.4 Vérification manuelle du mode production

Le démarrage en production sans `SECRET_KEY` échoue avec un message explicite,
tandis que `FLASK_DEBUG=1` est ignoré (`DEBUG=False`). Un avertissement est
journalisé lorsque `AUTO_SEED_DEMO_DATA` est actif en production. En HTTPS, HSTS
et `upgrade-insecure-requests` sont ajoutés ; en HTTP local, HSTS est absent pour
ne pas bloquer le navigateur.

### 8.5 Captures

Les captures de l'accueil, des salles, de la fiche salle, de la connexion, de
l'inscription, du tableau de bord étudiant, du formulaire de réservation, de
« Mes réservations » et des écrans d'administration sont disponibles dans
`docs/screenshots/`.

## 9. Ce qui n'est pas testé

- Tests de bout en bout dans un navigateur automatisé (Playwright, Selenium).
- Audit d'accessibilité automatisé complet (RGAA/WCAG, lecteur d'écran).
- Charge prolongée, montée en charge et concurrence multi-processus.
- Limitation de connexion partagée entre plusieurs processus ou serveurs.
- Envoi réel d'emails (fonctionnalité absente).
- Restauration complète d'une sauvegarde dans un scénario de sinistre (la copie
  et son intégrité sont vérifiées, pas la procédure de restauration complète).
- Compatibilité avec plusieurs navigateurs et systèmes.
- Analyse de couverture de code chiffrée.
- Tests de sécurité intrusifs (fuzzing, scan de vulnérabilités).

Ces limites sont cohérentes avec le périmètre académique du prototype et sont
listées dans le README et le rapport de réflexion.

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

# Contrôle de fumée contre un serveur déjà lancé
python scripts/smoke_test.py --base-url http://127.0.0.1:8000

# Test de charge local
python scripts/load_test.py --url http://127.0.0.1:8000/ --requests 200 --concurrency 10

# Contrôle d'accessibilité de base
python scripts/accessibility_check.py --base-url http://127.0.0.1:8000

# Sauvegarde vérifiée
python -m database.backup --output backups --keep 14
```

Les tests ne nécessitent aucune base préexistante et ne modifient pas
`instance/quietlibrary.db`. Le contrôle de fumée et le test de charge supposent
un serveur déjà démarré ; le contrôle de fumée ne crée ni ne modifie aucune
donnée.

## 11. Intégration continue

Le fichier `.github/workflows/tests.yml` exécute la suite complète à chaque
`push` sur `main`, à chaque `pull_request` et manuellement
(`workflow_dispatch`), sur `ubuntu-latest` avec Python 3.10 et Python 3.13. Les
dépendances sont installées depuis `requirements.txt`, puis la commande
`python -m unittest discover -s tests -v` est lancée.

## 12. Conclusion

Les **73 tests passent** et couvrent les parcours fonctionnels, les règles de
sécurité les plus sensibles, les mots de passe, la limitation des tentatives, les
sauvegardes et les en-têtes HTTP. Les cas critiques — conflit, réservations
consécutives, annulation, propriété, CSRF, trigger SQLite, 429 et sauvegarde
vérifiée — sont vérifiés de manière reproductible.

En complément, le contrôle de fumée a validé **34/34** contrôles HTTP en mode
production locale, le test de charge a obtenu **200/200** réponses HTTP 200, et le
contrôle d'accessibilité de base n'a signalé aucun problème sur les quatre pages
publiques testées. La suite constitue un filet de sécurité utile
pour les évolutions futures.
