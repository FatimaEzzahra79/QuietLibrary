# Product Backlog — QuietLibrary

Le backlog regroupe l'ensemble des fonctionnalités du produit, ordonnées par
valeur et par dépendance. Il sert de référence pour la planification des sprints
et le suivi de l'avancement.

- **Nombre de récits :** 33
- **Charge totale estimée :** 105 points d'histoire
- **Méthode de priorisation :** MoSCoW (Must / Should / Could)
- **État du projet :** tous les récits du périmètre sont terminés
- **Version :** 1.0 — décembre 2026

---

## 1. Épopées

| ID | Épopée | Objectif | Récits | Points |
|---|---|---|---|---|
| EP-01 | Découverte | Présenter le service et permettre la consultation des salles | US-01 à US-06 | 18 |
| EP-02 | Comptes et accès | Ouvrir un espace personnel sécurisé | US-07 à US-11 | 14 |
| EP-03 | Réservation étudiante | Réserver sans conflit et gérer ses créneaux | US-12 à US-18 | 25 |
| EP-04 | Administration | Gérer les salles, les réservations et les étudiants | US-19 à US-27 | 27 |
| EP-05 | Qualité et sécurité | Fiabiliser, sécuriser, tester et documenter | US-28 à US-33 | 21 |
| | **Total** | | **33 récits** | **105** |

## 2. Backlog priorisé

### EP-01 — Découverte

| ID | Récit | Priorité | Points | Sprint | Statut | Dépend de |
|---|---|---|---|---|---|---|
| US-01 | Page d'accueil présentant le service | Must | 2 | 1 | Terminé | — |
| US-02 | Liste des salles avec informations essentielles | Must | 3 | 1 | Terminé | — |
| US-03 | Recherche instantanée par nom ou localisation | Should | 2 | 1 | Terminé | US-02 |
| US-04 | Fiche détaillée d'une salle | Must | 3 | 1 | Terminé | US-02 |
| US-05 | Vérification de disponibilité d'un créneau | Must | 5 | 1 | Terminé | US-04 |
| US-06 | Affichage des créneaux occupés d'une journée | Must | 3 | 1 | Terminé | US-05 |

### EP-02 — Comptes et accès

| ID | Récit | Priorité | Points | Sprint | Statut | Dépend de |
|---|---|---|---|---|---|---|
| US-07 | Création d'un compte étudiant | Must | 5 | 1 | Terminé | — |
| US-08 | Connexion sécurisée | Must | 3 | 1 | Terminé | US-07 |
| US-09 | Déconnexion | Must | 1 | 1 | Terminé | US-08 |
| US-10 | Redirection selon le rôle | Must | 2 | 1 | Terminé | US-08 |
| US-11 | Protection des espaces par rôle | Must | 3 | 1 | Terminé | US-08 |

### EP-03 — Réservation étudiante

| ID | Récit | Priorité | Points | Sprint | Statut | Dépend de |
|---|---|---|---|---|---|---|
| US-12 | Réservation d'une salle | Must | 8 | 2 | Terminé | US-05, US-08 |
| US-13 | Message explicite en cas de refus | Must | 3 | 2 | Terminé | US-12 |
| US-14 | Page de confirmation | Must | 2 | 2 | Terminé | US-12 |
| US-15 | Consultation de mes réservations | Must | 3 | 2 | Terminé | US-12 |
| US-16 | Annulation d'une réservation future | Must | 3 | 2 | Terminé | US-15 |
| US-17 | Confidentialité des réservations | Must | 3 | 2 | Terminé | US-15 |
| US-18 | Respect des règles horaires | Must | 3 | 2 | Terminé | US-12 |

### EP-04 — Administration

| ID | Récit | Priorité | Points | Sprint | Statut | Dépend de |
|---|---|---|---|---|---|---|
| US-19 | Tableau de bord administrateur | Must | 5 | 3 | Terminé | US-08 |
| US-20 | Ajout d'une salle | Must | 3 | 3 | Terminé | US-19 |
| US-21 | Modification d'une salle | Must | 3 | 3 | Terminé | US-20 |
| US-22 | Suppression avec garde-fou | Must | 3 | 3 | Terminé | US-21, US-12 |
| US-23 | Consultation de toutes les réservations | Must | 3 | 3 | Terminé | US-12 |
| US-24 | Filtrage des réservations | Should | 3 | 3 | Terminé | US-23 |
| US-25 | Annulation d'une réservation par l'admin | Must | 2 | 3 | Terminé | US-23 |
| US-26 | Consultation des étudiants | Should | 2 | 3 | Terminé | US-07 |
| US-27 | Statistiques d'utilisation des salles | Should | 3 | 3 | Terminé | US-12, US-19 |

