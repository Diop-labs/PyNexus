"""Logiciel installe sur des postes (extension C). Champs FIGES ; validation a ecrire par C."""

from dataclasses import dataclass

from centre_numerique.models._validation import exiger_identifiant, exiger_texte


@dataclass
class Logiciel:
    """Un logiciel et sa version. Le couple (nom, version) est unique."""

    nom: str
    version: str
    id: int | None = None

    def __post_init__(self) -> None:
        """Nettoie le nom et la version, puis valide l'identifiant."""
        self.nom = exiger_texte(self.nom, "Le nom du logiciel")
        self.version = exiger_texte(self.version, "La version du logiciel")
        if self.id is not None:
            exiger_identifiant(self.id, "L'identifiant du logiciel")
