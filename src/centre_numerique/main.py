"""Programme principal : le menu en ligne de commande. Proprietaire : C.

Lance par `uv run centre-numerique`. Contraintes du cahier des charges :
- une saisie incorrecte ne coupe jamais le programme et n'affiche jamais de trace d'appels ;
- seules les erreurs metier (`CentreNumeriqueError`) sont interceptees, jamais `Exception` ;
- le menu appelle les services, il ne contient aucune regle de gestion ;
- le stockage vient de `creer_stockage()` : le menu marche donc sur n'importe quelle base.
Fonctions attendues : postes, usagers, sessions (A), pannes, import/export (A), statistiques,
plus une entree par extension (reservation A, ping B, inventaire C).
"""

import os
from collections.abc import Callable, Sequence
from datetime import datetime, timedelta
from pathlib import Path

from centre_numerique import affichage
from centre_numerique.config import VARIABLE_PING
from centre_numerique.exceptions import (
    CentreNumeriqueError,
    ConfigurationError,
    DonneesInvalidesError,
)
from centre_numerique.fichiers import (
    FORMAT_DATE,
    RapportImport,
    exporter_json,
    exporter_sessions_csv,
    importer_postes,
    importer_sessions,
    importer_usagers,
)
from centre_numerique.models import Logiciel, Reservation, ResultatPing, Session
from centre_numerique.services import (
    InventaireService,
    PingService,
    PosteService,
    ReservationService,
    SessionService,
    UsagerService,
)
from centre_numerique.services.ping_service import ping_simule, ping_systeme
from centre_numerique.statistiques import (
    duree_moyenne,
    graphique_occupation,
    graphique_postes,
    occupation_par_heure,
    postes_les_plus_utilises,
)
from centre_numerique.storage import Stockage, creer_stockage
from centre_numerique.utils import Horloge, maintenant

_MENU_PRINCIPAL = (
    ("1", "Postes"),
    ("2", "Usagers"),
    ("3", "Sessions"),
    ("4", "Pannes"),
    ("5", "Statistiques"),
    ("6", "Inventaire"),
    ("7", "Reservations"),
    ("8", "Ping"),
    ("9", "Import / Export"),
)


def _demander(message: str) -> str:
    return input(message).strip()


def _demander_entier(message: str) -> int:
    texte = _demander(message)
    try:
        return int(texte)
    except ValueError:
        raise DonneesInvalidesError(f"Identifiant invalide : {texte!r}.") from None


def _demander_date(message: str) -> datetime:
    texte = _demander(message)
    try:
        return datetime.strptime(texte, FORMAT_DATE)
    except ValueError:
        raise DonneesInvalidesError(
            f"Date invalide : {texte!r} (format attendu : AAAA-MM-JJ HH:MM)."
        ) from None


def _executer(action: Callable[[], object]) -> None:
    """Lance une action du menu, affiche l'erreur metier eventuelle, puis laisse lire."""
    try:
        action()
    except CentreNumeriqueError as erreur:
        affichage.afficher_erreur(str(erreur))
    affichage.attendre_entree()


def _formater_duree(duree: timedelta) -> str:
    total = int(duree.total_seconds())
    heures, reste = divmod(total, 3600)
    minutes, _ = divmod(reste, 60)
    return f"{heures} h {minutes:02d} min"


def _afficher_sessions(sessions: Sequence[Session]) -> None:
    if not sessions:
        affichage.afficher("Aucune session ouverte.")
        return
    affichage.afficher(f"{'ID':>4}  {'POSTE':>5}  {'USAGER':>6}  DEBUT")
    for session in sessions:
        identifiant = session.id if session.id is not None else "-"
        debut = session.debut.strftime("%d/%m/%Y %H:%M")
        affichage.afficher(
            f"{identifiant:>4}  {session.poste_id:>5}  {session.usager_id:>6}  {debut}"
        )


def _afficher_logiciels(logiciels: Sequence[Logiciel]) -> None:
    if not logiciels:
        affichage.afficher("Aucun logiciel.")
        return
    affichage.afficher(f"{'ID':>4}  {'NOM':<30}  VERSION")
    for logiciel in logiciels:
        identifiant = logiciel.id if logiciel.id is not None else "-"
        affichage.afficher(f"{identifiant:>4}  {logiciel.nom:<30}  {logiciel.version}")


