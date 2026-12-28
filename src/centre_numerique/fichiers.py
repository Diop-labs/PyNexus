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

from centre_numerique.exceptions import (
    DonneesInvalidesError,
    DoublonError,
    DureeMaxDepasseeError,
)
from centre_numerique.models import Session
from centre_numerique.models.enums import StatutPoste
from centre_numerique.services import PosteService, UsagerService
from centre_numerique.services.poste_service import valider_adresse
from centre_numerique.storage import Stockage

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


def _lire_date(texte: str) -> datetime | None:
    """Lit `AAAA-MM-JJ HH:MM` ; texte vide : None. Format incorrect : DonneesInvalidesError."""
    texte = texte.strip()
    if not texte:
        return None
    try:
        return datetime.strptime(texte, FORMAT_DATE)
    except ValueError:
        raise DonneesInvalidesError(f"Date incorrecte : {texte!r} (AAAA-MM-JJ HH:MM).") from None


def importer_sessions(chemin: Path, stockage: Stockage) -> RapportImport:
    """Importe `sessions.csv` (historique) : les sessions alimentent les statistiques.

    Les postes et usagers doivent exister (importer d'abord `postes.csv` et `usagers.csv`).
    Sont rejetees : poste ou matricule inconnu, date incorrecte, fin avant le debut, duree
    superieure a 2 h, session deja presente (meme poste, usager et debut), session ouverte
    alors que le poste ou l'usager en a deja une.

    Raises:
        DonneesInvalidesError: fichier introuvable, ou en-tetes absentes ou incorrectes.
    """
    rapport = RapportImport()
    postes = {p.nom.casefold(): p for p in stockage.lister_postes()}
    usagers = {u.matricule: u for u in stockage.lister_usagers()}
    connues = {(s.poste_id, s.usager_id, s.debut) for s in stockage.lister_sessions()}
    for numero, ligne in _lire_csv(chemin, ("poste", "matricule", "debut", "fin")):
        if not _ligne_complete(ligne):
            rapport.rejets.append((numero, "Nombre de colonnes incorrect."))
            continue
        poste = postes.get(ligne["poste"].strip().casefold())
        usager = usagers.get(ligne["matricule"].strip())
        if poste is None or poste.id is None:
            rapport.rejets.append((numero, f"Poste inconnu : {ligne['poste']!r}."))
            continue
        if usager is None or usager.id is None:
            rapport.rejets.append((numero, f"Matricule inconnu : {ligne['matricule']!r}."))
            continue
        try:
            debut = _lire_date(ligne["debut"])
            if debut is None:
                raise DonneesInvalidesError("Date de debut manquante.")
            session = Session(poste.id, usager.id, debut, _lire_date(ligne["fin"]))
            cle = (poste.id, usager.id, debut)
            if cle in connues:
                raise DoublonError("Session deja presente.")
            if session.est_ouverte and (
                stockage.session_ouverte_du_poste(poste.id)
                or stockage.session_ouverte_de_usager(usager.id)
            ):
                raise DonneesInvalidesError("Poste ou usager deja en session ouverte.")
            stockage.ajouter_session(session)
        except (DonneesInvalidesError, DoublonError, DureeMaxDepasseeError) as erreur:
            rapport.rejets.append((numero, str(erreur)))
        else:
            connues.add(cle)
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
