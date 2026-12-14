"""Tache automatique du soir. A ECRIRE PAR A. Signatures FIGEES.

Lancee par `uv run centre-numerique-cloture` (ou par le planificateur du systeme) :
cloture les sessions oubliees, ecrit le rapport du jour, journalise avec `logging`.
Codes de retour : 0 = tout s'est bien passe, 1 = erreur metier, 2 = mauvais arguments/config.
"""

import argparse
from collections.abc import Sequence

from centre_numerique.models import Incident, Session


def construire_parseur() -> argparse.ArgumentParser:
    """TODO (A) : options `--sortie` (dossier du rapport), `--verbeux`, `--a-blanc` (simulation)."""
    raise NotImplementedError


def rapport_du_jour(cloturees: Sequence[Session], incidents: Sequence[Incident]) -> str:
    """TODO (A) : texte du rapport : sessions cloturees (nombre, duree) et pannes ouvertes."""
    raise NotImplementedError


def main(argv: Sequence[str] | None = None) -> int:
    """TODO (A) : point d'entree. `argv` None = arguments de la ligne de commande."""
    raise NotImplementedError
