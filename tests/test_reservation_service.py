"""Tests de ReservationService (A, extension reservation)."""

from datetime import timedelta

import pytest

from centre_numerique.exceptions import (
    CreneauIndisponibleError,
    DonneesInvalidesError,
    PosteEnPanneError,
    PosteIntrouvableError,
    ReservationIntrouvableError,
    UsagerIntrouvableError,
)
from centre_numerique.models import Poste, Session, Usager
from centre_numerique.services import ReservationService
from centre_numerique.storage import Stockage
from tests.conftest import LUNDI_8H, FauxHorloge

DEBUT = LUNDI_8H + timedelta(hours=2)
FIN = DEBUT + timedelta(hours=1)


@pytest.fixture
def service(stockage: Stockage, horloge: FauxHorloge) -> ReservationService:
    stockage.ajouter_poste(Poste(nom="PC-01"))
    stockage.ajouter_usager(Usager(nom="Awa", matricule="U001"))
    return ReservationService(stockage, horloge)


def test_reserver_et_lister_triees_par_debut(service: ReservationService) -> None:
    service.reserver(1, 1, DEBUT + timedelta(hours=3), FIN + timedelta(hours=3))
    premiere = service.reserver(1, 1, DEBUT, FIN)
    assert premiere.id is not None
    assert service.reservations_du_poste(1)[0].debut == DEBUT
    assert len(service.reservations_du_poste(1)) == 2


def test_chevauchement_refuse_mais_creneaux_contigus_acceptes(service: ReservationService) -> None:
    service.reserver(1, 1, DEBUT, FIN)
    with pytest.raises(CreneauIndisponibleError):
        service.reserver(1, 1, DEBUT + timedelta(minutes=30), FIN + timedelta(minutes=30))
    service.reserver(1, 1, FIN, FIN + timedelta(hours=1))


def test_poste_ou_usager_inconnu(service: ReservationService) -> None:
    with pytest.raises(PosteIntrouvableError):
        service.reserver(99, 1, DEBUT, FIN)
    with pytest.raises(UsagerIntrouvableError):
        service.reserver(1, 99, DEBUT, FIN)
    with pytest.raises(PosteIntrouvableError):
        service.reservations_du_poste(99)


def test_poste_en_panne_refuse(service: ReservationService, stockage: Stockage) -> None:
    poste = stockage.obtenir_poste(1)
    poste.declarer_en_panne()
    stockage.mettre_a_jour_poste(poste)
    with pytest.raises(PosteEnPanneError):
        service.reserver(1, 1, DEBUT, FIN)


def test_creneau_invalide_ou_dans_le_passe(service: ReservationService) -> None:
    with pytest.raises(DonneesInvalidesError):
        service.reserver(1, 1, FIN, DEBUT)
    with pytest.raises(DonneesInvalidesError):
        service.reserver(1, 1, LUNDI_8H - timedelta(hours=2), LUNDI_8H - timedelta(hours=1))


def test_session_ouverte_bloque_le_creneau(service: ReservationService, stockage: Stockage) -> None:
    stockage.ajouter_session(Session(1, 1, LUNDI_8H))  # peut durer jusqu'a 10:00
    with pytest.raises(CreneauIndisponibleError):
        service.reserver(1, 1, LUNDI_8H + timedelta(hours=1), FIN)
    service.reserver(1, 1, LUNDI_8H + timedelta(hours=2), LUNDI_8H + timedelta(hours=3))


def test_annuler_libere_le_creneau(service: ReservationService) -> None:
    reservation = service.reserver(1, 1, DEBUT, FIN)
    assert reservation.id is not None
    service.annuler(reservation.id)
    assert service.reservations_du_poste(1) == []
    with pytest.raises(ReservationIntrouvableError):
        service.annuler(reservation.id)
    service.reserver(1, 1, DEBUT, FIN)
