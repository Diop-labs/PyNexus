"""Gestion des postes et des pannes. A ECRIRE PAR C. Signatures FIGEES.

Regle appliquee ici : un poste en panne n'est pas attribuable (le controle d'attribution
lui-meme est dans `SessionService.ouvrir_session`, qui lit le statut du poste).
"""

import re
from dataclasses import replace

from centre_numerique.exceptions import DonneesInvalidesError
from centre_numerique.models import Incident, Poste
from centre_numerique.storage import Stockage
from centre_numerique.utils import Horloge, maintenant

_ADRESSE_VALIDE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,252}")


def valider_adresse(adresse: str | None) -> str | None:
    """Nettoie une adresse de poste (IP ou nom d'hote) ; None si vide.

    Raises:
        DonneesInvalidesError: espace, caractere interdit ou tiret initial.
    """
    propre = adresse.strip() if adresse else None
    if propre and _ADRESSE_VALIDE.fullmatch(propre) is None:
        raise DonneesInvalidesError(
            "Adresse invalide : lettres, chiffres, '.', ':', '_' et '-' (pas au debut)."
        )
    return propre or None


class PosteService:
    """Ajoute, recherche et renomme les postes ; declare et resout les pannes."""

    def __init__(self, stockage: Stockage, horloge: Horloge = maintenant) -> None:
        """Cree le service sur un stockage et une horloge (injectable dans les tests)."""
        self._stockage = stockage
        self._horloge = horloge

    def ajouter_poste(self, nom: str) -> Poste:
        """Ajoute un poste en service.

        Raises:
            DonneesInvalidesError: nom vide ou trop long.
            DoublonError: un poste porte deja ce nom.
        """
        return self._stockage.ajouter_poste(Poste(nom=nom))

    def lister_postes(self) -> list[Poste]:
        """Tous les postes."""
        return self._stockage.lister_postes()

    def rechercher_postes(self, texte: str) -> list[Poste]:
        """Postes dont le nom contient `texte`."""
        return self._stockage.rechercher_postes(texte)

    def renommer_poste(self, poste_id: int, nom: str) -> Poste:
        """Change le nom d'un poste.

        Raises:
            PosteIntrouvableError, DonneesInvalidesError, DoublonError
        """
        poste = replace(self._stockage.obtenir_poste(poste_id), nom=nom)
        self._stockage.mettre_a_jour_poste(poste)
        return poste

    def definir_adresse(self, poste_id: int, adresse: str | None) -> Poste:
        """Donne au poste une adresse (IP ou nom d'hote) pour le ping ; None ou vide l'efface.

        Raises:
            PosteIntrouvableError
            DonneesInvalidesError: adresse avec espace, caractere interdit ou tiret initial.
        """
        poste = replace(self._stockage.obtenir_poste(poste_id), adresse=valider_adresse(adresse))
        self._stockage.mettre_a_jour_poste(poste)
        return poste

    def declarer_panne(self, poste_id: int, description: str) -> Incident:
        """Cree un incident ouvert et passe le poste en panne.

        Une session deja ouverte sur ce poste n'est pas interrompue ; le poste n'est
        simplement plus attribuable. Si la description est invalide, rien n'est modifie.

        Raises:
            PosteIntrouvableError, DonneesInvalidesError
        """
        poste = self._stockage.obtenir_poste(poste_id)
        incident = Incident(poste_id=poste_id, description=description, signale_le=self._horloge())
        poste.declarer_en_panne()
        self._stockage.mettre_a_jour_poste(poste)
        return self._stockage.ajouter_incident(incident)

    def resoudre_incident(self, incident_id: int) -> Incident:
        """Resout l'incident ; remet le poste en service s'il n'a plus d'incident ouvert.

        Raises:
            IncidentIntrouvableError, DonneesInvalidesError (incident deja resolu)
        """
        incident = self._stockage.obtenir_incident(incident_id)
        incident.resoudre(self._horloge())
        self._stockage.mettre_a_jour_incident(incident)
        if not self._stockage.lister_incidents(
            non_resolus_seulement=True, poste_id=incident.poste_id
        ):
            poste = self._stockage.obtenir_poste(incident.poste_id)
            poste.remettre_en_service()
            self._stockage.mettre_a_jour_poste(poste)
        return incident

    def incidents_non_resolus(self) -> list[Incident]:
        """Incidents encore ouverts (pour le rapport du soir de A)."""
        return self._stockage.lister_incidents(non_resolus_seulement=True)
