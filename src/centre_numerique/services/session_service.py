"""Regles de gestion des sessions. A ECRIRE PAR A. Signatures FIGEES.

Decisions du groupe :
- la duree maximale est portee par `Session` (le modele refuse > 2 h) ;
- cloturer une session "maintenant" PLAFONNE la fin a debut + 2 h au lieu de lever une erreur,
  sinon l'usager ne pourrait plus fermer sa session oubliee ;
- le quota hebdomadaire compte la part des sessions comprise entre lundi 00:00 et lundi suivant,
  sessions ouvertes comprises (voir `Stockage.sessions_chevauchant`).
"""

from datetime import timedelta

from centre_numerique.models import Session
from centre_numerique.storage import Stockage
from centre_numerique.utils import Horloge, maintenant


class SessionService:
    """Ouvre, cloture et controle les sessions selon les regles du cahier des charges."""

    def __init__(self, stockage: Stockage, horloge: Horloge = maintenant) -> None:
        """Cree le service sur un stockage et une horloge (injectable dans les tests)."""
        self._stockage = stockage
        self._horloge = horloge

    def ouvrir_session(self, poste_id: int, usager_id: int) -> Session:
        """TODO (A) : ouvre une session maintenant. Controles dans cet ordre.

        Raises:
            PosteIntrouvableError, UsagerIntrouvableError
            PosteEnPanneError: le poste est declare en panne.
            PosteOccupeError: le poste a deja une session ouverte.
            UsagerDejaConnecteError: l'usager a deja une session ouverte.
            QuotaDepasseError: le temps de la semaine atteint deja QUOTA_HEBDO.
        """
        raise NotImplementedError

    def cloturer_session(self, session_id: int) -> Session:
        """TODO (A) : cloture la session maintenant ; fin plafonnee a debut + DUREE_MAX_SESSION.

        Raises:
            SessionIntrouvableError, SessionDejaClotureeError
        """
        raise NotImplementedError

    def cloturer_sessions_oubliees(self) -> list[Session]:
        """TODO (A) : cloture toutes les sessions encore ouvertes (tache du soir).

        Renvoie les sessions cloturees.
        """
        raise NotImplementedError

    def temps_utilise_cette_semaine(self, usager_id: int) -> timedelta:
        """TODO (A) : temps cumule de l'usager depuis lundi 00:00, sessions ouvertes comprises.

        Une session qui chevauche lundi 00:00 ne compte que pour sa part dans la semaine.
        """
        raise NotImplementedError

    def sessions_ouvertes(self) -> list[Session]:
        """Sessions actuellement ouvertes."""
        return self._stockage.sessions_ouvertes()
