"""Incident (panne) sur un poste. Champs FIGES ; validation a ecrire par C."""

from dataclasses import dataclass
from datetime import datetime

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
        """TODO (C) : refuser une description vide, des dates ou un statut incoherents.

        Un incident resolu a une date de resolution, un incident ouvert n'en a pas ;
        la resolution ne precede pas le signalement. Lever `DonneesInvalidesError`.
        """

    @property
    def est_resolu(self) -> bool:
        """Vrai si l'incident est resolu."""
        return self.statut is StatutIncident.RESOLU

    def resoudre(self, quand: datetime) -> None:
        """Marque l'incident comme resolu a l'instant `quand`.

        TODO (C) : lever `DonneesInvalidesError` si deja resolu ou si `quand` precede signale_le.
        """
        self.statut = StatutIncident.RESOLU
        self.resolu_le = quand
