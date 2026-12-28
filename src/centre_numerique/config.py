"""Constantes metier et configuration partagees. Proprietaire : A."""

from datetime import timedelta

DUREE_MAX_SESSION: timedelta = timedelta(hours=2)
"""Une session ne depasse pas deux heures."""

QUOTA_HEBDO: timedelta = timedelta(hours=10)
"""Quota d'heures par usager et par semaine (valeur choisie par le groupe, a documenter)."""

VARIABLE_BASE = "CENTRE_NUMERIQUE_BASE"
"""Variable d'environnement qui choisit le stockage : `sqlite` (defaut), `memoire`, `postgresql`."""

VARIABLE_DSN = "CENTRE_NUMERIQUE_DSN"

BASE_SQLITE_PAR_DEFAUT = "donnees/centre.db"
"""Fichier SQLite utilise quand aucune base n'est choisie."""
"""Variable d'environnement : chemin du fichier SQLite, ou adresse de connexion PostgreSQL."""

VARIABLE_PING = "CENTRE_NUMERIQUE_PING"
"""Variable d'environnement : `reel` lance le vrai `ping` du systeme, sinon le ping est simule."""
