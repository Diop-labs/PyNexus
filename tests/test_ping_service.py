"""Tests de B : ping des postes, sans jamais toucher au reseau."""

from datetime import timedelta

import pytest

from centre_numerique.exceptions import DonneesInvalidesError, PosteIntrouvableError
from centre_numerique.models import Poste, ResultatPing
from centre_numerique.services.ping_service import PingService, ping_simule
from centre_numerique.storage import Stockage
from tests.conftest import LUNDI_8H, FauxHorloge


def test_verifier_poste_joignable_enregistre(stockage: Stockage, horloge: FauxHorloge) -> None:
    poste = stockage.ajouter_poste(Poste(nom="PC-01", adresse="192.0.2.1"))
    assert poste.id is not None
    service = PingService(stockage, pinger=lambda _adresse: 12.5, horloge=horloge)
    resultat = service.verifier_poste(poste.id)
    assert resultat.joignable is True
    assert resultat.latence_ms == 12.5
    assert resultat.instant == horloge.instant
    assert stockage.dernier_ping(poste.id) == resultat


def test_verifier_poste_injoignable_enregistre(stockage: Stockage, horloge: FauxHorloge) -> None:
    poste = stockage.ajouter_poste(Poste(nom="PC-01", adresse="192.0.2.2"))
    assert poste.id is not None
    service = PingService(stockage, pinger=lambda _adresse: None, horloge=horloge)
    resultat = service.verifier_poste(poste.id)
    assert resultat.joignable is False
    assert resultat.latence_ms is None
    assert stockage.dernier_ping(poste.id) == resultat


def test_poste_sans_adresse_et_poste_inconnu(stockage: Stockage, horloge: FauxHorloge) -> None:
    poste = stockage.ajouter_poste(Poste(nom="PC-01"))
    assert poste.id is not None
    service = PingService(stockage, pinger=lambda _adresse: 1.0, horloge=horloge)
    with pytest.raises(DonneesInvalidesError):
        service.verifier_poste(poste.id)
    with pytest.raises(PosteIntrouvableError):
        service.verifier_poste(999)


def test_verifier_tous_ignore_les_postes_sans_adresse(
    stockage: Stockage, horloge: FauxHorloge
) -> None:
    premier = stockage.ajouter_poste(Poste(nom="PC-01", adresse="192.0.2.1"))
    stockage.ajouter_poste(Poste(nom="PC-02"))
    troisieme = stockage.ajouter_poste(Poste(nom="PC-03", adresse="192.0.2.3"))
    assert premier.id is not None
    assert troisieme.id is not None
    service = PingService(stockage, pinger=lambda _adresse: 2.0, horloge=horloge)
    resultats = service.verifier_tous()
    assert [resultat.poste_id for resultat in resultats] == [premier.id, troisieme.id]


def test_postes_injoignables_selon_le_dernier_ping(stockage: Stockage) -> None:
    joignable = stockage.ajouter_poste(Poste(nom="PC-01", adresse="192.0.2.1"))
    injoignable = stockage.ajouter_poste(Poste(nom="PC-02", adresse="192.0.2.2"))
    stockage.ajouter_poste(Poste(nom="PC-03", adresse="192.0.2.3"))
    assert joignable.id is not None
    assert injoignable.id is not None
    stockage.enregistrer_ping(
        ResultatPing(poste_id=joignable.id, instant=LUNDI_8H, joignable=True, latence_ms=5.0)
    )
    stockage.enregistrer_ping(
        ResultatPing(poste_id=injoignable.id, instant=LUNDI_8H, joignable=True, latence_ms=5.0)
    )
    stockage.enregistrer_ping(
        ResultatPing(
            poste_id=injoignable.id,
            instant=LUNDI_8H + timedelta(minutes=1),
            joignable=False,
        )
    )
    service = PingService(stockage)
    assert service.postes_injoignables() == [injoignable]


def test_ping_simule_est_deterministe() -> None:
    adresses = [f"192.0.2.{index}" for index in range(1, 51)]
    premier = [ping_simule(adresse) for adresse in adresses]
    second = [ping_simule(adresse) for adresse in adresses]
    assert premier == second
    assert any(latence is None for latence in premier)
    assert any(latence is not None for latence in premier)
    assert all(latence is None or latence >= 0 for latence in premier)
