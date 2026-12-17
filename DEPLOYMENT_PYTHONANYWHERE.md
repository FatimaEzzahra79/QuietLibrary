# Déploiement gratuit sans carte — PythonAnywhere

Ce guide permet d'obtenir une **vraie URL publique HTTPS** pour QuietLibrary
sans carte bancaire, avec l'offre **Beginner (gratuite)** de PythonAnywhere.

- URL publique : **<https://quietlibrary.pythonanywhere.com>**
- Compte PythonAnywhere : `quietlibrary` (offre Beginner gratuite)
- Flask + SQLite fonctionnent ;
- la base SQLite est **persistante** (conservée sur le disque) ;
- aucun secret n'est stocké dans le code ni dans Git ;
- aucune carte bancaire n'est demandée.

> **État actuel : le site est en ligne** à l'adresse
> <https://quietlibrary.pythonanywhere.com>. Le compte, le virtualenv
> `quietlibrary` (Python 3.13) et le fichier WSGI sont déjà configurés. Les étapes
> ci-dessous servent de référence pour recréer le déploiement ou le mettre à jour.
> La suite compte **73 tests `OK`** et le site a passé **34 contrôles HTTP** avec
> `scripts/smoke_test.py`.

---

## 1. Fichiers fournis

| Fichier | Emplacement | Rôle |
|---|---|---|
| `QuietLibrary_pythonanywhere.zip` | `C:\Users\hp\Desktop\QuietLibrary\QuietLibrary_pythonanywhere.zip` | Archive complète du projet à téléverser (sans `.venv`, `.git`, `instance`, secrets) |
| `pythonanywhere_wsgi.py` | `C:\Users\hp\Desktop\QuietLibrary\FichiersQuietLibrary\pythonanywhere_wsgi.py` | Contenu à copier dans le fichier WSGI de PythonAnywhere |
| `DEPLOYMENT_PYTHONANYWHERE.md` | projet | Ce guide |

L'archive contient le code, les tests, les scripts, les ressources statiques
locales (Bootstrap, icônes, polices) et la documentation. Elle **ne contient
pas** `instance/` (base locale), `.venv/`, `.git/`, `.env`, les sauvegardes ni
de clé secrète : la base et la clé seront créées automatiquement sur
PythonAnywhere. Lors d'une mise à jour, l'extraction ne remplace donc pas la
base `instance/quietlibrary.db` déjà en place.

---

## 2. Créer le compte PythonAnywhere

1. Ouvrir <https://www.pythonanywhere.com/registration/register/beginner/>.
2. Choisir un **username** (il fera partie de l'URL publique, par exemple
   `fatima-ql` → `https://fatima-ql.pythonanywhere.com`).
3. Créer le compte **Beginner** gratuit (pas de carte bancaire).
4. Se connecter au tableau de bord : <https://www.pythonanywhere.com/user/>.

---

## 3. Téléverser et extraire le projet

1. Dans PythonAnywhere, ouvrir l'onglet **Files**.
2. Aller dans le dossier personnel `/home/<username>/`.
3. Cliquer sur **Upload a file** et choisir :
   `C:\Users\hp\Desktop\QuietLibrary\QuietLibrary_pythonanywhere.zip`.
4. Attendre la fin de l'upload (environ 3 Mo).
5. Ouvrir l'onglet **Consoles** → **Bash** (nouvelle console).
6. Exécuter :

```bash
cd ~
python3 -m zipfile -e QuietLibrary_pythonanywhere.zip QuietLibrary
ls QuietLibrary
```

Tu dois voir `app`, `database`, `docs`, `tests`, `wsgi.py`, `config.py`,
`requirements.txt`, `pythonanywhere_wsgi.py`, etc.

> Si la commande `unzip` est disponible, `unzip -q QuietLibrary_pythonanywhere.zip -d QuietLibrary`
> fonctionne aussi. La commande `python3 -m zipfile` fonctionne toujours.

---

## 4. Créer l'environnement virtuel et installer les dépendances

Toujours dans la console Bash :

```bash
mkvirtualenv --python=/usr/bin/python3.13 quietlibrary
pip install --upgrade pip
cd ~/QuietLibrary
pip install -r requirements.txt
```

Le prompt doit afficher `(quietlibrary)`.

> Si `/usr/bin/python3.13` n'existe pas, liste les versions disponibles avec
> `ls /usr/bin/python3*` et utilise par exemple `/usr/bin/python3.12`. Note la
> version choisie : elle devra être identique à l'étape suivante.

Vérification rapide (optionnelle) :

