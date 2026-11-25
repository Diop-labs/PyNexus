"""Tests de A : A ECRIRE (objectif : au moins 5 tests dans ce fichier).

- la fin avant le debut est refusee (constructeur ET cloturer)
- une session de 2 h pile passe, 2 h 01 leve DureeMaxDepasseeError
- cloturer deux fois leve SessionDejaClotureeError
- une date avec fuseau et un id <= 0 sont refuses
- apres une erreur, la session n'a pas ete modifiee

Mode d'emploi : ecrire un test, le faire passer, committer. Les tests utilisent les
fixtures de `conftest.py` (`stockage`, `horloge`) et jamais de vrai fichier hors `tmp_path`.
"""
