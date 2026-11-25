"""Tests de B : A ECRIRE (objectif : au moins 5 tests dans ce fichier).

- volumes (40 usagers ou plus, sessions sur plusieurs semaines)
- deterministe : deux executions = memes fichiers
- chaque ligne passe les controles des modeles
- jamais deux sessions en meme temps (poste, usager) ; quota respecte
- aucune session sur un poste en panne

Mode d'emploi : ecrire un test, le faire passer, committer. Les tests utilisent les
fixtures de `conftest.py` (`stockage`, `horloge`) et jamais de vrai fichier hors `tmp_path`.
"""