```bash
cd ~/QuietLibrary
python -c "import wsgi; print('QuietLibrary OK')"
```

Cela crée aussi la base `instance/quietlibrary.db` avec les données de
démonstration si elle est vide.

---

## 5. Configurer l'application web

1. Dans PythonAnywhere, ouvrir l'onglet **Web**.
2. Cliquer sur **Add a new web app**.
3. Choisir **Manual configuration** (et **non** « Flask », qui créerait une
   application vide).
4. Choisir la **même version Python** que le virtualenv (Python 3.13 en
   général), puis valider.

Renseigner ensuite les champs de la page **Web** :

| Champ | Valeur |
|---|---|
| **Source code** | `/home/<username>/QuietLibrary` |
| **Working directory** | `/home/<username>/QuietLibrary` |
| **Virtualenv** | `quietlibrary` (puis valider ; le chemin complet `/home/<username>/.virtualenvs/quietlibrary` doit apparaître) |

### Fichiers statiques (recommandé)

Dans la section **Static files**, ajouter :

| URL | Directory |
|---|---|
| `/static/` | `/home/<username>/QuietLibrary/app/static` |

Puis valider. (Sans cette étape, Flask sert quand même le CSS et le JS, mais
PythonAnywhere est plus rapide avec ce mappage.)

### Fichier WSGI

1. En haut de la page Web, cliquer sur le lien **WSGI configuration file**
   (par exemple `/var/www/<username>_pythonanywhere_com_wsgi.py`).
2. **Tout sélectionner et supprimer** le contenu par défaut.
3. Copier-coller l'intégralité du fichier local :

   `C:\Users\hp\Desktop\QuietLibrary\FichiersQuietLibrary\pythonanywhere_wsgi.py`

4. Enregistrer (**Save**).

Ce fichier configure automatiquement :

- `ENVIRONMENT=production`, `FLASK_DEBUG=0`, `SESSION_COOKIE_SECURE=1`,
  `CSRF_ENABLED=1` ;
- `TRUSTED_HOSTS=quietlibrary.pythonanywhere.com` : les requêtes portant un
  autre en-tête `Host` sont refusées (HTTP 400) ;
- la base SQLite persistante dans `~/QuietLibrary/instance/quietlibrary.db`
  (mode WAL) ;
- une clé `SECRET_KEY` aléatoire générée une seule fois dans
  `~/.quietlibrary_secret_key` (hors du projet et de Git) ;
- l'import de l'application sous le nom attendu `application` (sans
  `app.run()`).

