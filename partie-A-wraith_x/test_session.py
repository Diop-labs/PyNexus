"""Tests du modele Session (A)."""

from datetime import UTC, datetime, timedelta

import pytest

from centre_numerique.exceptions import (
    DonneesInvalidesError,
    DureeMaxDepasseeError,
    SessionDejaClotureeError,
)
from centre_numerique.models import Session

DEBUT = datetime(2026, 11, 23, 8, 0)


def test_la_fin_avant_le_debut_est_refusee() -> None:
    with pytest.raises(DonneesInvalidesError):
        Session(1, 1, DEBUT, DEBUT - timedelta(minutes=1))
    session = Session(1, 1, DEBUT)
    with pytest.raises(DonneesInvalidesError):
        session.cloturer(DEBUT - timedelta(minutes=1))


def test_deux_heures_pile_passent_deux_heures_une_minute_non() -> None:
    assert Session(1, 1, DEBUT, DEBUT + timedelta(hours=2)).duree() == timedelta(hours=2)
    with pytest.raises(DureeMaxDepasseeError):
        Session(1, 1, DEBUT, DEBUT + timedelta(hours=2, minutes=1))
    with pytest.raises(DureeMaxDepasseeError):
        Session(1, 1, DEBUT).cloturer(DEBUT + timedelta(hours=2, minutes=1))


def test_cloturer_deux_fois_est_refuse() -> None:
    session = Session(1, 1, DEBUT)
    session.cloturer(DEBUT + timedelta(hours=1))
    with pytest.raises(SessionDejaClotureeError):
        session.cloturer(DEBUT + timedelta(hours=1, minutes=5))


def test_date_avec_fuseau_et_id_invalide_sont_refuses() -> None:
    with pytest.raises(DonneesInvalidesError):
        Session(1, 1, DEBUT.replace(tzinfo=UTC))
    for poste_id, usager_id in [(0, 1), (1, -3)]:
        with pytest.raises(DonneesInvalidesError):
            Session(poste_id, usager_id, DEBUT)


def test_apres_une_erreur_la_session_n_est_pas_modifiee() -> None:
    session = Session(1, 1, DEBUT)
    with pytest.raises(DureeMaxDepasseeError):
        session.cloturer(DEBUT + timedelta(hours=3))
    assert session.est_ouverte
    assert session.fin is None


def test_session_ouverte_et_duree() -> None:
    session = Session(1, 1, DEBUT)
    assert session.est_ouverte
    assert session.duree(DEBUT + timedelta(minutes=30)) == timedelta(minutes=30)
    with pytest.raises(DonneesInvalidesError):
        session.duree()