def _menu_postes(service: PosteService) -> None:
    while True:
        affichage.afficher_menu(
            (
                ("1", "Lister les postes"),
                ("2", "Ajouter un poste"),
                ("3", "Renommer un poste"),
                ("4", "Rechercher des postes"),
                ("5", "Declarer une panne"),
            )
        )
        choix = _demander("Choix : ")
        if choix == "0":
            return
        if choix == "1":
            _executer(lambda: affichage.afficher_postes(service.lister_postes()))
        elif choix == "2":

            def ajouter() -> None:
                nom = _demander("Nom du poste : ")
                poste = service.ajouter_poste(nom)
                affichage.afficher(f"Poste ajoute : {poste.nom} (id {poste.id}).")

            _executer(ajouter)
        elif choix == "3":

            def renommer() -> None:
                poste_id = _demander_entier("Identifiant du poste : ")
                nom = _demander("Nouveau nom : ")
                poste = service.renommer_poste(poste_id, nom)
                affichage.afficher(f"Poste renomme : {poste.nom}.")

            _executer(renommer)
        elif choix == "4":
            texte = _demander("Texte recherche : ")

            def rechercher(texte: str = texte) -> None:
                affichage.afficher_postes(service.rechercher_postes(texte))

            _executer(rechercher)
        elif choix == "5":

            def declarer_panne() -> None:
                poste_id = _demander_entier("Identifiant du poste : ")
                description = _demander("Description de la panne : ")
                incident = service.declarer_panne(poste_id, description)
                affichage.afficher(f"Panne declaree (incident {incident.id}).")

            _executer(declarer_panne)
        else:
            affichage.afficher_erreur("Choix invalide.")
            affichage.attendre_entree()


def _menu_usagers(service: UsagerService) -> None:
    while True:
        affichage.afficher_menu(
            (
                ("1", "Lister les usagers"),
                ("2", "Inscrire un usager"),
                ("3", "Rechercher des usagers"),
                ("4", "Modifier un nom"),
            )
        )
        choix = _demander("Choix : ")
        if choix == "0":
            return
        if choix == "1":
            _executer(lambda: affichage.afficher_usagers(service.lister_usagers()))
        elif choix == "2":

            def inscrire() -> None:
                nom = _demander("Nom : ")
                matricule = _demander("Matricule : ")
                usager = service.inscrire(nom, matricule)
                affichage.afficher(
                    f"Usager inscrit : {usager.nom} ({usager.matricule}, id {usager.id})."
                )

            _executer(inscrire)
        elif choix == "3":
            texte = _demander("Texte recherche : ")

            def rechercher(texte: str = texte) -> None:
                affichage.afficher_usagers(service.rechercher_usagers(texte))

            _executer(rechercher)
        elif choix == "4":

            def modifier() -> None:
                usager_id = _demander_entier("Identifiant de l'usager : ")
                nom = _demander("Nouveau nom : ")
                usager = service.modifier_nom(usager_id, nom)
                affichage.afficher(f"Usager modifie : {usager.nom}.")

            _executer(modifier)
        else:
            affichage.afficher_erreur("Choix invalide.")
            affichage.attendre_entree()


def _menu_sessions(service: SessionService) -> None:
    while True:
        affichage.afficher_menu(
            (
                ("1", "Lister les sessions ouvertes"),
                ("2", "Ouvrir une session"),
                ("3", "Cloturer une session"),
            )
        )
        choix = _demander("Choix : ")
        if choix == "0":
            return
        if choix == "1":
            _executer(lambda: _afficher_sessions(service.sessions_ouvertes()))
        elif choix == "2":

            def ouvrir() -> None:
                poste_id = _demander_entier("Identifiant du poste : ")
                usager_id = _demander_entier("Identifiant de l'usager : ")
                session = service.ouvrir_session(poste_id, usager_id)
                affichage.afficher(f"Session ouverte (id {session.id}).")

            _executer(ouvrir)
        elif choix == "3":

            def cloturer() -> None:
                session_id = _demander_entier("Identifiant de la session : ")
                session = service.cloturer_session(session_id)
                affichage.afficher(f"Session {session.id} cloturee.")

            _executer(cloturer)
        else:
            affichage.afficher_erreur("Choix invalide.")
            affichage.attendre_entree()