La journalisation applicative est écrite dans
`~/QuietLibrary/instance/logs/quietlibrary.log` (rotation automatique, 5 fichiers
d'environ 1 Mo au maximum).

> Le dossier du projet est supposé être `~/QuietLibrary` (soit
> `/home/<username>/QuietLibrary`). Si tu l'as nommé autrement, modifie la
> variable `PROJECT_DIR` en haut du fichier WSGI.

---

## 6. Démarrer et obtenir l'URL réelle

1. Sur la page **Web**, cliquer sur le bouton vert **Reload**.
2. Attendre quelques secondes (le premier chargement peut être un peu lent).
3. Ouvrir l'URL publique réelle :

   ```text
   https://quietlibrary.pythonanywhere.com
   ```

   Elle est en HTTPS et accessible depuis n'importe quel navigateur ou téléphone.

4. Vérifier dans le navigateur :
   - la page d'accueil s'affiche correctement (CSS, icônes, polices et logo
     chargés localement, sans CDN) ;
   - le pied de page affiche exactement :
     **Created by Fatima Ezzahra HIBAT ALLAH** ;
   - `/salles`, `/connexion`, `/inscription` fonctionnent ;
   - <https://quietlibrary.pythonanywhere.com/healthz> renvoie
     `{"status":"ok","database":"ok"}` ;
   - connexion étudiante : `etudiant@quietlibrary.fr` / `Etudiant123!` →
     tableau de bord, réservation, annulation, changement de mot de passe via
     le menu utilisateur ou `/compte/mot-de-passe` ;
   - connexion administrateur : `admin@quietlibrary.fr` / `Admin123!` →
     `/admin`, salles, réservations, étudiants, réinitialisation d'un mot de
     passe étudiant et téléchargement d'une sauvegarde via
     `/admin/sauvegarde` ;
   - un étudiant reçoit `403` sur `/admin`.

Vérification automatisée possible depuis le projet local (lecture seule, aucun
mot de passe n'est modifié) :

```powershell
.\.venv\Scripts\python.exe scripts\smoke_test.py --base-url https://quietlibrary.pythonanywhere.com
```

Résultat attendu : `Résultat : 34/34 contrôles réussis.`

---

## 7. Base de données, sauvegarde et mise à jour

- **Base SQLite** : `/home/<username>/QuietLibrary/instance/quietlibrary.db`
  (persistante sur le disque PythonAnywhere, mode WAL).
- **Clé secrète** : `/home/<username>/.quietlibrary_secret_key`. Ne la supprime
  pas, sinon toutes les sessions seront invalidées (les utilisateurs devront se
  reconnecter).
- **Sauvegarder la base** :
  - depuis l'application : connexion administrateur, puis bouton
    **Sauvegarde** sur `/admin` ou URL `/admin/sauvegarde` (copie cohérente
    vérifiée de la base) ;
  - en ligne de commande sur le serveur :

    ```bash
    workon quietlibrary
    cd ~/QuietLibrary
    python -m database.backup --output ~/sauvegardes --keep 14
    ```

    La commande crée `quietlibrary-AAAAMMJJ-HHMMSS.db`, vérifie son intégrité
    et ne conserve que les 14 dernières sauvegardes du dossier (option
    `--keep`). Elle peut être planifiée dans l'onglet **Tasks** de
    PythonAnywhere (par exemple une fois par jour).
  - onglet **Files** → `QuietLibrary/instance/quietlibrary.db` → bouton de
    téléchargement.
- **Journaux** : `~/QuietLibrary/instance/logs/quietlibrary.log` (rotation
  automatique). En cas d'erreur 500, la trace est enregistrée dans ce fichier
  et dans le journal d'erreurs PythonAnywhere.
- **Supervision** : `<https://quietlibrary.pythonanywhere.com/healthz>` renvoie
  `200` avec `{"status":"ok","database":"ok"}`, ou `503` si la base est
  inaccessible (`Cache-Control: no-store`).
- **Réinitialiser les données de démonstration** (supprime les données
  existantes) :

  ```bash
  workon quietlibrary
  cd ~/QuietLibrary
  python -m database.seed --force
  ```

  Puis cliquer sur **Reload** dans l'onglet Web.

- **Mettre à jour le code plus tard** : régénérer l'archive localement, la
  téléverser dans `/home/<username>/` (elle remplace l'ancienne), puis dans la
  console Bash :

  ```bash
  cd ~
  python3 -m zipfile -e QuietLibrary_pythonanywhere.zip QuietLibrary
  ```

  L'archive ne contient pas `instance/`, donc la base, les journaux et les
  données existantes sont conservés. Cliquer ensuite sur **Reload** dans
  l'onglet Web, puis relancer `scripts/smoke_test.py` si souhaité.

---

## 8. Comptes de démonstration et sécurité

Les comptes de démonstration sont publics dans la documentation :

| Rôle | Email | Mot de passe |
|---|---|---|
| Administrateur | `admin@quietlibrary.fr` | `Admin123!` |
| Étudiante | `etudiant@quietlibrary.fr` | `Etudiant123!` |

Pour un partage limité à un projet académique, cela suffit. Pour une ouverture
réellement publique, change les mots de passe ou désactive le chargement
automatique des données de démonstration après la première initialisation
(ajoute `os.environ["AUTO_SEED_DEMO_DATA"] = "0"` dans le fichier WSGI, puis
Reload). Un avertissement est journalisé au démarrage lorsque
`AUTO_SEED_DEMO_DATA` reste actif en production. Ne communique jamais la clé
secrète ni l'accès à ton compte PythonAnywhere.

Mesures en place dans cette version :

- limitation des tentatives de connexion : 5 échecs par compte (IP + email) ou
  20 par IP sur 15 minutes entraînent un verrouillage temporaire de 15 minutes
  (réponse HTTP `429` avec `Retry-After`) ; réglable via `LOGIN_MAX_ATTEMPTS`,
  `LOGIN_MAX_ATTEMPTS_PER_IP`, `LOGIN_WINDOW_SECONDS` et `LOGIN_LOCKOUT_SECONDS` ;
  le compteur est en mémoire du **processus unique** PythonAnywhere ;
- changement de mot de passe par l'étudiant connecté (`/compte/mot-de-passe`) et
  réinitialisation d'un étudiant par un administrateur (mot de passe temporaire
  affiché une fois) ;
- en-têtes de sécurité sur toutes les réponses (CSP stricte limitée aux
  ressources locales, `X-Content-Type-Options`, `X-Frame-Options`,
  `Referrer-Policy`, `Permissions-Policy`, HSTS et
  `upgrade-insecure-requests` en HTTPS) ;
- contrôle de l'hôte autorisé (`TRUSTED_HOSTS`), journalisation des connexions
  et des erreurs, base en mode WAL.

---

## 9. Dépannage

| Symptôme | Cause probable | Solution |
|---|---|---|
| Page « Something went wrong » / erreur 500 | Erreur au chargement de l'application | Onglet **Web** → ouvrir le **Error log** (`/var/log/<username>.pythonanywhere.com.error.log`) et lire les dernières lignes |
| `ModuleNotFoundError: No module named 'flask'` | Virtualenv non sélectionné ou mauvaise version Python | Onglet Web → **Virtualenv** = `quietlibrary` ; vérifier que la version Python de l'app correspond à celle du virtualenv ; **Reload** |
| `RuntimeError: Dossier du projet introuvable` | Archive mal extraite ou dossier renommé | Vérifier `ls ~/QuietLibrary` ; sinon corriger `PROJECT_DIR` dans le fichier WSGI |
| `RuntimeError: SECRET_KEY doit être définie en production` | Fichier WSGI mal copié (bloc clé secrète absent) | Recopier tout le contenu de `pythonanywhere_wsgi.py` dans le fichier WSGI, enregistrer, **Reload** |
| CSS / logo absents | Mappage statique manquant | Ajouter `/static/` → `/home/<username>/QuietLibrary/app/static` dans **Static files**, puis **Reload** |
| Connexion qui boucle ou cookie refusé | URL en `http://` ou anciens cookies | Utiliser `https://<username>.pythonanywhere.com`, vider les cookies du site, **Reload** |
| Erreur 400 « jeton CSRF » | Session expirée ou cookies bloqués | Recharger la page de connexion et réessayer avec les cookies autorisés |
| Erreur 400 « Requête invalide » sur toutes les pages | `Host` différent de `quietlibrary.pythonanywhere.com` | Utiliser l'URL officielle en HTTPS ; adapter `TRUSTED_HOSTS` dans le WSGI si un autre domaine est ajouté |
| Réponse `429 Trop de tentatives de connexion` | 5 échecs sur un compte ou 20 sur une IP en 15 minutes | Attendre le délai indiqué par `Retry-After` (15 min par défaut) ou ajuster les variables `LOGIN_*` |
| Erreur 500 | Exception non gérée | Consulter `~/QuietLibrary/instance/logs/quietlibrary.log` et le journal d'erreurs PythonAnywhere ; la réponse ne détaille pas l'erreur |
| Rendu sans style ni icônes | Fichiers statiques locaux non déployés ou mappage `/static/` obsolète | Vérifier `app/static/vendor/` et `app/static/fonts/` dans l'archive, puis le mappage statique et **Reload** |
| `python3.13` introuvable | Version Python différente sur le compte | `ls /usr/bin/python3*`, recréer le virtualenv avec la version disponible et choisir la même dans l'onglet Web |
| `unzip: command not found` | Utilitaire absent | Utiliser `python3 -m zipfile -e QuietLibrary_pythonanywhere.zip QuietLibrary` |
| Application lente au premier accès | Compte gratuit / démarrage | Attendre quelques secondes puis recharger |

---

## 10. Liste de contrôle

- [ ] Compte PythonAnywhere Beginner créé (sans carte).
- [ ] `QuietLibrary_pythonanywhere.zip` téléversé et extrait dans `~/QuietLibrary`.
- [ ] Virtualenv `quietlibrary` créé avec Python 3.13 et `pip install -r requirements.txt` réussi.
- [ ] Web app « Manual configuration » configurée (Source code, Working directory, Virtualenv).
- [ ] Fichier WSGI remplacé par le contenu de `pythonanywhere_wsgi.py`.
- [ ] Mappage statique `/static/` → `~/QuietLibrary/app/static` ajouté.
- [ ] Bouton **Reload** cliqué sans erreur.
- [ ] URL `https://<username>.pythonanywhere.com` ouverte et testée (pied de page, salles, connexion étudiante/admin).
- [ ] `GET /healthz` renvoie `{"status":"ok","database":"ok"}`.
- [ ] `python scripts/smoke_test.py --base-url https://<username>.pythonanywhere.com` renvoie `34/34 contrôles réussis`.
- [ ] Une sauvegarde est créée (`python -m database.backup` ou bouton admin) et son intégrité est vérifiée.
- [ ] URL notée et partagée.
