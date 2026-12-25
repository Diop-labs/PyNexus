"""Usager du centre. Champs FIGES ; validation a ecrire par C."""

from dataclasses import dataclass

from centre_numerique.models._validation import (
    exiger_identifiant,
    exiger_matricule,
    exiger_texte,
)


@dataclass
class Usager:
    """Un etudiant autorise a utiliser les postes (matricule fictif, unique)."""

    nom: str
    matricule: str
    id: int | None = None

    def __post_init__(self) -> None:
        """Nettoie les textes, normalise le matricule et valide l'identifiant."""
        self.nom = exiger_texte(self.nom, "Le nom de l'usager")
        self.matricule = exiger_matricule(self.matricule)
        if self.id is not None:
            exiger_identifiant(self.id, "L'identifiant de l'usager")
