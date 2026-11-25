"""Tests de C : A ECRIRE (objectif : au moins 6 tests dans ce fichier).

- quitter proprement (code 0) ; fin de saisie (Ctrl-D) sans trace d'appels
- choix absurdes (lettres, vide, 99, -1, texte SQL) : le menu se reaffiche
- identifiant non numerique
- une erreur metier est affichee sans arreter le programme
- parcours complet : ajouter un poste, declarer une panne, la resoudre
- base inconnue : code de retour 2

Mode d'emploi : ecrire un test, le faire passer, committer. Les tests utilisent les
fixtures de `conftest.py` (`stockage`, `horloge`) et jamais de vrai fichier hors `tmp_path`.
"""
