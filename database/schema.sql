-- Schéma QuietLibrary
-- SQLite ne propose pas de type « exclusion » comme PostgreSQL ; la
-- protection contre les chevauchements est donc assurée par deux triggers
-- BEFORE INSERT / BEFORE UPDATE, en complément du contrôle métier.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS utilisateurs (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    nom           TEXT    NOT NULL COLLATE NOCASE
                          CHECK (length(trim(nom)) BETWEEN 3 AND 80),
    email         TEXT    NOT NULL UNIQUE COLLATE NOCASE
                          CHECK (length(trim(email)) BETWEEN 5 AND 120),
    mot_de_passe  TEXT    NOT NULL,
    role          TEXT    NOT NULL DEFAULT 'etudiant'
                          CHECK (role IN ('etudiant', 'administrateur')),
    date_creation TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS salles (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    nom         TEXT    NOT NULL UNIQUE COLLATE NOCASE
                        CHECK (length(trim(nom)) BETWEEN 2 AND 80),
    capacite    INTEGER NOT NULL CHECK (capacite BETWEEN 1 AND 100),
    localisation TEXT   NOT NULL
                        CHECK (length(trim(localisation)) BETWEEN 2 AND 120),
    description TEXT    NOT NULL DEFAULT ''
                        CHECK (length(description) <= 600),
    statut      TEXT    NOT NULL DEFAULT 'disponible'
                        CHECK (statut IN ('disponible', 'indisponible'))
);

CREATE TABLE IF NOT EXISTS reservations (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    utilisateur_id    INTEGER NOT NULL,
    salle_id          INTEGER NOT NULL,
    date_reservation  TEXT    NOT NULL
                              CHECK (date(date_reservation) IS NOT NULL),
    heure_debut       TEXT    NOT NULL
                              CHECK (heure_debut GLOB '[0-2][0-9]:[0-5][0-9]'),
    heure_fin         TEXT    NOT NULL
                              CHECK (heure_fin GLOB '[0-2][0-9]:[0-5][0-9]'),
    statut            TEXT    NOT NULL DEFAULT 'confirmee'
                              CHECK (statut IN ('confirmee', 'annulee')),
    date_creation     TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    CONSTRAINT fk_reservation_utilisateur
        FOREIGN KEY (utilisateur_id) REFERENCES utilisateurs (id)
        ON DELETE CASCADE,
    CONSTRAINT fk_reservation_salle
        FOREIGN KEY (salle_id) REFERENCES salles (id)
        ON DELETE CASCADE,
    CONSTRAINT ck_reservation_horaires
        CHECK (heure_debut < heure_fin)
);

CREATE INDEX IF NOT EXISTS idx_reservations_salle_date
    ON reservations (salle_id, date_reservation, statut);

CREATE INDEX IF NOT EXISTS idx_reservations_utilisateur
    ON reservations (utilisateur_id, date_reservation);

CREATE INDEX IF NOT EXISTS idx_reservations_date
    ON reservations (date_reservation, statut);

-- Refuse toute nouvelle réservation confirmée qui chevauche une autre
-- réservation confirmée de la même salle et du même jour. Une réservation
-- qui se termine exactement à l'heure de début de la suivante reste permise
-- (comparaisons strictes).
CREATE TRIGGER IF NOT EXISTS trg_reservations_chevauchement_insert
BEFORE INSERT ON reservations
WHEN NEW.statut = 'confirmee'
BEGIN
    SELECT RAISE(ABORT, 'CONFLIT_RESERVATION')
    WHERE EXISTS (
        SELECT 1
        FROM reservations AS existante
        WHERE existante.salle_id = NEW.salle_id
          AND existante.date_reservation = NEW.date_reservation
          AND existante.statut = 'confirmee'
          AND existante.heure_debut < NEW.heure_fin
          AND existante.heure_fin > NEW.heure_debut
    );
END;

CREATE TRIGGER IF NOT EXISTS trg_reservations_chevauchement_update
BEFORE UPDATE OF salle_id, date_reservation, heure_debut, heure_fin, statut
ON reservations
WHEN NEW.statut = 'confirmee'
BEGIN
    SELECT RAISE(ABORT, 'CONFLIT_RESERVATION')
    WHERE EXISTS (
        SELECT 1
        FROM reservations AS existante
        WHERE existante.id <> NEW.id
          AND existante.salle_id = NEW.salle_id
          AND existante.date_reservation = NEW.date_reservation
          AND existante.statut = 'confirmee'
          AND existante.heure_debut < NEW.heure_fin
          AND existante.heure_fin > NEW.heure_debut
    );
END;
