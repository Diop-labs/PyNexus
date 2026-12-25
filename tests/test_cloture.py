"""Tests de la tache automatique du soir (A)."""

import logging
from datetime import datetime
from pathlib import Path

import pytest

from centre_numerique.models import Incident, Poste, Session, Usager
from centre_numerique.storage import Stockage
from centre_numerique.tasks import cloture
from centre_numerique.tasks.cloture import main, rapport_du_jour


@pytest.fixture
def stockage_prepare(stockage: Stockage, monkeypatch: pytest.MonkeyPatch) -> Stockage:
    """Un stockage avec une session oubliee et une panne ouverte, utilise par `main`."""
    stockage.ajouter_poste(Poste(nom="PC-01"))
    stockage.ajouter_usager(Usager(nom="Awa", matricule="U001"))
    stockage.ajouter_session(Session(1, 1, datetime(2026, 1, 5, 8, 0)))
    stockage.ajouter_incident(
        Incident(poste_id=1, description="Ecran noir", signale_le=datetime(2026, 1, 5, 9, 0))
    )
    monkeypatch.setattr(cloture, "creer_stockage", lambda _env: stockage)
    return stockage


def test_cloture_les_sessions_oubliees_et_ecrit_le_rapport(
    stockage_prepare: Stockage, tmp_path: Path
) -> None:
    assert main(["--sortie", str(tmp_path)]) == 0
    assert stockage_prepare.sessions_ouvertes() == []
    rapports = list(tmp_path.glob("rapport-*.txt"))
    assert len(rapports) == 1
    texte = rapports[0].read_text(encoding="utf-8")
    assert "Sessions cloturees : 1" in texte
    assert "Ecran noir" in texte


def test_a_blanc_ne_modifie_rien(
    stockage_prepare: Stockage, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["--a-blanc", "--sortie", str(tmp_path)]) == 0
    assert len(stockage_prepare.sessions_ouvertes()) == 1
    assert list(tmp_path.glob("rapport-*.txt")) == []
    assert "Sessions cloturees : 1" in capsys.readouterr().out


def test_argument_invalide_renvoie_2(tmp_path: Path) -> None:
    assert main(["--option-inconnue"]) == 2


def test_configuration_invalide_renvoie_2(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("CENTRE_NUMERIQUE_BASE", "nimporte-quoi")
    assert main(["--sortie", str(tmp_path)]) == 2


def test_le_journal_contient_le_nombre_de_sessions(
    stockage_prepare: Stockage, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.INFO, logger="centre_numerique.cloture"):
        main(["--sortie", str(tmp_path)])
    assert "1 session(s) cloturee(s)" in caplog.text


def test_rapport_du_jour_sans_rien() -> None:
    texte = rapport_du_jour([], [])
    assert "Sessions cloturees : 0" in texte
    assert "Pannes ouvertes : 0" in texte
