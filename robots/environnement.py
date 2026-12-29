from dataclasses import dataclass, field
from enum import Enum

from robots.exceptions import ActionImpossible

Case = tuple[int, int]  # (ligne, colonne), à partir de zéro


class EtatMateriau(Enum):
    AU_STOCK = 1
    TRANSPORTE = 2
    LIVRE = 3

@dataclass
class Materiau:
    id: str
    nature: str
    poids: int
    position: Case   
    etat: EtatMateriau = EtatMateriau.AU_STOCK    #AU_STOCK par défaut


@dataclass
class Robot:
    id: str
    capacite: int
    position: Case    
    depot: Case   
    charge: int = 0   #0 par défaut
    materiaux_portes: list = field(default_factory=list)   # liste vide par défaut

class Grille:
    def __init__(self, nb_lignes: int, nb_colonnes: int, obstacles: set[Case]):
        self.nb_lignes = nb_lignes
        self.nb_colonnes = nb_colonnes
        self.obstacles = obstacles

    def est_valide(self, case: Case) -> bool:
        """True si la case est dans la grille ET n'est pas un obstacle."""
        ligne, colonne = case
        return (0 <= ligne < self.nb_lignes
                and 0 <= colonne < self.nb_colonnes
                and case not in self.obstacles)


def distance_manhattan(a: Case, b: Case) -> int:
    ligne_a, colonne_a = a #récupère les coordonnées
    ligne_b, colonne_b = b
    
    return abs(ligne_a - ligne_b) + abs(colonne_a - colonne_b) #on utilise les valeurs absolues
    #nombre de cases à parcourir horizontalement + le nombre de cases à parcourir verticalement.

def deplacer(robot: Robot, destination: Case, grille: Grille) -> None:
    if not grille.est_valide(destination):
        raise ActionImpossible(f"la case {destination} est hors grille ou est un obstacle")
    if distance_manhattan(robot.position, destination) != 1: #avance plus de 1
        raise ActionImpossible (f"la distance {distance_manhattan(robot.position, destination)} n'est pas une distance admissible")
    robot.position = destination


def charger(robot: Robot, materiau: Materiau) -> None:
    if materiau.etat != EtatMateriau.AU_STOCK:
        raise ActionImpossible(f"le matériau {materiau.id} n'est pas au stock")

    if robot.position != materiau.position:
        raise ActionImpossible(f"le robot {robot.id} est en {robot.position} et le matériau "
    f"{materiau.id} en {materiau.position}")

    if robot.charge + materiau.poids > robot.capacite:
        raise ActionImpossible(
            f"{robot.id} porte {robot.charge} kg, ajouter {materiau.poids} kg "
    f"dépasserait sa capacité de {robot.capacite} kg")
    # Les 3 effets
    robot.charge += materiau.poids # 1. augmenter la charge du robot du poids du matériau
    robot.materiaux_portes.append(materiau) # 2. ajouter le matériau à la liste robot.materiaux_portes
    materiau.etat = EtatMateriau.TRANSPORTE # 3. passer l'état du matériau à TRANSPORTE


def decharger(robot: Robot) -> None:
    if robot.position != robot.depot:
        raise ActionImpossible(f"le robot {robot.id} n'est pas sur son dépôt {robot.depot}")
    
    if not robot.materiaux_portes:
        raise ActionImpossible(f"le robot {robot.id} ne porte aucun matériau")
    
    for materiau in robot.materiaux_portes:
        materiau.etat = EtatMateriau.LIVRE
        materiau.position = robot.depot
    
    robot.charge = 0 #on remet le poids à 0
    robot.materiaux_portes.clear() #vide la liste des matériaux


def afficher(grille, robots, materiaux) -> None:
    tableau = [["." for colonne in range(grille.nb_colonnes)]
               for ligne in range(grille.nb_lignes)]

    # 1. obstacles : "#" 
    
    for case in grille.obstacles:
        ligne, colonne = case
        tableau[ligne][colonne] = "#"
    
    # 2. dépôts : pour chaque robot, à robot.depot, écrire "D" + son numéro
    
    for robot in robots:
        ligne, colonne = robot.depot
        tableau[ligne][colonne] = "D" + robot.id[1:]     # "R1"[1:] donne "1"

    # 3. matériaux au stock : à materiau.position, écrire materiau.id
    
    for materiau in materiaux:
        if materiau.etat == EtatMateriau.AU_STOCK:
            ligne, colonne = materiau.position
            tableau[ligne][colonne] = materiau.id
    
    # 4. robots : à robot.position, écrire robot.id
    
    for robot in robots:
        ligne, colonne = robot.position
        tableau[ligne][colonne] = robot.id

    # Affichage

    for ligne in tableau:
        print(" ".join(case.ljust(2) for case in ligne))

def creer_environnement():
    g = Grille(6, 6, {(2, 2), (3, 2), (3, 3)})
    robots = [Robot("R1", 10, (1, 0), (5, 4)), Robot("R2", 8, (4, 0), (5, 5))]
    materiaux = [
        Materiau("M1", "Bois", 4, (1, 3)),
        Materiau("M2", "Acier", 6, (1, 5)),
        Materiau("M3", "Plastique", 3, (4, 1)),
        Materiau("M4", "Aluminium", 5, (4, 4)),
    ]
    return g, robots, materiaux

    """Crée l'environnement nominal de l'énoncé.

    Retourne un triplet (grille, robots, materiaux) :
    - grille : Grille 6x6 avec les obstacles (2, 2), (3, 2) et (3, 3)
    - robots : liste [R1, R2]
    - materiaux : liste [M1, M2, M3, M4]
    """