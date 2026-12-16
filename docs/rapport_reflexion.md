# Rapport de réflexion — QuietLibrary

**Projet :** application web de réservation de salles de bibliothèque  
**Version :** 1.0 — décembre 2026  
**Cadre :** projet académique de développement web et de gestion de projet

---

## 1. Introduction

QuietLibrary est né d'un besoin simple : permettre à des étudiants de réserver une
salle de travail sans téléphone, sans tableau papier et sans risque de double
réservation. Derrière cette simplicité apparente, le projet touche à des sujets
techniques importants : authentification, contrôle d'accès, validation de données,
transactions, concurrence, ergonomie et tests.

Ce rapport revient sur la démarche suivie, les choix techniques, les difficultés
rencontrées et les améliorations envisageables. Il ne répète pas le cahier des
charges : il cherche à expliquer **pourquoi** le produit a été construit ainsi et
**ce qui serait fait différemment** dans une version suivante.

## 2. Démarche générale

Le projet a été mené comme un petit cycle produit :

1. **Cadrage** : compréhension du besoin, acteurs, périmètre, règles métier.
2. **Conception** : récits utilisateurs, backlog, architecture en trois couches,
   schéma de base.
3. **Réalisation** : développement par lots cohérents, du socle public vers la
   réservation puis l'administration.
4. **Vérification** : tests automatisés, contrôles de fumée, captures d'écran.
5. **Documentation** : cahier des charges, backlog, architecture, tests, guide.

Cette progression a évité de construire l'administration avant d'avoir stabilisé
le modèle de réservation. Elle a aussi permis de réutiliser le design system et
les mécanismes de sécurité dans tous les écrans.

## 3. Ce qui a bien fonctionné

### 3.1 Une architecture lisible

La séparation en trois couches a rendu le code plus facile à expliquer et à
faire évoluer :

- les routes restent courtes et lisibles ;
- les services expriment les règles métier en français ;
- les repositories centralisent le SQL ;
- les templates ne contiennent pas de logique complexe.

Cette organisation a facilité les tests : il est possible de vérifier une règle
via une route HTTP ou directement via un repository, sans mélanger les
responsabilités.

### 3.2 Une protection à deux niveaux

La double protection contre les chevauchements est l'un des points les plus
intéressants du projet :

1. une transaction `BEGIN IMMEDIATE` sérialise les demandes d'écriture ;
2. des triggers SQLite refusent un chevauchement même en cas d'insertion directe.

Cette approche « défense en profondeur » protège le service même si une future
route oublie un contrôle ou si un script manipule la base directement. Le test
R21 le démontre concrètement.

### 3.3 Une expérience utilisateur cohérente

L'interface a été pensée comme un produit réel, pas comme une démonstration
technique :

- palette marine, blanche et bleu clair ;
- cartes de salles avec identité visuelle ;
- messages d'erreur explicites ;
- états vides soignés ;
- tableaux lisibles ;
- adaptation aux petits écrans ;
- différenciation nette entre l'espace étudiant et l'espace administrateur.

Les captures d'écran montrent une interface stable sur ordinateur et une
navigation qui se replie correctement sur les largeurs plus faibles.

### 3.4 Des tests qui ont servi

Les 44 tests ne sont pas décoratifs. Plusieurs décisions ont été validées ou
corrigées grâce à eux :

- la vérification du hachage des mots de passe ;
- le refus des emails en double avec une casse différente ;
- l'autorisation des réservations consécutives ;
- la libération du créneau après annulation ;
- l'impossibilité d'annuler la réservation d'un autre étudiant ;
- le blocage d'une insertion SQL directe en chevauchement ;
- le comportement de l'API avec des paramètres invalides.

### 3.5 Une documentation produite en continu

Traiter la documentation comme un livrable à part entière a évité l'effet
« dernière nuit » : le cahier des charges, les récits, l'architecture et les
tests ont été rédigés au fur et à mesure. Le README et le guide d'utilisation
complètent la partie académique par une notice concrète.

## 4. Difficultés rencontrées

### 4.1 La concurrence avec SQLite

SQLite est simple à installer, mais la gestion de la concurrence demande de la
rigueur. Le mode autocommit par défaut et l'absence de type d'exclusion comme
PostgreSQL imposent de :

- ouvrir explicitement une transaction `BEGIN IMMEDIATE` ;
- vérifier les conflits dans la même transaction que l'insertion ;
- ajouter des triggers pour couvrir les écritures directes ;
- tester le comportement en contournant le service.

