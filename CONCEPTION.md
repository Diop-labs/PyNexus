# Conception

> Version 1.0. Schémas complémentaires (classes, services, couches, séquence) : [docs/diagrammes.md](docs/diagrammes.md).

## 1. Diagramme de classes

```mermaid
classDiagram
    class Poste { +int id +str nom +StatutPoste statut +str adresse }
    class Usager { +int id +str nom +str matricule }
    class Session { +int id +int poste_id +int usager_id +datetime debut +datetime fin }
    class Incident { +int id +int poste_id +str description +StatutIncident statut }
    class Reservation { +int id +int poste_id +int usager_id +datetime debut +datetime fin }
    class ResultatPing { +int id +int poste_id +datetime instant +bool joignable +float latence_ms }
    class Logiciel { +int id +str nom +str version }
    class Stockage { <<abstract>> }
    class StockageMemoire
    class StockageSqlite
    class StockagePostgresql

    Session --> Poste
    Session --> Usager
    Reservation --> Poste
    Reservation --> Usager
    Incident --> Poste
    ResultatPing --> Poste
    Logiciel "*" -- "*" Poste : installé sur
    Stockage <|-- StockageMemoire
    Stockage <|-- StockageSqlite
    Stockage <|-- StockagePostgresql
```

Les relations passent par des identifiants (`poste_id`, `usager_id`) : les objets du domaine ne se
référencent pas entre eux, ce qui les rend simples à copier, à stocker et à tester.

Couches (les dépendances vont toujours vers le bas, `tests/test_architecture.py` le vérifie) :

```
main · tasks · demo
   fichiers · statistiques · affichage
      services
         storage
            models
               exceptions · config · utils
```

## 2. Schéma de la base (cible pour SQLite ; PostgreSQL à l'identique)

Schéma chargé et vérifié sous SQLite : les contraintes principales (session ouverte unique, doublon
de nom ou de logiciel sans casse, fin avant début, clé étrangère, ping incohérent, incident résolu
sans date) refusent bien les insertions fautives.

```sql
CREATE TABLE postes (
    id      INTEGER PRIMARY KEY,
    nom     TEXT NOT NULL UNIQUE COLLATE NOCASE CHECK (length(trim(nom)) BETWEEN 1 AND 50),
    statut  TEXT NOT NULL DEFAULT 'en_service' CHECK (statut IN ('en_service', 'en_panne')),
    adresse TEXT
);
CREATE TABLE usagers (
    id        INTEGER PRIMARY KEY,
    nom       TEXT NOT NULL CHECK (length(trim(nom)) BETWEEN 1 AND 100),
    matricule TEXT NOT NULL UNIQUE CHECK (length(matricule) BETWEEN 3 AND 20)
);
CREATE TABLE sessions (
    id        INTEGER PRIMARY KEY,
    poste_id  INTEGER NOT NULL REFERENCES postes(id),
    usager_id INTEGER NOT NULL REFERENCES usagers(id),
    debut     TEXT NOT NULL,
    fin       TEXT,
    CHECK (fin IS NULL OR fin >= debut)
);
-- Défense en profondeur : même si un bug contourne le service, la base refuse
-- une deuxième session ouverte pour le même poste ou le même usager.
CREATE UNIQUE INDEX une_session_ouverte_par_poste  ON sessions(poste_id)  WHERE fin IS NULL;
CREATE UNIQUE INDEX une_session_ouverte_par_usager ON sessions(usager_id) WHERE fin IS NULL;
CREATE TABLE incidents (
    id          INTEGER PRIMARY KEY,
    poste_id    INTEGER NOT NULL REFERENCES postes(id),
    description TEXT NOT NULL CHECK (length(trim(description)) BETWEEN 1 AND 500),
    signale_le  TEXT NOT NULL,
    statut      TEXT NOT NULL DEFAULT 'ouvert' CHECK (statut IN ('ouvert', 'resolu')),
    resolu_le   TEXT,
    CHECK ((statut = 'resolu') = (resolu_le IS NOT NULL)),
    CHECK (resolu_le IS NULL OR resolu_le >= signale_le)
);

-- Extension A : réservation
CREATE TABLE reservations (
    id        INTEGER PRIMARY KEY,
    poste_id  INTEGER NOT NULL REFERENCES postes(id),
    usager_id INTEGER NOT NULL REFERENCES usagers(id),
    debut     TEXT NOT NULL,
    fin       TEXT NOT NULL,
    CHECK (fin > debut)
);
-- Extension B : ping
CREATE TABLE pings (
    id         INTEGER PRIMARY KEY,
    poste_id   INTEGER NOT NULL REFERENCES postes(id),
    instant    TEXT NOT NULL,
    joignable  INTEGER NOT NULL CHECK (joignable IN (0, 1)),
    latence_ms REAL CHECK (latence_ms IS NULL OR latence_ms >= 0),
    CHECK ((joignable = 1) = (latence_ms IS NOT NULL))
);
-- Extension C : inventaire
CREATE TABLE logiciels (
    id      INTEGER PRIMARY KEY,
    nom     TEXT NOT NULL COLLATE NOCASE CHECK (length(trim(nom)) > 0),
    version TEXT NOT NULL CHECK (length(trim(version)) > 0),
    UNIQUE (nom, version)
);
CREATE TABLE installations (
    poste_id    INTEGER NOT NULL REFERENCES postes(id),
    logiciel_id INTEGER NOT NULL REFERENCES logiciels(id),
    PRIMARY KEY (poste_id, logiciel_id)
);
```

