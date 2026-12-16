"""Logique commune aux stockages relationnels (SQLite, PostgreSQL).

Les sous-classes fournissent la connexion, le schema, le style de parametres et la conversion
des dates. Toute la logique du contrat `Stockage` est ecrite une seule fois ici.
"""

from abc import abstractmethod
from dataclasses import replace
from datetime import datetime
from typing import Any

from centre_numerique.exceptions import (
    DoublonError,
    IncidentIntrouvableError,
    LogicielIntrouvableError,
    PosteIntrouvableError,
    ReservationIntrouvableError,
    SessionIntrouvableError,
    StockageError,
    UsagerIntrouvableError,
)
from centre_numerique.models import (
    Incident,
    Logiciel,
    Poste,
    Reservation,
    ResultatPing,
    Session,
    StatutIncident,
    StatutPoste,
    Usager,
)
from centre_numerique.storage.base import Stockage


class StockageRelationnel(Stockage):
    """Implementation du contrat `Stockage` commune aux bases relationnelles."""

    _marqueur: str = "?"
    _ERREURS: tuple[type[Exception], ...] = ()
    _connexion: Any

    # --- Points fournis par chaque pilote -------------------------------------------------

    @abstractmethod
    def _creer_schema(self) -> None:
        """Cree les tables et index si besoin."""

    @abstractmethod
    def _date_vers_db(self, instant: datetime) -> object:
        """Convertit une date vers la representation attendue par le pilote."""

    @abstractmethod
    def _date_depuis_db(self, valeur: object) -> datetime:
        """Relit une date fournie par le pilote."""

    # --- Outils internes ------------------------------------------------------------------

    def _adapter(self, sql: str) -> str:
        """Adapte les marqueurs de parametres au pilote."""
        if self._marqueur == "?":
            return sql
        return sql.replace("?", self._marqueur)

    def _date_ou_none(self, valeur: object) -> datetime | None:
        """Relit une date facultative."""
        return None if valeur is None else self._date_depuis_db(valeur)

    def _lire(self, sql: str, parametres: tuple[object, ...] = ()) -> list[dict[str, Any]]:
        """Execute une requete de lecture et renvoie toutes les lignes."""
        try:
            curseur = self._connexion.execute(self._adapter(sql), parametres)
            return [dict(ligne) for ligne in curseur.fetchall()]
        except self._ERREURS as erreur:
            raise StockageError(f"Erreur de lecture : {erreur}") from erreur

    def _lire_une(self, sql: str, parametres: tuple[object, ...] = ()) -> dict[str, Any] | None:
        """Execute une requete de lecture et renvoie la premiere ligne ou None."""
        try:
            curseur = self._connexion.execute(self._adapter(sql), parametres)
            ligne = curseur.fetchone()
            return None if ligne is None else dict(ligne)
        except self._ERREURS as erreur:
            raise StockageError(f"Erreur de lecture : {erreur}") from erreur

    def _ecrire(self, sql: str, parametres: tuple[object, ...] = ()) -> int:
        """Execute une ecriture, valide la transaction et renvoie le nombre de lignes."""
        try:
            curseur = self._connexion.execute(self._adapter(sql), parametres)
            nombre = int(curseur.rowcount)
            self._connexion.commit()
            return nombre
        except self._ERREURS as erreur:
            self._connexion.rollback()
            raise StockageError(f"Erreur d'ecriture : {erreur}") from erreur

    def _inserer(self, sql: str, parametres: tuple[object, ...] = ()) -> int:
        """Execute un INSERT ... RETURNING id et renvoie l'identifiant attribue."""
        try:
            curseur = self._connexion.execute(self._adapter(sql), parametres)
            ligne = curseur.fetchone()
            self._connexion.commit()
        except self._ERREURS as erreur:
            self._connexion.rollback()
            raise StockageError(f"Erreur d'ecriture : {erreur}") from erreur
        if ligne is None:
            raise StockageError("La base n'a pas renvoye d'identifiant apres l'insertion.")
        return int(dict(ligne)["id"])

    def _verifier_nom_poste(self, nom: str, identifiant: int | None) -> None:
        """Leve `DoublonError` si un autre poste porte deja ce nom."""
        for ligne in self._lire("SELECT id FROM postes WHERE lower(nom) = lower(?)", (nom,)):
            if ligne["id"] != identifiant:
                raise DoublonError(f"Un poste s'appelle deja {nom!r}.")

    def _verifier_matricule(self, matricule: str, identifiant: int | None) -> None:
        """Leve `DoublonError` si un autre usager porte deja ce matricule."""
        for ligne in self._lire("SELECT id FROM usagers WHERE matricule = ?", (matricule,)):
            if ligne["id"] != identifiant:
                raise DoublonError(f"Le matricule {matricule!r} est deja utilise.")

    def _verifier_logiciel(self, nom: str, version: str, identifiant: int | None) -> None:
        """Leve `DoublonError` si ce couple (nom, version) existe deja."""
        for ligne in self._lire(
            "SELECT id FROM logiciels WHERE lower(nom) = lower(?) AND version = ?",
            (nom, version),
        ):
            if ligne["id"] != identifiant:
                raise DoublonError(f"{nom} {version} existe deja.")

    def _exiger_poste(self, poste_id: int) -> dict[str, Any]:
        """Renvoie la ligne du poste ou leve `PosteIntrouvableError`."""
        ligne = self._lire_une("SELECT * FROM postes WHERE id = ?", (poste_id,))
        if ligne is None:
            raise PosteIntrouvableError(f"Poste {poste_id} introuvable.")
        return ligne

    def _exiger_usager(self, usager_id: int) -> dict[str, Any]:
        """Renvoie la ligne de l'usager ou leve `UsagerIntrouvableError`."""
        ligne = self._lire_une("SELECT * FROM usagers WHERE id = ?", (usager_id,))
        if ligne is None:
            raise UsagerIntrouvableError(f"Usager {usager_id} introuvable.")
        return ligne

    def _exiger_logiciel(self, logiciel_id: int) -> dict[str, Any]:
        """Renvoie la ligne du logiciel ou leve `LogicielIntrouvableError`."""
        ligne = self._lire_une("SELECT * FROM logiciels WHERE id = ?", (logiciel_id,))
        if ligne is None:
            raise LogicielIntrouvableError(f"Logiciel {logiciel_id} introuvable.")
        return ligne

    def _vers_poste(self, ligne: dict[str, Any]) -> Poste:
        """Construit un `Poste` a partir d'une ligne."""
        return Poste(
            nom=str(ligne["nom"]),
            statut=StatutPoste(str(ligne["statut"])),
            adresse=None if ligne["adresse"] is None else str(ligne["adresse"]),
            id=int(ligne["id"]),
        )

    def _vers_usager(self, ligne: dict[str, Any]) -> Usager:
        """Construit un `Usager` a partir d'une ligne."""
        return Usager(
            nom=str(ligne["nom"]),
            matricule=str(ligne["matricule"]),
            id=int(ligne["id"]),
        )

    def _vers_session(self, ligne: dict[str, Any]) -> Session:
        """Construit une `Session` a partir d'une ligne."""
        return Session(
            poste_id=int(ligne["poste_id"]),
            usager_id=int(ligne["usager_id"]),
            debut=self._date_depuis_db(ligne["debut"]),
            fin=self._date_ou_none(ligne["fin"]),
            id=int(ligne["id"]),
        )

    def _vers_incident(self, ligne: dict[str, Any]) -> Incident:
        """Construit un `Incident` a partir d'une ligne."""
        return Incident(
            poste_id=int(ligne["poste_id"]),
            description=str(ligne["description"]),
            signale_le=self._date_depuis_db(ligne["signale_le"]),
            statut=StatutIncident(str(ligne["statut"])),
            resolu_le=self._date_ou_none(ligne["resolu_le"]),
            id=int(ligne["id"]),
        )

    def _vers_reservation(self, ligne: dict[str, Any]) -> Reservation:
        """Construit une `Reservation` a partir d'une ligne."""
        return Reservation(
            poste_id=int(ligne["poste_id"]),
            usager_id=int(ligne["usager_id"]),
            debut=self._date_depuis_db(ligne["debut"]),
            fin=self._date_depuis_db(ligne["fin"]),
            id=int(ligne["id"]),
        )

    def _vers_ping(self, ligne: dict[str, Any]) -> ResultatPing:
        """Construit un `ResultatPing` a partir d'une ligne."""
        return ResultatPing(
            poste_id=int(ligne["poste_id"]),
            instant=self._date_depuis_db(ligne["instant"]),
            joignable=bool(ligne["joignable"]),
            latence_ms=None if ligne["latence_ms"] is None else float(ligne["latence_ms"]),
            id=int(ligne["id"]),
        )

    def _vers_logiciel(self, ligne: dict[str, Any]) -> Logiciel:
        """Construit un `Logiciel` a partir d'une ligne."""
        return Logiciel(
            nom=str(ligne["nom"]),
            version=str(ligne["version"]),
            id=int(ligne["id"]),
        )

    # --- Postes ---------------------------------------------------------------------------

    def ajouter_poste(self, poste: Poste) -> Poste:
        """Voir `Stockage.ajouter_poste`."""
        self._verifier_nom_poste(poste.nom, None)
        identifiant = self._inserer(
            "INSERT INTO postes (nom, statut, adresse) VALUES (?, ?, ?) RETURNING id",
            (poste.nom, poste.statut.value, poste.adresse),
        )
        return replace(poste, id=identifiant)

    def obtenir_poste(self, poste_id: int) -> Poste:
        """Voir `Stockage.obtenir_poste`."""
        return self._vers_poste(self._exiger_poste(poste_id))

    def lister_postes(self) -> list[Poste]:
        """Voir `Stockage.lister_postes`."""
        return [self._vers_poste(ligne) for ligne in self._lire("SELECT * FROM postes ORDER BY id")]

    def rechercher_postes(self, texte: str) -> list[Poste]:
        """Voir `Stockage.rechercher_postes`."""
        motif = texte.strip().casefold()
        return [poste for poste in self.lister_postes() if motif in poste.nom.casefold()]

    def mettre_a_jour_poste(self, poste: Poste) -> None:
        """Voir `Stockage.mettre_a_jour_poste`."""
        if poste.id is None:
            raise PosteIntrouvableError("Poste sans identifiant.")
        self._exiger_poste(poste.id)
        self._verifier_nom_poste(poste.nom, poste.id)
        nombre = self._ecrire(
            "UPDATE postes SET nom = ?, statut = ?, adresse = ? WHERE id = ?",
            (poste.nom, poste.statut.value, poste.adresse, poste.id),
        )
        if nombre == 0:
            raise PosteIntrouvableError(f"Poste {poste.id} introuvable.")

    # --- Usagers --------------------------------------------------------------------------

    def ajouter_usager(self, usager: Usager) -> Usager:
        """Voir `Stockage.ajouter_usager`."""
        self._verifier_matricule(usager.matricule, None)
        identifiant = self._inserer(
            "INSERT INTO usagers (nom, matricule) VALUES (?, ?) RETURNING id",
            (usager.nom, usager.matricule),
        )
        return replace(usager, id=identifiant)

    def obtenir_usager(self, usager_id: int) -> Usager:
        """Voir `Stockage.obtenir_usager`."""
        return self._vers_usager(self._exiger_usager(usager_id))

    def lister_usagers(self) -> list[Usager]:
        """Voir `Stockage.lister_usagers`."""
        lignes = self._lire("SELECT * FROM usagers ORDER BY id")
        return [self._vers_usager(ligne) for ligne in lignes]

    def rechercher_usagers(self, texte: str) -> list[Usager]:
        """Voir `Stockage.rechercher_usagers`."""
        motif = texte.strip().casefold()
        return [
            usager
            for usager in self.lister_usagers()
            if motif in usager.nom.casefold() or motif in usager.matricule.casefold()
        ]

    def mettre_a_jour_usager(self, usager: Usager) -> None:
        """Voir `Stockage.mettre_a_jour_usager`."""
        if usager.id is None:
            raise UsagerIntrouvableError("Usager sans identifiant.")
        self._exiger_usager(usager.id)
        self._verifier_matricule(usager.matricule, usager.id)
        nombre = self._ecrire(
            "UPDATE usagers SET nom = ?, matricule = ? WHERE id = ?",
            (usager.nom, usager.matricule, usager.id),
        )
        if nombre == 0:
            raise UsagerIntrouvableError(f"Usager {usager.id} introuvable.")

    # --- Sessions -------------------------------------------------------------------------

    def ajouter_session(self, session: Session) -> Session:
        """Voir `Stockage.ajouter_session`."""
        identifiant = self._inserer(
            "INSERT INTO sessions (poste_id, usager_id, debut, fin) "
            "VALUES (?, ?, ?, ?) RETURNING id",
            (
                session.poste_id,
                session.usager_id,
                self._date_vers_db(session.debut),
                None if session.fin is None else self._date_vers_db(session.fin),
            ),
        )
        return replace(session, id=identifiant)

    def obtenir_session(self, session_id: int) -> Session:
        """Voir `Stockage.obtenir_session`."""
        ligne = self._lire_une("SELECT * FROM sessions WHERE id = ?", (session_id,))
        if ligne is None:
            raise SessionIntrouvableError(f"Session {session_id} introuvable.")
        return self._vers_session(ligne)

    def mettre_a_jour_session(self, session: Session) -> None:
        """Voir `Stockage.mettre_a_jour_session`."""
        if session.id is None:
            raise SessionIntrouvableError("Session sans identifiant.")
        if self._lire_une("SELECT id FROM sessions WHERE id = ?", (session.id,)) is None:
            raise SessionIntrouvableError(f"Session {session.id} introuvable.")
        nombre = self._ecrire(
            "UPDATE sessions SET poste_id = ?, usager_id = ?, debut = ?, fin = ? WHERE id = ?",
            (
                session.poste_id,
                session.usager_id,
                self._date_vers_db(session.debut),
                None if session.fin is None else self._date_vers_db(session.fin),
                session.id,
            ),
        )
        if nombre == 0:
            raise SessionIntrouvableError(f"Session {session.id} introuvable.")

    def lister_sessions(self) -> list[Session]:
        """Voir `Stockage.lister_sessions`."""
        lignes = self._lire("SELECT * FROM sessions ORDER BY debut, id")
        return [self._vers_session(ligne) for ligne in lignes]

    def sessions_ouvertes(self) -> list[Session]:
        """Voir `Stockage.sessions_ouvertes`."""
        lignes = self._lire("SELECT * FROM sessions WHERE fin IS NULL ORDER BY debut, id")
        return [self._vers_session(ligne) for ligne in lignes]

    def session_ouverte_du_poste(self, poste_id: int) -> Session | None:
        """Voir `Stockage.session_ouverte_du_poste`."""
        ligne = self._lire_une(
            "SELECT * FROM sessions WHERE poste_id = ? AND fin IS NULL ORDER BY debut, id LIMIT 1",
            (poste_id,),
        )
        return None if ligne is None else self._vers_session(ligne)

    def session_ouverte_de_usager(self, usager_id: int) -> Session | None:
        """Voir `Stockage.session_ouverte_de_usager`."""
        ligne = self._lire_une(
            "SELECT * FROM sessions WHERE usager_id = ? AND fin IS NULL ORDER BY debut, id LIMIT 1",
            (usager_id,),
        )
        return None if ligne is None else self._vers_session(ligne)

    def sessions_debutees_entre(
        self, debut: datetime, fin: datetime, usager_id: int | None = None
    ) -> list[Session]:
        """Voir `Stockage.sessions_debutees_entre`."""
        lignes = self._lire(
            "SELECT * FROM sessions WHERE debut >= ? AND debut < ? ORDER BY debut, id",
            (self._date_vers_db(debut), self._date_vers_db(fin)),
        )
        sessions = [self._vers_session(ligne) for ligne in lignes]
        if usager_id is not None:
            sessions = [session for session in sessions if session.usager_id == usager_id]
        return sessions

    def sessions_chevauchant(
        self, debut: datetime, fin: datetime, usager_id: int | None = None
    ) -> list[Session]:
        """Voir `Stockage.sessions_chevauchant`."""
        lignes = self._lire(
            "SELECT * FROM sessions WHERE debut < ? AND (fin IS NULL OR fin > ?) "
            "ORDER BY debut, id",
            (self._date_vers_db(fin), self._date_vers_db(debut)),
        )
        sessions = [self._vers_session(ligne) for ligne in lignes]
        if usager_id is not None:
            sessions = [session for session in sessions if session.usager_id == usager_id]
        return sessions

    # --- Incidents ------------------------------------------------------------------------

    def ajouter_incident(self, incident: Incident) -> Incident:
        """Voir `Stockage.ajouter_incident`."""
        identifiant = self._inserer(
            "INSERT INTO incidents (poste_id, description, signale_le, statut, resolu_le) "
            "VALUES (?, ?, ?, ?, ?) RETURNING id",
            (
                incident.poste_id,
                incident.description,
                self._date_vers_db(incident.signale_le),
                incident.statut.value,
                None if incident.resolu_le is None else self._date_vers_db(incident.resolu_le),
            ),
        )
        return replace(incident, id=identifiant)

    def obtenir_incident(self, incident_id: int) -> Incident:
        """Voir `Stockage.obtenir_incident`."""
        ligne = self._lire_une("SELECT * FROM incidents WHERE id = ?", (incident_id,))
        if ligne is None:
            raise IncidentIntrouvableError(f"Incident {incident_id} introuvable.")
        return self._vers_incident(ligne)

    def mettre_a_jour_incident(self, incident: Incident) -> None:
        """Voir `Stockage.mettre_a_jour_incident`."""
        if incident.id is None:
            raise IncidentIntrouvableError("Incident sans identifiant.")
        if self._lire_une("SELECT id FROM incidents WHERE id = ?", (incident.id,)) is None:
            raise IncidentIntrouvableError(f"Incident {incident.id} introuvable.")
        nombre = self._ecrire(
            "UPDATE incidents SET poste_id = ?, description = ?, signale_le = ?, statut = ?, "
            "resolu_le = ? WHERE id = ?",
            (
                incident.poste_id,
                incident.description,
                self._date_vers_db(incident.signale_le),
                incident.statut.value,
                None if incident.resolu_le is None else self._date_vers_db(incident.resolu_le),
                incident.id,
            ),
        )
        if nombre == 0:
            raise IncidentIntrouvableError(f"Incident {incident.id} introuvable.")

    def lister_incidents(
        self, non_resolus_seulement: bool = False, poste_id: int | None = None
    ) -> list[Incident]:
        """Voir `Stockage.lister_incidents`."""
        lignes = self._lire("SELECT * FROM incidents ORDER BY id")
        incidents = [self._vers_incident(ligne) for ligne in lignes]
        if non_resolus_seulement:
            incidents = [incident for incident in incidents if not incident.est_resolu]
        if poste_id is not None:
            incidents = [incident for incident in incidents if incident.poste_id == poste_id]
        return incidents

    # --- Reservations (extension A) -------------------------------------------------------

    def ajouter_reservation(self, reservation: Reservation) -> Reservation:
        """Voir `Stockage.ajouter_reservation`."""
        identifiant = self._inserer(
            "INSERT INTO reservations (poste_id, usager_id, debut, fin) "
            "VALUES (?, ?, ?, ?) RETURNING id",
            (
                reservation.poste_id,
                reservation.usager_id,
                self._date_vers_db(reservation.debut),
                self._date_vers_db(reservation.fin),
            ),
        )
        return replace(reservation, id=identifiant)

    def obtenir_reservation(self, reservation_id: int) -> Reservation:
        """Voir `Stockage.obtenir_reservation`."""
        ligne = self._lire_une("SELECT * FROM reservations WHERE id = ?", (reservation_id,))
        if ligne is None:
            raise ReservationIntrouvableError(f"Reservation {reservation_id} introuvable.")
        return self._vers_reservation(ligne)

    def supprimer_reservation(self, reservation_id: int) -> None:
        """Voir `Stockage.supprimer_reservation`."""
        nombre = self._ecrire("DELETE FROM reservations WHERE id = ?", (reservation_id,))
        if nombre == 0:
            raise ReservationIntrouvableError(f"Reservation {reservation_id} introuvable.")

    def lister_reservations(self, poste_id: int | None = None) -> list[Reservation]:
        """Voir `Stockage.lister_reservations`."""
        if poste_id is None:
            lignes = self._lire("SELECT * FROM reservations ORDER BY debut, id")
        else:
            lignes = self._lire(
                "SELECT * FROM reservations WHERE poste_id = ? ORDER BY debut, id",
                (poste_id,),
            )
        return [self._vers_reservation(ligne) for ligne in lignes]

    def reservations_chevauchant(
        self, poste_id: int, debut: datetime, fin: datetime
    ) -> list[Reservation]:
        """Voir `Stockage.reservations_chevauchant`."""
        lignes = self._lire(
            "SELECT * FROM reservations WHERE poste_id = ? AND debut < ? AND fin > ? "
            "ORDER BY debut, id",
            (poste_id, self._date_vers_db(fin), self._date_vers_db(debut)),
        )
        return [self._vers_reservation(ligne) for ligne in lignes]

    # --- Pings (extension B) --------------------------------------------------------------

    def enregistrer_ping(self, resultat: ResultatPing) -> ResultatPing:
        """Voir `Stockage.enregistrer_ping`."""
        identifiant = self._inserer(
            "INSERT INTO pings (poste_id, instant, joignable, latence_ms) "
            "VALUES (?, ?, ?, ?) RETURNING id",
            (
                resultat.poste_id,
                self._date_vers_db(resultat.instant),
                int(resultat.joignable),
                resultat.latence_ms,
            ),
        )
        return replace(resultat, id=identifiant)

    def dernier_ping(self, poste_id: int) -> ResultatPing | None:
        """Voir `Stockage.dernier_ping`."""
        ligne = self._lire_une(
            "SELECT * FROM pings WHERE poste_id = ? ORDER BY instant DESC, id DESC LIMIT 1",
            (poste_id,),
        )
        return None if ligne is None else self._vers_ping(ligne)

    def lister_pings(self, poste_id: int | None = None) -> list[ResultatPing]:
        """Voir `Stockage.lister_pings`."""
        if poste_id is None:
            lignes = self._lire("SELECT * FROM pings ORDER BY instant, id")
        else:
            lignes = self._lire(
                "SELECT * FROM pings WHERE poste_id = ? ORDER BY instant, id",
                (poste_id,),
            )
        return [self._vers_ping(ligne) for ligne in lignes]

    # --- Inventaire des logiciels (extension C) -------------------------------------------

    def ajouter_logiciel(self, logiciel: Logiciel) -> Logiciel:
        """Voir `Stockage.ajouter_logiciel`."""
        self._verifier_logiciel(logiciel.nom, logiciel.version, None)
        identifiant = self._inserer(
            "INSERT INTO logiciels (nom, version) VALUES (?, ?) RETURNING id",
            (logiciel.nom, logiciel.version),
        )
        return replace(logiciel, id=identifiant)

    def obtenir_logiciel(self, logiciel_id: int) -> Logiciel:
        """Voir `Stockage.obtenir_logiciel`."""
        return self._vers_logiciel(self._exiger_logiciel(logiciel_id))

    def lister_logiciels(self) -> list[Logiciel]:
        """Voir `Stockage.lister_logiciels`."""
        lignes = self._lire("SELECT * FROM logiciels ORDER BY id")
        return [self._vers_logiciel(ligne) for ligne in lignes]

    def installer_logiciel(self, poste_id: int, logiciel_id: int) -> None:
        """Voir `Stockage.installer_logiciel`."""
        self._exiger_poste(poste_id)
        self._exiger_logiciel(logiciel_id)
        lien = self._lire_une(
            "SELECT 1 AS present FROM installations WHERE poste_id = ? AND logiciel_id = ?",
            (poste_id, logiciel_id),
        )
        if lien is None:
            self._ecrire(
                "INSERT INTO installations (poste_id, logiciel_id) VALUES (?, ?)",
                (poste_id, logiciel_id),
            )

    def desinstaller_logiciel(self, poste_id: int, logiciel_id: int) -> None:
        """Voir `Stockage.desinstaller_logiciel`."""
        self._exiger_poste(poste_id)
        self._exiger_logiciel(logiciel_id)
        self._ecrire(
            "DELETE FROM installations WHERE poste_id = ? AND logiciel_id = ?",
            (poste_id, logiciel_id),
        )

    def logiciels_du_poste(self, poste_id: int) -> list[Logiciel]:
        """Voir `Stockage.logiciels_du_poste`."""
        self._exiger_poste(poste_id)
        lignes = self._lire(
            "SELECT logiciels.* FROM logiciels "
            "JOIN installations ON installations.logiciel_id = logiciels.id "
            "WHERE installations.poste_id = ? ORDER BY logiciels.id",
            (poste_id,),
        )
        return [self._vers_logiciel(ligne) for ligne in lignes]

    def postes_ayant_logiciel(self, logiciel_id: int) -> list[Poste]:
        """Voir `Stockage.postes_ayant_logiciel`."""
        self._exiger_logiciel(logiciel_id)
        lignes = self._lire(
            "SELECT postes.* FROM postes "
            "JOIN installations ON installations.poste_id = postes.id "
            "WHERE installations.logiciel_id = ? ORDER BY postes.id",
            (logiciel_id,),
        )
        return [self._vers_poste(ligne) for ligne in lignes]
