"""Choix du stockage selon l'environnement. Proprietaire : B.

B branche ici SQLite puis PostgreSQL : le reste du programme ne change pas.
"""

import os
from collections.abc import Mapping

from centre_numerique.config import VARIABLE_BASE
from centre_numerique.exceptions import ConfigurationError
from centre_numerique.storage.base import Stockage
from centre_numerique.storage.memory import StockageMemoire

CHOIX_CONNUS = ("memoire", "sqlite", "postgresql")


def creer_stockage(environnement: Mapping[str, str] | None = None) -> Stockage:
    """Construit le stockage demande par la variable `CENTRE_NUMERIQUE_BASE`.

    `environnement` vaut `os.environ` par defaut ; les tests y passent un dictionnaire.

    TODO (B) : ajouter les branches `sqlite` et `postgresql` (chemin ou adresse dans
    `CENTRE_NUMERIQUE_DSN`), puis retirer le message "pas encore implemente".

    Raises:
        ConfigurationError: choix inconnu, ou choix pas encore implemente.
    """
    env = os.environ if environnement is None else environnement
    choix = env.get(VARIABLE_BASE, "memoire").strip().lower()
    if choix == "memoire":
        return StockageMemoire()
    if choix in CHOIX_CONNUS:
        raise ConfigurationError(f"Le stockage {choix!r} n'est pas encore implemente.")
    raise ConfigurationError(
        f"{VARIABLE_BASE} doit valoir l'un de {', '.join(CHOIX_CONNUS)} (recu : {choix!r})."
    )
