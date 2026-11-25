"""Exceptions metier du projet. CONTRAT FIGE (proprietaire : A).

Toutes heritent de `CentreNumeriqueError` pour pouvoir etre interceptees ensemble.
Le programme principal n'intercepte que cette classe, jamais `Exception`.
Ajouter ou renommer une exception : issue + accord des trois membres.
"""


class CentreNumeriqueError(Exception):
    """Racine de toutes les erreurs metier."""


# --- Entites introuvables -------------------------------------------------------------------


class PosteIntrouvableError(CentreNumeriqueError):
    """Aucun poste avec cet identifiant."""


class UsagerIntrouvableError(CentreNumeriqueError):
    """Aucun usager avec cet identifiant."""


class SessionIntrouvableError(CentreNumeriqueError):
    """Aucune session avec cet identifiant."""


class IncidentIntrouvableError(CentreNumeriqueError):
    """Aucun incident avec cet identifiant."""


class ReservationIntrouvableError(CentreNumeriqueError):
    """Aucune reservation avec cet identifiant (extension A)."""


class LogicielIntrouvableError(CentreNumeriqueError):
    """Aucun logiciel avec cet identifiant (extension C)."""


# --- Regles de gestion ----------------------------------------------------------------------


class PosteOccupeError(CentreNumeriqueError):
    """Le poste a deja une session ouverte."""


class UsagerDejaConnecteError(CentreNumeriqueError):
    """L'usager a deja une session ouverte."""


class PosteEnPanneError(CentreNumeriqueError):
    """Un poste declare en panne ne peut pas etre attribue."""


class DureeMaxDepasseeError(CentreNumeriqueError):
    """Une session ne peut pas depasser la duree maximale autorisee."""


class QuotaDepasseError(CentreNumeriqueError):
    """L'usager a atteint son quota d'heures hebdomadaire."""


class SessionDejaClotureeError(CentreNumeriqueError):
    """La session est deja terminee."""


class CreneauIndisponibleError(CentreNumeriqueError):
    """Le creneau demande chevauche une reservation ou une session (extension A)."""


# --- Donnees --------------------------------------------------------------------------------


class DonneesInvalidesError(CentreNumeriqueError):
    """Donnees incoherentes (valeur vide, dates inversees, ligne CSV fautive, etc.)."""


class DoublonError(CentreNumeriqueError):
    """Un poste (meme nom), un usager (meme matricule) ou un logiciel existe deja."""


# --- Infrastructure -------------------------------------------------------------------------


class StockageError(CentreNumeriqueError):
    """La base a echoue (connexion, requete). Enveloppe `sqlite3.Error` / `psycopg.Error`."""


class ConfigurationError(CentreNumeriqueError):
    """Configuration manquante ou invalide (variable d'environnement, choix de la base)."""
