"""Poste de travail. Champs FIGES ; validation a ecrire par C."""

from dataclasses import dataclass

from centre_numerique.exceptions import DonneesInvalidesError
from centre_numerique.models._validation import exiger_enum, exiger_identifiant, exiger_texte
from centre_numerique.models.enums import StatutPoste


@dataclass
class Poste:
    """Un poste de travail du centre numerique.

    `adresse` (IP ou nom d'hote, facultative) sert au ping des postes (extension B).
    """

    nom: str
    statut: StatutPoste = StatutPoste.EN_SERVICE
    adresse: str | None = None
    id: int | None = None

    def __post_init__(self) -> None:
        """Nettoie les textes et valide le statut et l'identifiant."""
        self.nom = exiger_texte(self.nom, "Le nom du poste", 50)
        self.statut = exiger_enum(self.statut, StatutPoste, "Statut de poste")
        if self.adresse is not None:
            if not isinstance(self.adresse, str):
                raise DonneesInvalidesError("L'adresse du poste doit etre un texte.")
            self.adresse = self.adresse.strip() or None
        if self.id is not None:
            exiger_identifiant(self.id, "L'identifiant du poste")

    @property
    def est_en_panne(self) -> bool:
        """Vrai si le poste est declare en panne (donc non attribuable)."""
        return self.statut is StatutPoste.EN_PANNE

    def declarer_en_panne(self) -> None:
        """Passe le poste en panne."""
        self.statut = StatutPoste.EN_PANNE

    def remettre_en_service(self) -> None:
        """Remet le poste en service."""
        self.statut = StatutPoste.EN_SERVICE
