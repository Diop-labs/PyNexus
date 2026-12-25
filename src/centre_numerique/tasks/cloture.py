"""Tache automatique du soir. Proprietaire : A.

Lancee par `uv run centre-numerique-cloture` (ou par le planificateur du systeme) :
cloture les sessions oubliees, ecrit le rapport du jour, journalise avec `logging`.
Codes de retour : 0 = tout s'est bien passe, 1 = erreur metier, 2 = mauvais arguments/config.
"""

import argparse
import logging
import os
from collections.abc import Sequence
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

from centre_numerique.config import DUREE_MAX_SESSION
from centre_numerique.exceptions import CentreNumeriqueError, ConfigurationError
from centre_numerique.models import Incident, Session
from centre_numerique.services import SessionService
from centre_numerique.storage import creer_stockage
from centre_numerique.utils import maintenant

journal = logging.getLogger("centre_numerique.cloture")


def construire_parseur() -> argparse.ArgumentParser:
    """Options `--sortie` (dossier du rapport), `--verbeux`, `--a-blanc` (simulation)."""
    parseur = argparse.ArgumentParser(
        prog="centre-numerique-cloture", description="Cloture les sessions oubliees."
    )
    parseur.add_argument("--sortie", type=Path, default=Path("rapports"), help="dossier du rapport")
    parseur.add_argument("--verbeux", action="store_true", help="journal detaille")
    parseur.add_argument("--a-blanc", action="store_true", help="simule sans rien modifier")
    return parseur


def rapport_du_jour(cloturees: Sequence[Session], incidents: Sequence[Incident]) -> str:
    """Texte du rapport : sessions cloturees (nombre, duree) et pannes ouvertes."""
    total = sum((s.duree() for s in cloturees), timedelta(0))
    lignes = [
        "Rapport du jour",
        f"Sessions cloturees : {len(cloturees)}",
        f"Duree totale : {int(total.total_seconds() // 60)} min",
        f"Pannes ouvertes : {len(incidents)}",
    ]
    lignes += [f"- poste {i.poste_id} : {i.description}" for i in incidents]
    return "\n".join(lignes) + "\n"


def main(argv: Sequence[str] | None = None) -> int:
    """Point d'entree. `argv` None = arguments de la ligne de commande."""
    try:
        options = construire_parseur().parse_args(argv)
    except SystemExit as sortie:
        return 0 if sortie.code in (0, None) else 2
    logging.basicConfig(level=logging.DEBUG if options.verbeux else logging.INFO)
    try:
        stockage = creer_stockage(os.environ)
        if options.a_blanc:
            fin = maintenant()
            cloturees = [
                replace(s, fin=min(fin, s.debut + DUREE_MAX_SESSION))
                for s in stockage.sessions_ouvertes()
            ]
        else:
            cloturees = SessionService(stockage).cloturer_sessions_oubliees()
        texte = rapport_du_jour(cloturees, stockage.lister_incidents(non_resolus_seulement=True))
        journal.info("%d session(s) cloturee(s)", len(cloturees))
        if options.a_blanc:
            print(texte)
        else:
            options.sortie.mkdir(parents=True, exist_ok=True)
            fichier = options.sortie / f"rapport-{maintenant():%Y-%m-%d}.txt"
            fichier.write_text(texte, encoding="utf-8")
            journal.info("Rapport ecrit : %s", fichier)
    except ConfigurationError as erreur:
        journal.error("Configuration invalide : %s", erreur)
        return 2
    except (CentreNumeriqueError, OSError) as erreur:
        journal.error("Echec : %s", erreur)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
