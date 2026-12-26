"""Tests du CONTRAT `Stockage` : ils tournent sur chaque implementation listee dans conftest.

Contient les 19 tests du contrat de base, puis les tests des extensions ecrits par B :
reservations (chevauchement, suppression), pings (dernier_ping, ordre, filtre),
inventaire (doublon nom/version, install idempotente, postes_ayant_logiciel, ids inconnus)
et les bornes de `sessions_chevauchant`.
"""

from datetime import timedelta
from pathlib import Path

import pytest

from centre_numerique.config import VARIABLE_BASE
from centre_numerique.exceptions import (
    DoublonError,
    IncidentIntrouvableError,
    LogicielIntrouvableError,
    PosteIntrouvableError,
    ReservationIntrouvableError,
    SessionIntrouvableError,
    UsagerIntrouvableError,
)
from centre_numerique.models import (
    Incident,
    Logiciel,
    Poste,
    Reservation,
    ResultatPing,
    Session,
    Usager,
)
from centre_numerique.storage import Stockage, creer_stockage
from tests.conftest import LUNDI_8H

DIMANCHE_23H = LUNDI_8H - timedelta(hours=9)  # dimanche 22 novembre, 23:00
LUNDI_MINUIT = LUNDI_8H - timedelta(hours=8)
SEMAINE_SUIVANTE = LUNDI_MINUIT + timedelta(days=7)

# --- Postes -----------------------------------------------------------------------------------


def test_les_ids_sont_attribues_a_l_ajout(stockage: Stockage) -> None:
    assert stockage.ajouter_poste(Poste(nom="PC-01")).id == 1
    assert stockage.ajouter_poste(Poste(nom="PC-02")).id == 2


def test_poste_introuvable(stockage: Stockage) -> None:
    with pytest.raises(PosteIntrouvableError):
        stockage.obtenir_poste(42)
    with pytest.raises(PosteIntrouvableError):
        stockage.mettre_a_jour_poste(Poste(nom="PC-01", id=42))


def test_modifier_une_copie_ne_change_pas_le_stock(stockage: Stockage) -> None:
    poste = stockage.ajouter_poste(Poste(nom="PC-01"))
    assert poste.id is not None
    poste.declarer_en_panne()
    assert not stockage.obtenir_poste(poste.id).est_en_panne
    stockage.mettre_a_jour_poste(poste)
    assert stockage.obtenir_poste(poste.id).est_en_panne


def test_nom_de_poste_unique_sans_tenir_compte_de_la_casse(stockage: Stockage) -> None:
    stockage.ajouter_poste(Poste(nom="PC-01"))
    with pytest.raises(DoublonError):
        stockage.ajouter_poste(Poste(nom="pc-01"))


def test_renommer_un_poste_en_doublon_est_refuse_mais_garder_son_nom_passe(
    stockage: Stockage,
) -> None:
    premier = stockage.ajouter_poste(Poste(nom="PC-01"))
    stockage.ajouter_poste(Poste(nom="PC-02"))
    stockage.mettre_a_jour_poste(premier)  # se compare a lui-meme : pas un doublon
    premier.nom = "PC-02"
    with pytest.raises(DoublonError):
        stockage.mettre_a_jour_poste(premier)


def test_rechercher_postes(stockage: Stockage) -> None:
    stockage.ajouter_poste(Poste(nom="PC-01"))
    stockage.ajouter_poste(Poste(nom="Portable-01"))
    assert [p.nom for p in stockage.rechercher_postes("pc")] == ["PC-01"]
    assert len(stockage.rechercher_postes("")) == 2
    assert stockage.rechercher_postes("zzz") == []


# --- Usagers ----------------------------------------------------------------------------------


def test_usager_introuvable(stockage: Stockage) -> None:
    with pytest.raises(UsagerIntrouvableError):
        stockage.obtenir_usager(42)
    with pytest.raises(UsagerIntrouvableError):
        stockage.mettre_a_jour_usager(Usager(nom="Aminata", matricule="ETU001", id=42))


