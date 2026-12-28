# Centre numérique — Sujet 8

Projet intégrateur de Programmation Python (Université Islamique du Niger, Bachelor 3, 2026-2027).

**Membres du groupe :** A — wraith_c · B — Vatra · C — Sidi

> **État du dépôt** : version 1.0. Toutes les fonctions du cahier des charges et les trois
> extensions sont réalisées. Décisions de conception : [CONCEPTION.md](CONCEPTION.md) ; schémas :
> [`docs/diagrammes.md`](docs/diagrammes.md).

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
uv run centre-numerique-donnees      # fabrique les CSV d'essai dans donnees/
uv run centre-numerique              # lance le menu (base SQLite `donnees/centre.db`, créée au premier lancement)
uv run centre-numerique-cloture      # tâche automatique du soir
uv run pytest --cov                  # tests et couverture (80 % minimum exigé)
uv run ruff check . && uv run ruff format --check . && uv run mypy
```

| Variable d'environnement | Valeurs | Rôle |
|---|---|---|
| `CENTRE_NUMERIQUE_BASE` | `sqlite` (défaut), `memoire`, `postgresql` | choix du stockage |
| `CENTRE_NUMERIQUE_DSN` | chemin du fichier SQLite (défaut `donnees/centre.db`), ou adresse PostgreSQL | connexion |
| `CENTRE_NUMERIQUE_PING` | `reel` (vrai `ping` du système) ; sinon ping simulé | mode du ping |

Par défaut l'historique survit entre deux lancements. Pour une base volatile (essais) :

```bash
export CENTRE_NUMERIQUE_BASE=memoire
```

Pour choisir le fichier SQLite ou utiliser PostgreSQL :

```bash
export CENTRE_NUMERIQUE_BASE=sqlite
export CENTRE_NUMERIQUE_DSN=donnees/centre.db
uv run centre-numerique
```

Le menu efface l'écran à chaque changement de menu et attend une touche après chaque action
(il faut un terminal moderne : Windows Terminal, PowerShell, ou tout terminal Linux/macOS).
Pour essayer l'import : `uv run centre-numerique-donnees`, puis menu 9 → importer
`donnees/usagers.csv` et `donnees/postes.csv`. Les exports vont dans `exports/`.

**Tâche automatique du soir** (`uv run centre-numerique-cloture`) : clôture les sessions
oubliées (fin plafonnée à début + 2 h) et écrit `rapport-AAAA-MM-JJ.txt`.

| Option | Effet |
|---|---|
| `--sortie DOSSIER` | dossier du rapport (défaut `rapports/`) |
| `--verbeux` | journal détaillé |
| `--a-blanc` | simule : affiche le bilan sans rien modifier ni écrire |

Codes de retour : `0` succès, `1` erreur d'exécution, `2` mauvais argument ou mauvaise
configuration. Elle lit la même variable `CENTRE_NUMERIQUE_BASE` : elle n'a de sens qu'avec une
base persistante (`sqlite`, le défaut, ou `postgresql`).

Tests PostgreSQL : sautés tant que `CENTRE_NUMERIQUE_DSN` est absente ; pour les lancer,
exporter une chaîne de connexion vers une base **jetable** (les tables y sont supprimées).

## 3. Fonctions

| Fonction | État |
|---|---|
| Postes : ajouter, lister, rechercher, renommer | ✅ (C) |
| Usagers : inscrire, lister, rechercher, modifier | ✅ (C) |
| Sessions : ouvrir, clôturer, lister les ouvertes | ✅ (A) |
| Pannes : déclarer, résoudre, lister les incidents ouverts | ✅ (C) |
| Import CSV (lignes fautives signalées), export CSV / JSON | ✅ (A) |
| Statistiques et 2 graphiques | ✅ (C) |
| Tâche automatique du soir | ✅ (A) |
| Extension — réservation d'un poste | ✅ (A) |
| Extension — ping des postes (mode simulé hors ligne) | ✅ (B) |
| Extension — inventaire des logiciels | ✅ (C) |

## 4. Règles de gestion

1. Un poste n'a qu'une session ouverte à la fois. _(`PosteOccupeError`)_
2. Un usager n'a qu'une session ouverte à la fois. _(`UsagerDejaConnecteError`)_
3. Un poste déclaré en panne ne peut pas être attribué. _(`PosteEnPanneError`)_
4. Une session ne dépasse pas 2 heures. _(`DureeMaxDepasseeError`)_
5. Un usager ne dépasse pas 10 heures par semaine (lundi 00:00 → lundi suivant), sessions
   ouvertes comprises. _(`QuotaDepasseError`)_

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
343 tests s'exécutent sans configuration (plus de 430 avec PostgreSQL : les tests de contrat tournent sur
chaque stockage). La couverture dépasse le minimum de 80 % imposé par `fail_under` dans
`pyproject.toml` (valeur exacte : `uv run pytest --cov`).

## 7. Répartition du travail

| Membre | Responsabilités |
|---|---|
| **A** wraith_c | `Session`, `SessionService`, tâche de clôture, import/export, extension réservation |
| **B** Vatra | SQLite, PostgreSQL, données d'essai (`demo.py`), extension ping |
| **C** Sidi | modèles `Poste`/`Usager`/`Incident`, services annexes, statistiques, menu, extension inventaire |

## 8. Limites connues et extensions

- Le ping réel dépend de la commande `ping` du système et d'un réseau ; la démo utilise le ping
  simulé (déterministe).
- Le menu est en mode texte : l'effacement d'écran suppose un terminal qui comprend les codes ANSI.
- Les réservations ne déclenchent pas d'ouverture automatique de session.
- La tâche du soir est lancée à la main ou par un planificateur du système (cron, planificateur
  de tâches Windows) ; le projet ne l'installe pas.
- Pistes : authentification des usagers, interface web.
