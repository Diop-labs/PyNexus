"""Gestion des postes et des pannes. A ECRIRE PAR C. Signatures FIGEES.

Regle appliquee ici : un poste en panne n'est pas attribuable (le controle d'attribution
lui-meme est dans `SessionService.ouvrir_session`, qui lit le statut du poste).
"""

from centre_numerique.models import Incident, Poste
from centre_numerique.storage import Stockage
from centre_numerique.utils import Horloge, maintenant


class PosteService:
    """Ajoute, recherche et renomme les postes ; declare et resout les pannes."""

    def __init__(self, stockage: Stockage, horloge: Horloge = maintenant) -> None:
        """Cree le service sur un stockage et une horloge (injectable dans les tests)."""
        self._stockage = stockage
        self._horloge = horloge

    def ajouter_poste(self, nom: str) -> Poste:
        """TODO (C) : ajoute un poste en service.

        Raises:
            DonneesInvalidesError: nom vide ou trop long.
            DoublonError: un poste porte deja ce nom.
        """
        raise NotImplementedError

    def lister_postes(self) -> list[Poste]:
        """TODO (C) : tous les postes."""
        raise NotImplementedError

    def rechercher_postes(self, texte: str) -> list[Poste]:
        """TODO (C) : postes dont le nom contient `texte`."""
        raise NotImplementedError

    def renommer_poste(self, poste_id: int, nom: str) -> Poste:
        """TODO (C) : change le nom d'un poste.

        Raises:
            PosteIntrouvableError, DonneesInvalidesError, DoublonError
        """
        raise NotImplementedError

    def declarer_panne(self, poste_id: int, description: str) -> Incident:
        """TODO (C) : cree un incident ouvert et passe le poste en panne.

        Une session deja ouverte sur ce poste n'est pas interrompue ; le poste n'est
        simplement plus attribuable. Si la description est invalide, rien n'est modifie.

        Raises:
            PosteIntrouvableError, DonneesInvalidesError
        """
        raise NotImplementedError

    def resoudre_incident(self, incident_id: int) -> Incident:
        """TODO (C) : resout l'incident ; remet le poste en service s'il n'a plus d'incident ouvert.

        Raises:
            IncidentIntrouvableError, DonneesInvalidesError (incident deja resolu)
        """
        raise NotImplementedError

    def incidents_non_resolus(self) -> list[Incident]:
        """TODO (C) : incidents encore ouverts (pour le rapport du soir de A)."""
        raise NotImplementedError
