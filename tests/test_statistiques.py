"""Tests de C : A ECRIRE (objectif : au moins 5 tests dans ce fichier).

- occupation_par_heure : session a cheval sur deux heures, 24 cles
- postes_les_plus_utilises : ordre, limite, limite invalide
- duree_moyenne ; liste vide = 0
- les sessions ouvertes sont ignorees
- les graphiques creent bien le fichier (dossier temporaire)

Mode d'emploi : ecrire un test, le faire passer, committer. Les tests utilisent les
fixtures de `conftest.py` (`stockage`, `horloge`) et jamais de vrai fichier hors `tmp_path`.
"""