def test_matricule_unique(stockage: Stockage) -> None:
    stockage.ajouter_usager(Usager(nom="Aminata", matricule="ETU001"))
    with pytest.raises(DoublonError):
        stockage.ajouter_usager(Usager(nom="Autre", matricule="ETU001"))


def test_modifier_un_usager(stockage: Stockage) -> None:
    usager = stockage.ajouter_usager(Usager(nom="Aminata", matricule="ETU001"))
    assert usager.id is not None
    usager.nom = "Aminata Diallo"
    stockage.mettre_a_jour_usager(usager)
    assert stockage.obtenir_usager(usager.id).nom == "Aminata Diallo"


def test_rechercher_usagers_par_nom_ou_matricule(stockage: Stockage) -> None:
    stockage.ajouter_usager(Usager(nom="Aminata Diallo", matricule="ETU001"))
    stockage.ajouter_usager(Usager(nom="Ibrahim Maiga", matricule="ETU002"))
    assert [u.matricule for u in stockage.rechercher_usagers("DIALLO")] == ["ETU001"]
    assert [u.nom for u in stockage.rechercher_usagers("etu002")] == ["Ibrahim Maiga"]
    assert len(stockage.rechercher_usagers("")) == 2


# --- Sessions ---------------------------------------------------------------------------------


def test_session_introuvable(stockage: Stockage) -> None:
    with pytest.raises(SessionIntrouvableError):
        stockage.obtenir_session(42)
    with pytest.raises(SessionIntrouvableError):
        stockage.mettre_a_jour_session(Session(poste_id=1, usager_id=1, debut=LUNDI_8H, id=42))


def test_sessions_ouvertes_par_poste_et_par_usager(stockage: Stockage) -> None:
    poste = stockage.ajouter_poste(Poste(nom="PC-01"))
    usager = stockage.ajouter_usager(Usager(nom="Aminata", matricule="ETU001"))
    assert poste.id is not None and usager.id is not None
    session = stockage.ajouter_session(
        Session(poste_id=poste.id, usager_id=usager.id, debut=LUNDI_8H)
    )
    assert stockage.session_ouverte_du_poste(poste.id) == session
    assert stockage.session_ouverte_de_usager(usager.id) == session
    assert stockage.sessions_ouvertes() == [session]
    session.cloturer(LUNDI_8H + timedelta(hours=1))
    stockage.mettre_a_jour_session(session)
    assert stockage.session_ouverte_du_poste(poste.id) is None
    assert stockage.session_ouverte_de_usager(usager.id) is None
    assert stockage.sessions_ouvertes() == []


def test_sessions_triees_par_debut(stockage: Stockage) -> None:
    poste_1 = stockage.ajouter_poste(Poste(nom="PC-01"))
    poste_2 = stockage.ajouter_poste(Poste(nom="PC-02"))
    usager_1 = stockage.ajouter_usager(Usager(nom="Aminata", matricule="ETU001"))
    usager_2 = stockage.ajouter_usager(Usager(nom="Ibrahim", matricule="ETU002"))
    assert poste_1.id is not None
    assert poste_2.id is not None
    assert usager_1.id is not None
    assert usager_2.id is not None
    stockage.ajouter_session(
        Session(poste_id=poste_1.id, usager_id=usager_1.id, debut=LUNDI_8H + timedelta(hours=1))
    )
    stockage.ajouter_session(Session(poste_id=poste_2.id, usager_id=usager_2.id, debut=LUNDI_8H))
    assert [s.poste_id for s in stockage.lister_sessions()] == [poste_2.id, poste_1.id]


def test_sessions_debutees_entre_filtre_par_usager(stockage: Stockage) -> None:
    poste_1 = stockage.ajouter_poste(Poste(nom="PC-01"))
    poste_2 = stockage.ajouter_poste(Poste(nom="PC-02"))
    usager_1 = stockage.ajouter_usager(Usager(nom="Aminata", matricule="ETU001"))
    usager_2 = stockage.ajouter_usager(Usager(nom="Ibrahim", matricule="ETU002"))
    assert poste_1.id is not None
    assert poste_2.id is not None
    assert usager_1.id is not None
    assert usager_2.id is not None
    stockage.ajouter_session(Session(poste_id=poste_1.id, usager_id=usager_1.id, debut=LUNDI_8H))
    stockage.ajouter_session(Session(poste_id=poste_2.id, usager_id=usager_2.id, debut=LUNDI_8H))
    trouvees = stockage.sessions_debutees_entre(
        LUNDI_8H, LUNDI_8H + timedelta(days=7), usager_id=usager_1.id
    )
    assert [s.usager_id for s in trouvees] == [usager_1.id]


