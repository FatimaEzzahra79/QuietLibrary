# Guide d'utilisation — QuietLibrary

Ce guide présente les gestes essentiels pour utiliser QuietLibrary côté étudiant
et côté administration. Il suppose que l'application est lancée et accessible à
l'adresse <http://127.0.0.1:5000>.

---

## 1. Se connecter

### Comptes de démonstration

| Rôle | Email | Mot de passe |
|---|---|---|
| Administrateur | `admin@quietlibrary.fr` | `Admin123!` |
| Étudiant | `etudiant@quietlibrary.fr` | `Etudiant123!` |
| Étudiant | `alice.martin@universite.fr` | `Etudiant123!` |
| Étudiant | `karim.benali@universite.fr` | `Etudiant123!` |

1. Ouvrir la page « Connexion ».
2. Saisir l'email et le mot de passe.
3. Cliquer sur « Se connecter ».
4. L'application redirige automatiquement vers l'espace correspondant au rôle.

![Page de connexion](screenshots/connexion.png)

### Créer un compte étudiant

1. Cliquer sur « Créer un compte » depuis l'accueil ou la page de connexion.
2. Renseigner le nom complet, l'email, le mot de passe et sa confirmation.
3. Le mot de passe doit contenir au moins 8 caractères, une lettre et un chiffre.
4. Valider : un message de succès invite à se connecter.

