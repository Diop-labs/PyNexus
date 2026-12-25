"""Tests de SessionService (A) : une regle de gestion par test, plus les cas limites."""

from datetime import datetime, timedelta

import pytest

from centre_numerique.exceptions import (
    PosteEnPanneError,
    PosteIntrouvableError,
    PosteOccupeError,
    QuotaDepasseError,
    SessionDejaClotureeError,
    SessionIntrouvableError,
    UsagerDejaConnecteError,
    UsagerIntrouvableError,
)
from centre_numerique.models import Poste, Session, Usager
from centre_numerique.services import SessionService
from centre_numerique.storage import Stockage
from tests.conftest import LUNDI_8H, FauxHorloge


@pytest.fixture
def service(stockage: Stockage, horloge: FauxHorloge) -> SessionService:
    stockage.ajouter_poste(Poste(nom="PC-01"))
    stockage.ajouter_poste(Poste(nom="PC-02"))
    stockage.ajouter_usager(Usager(nom="Awa", matricule="U001"))
    stockage.ajouter_usager(Usager(nom="Moussa", matricule="U002"))
    return SessionService(stockage, horloge)


def _passe(
    stockage: Stockage, usager_id: int, debut: datetime, duree: timedelta, poste_id: int = 1
) -> None:
    """Ajoute une session terminee dans le stockage."""
    stockage.ajouter_session(Session(poste_id, usager_id, debut, debut + duree))


def test_ouvrir_une_session_utilise_l_heure_de_l_horloge(service: SessionService) -> None:
    session = service.ouvrir_session(1, 1)
    assert session.id == 1
    assert session.debut == LUNDI_8H
    assert session.est_ouverte
    assert service.sessions_ouvertes() == [session]


def test_poste_ou_usager_inconnu(service: SessionService) -> None:
    with pytest.raises(PosteIntrouvableError):
        service.ouvrir_session(99, 1)
    with pytest.raises(UsagerIntrouvableError):
        service.ouvrir_session(1, 99)


def test_poste_en_panne_refuse_et_aucune_session_creee(
    service: SessionService, stockage: Stockage
) -> None:
    poste = stockage.obtenir_poste(1)
    poste.declarer_en_panne()
    stockage.mettre_a_jour_poste(poste)
    with pytest.raises(PosteEnPanneError):
        service.ouvrir_session(1, 1)
    assert stockage.lister_sessions() == []


def test_poste_deja_occupe(service: SessionService) -> None:
    service.ouvrir_session(1, 1)
    with pytest.raises(PosteOccupeError):
        service.ouvrir_session(1, 2)


def test_usager_deja_connecte(service: SessionService) -> None:
    service.ouvrir_session(1, 1)
    with pytest.raises(UsagerDejaConnecteError):
        service.ouvrir_session(2, 1)


def test_quota_atteint_est_refuse(
    service: SessionService, stockage: Stockage, horloge: FauxHorloge
) -> None:
    horloge.avancer(timedelta(days=4))  # vendredi : les sessions du lundi sont passees
    for i in range(5):
        _passe(stockage, 1, LUNDI_8H + timedelta(hours=i * 3), timedelta(hours=2))
    assert service.temps_utilise_cette_semaine(1) == timedelta(hours=10)
    with pytest.raises(QuotaDepasseError):
        service.ouvrir_session(1, 1)


def test_juste_sous_le_quota_est_accepte(
    service: SessionService, stockage: Stockage, horloge: FauxHorloge
) -> None:
    horloge.avancer(timedelta(days=4))
    for i in range(4):
        _passe(stockage, 1, LUNDI_8H + timedelta(hours=i * 3), timedelta(hours=2))
    _passe(stockage, 1, LUNDI_8H + timedelta(hours=12), timedelta(hours=1, minutes=59))
    assert service.temps_utilise_cette_semaine(1) < timedelta(hours=10)
    assert service.ouvrir_session(1, 1).est_ouverte


def test_la_semaine_precedente_ne_compte_pas(service: SessionService, stockage: Stockage) -> None:
    _passe(stockage, 1, LUNDI_8H - timedelta(days=3), timedelta(hours=2))
    assert service.temps_utilise_cette_semaine(1) == timedelta(0)


def test_session_a_cheval_sur_lundi_minuit_ne_compte_que_sa_part(
    service: SessionService, stockage: Stockage
) -> None:
    dimanche_23h30 = LUNDI_8H - timedelta(hours=8, minutes=30)
    _passe(stockage, 1, dimanche_23h30, timedelta(hours=2))
    assert service.temps_utilise_cette_semaine(1) == timedelta(hours=1, minutes=30)


def test_une_session_ouverte_compte_jusqu_a_maintenant(
    service: SessionService, horloge: FauxHorloge
) -> None:
    service.ouvrir_session(1, 1)
    horloge.avancer(timedelta(minutes=45))
    assert service.temps_utilise_cette_semaine(1) == timedelta(minutes=45)


def test_cloturer_une_session(service: SessionService, horloge: FauxHorloge) -> None:
    session = service.ouvrir_session(1, 1)
    horloge.avancer(timedelta(minutes=40))
    assert session.id is not None
    cloturee = service.cloturer_session(session.id)
    assert cloturee.fin == LUNDI_8H + timedelta(minutes=40)
    assert service.sessions_ouvertes() == []
    service.ouvrir_session(1, 1)  # poste et usager de nouveau libres


def test_cloturer_plafonne_la_fin_a_deux_heures(
    service: SessionService, horloge: FauxHorloge
) -> None:
    session = service.ouvrir_session(1, 1)
    horloge.avancer(timedelta(hours=5))
    assert session.id is not None
    assert service.cloturer_session(session.id).fin == LUNDI_8H + timedelta(hours=2)


def test_cloturer_inconnue_ou_deja_cloturee(service: SessionService) -> None:
    with pytest.raises(SessionIntrouvableError):
        service.cloturer_session(99)
    session = service.ouvrir_session(1, 1)
    assert session.id is not None
    service.cloturer_session(session.id)
    with pytest.raises(SessionDejaClotureeError):
        service.cloturer_session(session.id)


def test_cloturer_sessions_oubliees(service: SessionService, horloge: FauxHorloge) -> None:
    assert service.cloturer_sessions_oubliees() == []
    service.ouvrir_session(1, 1)
    service.ouvrir_session(2, 2)
    horloge.avancer(timedelta(hours=3))
    cloturees = service.cloturer_sessions_oubliees()
    assert len(cloturees) == 2
    assert all(s.fin == LUNDI_8H + timedelta(hours=2) for s in cloturees)
    assert service.sessions_ouvertes() == []
