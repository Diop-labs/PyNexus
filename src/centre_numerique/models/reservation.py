"""Reservation d'un poste (extension A). Champs FIGES ; validation a ecrire par A."""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class Reservation:
    """Un creneau reserve par un usager sur un poste, de `debut` a `fin` (exclue)."""

    poste_id: int
    usager_id: int
    debut: datetime
    fin: datetime
    id: int | None = None

    def __post_init__(self) -> None:
        """TODO (A) : refuser des ids <= 0, des dates avec fuseau, une fin <= debut.

        Lever `DonneesInvalidesError`.
        """
