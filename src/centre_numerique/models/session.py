"""Session d'utilisation d'un poste. Champs FIGES ; regles a ecrire par A."""

from dataclasses import dataclass
from datetime import datetime, timedelta

from centre_numerique.exceptions import DonneesInvalidesError


@dataclass
class Session:
    """Une session : un usager sur un poste, du `debut` a la `fin` (None si ouverte)."""

    poste_id: int
    usager_id: int
    debut: datetime
    fin: datetime | None = None
    id: int | None = None

    def __post_init__(self) -> None:
        """TODO (A) : refuser des ids <= 0, des dates avec fuseau, une fin avant le debut.

        Refuser aussi une duree superieure a `config.DUREE_MAX_SESSION`
        (`DureeMaxDepasseeError`). Autres cas : `DonneesInvalidesError`.
        """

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

        TODO (A) : lever `SessionDejaClotureeError` si elle est deja terminee,
        `DonneesInvalidesError` si `fin` precede le debut, `DureeMaxDepasseeError` si trop longue.
        En cas d'erreur, la session ne doit pas etre modifiee.
        """
        self.fin = fin
