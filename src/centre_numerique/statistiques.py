"""Statistiques d'occupation. A ECRIRE PAR C (pandas, Matplotlib). Signatures FIGEES.

Les fonctions recoivent des listes d'objets du domaine (`Sequence[Session]`, `Sequence[Poste]`)
que le menu obtient du stockage : ce module ne depend ni de SQL ni du code des autres membres.
Les sessions ouvertes (sans fin) sont ignorees.
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import timedelta
from pathlib import Path
from typing import TYPE_CHECKING

from centre_numerique.exceptions import DonneesInvalidesError
from centre_numerique.models import Poste, Session

if TYPE_CHECKING:
    from matplotlib.figure import Figure

_NB_HEURES = 24


def occupation_par_heure(sessions: Sequence[Session]) -> dict[int, float]:
    """Minutes d'utilisation cumulees par heure du jour (cles 0 a 23, toutes presentes).

    Une session de 09:45 a 10:15 compte 15 minutes dans l'heure 9 et 15 dans l'heure 10.
    """
    occupation = {heure: 0.0 for heure in range(_NB_HEURES)}
    for session in sessions:
        if session.fin is None:
            continue
        courant = session.debut
        while courant < session.fin:
            fin_heure = courant.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
            fin_segment = min(session.fin, fin_heure)
            occupation[courant.hour] += (fin_segment - courant).total_seconds() / 60
            courant = fin_segment
    return occupation


def postes_les_plus_utilises(
    sessions: Sequence[Session], postes: Sequence[Poste], limite: int = 5
) -> list[tuple[str, timedelta]]:
    """(nom du poste, temps total d'utilisation), du plus utilise au moins utilise.

    Au plus `limite` lignes. `limite` <= 0 : `DonneesInvalidesError`.
    """
    if limite <= 0:
        raise DonneesInvalidesError("La limite doit etre strictement positive.")

    noms = {poste.id: poste.nom for poste in postes if poste.id is not None}
    totaux: dict[int, timedelta] = {}
    for session in sessions:
        if session.fin is None or session.poste_id not in noms:
            continue
        duree = session.fin - session.debut
        totaux[session.poste_id] = totaux.get(session.poste_id, timedelta(0)) + duree

    classement = [(noms[poste_id], total) for poste_id, total in totaux.items()]
    classement.sort(key=lambda ligne: (-ligne[1].total_seconds(), ligne[0].casefold()))
    return classement[:limite]


def duree_moyenne(sessions: Sequence[Session]) -> timedelta:
    """Duree moyenne des sessions terminees ; `timedelta(0)` s'il n'y en a aucune."""
    total = timedelta(0)
    nombre = 0
    for session in sessions:
        if session.fin is not None:
            total += session.fin - session.debut
            nombre += 1
    return total / nombre if nombre else timedelta(0)


def _creer_figure(largeur: float, hauteur: float) -> Figure:
    from matplotlib.figure import Figure

    return Figure(figsize=(largeur, hauteur))


def _enregistrer(figure: Figure, chemin: Path) -> Path:
    from matplotlib.backends.backend_agg import FigureCanvasAgg

    chemin.parent.mkdir(parents=True, exist_ok=True)
    canvas = FigureCanvasAgg(figure)
    canvas.print_figure(chemin)
    return chemin


def graphique_occupation(occupation: dict[int, float], chemin: Path) -> Path:
    """Trace l'occupation par heure (Matplotlib), l'enregistre dans `chemin`, le renvoie.

    Cree le dossier parent si besoin. Axes titres, graphique lisible (cf. cahier des charges).
    """
    figure = _creer_figure(10, 5)
    axes = figure.add_subplot(1, 1, 1)
    heures = list(range(_NB_HEURES))
    minutes = [occupation.get(heure, 0.0) for heure in heures]

    axes.bar(heures, minutes, color="#2563eb")
    axes.set_title("Occupation par heure")
    axes.set_xlabel("Heure de la journee")
    axes.set_ylabel("Minutes d'utilisation")
    axes.set_xticks(heures)
    axes.grid(axis="y", linestyle="--", alpha=0.3)
    figure.tight_layout()
    return _enregistrer(figure, chemin)


def graphique_postes(classement: list[tuple[str, timedelta]], chemin: Path) -> Path:
    """Trace le classement des postes (barres), l'enregistre dans `chemin`."""
    figure = _creer_figure(10, max(3.0, 0.5 * len(classement) + 2))
    axes = figure.add_subplot(1, 1, 1)

    if not classement:
        axes.text(0.5, 0.5, "Aucune donnee", ha="center", va="center")
        axes.set_axis_off()
    else:
        lignes = list(reversed(classement))
        noms = [nom for nom, _ in lignes]
        minutes = [duree.total_seconds() / 60 for _, duree in lignes]
        axes.barh(noms, minutes, color="#16a34a")
        axes.set_title("Classement des postes")
        axes.set_xlabel("Minutes d'utilisation")
        axes.set_ylabel("Poste")
        axes.grid(axis="x", linestyle="--", alpha=0.3)

    figure.tight_layout()
    return _enregistrer(figure, chemin)
