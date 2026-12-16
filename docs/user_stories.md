# Récits utilisateurs — QuietLibrary

Ce document traduit les besoins du cahier des charges en récits utilisateurs
(*user stories*). Chaque récit est identifié, priorisé et accompagné de critères
d'acceptation vérifiables. Les priorités suivent la méthode MoSCoW simplifiée :
**Must** (indispensable), **Should** (important), **Could** (souhaitable).

La charge est exprimée en points d'histoire. Elle sert à comparer les récits entre
eux, pas à mesurer un temps de développement exact.

---

## 1. Personas

| Persona | Description | Besoin principal |
|---|---|---|
| **Lina**, étudiante en licence | Prépare ses partiels, cherche un lieu calme entre deux cours | Réserver rapidement une salle adaptée à son travail |
| **Karim**, étudiant en master | Travaille en groupe sur des projets | Trouver une salle assez grande et vérifier les créneaux libres |
| **Alice**, bibliothécaire | Gère les espaces et les plannings | Maintenir le catalogue et éviter les conflits |
| **Visiteur** | Découvre le service avant de s'inscrire | Comprendre l'offre et les salles disponibles |

## 2. Carte des récits

| Épopée | Récits | Valeur |
|---|---|---|
| Découverte | US-01 à US-06 | Permettre à tout public de comprendre et consulter l'offre |
| Comptes et accès | US-07 à US-11 | Ouvrir un espace personnel sécurisé |
| Réservation étudiante | US-12 à US-18 | Cœur du service : réserver sans conflit |
| Administration | US-19 à US-27 | Gérer les espaces et superviser l'activité |
| Qualité et sécurité | US-28 à US-33 | Fiabilité, sécurité, tests et documentation |

---

## 3. Découverte de l'offre

### US-01 — Comprendre le service dès l'accueil

**En tant que** visiteur,  
**je veux** une page d'accueil claire présentant QuietLibrary et les salles
disponibles,  
**afin de** comprendre en quelques secondes l'intérêt du service.

- **Priorité :** Must — **Estimation :** 2 points
- **Critères d'acceptation :**
  - La page affiche le nom du service, une accroche et les actions principales.
  - Le nombre de salles disponibles et les réservations confirmées sont visibles.
  - Une salle mise en avant est présentée avec sa localisation et sa capacité.
  - Les boutons « Consulter les salles » et « Créer un compte » fonctionnent.
  - La page s'affiche sans erreur pour un visiteur non connecté.

### US-02 — Consulter la liste des salles

**En tant que** visiteur,  
**je veux** voir toutes les salles avec leurs informations essentielles,  
**afin de** choisir celle qui correspond à mon besoin.

- **Priorité :** Must — **Estimation :** 3 points
- **Critères d'acceptation :**
  - Chaque carte affiche le nom, la localisation, la capacité et le statut.
  - Les salles disponibles et indisponibles sont distinguables.
  - La liste est accessible sans connexion.
  - Un clic sur une salle ouvre sa fiche détaillée.

### US-03 — Rechercher une salle

**En tant que** visiteur,  
**je veux** filtrer la liste par nom ou localisation,  
**afin de** trouver rapidement une salle précise.

- **Priorité :** Should — **Estimation :** 2 points
- **Critères d'acceptation :**
  - La recherche est instantanée, sans rechargement de page.
  - La recherche ignore les accents et la casse.
  - Un message s'affiche lorsqu'aucune salle ne correspond.
  - Le bouton de réinitialisation ou l'effacement du champ restaure la liste.

### US-04 — Consulter la fiche d'une salle

**En tant que** visiteur,  
**je veux** voir le détail d'une salle,  
**afin de** vérifier qu'elle convient à mon travail.

- **Priorité :** Must — **Estimation :** 3 points
- **Critères d'acceptation :**
  - La fiche affiche le nom, la description, la capacité, la localisation et le statut.
  - Les horaires d'ouverture sont indiqués.
  - Les actions de réservation ou de connexion sont adaptées au rôle.
  - Une salle inexistante renvoie une page 404 soignée.

### US-05 — Vérifier la disponibilité d'un créneau

**En tant que** visiteur ou étudiant,  
**je veux** vérifier si une salle est libre à une date et un horaire donnés,  
**afin de** éviter de tenter une réservation impossible.

