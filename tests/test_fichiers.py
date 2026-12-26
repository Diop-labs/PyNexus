"""Tests d'import/export CSV et JSON (A), avec les vrais services de C."""

import csv
import json
from datetime import datetime
from pathlib import Path

import pytest

from centre_numerique.exceptions import DonneesInvalidesError
from centre_numerique.fichiers import (
    exporter_json,
    exporter_sessions_csv,
    importer_postes,
    importer_sessions,
    importer_usagers,
)
from centre_numerique.models import Session
from centre_numerique.services import PosteService, UsagerService
from centre_numerique.storage import Stockage


def _ecrire(chemin: Path, texte: str) -> Path:
    chemin.write_text(texte, encoding="utf-8")
    return chemin


def test_import_usagers_ecarte_les_lignes_fautives_avec_leur_numero(
    stockage: Stockage, tmp_path: Path
) -> None:
    fichier = _ecrire(
        tmp_path / "usagers.csv",
        "matricule,nom\nU001,Awa\nU001,Doublon\n,Sans matricule\nU003,\nU004,Moussa\n",
    )
    rapport = importer_usagers(fichier, UsagerService(stockage))
    assert rapport.importees == 2
    assert [numero for numero, _ in rapport.rejets] == [3, 4, 5]
    assert len(stockage.lister_usagers()) == 2


def test_import_usagers_ligne_incomplete_rejetee(stockage: Stockage, tmp_path: Path) -> None:
    fichier = _ecrire(tmp_path / "usagers.csv", "matricule,nom\nU001\nU002,Awa,en trop\nU003,Ok\n")
    rapport = importer_usagers(fichier, UsagerService(stockage))
    assert rapport.importees == 1
    assert [numero for numero, _ in rapport.rejets] == [2, 3]


def test_en_tetes_incorrectes_ou_fichier_absent(stockage: Stockage, tmp_path: Path) -> None:
    fichier = _ecrire(tmp_path / "usagers.csv", "nom,prenom\nAwa,X\n")
    with pytest.raises(DonneesInvalidesError):
        importer_usagers(fichier, UsagerService(stockage))
    with pytest.raises(DonneesInvalidesError):
        importer_postes(tmp_path / "absent.csv", PosteService(stockage))


def test_import_postes_statut_inconnu_et_doublon_rejetes(
    stockage: Stockage, tmp_path: Path
) -> None:
    fichier = _ecrire(
        tmp_path / "postes.csv",
        "nom,statut,adresse\nPC-01,en_service,10.0.0.1\nPC-02,casse,\npc-01,en_service,\n"
        "PC-03,en_panne,\n",
    )
    rapport = importer_postes(fichier, PosteService(stockage))
    assert rapport.importees == 2
    assert [numero for numero, _ in rapport.rejets] == [3, 4]
    assert [p.nom for p in stockage.lister_postes() if p.est_en_panne] == ["PC-03"]
    assert len(stockage.lister_incidents(non_resolus_seulement=True)) == 1
    adresses = {p.nom: p.adresse for p in stockage.lister_postes()}
    assert adresses["PC-01"] == "10.0.0.1"
    assert adresses["PC-03"] is None


def test_import_postes_adresse_invalide_rejette_la_ligne(
    stockage: Stockage, tmp_path: Path
) -> None:
    fichier = _ecrire(
        tmp_path / "postes.csv",
        "nom,statut,adresse\nPC-01,en_service,-oProxy\nPC-02,en_service,10.0.0.2\n",
    )
    rapport = importer_postes(fichier, PosteService(stockage))
    assert rapport.importees == 1
    assert [numero for numero, _ in rapport.rejets] == [2]
    assert [p.nom for p in stockage.lister_postes()] == ["PC-02"]


def test_export_sessions_csv_relu(tmp_path: Path) -> None:
    sessions = [
        Session(1, 2, datetime(2026, 11, 23, 8, 0), datetime(2026, 11, 23, 9, 30)),
        Session(3, 4, datetime(2026, 11, 23, 10, 0)),
    ]
    chemin = exporter_sessions_csv(sessions, tmp_path / "sortie" / "sessions.csv")
    with chemin.open(encoding="utf-8", newline="") as fichier:
        lignes = list(csv.reader(fichier))
    assert lignes[0] == ["poste_id", "usager_id", "debut", "fin"]
    assert lignes[1] == ["1", "2", "2026-11-23 08:00", "2026-11-23 09:30"]
    assert lignes[2] == ["3", "4", "2026-11-23 10:00", ""]


def test_export_json_valide_avec_dates(tmp_path: Path) -> None:
    chemin = exporter_json(
        {"bilan": "Réunion", "instant": datetime(2026, 11, 23, 8, 5)}, tmp_path / "bilan.json"
    )
    assert json.loads(chemin.read_text(encoding="utf-8")) == {
        "bilan": "Réunion",
        "instant": "2026-11-23 08:05",
    }


def test_export_json_refuse_un_type_inconnu(tmp_path: Path) -> None:
    with pytest.raises(TypeError):
        exporter_json({"x": object()}, tmp_path / "x.json")


def _preparer_historique(stockage: Stockage, tmp_path: Path) -> Path:
    UsagerService(stockage).inscrire("Awa", "U001")
    PosteService(stockage).ajouter_poste("PC-01")
    return tmp_path / "sessions.csv"


def test_import_sessions_alimente_la_base_et_signale_les_rejets(
    stockage: Stockage, tmp_path: Path
) -> None:
    fichier = _preparer_historique(stockage, tmp_path)
    _ecrire(
        fichier,
        "poste,matricule,debut,fin\n"
        "PC-01,U001,2026-11-02 08:00,2026-11-02 10:00\n"
        "PC-01,U001,2026-11-02 08:00,2026-11-02 10:00\n"
        "PC-99,U001,2026-11-02 08:00,2026-11-02 10:00\n"
        "PC-01,U999,2026-11-02 08:00,2026-11-02 10:00\n"
        "PC-01,U001,hier,2026-11-02 10:00\n"
        "PC-01,U001,2026-11-03 08:00,2026-11-03 12:00\n"
        "PC-01,U001,2026-11-04 08:00,2026-11-04 10:00\n",
    )
    rapport = importer_sessions(fichier, stockage)
    assert rapport.importees == 2
    assert [numero for numero, _ in rapport.rejets] == [3, 4, 5, 6, 7]
    assert len(stockage.lister_sessions()) == 2


def test_import_sessions_ouverte_une_seule_fois(stockage: Stockage, tmp_path: Path) -> None:
    fichier = _preparer_historique(stockage, tmp_path)
    _ecrire(
        fichier,
        "poste,matricule,debut,fin\nPC-01,U001,2026-11-02 08:00,\nPC-01,U001,2026-11-03 08:00,\n",
    )
    rapport = importer_sessions(fichier, stockage)
    assert (rapport.importees, [n for n, _ in rapport.rejets]) == (1, [3])


def test_import_sessions_fichier_absent(stockage: Stockage, tmp_path: Path) -> None:
    with pytest.raises(DonneesInvalidesError):
        importer_sessions(tmp_path / "absent.csv", stockage)
