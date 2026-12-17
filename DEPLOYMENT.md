# Déploiement de QuietLibrary — Guide français (Render)

Ce document explique comment préparer, vérifier et déployer QuietLibrary sur
**Render** afin d'obtenir une adresse publique accessible en HTTPS.

> **État actuel : l'application est en ligne sur PythonAnywhere** à l'adresse
> <https://quietlibrary.pythonanywhere.com>, sur l'offre gratuite sans carte
> bancaire. Ce guide Render reste fourni comme variante (Gunicorn, disque
> persistant). Pour le déploiement effectivement utilisé et sa mise à jour, voir
> **[DEPLOYMENT_PYTHONANYWHERE.md](DEPLOYMENT_PYTHONANYWHERE.md)**.

---

## 1. Fichiers de déploiement fournis

| Fichier | Rôle |
|---|---|
| `wsgi.py` | Point d'entrée WSGI : expose `app` pour Gunicorn ou Waitress |
| `Procfile` | Commande de démarrage utilisée par Render : Gunicorn sur `$PORT` |
| `render.yaml` | Blueprint Render (service web, variables, options de disque) |
| `requirements.txt` | Dépendances : Flask, python-dotenv, Gunicorn (Linux/Render), Waitress (Windows local) |
| `.python-version` | Version Python demandée à Render (`3.14`) |
| `.env.example` | Modèle de variables d'environnement locales (sans secret réel) |
| `.gitignore` | Exclut `.venv/`, `instance/`, `.env`, les bases et les caches |
| `DEPLOYMENT.md` | Ce guide |

La configuration est centralisée dans `config.py`. En production
(`ENVIRONMENT=production`) :

- `DEBUG` est forcé à `False`, même si `FLASK_DEBUG=1` est présent ;
- l'application **refuse de démarrer** si `SECRET_KEY` est absente ;
- `SECRET_KEY` n'est jamais écrite dans le code source ni dans Git ;
- `ProxyFix` (activé par `TRUST_PROXY_HEADERS=1`) rétablit le schéma HTTPS et
  l'hôte réels derrière le proxy de Render ;
- le dossier de la base SQLite est créé automatiquement s'il n'existe pas.

En développement local, si `SECRET_KEY` est absente, une clé temporaire
aléatoire est générée avec un avertissement : les sessions sont perdues à
chaque redémarrage. Pour un usage stable, définissez toujours `SECRET_KEY`.

---

## 2. Vérifications locales avant toute mise en ligne

Depuis le dossier du projet (`C:\Users\hp\Desktop\QuietLibrary\FichiersQuietLibrary` sous Windows) :

```powershell
.\.venv\Scripts\Activate.ps1
python -m unittest discover -s tests -v
```

Résultat attendu : **73 tests, `OK`**. Le journal de référence est dans
[`docs/test_results.txt`](docs/test_results.txt). La même suite est exécutée par
GitHub Actions (`.github/workflows/tests.yml`).

### 2.1 Tester le mode production localement

**Windows** (Gunicorn ne fonctionne pas sous Windows ; on utilise Waitress,
installé par `requirements.txt`) :

```powershell
$env:ENVIRONMENT = "production"
$env:SECRET_KEY = "cle-locale-de-test-tres-longue-et-aleatoire-0123456789"
$env:FLASK_DEBUG = "0"
$env:SESSION_COOKIE_SECURE = "0"   # 0 en HTTP local, 1 derrière HTTPS
$env:TRUST_PROXY_HEADERS = "0"
$env:AUTO_SEED_DEMO_DATA = "1"
$env:DATABASE_PATH = "instance/quietlibrary.db"
.\.venv\Scripts\waitress-serve.exe --listen=127.0.0.1:8000 wsgi:app
```

Ouvrir ensuite <http://127.0.0.1:8000>.

**Linux / macOS** (même serveur que Render) :

```bash
export ENVIRONMENT=production
export SECRET_KEY="cle-locale-de-test-tres-longue-et-aleatoire-0123456789"
export FLASK_DEBUG=0
export SESSION_COOKIE_SECURE=0
export DATABASE_PATH=instance/quietlibrary.db
.venv/bin/gunicorn wsgi:app --bind 127.0.0.1:8000 --workers 1 --threads 4 --timeout 60
```

Vérifier dans le navigateur :

- le pied de page affiche sur toutes les pages :
  **Created by Fatima Ezzahra HIBAT ALLAH** ;
- la page d'accueil, la liste des salles et les pages de connexion s'affichent ;
- la connexion étudiante (`etudiant@quietlibrary.fr` / `Etudiant123!`) donne
  accès au tableau de bord, aux réservations et à l'annulation ;
- la connexion administrateur (`admin@quietlibrary.fr` / `Admin123!`) donne
  accès à `/admin`, aux salles, réservations et étudiants ;
