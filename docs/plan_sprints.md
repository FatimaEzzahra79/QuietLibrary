# Plan de sprints — QuietLibrary

Ce document présente l'organisation retenue pour réaliser QuietLibrary. La
planification est **indicative** : elle décrit l'ordre logique des travaux et les
livrables attendus à chaque étape.

Le projet est découpé en un **Sprint 0 de cadrage**, puis **trois sprints de
réalisation**. Les durées sont exprimées en semaines de travail académique.

---

## 1. Organisation générale

| Élément | Choix |
|---|---|
| Méthode | Scrum allégé, adapté à un projet individuel |
| Rôle Product Owner | Bibliothèque universitaire (scénario) |
| Rôle Scrum Master / développeur | Étudiante |
| Durée d'un sprint | 1 à 2 semaines |
| Revue de sprint | Démonstration des parcours et des tests |
| Rétrospective | Trois points : réussi, difficile, à améliorer |
| Suivi | Backlog, Definition of Done, tests automatisés |

### Cérémonies

- **Sprint planning :** sélection des récits, découpage en tâches, estimation.
- **Point quotidien :** avancement, blocages, prochaine action.
- **Revue :** démonstration des pages et des règles métier.
- **Rétrospective :** bilan court et ajustement du sprint suivant.

### Environnement de travail

- Dépôt local du projet, code versionné.
- Base SQLite de développement et base temporaire pour les tests.
- Exécution locale avec `python run.py`.
- Vérification systématique avec `python -m unittest discover -s tests -v`.

---

## 2. Sprint 0 — Cadrage

**Objectif :** clarifier le besoin, le périmètre et les fondations techniques
avant de produire des fonctionnalités.

**Durée indicative :** 2 à 3 jours.

### Travaux

1. Rédiger le cahier des charges.
2. Identifier les acteurs et les parcours.
3. Rédiger les récits utilisateurs et le backlog initial.
4. Définir l'architecture en trois couches.
5. Concevoir le schéma SQLite : tables, clés, contraintes, index.
6. Choisir la stratégie anti-chevauchement.
7. Esquisser les écrans principaux et la palette visuelle.
8. Mettre en place la structure du projet et la configuration Flask.

### Livrables

- `docs/cahier_des_charges.md`
- `docs/user_stories.md`
- `docs/product_backlog.md`
- `database/schema.sql`
- `config.py`, `run.py`, squelette de l'application

### Critères de sortie

- Le périmètre inclus/exclu est validé.
- Les règles métier critiques sont écrites.
- Le schéma de base est prêt.
- Le backlog est estimé.

### Risques

| Risque | Impact | Mitigation |
|---|---|---|
| Périmètre trop large | Retard | Priorisation MoSCoW, exclusion explicite |
| Modèle de données instable | Refonte coûteuse | Revue du schéma avant le développement |
| Choix anti-conflit insuffisant | Doubles réservations | Transactions + triggers dès le départ |

---

## 3. Sprint 1 — Socle public, comptes et consultation

**Objectif :** livrer une application consultable, avec une identité visuelle,
des comptes fonctionnels et une première vérification de disponibilité.

**Durée indicative :** semaine 1.

**Charge :** 40 points.

### Récits sélectionnés

| Récit | Points |
|---|---|
| US-01 — Accueil | 2 |
| US-02 — Liste des salles | 3 |
| US-03 — Recherche | 2 |
| US-04 — Fiche salle | 3 |
| US-05 — Vérification de disponibilité | 5 |
| US-06 — Créneaux occupés | 3 |
| US-07 — Inscription | 5 |
| US-08 — Connexion | 3 |
| US-09 — Déconnexion | 1 |
| US-10 — Redirection selon rôle | 2 |
| US-11 — Protection par rôle | 3 |
| US-28 — Hachage des mots de passe | 3 |
| US-29 — CSRF | 2 |
| US-31 — Responsive | 3 |

