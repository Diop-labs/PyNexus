"""Tests de B : jeu de donnees d'essai deterministe et conforme aux regles."""

import csv
import itertools
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

from centre_numerique.demo import generer, main
from centre_numerique.models import (
    Incident,
    Poste,
    Session,
    StatutIncident,
    StatutPoste,
    Usager,
)

FORMAT = "%Y-%m-%d %H:%M"
FICHIERS = (
    "usagers.csv",
    "postes.csv",
    "sessions.csv",
    "incidents.csv",
    "usagers_fautifs.csv",
)


def _lire_csv(chemin: Path) -> list[dict[str, str]]:
    with chemin.open(encoding="utf-8", newline="") as fichier:
        return list(csv.DictReader(fichier))


def _date(texte: str) -> datetime:
    return datetime.strptime(texte, FORMAT)


def _lundi(instant: datetime) -> datetime:
    return instant - timedelta(days=instant.weekday())


def test_volumes_generes(tmp_path: Path) -> None:
    compteurs = generer(tmp_path)
    assert compteurs["usagers"] >= 40
    assert compteurs["postes"] > 0
    assert compteurs["sessions"] > 0
    assert compteurs["incidents"] > 0
    sessions = _lire_csv(tmp_path / "sessions.csv")
    semaines = {_lundi(_date(ligne["debut"])).date() for ligne in sessions}
    assert len(semaines) >= 3


def test_generation_deterministe(tmp_path: Path) -> None:
    premier = tmp_path / "premier"
    second = tmp_path / "second"
    generer(premier, graine=1234)
    generer(second, graine=1234)
    for nom in FICHIERS:
        assert (premier / nom).read_bytes() == (second / nom).read_bytes()


def test_chaque_ligne_respecte_les_modeles(tmp_path: Path) -> None:
    generer(tmp_path)
    postes = _lire_csv(tmp_path / "postes.csv")
    usagers = _lire_csv(tmp_path / "usagers.csv")
    sessions = _lire_csv(tmp_path / "sessions.csv")
    incidents = _lire_csv(tmp_path / "incidents.csv")
    ids_postes: dict[str, int] = {}
    for identifiant, ligne in enumerate(postes, start=1):
        Poste(
            nom=ligne["nom"],
            statut=StatutPoste(ligne["statut"]),
            adresse=ligne["adresse"] or None,
            id=identifiant,
        )
        ids_postes[ligne["nom"]] = identifiant
    ids_usagers: dict[str, int] = {}
    for identifiant, ligne in enumerate(usagers, start=1):
        Usager(nom=ligne["nom"], matricule=ligne["matricule"], id=identifiant)
        ids_usagers[ligne["matricule"]] = identifiant
    for ligne in sessions:
        debut = _date(ligne["debut"])
        fin = _date(ligne["fin"])
        Session(
            poste_id=ids_postes[ligne["poste"]],
            usager_id=ids_usagers[ligne["matricule"]],
            debut=debut,
            fin=fin,
        )
    for ligne in incidents:
        resolu = _date(ligne["resolu_le"]) if ligne["resolu_le"] else None
        Incident(
            poste_id=ids_postes[ligne["poste"]],
            description=ligne["description"],
            signale_le=_date(ligne["signale_le"]),
            statut=StatutIncident.RESOLU if resolu is not None else StatutIncident.OUVERT,
            resolu_le=resolu,
        )


def test_pas_de_chevauchement_ni_de_duree_trop_longue(tmp_path: Path) -> None:
    generer(tmp_path)
    sessions = _lire_csv(tmp_path / "sessions.csv")
    par_poste: dict[str, list[tuple[datetime, datetime]]] = defaultdict(list)
    par_usager: dict[str, list[tuple[datetime, datetime]]] = defaultdict(list)
    for ligne in sessions:
        debut = _date(ligne["debut"])
        fin = _date(ligne["fin"])
        assert fin - debut <= timedelta(hours=2)
        par_poste[ligne["poste"]].append((debut, fin))
        par_usager[ligne["matricule"]].append((debut, fin))
    for intervalles in (*par_poste.values(), *par_usager.values()):
        intervalles.sort()
        for (_, fin_precedente), (debut_suivante, _) in itertools.pairwise(intervalles):
            assert fin_precedente <= debut_suivante


def test_quota_hebdomadaire_respecte(tmp_path: Path) -> None:
    generer(tmp_path)
    sessions = _lire_csv(tmp_path / "sessions.csv")
    usage: dict[tuple[str, object], timedelta] = defaultdict(timedelta)
    for ligne in sessions:
        debut = _date(ligne["debut"])
        fin = _date(ligne["fin"])
        usage[(ligne["matricule"], _lundi(debut).date())] += fin - debut
    assert all(duree <= timedelta(hours=10) for duree in usage.values())


def test_aucune_session_sur_un_poste_en_panne(tmp_path: Path) -> None:
    generer(tmp_path)
    statuts = {ligne["nom"]: ligne["statut"] for ligne in _lire_csv(tmp_path / "postes.csv")}
    for ligne in _lire_csv(tmp_path / "sessions.csv"):
        assert statuts[ligne["poste"]] == "en_service"


def test_fichier_fautif_et_ligne_de_commande(tmp_path: Path) -> None:
    sortie = tmp_path / "sortie"
    assert main(["--sortie", str(sortie), "--graine", "7"]) == 0
    for nom in FICHIERS:
        assert (sortie / nom).is_file()
    fautifs = _lire_csv(sortie / "usagers_fautifs.csv")
    assert len(fautifs) == 5
    assert any(ligne["nom"] == "" for ligne in fautifs)
    assert any(ligne["matricule"] == "AB" for ligne in fautifs)
