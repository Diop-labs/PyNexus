# Centre numérique — Sujet 8

Projet intégrateur de Programmation Python (Université Islamique du Niger, Bachelor 3, 2026-2027).

**Membres du groupe :** A — wraith_c · B — Vatra · C — Sidi

> **État du dépôt** : squelette v3. Les contrats entre les trois parties sont figés ; le code de
> chaque partie reste à écrire. **Lire d'abord [`TACHES_PAR_MEMBRE.txt`](TACHES_PAR_MEMBRE.txt).**
> Ce README décrit le projet tel qu'il est : les éléments marqués 🚧 restent à faire, et chacun
> met à jour les lignes de sa part (retirer le 🚧 quand c'est fini).

## 1. Le service géré

Le centre numérique met des postes de travail à la disposition des étudiants, par sessions de
durée limitée (2 h maximum). L'application suit les postes, les usagers, les sessions et les
pannes. Elle refuse les opérations incohérentes (poste déjà pris, quota dépassé, poste en panne),
produit des statistiques d'occupation avec graphiques, et une tâche automatique clôture chaque
soir les sessions oubliées et rédige le rapport du jour. Trois extensions : réservation d'un
poste, ping des postes, inventaire des logiciels. Toutes les données sont fictives.

## 2. Installation et lancement

```bash
git clone <adresse-du-depot>
cd centre-numerique
uv sync                              # installe Python 3.14 et les dépendances
uv run centre-numerique-donnees      # fabrique les CSV d'essai dans donnees/        🚧
uv run centre-numerique              # lance le menu                                  🚧
uv run centre-numerique-cloture      # tâche automatique du soir                      🚧
uv run pytest --cov                  # tests et couverture
uv run ruff check . && uv run ruff format --check . && uv run mypy
```

| Variable d'environnement | Valeurs | Rôle |
|---|---|---|
| `CENTRE_NUMERIQUE_BASE` | `memoire` (défaut), `sqlite` 🚧, `postgresql` 🚧 | choix du stockage |
| `CENTRE_NUMERIQUE_DSN` | chemin du fichier SQLite, ou adresse PostgreSQL | connexion |

Options de la tâche automatique : 🚧 _(à documenter ici par A : arguments, journal, codes de retour)_.

## 3. Fonctions

| Fonction | État |
|---|---|
| Postes : ajouter, lister, rechercher, renommer | 🚧 (C) |
| Usagers : inscrire, lister, rechercher, modifier | 🚧 (C) |
| Sessions : ouvrir, clôturer, lister les ouvertes | 🚧 (A) |
| Pannes : déclarer, résoudre, lister les incidents ouverts | 🚧 (C) |
| Import CSV (lignes fautives signalées), export CSV / JSON | 🚧 (A) |
| Statistiques et 2 graphiques | 🚧 (C) |
| Tâche automatique du soir | 🚧 (A) |
| Extension — réservation d'un poste | 🚧 (A) |
| Extension — ping des postes (mode simulé hors ligne) | 🚧 (B) |
| Extension — inventaire des logiciels | 🚧 (C) |

## 4. Règles de gestion

1. Un poste n'a qu'une session ouverte à la fois. _(`PosteOccupeError`)_ 🚧
2. Un usager n'a qu'une session ouverte à la fois. _(`UsagerDejaConnecteError`)_ 🚧
3. Un poste déclaré en panne ne peut pas être attribué. _(`PosteEnPanneError`)_ 🚧
4. Une session ne dépasse pas 2 heures. _(`DureeMaxDepasseeError`)_ 🚧
5. Un usager ne dépasse pas 10 heures par semaine (lundi 00:00 → lundi suivant), sessions
   ouvertes comprises. _(`QuotaDepasseError`)_ 🚧

## 5. Organisation du code

```
src/centre_numerique/
├── exceptions.py, config.py, utils.py     erreurs, constantes, horloge injectable
├── models/                                classes du domaine (aucun print, input ni SQL)
├── storage/                               contrat Stockage, mémoire (fourni), SQLite, PostgreSQL
├── services/                              règles de gestion : un service par thème
├── fichiers.py, statistiques.py           import/export, statistiques
├── affichage.py, main.py                  écran et menu
├── tasks/cloture.py                       tâche automatique du soir
└── demo.py                                données d'essai fictives
```

Les dépendances vont toujours vers le bas ; `tests/test_architecture.py` le vérifie.
Schéma de base et choix de conception : [CONCEPTION.md](CONCEPTION.md).

## 6. Tests

`uv run pytest --cov`. Les tests n'utilisent que des fichiers et bases temporaires.
🚧 _Nombre de tests et couverture finale à indiquer ici avant le tag._

## 7. Répartition du travail

| Membre | Responsabilités |
|---|---|
| **A** wraith_c | `Session`, `SessionService`, tâche de clôture, import/export, extension réservation |
| **B** Vatra | SQLite, PostgreSQL, données d'essai, extension ping |
| **C** Sidi | modèles `Poste`/`Usager`/`Incident`, services annexes, statistiques, menu, extension inventaire |

## 8. Limites connues et extensions

🚧 _À remplir à la fin : ce qui ne marche pas, ce qui pourrait être ajouté._
