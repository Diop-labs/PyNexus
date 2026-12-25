"""Import et export de fichiers CSV / JSON. Proprietaire : A. Signatures et FORMATS FIGES.

Formats CSV (UTF-8, 1re ligne = en-tetes, virgule, dates `AAAA-MM-JJ HH:MM`) :
- usagers.csv   : `matricule,nom`
- postes.csv    : `nom,statut[,adresse]`  (statut : `en_service` ou `en_panne`)
- sessions.csv  : `poste,matricule,debut,fin`   (poste = nom du poste ; fin vide = session ouverte)
- incidents.csv : `poste,description,signale_le,resolu_le`   (resolu_le vide = incident ouvert)

B genere des fichiers dans ces formats (`demo.py`) : A et B doivent donc s'y tenir a la lettre.
Une ligne fautive ne bloque jamais l'import : elle est ecartee et signalee (numero + raison).
"""

import csv
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from centre_numerique.exceptions import DonneesInvalidesError, DoublonError
from centre_numerique.models import Session
from centre_numerique.models.enums import StatutPoste
from centre_numerique.services import PosteService, UsagerService
from centre_numerique.services.poste_service import valider_adresse

FORMAT_DATE = "%Y-%m-%d %H:%M"


@dataclass
class RapportImport:
    """Bilan d'un import : lignes importees, et lignes rejetees avec leur numero et la raison."""

    importees: int = 0
    rejets: list[tuple[int, str]] = field(default_factory=list)
    """Couples (numero de ligne dans le fichier, raison). La ligne d'en-tetes est la ligne 1."""


def _lire_csv(chemin: Path, obligatoires: Sequence[str]) -> list[tuple[int, dict[str, str]]]:
    """Lit un CSV : renvoie (numero de ligne, valeurs). Verifie les en-tetes obligatoires."""
    try:
        with chemin.open(encoding="utf-8", newline="") as fichier:
            lecteur = csv.DictReader(fichier)
            manquantes = [nom for nom in obligatoires if nom not in (lecteur.fieldnames or [])]
            if manquantes:
                raise DonneesInvalidesError(f"En-tetes absentes : {', '.join(manquantes)}.")
            return [(numero, ligne) for numero, ligne in enumerate(lecteur, start=2)]
    except (OSError, UnicodeDecodeError) as erreur:
        raise DonneesInvalidesError(f"Fichier illisible : {chemin} ({erreur}).") from erreur


def _ligne_complete(ligne: dict[str, str]) -> bool:
    """Faux si la ligne a trop peu ou trop de colonnes par rapport aux en-tetes."""
    return None not in ligne and None not in ligne.values()


def importer_usagers(chemin: Path, service: UsagerService) -> RapportImport:
    """Importe `usagers.csv`. Matricule en double ou invalide : ligne rejetee.

    Raises:
        DonneesInvalidesError: fichier introuvable, ou en-tetes absentes ou incorrectes.
    """
    rapport = RapportImport()
    for numero, ligne in _lire_csv(chemin, ("matricule", "nom")):
        if not _ligne_complete(ligne):
            rapport.rejets.append((numero, "Nombre de colonnes incorrect."))
            continue
        try:
            service.inscrire(ligne["nom"], ligne["matricule"])
        except (DonneesInvalidesError, DoublonError) as erreur:
            rapport.rejets.append((numero, str(erreur)))
        else:
            rapport.importees += 1
    return rapport


def importer_postes(chemin: Path, service: PosteService) -> RapportImport:
    """Importe `postes.csv`. Nom en double, vide ou statut inconnu : ligne rejetee.

    La colonne `adresse` (facultative) donne au poste son adresse de ping ; une adresse
    invalide fait rejeter la ligne.
    Un poste importe `en_panne` recoit un incident ouvert "Importe en panne".

    Raises:
        DonneesInvalidesError: fichier introuvable, ou en-tetes absentes ou incorrectes.
    """
    rapport = RapportImport()
    for numero, ligne in _lire_csv(chemin, ("nom", "statut")):
        if not _ligne_complete(ligne):
            rapport.rejets.append((numero, "Nombre de colonnes incorrect."))
            continue
        try:
            statut = StatutPoste(ligne["statut"].strip())
            adresse = valider_adresse(ligne.get("adresse"))
            poste = service.ajouter_poste(ligne["nom"])
            if adresse and poste.id is not None:
                service.definir_adresse(poste.id, adresse)
            if statut is StatutPoste.EN_PANNE and poste.id is not None:
                service.declarer_panne(poste.id, "Importe en panne")
        except ValueError:
            rapport.rejets.append((numero, f"Statut inconnu : {ligne['statut']!r}."))
        except (DonneesInvalidesError, DoublonError) as erreur:
            rapport.rejets.append((numero, str(erreur)))
        else:
            rapport.importees += 1
    return rapport


def _texte_date(valeur: datetime | None) -> str:
    """Date au format du projet ; chaine vide pour None."""
    return "" if valeur is None else valeur.strftime(FORMAT_DATE)


def exporter_sessions_csv(sessions: Sequence[Session], chemin: Path) -> Path:
    """Ecrit `poste_id,usager_id,debut,fin` (fin vide si ouverte) ; renvoie `chemin`.

    Cree le dossier parent si besoin.
    """
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("w", encoding="utf-8", newline="") as fichier:
        ecrivain = csv.writer(fichier)
        ecrivain.writerow(["poste_id", "usager_id", "debut", "fin"])
        for s in sessions:
            ecrivain.writerow([s.poste_id, s.usager_id, _texte_date(s.debut), _texte_date(s.fin)])
    return chemin


def _en_json(valeur: object) -> str:
    """Convertit les dates pour `json.dump` ; refuse les autres types inconnus."""
    if isinstance(valeur, datetime):
        return valeur.strftime(FORMAT_DATE)
    raise TypeError(f"Valeur non exportable en JSON : {valeur!r}")


def exporter_json(donnees: Mapping[str, object], chemin: Path) -> Path:
    """Ecrit `donnees` en JSON indente (dates `AAAA-MM-JJ HH:MM`) ; renvoie `chemin`."""
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("w", encoding="utf-8") as fichier:
        json.dump(donnees, fichier, indent=2, ensure_ascii=False, default=_en_json)
    return chemin
