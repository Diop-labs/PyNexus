# Diagrammes

Schémas du projet (sources Mermaid dans les fichiers `.mmd` de ce dossier, images `.png` générées
avec `mmdc`). La conception détaillée est dans [`../CONCEPTION.md`](../CONCEPTION.md).

## 1. Classes du domaine

Les objets se référencent par identifiants (`poste_id`, `usager_id`), jamais par objet : ils sont
simples à copier, à stocker et à tester. Toute la validation est dans `__post_init__`.

![Classes du domaine](modeles.png)

## 2. Services et stockage

Un service par thème, tous écrits contre le contrat abstrait `Stockage`. Les mêmes tests de contrat
tournent sur la mémoire, SQLite et PostgreSQL.

![Services et stockage](services.png)

## 3. Couches

Les dépendances vont toujours vers le bas ; `tests/test_architecture.py` le vérifie.

![Couches](couches.png)

## 4. Ouverture d'une session

![Ouverture d'une session](session.png)
