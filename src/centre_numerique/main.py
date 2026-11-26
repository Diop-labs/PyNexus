"""Programme principal : le menu en ligne de commande. A ECRIRE PAR C.

Lance par `uv run centre-numerique`. Contraintes du cahier des charges :
- une saisie incorrecte ne coupe jamais le programme et n'affiche jamais de trace d'appels ;
- seules les erreurs metier (`CentreNumeriqueError`) sont interceptees, jamais `Exception` ;
- le menu appelle les services, il ne contient aucune regle de gestion ;
- le stockage vient de `creer_stockage()` : le menu marche donc sur n'importe quelle base.
Fonctions attendues : postes, usagers, sessions (A), pannes, import/export (A), statistiques,
plus une entree par extension (reservation A, ping B, inventaire C).
"""


def main() -> int:
    """TODO (C) : point d'entree. Renvoie le code de retour du processus (0 = ok, 2 = config)."""
    raise NotImplementedError