def _menu_pannes(service: PosteService) -> None:
    while True:
        affichage.afficher_menu(
            (
                ("1", "Lister les incidents ouverts"),
                ("2", "Resoudre un incident"),
            )
        )
        choix = _demander("Choix : ")
        if choix == "0":
            return
        if choix == "1":
            _executer(lambda: affichage.afficher_incidents(service.incidents_non_resolus()))
        elif choix == "2":

            def resoudre() -> None:
                incident_id = _demander_entier("Identifiant de l'incident : ")
                incident = service.resoudre_incident(incident_id)
                affichage.afficher(f"Incident {incident.id} resolu.")

            _executer(resoudre)
        else:
            affichage.afficher_erreur("Choix invalide.")
            affichage.attendre_entree()


def _menu_statistiques(stockage: Stockage) -> None:
    while True:
        affichage.afficher_menu(
            (
                ("1", "Occupation par heure"),
                ("2", "Classement des postes"),
                ("3", "Duree moyenne des sessions"),
                ("4", "Generer les graphiques"),
            )
        )
        choix = _demander("Choix : ")
        if choix == "0":
            return
        if choix == "1":
            occupation = occupation_par_heure(stockage.lister_sessions())
            for heure, minutes in occupation.items():
                if minutes:
                    affichage.afficher(f"{heure:02d} h : {minutes:.0f} min")
        elif choix == "2":
            classement = postes_les_plus_utilises(
                stockage.lister_sessions(), stockage.lister_postes()
            )
            if not classement:
                affichage.afficher("Aucune utilisation enregistree.")
            for rang, (nom, duree) in enumerate(classement, start=1):
                affichage.afficher(f"{rang}. {nom} : {_formater_duree(duree)}")
        elif choix == "3":
            moyenne = duree_moyenne(stockage.lister_sessions())
            affichage.afficher(f"Duree moyenne : {_formater_duree(moyenne)}")
        elif choix == "4":
            dossier = Path("rapports")
            sessions = stockage.lister_sessions()
            occupation = occupation_par_heure(sessions)
            classement = postes_les_plus_utilises(sessions, stockage.lister_postes())
            premier = graphique_occupation(occupation, dossier / "occupation.png")
            second = graphique_postes(classement, dossier / "postes.png")
            affichage.afficher(f"Graphiques ecrits : {premier} et {second}.")
        else:
            affichage.afficher_erreur("Choix invalide.")
        affichage.attendre_entree()


def _menu_inventaire(service: InventaireService) -> None:
    while True:
        affichage.afficher_menu(
            (
                ("1", "Lister les logiciels"),
                ("2", "Declarer un logiciel"),
                ("3", "Installer un logiciel"),
                ("4", "Desinstaller un logiciel"),
                ("5", "Inventaire d'un poste"),
                ("6", "Postes ayant un logiciel"),
            )
        )
        choix = _demander("Choix : ")
        if choix == "0":
            return
        if choix == "1":
            _executer(lambda: _afficher_logiciels(service.lister_logiciels()))
        elif choix == "2":

            def declarer() -> None:
                nom = _demander("Nom du logiciel : ")
                version = _demander("Version : ")
                logiciel = service.declarer_logiciel(nom, version)
                affichage.afficher(
                    f"Logiciel declare : {logiciel.nom} {logiciel.version} (id {logiciel.id})."
                )

            _executer(declarer)
        elif choix == "3":

            def installer() -> None:
                poste_id = _demander_entier("Identifiant du poste : ")
                logiciel_id = _demander_entier("Identifiant du logiciel : ")
                service.installer(poste_id, logiciel_id)
                affichage.afficher("Logiciel installe.")

            _executer(installer)
        elif choix == "4":

            def desinstaller() -> None:
                poste_id = _demander_entier("Identifiant du poste : ")
                logiciel_id = _demander_entier("Identifiant du logiciel : ")
                service.desinstaller(poste_id, logiciel_id)
                affichage.afficher("Logiciel desinstalle.")

            _executer(desinstaller)
        elif choix == "5":

            def inventaire() -> None:
                poste_id = _demander_entier("Identifiant du poste : ")
                _afficher_logiciels(service.inventaire_du_poste(poste_id))

            _executer(inventaire)
        elif choix == "6":

            def postes_avec_logiciel() -> None:
                logiciel_id = _demander_entier("Identifiant du logiciel : ")
                affichage.afficher_postes(service.postes_avec_logiciel(logiciel_id))

            _executer(postes_avec_logiciel)
        else:
            affichage.afficher_erreur("Choix invalide.")
            affichage.attendre_entree()


