"""Tests de C : statistiques et graphiques."""

from datetime import datetime, timedelta
from pathlib import Path

import pytest

from centre_numerique.exceptions import DonneesInvalidesError
from centre_numerique.models import Poste, Session
from centre_numerique.statistiques import (
    duree_moyenne,
    graphique_occupation,
    graphique_postes,
    occupation_par_heure,
    postes_les_plus_utilises,
)


def _session(debut: datetime, fin: datetime | None, poste_id: int = 1) -> Session:
    return Session(poste_id=poste_id, usager_id=1, debut=debut, fin=fin)


def test_occupation_par_heure_decoupe_les_sessions() -> None:
    debut = datetime(2026, 11, 23, 9, 45)
    fin = datetime(2026, 11, 23, 10, 15)

    occupation = occupation_par_heure([_session(debut, fin)])

    assert len(occupation) == 24
    assert occupation[9] == pytest.approx(15.0)
    assert occupation[10] == pytest.approx(15.0)
    assert sum(occupation.values()) == pytest.approx(30.0)


def test_occupation_ignore_les_sessions_ouvertes() -> None:
    occupation = occupation_par_heure([_session(datetime(2026, 11, 23, 9, 0), None)])

    assert sum(occupation.values()) == 0


def test_postes_les_plus_utilises_ordre_et_limite() -> None:
    postes = [Poste(nom="PC-01", id=1), Poste(nom="PC-02", id=2)]
    sessions = [
        _session(datetime(2026, 11, 23, 9, 0), datetime(2026, 11, 23, 10, 0), 1),
        _session(datetime(2026, 11, 23, 9, 0), datetime(2026, 11, 23, 11, 0), 2),
        _session(datetime(2026, 11, 23, 11, 0), datetime(2026, 11, 23, 11, 30), 1),
    ]

    classement = postes_les_plus_utilises(sessions, postes)

    assert [nom for nom, _ in classement] == ["PC-02", "PC-01"]
    assert classement[0][1] == timedelta(hours=2)
    assert postes_les_plus_utilises(sessions, postes, limite=1) == [("PC-02", timedelta(hours=2))]
    with pytest.raises(DonneesInvalidesError):
        postes_les_plus_utilises(sessions, postes, limite=0)


def test_duree_moyenne_ignore_les_sessions_ouvertes() -> None:
    sessions = [
        _session(datetime(2026, 11, 23, 8, 0), datetime(2026, 11, 23, 9, 0)),
        _session(datetime(2026, 11, 23, 9, 0), datetime(2026, 11, 23, 11, 0)),
        _session(datetime(2026, 11, 23, 11, 0), None),
    ]

    assert duree_moyenne(sessions) == timedelta(hours=1, minutes=30)
    assert duree_moyenne([]) == timedelta(0)


def test_graphiques_creent_les_fichiers(tmp_path: Path) -> None:
    occupation = {heure: float(heure) for heure in range(24)}
    occupation_path = graphique_occupation(occupation, tmp_path / "rapports" / "occupation.png")

    assert occupation_path == tmp_path / "rapports" / "occupation.png"
    assert occupation_path.is_file()
    assert occupation_path.stat().st_size > 0

    postes_path = graphique_postes(
        [("PC-01", timedelta(hours=2))], tmp_path / "rapports" / "postes.png"
    )
    assert postes_path.is_file()
    assert postes_path.stat().st_size > 0

    vide_path = graphique_postes([], tmp_path / "rapports" / "vide.png")
    assert vide_path.is_file()
    assert vide_path.stat().st_size > 0
