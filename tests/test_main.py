"""Tests de C : menu principal, saisies et parcours complet."""

from collections.abc import Iterator

import pytest

from centre_numerique import affichage
from centre_numerique.config import VARIABLE_BASE
from centre_numerique.main import main
from centre_numerique.storage import Stockage
from tests.conftest import FauxHorloge


def _fournir(monkeypatch: pytest.MonkeyPatch, valeurs: list[str]) -> None:
    iterateur: Iterator[str] = iter(valeurs)

    def faux_input(_: str) -> str:
        try:
            return next(iterateur)
        except StopIteration:
            raise EOFError from None

    monkeypatch.setattr("builtins.input", faux_input)


def test_quitter_proprement(
    monkeypatch: pytest.MonkeyPatch, stockage: Stockage, horloge: FauxHorloge
) -> None:
    _fournir(monkeypatch, ["0"])

    assert main(stockage, horloge) == 0


def test_fin_de_saisie_sans_trace(
    monkeypatch: pytest.MonkeyPatch,
    stockage: Stockage,
    horloge: FauxHorloge,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _fournir(monkeypatch, [])

    assert main(stockage, horloge) == 0
    assert "Traceback" not in capsys.readouterr().out


def test_choix_absurdes_se_reaffichent(
    monkeypatch: pytest.MonkeyPatch,
    stockage: Stockage,
    horloge: FauxHorloge,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _fournir(monkeypatch, ["abc", "", "99", "-1", "SELECT * FROM postes", "0"])

    assert main(stockage, horloge) == 0
    sortie = capsys.readouterr().out
    assert sortie.count("Choix invalide.") == 5
    assert "Traceback" not in sortie


def test_identifiant_non_numerique(
    monkeypatch: pytest.MonkeyPatch,
    stockage: Stockage,
    horloge: FauxHorloge,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _fournir(monkeypatch, ["1", "5", "abc", "0", "0"])

    assert main(stockage, horloge) == 0
    sortie = capsys.readouterr().out
    assert "Identifiant invalide" in sortie
    assert "Traceback" not in sortie


def test_erreur_metier_affichee_sans_arret(
    monkeypatch: pytest.MonkeyPatch,
    stockage: Stockage,
    horloge: FauxHorloge,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _fournir(monkeypatch, ["1", "3", "999", "PC-X", "0", "0"])

    assert main(stockage, horloge) == 0
    sortie = capsys.readouterr().out
    assert "introuvable" in sortie
    assert "Traceback" not in sortie


def test_parcours_ajouter_panne_puis_resoudre(
    monkeypatch: pytest.MonkeyPatch, stockage: Stockage, horloge: FauxHorloge
) -> None:
    _fournir(
        monkeypatch,
        ["1", "2", "PC-01", "5", "1", "Ecran casse", "0", "4", "2", "1", "0", "0"],
    )

    assert main(stockage, horloge) == 0

    postes = stockage.lister_postes()
    assert [poste.nom for poste in postes] == ["PC-01"]
    assert not postes[0].est_en_panne

    incidents = stockage.lister_incidents()
    assert len(incidents) == 1
    assert incidents[0].est_resolu
    assert incidents[0].signale_le == horloge.instant
    assert incidents[0].resolu_le == horloge.instant


def test_base_inconnue_code_de_retour_2(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv(VARIABLE_BASE, "oracle")

    assert main() == 2
    assert VARIABLE_BASE in capsys.readouterr().out


def test_tableaux_vides(capsys: pytest.CaptureFixture[str]) -> None:
    affichage.afficher_postes([])
    affichage.afficher_usagers([])
    affichage.afficher_incidents([])

    sortie = capsys.readouterr().out
    assert "Aucun poste." in sortie
    assert "Aucun usager." in sortie
    assert "Aucun incident." in sortie