def test_sessions_chevauchant_voit_la_session_commencee_avant_la_semaine(
    stockage: Stockage,
) -> None:
    poste = stockage.ajouter_poste(Poste(nom="PC-01"))
    usager = stockage.ajouter_usager(Usager(nom="Aminata", matricule="ETU001"))
    assert poste.id is not None
    assert usager.id is not None
    a_cheval = stockage.ajouter_session(
        Session(
            poste_id=poste.id,
            usager_id=usager.id,
            debut=DIMANCHE_23H,
            fin=DIMANCHE_23H + timedelta(hours=2),
        )
    )
    trouvees = stockage.sessions_chevauchant(LUNDI_MINUIT, SEMAINE_SUIVANTE)
    assert trouvees == [a_cheval]
    # `sessions_debutees_entre` la rate : c'est la raison d'etre de `sessions_chevauchant`.
    assert stockage.sessions_debutees_entre(LUNDI_MINUIT, SEMAINE_SUIVANTE) == []


def test_sessions_chevauchant_bornes_et_sessions_ouvertes(stockage: Stockage) -> None:
    poste_1 = stockage.ajouter_poste(Poste(nom="PC-01"))
    poste_2 = stockage.ajouter_poste(Poste(nom="PC-02"))
    poste_3 = stockage.ajouter_poste(Poste(nom="PC-03"))
    usager_1 = stockage.ajouter_usager(Usager(nom="Aminata", matricule="ETU001"))
    usager_2 = stockage.ajouter_usager(Usager(nom="Ibrahim", matricule="ETU002"))
    assert poste_1.id is not None
    assert poste_2.id is not None
    assert poste_3.id is not None
    assert usager_1.id is not None
    assert usager_2.id is not None
    finie_avant = Session(
        poste_id=poste_1.id, usager_id=usager_1.id, debut=DIMANCHE_23H, fin=LUNDI_MINUIT
    )
    stockage.ajouter_session(finie_avant)  # finit pile a la borne : exclue
    stockage.ajouter_session(
        Session(poste_id=poste_2.id, usager_id=usager_1.id, debut=SEMAINE_SUIVANTE)
    )  # debut = fin
    ouverte = stockage.ajouter_session(
        Session(poste_id=poste_3.id, usager_id=usager_2.id, debut=LUNDI_8H)
    )
    assert stockage.sessions_chevauchant(LUNDI_MINUIT, SEMAINE_SUIVANTE) == [ouverte]
    assert stockage.sessions_chevauchant(LUNDI_MINUIT, SEMAINE_SUIVANTE, usager_id=99) == []


# --- Incidents --------------------------------------------------------------------------------


def test_incident_introuvable(stockage: Stockage) -> None:
    with pytest.raises(IncidentIntrouvableError):
        stockage.obtenir_incident(42)
    with pytest.raises(IncidentIntrouvableError):
        stockage.mettre_a_jour_incident(
            Incident(poste_id=1, description="a", signale_le=LUNDI_8H, id=42)
        )


def test_incidents_non_resolus(stockage: Stockage) -> None:
    poste = stockage.ajouter_poste(Poste(nom="PC-01"))
    assert poste.id is not None
    ouvert = stockage.ajouter_incident(
        Incident(poste_id=poste.id, description="a", signale_le=LUNDI_8H)
    )
    resolu = stockage.ajouter_incident(
        Incident(poste_id=poste.id, description="b", signale_le=LUNDI_8H)
    )
    resolu.resoudre(LUNDI_8H + timedelta(hours=1))
    stockage.mettre_a_jour_incident(resolu)
    assert stockage.obtenir_incident(ouvert.id or 0) == ouvert
    assert stockage.lister_incidents(non_resolus_seulement=True) == [ouvert]
    assert len(stockage.lister_incidents()) == 2


