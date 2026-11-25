"""Couche de persistance."""

from centre_numerique.storage.base import Stockage
from centre_numerique.storage.fabrique import creer_stockage
from centre_numerique.storage.memory import StockageMemoire

__all__ = ["Stockage", "StockageMemoire", "creer_stockage"]
