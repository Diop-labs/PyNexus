"""Tests de C : UsagerService."""

import pytest

from centre_numerique.exceptions import (
    DonneesInvalidesError,
    DoublonError,
    UsagerIntrouvableError,
)
from centre_numerique.services import UsagerService
from centre_numerique.storage import Stockage


def test_inscrire_normalise_et_lister(stockage: Stockage) -> None:
    service = UsagerService(stockage)

    usager = service.inscrire("  Awa  ", "etu-01")

    assert usager.nom == "Awa"
    assert usager.matricule == "ETU-01"
    assert service.lister_usagers() == [usager]


def test_inscrire_refuse_doublon_et_donnees_invalides(stockage: Stockage) -> None:
    service = UsagerService(stockage)
    service.inscrire("Awa", "ETU-01")

    with pytest.raises(DoublonError):
        service.inscrire("Autre", "etu-01")
    with pytest.raises(DonneesInvalidesError):
        service.inscrire("   ", "ETU-02")
    with pytest.raises(DonneesInvalidesError):
        service.inscrire("Awa", "AB")


def test_rechercher_par_nom_et_matricule(stockage: Stockage) -> None:
    service = UsagerService(stockage)
    awa = service.inscrire("Awa", "ETU-01")
    moussa = service.inscrire("Moussa", "ETU-02")

    assert service.rechercher_usagers("aw") == [awa]
    assert service.rechercher_usagers("etu-02") == [moussa]
    assert service.rechercher_usagers("") == [awa, moussa]


def test_modifier_nom_garde_le_matricule(stockage: Stockage) -> None:
    service = UsagerService(stockage)
    usager = service.inscrire("Awa", "ETU-01")
    assert usager.id is not None

    modifie = service.modifier_nom(usager.id, "  Awa Traore  ")

    assert modifie.nom == "Awa Traore"
    assert modifie.matricule == "ETU-01"
    assert service.lister_usagers() == [modifie]

    with pytest.raises(UsagerIntrouvableError):
        service.modifier_nom(999, "Inconnu")
    with pytest.raises(DonneesInvalidesError):
        service.modifier_nom(usager.id, "   ")
