"""Tests de B : A ECRIRE (objectif : au moins 5 tests dans ce fichier).

- les donnees survivent a la fermeture et a la reouverture du fichier
- la base refuse une 2e session ouverte pour un meme poste / un meme usager (index uniques)
- la base refuse une cle etrangere inconnue et un CHECK viole (SQL direct)
- une apostrophe ou du SQL dans un nom est stocke tel quel (requetes parametrees)
- une panne de base leve StockageError, pas sqlite3.Error

Mode d'emploi : ecrire un test, le faire passer, committer. Les tests utilisent les
fixtures de `conftest.py` (`stockage`, `horloge`) et jamais de vrai fichier hors `tmp_path`.
"""
