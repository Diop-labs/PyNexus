"""Usager du centre. Champs FIGES ; validation a ecrire par C."""

from dataclasses import dataclass


@dataclass
class Usager:
    """Un etudiant autorise a utiliser les postes (matricule fictif, unique)."""

    nom: str
    matricule: str
    id: int | None = None

    def __post_init__(self) -> None:
        """TODO (C) : refuser un nom vide, un matricule mal forme, un id <= 0.

        Matricule : 3 a 20 caracteres parmi A-Z, 0-9 et tiret, mis en majuscules.
        Lever `DonneesInvalidesError`.
        """
