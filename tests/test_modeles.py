"""Tests de C : A ECRIRE (objectif : au moins 8 tests dans ce fichier).

- Poste : nom vide/trop long, statut texte accepte, statut inconnu refuse
- Usager : matricule normalise en majuscules ; matricules invalides (parametrize)
- Incident : description vide ; resolu sans date ; ouvert avec date ; resolution avant signalement
- Incident.resoudre : deja resolu refuse
- Logiciel : nom ou version vides refuses

Mode d'emploi : ecrire un test, le faire passer, committer. Les tests utilisent les
fixtures de `conftest.py` (`stockage`, `horloge`) et jamais de vrai fichier hors `tmp_path`.
"""
