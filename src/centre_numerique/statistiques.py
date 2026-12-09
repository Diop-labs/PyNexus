"""Statistiques d'occupation. A ECRIRE PAR C (pandas, Matplotlib). Signatures FIGEES.

Les fonctions recoivent des listes d'objets du domaine (`Sequence[Session]`, `Sequence[Poste]`)
que le menu obtient du stockage : ce module ne depend ni de SQL ni du code des autres membres.
Les sessions ouvertes (sans fin) sont ignorees.
"""

from collections.abc import Sequence
from datetime import timedelta
from pathlib import Path

from centre_numerique.models import Poste, Session


def occupation_par_heure(sessions: Sequence[Session]) -> dict[int, float]:
    """TODO (C) : minutes d'utilisation cumulees par heure du jour (cles 0 a 23, toutes presentes).

    Une session de 09:45 a 10:15 compte 15 minutes dans l'heure 9 et 15 dans l'heure 10.
    """
    raise NotImplementedError


def postes_les_plus_utilises(
    sessions: Sequence[Session], postes: Sequence[Poste], limite: int = 5
) -> list[tuple[str, timedelta]]:
    """TODO (C) : (nom du poste, temps total d'utilisation), du plus utilise au moins utilise.

    Au plus `limite` lignes. `limite` <= 0 : `DonneesInvalidesError`.
    """
    raise NotImplementedError


def duree_moyenne(sessions: Sequence[Session]) -> timedelta:
    """TODO (C) : duree moyenne des sessions terminees ; `timedelta(0)` s'il n'y en a aucune."""
    raise NotImplementedError


def graphique_occupation(occupation: dict[int, float], chemin: Path) -> Path:
    """TODO (C) : trace l'occupation par heure (Matplotlib), l'enregistre dans `chemin`, le renvoie.

    Cree le dossier parent si besoin. Axes titres, graphique lisible (cf. cahier des charges).
    """
    raise NotImplementedError


def graphique_postes(classement: list[tuple[str, timedelta]], chemin: Path) -> Path:
    """TODO (C) : trace le classement des postes (barres), l'enregistre dans `chemin`."""
    raise NotImplementedError
