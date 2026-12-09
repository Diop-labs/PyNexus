"""Jeu de donnees d'essai fictif, deterministe, ecrit aux formats CSV figes.

Lance par `uv run centre-numerique-donnees`. Les sessions respectent les regles du centre :
pas de chevauchement par poste ou par usager, duree de 2 h au plus, quota hebdomadaire de 10 h,
et aucune session sur un poste en panne.
"""

import argparse
import csv
import random
from collections.abc import Iterable, Sequence
from datetime import datetime, timedelta
from pathlib import Path

from centre_numerique.config import QUOTA_HEBDO

_PRENOMS = (
    "Aminata",
    "Ibrahim",
    "Fatouma",
    "Moussa",
    "Aichatou",
    "Oumarou",
    "Hadiza",
    "Souleymane",
    "Mariam",
    "Abdoulaye",
    "Ramatou",
    "Issoufou",
)
_NOMS = (
    "Diallo",
    "Maiga",
    "Traore",
    "Adamou",
    "Garba",
    "Boubacar",
    "Sani",
    "Ousmane",
    "Hama",
    "Coulibaly",
    "Issa",
    "Souley",
)
_SLOTS = ((8, 10), (10, 12), (13, 15), (15, 17))
_LUNDI = datetime(2026, 10, 5)  # un lundi
_SEMAINES = 3


def _format_date(instant: datetime) -> str:
    """Formate une date au format CSV fige `AAAA-MM-JJ HH:MM`."""
    return instant.strftime("%Y-%m-%d %H:%M")


def _creer_usagers(nombre: int) -> list[tuple[str, str]]:
    """Cree des usagers fictifs avec des matricules et des noms varies."""
    usagers: list[tuple[str, str]] = []
    for index in range(1, nombre + 1):
        prenom = _PRENOMS[(index - 1) % len(_PRENOMS)]
        nom = _NOMS[((index - 1) // len(_PRENOMS) + index - 1) % len(_NOMS)]
        usagers.append((f"ETU{index:03d}", f"{prenom} {nom}"))
    return usagers


def _creer_postes(nombre: int) -> list[tuple[str, str, str]]:
    """Cree des postes fictifs ; les deux derniers sont en panne."""
    postes: list[tuple[str, str, str]] = []
    for index in range(1, nombre + 1):
        statut = "en_panne" if index > nombre - 2 else "en_service"
        postes.append((f"PC-{index:02d}", statut, f"192.0.2.{index}"))
    return postes


def _creer_sessions(
    usagers: Sequence[tuple[str, str]],
    postes: Sequence[tuple[str, str, str]],
    rng: random.Random,
) -> list[tuple[str, str, str, str]]:
    """Cree des sessions sans conflit, en respectant la duree et le quota hebdomadaire."""
    serviced = [nom for nom, statut, _ in postes if statut == "en_service"]
    ordre = list(serviced)
    rng.shuffle(ordre)
    quota_heures = int(QUOTA_HEBDO / timedelta(hours=1))
    duree_heures = 2
    sessions: list[tuple[str, str, str, str]] = []
    position = 0
    for semaine in range(_SEMAINES):
        usage: dict[str, int] = {matricule: 0 for matricule, _ in usagers}
        for jour in range(5):
            for heure_debut, heure_fin in _SLOTS:
                choisis: list[str] = []
                essais = 0
                while len(choisis) < len(ordre) and essais < len(usagers):
                    matricule, _ = usagers[position % len(usagers)]
                    position += 1
                    essais += 1
                    if usage[matricule] + duree_heures <= quota_heures and matricule not in choisis:
                        choisis.append(matricule)
                        usage[matricule] += duree_heures
                for poste, matricule in zip(ordre, choisis, strict=False):
                    debut = _LUNDI + timedelta(weeks=semaine, days=jour, hours=heure_debut)
                    fin = _LUNDI + timedelta(weeks=semaine, days=jour, hours=heure_fin)
                    sessions.append((poste, matricule, _format_date(debut), _format_date(fin)))
    return sessions


def _creer_incidents(
    postes: Sequence[tuple[str, str, str]],
) -> list[tuple[str, str, str, str]]:
    """Cree des incidents : un ouvert par poste en panne, deux resolus sur des postes sains."""
    incidents: list[tuple[str, str, str, str]] = []
    for nom, statut, _ in postes:
        if statut == "en_panne":
            signale = _LUNDI + timedelta(days=1, hours=9)
            incidents.append((nom, "Ecran ne s'allume plus.", _format_date(signale), ""))
    sains = [nom for nom, statut, _ in postes if statut == "en_service"]
    for nom in sains[:2]:
        signale = _LUNDI + timedelta(days=2, hours=14)
        resolu = signale + timedelta(hours=2)
        incidents.append((nom, "Clavier defaillant.", _format_date(signale), _format_date(resolu)))
    return incidents


def _usagers_fautifs() -> list[tuple[str, str]]:
    """Quelques lignes volontairement faultives pour montrer les rejets de l'import."""
    return [
        ("ETU900", "Usager Valide"),
        ("ETU901", ""),
        ("AB", "Matricule Trop Court"),
        ("ETU 902", "Matricule Avec Espace"),
        ("ETU903", ""),
    ]


def _ecrire_csv(chemin: Path, entetes: Sequence[str], lignes: Iterable[Sequence[str]]) -> int:
    """Ecrit un CSV UTF-8 et renvoie le nombre de lignes de donnees."""
    with chemin.open("w", encoding="utf-8", newline="") as fichier:
        ecrivain = csv.writer(fichier)
        ecrivain.writerow(entetes)
        nombre = 0
        for ligne in lignes:
            ecrivain.writerow(ligne)
            nombre += 1
    return nombre


def generer(dossier: Path, graine: int = 2026) -> dict[str, int]:
    """Ecrit les CSV dans `dossier` (cree si besoin) et renvoie le nombre de lignes."""
    dossier.mkdir(parents=True, exist_ok=True)
    rng = random.Random(graine)
    usagers = _creer_usagers(45)
    postes = _creer_postes(12)
    sessions = _creer_sessions(usagers, postes, rng)
    incidents = _creer_incidents(postes)
    fautifs = _usagers_fautifs()
    return {
        "usagers": _ecrire_csv(dossier / "usagers.csv", ("matricule", "nom"), usagers),
        "postes": _ecrire_csv(dossier / "postes.csv", ("nom", "statut", "adresse"), postes),
        "sessions": _ecrire_csv(
            dossier / "sessions.csv", ("poste", "matricule", "debut", "fin"), sessions
        ),
        "incidents": _ecrire_csv(
            dossier / "incidents.csv",
            ("poste", "description", "signale_le", "resolu_le"),
            incidents,
        ),
        "usagers_fautifs": _ecrire_csv(
            dossier / "usagers_fautifs.csv", ("matricule", "nom"), fautifs
        ),
    }


def main(argv: Sequence[str] | None = None) -> int:
    """Point d'entree : `--sortie` et `--graine`. Renvoie 0."""
    parseur = argparse.ArgumentParser(description="Genere les donnees d'essai du centre.")
    parseur.add_argument(
        "--sortie", type=Path, default=Path("donnees"), help="dossier de destination"
    )
    parseur.add_argument("--graine", type=int, default=2026, help="graine du generateur")
    arguments = parseur.parse_args(argv)
    compteurs = generer(arguments.sortie, arguments.graine)
    for nom, nombre in compteurs.items():
        print(f"{nom}: {nombre}")
    return 0
