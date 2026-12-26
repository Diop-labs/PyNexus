"""Tests du menu : effacement de l'ecran, saisies absurdes, reservations, fichiers, ping."""

import io
import json
import sys
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path

import pytest

from centre_numerique import affichage
from centre_numerique.main import main
from centre_numerique.models import Poste, Session, Usager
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


class _FauxTerminal(io.StringIO):
    def isatty(self) -> bool:
        return True


def _poste(stockage: Stockage, nom: str, adresse: str | None = None) -> int:
    poste = stockage.ajouter_poste(Poste(nom=nom, adresse=adresse))
    assert poste.id is not None
    return poste.id


def _usager(stockage: Stockage, matricule: str = "UIN001") -> int:
    usager = stockage.ajouter_usager(Usager(nom="Awa Diallo", matricule=matricule))
    assert usager.id is not None
    return usager.id


# --- effacement de l'ecran ------------------------------------------------------------------


def test_effacer_ecran_ne_fait_rien_hors_terminal(capsys: pytest.CaptureFixture[str]) -> None:
    affichage.effacer_ecran()

    assert capsys.readouterr().out == ""


def test_effacer_ecran_dans_un_vrai_terminal(monkeypatch: pytest.MonkeyPatch) -> None:
    terminal = _FauxTerminal()
    monkeypatch.setattr(sys, "stdout", terminal)

    affichage.effacer_ecran()

    assert terminal.getvalue() == "\033[2J\033[H"


def test_chaque_menu_commence_par_effacer_l_ecran(monkeypatch: pytest.MonkeyPatch) -> None:
    terminal = _FauxTerminal()
    monkeypatch.setattr(sys, "stdout", terminal)

    affichage.afficher_menu((("1", "Un"),))

    sortie = terminal.getvalue()
    assert sortie.startswith("\033[2J\033[H")
    assert "1. Un" in sortie


def test_attendre_entree_ne_bloque_pas_hors_terminal(monkeypatch: pytest.MonkeyPatch) -> None:
    def interdit(_: str) -> str:
        raise AssertionError("input() ne doit pas etre appele hors terminal")

    monkeypatch.setattr("builtins.input", interdit)

    affichage.attendre_entree()


def test_attendre_entree_dans_un_vrai_terminal(monkeypatch: pytest.MonkeyPatch) -> None:
    appels: list[str] = []
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)

    def faux_input(message: str) -> str:
        appels.append(message)
        return ""

    monkeypatch.setattr("builtins.input", faux_input)

    affichage.attendre_entree()

    assert len(appels) == 1
    assert "Entree" in appels[0]


# --- saisies absurdes -----------------------------------------------------------------------


