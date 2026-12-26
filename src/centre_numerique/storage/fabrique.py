"""Choix du stockage selon l'environnement. Proprietaire : B.

B branche ici SQLite puis PostgreSQL : le reste du programme ne change pas.
"""

import os
from collections.abc import Mapping
from pathlib import Path

from centre_numerique.config import BASE_SQLITE_PAR_DEFAUT, VARIABLE_BASE, VARIABLE_DSN
from centre_numerique.exceptions import ConfigurationError
from centre_numerique.storage.base import Stockage
from centre_numerique.storage.memory import StockageMemoire

CHOIX_CONNUS = ("memoire", "sqlite", "postgresql")


def creer_stockage(environnement: Mapping[str, str] | None = None) -> Stockage:
    """Construit le stockage demande par la variable `CENTRE_NUMERIQUE_BASE`.

    Sans variable, c'est SQLite dans `donnees/centre.db` : l'historique survit aux lancements.
    `memoire` donne une base volatile (essais, tests). `environnement` vaut `os.environ` par
    defaut ; les tests y passent un dictionnaire.

    Raises:
        ConfigurationError: choix inconnu, ou choix pas encore implemente.
    """
    env = os.environ if environnement is None else environnement
    choix = env.get(VARIABLE_BASE, "sqlite").strip().lower()
    if choix == "memoire":
        return StockageMemoire()
    if choix == "sqlite":
        from centre_numerique.storage.sqlite import StockageSqlite

        chemin = env.get(VARIABLE_DSN, "").strip() or BASE_SQLITE_PAR_DEFAUT
        if chemin != ":memory:":
            Path(chemin).parent.mkdir(parents=True, exist_ok=True)
        return StockageSqlite(chemin)
    if choix == "postgresql":
        from centre_numerique.storage.postgresql import StockagePostgresql

        return StockagePostgresql(_dsn_requis(env, choix))
    raise ConfigurationError(
        f"{VARIABLE_BASE} doit valoir l'un de {', '.join(CHOIX_CONNUS)} (recu : {choix!r})."
    )


def _dsn_requis(environnement: Mapping[str, str], choix: str) -> str:
    """Renvoie `CENTRE_NUMERIQUE_DSN`, ou leve `ConfigurationError` s'il manque."""
    dsn = environnement.get(VARIABLE_DSN, "").strip()
    if not dsn:
        raise ConfigurationError(f"{VARIABLE_DSN} est obligatoire pour le stockage {choix!r}.")
    return dsn