La difficulté principale n'est pas le SQL, mais la **cohérence du moment** :
entre la vérification et l'insertion, une autre requête pourrait passer. La
transaction immédiate résout ce problème pour le prototype.

### 4.2 Les dates et les heures

Les dates sont stockées en texte ISO (`AAAA-MM-JJ`) et les heures en `HH:MM`,
ce qui est lisible et triable. Mais cela demande une validation stricte :

- refuser une date passée ;
- refuser un début dans le passé le jour même ;
- comparer les heures correctement ;
- gérer les horaires d'ouverture configurables ;
- conserver des données de démonstration toujours futures.

Les tests ont aidé à couvrir les cas limites : début après fin, horaire hors
ouverture, annulation après le début du créneau.

### 4.3 La sécurité sans dépendance lourde

Le projet utilise une protection CSRF maison plutôt que Flask-WTF. Ce choix a
une valeur pédagogique : il oblige à comprendre la génération du jeton, son
insertion dans les formulaires et sa vérification. Il présente aussi un risque :
une implémentation maison peut contenir des failles.

Pour limiter ce risque :

- le jeton est généré avec `secrets.token_urlsafe` ;
- la comparaison utilise `hmac.compare_digest` ;
- toutes les méthodes modificatrices sont protégées ;
- un test vérifie le rejet sans jeton et l'acceptation avec jeton ;
- la désactivation n'est possible qu'en configuration de test.

Dans une version de production, Flask-WTF serait probablement préféré.

### 4.4 La frontière entre les rôles

Un étudiant ne doit pas accéder à l'administration, et un administrateur ne doit
pas utiliser l'espace étudiant. Cette séparation est simple à comprendre, mais
demande des contrôles systématiques :

- décorateurs sur chaque route ;
- redirection adaptée après connexion ;
- messages 403 cohérents ;
- tests dans les deux sens.

Le choix de refuser l'accès administrateur aux pages étudiantes est volontaire :
il évite les ambiguïtés et clarifie les interfaces.

### 4.5 Le responsive et la densité d'information

Les tableaux d'administration contiennent beaucoup de colonnes. Sur petit écran,
il faut éviter l'écrasement ou le débordement. La solution retenue combine :

- des tableaux scrollables horizontalement ;
- des colonnes masquées ou simplifiées ;
- des cartes empilées ;
- des boutons qui ne se coupent pas ;
- des points de rupture progressifs.

Le résultat reste perfectible sur les très petits écrans, mais il est utilisable
et cohérent.

### 4.6 L'isolation des tests

Les premiers tests ont révélé un piège : le module de démonstration supposait que
le schéma existait déjà. La correction a été d'appeler `ensure_schema()` avant le
seed. De manière générale, chaque test crée sa propre base temporaire, ce qui
évite les effets de bord entre tests.

## 5. Choix techniques et arbitrages

### 5.1 Flask plutôt qu'un framework plus lourd

Flask a été choisi pour sa légèreté et sa lisibilité. Il permet de montrer
explicitement les routes, les services et les repositories, sans « magie » de
framework. Django aurait apporté davantage de fonctionnalités (admin, ORM,
migrations), mais aurait masqué une partie de l'architecture que le projet
cherche à démontrer.

### 5.2 SQLite plutôt qu'un SGBD serveur

SQLite est parfait pour un prototype académique :

- aucune installation de serveur ;
- un fichier unique ;
- transactions ACID ;
- contraintes et triggers ;
- sauvegarde facile.

Ses limites (concurrence en écriture, pas de véritables types, comportement
propre à SQLite) sont acceptables pour ce périmètre. Une version multi-utilisateurs
intensive migrerait vers PostgreSQL.

### 5.3 Pas d'ORM

L'absence d'ORM est un choix pédagogique. Elle oblige à écrire les jointures, les
filtres et les insertions à la main, tout en gardant la maîtrise des performances
et du SQL. En contrepartie, le code est plus verbeux et les migrations doivent
être gérées manuellement. Pour un projet plus gros, un ORM ou un query builder
serait sans doute plus productif.

### 5.4 Bootstrap et ressources CDN

Bootstrap accélère la construction d'une interface responsive et professionnelle.
Les polices et icônes via CDN donnent un rendu soigné sans alourdir le dépôt.
Le compromis est une dépendance réseau : sans Internet, l'application reste
fonctionnelle mais la typographie et les icônes peuvent être dégradées. Une
version de production hébergerait ces ressources localement.

### 5.5 Suppression en cascade des réservations

