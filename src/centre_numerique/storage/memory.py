"""Stockage en memoire. FOURNI TEL QUEL (hors budget de lignes) pour que chacun teste sans attendre.

Sert de double de test et de base de demonstration : A, B et C peuvent coder et tester leurs
parties des le premier jour, sans attendre SQLite. Il mime une vraie base : les objets sont
copies a l'entree et a la sortie. B s'en sert aussi de reference pour ses tests de contrat.
"""

from dataclasses import replace
from datetime import datetime
from itertools import count

from centre_numerique.exceptions import (
    DoublonError,
    IncidentIntrouvableError,
    LogicielIntrouvableError,
    PosteIntrouvableError,
    ReservationIntrouvableError,
    SessionIntrouvableError,
    UsagerIntrouvableError,
)
from centre_numerique.models import (
    Incident,
    Logiciel,
    Poste,
    Reservation,
    ResultatPing,
    Session,
    Usager,
)
from centre_numerique.storage.base import Stockage


class StockageMemoire(Stockage):
    """Implementation de `Stockage` basee sur des dictionnaires."""

    def __init__(self) -> None:
        """Cree un stockage vide."""
        self._postes: dict[int, Poste] = {}
        self._usagers: dict[int, Usager] = {}
        self._sessions: dict[int, Session] = {}
        self._incidents: dict[int, Incident] = {}
        self._reservations: dict[int, Reservation] = {}
        self._pings: dict[int, ResultatPing] = {}
        self._logiciels: dict[int, Logiciel] = {}
        self._installations: set[tuple[int, int]] = set()  # (poste_id, logiciel_id)
        self._ids_postes = count(1)
        self._ids_usagers = count(1)
        self._ids_sessions = count(1)
        self._ids_incidents = count(1)
        self._ids_reservations = count(1)
        self._ids_pings = count(1)
        self._ids_logiciels = count(1)

    # --- Postes ---------------------------------------------------------------------------

    def _verifier_nom_libre(self, poste: Poste) -> None:
        """Leve `DoublonError` si un autre poste porte deja ce nom."""
        nom = poste.nom.casefold()
        if any(p.nom.casefold() == nom and p.id != poste.id for p in self._postes.values()):
            raise DoublonError(f"Un poste s'appelle deja {poste.nom!r}.")

    def ajouter_poste(self, poste: Poste) -> Poste:
        """Voir `Stockage.ajouter_poste`."""
        self._verifier_nom_libre(replace(poste, id=None))
        nouvel_id = next(self._ids_postes)
        self._postes[nouvel_id] = replace(poste, id=nouvel_id)
        return replace(poste, id=nouvel_id)

    def obtenir_poste(self, poste_id: int) -> Poste:
        """Voir `Stockage.obtenir_poste`."""
        try:
            return replace(self._postes[poste_id])
        except KeyError:
            raise PosteIntrouvableError(f"Poste {poste_id} introuvable.") from None

    def lister_postes(self) -> list[Poste]:
        """Voir `Stockage.lister_postes`."""
        return [replace(p) for _, p in sorted(self._postes.items())]

    def rechercher_postes(self, texte: str) -> list[Poste]:
        """Voir `Stockage.rechercher_postes`."""
        motif = texte.strip().casefold()
        return [p for p in self.lister_postes() if motif in p.nom.casefold()]

    def mettre_a_jour_poste(self, poste: Poste) -> None:
        """Voir `Stockage.mettre_a_jour_poste`."""
        if poste.id is None or poste.id not in self._postes:
            raise PosteIntrouvableError(f"Poste {poste.id} introuvable.")
        self._verifier_nom_libre(poste)
        self._postes[poste.id] = replace(poste)

    # --- Usagers --------------------------------------------------------------------------

    def _verifier_matricule_libre(self, usager: Usager) -> None:
        """Leve `DoublonError` si un autre usager porte deja ce matricule."""
        if any(
            u.matricule == usager.matricule and u.id != usager.id for u in self._usagers.values()
        ):
            raise DoublonError(f"Le matricule {usager.matricule!r} est deja utilise.")

    def ajouter_usager(self, usager: Usager) -> Usager:
        """Voir `Stockage.ajouter_usager`."""
        self._verifier_matricule_libre(replace(usager, id=None))
        nouvel_id = next(self._ids_usagers)
        self._usagers[nouvel_id] = replace(usager, id=nouvel_id)
        return replace(usager, id=nouvel_id)

    def obtenir_usager(self, usager_id: int) -> Usager:
        """Voir `Stockage.obtenir_usager`."""
        try:
            return replace(self._usagers[usager_id])
        except KeyError:
            raise UsagerIntrouvableError(f"Usager {usager_id} introuvable.") from None

    def lister_usagers(self) -> list[Usager]:
        """Voir `Stockage.lister_usagers`."""
        return [replace(u) for _, u in sorted(self._usagers.items())]

    def rechercher_usagers(self, texte: str) -> list[Usager]:
        """Voir `Stockage.rechercher_usagers`."""
        motif = texte.strip().casefold()
        return [
            u
            for u in self.lister_usagers()
            if motif in u.nom.casefold() or motif in u.matricule.casefold()
        ]

    def mettre_a_jour_usager(self, usager: Usager) -> None:
        """Voir `Stockage.mettre_a_jour_usager`."""
        if usager.id is None or usager.id not in self._usagers:
            raise UsagerIntrouvableError(f"Usager {usager.id} introuvable.")
        self._verifier_matricule_libre(usager)
        self._usagers[usager.id] = replace(usager)

    # --- Sessions -------------------------------------------------------------------------

    def ajouter_session(self, session: Session) -> Session:
        """Voir `Stockage.ajouter_session`."""
        nouvel_id = next(self._ids_sessions)
        self._sessions[nouvel_id] = replace(session, id=nouvel_id)
        return replace(session, id=nouvel_id)

    def obtenir_session(self, session_id: int) -> Session:
        """Voir `Stockage.obtenir_session`."""
        try:
            return replace(self._sessions[session_id])
        except KeyError:
            raise SessionIntrouvableError(f"Session {session_id} introuvable.") from None

    def mettre_a_jour_session(self, session: Session) -> None:
        """Voir `Stockage.mettre_a_jour_session`."""
        if session.id is None or session.id not in self._sessions:
            raise SessionIntrouvableError(f"Session {session.id} introuvable.")
        self._sessions[session.id] = replace(session)

    def lister_sessions(self) -> list[Session]:
        """Voir `Stockage.lister_sessions`."""
        return sorted((replace(s) for s in self._sessions.values()), key=lambda s: s.debut)

    def sessions_ouvertes(self) -> list[Session]:
        """Voir `Stockage.sessions_ouvertes`."""
        return [s for s in self.lister_sessions() if s.est_ouverte]

    def session_ouverte_du_poste(self, poste_id: int) -> Session | None:
        """Voir `Stockage.session_ouverte_du_poste`."""
        return next((s for s in self.sessions_ouvertes() if s.poste_id == poste_id), None)

    def session_ouverte_de_usager(self, usager_id: int) -> Session | None:
        """Voir `Stockage.session_ouverte_de_usager`."""
        return next((s for s in self.sessions_ouvertes() if s.usager_id == usager_id), None)

    def sessions_debutees_entre(
        self, debut: datetime, fin: datetime, usager_id: int | None = None
    ) -> list[Session]:
        """Voir `Stockage.sessions_debutees_entre`."""
        return [
            s
            for s in self.lister_sessions()
            if debut <= s.debut < fin and (usager_id is None or s.usager_id == usager_id)
        ]

    def sessions_chevauchant(
        self, debut: datetime, fin: datetime, usager_id: int | None = None
    ) -> list[Session]:
        """Voir `Stockage.sessions_chevauchant`."""
        return [
            s
            for s in self.lister_sessions()
            if s.debut < fin
            and (s.fin is None or s.fin > debut)
            and (usager_id is None or s.usager_id == usager_id)
        ]

    # --- Incidents ------------------------------------------------------------------------

    def ajouter_incident(self, incident: Incident) -> Incident:
        """Voir `Stockage.ajouter_incident`."""
        nouvel_id = next(self._ids_incidents)
        self._incidents[nouvel_id] = replace(incident, id=nouvel_id)
        return replace(incident, id=nouvel_id)

    def obtenir_incident(self, incident_id: int) -> Incident:
        """Voir `Stockage.obtenir_incident`."""
        try:
            return replace(self._incidents[incident_id])
        except KeyError:
            raise IncidentIntrouvableError(f"Incident {incident_id} introuvable.") from None

    def mettre_a_jour_incident(self, incident: Incident) -> None:
        """Voir `Stockage.mettre_a_jour_incident`."""
        if incident.id is None or incident.id not in self._incidents:
            raise IncidentIntrouvableError(f"Incident {incident.id} introuvable.")
        self._incidents[incident.id] = replace(incident)

    def lister_incidents(
        self, non_resolus_seulement: bool = False, poste_id: int | None = None
    ) -> list[Incident]:
        """Voir `Stockage.lister_incidents`."""
        tous = [replace(i) for _, i in sorted(self._incidents.items())]
        return [
            i
            for i in tous
            if not (non_resolus_seulement and i.est_resolu)
            and (poste_id is None or i.poste_id == poste_id)
        ]

    # --- Reservations (extension A) -------------------------------------------------------

    def ajouter_reservation(self, reservation: Reservation) -> Reservation:
        """Voir `Stockage.ajouter_reservation`."""
        nouvel_id = next(self._ids_reservations)
        self._reservations[nouvel_id] = replace(reservation, id=nouvel_id)
        return replace(reservation, id=nouvel_id)

    def obtenir_reservation(self, reservation_id: int) -> Reservation:
        """Voir `Stockage.obtenir_reservation`."""
        try:
            return replace(self._reservations[reservation_id])
        except KeyError:
            raise ReservationIntrouvableError(
                f"Reservation {reservation_id} introuvable."
            ) from None

    def supprimer_reservation(self, reservation_id: int) -> None:
        """Voir `Stockage.supprimer_reservation`."""
        if reservation_id not in self._reservations:
            raise ReservationIntrouvableError(f"Reservation {reservation_id} introuvable.")
        del self._reservations[reservation_id]

    def lister_reservations(self, poste_id: int | None = None) -> list[Reservation]:
        """Voir `Stockage.lister_reservations`."""
        retenues = (
            replace(r)
            for r in self._reservations.values()
            if poste_id is None or r.poste_id == poste_id
        )
        return sorted(retenues, key=lambda r: r.debut)

    def reservations_chevauchant(
        self, poste_id: int, debut: datetime, fin: datetime
    ) -> list[Reservation]:
        """Voir `Stockage.reservations_chevauchant`."""
        return [r for r in self.lister_reservations(poste_id) if r.debut < fin and r.fin > debut]

    # --- Pings (extension B) --------------------------------------------------------------

    def enregistrer_ping(self, resultat: ResultatPing) -> ResultatPing:
        """Voir `Stockage.enregistrer_ping`."""
        nouvel_id = next(self._ids_pings)
        self._pings[nouvel_id] = replace(resultat, id=nouvel_id)
        return replace(resultat, id=nouvel_id)

    def dernier_ping(self, poste_id: int) -> ResultatPing | None:
        """Voir `Stockage.dernier_ping`."""
        pings = self.lister_pings(poste_id)
        return pings[-1] if pings else None

    def lister_pings(self, poste_id: int | None = None) -> list[ResultatPing]:
        """Voir `Stockage.lister_pings`."""
        retenus = (
            replace(p) for p in self._pings.values() if poste_id is None or p.poste_id == poste_id
        )
        return sorted(retenus, key=lambda p: (p.instant, p.id or 0))

    # --- Inventaire des logiciels (extension C) -------------------------------------------

    def ajouter_logiciel(self, logiciel: Logiciel) -> Logiciel:
        """Voir `Stockage.ajouter_logiciel`."""
        cle = (logiciel.nom.casefold(), logiciel.version)
        if any((x.nom.casefold(), x.version) == cle for x in self._logiciels.values()):
            raise DoublonError(f"{logiciel.nom} {logiciel.version} existe deja.")
        nouvel_id = next(self._ids_logiciels)
        self._logiciels[nouvel_id] = replace(logiciel, id=nouvel_id)
        return replace(logiciel, id=nouvel_id)

    def obtenir_logiciel(self, logiciel_id: int) -> Logiciel:
        """Voir `Stockage.obtenir_logiciel`."""
        try:
            return replace(self._logiciels[logiciel_id])
        except KeyError:
            raise LogicielIntrouvableError(f"Logiciel {logiciel_id} introuvable.") from None

    def lister_logiciels(self) -> list[Logiciel]:
        """Voir `Stockage.lister_logiciels`."""
        return [replace(x) for _, x in sorted(self._logiciels.items())]

    def installer_logiciel(self, poste_id: int, logiciel_id: int) -> None:
        """Voir `Stockage.installer_logiciel`."""
        self.obtenir_poste(poste_id)
        self.obtenir_logiciel(logiciel_id)
        self._installations.add((poste_id, logiciel_id))

    def desinstaller_logiciel(self, poste_id: int, logiciel_id: int) -> None:
        """Voir `Stockage.desinstaller_logiciel`."""
        self.obtenir_poste(poste_id)
        self.obtenir_logiciel(logiciel_id)
        self._installations.discard((poste_id, logiciel_id))

    def logiciels_du_poste(self, poste_id: int) -> list[Logiciel]:
        """Voir `Stockage.logiciels_du_poste`."""
        self.obtenir_poste(poste_id)
        return [x for x in self.lister_logiciels() if (poste_id, x.id) in self._installations]

    def postes_ayant_logiciel(self, logiciel_id: int) -> list[Poste]:
        """Voir `Stockage.postes_ayant_logiciel`."""
        self.obtenir_logiciel(logiciel_id)
        return [p for p in self.lister_postes() if (p.id, logiciel_id) in self._installations]
