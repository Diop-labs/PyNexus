"""Tests de C : PosteService, pannes et incidents."""

import pytest

from centre_numerique.exceptions import (
    DonneesInvalidesError,
    DoublonError,
    IncidentIntrouvableError,
    PosteIntrouvableError,
)
from centre_numerique.services import PosteService
from centre_numerique.storage import Stockage
from tests.conftest import FauxHorloge


def test_ajouter_rechercher_et_renommer(stockage: Stockage) -> None:
    service = PosteService(stockage)
    poste = service.ajouter_poste("  PC-01  ")

    assert poste.nom == "PC-01"
    assert service.rechercher_postes("pc") == [poste]
    assert service.rechercher_postes("") == [poste]
    assert poste.id is not None

    renomme = service.renommer_poste(poste.id, "PC-02")

    assert renomme.nom == "PC-02"
    assert service.lister_postes() == [renomme]


def test_ajouter_doublon_insensible_a_la_casse(stockage: Stockage) -> None:
    service = PosteService(stockage)
    service.ajouter_poste("PC-01")

    with pytest.raises(DoublonError):
        service.ajouter_poste("pc-01")


def test_renommer_refuse_doublon_inconnu_et_nom_invalide(stockage: Stockage) -> None:
    service = PosteService(stockage)
    premier = service.ajouter_poste("PC-01")
    second = service.ajouter_poste("PC-02")
    assert second.id is not None

    with pytest.raises(DoublonError):
        service.renommer_poste(second.id, "pc-01")
    with pytest.raises(PosteIntrouvableError):
        service.renommer_poste(999, "PC-03")
    with pytest.raises(DonneesInvalidesError):
        service.renommer_poste(second.id, "   ")

    assert service.lister_postes() == [premier, second]


def test_declarer_panne_cree_incident_et_met_le_poste_en_panne(
    stockage: Stockage, horloge: FauxHorloge
) -> None:
    service = PosteService(stockage, horloge)
    poste = service.ajouter_poste("PC-01")
    assert poste.id is not None

    incident = service.declarer_panne(poste.id, "  Ecran casse  ")

    assert incident.description == "Ecran casse"
    assert incident.signale_le == horloge.instant
    assert stockage.obtenir_poste(poste.id).est_en_panne
    assert service.incidents_non_resolus() == [incident]


def test_panne_invalide_ne_modifie_rien(stockage: Stockage) -> None:
    service = PosteService(stockage)
    poste = service.ajouter_poste("PC-01")
    assert poste.id is not None

    with pytest.raises(DonneesInvalidesError):
        service.declarer_panne(poste.id, "   ")
    with pytest.raises(PosteIntrouvableError):
        service.declarer_panne(999, "Panne")

    assert not stockage.obtenir_poste(poste.id).est_en_panne
    assert service.incidents_non_resolus() == []


def test_poste_repart_apres_le_dernier_incident_resolu(stockage: Stockage) -> None:
    service = PosteService(stockage)
    poste = service.ajouter_poste("PC-01")
    assert poste.id is not None

    premier = service.declarer_panne(poste.id, "Panne 1")
    second = service.declarer_panne(poste.id, "Panne 2")
    assert premier.id is not None
    assert second.id is not None

    service.resoudre_incident(premier.id)
    assert stockage.obtenir_poste(poste.id).est_en_panne

    service.resoudre_incident(second.id)
    assert not stockage.obtenir_poste(poste.id).est_en_panne

    with pytest.raises(DonneesInvalidesError):
        service.resoudre_incident(second.id)
    with pytest.raises(IncidentIntrouvableError):
        service.resoudre_incident(999)
