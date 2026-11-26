"""Session d'utilisation d'un poste. Champs FIGES. Proprietaire : A."""

from dataclasses import dataclass
from datetime import datetime, timedelta

from centre_numerique.config import DUREE_MAX_SESSION
from centre_numerique.exceptions import (
    DonneesInvalidesError,
    DureeMaxDepasseeError,
    SessionDejaClotureeError,
)
from centre_numerique.models._validation import exiger_date_naive, exiger_identifiant


@dataclass
class Session:
    """Une session : un usager sur un poste, du `debut` a la `fin` (None si ouverte)."""

    poste_id: int
    usager_id: int
    debut: datetime
    fin: datetime | None = None
    id: int | None = None

    def __post_init__(self) -> None:
        """Refuse des ids <= 0, des dates avec fuseau, une fin avant le debut, une duree > 2 h."""
        exiger_identifiant(self.poste_id, "poste_id")
        exiger_identifiant(self.usager_id, "usager_id")
        if self.id is not None:
            exiger_identifiant(self.id, "id")
        exiger_date_naive(self.debut, "debut")
        if self.fin is not None:
            self._controler_fin(self.fin)

    def _controler_fin(self, fin: datetime) -> None:
        """Verifie qu'une fin est une date locale, apres le debut, et pas trop tardive."""
        exiger_date_naive(fin, "fin")
        if fin < self.debut:
            raise DonneesInvalidesError("La fin d'une session ne peut pas preceder son debut.")
        if fin - self.debut > DUREE_MAX_SESSION:
            raise DureeMaxDepasseeError("Une session ne peut pas depasser 2 heures.")

    @property
    def est_ouverte(self) -> bool:
        """Vrai tant que la session n'est pas terminee."""
        return self.fin is None

    def duree(self, maintenant: datetime | None = None) -> timedelta:
        """Duree de la session. Pour une session ouverte, `maintenant` est obligatoire."""
        reference = self.fin if self.fin is not None else maintenant
        if reference is None:
            raise DonneesInvalidesError("Session ouverte : fournir `maintenant`.")
        return reference - self.debut

    def cloturer(self, fin: datetime) -> None:
        """Termine la session a l'instant `fin`.

        Raises:
            SessionDejaClotureeError: la session est deja terminee.
            DonneesInvalidesError: `fin` precede le debut (ou n'est pas une date locale).
            DureeMaxDepasseeError: la session durerait plus de 2 h.

        En cas d'erreur, la session n'est pas modifiee.
        """
        if not self.est_ouverte:
            raise SessionDejaClotureeError("Cette session est deja terminee.")
        self._controler_fin(fin)
        self.fin = fin