### EP-05 — Qualité et sécurité

| ID | Récit | Priorité | Points | Sprint | Statut | Dépend de |
|---|---|---|---|---|---|---|
| US-28 | Hachage des mots de passe | Must | 3 | 1 | Terminé | US-07 |
| US-29 | Protection CSRF | Must | 2 | 1 | Terminé | US-07 |
| US-30 | Anti double réservation en base | Must | 5 | 2 | Terminé | US-12 |
| US-31 | Interface responsive | Must | 3 | 1 | Terminé | US-01 |
| US-32 | Tests automatisés | Must | 5 | 2 | Terminé | US-12 |
| US-33 | Documentation académique | Must | 3 | 3 | Terminé | Tous |

## 3. Répartition par sprint

| Sprint | Objectif | Récits | Points |
|---|---|---|---|
| Sprint 0 | Cadrage, architecture, schéma, maquettes | Préparation | — |
| Sprint 1 | Socle public, comptes, consultation et sécurité | US-01 à US-11, US-28, US-29, US-31 | 40 |
| Sprint 2 | Réservation étudiante et fiabilité | US-12 à US-18, US-30, US-32 | 35 |
| Sprint 3 | Administration, statistiques et documentation | US-19 à US-27, US-33 | 30 |
| | **Total** | **33 récits** | **105** |

La charge du Sprint 1 est volontairement plus élevée : elle contient le socle
technique, le design system et l'authentification, réutilisés ensuite par les
autres fonctionnalités.

## 4. Répartition par priorité

| Priorité | Récits | Points | Part |
|---|---|---|---|
| Must | 29 | 95 | 90,5 % |
| Should | 4 | 10 | 9,5 % |
| Could | 0 | 0 | 0 % |
| **Total** | **33** | **105** | **100 %** |

Les récits Must couvrent le parcours critique : consulter, réserver, annuler,
administrer et sécuriser. Les récits Should améliorent le confort et la
supervision sans bloquer la livraison.

## 5. Définition of Ready (DoR)

Un récit peut entrer dans un sprint lorsque :

1. sa valeur utilisateur est claire ;
2. ses critères d'acceptation sont rédigés ;
3. sa charge est estimée ;
4. ses dépendances sont identifiées ;
5. les écrans ou composants concernés sont connus ;
6. le comportement peut être testé.

## 6. Definition of Done (DoD)

Un récit est terminé lorsque :

1. le code est implémenté dans la couche adéquate ;
2. les règles sont vérifiées côté serveur ;
3. les messages utilisateur sont en français et compréhensibles ;
4. l'affichage est responsive ;
5. les tests existants passent ;
6. un test automatisé couvre le cas critique lorsque cela est pertinent ;
7. la documentation est mise à jour.

## 7. Plan de livraison

| Version | Contenu | Sprint |
|---|---|---|
| v0.1 — Socle | Accueil, salles, comptes, rôles, design system | Sprint 1 |
| v0.2 — Réservation | Réservation, confirmation, historique, annulation, anti-conflit | Sprint 2 |
| v1.0 — Complet | Administration, statistiques, tests complets, documentation | Sprint 3 |

## 8. Éléments hors backlog initial

Les idées suivantes ont été identifiées mais volontairement reportées :

- notifications par email ;
- réinitialisation du mot de passe ;
- liste d'attente ;
- réservation récurrente ;
- export CSV/PDF ;
- gestion de plusieurs bibliothèques ;
- tableau de bord analytique avancé ;
- application mobile.

Elles sont décrites dans le rapport de réflexion comme pistes d'évolution.

## 9. Suivi et ajustements

Le backlog a été ajusté au fil du projet :

- la vérification asynchrone de disponibilité, initialement prévue comme un
  simple complément, est devenue un récit Must (US-05/US-06) en raison de son
  impact sur l'expérience ;
- la protection en base (US-30) a été ajoutée après l'analyse du risque de
  concurrence ;
- la recherche instantanée et les filtres administrateur ont été conservés en
  Should pour ne pas retarder le cœur du service ;
- la documentation a été traitée comme un récit à part entière afin de produire
  des livrables exploitables.

## 10. Conclusion

Le backlog couvre l'ensemble du périmètre validé, avec une progression cohérente
du socle vers les fonctionnalités avancées. Les dépendances ont été respectées et
les 33 récits sont terminés. Les éléments reportés constituent une base saine pour
une version ultérieure.
