"""Stockage SQLite. A ECRIRE PAR B.

Suivre le schema de `CONCEPTION.md` (contraintes `CHECK`, cles etrangeres, index uniques
partiels). Regles : requetes parametrees (jamais de f-string pour du SQL), un petit helper
d'execution, `PRAGMA foreign_keys = ON` a chaque connexion, `sqlite3.Error` -> `StockageError`.
Implementer TOUTES les methodes de `Stockage`, extensions comprises : les tests de
`tests/test_contrat_stockage.py` doivent passer tels quels sur cette classe.
"""

from centre_numerique.storage.base import Stockage


class StockageSqlite(Stockage):
    """Implementation de `Stockage` sur un fichier SQLite."""

    def __init__(self, chemin: str) -> None:
        """TODO (B) : ouvrir la connexion et creer les tables si elles n'existent pas."""
        raise NotImplementedError
