"""Tests de C : A ECRIRE (objectif : au moins 4 tests dans ce fichier).

- declarer un logiciel ; doublon (nom, version)
- installer / desinstaller (idempotent) ; poste ou logiciel inconnu
- inventaire_du_poste
- postes_avec_logiciel

Mode d'emploi : ecrire un test, le faire passer, committer. Les tests utilisent les
fixtures de `conftest.py` (`stockage`, `horloge`) et jamais de vrai fichier hors `tmp_path`.
"""
