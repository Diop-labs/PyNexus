"""Utilitaires transverses. Proprietaire : B."""

from collections.abc import Callable
from datetime import datetime, time, timedelta

Horloge = Callable[[], datetime]
"""Fonction sans argument qui renvoie l'instant courant (injectable dans les tests)."""


def maintenant() -> datetime:
    """Instant courant (heure locale, naive)."""
    return datetime.now()


def debut_de_semaine(instant: datetime) -> datetime:
    """Lundi 00:00 de la semaine contenant `instant`."""
    lundi = instant.date() - timedelta(days=instant.weekday())
    return datetime.combine(lundi, time.min)
