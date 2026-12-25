"""Gestion des usagers. A ECRIRE PAR C. Signatures FIGEES."""

from dataclasses import replace

from centre_numerique.models import Usager
from centre_numerique.storage import Stockage


class UsagerService:
    """Inscrit, recherche et modifie les usagers."""

    def __init__(self, stockage: Stockage) -> None:
        """Cree le service sur un stockage."""
        self._stockage = stockage

    def inscrire(self, nom: str, matricule: str) -> Usager:
        """Inscrit un usager.

        Raises:
            DonneesInvalidesError: nom vide ou matricule mal forme.
            DoublonError: ce matricule est deja utilise.
        """
        return self._stockage.ajouter_usager(Usager(nom=nom, matricule=matricule))

    def lister_usagers(self) -> list[Usager]:
        """Tous les usagers."""
        return self._stockage.lister_usagers()

    def rechercher_usagers(self, texte: str) -> list[Usager]:
        """Usagers dont le nom ou le matricule contient `texte`."""
        return self._stockage.rechercher_usagers(texte)

    def modifier_nom(self, usager_id: int, nom: str) -> Usager:
        """Change le nom d'un usager.

        Raises:
            UsagerIntrouvableError, DonneesInvalidesError
        """
        usager = replace(self._stockage.obtenir_usager(usager_id), nom=nom)
        self._stockage.mettre_a_jour_usager(usager)
        return usager
