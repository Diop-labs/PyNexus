"""Stockage SQLite. Branche la logique relationnelle commune sur un fichier SQLite."""

import sqlite3
from datetime import datetime

from centre_numerique.exceptions import StockageError
from centre_numerique.storage._relationnel import StockageRelationnel

_SCHEMA = """
CREATE TABLE IF NOT EXISTS postes (
    id      INTEGER PRIMARY KEY,
    nom     TEXT NOT NULL UNIQUE COLLATE NOCASE CHECK (length(trim(nom)) BETWEEN 1 AND 50),
    statut  TEXT NOT NULL DEFAULT 'en_service' CHECK (statut IN ('en_service', 'en_panne')),
    adresse TEXT
);
CREATE TABLE IF NOT EXISTS usagers (
    id        INTEGER PRIMARY KEY,
    nom       TEXT NOT NULL CHECK (length(trim(nom)) BETWEEN 1 AND 100),
    matricule TEXT NOT NULL UNIQUE CHECK (length(matricule) BETWEEN 3 AND 20)
);
CREATE TABLE IF NOT EXISTS sessions (
    id        INTEGER PRIMARY KEY,
    poste_id  INTEGER NOT NULL REFERENCES postes(id),
    usager_id INTEGER NOT NULL REFERENCES usagers(id),
    debut     TEXT NOT NULL,
    fin       TEXT,
    CHECK (fin IS NULL OR fin >= debut)
);
CREATE UNIQUE INDEX IF NOT EXISTS une_session_ouverte_par_poste
    ON sessions(poste_id) WHERE fin IS NULL;
CREATE UNIQUE INDEX IF NOT EXISTS une_session_ouverte_par_usager
    ON sessions(usager_id) WHERE fin IS NULL;
CREATE TABLE IF NOT EXISTS incidents (
    id          INTEGER PRIMARY KEY,
    poste_id    INTEGER NOT NULL REFERENCES postes(id),
    description TEXT NOT NULL CHECK (length(trim(description)) BETWEEN 1 AND 500),
    signale_le  TEXT NOT NULL,
    statut      TEXT NOT NULL DEFAULT 'ouvert' CHECK (statut IN ('ouvert', 'resolu')),
    resolu_le   TEXT,
    CHECK ((statut = 'resolu') = (resolu_le IS NOT NULL)),
    CHECK (resolu_le IS NULL OR resolu_le >= signale_le)
);
CREATE TABLE IF NOT EXISTS reservations (
    id        INTEGER PRIMARY KEY,
    poste_id  INTEGER NOT NULL REFERENCES postes(id),
    usager_id INTEGER NOT NULL REFERENCES usagers(id),
    debut     TEXT NOT NULL,
    fin       TEXT NOT NULL,
    CHECK (fin > debut)
);
CREATE TABLE IF NOT EXISTS pings (
    id         INTEGER PRIMARY KEY,
    poste_id   INTEGER NOT NULL REFERENCES postes(id),
    instant    TEXT NOT NULL,
    joignable  INTEGER NOT NULL CHECK (joignable IN (0, 1)),
    latence_ms REAL CHECK (latence_ms IS NULL OR latence_ms >= 0),
    CHECK ((joignable = 1) = (latence_ms IS NOT NULL))
);
CREATE TABLE IF NOT EXISTS logiciels (
    id      INTEGER PRIMARY KEY,
    nom     TEXT NOT NULL COLLATE NOCASE CHECK (length(trim(nom)) > 0),
    version TEXT NOT NULL CHECK (length(trim(version)) > 0),
    UNIQUE (nom, version)
);
CREATE TABLE IF NOT EXISTS installations (
    poste_id    INTEGER NOT NULL REFERENCES postes(id),
    logiciel_id INTEGER NOT NULL REFERENCES logiciels(id),
    PRIMARY KEY (poste_id, logiciel_id)
);
"""


class StockageSqlite(StockageRelationnel):
    """Implementation de `Stockage` sur un fichier SQLite."""

    _marqueur = "?"
    _ERREURS = (sqlite3.Error,)

    def __init__(self, chemin: str) -> None:
        """Ouvre la connexion et cree les tables si elles n'existent pas."""
        try:
            self._connexion = sqlite3.connect(chemin)
            self._connexion.row_factory = sqlite3.Row
            self._connexion.execute("PRAGMA foreign_keys = ON")
            self._creer_schema()
        except sqlite3.Error as erreur:
            raise StockageError(f"Impossible d'ouvrir la base SQLite : {erreur}") from erreur

    def _creer_schema(self) -> None:
        """Cree les tables et index du schema SQLite."""
        self._connexion.executescript(_SCHEMA)
        self._connexion.commit()

    def _date_vers_db(self, instant: datetime) -> object:
        """Serialise une date en texte triable chronologiquement."""
        return instant.isoformat(sep=" ")

    def _date_depuis_db(self, valeur: object) -> datetime:
        """Relit une date stockee en texte."""
        return datetime.fromisoformat(str(valeur))
