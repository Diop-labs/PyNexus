"""Tests de B : comportement propre a l'implementation SQLite.

Les tests utilisent des fichiers temporaires (`tmp_path`) et jamais la base reelle.
"""

import sqlite3
from datetime import datetime
from pathlib import Path

import pytest

from centre_numerique.exceptions import StockageError
from centre_numerique.models import Poste, Session, Usager
from centre_numerique.storage.sqlite import StockageSqlite

DEBUT = datetime(2026, 11, 23, 8, 0)


def test_les_donnees_survivent_a_la_reouverture(tmp_path: Path) -> None:
    chemin = str(tmp_path / "persistance.db")
    premier = StockageSqlite(chemin)
    poste = premier.ajouter_poste(Poste(nom="PC-01"))
    usager = premier.ajouter_usager(Usager(nom="Aminata", matricule="ETU001"))
    assert poste.id is not None
    assert usager.id is not None
    premier._connexion.close()

    second = StockageSqlite(chemin)
    assert second.obtenir_poste(poste.id).nom == "PC-01"
    assert second.obtenir_usager(usager.id).matricule == "ETU001"


def test_deux_sessions_ouvertes_pour_un_meme_poste_sont_refusees(tmp_path: Path) -> None:
    stockage = StockageSqlite(str(tmp_path / "poste.db"))
    poste = stockage.ajouter_poste(Poste(nom="PC-01"))
    premier = stockage.ajouter_usager(Usager(nom="Aminata", matricule="ETU001"))
    second = stockage.ajouter_usager(Usager(nom="Ibrahim", matricule="ETU002"))
    assert poste.id is not None
    assert premier.id is not None
    assert second.id is not None
    stockage.ajouter_session(Session(poste_id=poste.id, usager_id=premier.id, debut=DEBUT))
    with pytest.raises(sqlite3.IntegrityError):
        stockage._connexion.execute(
            "INSERT INTO sessions (poste_id, usager_id, debut, fin) VALUES (?, ?, ?, NULL)",
            (poste.id, second.id, DEBUT.isoformat(sep=" ")),
        )


def test_deux_sessions_ouvertes_pour_un_meme_usager_sont_refusees(tmp_path: Path) -> None:
    stockage = StockageSqlite(str(tmp_path / "usager.db"))
    premier = stockage.ajouter_poste(Poste(nom="PC-01"))
    second = stockage.ajouter_poste(Poste(nom="PC-02"))
    usager = stockage.ajouter_usager(Usager(nom="Aminata", matricule="ETU001"))
    assert premier.id is not None
    assert second.id is not None
    assert usager.id is not None
    stockage.ajouter_session(Session(poste_id=premier.id, usager_id=usager.id, debut=DEBUT))
    with pytest.raises(sqlite3.IntegrityError):
        stockage._connexion.execute(
            "INSERT INTO sessions (poste_id, usager_id, debut, fin) VALUES (?, ?, ?, NULL)",
            (second.id, usager.id, DEBUT.isoformat(sep=" ")),
        )


def test_cle_etrangere_inconnue_et_check_viole_sont_refuses(tmp_path: Path) -> None:
    stockage = StockageSqlite(str(tmp_path / "contraintes.db"))
    with pytest.raises(sqlite3.IntegrityError):
        stockage._connexion.execute(
            "INSERT INTO sessions (poste_id, usager_id, debut, fin) VALUES (?, ?, ?, NULL)",
            (999, 999, DEBUT.isoformat(sep=" ")),
        )
    with pytest.raises(sqlite3.IntegrityError):
        stockage._connexion.execute("INSERT INTO postes (nom) VALUES (?)", ("   ",))


def test_un_texte_sql_est_stocke_tel_quel_sans_injection(tmp_path: Path) -> None:
    stockage = StockageSqlite(str(tmp_path / "texte.db"))
    dangereux = "PC'; DROP TABLE postes; --"
    poste = stockage.ajouter_poste(Poste(nom=dangereux))
    assert poste.id is not None
    assert stockage.obtenir_poste(poste.id).nom == dangereux
    stockage.ajouter_poste(Poste(nom="PC-02"))
    assert len(stockage.lister_postes()) == 2


def test_une_panne_de_base_leve_stockageerror(tmp_path: Path) -> None:
    stockage = StockageSqlite(str(tmp_path / "panne.db"))
    stockage._connexion.close()
    with pytest.raises(StockageError):
        stockage.lister_postes()