### Tâches techniques

- Créer la fabrique Flask, les blueprints et les gestionnaires d'erreurs.
- Écrire le schéma et les repositories de lecture.
- Implémenter l'inscription, la connexion et la session.
- Ajouter les décorateurs de rôle et le CSRF.
- Construire le design system CSS (couleurs, typographie, cartes, boutons).
- Réaliser l'accueil, la liste, la fiche salle, la connexion et l'inscription.
- Ajouter la recherche instantanée et le widget de disponibilité.
- Écrire les premiers tests d'authentification et de salles.

### Livrable

Une application où un visiteur consulte les salles et vérifie les disponibilités,
et où un étudiant peut créer un compte et se connecter. Les pages protégées sont
déjà séparées par rôle.

### Démonstration

1. Parcours visiteur : accueil → salles → fiche → vérification de disponibilité.
2. Création d'un compte, déconnexion, connexion.
3. Tentative d'accès à `/admin` avec un compte étudiant → 403.
4. Vérification du hachage d'un mot de passe en base.
5. Exécution des tests d'authentification et de salles.

### Rétrospective

- **Réussi :** base visuelle cohérente et navigation publique complète.
- **Difficile :** gérer les paramètres de disponibilité et les formats de date.
- **À améliorer :** prévoir plus tôt les messages d'erreur et les états vides.

---

## 4. Sprint 2 — Réservation étudiante et fiabilité

**Objectif :** permettre à un étudiant de réserver, retrouver et annuler ses
créneaux, avec une protection forte contre les conflits.

**Durée indicative :** semaines 2 et 3.

**Charge :** 35 points.

### Récits sélectionnés

| Récit | Points |
|---|---|
| US-12 — Réserver une salle | 8 |
| US-13 — Messages de refus | 3 |
| US-14 — Confirmation | 2 |
| US-15 — Mes réservations | 3 |
| US-16 — Annulation | 3 |
| US-17 — Confidentialité | 3 |
| US-18 — Règles horaires | 3 |
| US-30 — Anti double réservation en base | 5 |
| US-32 — Tests automatisés | 5 |

### Tâches techniques

- Implémenter `reservation_service` et `reservation_repository`.
- Valider les dates, heures, horaires d'ouverture et créneaux futurs.
- Écrire la vérification de chevauchement et la transaction `BEGIN IMMEDIATE`.
- Ajouter les triggers SQLite d'insertion et de mise à jour.
- Construire le formulaire de réservation et son widget de disponibilité.
- Réaliser la confirmation, « Mes réservations » et l'annulation.
- Vérifier la propriété des réservations et les réponses 404.
- Écrire les tests de réservation, de conflit, d'API et de trigger.

### Livrable

Le parcours étudiant complet : choisir une salle, vérifier un créneau, réserver,
recevoir une confirmation, consulter et annuler ses réservations. Les doubles
réservations sont bloquées à deux niveaux.

### Démonstration

1. Réservation valide et affichage de la confirmation.
2. Tentative de réservation en conflit → message explicite.
3. Réservations consécutives 09:00–10:00 puis 10:00–11:00 → acceptées.
4. Annulation → le créneau redevient libre.
5. Insertion SQL directe en chevauchement → `CONFLIT_RESERVATION`.
6. Exécution de la suite de tests de réservation.

### Rétrospective

- **Réussi :** double protection applicative et base, tests des cas limites.
- **Difficile :** reproduire une concurrence réelle avec SQLite.
- **À améliorer :** documenter plus tôt les choix de transaction.

---

## 5. Sprint 3 — Administration, statistiques et finition

**Objectif :** fournir un espace d'administration complet, des indicateurs fiables
et finaliser la documentation et la qualité.

**Durée indicative :** semaine 4.

**Charge :** 30 points.

### Récits sélectionnés