Lorsqu'une salle est supprimée, ses réservations passées ou annulées sont
supprimées par la clé étrangère `ON DELETE CASCADE`. Ce choix simplifie le schéma
et évite des réservations orphelines. Il a un coût : l'historique disparaît. Une
version future pourrait utiliser une suppression logique (`archivee`) ou
conserver les réservations avec une clé nullable.

## 6. Ce que je ferais différemment

1. **Ajouter Flask-WTF** pour bénéficier d'une protection CSRF éprouvée et de
   formulaires plus structurés.
2. **Mettre en place des migrations** (Flask-Migrate/Alembic) au lieu de recréer
   le schéma avec `executescript`.
3. **Ajouter des emails transactionnels** de confirmation et de rappel.
4. **Paginer** les listes d'administration et ajouter une recherche côté serveur.
5. **Écrire davantage de tests d'interface** avec Playwright ou Selenium.
6. **Externaliser la configuration** dans un fichier `.env` chargé au démarrage.
7. **Héberger Bootstrap et les polices localement** pour un fonctionnement hors
   ligne.
8. **Ajouter un audit d'accessibilité** et tester avec un lecteur d'écran.
9. **Prévoir une gestion des comptes administrateurs** depuis l'interface, plutôt
   que de les créer uniquement par le seed.
10. **Utiliser PostgreSQL** si l'application doit supporter une charge réelle.

## 7. Limites du prototype

- Pas d'email ni de notification.
- Pas de réinitialisation de mot de passe.
- Pas de gestion de plusieurs bibliothèques.
- Pas de réservation récurrente ni de liste d'attente.
- Pas de pagination des grandes listes.
- Pas de journal d'audit des actions administratives.
- Pas de tests de charge ni de tests de sécurité intrusifs.
- Suppression des réservations historiques lors de la suppression d'une salle.
- Dépendance aux CDN pour le rendu visuel complet.
- Serveur de développement Flask, non destiné à la production.

Ces limites sont explicites dans le README et le cahier des charges. Elles ne
remettent pas en cause le fonctionnement du prototype dans son périmètre.

## 8. Pistes d'évolution

### Court terme

- Emails de confirmation et de rappel.
- Réinitialisation du mot de passe.
- Pagination et recherche serveur.
- Hébergement local des ressources front-end.
- Gestion des comptes administrateurs.

### Moyen terme

- Migration vers PostgreSQL.
- Migrations de schéma versionnées.
- File d'attente pour les créneaux complets.
- Export CSV des réservations.
- Journal d'audit.
- Limitation de débit sur la connexion.

### Long terme

- Authentification fédérée avec l'université (CAS/OAuth).
- Application mobile ou PWA.
- Synchronisation d'agenda (ICS).
- Tableau de bord analytique avancé.
- Déploiement conteneurisé avec supervision et sauvegardes.

## 9. Apprentissages personnels

Ce projet a renforcé plusieurs compétences :

- **Conception** : passer d'un besoin flou à un backlog et à un schéma de données.
- **Architecture** : garder les responsabilités séparées et expliciter les
  dépendances.
- **SQL** : écrire des requêtes paramétrées, des jointures, des index et des
  triggers.
- **Sécurité** : comprendre les rôles, le CSRF, le hachage et la confidentialité
  des ressources.
- **Tests** : isoler les données, tester les cas limites et vérifier les résultats
  au lieu de les supposer.
- **UX** : écrire des messages utiles, prévoir les états vides et adapter
  l'interface aux petits écrans.
- **Gestion de projet** : prioriser, découper, documenter et accepter de reporter
  des idées hors périmètre.

La leçon la plus importante est peut-être la suivante : **la fiabilité d'une
réservation ne se joue pas dans le formulaire, mais dans la transaction et dans
la base**. L'interface guide l'utilisateur ; elle ne garantit rien à elle seule.

## 10. Conclusion

QuietLibrary atteint les objectifs fixés : une application web complète, une
interface soignée, une séparation stricte des couches, une protection réelle
contre les doubles réservations, 44 tests au vert et une documentation
académique exploitable.

Le prototype reste volontairement limité à un périmètre maîtrisé. Les pistes
d'évolution sont identifiées et l'architecture permet de les accueillir sans
refonte majeure. Ce projet constitue une base solide pour une version de
production, à condition d'ajouter les briques d'exploitation, de sécurité et
d'accessibilité qui dépassent le cadre académique.

Les diagrammes UML (cas d'utilisation, classes, séquence) ne sont pas inclus dans
ce livrable, conformément à la consigne : ils seront réalisés séparément pour la
présentation du projet.
