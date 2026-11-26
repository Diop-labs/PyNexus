"""Enumerations du domaine. Proprietaire : C."""

from enum import StrEnum


class StatutPoste(StrEnum):
    """Etat d'un poste. L'occupation se deduit des sessions ouvertes, pas du statut."""

    EN_SERVICE = "en_service"
    EN_PANNE = "en_panne"


class StatutIncident(StrEnum):
    """Etat d'un incident."""

    OUVERT = "ouvert"
    RESOLU = "resolu"
