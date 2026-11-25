"""Resultat d'un ping (extension B). Champs FIGES ; validation a ecrire par B."""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class ResultatPing:
    """Reponse d'un poste a un ping : joignable ou non, avec la latence en millisecondes."""

    poste_id: int
    instant: datetime
    joignable: bool
    latence_ms: float | None = None
    id: int | None = None

    def __post_init__(self) -> None:
        """TODO (B) : refuser un id <= 0, une date avec fuseau, une latence negative.

        Un poste injoignable n'a pas de latence (None) ; un poste joignable en a une.
        Lever `DonneesInvalidesError`.
        """
