"""Tout ce qui s'ecrit a l'ecran. A ECRIRE PAR C. Signatures FIGEES.

Seuls ce module et `main.py` ont le droit d'utiliser `print` (regle T20 de ruff).
"""

from collections.abc import Iterable, Sequence

from centre_numerique.models import Incident, Poste, Usager


def afficher(texte: str = "") -> None:
    """TODO (C) : ecrit une ligne."""
    raise NotImplementedError


def afficher_erreur(message: str) -> None:
    """TODO (C) : ecrit un message d'erreur destine a l'utilisateur (jamais une trace d'appels)."""
    raise NotImplementedError


def afficher_menu(entrees: Iterable[tuple[str, str]]) -> None:
    """TODO (C) : ecrit le menu a partir de couples (touche, libelle), plus l'option Quitter."""
    raise NotImplementedError


def afficher_postes(postes: Sequence[Poste]) -> None:
    """TODO (C) : tableau des postes aux colonnes alignees ; "Aucun poste." si la liste est vide."""
    raise NotImplementedError


def afficher_usagers(usagers: Sequence[Usager]) -> None:
    """TODO (C) : tableau des usagers ; "Aucun usager." si la liste est vide."""
    raise NotImplementedError


def afficher_incidents(incidents: Sequence[Incident]) -> None:
    """TODO (C) : tableau des incidents ; "Aucun incident." si la liste est vide."""
    raise NotImplementedError