def _afficher_reservations(reservations: Sequence[Reservation]) -> None:
    if not reservations:
        affichage.afficher("Aucune reservation.")
        return
    affichage.afficher(f"{'ID':>4}  {'USAGER':>6}  {'DEBUT':<16}  FIN")
    for reservation in reservations:
        identifiant = reservation.id if reservation.id is not None else "-"
        debut = reservation.debut.strftime("%d/%m/%Y %H:%M")
        fin = reservation.fin.strftime("%d/%m/%Y %H:%M")
        affichage.afficher(f"{identifiant:>4}  {reservation.usager_id:>6}  {debut:<16}  {fin}")


def _menu_reservations(service: ReservationService) -> None:
    while True:
        affichage.afficher_menu(
            (
                ("1", "Reservations d'un poste"),
                ("2", "Reserver un poste"),
                ("3", "Annuler une reservation"),
            )
        )
        choix = _demander("Choix : ")
        if choix == "0":
            return
        if choix == "1":

            def lister() -> None:
                poste_id = _demander_entier("Identifiant du poste : ")
                _afficher_reservations(service.reservations_du_poste(poste_id))

            _executer(lister)
        elif choix == "2":

            def reserver() -> None:
                poste_id = _demander_entier("Identifiant du poste : ")
                usager_id = _demander_entier("Identifiant de l'usager : ")
                debut = _demander_date("Debut (AAAA-MM-JJ HH:MM) : ")
                fin = _demander_date("Fin (AAAA-MM-JJ HH:MM) : ")
                reservation = service.reserver(poste_id, usager_id, debut, fin)
                affichage.afficher(f"Reservation enregistree (id {reservation.id}).")

            _executer(reserver)
        elif choix == "3":

            def annuler() -> None:
                reservation_id = _demander_entier("Identifiant de la reservation : ")
                service.annuler(reservation_id)
                affichage.afficher("Reservation annulee.")

            _executer(annuler)
        else:
            affichage.afficher_erreur("Choix invalide.")
            affichage.attendre_entree()


def _afficher_rapport(rapport: RapportImport) -> None:
    affichage.afficher(
        f"{rapport.importees} ligne(s) importee(s), {len(rapport.rejets)} rejetee(s)."
    )
    for numero, raison in rapport.rejets:
        affichage.afficher(f"  ligne {numero} : {raison}")


def _menu_fichiers(stockage: Stockage, postes: PosteService, usagers: UsagerService) -> None:
    dossier = Path("exports")
    while True:
        affichage.afficher_menu(
            (
                ("1", "Importer des usagers (CSV)"),
                ("2", "Importer des postes (CSV)"),
                ("3", "Exporter les sessions (CSV)"),
                ("4", "Exporter un bilan (JSON)"),
                ("5", "Importer l'historique des sessions (CSV)"),
            )
        )
        choix = _demander("Choix : ")
        if choix == "0":
            return
        if choix == "1":

            def importer_les_usagers() -> None:
                chemin = Path(_demander("Chemin du fichier : "))
                _afficher_rapport(importer_usagers(chemin, usagers))

            _executer(importer_les_usagers)
        elif choix == "2":

            def importer_les_postes() -> None:
                chemin = Path(_demander("Chemin du fichier : "))
                _afficher_rapport(importer_postes(chemin, postes))

            _executer(importer_les_postes)
        elif choix == "3":

            def exporter_les_sessions() -> None:
                chemin = exporter_sessions_csv(stockage.lister_sessions(), dossier / "sessions.csv")
                affichage.afficher(f"Sessions exportees : {chemin}.")

            _executer(exporter_les_sessions)
        elif choix == "4":

            def exporter_le_bilan() -> None:
                bilan = {
                    "postes": [
                        {"id": p.id, "nom": p.nom, "statut": p.statut.value, "adresse": p.adresse}
                        for p in stockage.lister_postes()
                    ],
                    "usagers": [
                        {"id": u.id, "nom": u.nom, "matricule": u.matricule}
                        for u in stockage.lister_usagers()
                    ],
                    "sessions": [
                        {
                            "poste_id": s.poste_id,
                            "usager_id": s.usager_id,
                            "debut": s.debut,
                            "fin": s.fin,
                        }
                        for s in stockage.lister_sessions()
                    ],
                }
                chemin = exporter_json(bilan, dossier / "bilan.json")
                affichage.afficher(f"Bilan exporte : {chemin}.")

            _executer(exporter_le_bilan)
        elif choix == "5":

            def importer_les_sessions() -> None:
                chemin = Path(_demander("Chemin du fichier : "))
                _afficher_rapport(importer_sessions(chemin, stockage))

            _executer(importer_les_sessions)
        else:
            affichage.afficher_erreur("Choix invalide.")
            affichage.attendre_entree()


