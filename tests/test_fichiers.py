"""Tests de A : A ECRIRE (objectif : au moins 5 tests dans ce fichier).

- import usagers : lignes valides importees, fautives rejetees AVEC leur numero
- en-tetes absentes ou incorrectes : DonneesInvalidesError
- import postes (statut inconnu rejete)
- export sessions CSV relu et compare
- export JSON valide (json.loads)

Mode d'emploi : ecrire un test, le faire passer, committer. Les tests utilisent les
fixtures de `conftest.py` (`stockage`, `horloge`) et jamais de vrai fichier hors `tmp_path`.
"""