- **Priorité :** Must — **Estimation :** 5 points
- **Critères d'acceptation :**
  - Le formulaire demande une date, une heure de début et une heure de fin.
  - Le résultat indique clairement si le créneau est disponible ou non.
  - Un conflit affiche un message compréhensible.
  - Les horaires invalides sont refusés avant l'appel au serveur.
  - La vérification est refaite côté serveur lors de la réservation réelle.

### US-06 — Voir les créneaux déjà occupés

**En tant que** visiteur ou étudiant,  
**je veux** voir les créneaux réservés d'une journée pour une salle,  
**afin de** choisir un horaire libre sans essais successifs.

- **Priorité :** Must — **Estimation :** 3 points
- **Critères d'acceptation :**
  - Les créneaux occupés sont affichés sous forme de plages horaires.
  - Un message indique lorsqu'aucun créneau n'est réservé.
  - L'affichage se met à jour quand la date ou la salle change.
  - Les réservations annulées n'apparaissent pas comme occupées.

---

## 4. Comptes et accès

### US-07 — Créer un compte étudiant

**En tant que** visiteur,  
**je veux** créer un compte avec mon nom, mon email et un mot de passe,  
**afin de** pouvoir réserver une salle.

- **Priorité :** Must — **Estimation :** 5 points
- **Critères d'acceptation :**
  - Le nom contient entre 3 et 80 caractères.
  - L'email est valide et unique, sans distinction de casse.
  - Le mot de passe contient au moins 8 caractères, une lettre et un chiffre.
  - La confirmation du mot de passe doit correspondre.
  - Le mot de passe est haché avant l'enregistrement.
  - Un message de succès invite à se connecter.
  - Un email déjà utilisé affiche une erreur explicite.

### US-08 — Se connecter

**En tant qu'** utilisateur inscrit,  
**je veux** me connecter avec mon email et mon mot de passe,  
**afin d'** accéder à mon espace personnel.

- **Priorité :** Must — **Estimation :** 3 points
- **Critères d'acceptation :**
  - Les identifiants valides ouvrent l'espace correspondant au rôle.
  - Un mauvais mot de passe affiche un message générique, sans révéler si
    l'email existe.
  - La session reste active pendant la navigation.
  - Un visiteur qui demande une page protégée est redirigé vers la connexion,
    puis revient à sa destination après authentification.

### US-09 — Se déconnecter

**En tant qu'** utilisateur connecté,  
**je veux** me déconnecter,  
**afin de** protéger mon compte sur un poste partagé.

- **Priorité :** Must — **Estimation :** 1 point
- **Critères d'acceptation :**
  - La déconnexion vide la session.
  - Les pages protégées redeviennent inaccessibles.
  - L'utilisateur est redirigé vers l'accueil ou la connexion avec un message.

### US-10 — Être redirigé selon mon rôle

**En tant qu'** utilisateur connecté,  
**je veux** arriver automatiquement sur l'espace adapté à mon rôle,  
**afin de** ne pas perdre de temps.

- **Priorité :** Must — **Estimation :** 2 points
- **Critères d'acceptation :**
  - Un étudiant arrive sur `/tableau-de-bord`.
  - Un administrateur arrive sur `/admin`.
  - Une destination de retour valide est respectée après connexion.
  - Une destination externe ou malveillante est ignorée.

### US-11 — Protéger les espaces par rôle

**En tant qu'** administrateur,  
**je veux** que les pages sensibles vérifient les droits,  
**afin de** éviter les accès non autorisés.

- **Priorité :** Must — **Estimation :** 3 points
- **Critères d'acceptation :**
  - Un visiteur est redirigé vers la connexion pour réserver.
  - Un étudiant reçoit une erreur 403 sur les routes d'administration.
  - Un administrateur reçoit une erreur 403 sur les routes étudiantes.
  - Les contrôles sont effectués côté serveur, pas seulement en JavaScript.

---

## 5. Réservation étudiante

### US-12 — Réserver une salle

**En tant qu'** étudiant connecté,  
**je veux** réserver une salle pour une date et un créneau,  
**afin de** garantir ma place pour travailler.

- **Priorité :** Must — **Estimation :** 8 points
- **Critères d'acceptation :**
  - Le formulaire propose les salles disponibles.
  - La date ne peut pas être passée ; le début doit être futur.
  - L'heure de début est strictement antérieure à l'heure de fin.
  - Le créneau respecte les horaires d'ouverture.
  - Une réservation valide est enregistrée avec le statut `confirmee`.
  - La vérification de conflit et l'insertion sont transactionnelles.
  - L'étudiant est redirigé vers une page de confirmation.

