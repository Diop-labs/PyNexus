"""Incident (panne) sur un poste. Champs FIGES ; validation a ecrire par C."""

from dataclasses import dataclass
from datetime import datetime

from centre_numerique.exceptions import DonneesInvalidesError
from centre_numerique.models._validation import (
    exiger_date_naive,
    exiger_enum,
    exiger_identifiant,
    exiger_texte,
)
from centre_numerique.models.enums import StatutIncident


@dataclass
class Incident:
    """Une panne signalee sur un poste."""

    poste_id: int
    description: str
    signale_le: datetime
    statut: StatutIncident = StatutIncident.OUVERT
    resolu_le: datetime | None = None
    id: int | None = None

    def __post_init__(self) -> None:
        """Valide la description, les dates et la coherence du statut."""
        exiger_identifiant(self.poste_id, "L'identifiant du poste")
        self.description = exiger_texte(self.description, "La description de l'incident", 500)
        self.signale_le = exiger_date_naive(self.signale_le, "La date de signalement")
        self.statut = exiger_enum(self.statut, StatutIncident, "Statut d'incident")
        if self.resolu_le is not None:
            self.resolu_le = exiger_date_naive(self.resolu_le, "La date de resolution")
        if (self.statut is StatutIncident.RESOLU) != (self.resolu_le is not None):
            raise DonneesInvalidesError(
                "Un incident resolu a une date de resolution, un incident ouvert n'en a pas."
            )
        if self.resolu_le is not None and self.resolu_le < self.signale_le:
            raise DonneesInvalidesError("La resolution ne peut pas preceder le signalement.")
        if self.id is not None:
            exiger_identifiant(self.id, "L'identifiant de l'incident")

    @property
    def est_resolu(self) -> bool:
        """Vrai si l'incident est resolu."""
        return self.statut is StatutIncident.RESOLU

    def resoudre(self, quand: datetime) -> None:
        """Marque l'incident comme resolu a l'instant `quand`."""
        if self.est_resolu:
            raise DonneesInvalidesError("Cet incident est deja resolu.")
        quand = exiger_date_naive(quand, "La date de resolution")
        if quand < self.signale_le:
            raise DonneesInvalidesError("La resolution ne peut pas preceder le signalement.")
        self.statut = StatutIncident.RESOLU
        self.resolu_le = quand
