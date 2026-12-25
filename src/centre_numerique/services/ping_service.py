"""Ping des postes (extension B). Signatures FIGEES.

Le ping reel (`ping_systeme`) depend du reseau ; `ping_simule` le remplace pour la demo hors
ligne et pour les tests. Le service recoit le pinger en parametre : on ne teste jamais le reseau.
"""

import hashlib
import platform
import re
import shutil
import subprocess
from collections.abc import Callable

from centre_numerique.exceptions import DonneesInvalidesError
from centre_numerique.models import Poste, ResultatPing
from centre_numerique.storage import Stockage
from centre_numerique.utils import Horloge, maintenant

Pinger = Callable[[str], float | None]
"""Recoit une adresse, renvoie la latence en millisecondes, ou None si le poste est injoignable."""

_LATENCE = re.compile(r"(\d+(?:[.,]\d+)?)\s*ms")


def ping_systeme(adresse: str) -> float | None:
    """Ping reel via la commande systeme, sans shell et avec un delai maximal.

    Ne leve jamais d'exception pour un poste injoignable : renvoie None.
    """
    executable = shutil.which("ping")
    if executable is None or not adresse or adresse != adresse.strip() or adresse.startswith("-"):
        return None  # pas de commande lancee pour une adresse vide ou qui ressemble a une option
    if platform.system() == "Windows":
        commande = [executable, "-n", "1", "-w", "1000", adresse]
    else:
        commande = [executable, "-c", "1", "-W", "1", adresse]
    try:
        resultat = subprocess.run(  # noqa: S603
            commande,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except OSError, subprocess.SubprocessError, ValueError:
        return None
    if resultat.returncode != 0:
        return None
    correspondance = _LATENCE.search(resultat.stdout)
    if correspondance is None:
        return 0.0
    return float(correspondance.group(1).replace(",", "."))


def ping_simule(adresse: str) -> float | None:
    """Reponse deterministe pour la demo : une adresse sur cinq est injoignable."""
    empreinte = int.from_bytes(hashlib.sha256(adresse.encode("utf-8")).digest()[:4], "big")
    if empreinte % 5 == 0:
        return None
    return round(5.0 + (empreinte % 950) / 10.0, 1)


class PingService:
    """Verifie si les postes repondent, et memorise chaque resultat."""

    def __init__(
        self, stockage: Stockage, pinger: Pinger = ping_simule, horloge: Horloge = maintenant
    ) -> None:
        """Cree le service ; `pinger` vaut le mode simule par defaut."""
        self._stockage = stockage
        self._pinger = pinger
        self._horloge = horloge

    def verifier_poste(self, poste_id: int) -> ResultatPing:
        """Ping le poste, enregistre et renvoie le resultat.

        Raises:
            PosteIntrouvableError
            DonneesInvalidesError: le poste n'a pas d'adresse.
        """
        poste = self._stockage.obtenir_poste(poste_id)
        if poste.adresse is None or not poste.adresse.strip():
            raise DonneesInvalidesError(f"Le poste {poste_id} n'a pas d'adresse.")
        latence = self._pinger(poste.adresse)
        resultat = ResultatPing(
            poste_id=poste_id,
            instant=self._horloge(),
            joignable=latence is not None,
            latence_ms=latence,
        )
        return self._stockage.enregistrer_ping(resultat)

    def verifier_tous(self) -> list[ResultatPing]:
        """Ping tous les postes qui ont une adresse (les autres sont ignores)."""
        resultats: list[ResultatPing] = []
        for poste in self._stockage.lister_postes():
            if poste.id is not None and poste.adresse is not None and poste.adresse.strip():
                resultats.append(self.verifier_poste(poste.id))
        return resultats

    def postes_injoignables(self) -> list[Poste]:
        """Postes dont le DERNIER ping est un echec (jamais verifies : exclus)."""
        injoignables: list[Poste] = []
        for poste in self._stockage.lister_postes():
            if poste.id is None:
                continue
            dernier = self._stockage.dernier_ping(poste.id)
            if dernier is not None and not dernier.joignable:
                injoignables.append(poste)
        return injoignables
