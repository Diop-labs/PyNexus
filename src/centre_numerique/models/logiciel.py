"""Logiciel installe sur des postes (extension C). Champs FIGES ; validation a ecrire par C."""

from dataclasses import dataclass


@dataclass
class Logiciel:
    """Un logiciel et sa version. Le couple (nom, version) est unique."""

    nom: str
    version: str
    id: int | None = None

    def __post_init__(self) -> None:
        """TODO (C) : refuser un nom ou une version vides, un id <= 0.

        Nettoyer les textes (`strip`). Lever `DonneesInvalidesError`.
        """
