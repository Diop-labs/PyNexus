"""Tests de B : A ECRIRE (objectif : au moins 5 tests dans ce fichier).

- pinger injecte : joignable / injoignable, resultat enregistre
- poste sans adresse : DonneesInvalidesError ; poste inconnu
- verifier_tous ignore les postes sans adresse
- postes_injoignables = dernier ping en echec
- ping_simule est deterministe

Mode d'emploi : ecrire un test, le faire passer, committer. Les tests utilisent les
fixtures de `conftest.py` (`stockage`, `horloge`) et jamais de vrai fichier hors `tmp_path`.
"""
