"""Reservation d'un poste (extension A). Champs FIGES. Proprietaire : A."""

from dataclasses import dataclass
from datetime import datetime

from centre_numerique.exceptions import DonneesInvalidesError
from centre_numerique.models._validation import exiger_date_naive, exiger_identifiant


@dataclass
class Reservation:
    """Un creneau reserve par un usager sur un poste, de `debut` a `fin` (exclue)."""

    poste_id: int
    usager_id: int
    debut: datetime
    fin: datetime
    id: int | None = None

    def __post_init__(self) -> None:
        """Refuse des ids <= 0, des dates avec fuseau et une fin <= debut."""
        exiger_identifiant(self.poste_id, "poste_id")
        exiger_identifiant(self.usager_id, "usager_id")
        if self.id is not None:
            exiger_identifiant(self.id, "id")
        exiger_date_naive(self.debut, "debut")
        exiger_date_naive(self.fin, "fin")
        if self.fin <= self.debut:
            raise DonneesInvalidesError("La fin d'une reservation doit suivre son debut.")
