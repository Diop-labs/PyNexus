"""Garde-fous d'architecture : le cahier des charges devient un test."""

import ast
import re
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parent.parent / "src" / "centre_numerique"
FICHIERS = sorted(RACINE.rglob("*.py"))

# Couche -> couches qu'elle a le droit d'importer. Les dependances vont toujours vers le bas.
BASE = {"exceptions", "config", "utils"}
AUTORISE: dict[str, set[str]] = {
    "exceptions": set(),
    "config": set(),
    "utils": set(),
    "models": BASE,
    "storage": BASE | {"models"},
    "services": BASE | {"models", "storage"},
    "statistiques": BASE | {"models"},
    "affichage": BASE | {"models"},
    "fichiers": BASE | {"models", "storage", "services"},
    "tasks": BASE | {"models", "storage", "services", "fichiers", "statistiques"},
    "demo": BASE,
    "main": BASE | {"models", "storage", "services", "affichage", "statistiques", "fichiers"},
}


def _couche(chemin: Path) -> str:
    relatif = chemin.relative_to(RACINE)
    return relatif.parts[0].removesuffix(".py")


def _arbre(chemin: Path) -> ast.Module:
    return ast.parse(chemin.read_text(encoding="utf-8"))


def _couches_importees(arbre: ast.Module) -> set[str]:
    trouvees: set[str] = set()
    for noeud in ast.walk(arbre):
        if isinstance(noeud, ast.ImportFrom) and noeud.module:
            morceaux = noeud.module.split(".")
            if morceaux[0] == "centre_numerique" and len(morceaux) > 1:
                trouvees.add(morceaux[1])
            elif morceaux[0] == "centre_numerique":
                trouvees.update(alias.name for alias in noeud.names)
        elif isinstance(noeud, ast.Import):
            for alias in noeud.names:
                morceaux = alias.name.split(".")
                if morceaux[0] == "centre_numerique" and len(morceaux) > 1:
                    trouvees.add(morceaux[1])
    return trouvees


@pytest.mark.parametrize("chemin", FICHIERS, ids=lambda c: str(c.relative_to(RACINE)))
def test_les_imports_vont_toujours_vers_le_bas(chemin: Path) -> None:
    couche = _couche(chemin)
    if couche == "__init__":
        return
    assert couche in AUTORISE, f"Couche {couche!r} inconnue : l'ajouter a AUTORISE."
    interdits = _couches_importees(_arbre(chemin)) - AUTORISE[couche] - {couche}
    assert not interdits, f"{couche} n'a pas le droit d'importer {sorted(interdits)}"


@pytest.mark.parametrize(
    "chemin", [f for f in FICHIERS if _couche(f) == "models"], ids=lambda c: c.name
)
def test_le_domaine_ne_contient_ni_print_ni_input_ni_sql(chemin: Path) -> None:
    arbre = _arbre(chemin)
    appels = {
        noeud.func.id
        for noeud in ast.walk(arbre)
        if isinstance(noeud, ast.Call) and isinstance(noeud.func, ast.Name)
    }
    assert not appels & {"print", "input"}
    modules = {n.module or "" for n in ast.walk(arbre) if isinstance(n, ast.ImportFrom)} | {
        a.name for n in ast.walk(arbre) if isinstance(n, ast.Import) for a in n.names
    }
    assert not {m.split(".")[0] for m in modules} & {"sqlite3", "psycopg"}


_MOT_SQL = re.compile(r"\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER)\b")


@pytest.mark.parametrize("chemin", FICHIERS, ids=lambda c: str(c.relative_to(RACINE)))
def test_aucune_f_string_ne_contient_de_sql(chemin: Path) -> None:
    for noeud in ast.walk(_arbre(chemin)):
        if isinstance(noeud, ast.JoinedStr):
            morceaux = "".join(
                v.value
                for v in noeud.values
                if isinstance(v, ast.Constant) and isinstance(v.value, str)
            )
            assert not _MOT_SQL.search(morceaux), f"SQL dans une f-string ligne {noeud.lineno}"
