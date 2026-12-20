"""Resultat d'un ping (extension B). Champs FIGES ; validation a ecrire par B."""

from dataclasses import dataclass
from datetime import datetime

from centre_numerique.exceptions import DonneesInvalidesError


@dataclass
class ResultatPing:
    """Reponse d'un poste a un ping : joignable ou non, avec la latence en millisecondes."""

    poste_id: int
    instant: datetime
    joignable: bool
    latence_ms: float | None = None
    id: int | None = None

    def __post_init__(self) -> None:
        """Valide l'identifiant, la date, la latence et leur coherence avec `joignable`."""
        if self.poste_id <= 0:
            raise DonneesInvalidesError("L'identifiant du poste doit etre strictement positif.")
        if self.id is not None and self.id <= 0:
            raise DonneesInvalidesError("L'identifiant du ping doit etre strictement positif.")
        if self.instant.tzinfo is not None:
            raise DonneesInvalidesError("La date du ping doit etre naive (sans fuseau).")
        if self.latence_ms is not None and self.latence_ms < 0:
            raise DonneesInvalidesError("La latence ne peut pas etre negative.")
        if (self.latence_ms is not None) != self.joignable:
            raise DonneesInvalidesError(
                "Un poste joignable a une latence, un poste injoignable n'en a pas."
            )
