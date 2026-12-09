from datetime import datetime, timedelta
from pathlib import Path

import pytest

from centre_numerique.config import VARIABLE_BASE, VARIABLE_DSN
from centre_numerique.storage import Stockage, creer_stockage

LUNDI_8H = datetime(2026, 11, 23, 8, 0)


class FauxHorloge:
    """Horloge controlable : `horloge()` renvoie l'instant, `avancer()` le fait passer."""

    def __init__(self, instant: datetime = LUNDI_8H) -> None:
        self.instant = instant

    def __call__(self) -> datetime:
        return self.instant

    def avancer(self, duree: timedelta) -> None:
        self.instant += duree


@pytest.fixture(params=["memoire"])
def stockage(request: pytest.FixtureRequest, tmp_path: Path) -> Stockage:
    """Un stockage neuf. B ajoute "sqlite" (puis "postgresql", saute sans serveur) a `params` :
    tous les tests de `test_contrat_stockage.py` s'executent alors sur chaque implementation.
    """
    environnement = {VARIABLE_BASE: request.param, VARIABLE_DSN: str(tmp_path / "test.db")}
    return creer_stockage(environnement)


@pytest.fixture
def horloge() -> FauxHorloge:
    return FauxHorloge()