def _afficher_pings(resultats: Sequence[ResultatPing]) -> None:
    if not resultats:
        affichage.afficher("Aucun poste avec adresse a verifier.")
        return
    for resultat in resultats:
        etat = f"joignable ({resultat.latence_ms:.1f} ms)" if resultat.joignable else "INJOIGNABLE"
        affichage.afficher(f"Poste {resultat.poste_id} : {etat}")


def _menu_ping(service: PingService, postes: PosteService) -> None:
    while True:
        affichage.afficher_menu(
            (
                ("1", "Verifier un poste"),
                ("2", "Verifier tous les postes"),
                ("3", "Postes injoignables"),
                ("4", "Definir l'adresse d'un poste"),
            )
        )
        choix = _demander("Choix : ")
        if choix == "0":
            return
        if choix == "1":

            def verifier() -> None:
                poste_id = _demander_entier("Identifiant du poste : ")
                _afficher_pings([service.verifier_poste(poste_id)])

            _executer(verifier)
        elif choix == "2":
            _executer(lambda: _afficher_pings(service.verifier_tous()))
        elif choix == "3":
            _executer(lambda: affichage.afficher_postes(service.postes_injoignables()))
        elif choix == "4":

            def definir() -> None:
                poste_id = _demander_entier("Identifiant du poste : ")
                adresse = _demander("Adresse (IP ou nom d'hote, vide pour effacer) : ")
                poste = postes.definir_adresse(poste_id, adresse)
                affichage.afficher(f"Adresse du poste {poste.nom} : {poste.adresse or '-'}.")

            _executer(definir)
        else:
            affichage.afficher_erreur("Choix invalide.")
            affichage.attendre_entree()


def _menu_principal(
    stockage: Stockage,
    postes: PosteService,
    usagers: UsagerService,
    sessions: SessionService,
    inventaire: InventaireService,
    reservations: ReservationService,
    ping: PingService,
) -> int:
    while True:
        affichage.afficher_menu(_MENU_PRINCIPAL)
        try:
            choix = _demander("Choix : ")
        except EOFError, KeyboardInterrupt:
            affichage.afficher()
            return 0

        try:
            if choix == "0":
                return 0
            if choix == "1":
                _menu_postes(postes)
            elif choix == "2":
                _menu_usagers(usagers)
            elif choix == "3":
                _menu_sessions(sessions)
            elif choix == "4":
                _menu_pannes(postes)
            elif choix == "5":
                _menu_statistiques(stockage)
            elif choix == "6":
                _menu_inventaire(inventaire)
            elif choix == "7":
                _menu_reservations(reservations)
            elif choix == "8":
                _menu_ping(ping, postes)
            elif choix == "9":
                _menu_fichiers(stockage, postes, usagers)
            else:
                affichage.afficher_erreur("Choix invalide.")
                affichage.attendre_entree()
        except EOFError, KeyboardInterrupt:
            affichage.afficher()
            return 0
        except CentreNumeriqueError as erreur:
            affichage.afficher_erreur(str(erreur))
            affichage.attendre_entree()


def main(stockage: Stockage | None = None, horloge: Horloge = maintenant) -> int:
    """Point d'entree. Renvoie le code de retour du processus (0 = ok, 2 = config)."""
    if stockage is None:
        try:
            stockage = creer_stockage()
        except ConfigurationError as erreur:
            affichage.afficher_erreur(str(erreur))
            return 2
        except CentreNumeriqueError as erreur:
            affichage.afficher_erreur(str(erreur))
            return 1

    pinger = ping_systeme if os.environ.get(VARIABLE_PING) == "reel" else ping_simule
    return _menu_principal(
        stockage,
        PosteService(stockage, horloge),
        UsagerService(stockage),
        SessionService(stockage, horloge),
        InventaireService(stockage),
        ReservationService(stockage, horloge),
        PingService(stockage, pinger, horloge),
    )