- un étudiant reçoit `403` sur `/admin`, un administrateur reçoit `403` sur
  `/tableau-de-bord`.

> Vérification déjà réalisée localement avec Waitress en mode production :
> **73 tests `OK`** et **34 contrôles HTTP réussis** avec
> `python scripts/smoke_test.py --base-url http://127.0.0.1:8000` (pied de page,
> en-têtes de sécurité, `/healthz`, rôles, changement de mot de passe, page 404 et
> téléchargement de sauvegarde). Un test de charge local (`scripts/load_test.py`)
> et un contrôle d'accessibilité de base (`scripts/accessibility_check.py`) sont
> également fournis.

---

## 3. Préparer le dépôt GitHub

Render déploie depuis un dépôt Git. Le dossier fourni ne contient pas encore de
dépôt Git initialisé.

### 3.1 Initialiser Git et vérifier ce qui sera envoyé

```powershell
cd C:\Users\hp\Desktop\QuietLibrary\FichiersQuietLibrary
git init
git status
```

Vérifier que `.venv/`, `instance/`, `.env` et les fichiers `.db` **n'apparaissent
pas** dans la liste (ils sont dans `.gitignore`). `.env.example` doit apparaître.

### 3.2 Faire le premier commit et pousser vers GitHub

Créer d'abord un dépôt **vide** nommé par exemple `quietlibrary` sur
<https://github.com/new> (sans README ni `.gitignore` supplémentaires).

```powershell
git add .
git commit -m "QuietLibrary : version de déploiement"
git branch -M main
git remote add origin https://github.com/<VOTRE_COMPTE>/quietlibrary.git
git push -u origin main
```

> Ne jamais ajouter de fichier `.env`, de base `instance/quietlibrary.db` ni de
> clé `SECRET_KEY` dans le dépôt.

---

## 4. Déployer sur Render

Deux méthodes équivalentes sont possibles. La méthode **Blueprint** utilise le
fichier `render.yaml` fourni et configure automatiquement les variables.

### 4.1 Méthode recommandée : Blueprint (`render.yaml`)

1. Créer un compte ou se connecter sur <https://dashboard.render.com>.
2. Cliquer sur **New** → **Blueprint**.
3. Connecter le compte GitHub et autoriser l'accès au dépôt `quietlibrary`.
4. Sélectionner le dépôt : Render détecte `render.yaml`.
5. Vérifier le service `quietlibrary` proposé, puis valider la création.
6. Render génère automatiquement une valeur aléatoire pour `SECRET_KEY`
   (`generateValue: true`) et lance le premier build.
7. Suivre les journaux (**Logs**) jusqu'au message de démarrage de Gunicorn
   (`Listening at: http://0.0.0.0:...`). Le statut du service passe à **Live**.

### 4.2 Méthode manuelle : Web Service

Si le Blueprint n'est pas utilisé :

1. **New** → **Web Service** → connecter et choisir le dépôt GitHub.
2. Renseigner :
   - **Runtime** : Python 3 ;
   - **Build Command** : `pip install -r requirements.txt` ;
   - **Start Command** :
     `gunicorn wsgi:app --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 60 --access-logfile - --error-logfile -`
   - **Instance Type** : Free (pour une démonstration) ou payant (voir §5).
3. Ajouter les variables d'environnement du tableau ci-dessous.
4. Cliquer sur **Create Web Service**.

### 4.3 Variables d'environnement à configurer sur Render

| Variable | Valeur recommandée | Obligatoire | Rôle |
|---|---|---|---|
| `ENVIRONMENT` | `production` | Oui | Active les contrôles de production et force `DEBUG=False` |
| `SECRET_KEY` | générée automatiquement ou valeur aléatoire longue | Oui | Signature des sessions et jetons CSRF ; l'application refuse de démarrer sans elle |
| `FLASK_DEBUG` | `0` | Recommandé | Désactive le mode debug |
| `SESSION_COOKIE_SECURE` | `1` | Oui en HTTPS | Cookie de session envoyé uniquement en HTTPS |
| `TRUST_PROXY_HEADERS` | `1` | Oui sur Render | Active `ProxyFix` derrière le proxy HTTPS |
| `AUTO_SEED_DEMO_DATA` | `1` | Recommandé pour la démo | Crée les données de démonstration si la base est vide |
| `CSRF_ENABLED` | `1` | Oui | Protection CSRF des formulaires |
| `DATABASE_PATH` | vide (disque éphémère) ou `/var/data/quietlibrary.db` (disque persistant) | Non | Emplacement de la base SQLite |
| `LIBRARY_OPENING_TIME` | `08:00` | Non | Heure d'ouverture des réservations |
| `LIBRARY_CLOSING_TIME` | `20:00` | Non | Heure de fermeture des réservations |
| `LOGIN_MAX_ATTEMPTS` | `5` | Non | Échecs par compte avant verrouillage temporaire (`0` désactive) |
| `LOGIN_MAX_ATTEMPTS_PER_IP` | `20` | Non | Échecs par IP (`0` désactive) ; utile derrière `ProxyFix` |
| `LOGIN_WINDOW_SECONDS` | `900` | Non | Fenêtre d'observation des échecs |
| `LOGIN_LOCKOUT_SECONDS` | `900` | Non | Durée du verrouillage |
| `LOG_LEVEL` | `INFO` | Non | Niveau des journaux applicatifs |
| `LOG_TO_FILE` | `1` en production | Non | Journaux dans `instance/logs/quietlibrary.log` (rotation) |
| `TRUSTED_HOSTS` | vide | Non | Hôtes autorisés séparés par des virgules ; vide = désactivé |

