"""Tests d'import/export CSV et JSON (A).

Les importeurs prennent les services de C ; en attendant qu'ils soient ecrits, ces faux
services (memes methodes, validation minimale) permettent de tester le code de A seul.
Une fois C fusionne, on peut les remplacer par `UsagerService` / `PosteService`.
"""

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
    importer_usagers,
)
from centre_numerique.models import Incident, Poste, Session, Usager
from centre_numerique.services import PosteService, UsagerService
from centre_numerique.storage import Stockage


class UsagerFaux(UsagerService):
    """Faux service : refuse nom vide et matricule trop court ; le doublon vient du stockage."""

    def inscrire(self, nom: str, matricule: str) -> Usager:
        if not nom.strip() or len(matricule) < 3:
            raise DonneesInvalidesError("Nom ou matricule invalide.")
        return self._stockage.ajouter_usager(Usager(nom=nom, matricule=matricule))


class PosteFaux(PosteService):
    """Faux service : refuse un nom vide ; le doublon vient du stockage."""

    def ajouter_poste(self, nom: str) -> Poste:
        if not nom.strip():
            raise DonneesInvalidesError("Nom vide.")
        return self._stockage.ajouter_poste(Poste(nom=nom))

    def declarer_panne(self, poste_id: int, description: str) -> Incident:
        poste = self._stockage.obtenir_poste(poste_id)
        poste.declarer_en_panne()
        self._stockage.mettre_a_jour_poste(poste)
        return self._stockage.ajouter_incident(
            Incident(poste_id=poste_id, description=description, signale_le=datetime(2026, 1, 1))
        )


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
    rapport = importer_usagers(fichier, UsagerFaux(stockage))
    assert rapport.importees == 2
    assert [numero for numero, _ in rapport.rejets] == [3, 4, 5]
    assert len(stockage.lister_usagers()) == 2


def test_import_usagers_ligne_incomplete_rejetee(stockage: Stockage, tmp_path: Path) -> None:
    fichier = _ecrire(tmp_path / "usagers.csv", "matricule,nom\nU001\nU002,Awa,en trop\nU003,Ok\n")
    rapport = importer_usagers(fichier, UsagerFaux(stockage))
    assert rapport.importees == 1
    assert [numero for numero, _ in rapport.rejets] == [2, 3]


def test_en_tetes_incorrectes_ou_fichier_absent(stockage: Stockage, tmp_path: Path) -> None:
    fichier = _ecrire(tmp_path / "usagers.csv", "nom,prenom\nAwa,X\n")
    with pytest.raises(DonneesInvalidesError):
        importer_usagers(fichier, UsagerFaux(stockage))
    with pytest.raises(DonneesInvalidesError):
        importer_postes(tmp_path / "absent.csv", PosteFaux(stockage))


def test_import_postes_statut_inconnu_et_doublon_rejetes(
    stockage: Stockage, tmp_path: Path
) -> None:
    fichier = _ecrire(
        tmp_path / "postes.csv",
        "nom,statut,adresse\nPC-01,en_service,10.0.0.1\nPC-02,casse,\npc-01,en_service,\n"
        "PC-03,en_panne,\n",
    )
    rapport = importer_postes(fichier, PosteFaux(stockage))
    assert rapport.importees == 2
    assert [numero for numero, _ in rapport.rejets] == [3, 4]
    assert [p.nom for p in stockage.lister_postes() if p.est_en_panne] == ["PC-03"]
    assert len(stockage.lister_incidents(non_resolus_seulement=True)) == 1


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
