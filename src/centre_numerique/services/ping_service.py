"""Ping des postes (extension B). A ECRIRE PAR B. Signatures FIGEES.

Le ping reel (`ping_systeme`) depend du reseau ; `ping_simule` le remplace pour la demo hors
ligne et pour les tests. Le service recoit le pinger en parametre : on ne teste jamais le reseau.
"""

from collections.abc import Callable

from centre_numerique.models import Poste, ResultatPing
from centre_numerique.storage import Stockage
from centre_numerique.utils import Horloge, maintenant

Pinger = Callable[[str], float | None]
"""Recoit une adresse, renvoie la latence en millisecondes, ou None si le poste est injoignable."""


def ping_systeme(adresse: str) -> float | None:
    """TODO (B) : ping reel (commande `ping` du systeme via `subprocess`, avec un delai maximal).

    Doit marcher sous Windows et Linux, ne jamais lever d'exception sur un poste injoignable
    (renvoyer None) et ne jamais construire la commande par concatenation de texte.
    """
    raise NotImplementedError


def ping_simule(adresse: str) -> float | None:
    """TODO (B) : reponse deterministe pour la demo (ex. une adresse sur cinq est injoignable)."""
    raise NotImplementedError


class PingService:
    """Verifie si les postes repondent, et memorise chaque resultat."""

    def __init__(
        self, stockage: Stockage, pinger: Pinger = ping_simule, horloge: Horloge = maintenant
    ) -> None:
        """Cree le service ; `pinger` vaut le mode simule par defaut."""
        self._stockage = stockage
        self._pinger = pinger
        self._horloge = horloge

    def verifier_poste(self, poste_id: int) -> ResultatPing:
        """TODO (B) : ping le poste, enregistre et renvoie le resultat.

        Raises:
            PosteIntrouvableError
            DonneesInvalidesError: le poste n'a pas d'adresse.
        """
        raise NotImplementedError

    def verifier_tous(self) -> list[ResultatPing]:
        """TODO (B) : ping tous les postes qui ont une adresse (les autres sont ignores)."""
        raise NotImplementedError

    def postes_injoignables(self) -> list[Poste]:
        """TODO (B) : postes dont le DERNIER ping est un echec (jamais verifies : exclus)."""
        raise NotImplementedError