def test_incidents_filtres_par_poste(stockage: Stockage) -> None:
    poste_1 = stockage.ajouter_poste(Poste(nom="PC-01"))
    poste_2 = stockage.ajouter_poste(Poste(nom="PC-02"))
    assert poste_1.id is not None
    assert poste_2.id is not None
    stockage.ajouter_incident(Incident(poste_id=poste_1.id, description="a", signale_le=LUNDI_8H))
    sur_poste_2 = stockage.ajouter_incident(
        Incident(poste_id=poste_2.id, description="b", signale_le=LUNDI_8H)
    )
    assert stockage.lister_incidents(poste_id=poste_2.id) == [sur_poste_2]


# --- Reservations (extension A) ---------------------------------------------------------------


def test_reservations_ajout_et_chevauchement(stockage: Stockage) -> None:
    poste = stockage.ajouter_poste(Poste(nom="PC-01"))
    usager = stockage.ajouter_usager(Usager(nom="Aminata", matricule="ETU001"))
    assert poste.id is not None
    assert usager.id is not None
    fin = LUNDI_8H + timedelta(hours=2)
    reservation = stockage.ajouter_reservation(
        Reservation(poste_id=poste.id, usager_id=usager.id, debut=LUNDI_8H, fin=fin)
    )
    assert reservation.id is not None
    assert stockage.obtenir_reservation(reservation.id) == reservation
    assert stockage.lister_reservations(poste_id=poste.id) == [reservation]
    assert stockage.reservations_chevauchant(
        poste.id, LUNDI_8H + timedelta(minutes=30), fin - timedelta(minutes=30)
    ) == [reservation]
    assert stockage.reservations_chevauchant(poste.id, fin, fin + timedelta(hours=1)) == []
    assert (
        stockage.reservations_chevauchant(poste.id, LUNDI_8H - timedelta(hours=1), LUNDI_8H) == []
    )


def test_supprimer_reservation_et_introuvable(stockage: Stockage) -> None:
    poste = stockage.ajouter_poste(Poste(nom="PC-01"))
    usager = stockage.ajouter_usager(Usager(nom="Aminata", matricule="ETU001"))
    assert poste.id is not None
    assert usager.id is not None
    reservation = stockage.ajouter_reservation(
        Reservation(
            poste_id=poste.id,
            usager_id=usager.id,
            debut=LUNDI_8H,
            fin=LUNDI_8H + timedelta(hours=1),
        )
    )
    assert reservation.id is not None
    stockage.supprimer_reservation(reservation.id)
    with pytest.raises(ReservationIntrouvableError):
        stockage.obtenir_reservation(reservation.id)
    with pytest.raises(ReservationIntrouvableError):
        stockage.supprimer_reservation(reservation.id)


# --- Pings (extension B) ----------------------------------------------------------------------


def test_pings_ordre_et_dernier_ping(stockage: Stockage) -> None:
    poste = stockage.ajouter_poste(Poste(nom="PC-01"))
    assert poste.id is not None
    premier = stockage.enregistrer_ping(
        ResultatPing(poste_id=poste.id, instant=LUNDI_8H, joignable=True, latence_ms=12.5)
    )
    second = stockage.enregistrer_ping(
        ResultatPing(
            poste_id=poste.id,
            instant=LUNDI_8H + timedelta(minutes=5),
            joignable=False,
        )
    )
    assert stockage.lister_pings(poste.id) == [premier, second]
    assert stockage.dernier_ping(poste.id) == second


def test_pings_filtre_par_poste_et_jamais_verifie(stockage: Stockage) -> None:
    premier = stockage.ajouter_poste(Poste(nom="PC-01"))
    second = stockage.ajouter_poste(Poste(nom="PC-02"))
    assert premier.id is not None
    assert second.id is not None
    ping = stockage.enregistrer_ping(
        ResultatPing(poste_id=premier.id, instant=LUNDI_8H, joignable=True, latence_ms=3.0)
    )
    assert stockage.lister_pings() == [ping]
    assert stockage.lister_pings(second.id) == []
    assert stockage.dernier_ping(second.id) is None


