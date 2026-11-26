"""Tests de A : A ECRIRE (objectif : au moins 4 tests dans ce fichier).

- la tache cloture les sessions oubliees et ecrit le rapport
- code de retour 0 ; 2 pour un argument invalide
- --a-blanc ne modifie rien
- le journal (logging) contient le nombre de sessions cloturees

Mode d'emploi : ecrire un test, le faire passer, committer. Les tests utilisent les
fixtures de `conftest.py` (`stockage`, `horloge`) et jamais de vrai fichier hors `tmp_path`.
"""
