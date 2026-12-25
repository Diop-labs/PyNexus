"""Tests de l'adresse d'un poste (pour le ping) et de la defense contre l'injection d'options."""

import shutil
import subprocess

import pytest

from centre_numerique.exceptions import DonneesInvalidesError
from centre_numerique.services import PosteService
from centre_numerique.services.ping_service import ping_systeme
from centre_numerique.storage import Stockage


def test_definir_adresse(stockage: Stockage) -> None:
    postes = PosteService(stockage)
    poste = postes.ajouter_poste("PC-01")
    assert poste.id is not None

    assert postes.definir_adresse(poste.id, " 10.0.0.9 ").adresse == "10.0.0.9"
    assert stockage.obtenir_poste(poste.id).adresse == "10.0.0.9"
    assert postes.definir_adresse(poste.id, "").adresse is None
    for mauvaise in ("-oProxy", "10.0.0.1; rm", "a b"):
        with pytest.raises(DonneesInvalidesError):
            postes.definir_adresse(poste.id, mauvaise)


def test_ping_systeme_ne_lance_rien_pour_une_adresse_suspecte(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    appels: list[list[str]] = []
    monkeypatch.setattr(shutil, "which", lambda _: "/bin/ping")
    monkeypatch.setattr(subprocess, "run", lambda commande, **_: appels.append(commande))

    for adresse in ("", " ", "-f", "-c 100", " 10.0.0.1"):
        assert ping_systeme(adresse) is None
    assert appels == []
