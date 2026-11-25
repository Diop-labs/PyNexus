"""Import et export de fichiers CSV / JSON. A ECRIRE PAR A. Signatures et FORMATS FIGES.

Formats CSV (UTF-8, 1re ligne = en-tetes, virgule, dates `AAAA-MM-JJ HH:MM`) :
- usagers.csv   : `matricule,nom`
- postes.csv    : `nom,statut[,adresse]`  (statut : `en_service` ou `en_panne`)
- sessions.csv  : `poste,matricule,debut,fin`   (poste = nom du poste ; fin vide = session ouverte)
- incidents.csv : `poste,description,signale_le,resolu_le`   (resolu_le vide = incident ouvert)

B genere des fichiers dans ces formats (`demo.py`) : A et B doivent donc s'y tenir a la lettre.
Une ligne fautive ne bloque jamais l'import : elle est ecartee et signalee (numero + raison).
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path

from centre_numerique.models import Session
from centre_numerique.services import PosteService, UsagerService


@dataclass
class RapportImport:
    """Bilan d'un import : lignes importees, et lignes rejetees avec leur numero et la raison."""

    importees: int = 0
    rejets: list[tuple[int, str]] = field(default_factory=list)
    """Couples (numero de ligne dans le fichier, raison). La ligne d'en-tetes est la ligne 1."""


def importer_usagers(chemin: Path, service: UsagerService) -> RapportImport:
    """TODO (A) : importe `usagers.csv`. Matricule en double ou invalide : ligne rejetee.

    Raises:
        DonneesInvalidesError: fichier introuvable, ou en-tetes absentes ou incorrectes.
    """
    raise NotImplementedError


def importer_postes(chemin: Path, service: PosteService) -> RapportImport:
    """TODO (A) : importe `postes.csv`. Nom en double, vide ou statut inconnu : ligne rejetee.

    Raises:
        DonneesInvalidesError: fichier introuvable, ou en-tetes absentes ou incorrectes.
    """
    raise NotImplementedError


def exporter_sessions_csv(sessions: Sequence[Session], chemin: Path) -> Path:
    """TODO (A) : ecrit `poste_id,usager_id,debut,fin` (fin vide si ouverte) ; renvoie `chemin`.

    Cree le dossier parent si besoin.
    """
    raise NotImplementedError


def exporter_json(donnees: Mapping[str, object], chemin: Path) -> Path:
    """TODO (A) : ecrit `donnees` en JSON indente (dates `AAAA-MM-JJ HH:MM`) ; renvoie `chemin`."""
    raise NotImplementedError