### US-13 — Comprendre un refus de réservation

**En tant qu'** étudiant,  
**je veux** un message explicite lorsque ma réservation échoue,  
**afin de** choisir un autre créneau sans deviner la cause.

- **Priorité :** Must — **Estimation :** 3 points
- **Critères d'acceptation :**
  - Un chevauchement indique que la salle est déjà réservée sur ce créneau.
  - Une salle indisponible est signalée comme telle.
  - Une date passée ou un horaire incohérent est expliqué.
  - Les valeurs saisies restent visibles pour correction.
  - Le message ne révèle pas l'identité de l'étudiant qui a réservé.

### US-14 — Recevoir une confirmation

**En tant qu'** étudiant,  
**je veux** voir une confirmation après ma réservation,  
**afin de** être certain que l'enregistrement a réussi.

- **Priorité :** Must — **Estimation :** 2 points
- **Critères d'acceptation :**
  - La page affiche la salle, la date, l'horaire et la référence.
  - Un message de succès est visible.
  - Des actions permettent de retourner aux salles ou à mes réservations.
  - La confirmation n'est accessible qu'au propriétaire de la réservation.

### US-15 — Consulter mes réservations

**En tant qu'** étudiant,  
**je veux** voir mes réservations à venir et mon historique,  
**afin de** organiser mon emploi du temps.

- **Priorité :** Must — **Estimation :** 3 points
- **Critères d'acceptation :**
  - Les créneaux à venir et passés sont séparés.
  - Chaque ligne affiche la salle, la date, l'horaire et le statut.
  - Les compteurs de réservations sont cohérents.
  - Un étudiant ne voit que ses propres réservations.

### US-16 — Annuler une réservation

**En tant qu'** étudiant,  
**je veux** annuler une réservation future,  
**afin de** libérer la salle si je ne peux plus venir.

- **Priorité :** Must — **Estimation :** 3 points
- **Critères d'acceptation :**
  - L'annulation est possible tant que le créneau n'a pas commencé.
  - Une confirmation est demandée avant l'action.
  - Le statut passe à `annulee` et le créneau redevient disponible.
  - Une réservation déjà commencée ou déjà annulée ne peut pas être annulée.
  - Un étudiant ne peut pas annuler la réservation d'un autre.

### US-17 — Protéger la confidentialité des réservations

**En tant qu'** étudiant,  
**je veux** que mes réservations ne soient pas visibles par les autres étudiants,  
**afin de** préserver ma vie privée.

- **Priorité :** Must — **Estimation :** 3 points
- **Critères d'acceptation :**
  - La liste « Mes réservations » est filtrée par l'utilisateur connecté.
  - Une confirmation appartenant à un autre étudiant renvoie une 404.
  - Une tentative d'annulation sur la réservation d'un autre est refusée.
  - L'administration conserve un accès légitime à toutes les réservations.

### US-18 — Respecter les règles horaires

**En tant qu'** étudiant,  
**je veux** que l'application m'empêche de réserver un horaire incohérent,  
**afin de** garantir un planning fiable pour tous.

- **Priorité :** Must — **Estimation :** 3 points
- **Critères d'acceptation :**
  - Une réservation dont le début est après la fin est refusée.
  - Un créneau hors ouverture (08:00–20:00 par défaut) est refusé.
  - Une réservation dans le passé est refusée.
  - Deux réservations consécutives restent autorisées.
  - Les règles sont appliquées côté serveur, en plus de la validation HTML.

---

## 6. Administration

### US-19 — Piloter l'activité depuis un tableau de bord

**En tant qu'** administrateur,  
**je veux** un tableau de bord synthétique,  
**afin de** suivre l'activité de la bibliothèque.

- **Priorité :** Must — **Estimation :** 5 points
- **Critères d'acceptation :**
  - Le nombre de salles, de réservations et d'étudiants est affiché.
  - Les réservations du jour et les prochains créneaux sont visibles.
  - L'utilisation des salles est présentée sous forme de barres simples.
  - Les liens vers la gestion des salles et des réservations fonctionnent.

### US-20 — Ajouter une salle

**En tant qu'** administrateur,  
**je veux** ajouter une salle,  
**afin de** proposer un nouvel espace aux étudiants.

