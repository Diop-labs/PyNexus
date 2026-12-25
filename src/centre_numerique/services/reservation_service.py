"""Reservation d'un poste (extension A). Proprietaire : A."""

from datetime import datetime

from centre_numerique.config import DUREE_MAX_SESSION
from centre_numerique.exceptions import (
    CreneauIndisponibleError,
    DonneesInvalidesError,
    PosteEnPanneError,
)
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
        """Reserve le poste de `debut` a `fin`.

        Raises:
            PosteIntrouvableError, UsagerIntrouvableError
            PosteEnPanneError: le poste est declare en panne.
            DonneesInvalidesError: fin <= debut, ou creneau dans le passe.
            CreneauIndisponibleError: le creneau chevauche une autre reservation du poste, ou
                une session ouverte sur ce poste qui n'est pas encore terminee a `debut`.
        """
        poste = self._stockage.obtenir_poste(poste_id)
        self._stockage.obtenir_usager(usager_id)
        reservation = Reservation(poste_id=poste_id, usager_id=usager_id, debut=debut, fin=fin)
        if poste.est_en_panne:
            raise PosteEnPanneError(f"Le poste {poste.nom} est en panne.")
        if debut < self._horloge():
            raise DonneesInvalidesError("Impossible de reserver un creneau dans le passe.")
        if self._stockage.reservations_chevauchant(poste_id, debut, fin):
            raise CreneauIndisponibleError("Ce poste est deja reserve sur ce creneau.")
        ouverte = self._stockage.session_ouverte_du_poste(poste_id)
        if ouverte is not None and debut < ouverte.debut + DUREE_MAX_SESSION:
            raise CreneauIndisponibleError("Le poste est encore en cours d'utilisation.")
        return self._stockage.ajouter_reservation(reservation)

    def annuler(self, reservation_id: int) -> None:
        """Annule la reservation. Raises: ReservationIntrouvableError."""
        self._stockage.supprimer_reservation(reservation_id)

    def reservations_du_poste(self, poste_id: int) -> list[Reservation]:
        """Reservations de ce poste, triees par debut. Raises: PosteIntrouvableError."""
        self._stockage.obtenir_poste(poste_id)
        return self._stockage.lister_reservations(poste_id)
