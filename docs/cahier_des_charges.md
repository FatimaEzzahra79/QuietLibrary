# Cahier des charges — QuietLibrary

**Projet :** application web de réservation de salles de travail  
**Commanditaire :** bibliothèque universitaire (scénario pédagogique)  
**Public cible :** étudiants et personnel administratif de la bibliothèque  
**Version :** 1.0 — décembre 2026

---

## 1. Contexte

Les bibliothèques universitaires mettent à disposition des salles de travail
individuel ou collectif. Dans de nombreux établissements, la réservation se fait
encore par un tableau papier, par email ou par un système peu lisible. Ces méthodes
entraînent des doubles réservations, des déplacements inutiles et une mauvaise
visibilité sur l'occupation réelle des espaces.

**QuietLibrary** est une application web qui centralise la consultation des salles
et la réservation de créneaux. Elle s'adresse à trois publics :

- les visiteurs, qui découvrent l'offre de salles ;
- les étudiants, qui réservent et gèrent leurs créneaux ;
- les administrateurs, qui maintiennent le catalogue et supervisent l'utilisation.

Le projet est réalisé dans le cadre d'un exercice académique. Il sert aussi de
support à une démarche de gestion de projet : cahier des charges, récits
utilisateurs, backlog, planification de sprints, architecture, tests et bilan.

## 2. Problématique

> Comment permettre à un étudiant de réserver une salle de travail en quelques
> clics, sans risque de double réservation, tout en donnant à l'administration une
> vision fiable des salles et des créneaux ?

Cette problématique se décompose en trois questions :

1. Comment présenter clairement les salles et leurs disponibilités ?
2. Comment garantir qu'un créneau ne peut jamais être attribué deux fois ?
3. Comment distinguer simplement les usages étudiants et les usages
   administratifs, sans complexifier l'expérience ?

## 3. Objectifs

### 3.1 Objectif général

Concevoir et réaliser une application web complète, fonctionnelle et testée,
permettant la réservation de salles de bibliothèque dans un cadre universitaire.

### 3.2 Objectifs spécifiques

- Offrir une consultation publique attractive des salles disponibles.
- Permettre à un étudiant de créer un compte, se connecter et réserver.
- Vérifier les conflits de créneaux côté serveur et au niveau de la base.
- Permettre à l'étudiant de retrouver et d'annuler ses propres réservations.
- Fournir à l'administrateur des outils de gestion des salles et des réservations.
- Afficher des indicateurs d'utilisation simples.
- Respecter une séparation stricte entre présentation, métier et données.
- Livrer une documentation académique et des tests automatisés reproductibles.

## 4. Acteurs et rôles

| Acteur | Description | Droits principaux |
|---|---|---|
| Visiteur | Personne non connectée | Consulter l'accueil, les salles, les disponibilités ; s'inscrire ; se connecter |
| Étudiant | Compte avec le rôle `etudiant` | Réserver, consulter et annuler ses propres réservations |
| Administrateur | Compte avec le rôle `administrateur` | Gérer les salles, consulter toutes les réservations, gérer les comptes étudiants |
| Système | Application et base SQLite | Valider les règles, sécuriser les transactions, journaliser les erreurs |

Un administrateur ne peut pas utiliser l'espace étudiant et inversement. Les
interfaces sont distinctes et les routes sont protégées par rôle.

## 5. Périmètre

### 5.1 Inclus

- Site public : accueil, liste des salles, fiche salle.
- Inscription, connexion, déconnexion.
- Vérification de disponibilité en direct.
- Réservation, confirmation, historique, annulation.
- Tableau de bord étudiant.
- Tableau de bord administrateur.
- CRUD des salles avec garde-fou à la suppression.
- Consultation et filtrage de toutes les réservations.
- Consultation des étudiants et statistiques d'utilisation.
- Base SQLite avec contraintes et triggers.
- Tests automatisés et documentation.

### 5.2 Exclu de cette version

- Envoi d'emails de confirmation ou de rappel.
- Réinitialisation de mot de passe par email.
- Authentification fédérée (CAS, OAuth, SSO universitaire).
- Paiement, facturation ou gestion de sanctions.
- Réservation récurrente ou liste d'attente.
- Gestion de plusieurs bibliothèques ou sites.
- Application mobile native.
- Export PDF ou Excel des statistiques.
- Notifications temps réel (WebSocket).
- Haute disponibilité et déploiement en production.

Ces éléments peuvent faire l'objet d'évolutions ultérieures.

## 6. Besoins fonctionnels

Les besoins sont numérotés `EF-xx`. Chaque besoin est relié à un ou plusieurs
critères d'acceptation dans la section 10.

### 6.1 Consultation publique

