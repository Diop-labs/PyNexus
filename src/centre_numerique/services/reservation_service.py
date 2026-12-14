"""Reservation d'un poste (extension A). A ECRIRE PAR A. Signatures FIGEES."""

from datetime import datetime

from centre_numerique.models import Reservation
from centre_numerique.storage import Stockage
from centre_numerique.utils import Horloge, maintenant


class ReservationService:
    """Reserve un creneau sur un poste, sans conflit avec reservations ni sessions."""

    def __init__(self, stockage: Stockage, horloge: Horloge = maintenant) -> None:
        """Cree le service sur un stockage et une horloge (injectable dans les tests)."""
        self._stockage = stockage
        self._horloge = horloge

    def reserver(
        self, poste_id: int, usager_id: int, debut: datetime, fin: datetime
    ) -> Reservation:
        """TODO (A) : reserve le poste de `debut` a `fin`.

        Raises:
            PosteIntrouvableError, UsagerIntrouvableError
            PosteEnPanneError: le poste est declare en panne.
            DonneesInvalidesError: fin <= debut, ou creneau dans le passe.
            CreneauIndisponibleError: le creneau chevauche une autre reservation du poste, ou
                une session ouverte sur ce poste qui n'est pas encore terminee a `debut`.
        """
        raise NotImplementedError

    def annuler(self, reservation_id: int) -> None:
        """TODO (A) : annule la reservation. Raises: ReservationIntrouvableError."""
        raise NotImplementedError

    def reservations_du_poste(self, poste_id: int) -> list[Reservation]:
        """TODO (A) : reservations de ce poste, triees par debut. Raises: PosteIntrouvableError."""
        raise NotImplementedError
