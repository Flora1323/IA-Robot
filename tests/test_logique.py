from robots.environnement import Robot, Materiau, EtatMateriau
from robots.logique import (
    construire_faits, regle_charger, decider, executer, actualiser_faits
)

AFFECTATION = {"M1": "R1", "M2": "R1"}


def monde(position, charge, etat_m1, etat_m2):
    """Petit monde de test : un robot R1 et deux matériaux M1, M2."""
    robot = Robot("R1", 10, position, (5, 4), charge)
    m1 = Materiau("M1", "Bois", 4, (1, 3), etat_m1)
    m2 = Materiau("M2", "Acier", 6, (1, 5), etat_m2)
    return robot, [m1, m2]


def test_charger_autorise_0_plus_4():
    robot, materiaux = monde((1, 3), 0, EtatMateriau.AU_STOCK, EtatMateriau.AU_STOCK)
    faits = construire_faits([robot], materiaux, AFFECTATION)
    assert regle_charger(faits, "R1") == ("charger", "M1")


def test_charger_refuse_8_plus_4():
    robot, materiaux = monde((1, 3), 8, EtatMateriau.AU_STOCK, EtatMateriau.LIVRE)
    faits = construire_faits([robot], materiaux, AFFECTATION)
    assert regle_charger(faits, "R1") is None      # 8 + 4 > 10


def test_prochain_materiau():
    robot, materiaux = monde((1, 3), 4, EtatMateriau.TRANSPORTE, EtatMateriau.AU_STOCK)
    faits = construire_faits([robot], materiaux, AFFECTATION)
    nom, action = decider(faits, "R1")
    assert action == ("aller_vers", (1, 5))


def test_rejoindre_depot():
    robot, materiaux = monde((1, 5), 10, EtatMateriau.TRANSPORTE, EtatMateriau.TRANSPORTE)
    faits = construire_faits([robot], materiaux, AFFECTATION)
    nom, action = decider(faits, "R1")
    assert action == ("aller_vers", (5, 4))


def test_decharger_au_depot():
    robot, materiaux = monde((5, 4), 10, EtatMateriau.TRANSPORTE, EtatMateriau.TRANSPORTE)
    faits = construire_faits([robot], materiaux, AFFECTATION)
    nom, action = decider(faits, "R1")
    assert action == ("decharger",)


def test_faits_actualises_apres_chargement():
    robot, materiaux = monde((1, 3), 0, EtatMateriau.AU_STOCK, EtatMateriau.AU_STOCK)
    faits = construire_faits([robot], materiaux, AFFECTATION)
    nom, action = decider(faits, "R1")
    executer(action, robot, materiaux)
    faits = actualiser_faits([robot], materiaux, AFFECTATION)
    assert ("transporte", "M1") in faits
    assert ("au_stock", "M1") not in faits
    assert ("charge", "R1", 4) in faits