Pour générer une clé localement (PowerShell) :

```powershell
[Convert]::ToBase64String((1..48 | ForEach-Object { Get-Random -Maximum 256 }))
```

Ou avec Python :

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

### 4.4 Point de démarrage et concurrence SQLite

Render fournit le port dans `$PORT`. Le `Procfile` et `render.yaml` lancent :

```text
gunicorn wsgi:app --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 60
```

Un seul **worker** Gunicorn est volontaire : SQLite supporte mal les écritures
concurrentes depuis plusieurs processus. Les 4 threads suffisent pour une
démonstration et évitent les erreurs `database is locked`.

---

## 5. Base SQLite sur Render : éphémère ou persistante

### 5.1 Offre gratuite (sans disque) — base éphémère

Par défaut, le système de fichiers de Render est **éphémère**. Sans disque
persistant :

- la base est créée dans le dossier du service au démarrage ;
- avec `AUTO_SEED_DEMO_DATA=1`, les données de démonstration sont recréées à
  chaque redémarrage ou redéploiement ;
- toute salle, tout compte ou toute réservation créés en ligne sont **perdus**
  au redéploiement, au redémarrage ou après une mise en veille prolongée.

C'est acceptable pour une démonstration scolaire, pas pour conserver des
données réelles.

### 5.2 Disque persistant (offre payante)

Pour conserver les données SQLite entre les déploiements :

1. Passer le service sur une offre payante compatible avec les disques
   persistants.
2. Dans **Settings** → **Disks**, ajouter un disque (nom `quietlibrary-data`,
   point de montage `/var/data`, taille 1 Go).
3. Ajouter la variable `DATABASE_PATH=/var/data/quietlibrary.db`.
4. Redéployer.

Le fichier `render.yaml` contient ce bloc en commentaire : décommenter `disk:` et
remplacer `plan: free` par une offre payante, puis ajouter `DATABASE_PATH`.
La base existante n'est pas migrée automatiquement de l'offre gratuite vers le
disque : avec `AUTO_SEED_DEMO_DATA=1`, une base vide sur le disque est
initialisée automatiquement.

### 5.3 Autre option à long terme

Migrer vers une base managée (par exemple Render Postgres) demanderait de
réécrire la couche d'accès aux données (`app/repositories/`, `database/`) et les
triggers SQLite. Ce n'est pas inclus dans la version actuelle ; l'architecture en
trois couches a été pensée pour faciliter cette évolution.

---

## 6. Obtenir et utiliser l'URL publique

1. Dans le tableau de bord Render, ouvrir le service `quietlibrary`.
2. En haut de la page du service, Render affiche l'adresse publique, au format :

   ```text
   https://<nom-du-service>.onrender.com
   ```

   Le nom exact dépend de la disponibilité du nom choisi ; Render peut ajouter
   un suffixe. **Seule l'adresse affichée dans le tableau de bord fait foi.**
3. Vérifier que le statut est **Live**, puis ouvrir l'adresse dans un navigateur.
4. Contrôler :
   - la page d'accueil s'affiche en HTTPS ;
   - le pied de page contient la mention exacte :
     **Created by Fatima Ezzahra HIBAT ALLAH** ;
   - `/salles`, `/connexion`, `/inscription` répondent ;
   - la connexion étudiante et administrateur fonctionne ;
   - `/api/disponibilite?salle_id=1&date=...` renvoie un JSON.

> Sur l'offre gratuite, le service peut se mettre en veille après une période
> d'inactivité : la première requête suivante peut prendre jusqu'à environ une
> minute (démarrage à froid).

Une fois l'URL Render obtenue, elle peut être partagée ou ajoutée au README et au
rapport de projet. **Tant que ce déploiement Render n'a pas été fait, aucune URL
Render ne doit être annoncée comme active** ; l'URL actuellement en ligne est
celle de PythonAnywhere : <https://quietlibrary.pythonanywhere.com>.

---

## 7. Sécurité et bonnes pratiques

