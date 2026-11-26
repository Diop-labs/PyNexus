"""Poste de travail. Champs FIGES ; validation a ecrire par C."""

from dataclasses import dataclass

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
        """TODO (C) : refuser un nom vide ou trop long (50), un statut inconnu, un id <= 0.

        Nettoyer le nom (`strip`). Lever `DonneesInvalidesError`. Aide : `models/_validation.py`.
        """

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