- **Priorité :** Must — **Estimation :** 3 points
- **Critères d'acceptation :**
  - Le nom est unique et contient entre 2 et 80 caractères.
  - La capacité est un entier entre 1 et 100.
  - La localisation est obligatoire.
  - Le statut est `disponible` ou `indisponible`.
  - Un message de succès confirme l'ajout.

### US-21 — Modifier une salle

**En tant qu'** administrateur,  
**je veux** modifier les informations d'une salle,  
**afin de** tenir le catalogue à jour.

- **Priorité :** Must — **Estimation :** 3 points
- **Critères d'acceptation :**
  - Le formulaire est prérempli avec les valeurs actuelles.
  - Les mêmes règles de validation que l'ajout s'appliquent.
  - Le nom reste unique.
  - Une salle inexistante renvoie une 404.
  - La modification est visible immédiatement dans la liste.

### US-22 — Supprimer une salle avec garde-fou

**En tant qu'** administrateur,  
**je veux** supprimer une salle uniquement si elle n'a plus de réservation active,  
**afin de** ne pas supprimer un espace encore utilisé.

- **Priorité :** Must — **Estimation :** 3 points
- **Critères d'acceptation :**
  - La suppression est refusée si une réservation confirmée est en cours ou future.
  - Un message explique la raison du refus.
  - La suppression est possible si seules des réservations passées ou annulées existent.
  - Une confirmation est demandée avant la suppression.
  - Les réservations liées sont supprimées en cascade conformément au schéma.

### US-23 — Consulter toutes les réservations

**En tant qu'** administrateur,  
**je veux** voir toutes les réservations avec l'étudiant et la salle,  
**afin de** répondre aux demandes et détecter les anomalies.

- **Priorité :** Must — **Estimation :** 3 points
- **Critères d'acceptation :**
  - Chaque ligne affiche l'étudiant, son email, la salle, la date, l'horaire et le statut.
  - Les réservations sont triées de façon lisible.
  - Un étudiant ne peut pas accéder à cette page.
  - Le nombre de résultats est affiché.

### US-24 — Filtrer les réservations

**En tant qu'** administrateur,  
**je veux** filtrer par date, salle et statut,  
**afin de** trouver rapidement une réservation.

- **Priorité :** Should — **Estimation :** 3 points
- **Critères d'acceptation :**
  - Les trois filtres peuvent être combinés.
  - Un bouton réinitialise les filtres.
  - Les valeurs invalides sont refusées avec un message.
  - Le tableau se met à jour sans erreur.

### US-25 — Annuler une réservation depuis l'administration

**En tant qu'** administrateur,  
**je veux** annuler une réservation future,  
**afin de** gérer un imprévu ou une demande particulière.

- **Priorité :** Must — **Estimation :** 2 points
- **Critères d'acceptation :**
  - L'action est disponible sur les réservations confirmées futures.
  - Une confirmation est demandée.
  - Le statut passe à `annulee` et le créneau est libéré.
  - Une réservation déjà commencée ne peut pas être annulée.

### US-26 — Consulter les étudiants

**En tant qu'** administrateur,  
**je veux** voir les étudiants inscrits et leur activité,  
**afin de** mieux comprendre l'usage du service.

- **Priorité :** Should — **Estimation :** 2 points
- **Critères d'acceptation :**
  - La liste affiche le nom, l'email, la date d'inscription et le nombre de réservations.
  - Les comptes administrateurs ne sont pas mélangés aux étudiants.
  - La page est protégée par le rôle administrateur.

### US-27 — Suivre l'utilisation des salles

**En tant qu'** administrateur,  
**je veux** des statistiques simples par salle,  
**afin de** identifier les espaces les plus demandés.

- **Priorité :** Should — **Estimation :** 3 points
- **Critères d'acceptation :**
  - Le nombre de réservations confirmées et le total d'heures sont affichés par salle.
  - Une barre de progression compare visuellement les salles.
  - Les statistiques proviennent de la base, sans données fictives.
  - Les réservations annulées ne sont pas comptées comme du temps occupé.

---

## 7. Qualité, sécurité et documentation

### US-28 — Protéger les mots de passe

**En tant qu'** utilisateur,  
**je veux** que mon mot de passe ne soit jamais stocké en clair,  
**afin de** limiter les conséquences d'une fuite de base.

