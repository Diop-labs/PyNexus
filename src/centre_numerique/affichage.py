"""Tout ce qui s'ecrit a l'ecran. A ECRIRE PAR C. Signatures FIGEES.

Seuls ce module et `main.py` ont le droit d'utiliser `print` (regle T20 de ruff).
"""

from collections.abc import Iterable, Sequence

from centre_numerique.models import Incident, Poste, Usager


def afficher(texte: str = "") -> None:
    """Ecrit une ligne."""
    print(texte)


def afficher_erreur(message: str) -> None:
    """Ecrit un message d'erreur destine a l'utilisateur (jamais une trace d'appels)."""
    afficher(f"Erreur : {message}")


def afficher_menu(entrees: Iterable[tuple[str, str]]) -> None:
    """Ecrit le menu a partir de couples (touche, libelle), plus l'option Quitter."""
    afficher()
    for touche, libelle in entrees:
        afficher(f"  {touche}. {libelle}")
    afficher("  0. Quitter")


def afficher_postes(postes: Sequence[Poste]) -> None:
    """Tableau des postes aux colonnes alignees ; "Aucun poste." si la liste est vide."""
    if not postes:
        afficher("Aucun poste.")
        return

    afficher(f"{'ID':>4}  {'NOM':<30}  {'STATUT':<10}  ADRESSE")
    for poste in postes:
        identifiant = poste.id if poste.id is not None else "-"
        statut = "En panne" if poste.est_en_panne else "En service"
        afficher(f"{identifiant:>4}  {poste.nom:<30}  {statut:<10}  {poste.adresse or '-'}")


def afficher_usagers(usagers: Sequence[Usager]) -> None:
    """Tableau des usagers ; "Aucun usager." si la liste est vide."""
    if not usagers:
        afficher("Aucun usager.")
        return

    afficher(f"{'ID':>4}  {'NOM':<30}  MATRICULE")
    for usager in usagers:
        identifiant = usager.id if usager.id is not None else "-"
        afficher(f"{identifiant:>4}  {usager.nom:<30}  {usager.matricule}")


def afficher_incidents(incidents: Sequence[Incident]) -> None:
    """Tableau des incidents ; "Aucun incident." si la liste est vide."""
    if not incidents:
        afficher("Aucun incident.")
        return

    afficher(f"{'ID':>4}  {'POSTE':>5}  {'DESCRIPTION':<40}  SIGNALE LE")
    for incident in incidents:
        identifiant = incident.id if incident.id is not None else "-"
        signale = incident.signale_le.strftime("%d/%m/%Y %H:%M")
        afficher(f"{identifiant:>4}  {incident.poste_id:>5}  {incident.description:<40}  {signale}")
