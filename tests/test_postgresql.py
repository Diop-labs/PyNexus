"""Tests de B : A ECRIRE (objectif : au moins 2 tests dans ce fichier).

- tests du contrat sur PostgreSQL, sautes si CENTRE_NUMERIQUE_DSN est absent
- (pytest.mark.skipif)

Mode d'emploi : ecrire un test, le faire passer, committer. Les tests utilisent les
fixtures de `conftest.py` (`stockage`, `horloge`) et jamais de vrai fichier hors `tmp_path`.
"""
