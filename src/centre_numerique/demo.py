"""Jeu de donnees d'essai fictif. A ECRIRE PAR B.

Lance par `uv run centre-numerique-donnees` ; ecrit des CSV dans `donnees/`, aux FORMATS fixes
dans `fichiers.py` (A les importe) : postes, usagers (40 ou plus), sessions (plusieurs semaines
d'historique, de quoi faire des statistiques lisibles), incidents, et un fichier d'usagers
volontairement fautif pour montrer que l'import ecarte les lignes erronees.

Contraintes : deterministe (graine fixe), entierement fictif, et les sessions generees respectent
les regles du centre (jamais deux sessions en meme temps sur un poste ou pour un usager,
2 h maximum, quota hebdomadaire, pas de session sur un poste en panne).
"""

from collections.abc import Sequence
from pathlib import Path


def generer(dossier: Path, graine: int = 2026) -> dict[str, int]:
    """TODO (B) : ecrit les CSV dans `dossier` (cree si besoin) ; renvoie le nombre de lignes."""
    raise NotImplementedError


def main(argv: Sequence[str] | None = None) -> int:
    """TODO (B) : point d'entree (`--sortie`, `--graine`). Renvoie 0."""
    raise NotImplementedError