| ID | Besoin | Priorité |
|---|---|---|
| EF-01 | Afficher une page d'accueil présentant le service et les salles disponibles. | Must |
| EF-02 | Afficher la liste des salles avec nom, capacité, localisation et statut. | Must |
| EF-03 | Permettre une recherche instantanée par nom ou localisation. | Should |
| EF-04 | Afficher la fiche détaillée d'une salle (description, capacité, localisation, horaires). | Must |
| EF-05 | Vérifier la disponibilité d'une salle pour une date et un créneau. | Must |
| EF-06 | Afficher les créneaux déjà occupés d'une salle pour une date. | Must |

### 6.2 Comptes et authentification

| ID | Besoin | Priorité |
|---|---|---|
| EF-07 | Permettre à un visiteur de créer un compte étudiant. | Must |
| EF-08 | Vérifier l'unicité de l'adresse email, sans tenir compte de la casse. | Must |
| EF-09 | Hacher le mot de passe avant stockage. | Must |
| EF-10 | Permettre la connexion avec email et mot de passe. | Must |
| EF-11 | Permettre la déconnexion et la destruction de la session. | Must |
| EF-12 | Rediriger l'utilisateur vers l'espace correspondant à son rôle. | Must |
| EF-13 | Protéger les pages étudiantes et administrateur par rôle. | Must |

### 6.3 Réservations étudiantes

| ID | Besoin | Priorité |
|---|---|---|
| EF-14 | Réserver une salle disponible pour une date et un créneau. | Must |
| EF-15 | Refuser une réservation en conflit avec un message compréhensible. | Must |
| EF-16 | Autoriser deux réservations consécutives sans chevauchement. | Must |
| EF-17 | Afficher une confirmation après la réservation. | Must |
| EF-18 | Afficher les réservations à venir et l'historique de l'étudiant. | Must |
| EF-19 | Annuler une réservation qui n'a pas encore commencé. | Must |
| EF-20 | Interdire l'accès aux réservations d'un autre étudiant. | Must |
| EF-21 | Refuser une salle indisponible, une date passée ou un horaire invalide. | Must |

### 6.4 Administration

| ID | Besoin | Priorité |
|---|---|---|
| EF-22 | Afficher un tableau de bord avec les indicateurs clés. | Must |
| EF-23 | Ajouter une salle avec validation des champs. | Must |
| EF-24 | Modifier une salle existante. | Must |
| EF-25 | Supprimer une salle uniquement si aucune réservation active n'existe. | Must |
| EF-26 | Consulter toutes les réservations, avec les informations étudiant et salle. | Must |
| EF-27 | Filtrer les réservations par date, salle et statut. | Should |
| EF-28 | Annuler une réservation future depuis l'administration. | Must |
| EF-29 | Consulter la liste des étudiants et leur volume de réservations. | Should |
| EF-30 | Afficher des statistiques d'utilisation par salle. | Should |

### 6.5 API et interactions

| ID | Besoin | Priorité |
|---|---|---|
| EF-31 | Exposer une API JSON de disponibilité pour l'interface. | Should |
| EF-32 | Mettre à jour l'affichage des créneaux occupés sans recharger la page. | Should |
| EF-33 | Afficher des messages d'erreur et de succès lisibles. | Must |

## 7. Besoins non fonctionnels

| ID | Besoin | Critère d'évaluation |
|---|---|---|
| ENF-01 | Architecture en trois couches | Les routes n'accèdent pas directement à SQLite ; les services orchestrent les repositories |
| ENF-02 | Maintenabilité | Code lisible, responsabilités séparées, noms explicites, pas de duplication majeure |
| ENF-03 | Sécurité des mots de passe | Aucun mot de passe en clair en base ; hachage Werkzeug |
| ENF-04 | Sécurité des formulaires | Jeton CSRF sur les requêtes modificatrices |
| ENF-05 | Sécurité des accès | Contrôle de rôle et de propriété côté serveur |
| ENF-06 | Fiabilité des réservations | Aucun chevauchement possible, même en cas de requêtes simultanées |
| ENF-07 | Ergonomie | Interface en français, messages explicites, parcours en quelques étapes |
| ENF-08 | Responsive design | Utilisation confortable sur ordinateur, tablette et téléphone |
| ENF-09 | Accessibilité de base | Contrastes, libellés de formulaires, navigation clavier, attributs ARIA utiles |
| ENF-10 | Performance locale | Pages rendues en moins d'une seconde sur une base de démonstration |
| ENF-11 | Testabilité | Base temporaire par test, exécution reproductible avec `unittest` |
| ENF-12 | Documentation | Documents académiques en français, résultats de tests réels |

## 8. Contraintes techniques

- **Langages :** HTML5, CSS3, JavaScript, Python.
- **Framework :** Flask.
- **Base de données :** SQLite.
- **Tests :** module `unittest` de Python.
- **Interface :** Bootstrap 5 et Bootstrap Icons via CDN, polices Google Fonts.
- **Architecture :** trois couches distinctes (présentation, métier, données).
- **Pas d'ORM :** requêtes SQL paramétrées avec `sqlite3`.
- **Pas de diagrammes UML** dans les livrables : ils seront produits séparément.
- **Environnement de validation :** Windows, Python 3.14.3, Flask 3.1.3.

