"""Regles de gestion des sessions. Proprietaire : A.

Decisions du groupe :
- la duree maximale est portee par `Session` (le modele refuse > 2 h) ;
- cloturer une session "maintenant" PLAFONNE la fin a debut + 2 h au lieu de lever une erreur,
  sinon l'usager ne pourrait plus fermer sa session oubliee ;
- le quota hebdomadaire compte la part des sessions comprise entre lundi 00:00 et lundi suivant,
  sessions ouvertes comprises (voir `Stockage.sessions_chevauchant`).
"""

from datetime import timedelta

from centre_numerique.config import DUREE_MAX_SESSION, QUOTA_HEBDO
from centre_numerique.exceptions import (
    PosteEnPanneError,
    PosteOccupeError,
    QuotaDepasseError,
    SessionDejaClotureeError,
    UsagerDejaConnecteError,
)
from centre_numerique.models import Session
from centre_numerique.storage import Stockage
from centre_numerique.utils import Horloge, debut_de_semaine, maintenant


class SessionService:
    """Ouvre, cloture et controle les sessions selon les regles du cahier des charges."""

    def __init__(self, stockage: Stockage, horloge: Horloge = maintenant) -> None:
        """Cree le service sur un stockage et une horloge (injectable dans les tests)."""
        self._stockage = stockage
        self._horloge = horloge

    def ouvrir_session(self, poste_id: int, usager_id: int) -> Session:
        """Ouvre une session maintenant. Controles dans cet ordre.

        Raises:
            PosteIntrouvableError, UsagerIntrouvableError
            PosteEnPanneError: le poste est declare en panne.
            PosteOccupeError: le poste a deja une session ouverte.
            UsagerDejaConnecteError: l'usager a deja une session ouverte.
            QuotaDepasseError: le temps de la semaine atteint deja QUOTA_HEBDO.
        """
        poste = self._stockage.obtenir_poste(poste_id)
        self._stockage.obtenir_usager(usager_id)
        if poste.est_en_panne:
            raise PosteEnPanneError(f"Le poste {poste.nom} est en panne.")
        if self._stockage.session_ouverte_du_poste(poste_id) is not None:
            raise PosteOccupeError(f"Le poste {poste.nom} est deja occupe.")
        if self._stockage.session_ouverte_de_usager(usager_id) is not None:
            raise UsagerDejaConnecteError("Cet usager a deja une session ouverte.")
        if self.temps_utilise_cette_semaine(usager_id) >= QUOTA_HEBDO:
            raise QuotaDepasseError("Le quota hebdomadaire de 10 heures est atteint.")
        session = Session(poste_id=poste_id, usager_id=usager_id, debut=self._horloge())
        return self._stockage.ajouter_session(session)

    def cloturer_session(self, session_id: int) -> Session:
        """Cloture la session maintenant ; fin plafonnee a debut + DUREE_MAX_SESSION.

        Raises:
            SessionIntrouvableError, SessionDejaClotureeError
        """
        session = self._stockage.obtenir_session(session_id)
        if not session.est_ouverte:
            raise SessionDejaClotureeError("Cette session est deja terminee.")
        session.cloturer(min(self._horloge(), session.debut + DUREE_MAX_SESSION))
        self._stockage.mettre_a_jour_session(session)
        return session

    def cloturer_sessions_oubliees(self) -> list[Session]:
        """Cloture toutes les sessions encore ouvertes (tache du soir).

        Renvoie les sessions cloturees.
        """
        cloturees: list[Session] = []
        for ouverte in self._stockage.sessions_ouvertes():
            if ouverte.id is not None:
                cloturees.append(self.cloturer_session(ouverte.id))
        return cloturees

    def temps_utilise_cette_semaine(self, usager_id: int) -> timedelta:
        """Temps cumule de l'usager depuis lundi 00:00, sessions ouvertes comprises.

        Une session qui chevauche lundi 00:00 ne compte que pour sa part dans la semaine.
        """
        maintenant_ = self._horloge()
        lundi = debut_de_semaine(maintenant_)
        lundi_suivant = lundi + timedelta(days=7)
        total = timedelta(0)
        for session in self._stockage.sessions_chevauchant(lundi, lundi_suivant, usager_id):
            fin = session.fin if session.fin is not None else maintenant_
            part = min(fin, lundi_suivant) - max(session.debut, lundi)
            total += max(part, timedelta(0))
        return total

    def sessions_ouvertes(self) -> list[Session]:
        """Sessions actuellement ouvertes."""
        return self._stockage.sessions_ouvertes()
