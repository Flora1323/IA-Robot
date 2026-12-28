from robots.environnement import EtatMateriau, charger, decharger

# 1. Construire les faits à partir des objets de l'environnement

def construire_faits(robots, materiaux, affectation):
    """
    robots      : liste d'objets Robot
    materiaux   : liste d'objets Materiau
    affectation : dictionnaire du CSP, par exemple {"M1": "R1", "M2": "R1", ...}
    """
    faits = set()
    for robot in robots:
        faits.add(("position", robot.id, robot.position[0], robot.position[1]))
        faits.add(("depot", robot.id, robot.depot[0], robot.depot[1]))
        faits.add(("charge", robot.id, robot.charge))
        faits.add(("capacite", robot.id, robot.capacite))
    for materiau in materiaux:
        faits.add(("affecte", materiau.id, affectation[materiau.id]))
        faits.add(("poids", materiau.id, materiau.poids))
        faits.add(("lieu", materiau.id, materiau.position[0], materiau.position[1]))
        if materiau.etat == EtatMateriau.AU_STOCK:
            faits.add(("au_stock", materiau.id))
        elif materiau.etat == EtatMateriau.TRANSPORTE:
            faits.add(("transporte", materiau.id))
        else:
            faits.add(("livre", materiau.id))
    return faits

# 2. Petites fonctions de lecture des faits

def trouver(faits, predicat, sujet):
    """Retourne le premier fait dont le nom est `predicat` et le 2e élément `sujet`."""
    for fait in faits:
        if fait[0] == predicat and fait[1] == sujet:
            return fait
    return None
def position_de(faits, robot):
    fait = trouver(faits, "position", robot)
    return (fait[2], fait[3])
def depot_de(faits, robot):
    fait = trouver(faits, "depot", robot)
    return (fait[2], fait[3])
def charge_de(faits, robot):
    return trouver(faits, "charge", robot)[2]
def capacite_de(faits, robot):
    return trouver(faits, "capacite", robot)[2]
def poids_de(faits, materiau):
    return trouver(faits, "poids", materiau)[2]
def lieu_de(faits, materiau):
    fait = trouver(faits, "lieu", materiau)
    return (fait[2], fait[3])
def materiaux_au_stock(faits, robot):
    """Matériaux affectés à `robot` et encore au stock."""
    resultat = []
    for fait in faits:
        if fait[0] == "affecte" and fait[2] == robot:
            materiau = fait[1]
            if ("au_stock", materiau) in faits:
                resultat.append(materiau)
    return sorted(resultat)          # sorted : résultat toujours dans le même ordre
def materiaux_chargeables(faits, robot):
    """Matériaux au stock qui rentrent encore dans la capacité du robot."""
    resultat = []
    for materiau in materiaux_au_stock(faits, robot):
        if charge_de(faits, robot) + poids_de(faits, materiau) <= capacite_de(faits, robot):
            resultat.append(materiau)
    return resultat
def distance(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

# 3. Les 4 règles : retournent une action, ou None si elles ne s'appliquent pas

def regle_decharger(faits, robot):
    """Règle 4 : au dépôt, avec une charge, et plus rien à charger -> décharger."""
    if (position_de(faits, robot) == depot_de(faits, robot)
            and charge_de(faits, robot) > 0
            and materiaux_chargeables(faits, robot) == []):
        return ("decharger",)
    return None
def regle_charger(faits, robot):
    """Règle 1 : sur un matériau affecté, et 0 + poids <= capacité -> charger."""
    position = position_de(faits, robot)
    for materiau in materiaux_chargeables(faits, robot):
        if lieu_de(faits, materiau) == position:
            return ("charger", materiau)
    return None
def regle_prochain_materiau(faits, robot):
    """Règle 2 : il reste un matériau à charger -> aller vers le plus proche."""
    candidats = materiaux_chargeables(faits, robot)
    if candidats == []:
        return None
    position = position_de(faits, robot)
    plus_proche = min(candidats, key=lambda m: (distance(position, lieu_de(faits, m)), m))
    return ("aller_vers", lieu_de(faits, plus_proche))
def regle_aller_depot(faits, robot):
    """Règle 3 : plus rien à charger, on porte quelque chose -> aller au dépôt."""
    if (materiaux_chargeables(faits, robot) == []
            and charge_de(faits, robot) > 0
            and position_de(faits, robot) != depot_de(faits, robot)):
        return ("aller_vers", depot_de(faits, robot))
    return None
# Ordre de priorité : la première règle qui s'applique gagne
REGLES = [
    ("R4 décharger", regle_decharger),
    ("R1 charger", regle_charger),
    ("R2 rejoindre le prochain matériau", regle_prochain_materiau),
    ("R3 rejoindre le dépôt", regle_aller_depot),
]

# 4. Mécanisme d'inférence

def decider(faits, robot, afficher=True):
    """Teste les règles dans l'ordre. Retourne (nom_regle, action) ou None."""
    for nom, regle in REGLES:
        action = regle(faits, robot)
        if action is not None:
            if afficher:
                print(f"[{robot}] règle déclenchée : {nom} -> {action}")
            return (nom, action)
    return None

# 5. Exécuter une action et actualiser les faits

def executer(action, robot, materiaux):
    """
    Exécute charger / décharger sur les VRAIS objets (via environnement.py).
    robot     : objet Robot
    materiaux : liste d'objets Materiau
    Pour "aller_vers", le déplacement est fait par la simulation (avec A*).
    """
    if action[0] == "charger":
        for materiau in materiaux:
            if materiau.id == action[1]:
                charger(robot, materiau)
    elif action[0] == "decharger":
        decharger(robot)
def actualiser_faits(robots, materiaux, affectation):
    """On reconstruit les faits à partir des objets, qui sont la source de vérité."""
    return construire_faits(robots, materiaux, affectation)