# --- Inventaire (extension C) -----------------------------------------------------------------


def test_logiciel_doublon_nom_version_sans_casse(stockage: Stockage) -> None:
    stockage.ajouter_logiciel(Logiciel(nom="Python", version="3.14"))
    with pytest.raises(DoublonError):
        stockage.ajouter_logiciel(Logiciel(nom="python", version="3.14"))
    stockage.ajouter_logiciel(Logiciel(nom="python", version="3.13"))


def test_installer_et_desinstaller_sont_idempotents(stockage: Stockage) -> None:
    poste = stockage.ajouter_poste(Poste(nom="PC-01"))
    logiciel = stockage.ajouter_logiciel(Logiciel(nom="Python", version="3.14"))
    assert poste.id is not None
    assert logiciel.id is not None
    stockage.installer_logiciel(poste.id, logiciel.id)
    stockage.installer_logiciel(poste.id, logiciel.id)
    assert stockage.logiciels_du_poste(poste.id) == [logiciel]
    stockage.desinstaller_logiciel(poste.id, logiciel.id)
    stockage.desinstaller_logiciel(poste.id, logiciel.id)
    assert stockage.logiciels_du_poste(poste.id) == []


def test_inventaire_du_poste_et_postes_avec_logiciel(stockage: Stockage) -> None:
    premier = stockage.ajouter_poste(Poste(nom="PC-01"))
    second = stockage.ajouter_poste(Poste(nom="PC-02"))
    logiciel_1 = stockage.ajouter_logiciel(Logiciel(nom="Python", version="3.14"))
    logiciel_2 = stockage.ajouter_logiciel(Logiciel(nom="Vim", version="9.1"))
    assert premier.id is not None
    assert second.id is not None
    assert logiciel_1.id is not None
    assert logiciel_2.id is not None
    stockage.installer_logiciel(premier.id, logiciel_1.id)
    stockage.installer_logiciel(second.id, logiciel_1.id)
    stockage.installer_logiciel(premier.id, logiciel_2.id)
    assert stockage.logiciels_du_poste(premier.id) == [logiciel_1, logiciel_2]
    assert stockage.postes_ayant_logiciel(logiciel_1.id) == [premier, second]


def test_ids_inconnus_des_extensions(stockage: Stockage) -> None:
    poste = stockage.ajouter_poste(Poste(nom="PC-01"))
    logiciel = stockage.ajouter_logiciel(Logiciel(nom="Python", version="3.14"))
    assert poste.id is not None
    assert logiciel.id is not None
    with pytest.raises(ReservationIntrouvableError):
        stockage.obtenir_reservation(999)
    with pytest.raises(LogicielIntrouvableError):
        stockage.obtenir_logiciel(999)
    with pytest.raises(PosteIntrouvableError):
        stockage.installer_logiciel(999, logiciel.id)
    with pytest.raises(LogicielIntrouvableError):
        stockage.installer_logiciel(poste.id, 999)


def test_sessions_chevauchant_borne_haute_exclue(stockage: Stockage) -> None:
    poste = stockage.ajouter_poste(Poste(nom="PC-01"))
    usager = stockage.ajouter_usager(Usager(nom="Aminata", matricule="ETU001"))
    assert poste.id is not None
    assert usager.id is not None
    fin = LUNDI_8H + timedelta(hours=1)
    stockage.ajouter_session(
        Session(poste_id=poste.id, usager_id=usager.id, debut=LUNDI_8H, fin=fin)
    )
    assert stockage.sessions_chevauchant(fin, fin + timedelta(hours=1)) == []
    assert stockage.sessions_chevauchant(LUNDI_8H - timedelta(hours=1), LUNDI_8H) == []


def test_sans_variable_le_stockage_par_defaut_est_sqlite(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    stockage = creer_stockage({})
    assert type(stockage).__name__ == "StockageSqlite"
    assert (tmp_path / "donnees" / "centre.db").exists()


def test_memoire_reste_disponible() -> None:
    assert type(creer_stockage({VARIABLE_BASE: "memoire"})).__name__ == "StockageMemoire"
