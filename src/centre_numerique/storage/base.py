"""Interface de stockage : LE CONTRAT entre services et bases. CONTRAT FIGE (proprietaire : B).

Regles communes a toutes les implementations :
- `ajouter_*` attribue un `id` et renvoie une copie de l'objet avec cet id ;
- `obtenir_*` leve l'exception `*IntrouvableError` correspondante si l'id n'existe pas ;
- `mettre_a_jour_*` exige un objet deja stocke (id renseigne), sinon `*IntrouvableError` ;
- un nom de poste, un matricule d'usager et un couple (nom, version) de logiciel sont uniques :
  sinon `DoublonError` ;
- les objets rendus sont des copies : les modifier ne change rien tant qu'on ne rappelle pas
  `mettre_a_jour_*` ;
- une panne de la base est signalee par `StockageError`, jamais par une erreur du pilote.

Ajouter ou modifier une methode : issue + accord des trois membres.
"""

from abc import ABC, abstractmethod
from datetime import datetime

from centre_numerique.models import (
    Incident,
    Logiciel,
    Poste,
    Reservation,
    ResultatPing,
    Session,
    Usager,
)


class Stockage(ABC):
    """Persistance des postes, usagers, sessions, incidents et des donnees des extensions."""

    # --- Postes ---------------------------------------------------------------------------

    @abstractmethod
    def ajouter_poste(self, poste: Poste) -> Poste:
        """Enregistre le poste et renvoie sa copie avec un id.

        Raises:
            DoublonError: un poste porte deja ce nom (comparaison sans casse).
        """

    @abstractmethod
    def obtenir_poste(self, poste_id: int) -> Poste:
        """Renvoie le poste, ou leve `PosteIntrouvableError`."""

    @abstractmethod
    def lister_postes(self) -> list[Poste]:
        """Tous les postes, tries par id."""

    @abstractmethod
    def rechercher_postes(self, texte: str) -> list[Poste]:
        """Postes dont le nom contient `texte` (sans casse), tries par id. Texte vide : tous."""

    @abstractmethod
    def mettre_a_jour_poste(self, poste: Poste) -> None:
        """Enregistre les modifications du poste.

        Raises:
            PosteIntrouvableError: le poste n'est pas stocke.
            DoublonError: un autre poste porte deja ce nom.
        """

    # --- Usagers --------------------------------------------------------------------------

    @abstractmethod
    def ajouter_usager(self, usager: Usager) -> Usager:
        """Enregistre l'usager et renvoie sa copie avec un id.

        Raises:
            DoublonError: un usager porte deja ce matricule.
        """

    @abstractmethod
    def obtenir_usager(self, usager_id: int) -> Usager:
        """Renvoie l'usager, ou leve `UsagerIntrouvableError`."""

    @abstractmethod
    def lister_usagers(self) -> list[Usager]:
        """Tous les usagers, tries par id."""

    @abstractmethod
    def rechercher_usagers(self, texte: str) -> list[Usager]:
        """Usagers dont le nom ou le matricule contient `texte` (sans casse), tries par id.

        Un texte vide renvoie tous les usagers.
        """

    @abstractmethod
    def mettre_a_jour_usager(self, usager: Usager) -> None:
        """Enregistre les modifications de l'usager.

        Raises:
            UsagerIntrouvableError: l'usager n'est pas stocke.
            DoublonError: un autre usager porte deja ce matricule.
        """

    # --- Sessions -------------------------------------------------------------------------

    @abstractmethod
    def ajouter_session(self, session: Session) -> Session:
        """Enregistre la session et renvoie sa copie avec un id."""

    @abstractmethod
    def obtenir_session(self, session_id: int) -> Session:
        """Renvoie la session, ou leve `SessionIntrouvableError`."""

    @abstractmethod
    def mettre_a_jour_session(self, session: Session) -> None:
        """Enregistre les modifications de la session, ou leve `SessionIntrouvableError`."""

    @abstractmethod
    def lister_sessions(self) -> list[Session]:
        """Toutes les sessions, triees par debut."""

    @abstractmethod
    def sessions_ouvertes(self) -> list[Session]:
        """Sessions sans fin, triees par debut."""

    @abstractmethod
    def session_ouverte_du_poste(self, poste_id: int) -> Session | None:
        """La session ouverte de ce poste, ou None."""

    @abstractmethod
    def session_ouverte_de_usager(self, usager_id: int) -> Session | None:
        """La session ouverte de cet usager, ou None."""

    @abstractmethod
    def sessions_debutees_entre(
        self, debut: datetime, fin: datetime, usager_id: int | None = None
    ) -> list[Session]:
        """Sessions dont le debut est dans [debut, fin[, triees par debut."""

    @abstractmethod
    def sessions_chevauchant(
        self, debut: datetime, fin: datetime, usager_id: int | None = None
    ) -> list[Session]:
        """Sessions qui ont dure pendant une partie de [debut, fin[, triees par debut.

        Une session ouverte n'a pas de fin : elle chevauche si elle a commence avant `fin`.
        Sert au calcul du quota hebdomadaire (une session peut commencer avant lundi 00:00).
        """

    # --- Incidents ------------------------------------------------------------------------

    @abstractmethod
    def ajouter_incident(self, incident: Incident) -> Incident:
        """Enregistre l'incident et renvoie sa copie avec un id."""

    @abstractmethod
    def obtenir_incident(self, incident_id: int) -> Incident:
        """Renvoie l'incident, ou leve `IncidentIntrouvableError`."""

    @abstractmethod
    def mettre_a_jour_incident(self, incident: Incident) -> None:
        """Enregistre les modifications de l'incident, ou leve `IncidentIntrouvableError`."""

    @abstractmethod
    def lister_incidents(
        self, non_resolus_seulement: bool = False, poste_id: int | None = None
    ) -> list[Incident]:
        """Incidents tries par id, eventuellement limites aux non resolus et/ou a un poste."""

    # --- Reservations (extension A) -------------------------------------------------------

    @abstractmethod
    def ajouter_reservation(self, reservation: Reservation) -> Reservation:
        """Enregistre la reservation et renvoie sa copie avec un id."""

    @abstractmethod
    def obtenir_reservation(self, reservation_id: int) -> Reservation:
        """Renvoie la reservation, ou leve `ReservationIntrouvableError`."""

    @abstractmethod
    def supprimer_reservation(self, reservation_id: int) -> None:
        """Supprime la reservation, ou leve `ReservationIntrouvableError`."""

    @abstractmethod
    def lister_reservations(self, poste_id: int | None = None) -> list[Reservation]:
        """Reservations triees par debut, eventuellement limitees a un poste."""

    @abstractmethod
    def reservations_chevauchant(
        self, poste_id: int, debut: datetime, fin: datetime
    ) -> list[Reservation]:
        """Reservations de ce poste dont le creneau chevauche [debut, fin[ (bornes exclues)."""

    # --- Pings (extension B) --------------------------------------------------------------

    @abstractmethod
    def enregistrer_ping(self, resultat: ResultatPing) -> ResultatPing:
        """Enregistre le resultat d'un ping et renvoie sa copie avec un id."""

    @abstractmethod
    def dernier_ping(self, poste_id: int) -> ResultatPing | None:
        """Le ping le plus recent de ce poste, ou None s'il n'a jamais ete verifie."""

    @abstractmethod
    def lister_pings(self, poste_id: int | None = None) -> list[ResultatPing]:
        """Pings tries par instant, eventuellement limites a un poste."""

    # --- Inventaire des logiciels (extension C) -------------------------------------------

    @abstractmethod
    def ajouter_logiciel(self, logiciel: Logiciel) -> Logiciel:
        """Enregistre le logiciel et renvoie sa copie avec un id.

        Raises:
            DoublonError: ce couple (nom, version) existe deja (nom compare sans casse).
        """

    @abstractmethod
    def obtenir_logiciel(self, logiciel_id: int) -> Logiciel:
        """Renvoie le logiciel, ou leve `LogicielIntrouvableError`."""

    @abstractmethod
    def lister_logiciels(self) -> list[Logiciel]:
        """Tous les logiciels, tries par id."""

    @abstractmethod
    def installer_logiciel(self, poste_id: int, logiciel_id: int) -> None:
        """Declare le logiciel installe sur le poste. Sans effet s'il l'est deja.

        Raises:
            PosteIntrouvableError, LogicielIntrouvableError
        """

    @abstractmethod
    def desinstaller_logiciel(self, poste_id: int, logiciel_id: int) -> None:
        """Retire le logiciel du poste. Sans effet s'il n'y etait pas.

        Raises:
            PosteIntrouvableError, LogicielIntrouvableError
        """

    @abstractmethod
    def logiciels_du_poste(self, poste_id: int) -> list[Logiciel]:
        """Logiciels installes sur ce poste, tries par id. Leve `PosteIntrouvableError`."""

    @abstractmethod
    def postes_ayant_logiciel(self, logiciel_id: int) -> list[Poste]:
        """Postes ou ce logiciel est installe, tries par id. Leve `LogicielIntrouvableError`."""
