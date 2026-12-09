"""Stockage PostgreSQL. A ECRIRE PAR B, EN DERNIER.

Meme contrat que SQLite : factoriser le SQL commun (classe de base commune) plutot que le
dupliquer. Pilote `psycopg`. Connexion par `CENTRE_NUMERIQUE_DSN`. Les tests sont sautes
(`skipif`) quand cette variable est absente : la correction ne doit pas exiger un serveur.
"""

from centre_numerique.storage.base import Stockage


class StockagePostgresql(Stockage):
    """Implementation de `Stockage` sur un serveur PostgreSQL."""

    def __init__(self, dsn: str) -> None:
        """TODO (B) : ouvrir la connexion et creer les tables si elles n'existent pas."""
        raise NotImplementedError
