"""Tests de C : validation des modeles Poste, Usager, Incident et Logiciel."""

from datetime import datetime, timedelta

import pytest

from centre_numerique.exceptions import DonneesInvalidesError
from centre_numerique.models import (
    Incident,
    Logiciel,
    Poste,
    StatutIncident,
    StatutPoste,
    Usager,
)

SIGNALE = datetime(2026, 1, 5, 9, 0)


def test_poste_normalise_nom_et_adresse() -> None:
    poste = Poste(nom="  PC-01  ", adresse="  192.0.2.1  ")

    assert poste.nom == "PC-01"
    assert poste.adresse == "192.0.2.1"


def test_poste_accepte_statut_texte() -> None:
    poste = Poste(nom="PC-01", statut="en_panne")  # type: ignore[arg-type]

    assert poste.statut is StatutPoste.EN_PANNE


def test_poste_refuse_statut_inconnu() -> None:
    with pytest.raises(DonneesInvalidesError):
        Poste(nom="PC-01", statut="inconnu")  # type: ignore[arg-type]


@pytest.mark.parametrize("nom", ["", "   ", "x" * 51])
def test_poste_refuse_nom_invalide(nom: str) -> None:
    with pytest.raises(DonneesInvalidesError):
        Poste(nom=nom)


@pytest.mark.parametrize("identifiant", [0, -1, True])
def test_poste_refuse_identifiant_invalide(identifiant: int) -> None:
    with pytest.raises(DonneesInvalidesError):
        Poste(nom="PC-01", id=identifiant)


def test_usager_normalise_matricule() -> None:
    usager = Usager(nom="  Awa  ", matricule=" etu-01 ")

    assert usager.nom == "Awa"
    assert usager.matricule == "ETU-01"


@pytest.mark.parametrize("matricule", ["AB", "A" * 21, "ETU 01", "ETU_01", ""])
def test_usager_refuse_matricule_invalide(matricule: str) -> None:
    with pytest.raises(DonneesInvalidesError):
        Usager(nom="Awa", matricule=matricule)


def test_usager_refuse_nom_ou_identifiant_invalide() -> None:
    with pytest.raises(DonneesInvalidesError):
        Usager(nom="   ", matricule="ETU-01")
    with pytest.raises(DonneesInvalidesError):
        Usager(nom="Awa", matricule="ETU-01", id=0)


def test_incident_valide_ouvert_et_resolu() -> None:
    ouvert = Incident(poste_id=1, description="  Ecran casse  ", signale_le=SIGNALE)
    resolu = Incident(
        poste_id=1,
        description="Clavier casse",
        signale_le=SIGNALE,
        statut=StatutIncident.RESOLU,
        resolu_le=SIGNALE + timedelta(hours=1),
    )

    assert ouvert.description == "Ecran casse"
    assert not ouvert.est_resolu
    assert resolu.est_resolu
    assert resolu.resolu_le == SIGNALE + timedelta(hours=1)


def test_incident_refuse_etats_incoherents() -> None:
    with pytest.raises(DonneesInvalidesError):
        Incident(poste_id=1, description="", signale_le=SIGNALE)
    with pytest.raises(DonneesInvalidesError):
        Incident(
            poste_id=1,
            description="Panne",
            signale_le=SIGNALE,
            statut=StatutIncident.RESOLU,
        )
    with pytest.raises(DonneesInvalidesError):
        Incident(
            poste_id=1,
            description="Panne",
            signale_le=SIGNALE,
            resolu_le=SIGNALE + timedelta(hours=1),
        )
    with pytest.raises(DonneesInvalidesError):
        Incident(
            poste_id=1,
            description="Panne",
            signale_le=SIGNALE,
            statut=StatutIncident.RESOLU,
            resolu_le=SIGNALE - timedelta(minutes=1),
        )


def test_incident_resoudre_et_refus() -> None:
    incident = Incident(poste_id=1, description="Panne", signale_le=SIGNALE)
    incident.resoudre(SIGNALE + timedelta(hours=1))

    assert incident.est_resolu
    assert incident.resolu_le == SIGNALE + timedelta(hours=1)
    with pytest.raises(DonneesInvalidesError):
        incident.resoudre(SIGNALE + timedelta(hours=2))

    autre = Incident(poste_id=2, description="Panne", signale_le=SIGNALE)
    with pytest.raises(DonneesInvalidesError):
        autre.resoudre(SIGNALE - timedelta(minutes=1))
    assert not autre.est_resolu


def test_logiciel_nettoie_et_refuse_valeurs_vides() -> None:
    logiciel = Logiciel(nom="  Python  ", version=" 3.14 ")
    assert logiciel.nom == "Python"
    assert logiciel.version == "3.14"

    for nom, version in [("", "1"), (" ", "1"), ("Python", ""), ("Python", " ")]:
        with pytest.raises(DonneesInvalidesError):
            Logiciel(nom=nom, version=version)
    with pytest.raises(DonneesInvalidesError):
        Logiciel(nom="Python", version="3.14", id=0)
