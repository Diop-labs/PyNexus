"""Inventaire des logiciels installes sur les postes (extension C). Signatures FIGEES."""

from centre_numerique.models import Logiciel, Poste
from centre_numerique.storage import Stockage


class InventaireService:
    """Declare les logiciels, les installe sur des postes, et repond aux questions d'inventaire."""

    def __init__(self, stockage: Stockage) -> None:
        """Cree le service sur un stockage."""
        self._stockage = stockage

    def declarer_logiciel(self, nom: str, version: str) -> Logiciel:
        """TODO (C) : enregistre un logiciel.

        Raises:
            DonneesInvalidesError: nom ou version vides.
            DoublonError: ce couple (nom, version) existe deja.
        """
        raise NotImplementedError

    def lister_logiciels(self) -> list[Logiciel]:
        """TODO (C) : tous les logiciels connus."""
        raise NotImplementedError

    def installer(self, poste_id: int, logiciel_id: int) -> None:
        """TODO (C) : marque le logiciel comme installe sur le poste.

        Raises:
            PosteIntrouvableError, LogicielIntrouvableError
        """
        raise NotImplementedError

    def desinstaller(self, poste_id: int, logiciel_id: int) -> None:
        """TODO (C) : retire le logiciel du poste.

        Raises:
            PosteIntrouvableError, LogicielIntrouvableError
        """
        raise NotImplementedError

    def inventaire_du_poste(self, poste_id: int) -> list[Logiciel]:
        """TODO (C) : logiciels installes sur ce poste. Raises: PosteIntrouvableError."""
        raise NotImplementedError

    def postes_avec_logiciel(self, logiciel_id: int) -> list[Poste]:
        """TODO (C) : postes ou ce logiciel est installe. Raises: LogicielIntrouvableError."""
        raise NotImplementedError
