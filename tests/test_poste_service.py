"""Tests de C : A ECRIRE (objectif : au moins 5 tests dans ce fichier).

- declarer une panne cree l'incident et met le poste en panne
- panne sur poste inconnu / description vide : rien n'est modifie
- le poste repart seulement quand son DERNIER incident est resolu
- resoudre un incident inconnu ou deja resolu
- ajouter / renommer / rechercher, doublons

Mode d'emploi : ecrire un test, le faire passer, committer. Les tests utilisent les
fixtures de `conftest.py` (`stockage`, `horloge`) et jamais de vrai fichier hors `tmp_path`.
"""
