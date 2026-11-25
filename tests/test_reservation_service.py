"""Tests de A : A ECRIRE (objectif : au moins 5 tests dans ce fichier).

- reserver un creneau libre
- poste en panne / inconnu / usager inconnu
- creneau qui chevauche une reservation ; creneaux qui se touchent = autorises
- creneau en conflit avec une session ouverte
- annuler ; annuler une reservation inconnue

Mode d'emploi : ecrire un test, le faire passer, committer. Les tests utilisent les
fixtures de `conftest.py` (`stockage`, `horloge`) et jamais de vrai fichier hors `tmp_path`.
"""
