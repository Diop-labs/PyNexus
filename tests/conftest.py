import os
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


def _reinitialiser_postgresql(dsn: str) -> None:
    """Vide la base PostgreSQL de test avant chaque scenario."""
    import psycopg

    with psycopg.connect(dsn) as connexion:
        connexion.execute(
            "DROP TABLE IF EXISTS installations, pings, reservations, sessions, "
            "incidents, usagers, postes, logiciels CASCADE"
        )
        connexion.commit()


@pytest.fixture(
    params=[
        "memoire",
        "sqlite",
        pytest.param(
            "postgresql",
            marks=pytest.mark.skipif(
                not os.environ.get(VARIABLE_DSN),
                reason=f"{VARIABLE_DSN} absent : PostgreSQL non teste.",
            ),
        ),
    ]
)
def stockage(request: pytest.FixtureRequest, tmp_path: Path) -> Stockage:
    """Un stockage neuf, sur chaque implementation disponible.

    `postgresql` est saute proprement quand `CENTRE_NUMERIQUE_DSN` est absent.
    """
    if request.param == "postgresql":
        dsn = os.environ[VARIABLE_DSN]
        _reinitialiser_postgresql(dsn)
        return creer_stockage({VARIABLE_BASE: request.param, VARIABLE_DSN: dsn})
    environnement = {VARIABLE_BASE: request.param, VARIABLE_DSN: str(tmp_path / "test.db")}
    return creer_stockage(environnement)


@pytest.fixture
def horloge() -> FauxHorloge:
    return FauxHorloge()
