"""Stockage PostgreSQL. Branche la logique relationnelle commune sur un serveur PostgreSQL."""

from datetime import datetime

import psycopg
from psycopg.rows import dict_row

from centre_numerique.exceptions import StockageError
from centre_numerique.storage._relationnel import StockageRelationnel

_SCHEMA = """
CREATE TABLE IF NOT EXISTS postes (
    id      INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nom     TEXT NOT NULL CHECK (length(trim(nom)) BETWEEN 1 AND 50),
    statut  TEXT NOT NULL DEFAULT 'en_service' CHECK (statut IN ('en_service', 'en_panne')),
    adresse TEXT
);
CREATE UNIQUE INDEX IF NOT EXISTS postes_nom_sans_casse ON postes (lower(nom));
CREATE TABLE IF NOT EXISTS usagers (
    id        INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nom       TEXT NOT NULL CHECK (length(trim(nom)) BETWEEN 1 AND 100),
    matricule TEXT NOT NULL UNIQUE CHECK (length(matricule) BETWEEN 3 AND 20)
);
CREATE TABLE IF NOT EXISTS sessions (
    id        INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    poste_id  INTEGER NOT NULL REFERENCES postes(id),
    usager_id INTEGER NOT NULL REFERENCES usagers(id),
    debut     TIMESTAMP NOT NULL,
    fin       TIMESTAMP,
    CHECK (fin IS NULL OR fin >= debut)
);
CREATE UNIQUE INDEX IF NOT EXISTS une_session_ouverte_par_poste
    ON sessions(poste_id) WHERE fin IS NULL;
CREATE UNIQUE INDEX IF NOT EXISTS une_session_ouverte_par_usager
    ON sessions(usager_id) WHERE fin IS NULL;
CREATE TABLE IF NOT EXISTS incidents (
    id          INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    poste_id    INTEGER NOT NULL REFERENCES postes(id),
    description TEXT NOT NULL CHECK (length(trim(description)) BETWEEN 1 AND 500),
    signale_le  TIMESTAMP NOT NULL,
    statut      TEXT NOT NULL DEFAULT 'ouvert' CHECK (statut IN ('ouvert', 'resolu')),
    resolu_le   TIMESTAMP,
    CHECK ((statut = 'resolu') = (resolu_le IS NOT NULL)),
    CHECK (resolu_le IS NULL OR resolu_le >= signale_le)
);
CREATE TABLE IF NOT EXISTS reservations (
    id        INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    poste_id  INTEGER NOT NULL REFERENCES postes(id),
    usager_id INTEGER NOT NULL REFERENCES usagers(id),
    debut     TIMESTAMP NOT NULL,
    fin       TIMESTAMP NOT NULL,
    CHECK (fin > debut)
);
CREATE TABLE IF NOT EXISTS pings (
    id         INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    poste_id   INTEGER NOT NULL REFERENCES postes(id),
    instant    TIMESTAMP NOT NULL,
    joignable  INTEGER NOT NULL CHECK (joignable IN (0, 1)),
    latence_ms DOUBLE PRECISION CHECK (latence_ms IS NULL OR latence_ms >= 0),
    CHECK ((joignable = 1) = (latence_ms IS NOT NULL))
);
CREATE TABLE IF NOT EXISTS logiciels (
    id      INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nom     TEXT NOT NULL CHECK (length(trim(nom)) > 0),
    version TEXT NOT NULL CHECK (length(trim(version)) > 0)
);
CREATE UNIQUE INDEX IF NOT EXISTS logiciels_nom_version
    ON logiciels (lower(nom), version);
CREATE TABLE IF NOT EXISTS installations (
    poste_id    INTEGER NOT NULL REFERENCES postes(id),
    logiciel_id INTEGER NOT NULL REFERENCES logiciels(id),
    PRIMARY KEY (poste_id, logiciel_id)
);
"""


class StockagePostgresql(StockageRelationnel):
    """Implementation de `Stockage` sur un serveur PostgreSQL."""

    _marqueur = "%s"
    _ERREURS = (psycopg.Error,)

    def __init__(self, dsn: str) -> None:
        """Ouvre la connexion et cree les tables si elles n'existent pas."""
        try:
            self._connexion = psycopg.connect(dsn, row_factory=dict_row)
            self._creer_schema()
        except psycopg.Error as erreur:
            raise StockageError(f"Impossible d'ouvrir la base PostgreSQL : {erreur}") from erreur

    def _creer_schema(self) -> None:
        """Cree les tables et index du schema PostgreSQL."""
        with self._connexion.cursor() as curseur:
            curseur.execute(_SCHEMA)
        self._connexion.commit()

    def _date_vers_db(self, instant: datetime) -> object:
        """Les colonnes PostgreSQL sont des TIMESTAMP : la date est passee telle quelle."""
        return instant

    def _date_depuis_db(self, valeur: object) -> datetime:
        """Relit une date TIMESTAMP (deja un datetime) ou un texte."""
        if isinstance(valeur, datetime):
            return valeur
        return datetime.fromisoformat(str(valeur))