## 9. Contraintes de sécurité

- Les mots de passe ne doivent jamais être stockés ou journalisés en clair.
- Les requêtes SQL doivent être paramétrées.
- Les routes sensibles doivent vérifier la session et le rôle.
- Les réservations doivent être vérifiées côté serveur, jamais uniquement en JS.
- La base doit empêcher les chevauchements même en cas de contournement de
  l'application.
- Les erreurs ne doivent pas révéler l'existence d'une réservation appartenant à
  un autre étudiant.
- La clé `SECRET_KEY` doit être remplacée par une valeur robuste en production.
- Les cookies doivent être `HttpOnly` et `SameSite=Lax` ; `Secure` en HTTPS.

## 10. Critères d'acceptation

### 10.1 Parcours étudiant

1. Un visiteur peut consulter les salles sans compte.
2. Il peut créer un compte avec un email unique et un mot de passe d'au moins
   8 caractères contenant lettre et chiffre.
3. Après connexion, il arrive sur son tableau de bord.
4. Il peut réserver un créneau libre et voit une confirmation.
5. Une tentative de réservation en conflit est refusée avec un message clair.
6. Il peut annuler une réservation future ; le créneau redevient disponible.
7. Il ne voit pas les réservations d'un autre étudiant.
8. Il ne peut pas accéder aux pages d'administration.

### 10.2 Parcours administrateur

1. L'administrateur se connecte et arrive sur son tableau de bord.
2. Il peut ajouter une salle et la voir apparaître dans la liste.
3. Il peut modifier une salle.
4. Il peut supprimer une salle sans réservation active.
5. La suppression est refusée si une réservation active existe.
6. Il peut consulter et filtrer toutes les réservations.
7. Il peut annuler une réservation future.
8. Il ne peut pas accéder aux pages étudiantes.

### 10.3 Critères techniques

- Les 44 tests automatisés passent.
- Le trigger SQLite refuse une insertion directe en chevauchement.
- Une requête POST sans jeton CSRF est rejetée avec le code 400.
- Les pages publiques, étudiantes et administrateur se rendent sans erreur.
- La documentation est présente et cohérente avec le code.

## 11. Livrables

| Livrable | Emplacement |
|---|---|
| Code source complet | `app/`, `database/`, `config.py`, `run.py` |
| Base et données de démonstration | `instance/quietlibrary.db` (générée) |
| Tests automatisés | `tests/` |
| Journal de tests réel | `docs/test_results.txt` |
| Cahier des charges | `docs/cahier_des_charges.md` |
| Récits utilisateurs | `docs/user_stories.md` |
| Architecture | `docs/architecture.md` |
| Backlog | `docs/product_backlog.md` |
| Plan de sprints | `docs/plan_sprints.md` |
| Stratégie et résultats de tests | `docs/tests.md` |
| Rapport de réflexion | `docs/rapport_reflexion.md` |
| Prototype et extraits de code | `docs/prototype.md` |
| Guide d'utilisation | `docs/guide_utilisation.md` |
| Captures d'écran | `docs/screenshots/` |
| Notice d'installation | `README.md` |

## 12. Hypothèses

- Une salle appartient à une seule bibliothèque.
- Une réservation concerne un seul créneau continu.
- Les horaires d'ouverture sont identiques tous les jours.
- Un étudiant peut réserver plusieurs créneaux, y compris le même jour, tant
  qu'ils ne se chevauchent pas.
- Les réservations sont nominatives.
- L'administrateur est un personnel autorisé, créé avec les données de
  démonstration ou par un futur module de gestion des comptes.
- La date et l'heure du serveur sont considérées comme fiables.

## 13. Glossaire

| Terme | Définition |
|---|---|
| Créneau | Intervalle continu défini par une date, une heure de début et une heure de fin |
| Chevauchement | Situation où deux réservations confirmées partagent au moins une minute sur la même salle et la même date |
| Réservation active | Réservation confirmée dont le créneau n'est pas encore terminé |
| Conflit | Refus d'une réservation à cause d'un chevauchement |
| Rôle | Statut d'un compte : `etudiant` ou `administrateur` |
| Trigger | Déclencheur SQLite exécuté automatiquement avant une insertion ou une mise à jour |
| CSRF | Cross-Site Request Forgery : attaque consistant à faire soumettre un formulaire à l'insu de l'utilisateur |
| Trois couches | Séparation présentation / logique métier / accès aux données |

## 14. Conclusion

Ce cahier des charges fixe un périmètre réaliste pour un prototype académique
complet. Il privilégie la fiabilité des réservations, la clarté de l'interface et
la séparation des responsabilités. Les fonctionnalités exclues sont identifiées
pour permettre une évolution progressive vers un service de production.
