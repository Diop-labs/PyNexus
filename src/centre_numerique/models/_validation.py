"""Controles communs aux modeles. Proprietaire : C.

Chaque fonction renvoie la valeur nettoyee ou leve `DonneesInvalidesError`.
"""

from datetime import datetime

from centre_numerique.exceptions import DonneesInvalidesError


def exiger_texte(valeur: str, libelle: str, longueur_max: int = 100) -> str:
    """Renvoie `valeur` sans espaces autour ; refuse un texte vide ou trop long."""
    if not isinstance(valeur, str):
        raise DonneesInvalidesError(f"{libelle} doit etre un texte.")
    nettoye = valeur.strip()
    if not nettoye:
        raise DonneesInvalidesError(f"{libelle} ne peut pas etre vide.")
    if len(nettoye) > longueur_max:
        raise DonneesInvalidesError(f"{libelle} depasse {longueur_max} caracteres.")
    return nettoye


def exiger_identifiant(valeur: int, libelle: str) -> int:
    """Refuse un identifiant qui n'est pas un entier strictement positif."""
    if isinstance(valeur, bool) or not isinstance(valeur, int) or valeur <= 0:
        raise DonneesInvalidesError(f"{libelle} doit etre un entier positif.")
    return valeur


def exiger_date_naive(valeur: datetime, libelle: str) -> datetime:
    """Refuse une valeur qui n'est pas une date-heure locale (sans fuseau)."""
    if not isinstance(valeur, datetime) or valeur.tzinfo is not None:
        raise DonneesInvalidesError(f"{libelle} doit etre une date-heure locale (sans fuseau).")
    return valeur