- `SECRET_KEY` reste uniquement dans les variables Render (ou `.env` local non
  versionné). Ne jamais la mettre dans `config.py`, `render.yaml`, le README ou
  une capture d'écran.
- `ENVIRONMENT=production` et `FLASK_DEBUG=0` : pas de débogueur interactif
  exposé.
- `SESSION_COOKIE_SECURE=1` sur Render : le cookie de session n'est transmis
  qu'en HTTPS. En test local HTTP, mettre `0`.
- En production HTTPS, l'application ajoute une politique de contenu stricte
  (`default-src 'self'`, aucune ressource distante), HSTS,
  `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy` et
  `Permissions-Policy`.
- La limitation des tentatives de connexion est stockée en mémoire du
  processus : elle protège un déploiement à **un seul worker** (celui fourni par
  `Procfile` et `render.yaml`). Avec plusieurs workers, elle serait à externaliser
  (Redis, table SQLite ou limitation au niveau du proxy Render).
- Les journaux applicatifs sont écrits dans `instance/logs/quietlibrary.log`
  (rotation automatique) ; sur Render, vérifier que ce dossier est accessible en
  écriture ou définir `LOG_TO_FILE=0` pour se limiter aux journaux Render.
- **Sauvegarde** : `python -m database.backup --output /var/data/backups --keep 14`
  (ou `--database` pour cibler un autre fichier) crée une copie cohérente
  vérifiée par `PRAGMA integrity_check`. Un administrateur peut aussi télécharger
  une sauvegarde depuis `/admin/sauvegarde`.
- Les comptes de démonstration (`admin@quietlibrary.fr` / `Admin123!`,
  `etudiant@quietlibrary.fr` / `Etudiant123!`) sont **publics dans la
  documentation**. Pour un site réellement public, modifier leurs mots de passe
  ou ne pas charger les données de démonstration (`AUTO_SEED_DEMO_DATA=0`) et
  créer un compte administrateur de façon contrôlée.
- Ne pas versionner `.env`, `instance/`, `*.db`, `.venv/`.
- Render fournit HTTPS automatiquement sur `*.onrender.com`.

---

## 8. Dépannage

| Symptôme | Cause probable | Solution |
|---|---|---|
| Build : `No module named gunicorn` | Dépendance non installée | Vérifier que `requirements.txt` est bien poussé et que le build lance `pip install -r requirements.txt` |
| Démarrage : `RuntimeError: SECRET_KEY doit être définie en production` | `ENVIRONMENT=production` sans `SECRET_KEY` | Ajouter `SECRET_KEY` dans les variables Render et redéployer |
| Erreur 400 au formulaire de connexion | Cookie `Secure` en HTTP local ou jeton CSRF expiré | En local HTTP, mettre `SESSION_COOKIE_SECURE=0` ; recharger la page |
| Déconnexions à chaque redémarrage | `SECRET_KEY` absente ou variable en développement | Fixer une `SECRET_KEY` stable dans les variables d'environnement |
| Données perdues après redéploiement | Base SQLite sur système de fichiers éphémère | Utiliser un disque persistant et `DATABASE_PATH=/var/data/quietlibrary.db` |
| `database is locked` | Plusieurs workers Gunicorn écrivent dans SQLite | Conserver `--workers 1 --threads 4` |
| Service lent à la première visite | Mise en veille de l'offre gratuite | Attendre le démarrage à froid ou utiliser une offre payante |
| `gunicorn` introuvable sous Windows | Gunicorn ne fonctionne pas sous Windows | Utiliser Waitress localement ; Render (Linux) utilise Gunicorn |

---

## 9. Liste de contrôle finale

- [ ] Les 73 tests passent localement (`python -m unittest discover -s tests -v`).
- [ ] Le mode production local (Waitress ou Gunicorn) démarre et le pied de page
      est présent sur toutes les pages ; `GET /healthz` renvoie `200` et
      `scripts/smoke_test.py` réussit ses 34 contrôles.
- [ ] Une sauvegarde a été créée et vérifiée (`python -m database.backup`).
- [ ] `.env` et `instance/` ne sont pas suivis par Git.
- [ ] Le dépôt GitHub est à jour.
- [ ] Le service Render est créé (Blueprint ou manuel) et les variables
      `ENVIRONMENT`, `SECRET_KEY`, `SESSION_COOKIE_SECURE=1`,
      `TRUST_PROXY_HEADERS=1` sont définies.
- [ ] Le statut Render est **Live** et les journaux ne montrent aucune erreur.
- [ ] L'URL `https://<service>.onrender.com` est notée depuis le tableau de bord
      et testée dans un navigateur.
- [ ] Le choix SQLite est assumé : démonstration éphémère ou disque persistant
      payant.
- [ ] Les mots de passe de démonstration sont changés si le site est réellement
      public.
