"""Controles communs aux modeles. Proprietaire : C.

Chaque fonction renvoie la valeur nettoyee ou leve `DonneesInvalidesError`.
"""

import re
from datetime import datetime
from enum import Enum

from centre_numerique.exceptions import DonneesInvalidesError

_MATRICULE = re.compile(r"[A-Z0-9-]{3,20}")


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


def exiger_matricule(valeur: str) -> str:
    """Nettoie et met en majuscules un matricule de 3 a 20 caracteres A-Z, 0-9 ou tiret."""
    nettoye = exiger_texte(valeur, "Le matricule", 20).upper()
    if _MATRICULE.fullmatch(nettoye) is None:
        raise DonneesInvalidesError(
            "Le matricule doit contenir 3 a 20 caracteres parmi A-Z, 0-9 et tiret."
        )
    return nettoye


def exiger_enum[E: Enum](valeur: object, enumeration: type[E], libelle: str) -> E:
    """Convertit `valeur` en membre de `enumeration`, ou leve `DonneesInvalidesError`."""
    try:
        return enumeration(valeur)
    except TypeError:
        raise DonneesInvalidesError(f"{libelle} inconnu : {valeur!r}.") from None
    except ValueError:
        raise DonneesInvalidesError(f"{libelle} inconnu : {valeur!r}.") from None