| Récit | Points |
|---|---|
| US-19 — Tableau de bord admin | 5 |
| US-20 — Ajout d'une salle | 3 |
| US-21 — Modification d'une salle | 3 |
| US-22 — Suppression avec garde-fou | 3 |
| US-23 — Toutes les réservations | 3 |
| US-24 — Filtres | 3 |
| US-25 — Annulation admin | 2 |
| US-26 — Liste des étudiants | 2 |
| US-27 — Statistiques d'utilisation | 3 |
| US-33 — Documentation | 3 |

### Tâches techniques

- Construire le tableau de bord et ses indicateurs.
- Réaliser le CRUD des salles et le garde-fou de suppression.
- Ajouter la liste des réservations, les filtres et l'annulation admin.
- Afficher les étudiants et le nombre de leurs réservations.
- Calculer les statistiques d'utilisation par salle.
- Vérifier les accès 403 dans les deux sens.
- Compléter les tests, les captures et la documentation.
- Effectuer une revue finale de l'interface et des textes.

### Livrable

L'application complète, avec un espace administrateur distinct, des statistiques
issues de la base, une suite de 73 tests au vert et l'ensemble des documents
académiques.

### Démonstration

1. Connexion administrateur et tableau de bord.
2. Ajout, modification et suppression d'une salle.
3. Refus de suppression d'une salle avec réservation active.
4. Filtrage des réservations et annulation d'un créneau futur.
5. Consultation des étudiants et des statistiques.
6. Exécution complète des tests et présentation de la documentation.

### Rétrospective

- **Réussi :** espace admin complet et cohérent avec les règles métier.
- **Difficile :** garder une interface dense mais lisible sur petit écran.
- **À améliorer :** prévoir des tests d'interface automatisés dans une version
  future.

---

## 6. Vue d'ensemble

| Sprint | Objectif | Récits | Points | Statut |
|---|---|---|---|---|
| Sprint 0 | Cadrage | Préparation | — | Terminé |
| Sprint 1 | Socle public et comptes | 14 | 40 | Terminé |
| Sprint 2 | Réservation étudiante | 9 | 35 | Terminé |
| Sprint 3 | Administration et finition | 10 | 30 | Terminé |
| | **Total** | **33** | **105** | **Terminé** |

## 7. Risques transverses

| Risque | Probabilité | Impact | Réponse |
|---|---|---|---|
| Chevauchement mal géré | Moyenne | Critique | Transactions, triggers, tests dédiés |
| Périmètre qui s'élargit | Moyenne | Moyen | MoSCoW, backlog fermé, exclusions explicites |
| Ressources front-end indisponibles | Faible | Faible | Bootstrap, icônes et polices hébergés localement dans `app/static/` |
| Tests qui touchent la base réelle | Moyenne | Élevé | Base temporaire par test, seed désactivé |
| Dates de démonstration obsolètes | Moyenne | Faible | Seed calculé relativement à la date du jour |
| Temps insuffisant pour la documentation | Moyenne | Moyen | Documentation traitée comme un récit du backlog |
| Problème d'accessibilité | Faible | Moyen | Libellés, contrastes, navigation clavier, revue manuelle |

## 8. Indicateurs de réussite

- Tous les récits Must et Should sont terminés.
- Les 73 tests passent sur une base temporaire.
- Aucune double réservation n'est possible par l'interface ou par SQL direct.
- Les pages publiques, étudiantes et administrateur se rendent sans erreur.
- Le README permet une installation autonome.
- Les documents demandés sont présents et cohérents.

## 9. Bilan de planification

La progression du socle vers les fonctionnalités métier a limité les reprises.
Le Sprint 1, plus chargé, a posé les fondations réutilisées ensuite. Le Sprint 2
a concentré la complexité métier et les tests critiques. Le Sprint 3 a finalisé
l'administration et la documentation. La charge réelle est restée cohérente avec
l'objectif d'un prototype académique complet, sans fonctionnalités hors périmètre.
