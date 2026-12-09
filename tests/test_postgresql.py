"""Tests de B : PostgreSQL, sautes proprement quand `CENTRE_NUMERIQUE_DSN` est absent."""

import os
from datetime import datetime, timedelta

import pytest

from centre_numerique.config import VARIABLE_DSN
from centre_numerique.exceptions import DoublonError
from centre_numerique.models import Poste, Session, Usager
from centre_numerique.storage.postgresql import StockagePostgresql
from tests.conftest import _reinitialiser_postgresql

pytestmark = pytest.mark.skipif(
    not os.environ.get(VARIABLE_DSN),
    reason=f"{VARIABLE_DSN} absent : PostgreSQL non teste.",
)


@pytest.fixture
def stockage_pg() -> StockagePostgresql:
    """Un stockage PostgreSQL vide pour chaque test."""
    dsn = os.environ[VARIABLE_DSN]
    _reinitialiser_postgresql(dsn)
    return StockagePostgresql(dsn)


def test_le_contrat_de_base_sur_postgresql(stockage_pg: StockagePostgresql) -> None:
    poste = stockage_pg.ajouter_poste(Poste(nom="PC-01"))
    usager = stockage_pg.ajouter_usager(Usager(nom="Aminata", matricule="ETU001"))
    assert poste.id == 1
    assert usager.id == 1
    with pytest.raises(DoublonError):
        stockage_pg.ajouter_poste(Poste(nom="pc-01"))
    session = stockage_pg.ajouter_session(
        Session(
            poste_id=poste.id or 0, usager_id=usager.id or 0, debut=datetime(2026, 11, 23, 8, 0)
        )
    )
    assert stockage_pg.session_ouverte_du_poste(poste.id or 0) == session
    session.cloturer(datetime(2026, 11, 23, 9, 0))
    stockage_pg.mettre_a_jour_session(session)
    assert stockage_pg.session_ouverte_du_poste(poste.id or 0) is None


def test_les_dates_sont_stockees_en_timestamp(stockage_pg: StockagePostgresql) -> None:
    poste = stockage_pg.ajouter_poste(Poste(nom="PC-01"))
    usager = stockage_pg.ajouter_usager(Usager(nom="Aminata", matricule="ETU001"))
    debut = datetime(2026, 11, 23, 8, 0, 30)
    fin = debut + timedelta(minutes=90)
    session = stockage_pg.ajouter_session(
        Session(poste_id=poste.id or 0, usager_id=usager.id or 0, debut=debut, fin=fin)
    )
    assert session.id is not None
    relue = stockage_pg.obtenir_session(session.id)
    assert relue.debut == debut
    assert relue.fin == fin
    colonne = stockage_pg._lire_une(
        "SELECT data_type FROM information_schema.columns "
        "WHERE table_name = 'sessions' AND column_name = 'debut'"
    )
    assert colonne is not None
    assert colonne["data_type"] == "timestamp without time zone"
