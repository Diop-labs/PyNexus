"""Inventaire des logiciels installes sur les postes (extension C). Signatures FIGEES."""

from centre_numerique.models import Logiciel, Poste
from centre_numerique.storage import Stockage


class InventaireService:
    """Declare les logiciels, les installe sur des postes, et repond aux questions d'inventaire."""

    def __init__(self, stockage: Stockage) -> None:
        """Cree le service sur un stockage."""
        self._stockage = stockage

    def declarer_logiciel(self, nom: str, version: str) -> Logiciel:
        """Enregistre un logiciel.

        Raises:
            DonneesInvalidesError: nom ou version vides.
            DoublonError: ce couple (nom, version) existe deja.
        """
        return self._stockage.ajouter_logiciel(Logiciel(nom=nom, version=version))

    def lister_logiciels(self) -> list[Logiciel]:
        """Tous les logiciels connus."""
        return self._stockage.lister_logiciels()

    def installer(self, poste_id: int, logiciel_id: int) -> None:
        """Marque le logiciel comme installe sur le poste.

        Raises:
            PosteIntrouvableError, LogicielIntrouvableError
        """
        self._stockage.installer_logiciel(poste_id, logiciel_id)

    def desinstaller(self, poste_id: int, logiciel_id: int) -> None:
        """Retire le logiciel du poste.

        Raises:
            PosteIntrouvableError, LogicielIntrouvableError
        """
        self._stockage.desinstaller_logiciel(poste_id, logiciel_id)

    def inventaire_du_poste(self, poste_id: int) -> list[Logiciel]:
        """Logiciels installes sur ce poste. Raises: PosteIntrouvableError."""
        return self._stockage.logiciels_du_poste(poste_id)

    def postes_avec_logiciel(self, logiciel_id: int) -> list[Poste]:
        """Postes ou ce logiciel est installe. Raises: LogicielIntrouvableError."""
        return self._stockage.postes_ayant_logiciel(logiciel_id)