def test_nom_de_poste_vide(
    monkeypatch: pytest.MonkeyPatch,
    stockage: Stockage,
    horloge: FauxHorloge,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _fournir(monkeypatch, ["1", "2", "", "0", "0"])

    assert main(stockage, horloge) == 0
    assert "vide" in capsys.readouterr().out
    assert stockage.lister_postes() == []


def test_matricule_invalide_a_l_inscription(
    monkeypatch: pytest.MonkeyPatch,
    stockage: Stockage,
    horloge: FauxHorloge,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _fournir(monkeypatch, ["2", "2", "Awa", "a b!", "0", "0"])

    assert main(stockage, horloge) == 0
    sortie = capsys.readouterr().out
    assert "matricule" in sortie.lower()
    assert "Traceback" not in sortie
    assert stockage.lister_usagers() == []


def test_identifiant_negatif_ou_inconnu(
    monkeypatch: pytest.MonkeyPatch,
    stockage: Stockage,
    horloge: FauxHorloge,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _fournir(monkeypatch, ["3", "2", "-5", "-1", "3", "3", "12345", "0", "0"])

    assert main(stockage, horloge) == 0
    sortie = capsys.readouterr().out
    assert "Traceback" not in sortie
    assert sortie.count("Erreur") >= 2


def test_fin_de_saisie_au_milieu_d_une_action(
    monkeypatch: pytest.MonkeyPatch,
    stockage: Stockage,
    horloge: FauxHorloge,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _fournir(monkeypatch, ["1", "3", "1"])

    assert main(stockage, horloge) == 0
    assert "Traceback" not in capsys.readouterr().out


def test_les_menus_ne_plantent_jamais_sur_des_saisies_absurdes(
    monkeypatch: pytest.MonkeyPatch,
    stockage: Stockage,
    horloge: FauxHorloge,
    capsys: pytest.CaptureFixture[str],
) -> None:
    absurdes = ["", "abc", "99", "-1", "1;DROP TABLE postes", "0"]
    scenario = [entree for menu in "123456789" for entree in (menu, *absurdes)] + ["0"]
    _fournir(monkeypatch, scenario)

    assert main(stockage, horloge) == 0
    assert "Traceback" not in capsys.readouterr().out


# --- reservations (A) -----------------------------------------------------------------------


def test_reserver_puis_annuler(
    monkeypatch: pytest.MonkeyPatch, stockage: Stockage, horloge: FauxHorloge
) -> None:
    poste_id = _poste(stockage, "PC-01")
    usager_id = _usager(stockage)
    _fournir(
        monkeypatch,
        ["7", "2", str(poste_id), str(usager_id), "2026-11-24 09:00", "2026-11-24 10:00", "0", "0"],
    )
    assert main(stockage, horloge) == 0
    reservations = stockage.lister_reservations(poste_id)
    assert len(reservations) == 1
    assert reservations[0].debut == datetime(2026, 11, 24, 9, 0)

    _fournir(monkeypatch, ["7", "3", str(reservations[0].id), "0", "0"])
    assert main(stockage, horloge) == 0
    assert stockage.lister_reservations(poste_id) == []


def test_lister_les_reservations_d_un_poste(
    monkeypatch: pytest.MonkeyPatch,
    stockage: Stockage,
    horloge: FauxHorloge,
    capsys: pytest.CaptureFixture[str],
) -> None:
    poste_id = _poste(stockage, "PC-01")
    _fournir(monkeypatch, ["7", "1", str(poste_id), "0", "0"])

    assert main(stockage, horloge) == 0
    assert "Aucune reservation." in capsys.readouterr().out


def test_reservation_refusee_date_invalide_ou_passee(
    monkeypatch: pytest.MonkeyPatch,
    stockage: Stockage,
    horloge: FauxHorloge,
    capsys: pytest.CaptureFixture[str],
) -> None:
    poste_id = _poste(stockage, "PC-01")
    usager_id = _usager(stockage)
    reserver = ["7", "2", str(poste_id), str(usager_id)]
    _fournir(
        monkeypatch,
        [*reserver, "demain matin", *reserver, "2026-11-22 09:00", "2026-11-22 10:00", "0", "0"],
    )

    assert main(stockage, horloge) == 0
    sortie = capsys.readouterr().out
    assert "Date invalide" in sortie
    assert "passe" in sortie
    assert stockage.lister_reservations(poste_id) == []


# --- import / export (A) --------------------------------------------------------------------


def test_importer_usagers_et_postes_depuis_le_menu(
    monkeypatch: pytest.MonkeyPatch,
    stockage: Stockage,
    horloge: FauxHorloge,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    usagers = tmp_path / "usagers.csv"
    usagers.write_text("matricule,nom\nUIN001,Awa\nUIN001,Doublon\n", encoding="utf-8")
    postes = tmp_path / "postes.csv"
    postes.write_text("nom,statut,adresse\nPC-01,en_service,10.0.0.2\n", encoding="utf-8")
    _fournir(monkeypatch, ["9", "1", str(usagers), "2", str(postes), "0", "0"])

    assert main(stockage, horloge) == 0

    sortie = capsys.readouterr().out
    assert "1 ligne(s) importee(s), 1 rejetee(s)." in sortie
    assert "ligne 3" in sortie
    assert [u.matricule for u in stockage.lister_usagers()] == ["UIN001"]
    assert [p.adresse for p in stockage.lister_postes()] == ["10.0.0.2"]


def test_fichier_a_importer_introuvable(
    monkeypatch: pytest.MonkeyPatch,
    stockage: Stockage,
    horloge: FauxHorloge,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _fournir(monkeypatch, ["9", "1", str(tmp_path / "absent.csv"), "0", "0"])

    assert main(stockage, horloge) == 0
    sortie = capsys.readouterr().out
    assert "illisible" in sortie
    assert "Traceback" not in sortie


def test_exporter_les_sessions_et_le_bilan(
    monkeypatch: pytest.MonkeyPatch,
    stockage: Stockage,
    horloge: FauxHorloge,
    tmp_path: Path,
) -> None:
    monkeypatch.chdir(tmp_path)
    poste_id = _poste(stockage, "PC-01", "10.0.0.2")
    usager_id = _usager(stockage)
    stockage.ajouter_session(Session(poste_id, usager_id, datetime(2026, 11, 23, 8, 0)))
    _fournir(monkeypatch, ["9", "3", "4", "0", "0"])

    assert main(stockage, horloge) == 0

    assert (tmp_path / "exports" / "sessions.csv").read_text(encoding="utf-8").count("\n") == 2
    bilan = json.loads((tmp_path / "exports" / "bilan.json").read_text(encoding="utf-8"))
    assert bilan["postes"][0]["adresse"] == "10.0.0.2"
    assert bilan["usagers"][0]["matricule"] == "UIN001"
    assert bilan["sessions"][0]["debut"] == "2026-11-23 08:00"


# --- ping (B) -------------------------------------------------------------------------------


def test_ping_definir_une_adresse_puis_verifier(
    monkeypatch: pytest.MonkeyPatch,
    stockage: Stockage,
    horloge: FauxHorloge,
    capsys: pytest.CaptureFixture[str],
) -> None:
    joignable = _poste(stockage, "PC-01")
    injoignable = _poste(stockage, "PC-02")
    _fournir(
        monkeypatch,
        [
            "8",
            "4",
            str(joignable),
            "10.0.0.2",
            "4",
            str(injoignable),
            "10.0.0.5",
            "2",
            "3",
            "0",
            "0",
        ],
    )

    assert main(stockage, horloge) == 0

    sortie = capsys.readouterr().out
    assert f"Poste {joignable} : joignable" in sortie
    assert f"Poste {injoignable} : INJOIGNABLE" in sortie
    assert len(stockage.lister_pings()) == 2


def test_ping_sans_adresse_et_adresse_dangereuse(
    monkeypatch: pytest.MonkeyPatch,
    stockage: Stockage,
    horloge: FauxHorloge,
    capsys: pytest.CaptureFixture[str],
) -> None:
    poste_id = _poste(stockage, "PC-01")
    _fournir(
        monkeypatch,
        ["8", "1", str(poste_id), "4", str(poste_id), "-oProxy=x", "2", "0", "0"],
    )

    assert main(stockage, horloge) == 0

    sortie = capsys.readouterr().out
    assert "n'a pas d'adresse" in sortie
    assert "Adresse invalide" in sortie
    assert "Aucun poste avec adresse" in sortie
    assert stockage.lister_pings() == []


def test_importer_l_historique_des_sessions_depuis_le_menu(
    monkeypatch: pytest.MonkeyPatch,
    stockage: Stockage,
    horloge: FauxHorloge,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    usagers = tmp_path / "usagers.csv"
    usagers.write_text("matricule,nom\nUIN001,Awa\n", encoding="utf-8")
    postes = tmp_path / "postes.csv"
    postes.write_text("nom,statut\nPC-01,en_service\n", encoding="utf-8")
    sessions = tmp_path / "sessions.csv"
    sessions.write_text(
        "poste,matricule,debut,fin\nPC-01,UIN001,2026-11-02 08:00,2026-11-02 10:00\n",
        encoding="utf-8",
    )
    _fournir(monkeypatch, ["9", "1", str(usagers), "2", str(postes), "5", str(sessions), "0", "0"])

    assert main(stockage, horloge) == 0

    assert "1 ligne(s) importee(s), 0 rejetee(s)." in capsys.readouterr().out
    assert len(stockage.lister_sessions()) == 1
