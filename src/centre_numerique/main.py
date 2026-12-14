"""Programme principal : le menu en ligne de commande. A ECRIRE PAR C.

Lance par `uv run centre-numerique`. Contraintes du cahier des charges :
- une saisie incorrecte ne coupe jamais le programme et n'affiche jamais de trace d'appels ;
- seules les erreurs metier (`CentreNumeriqueError`) sont interceptees, jamais `Exception` ;
- le menu appelle les services, il ne contient aucune regle de gestion ;
- le stockage vient de `creer_stockage()` : le menu marche donc sur n'importe quelle base.
Fonctions attendues : postes, usagers, sessions (A), pannes, import/export (A), statistiques,
plus une entree par extension (reservation A, ping B, inventaire C).
"""

from collections.abc import Callable, Sequence
from datetime import timedelta
from pathlib import Path

from centre_numerique import affichage
from centre_numerique.exceptions import (
    CentreNumeriqueError,
    ConfigurationError,
    DonneesInvalidesError,
)
from centre_numerique.models import Logiciel, Session
from centre_numerique.services import (
    InventaireService,
    PosteService,
    SessionService,
    UsagerService,
)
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
)


def _demander(message: str) -> str:
    return input(message).strip()


def _demander_entier(message: str) -> int:
    texte = _demander(message)
    try:
        return int(texte)
    except ValueError:
        raise DonneesInvalidesError(f"Identifiant invalide : {texte!r}.") from None


def _executer(action: Callable[[], object]) -> None:
    try:
        action()
    except CentreNumeriqueError as erreur:
        affichage.afficher_erreur(str(erreur))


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


def _menu_principal(
    stockage: Stockage,
    postes: PosteService,
    usagers: UsagerService,
    sessions: SessionService,
    inventaire: InventaireService,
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
                affichage.afficher("Extension reservations : a integrer (A).")
            elif choix == "8":
                affichage.afficher("Extension ping : a integrer (B).")
            else:
                affichage.afficher_erreur("Choix invalide.")
        except EOFError, KeyboardInterrupt:
            affichage.afficher()
            return 0
        except CentreNumeriqueError as erreur:
            affichage.afficher_erreur(str(erreur))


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

    return _menu_principal(
        stockage,
        PosteService(stockage, horloge),
        UsagerService(stockage),
        SessionService(stockage, horloge),
        InventaireService(stockage),
    )
