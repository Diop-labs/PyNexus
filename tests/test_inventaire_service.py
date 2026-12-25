"""Tests de C : InventaireService."""

import pytest

from centre_numerique.exceptions import (
    DonneesInvalidesError,
    DoublonError,
    LogicielIntrouvableError,
    PosteIntrouvableError,
)
from centre_numerique.models import Poste
from centre_numerique.services import InventaireService
from centre_numerique.storage import Stockage


def test_declarer_et_lister_les_logiciels(stockage: Stockage) -> None:
    service = InventaireService(stockage)

    logiciel = service.declarer_logiciel("  Python  ", "  3.14  ")

    assert logiciel.nom == "Python"
    assert logiciel.version == "3.14"
    assert service.lister_logiciels() == [logiciel]


def test_declarer_refuse_doublon_et_donnees_invalides(stockage: Stockage) -> None:
    service = InventaireService(stockage)
    service.declarer_logiciel("Python", "3.14")

    with pytest.raises(DoublonError):
        service.declarer_logiciel("python", "3.14")
    with pytest.raises(DonneesInvalidesError):
        service.declarer_logiciel("   ", "3.14")
    with pytest.raises(DonneesInvalidesError):
        service.declarer_logiciel("Python", "   ")


def test_installer_et_desinstaller_sont_idempotents(stockage: Stockage) -> None:
    service = InventaireService(stockage)
    poste = stockage.ajouter_poste(Poste(nom="PC-01"))
    logiciel = service.declarer_logiciel("Python", "3.14")
    assert poste.id is not None
    assert logiciel.id is not None

    service.installer(poste.id, logiciel.id)
    service.installer(poste.id, logiciel.id)
    assert service.inventaire_du_poste(poste.id) == [logiciel]

    service.desinstaller(poste.id, logiciel.id)
    service.desinstaller(poste.id, logiciel.id)
    assert service.inventaire_du_poste(poste.id) == []


def test_installer_refuse_poste_ou_logiciel_inconnu(stockage: Stockage) -> None:
    service = InventaireService(stockage)
    poste = stockage.ajouter_poste(Poste(nom="PC-01"))
    logiciel = service.declarer_logiciel("Python", "3.14")
    assert poste.id is not None
    assert logiciel.id is not None

    with pytest.raises(PosteIntrouvableError):
        service.installer(999, logiciel.id)
    with pytest.raises(LogicielIntrouvableError):
        service.installer(poste.id, 999)


def test_inventaire_du_poste_et_postes_avec_logiciel(stockage: Stockage) -> None:
    service = InventaireService(stockage)
    premier = stockage.ajouter_poste(Poste(nom="PC-01"))
    second = stockage.ajouter_poste(Poste(nom="PC-02"))
    python = service.declarer_logiciel("Python", "3.14")
    vscode = service.declarer_logiciel("VS Code", "1.95")
    assert premier.id is not None
    assert second.id is not None
    assert python.id is not None
    assert vscode.id is not None

    service.installer(premier.id, python.id)
    service.installer(second.id, python.id)
    service.installer(premier.id, vscode.id)

    assert service.inventaire_du_poste(premier.id) == [python, vscode]
    assert service.postes_avec_logiciel(python.id) == [premier, second]
    assert service.postes_avec_logiciel(vscode.id) == [premier]

    with pytest.raises(PosteIntrouvableError):
        service.inventaire_du_poste(999)
    with pytest.raises(LogicielIntrouvableError):
        service.postes_avec_logiciel(999)