![Page d'inscription](screenshots/inscription.png)

> Un compte créé depuis l'interface est toujours un compte étudiant. Les comptes
> administrateurs sont fournis par les données de démonstration.

---

## 2. Parcours étudiant

### 2.1 Consulter les salles

- Depuis l'accueil, cliquer sur « Consulter les salles ».
- La liste présente le nom, la localisation, la capacité et le statut.
- Le champ de recherche filtre instantanément par nom ou localisation.
- Cliquer sur une carte ou sur « Découvrir » ouvre la fiche détaillée.

![Liste des salles](screenshots/salles.png)

### 2.2 Vérifier une disponibilité

Sur la fiche d'une salle :

1. Choisir une date.
2. Saisir une heure de début et une heure de fin.
3. Cliquer sur « Vérifier ».

Le bandeau indique si le créneau est libre ou déjà réservé. Les créneaux occupés
de la journée sont affichés sous le formulaire.

![Fiche d'une salle](screenshots/salle_detail.png)

> La vérification affichée est indicative : la réservation définitive est
> contrôlée à nouveau côté serveur.

### 2.3 Réserver une salle

1. Se connecter avec un compte étudiant.
2. Cliquer sur « Réserver une salle » depuis le tableau de bord ou le menu.
3. Sélectionner une salle disponible.
4. Choisir une date (le lendemain est proposé par défaut).
5. Saisir l'heure de début et l'heure de fin.
6. Vérifier la disponibilité si souhaité.
7. Cliquer sur « Confirmer la réservation ».

![Formulaire de réservation](screenshots/reservation_form.png)

Après validation, une page de confirmation affiche la salle, la date, l'horaire
et une référence.

### 2.4 Consulter ses réservations

Le menu « Mes réservations » sépare :

- les **prochains créneaux** ;
- l'**historique** des réservations passées ou annulées.

Chaque ligne affiche la salle, la date, l'horaire et le statut. Le bouton
« Détail » ouvre la confirmation ; le bouton « Annuler » permet d'annuler un
créneau futur.

![Mes réservations](screenshots/mes_reservations.png)

### 2.5 Annuler une réservation

1. Dans « Mes réservations », repérer le créneau à annuler.
2. Cliquer sur « Annuler ».
3. Confirmer dans la boîte de dialogue.

L'annulation est possible uniquement si le créneau n'a pas encore commencé. Le
créneau redevient immédiatement disponible pour les autres étudiants.

### 2.6 Règles à respecter

| Règle | Explication |
|---|---|
| Horaires | Les réservations se font entre 08:00 et 20:00 par défaut |
| Ordre des heures | Le début doit être strictement avant la fin |
| Date | Une date passée est refusée ; le début doit être futur |
| Chevauchement | Deux réservations d'une même salle ne peuvent pas se superposer |
| Créneaux consécutifs | 09:00–10:00 puis 10:00–11:00 est autorisé |
| Annulation | Possible tant que le créneau n'a pas commencé |
| Salle fermée | Une salle indisponible n'apparaît pas dans le formulaire |

### 2.7 Messages fréquents

| Message | Cause | Action |
|---|---|---|
| « Cette salle est déjà réservée sur ce créneau » | Conflit avec une réservation confirmée | Choisir un autre horaire ou une autre salle |
| « L'heure de début doit être strictement antérieure à l'heure de fin » | Heures inversées ou identiques | Corriger les heures |
| « Une réservation ne peut pas commencer avant 08:00 » | Créneau hors ouverture | Choisir un horaire dans la plage |
| « Le créneau choisi est déjà passé » | Début dans le passé | Choisir un créneau futur |
| « Cette salle est actuellement indisponible » | Statut `indisponible` | Choisir une autre salle |
| « Il n'est plus possible d'annuler une réservation déjà commencée » | Créneau en cours ou passé | Contacter l'administration si nécessaire |

---

## 3. Parcours administrateur

### 3.1 Tableau de bord

Après connexion avec le compte administrateur, la page `/admin` affiche :

- le nombre de salles et de réservations ;
- les créneaux à venir et les annulations ;
- le nombre d'étudiants inscrits ;
- les réservations du jour ;
- l'utilisation des salles sous forme de barres.

![Tableau de bord administrateur](screenshots/admin_tableau_de_bord.png)

### 3.2 Gérer les salles

Le menu « Gérer les salles » liste toutes les salles.

- **Ajouter** : bouton « Ajouter une salle ».
- **Modifier** : bouton « Modifier » sur la ligne concernée.
- **Supprimer** : bouton « Supprimer », désactivé si des réservations actives
  existent.

![Gestion des salles](screenshots/admin_salles.png)

#### Suppression d'une salle

Une salle ne peut être supprimée que si elle n'a **aucune réservation active**
(confirmée et non terminée). Si c'est le cas :

- le bouton est désactivé ;
- une infobulle explique la raison ;
- une tentative forcée affiche un message de refus.

Pour retirer temporairement une salle de l'offre, il vaut mieux passer son statut
à « indisponible ».

### 3.3 Gérer les réservations

Le menu « Réservations » affiche toutes les réservations, avec :

- l'étudiant et son email ;
- la salle et sa localisation ;
- la date et l'horaire ;
- le statut ;
- la date de création ;
- une action d'annulation pour les créneaux futurs.

![Gestion des réservations](screenshots/admin_reservations.png)

#### Filtres

Le panneau supérieur permet de filtrer par :

- date ;
- salle ;
- statut (`confirmée` ou `annulée`).

Le bouton « Réinitialiser » retire tous les filtres.

#### Annulation

1. Repérer une réservation confirmée future.
2. Cliquer sur « Annuler ».
3. Confirmer.

Le statut passe à « Annulée » et le créneau est libéré. Une réservation déjà
commencée ne peut pas être annulée.

### 3.4 Consulter les étudiants et réinitialiser un mot de passe

Le menu « Étudiants » affiche le nom, l'email, la date d'inscription et le nombre
de réservations de chaque compte étudiant. Les administrateurs ne figurent pas
dans cette liste.

La colonne « Actions » permet de **réinitialiser le mot de passe** d'un étudiant
(avec confirmation). Un mot de passe temporaire s'affiche une seule fois dans un
message : le communiquer à l'étudiant, qui pourra le remplacer après connexion.

### 3.5 Sauvegarder la base

Sur le tableau de bord administrateur, le bouton « Sauvegarde » (ou l'URL
`/admin/sauvegarde`) télécharge une copie cohérente et vérifiée de la base SQLite.
En ligne de commande, voir `python -m database.backup` dans le README.

---

## 4. Questions fréquentes

### L'application ne démarre pas

Vérifier que :

1. l'environnement virtuel est activé ;
2. les dépendances sont installées (`pip install -r requirements.txt`) ;
3. le port 5000 n'est pas déjà utilisé ;
4. la commande est lancée depuis le dossier `QuietLibrary`.

### La base est vide ou les dates de démonstration sont passées

Relancer :

```bash
python -m database.seed --force
```

Cette commande réinitialise les données de démonstration avec des dates relatives
à aujourd'hui.

### J'ai oublié mon mot de passe

La réinitialisation en libre-service par email n'est pas implémentée. Si l'on est
encore connecté, utiliser le menu utilisateur → « Changer mon mot de passe »
(ou `/compte/mot-de-passe`). Sinon, demander à un administrateur de réinitialiser
le mot de passe depuis `/admin/etudiants` : un mot de passe temporaire s'affiche
une seule fois. Un étudiant peut aussi recréer un compte avec un autre email.

### Pourquoi ma connexion est-elle bloquée ?

Après 5 échecs sur un même compte (ou 20 échecs depuis la même adresse IP) en
15 minutes, la connexion est temporairement verrouillée pendant 15 minutes
(réponse « Trop de tentatives de connexion »). Attendre le délai indiqué puis
réessayer avec le bon mot de passe. Ces seuils sont configurables côté serveur.

### Puis-je réserver plusieurs créneaux le même jour ?

Oui, tant qu'ils ne se chevauchent pas. Les créneaux consécutifs sont autorisés.

### Pourquoi une salle n'apparaît-elle pas dans le formulaire de réservation ?

Elle est probablement au statut « indisponible ». Elle reste visible dans la
liste publique, mais ne peut pas être réservée.

### Les emails de confirmation sont-ils envoyés ?

Non. La confirmation est affichée dans l'application. L'envoi d'emails est une
évolution prévue.

### Puis-je utiliser l'application sans Internet ?

Oui pour un déploiement local : Bootstrap, les icônes et les polices sont servis
localement par l'application (`app/static/`), sans CDN. Le site en ligne reste
évidemment accessible via Internet.

### Comment changer les horaires d'ouverture ?

Définir les variables d'environnement `LIBRARY_OPENING_TIME` et
`LIBRARY_CLOSING_TIME` avant de lancer l'application. Les valeurs par défaut sont
`08:00` et `20:00`.

### Comment supprimer toutes les données ?

Arrêter l'application, supprimer `instance/quietlibrary.db`, puis relancer
`python run.py`. La base est recréée et les données de démonstration sont
réinsérées si `AUTO_SEED_DEMO_DATA` est actif.

---

## 5. Raccourcis de navigation

| Page | URL |
|---|---|
| Accueil | `/` |
| Salles | `/salles` |
| Connexion | `/connexion` |
| Inscription | `/inscription` |
| Changer mon mot de passe | `/compte/mot-de-passe` |
| État du service (JSON) | `/healthz` |
| Tableau de bord étudiant | `/tableau-de-bord` |
| Nouvelle réservation | `/reservations/nouvelle` |
| Mes réservations | `/mes-reservations` |
| Administration | `/admin` |
| Gestion des salles | `/admin/salles` |
| Gestion des réservations | `/admin/reservations` |
| Étudiants et réinitialisation | `/admin/etudiants` |
| Sauvegarde (admin) | `/admin/sauvegarde` |

---

## 6. Bonnes pratiques

- Se déconnecter après utilisation sur un poste partagé.
- Annuler une réservation devenue inutile pour libérer la salle.
- Vérifier les créneaux occupés avant de choisir un horaire.
- Ne pas partager son mot de passe.
- En administration, préférer le statut « indisponible » à la suppression
  lorsqu'une salle doit être temporairement retirée.

---

## 7. Besoin d'aide

Consulter :

- le `README.md` pour l'installation et les commandes ;
- `docs/cahier_des_charges.md` pour les règles fonctionnelles ;
- `docs/tests.md` pour les comportements vérifiés ;
- `docs/rapport_reflexion.md` pour les limites et évolutions.
