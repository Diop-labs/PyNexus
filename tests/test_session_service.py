"""Tests de A : A ECRIRE (objectif : au moins 10 tests dans ce fichier).

- ouvrir une session (debut = heure de l'horloge injectee)
- poste ou usager inconnu
- poste en panne refuse (aucune session creee)
- poste deja occupe
- usager deja connecte
- quota atteint refuse ; juste sous le quota accepte
- les sessions de la semaine precedente ne comptent pas
- une session a cheval sur lundi 00:00 ne compte que sa part dans la semaine
- cloturer plafonne la fin a debut + 2 h ; inconnue / deja cloturee
- cloturer_sessions_oubliees (liste vide si rien a cloturer)

Mode d'emploi : ecrire un test, le faire passer, committer. Les tests utilisent les
fixtures de `conftest.py` (`stockage`, `horloge`) et jamais de vrai fichier hors `tmp_path`.
"""