Notes d'implémentation (SQLite) : `PRAGMA foreign_keys = ON` est activé à chaque connexion ; dates stockées au
format `YYYY-MM-DD HH:MM:SS` (le tri alphabétique est alors le tri chronologique) ; sous PostgreSQL,
remplacer `COLLATE NOCASE` par un index unique sur `lower(nom)` et le texte des dates par `TIMESTAMP`.

## 3. Les choix les plus discutables

**L'adresse d'un poste se règle par `PosteService.definir_adresse`.** `ajouter_poste(nom)` garde sa
signature figée ; l'adresse (nécessaire au ping) s'ajoute ensuite, ou vient de la colonne
`adresse` de l'import CSV. Elle est validée (lettres, chiffres, `.`, `:`, `_`, `-`, pas de tiret
initial) : c'est la première défense contre l'injection d'options dans la commande `ping`, la
seconde est dans `ping_systeme` (liste d'arguments, jamais de texte concaténé).

**Le menu efface l'écran, mais seulement dans un vrai terminal.** `effacer_ecran` et
`attendre_entree` testent `isatty()` : les tests automatiques ne voient aucun code ANSI et ne
bloquent jamais.

**Un contrat `Stockage` abstrait, figé dès le départ.** Les services ne savent pas si les données
sont en mémoire, SQLite ou PostgreSQL, et chacun des trois membres code contre le même contrat sans
attendre les autres. Les mêmes tests (`test_contrat_stockage.py`) tournent sur chaque
implémentation. _Contre :_ le contrat doit être juste dès le départ ; le modifier demande l'accord
des trois.

**Une session oubliée est plafonnée, pas refusée.** Clôturer après plus de 2 h ne lève pas
d'erreur : la fin est ramenée à début + 2 h. Lever `DureeMaxDepasseeError` à la clôture
empêcherait l'usager de fermer sa session oubliée. L'erreur reste levée quand on construit une
session de plus de 2 h (import CSV, données incohérentes).

**Le quota se calcule par chevauchement.** `sessions_chevauchant` retient les sessions qui
touchent la semaine, y compris celle commencée dimanche 23 h ; seule la part dans la semaine
compte. `sessions_debutees_entre` l'ignorerait.

**Les règles vivent dans les services, doublées par la base quand c'est possible.** Le service
donne un message clair ; la base (index uniques partiels, `CHECK`) garantit qu'un bug ne corrompt
pas les données.
