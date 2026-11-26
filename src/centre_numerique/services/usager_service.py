"""Gestion des usagers. A ECRIRE PAR C. Signatures FIGEES."""

from centre_numerique.models import Usager
from centre_numerique.storage import Stockage


class UsagerService:
    """Inscrit, recherche et modifie les usagers."""

    def __init__(self, stockage: Stockage) -> None:
        """Cree le service sur un stockage."""
        self._stockage = stockage

    def inscrire(self, nom: str, matricule: str) -> Usager:
        """TODO (C) : inscrit un usager.

        Raises:
            DonneesInvalidesError: nom vide ou matricule mal forme.
            DoublonError: ce matricule est deja utilise.
        """
        raise NotImplementedError

    def lister_usagers(self) -> list[Usager]:
        """TODO (C) : tous les usagers."""
        raise NotImplementedError

    def rechercher_usagers(self, texte: str) -> list[Usager]:
        """TODO (C) : usagers dont le nom ou le matricule contient `texte`."""
        raise NotImplementedError

    def modifier_nom(self, usager_id: int, nom: str) -> Usager:
        """TODO (C) : change le nom d'un usager.

        Raises:
            UsagerIntrouvableError, DonneesInvalidesError
        """
        raise NotImplementedError