- **Priorité :** Must — **Estimation :** 3 points
- **Critères d'acceptation :**
  - Le mot de passe est haché avec Werkzeug avant insertion.
  - Aucun mot de passe en clair n'apparaît dans la base.
  - La connexion utilise une comparaison de hachage.
  - Un test vérifie qu'un mot de passe erroné est refusé.

### US-29 — Protéger les formulaires contre le CSRF

**En tant que** développeur,  
**je veux** vérifier un jeton sur les requêtes modificatrices,  
**afin de** bloquer les soumissions forgées.

- **Priorité :** Must — **Estimation :** 2 points
- **Critères d'acceptation :**
  - Un jeton est généré dans la session et inséré dans les formulaires.
  - Toute requête POST sans jeton valide reçoit une erreur 400.
  - Le jeton est accepté lorsqu'il correspond à la session.
  - Le mécanisme peut être désactivé uniquement dans les tests.

### US-30 — Empêcher les doubles réservations au niveau de la base

**En tant qu'** administrateur,  
**je veux** une protection au-delà du code applicatif,  
**afin de** garantir l'absence de chevauchement même en cas de concurrence.

- **Priorité :** Must — **Estimation :** 5 points
- **Critères d'acceptation :**
  - Une transaction `BEGIN IMMEDIATE` encadre la vérification et l'insertion.
  - Un trigger refuse un chevauchement à l'insertion.
  - Un trigger refuse un chevauchement à la mise à jour.
  - Un test insère directement en base et vérifie l'erreur `CONFLIT_RESERVATION`.
  - Les réservations annulées ne bloquent pas un nouveau créneau.

### US-31 — Utiliser l'application sur tout écran

**En tant qu'** utilisateur,  
**je veux** une interface responsive,  
**afin de** réserver depuis un ordinateur, une tablette ou un téléphone.

- **Priorité :** Must — **Estimation :** 3 points
- **Critères d'acceptation :**
  - La navigation se replie correctement sur petit écran.
  - Les cartes et tableaux restent lisibles.
  - Les formulaires occupent la largeur disponible.
  - Les actions principales restent accessibles au clavier.

### US-32 — Disposer de tests automatisés

**En tant que** développeur,  
**je veux** une suite de tests reproductible,  
**afin de** vérifier les règles métier et les parcours critiques.

- **Priorité :** Must — **Estimation :** 5 points
- **Critères d'acceptation :**
  - Chaque test utilise une base SQLite temporaire isolée.
  - Les tests couvrent l'authentification, les rôles, les salles, les réservations,
    les conflits, l'API et le trigger.
  - La commande `python -m unittest discover -s tests -v` fonctionne.
  - Le résultat réel est conservé dans la documentation.

### US-33 — Documenter le projet

**En tant qu'** étudiante,  
**je veux** une documentation académique complète,  
**afin de** expliquer et défendre mes choix.

- **Priorité :** Must — **Estimation :** 3 points
- **Critères d'acceptation :**
  - Le cahier des charges, les récits, l'architecture, le backlog et les sprints
    sont documentés.
  - Les tests et le bilan de réflexion sont présents.
  - Le README permet une installation et une exécution autonomes.
  - Aucun diagramme UML n'est inclus, conformément à la consigne.

---

## 8. Priorisation et statut

| Priorité | Nombre de récits | Statut |
|---|---|---|
| Must | 29 | Terminés |
| Should | 4 | Terminés |
| Could | 0 | — |
| **Total** | **33** | **Terminés** |

Tous les récits du périmètre ont été réalisés. Les évolutions possibles sont
listées dans le rapport de réflexion et ne font pas partie de cette version.

## 9. Definition of Done

Un récit est considéré comme terminé lorsque :

1. le comportement est implémenté dans la couche appropriée ;
2. les règles métier sont vérifiées côté serveur ;
3. les messages d'erreur et de succès sont en français ;
4. l'interface est utilisable sur petit et grand écran ;
5. les tests existants passent ;
6. les cas critiques sont couverts par un test automatisé ;
7. la documentation est mise à jour si nécessaire.

## 10. Conclusion

Les récits utilisateurs structurent le projet autour de la valeur apportée aux
étudiants et à l'administration. Ils ont guidé le découpage du backlog, la
planification des sprints et la rédaction des tests. Les critères d'acceptation
constituent une base concrète pour vérifier la conformité du prototype.
