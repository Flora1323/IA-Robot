import heapq
from robots.environnement import Case, Grille, distance_manhattan


def voisins(case: Case, grille: Grille) -> list[Case]:
    """Retourne les cases voisines (haut, bas, gauche, droite) valides."""
    decalages = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    resultat = []
    ligne, colonne = case
    for dl, dc in decalages:
        # Calculer la position voisine
        voisine = (ligne + dl, colonne + dc)

        # Vérifier si la case est valide
        if grille.est_valide(voisine):
            resultat.append(voisine)
    return resultat

def reconstruire_chemin(parent: dict, but: Case) -> list[Case]:
    chemin = []
    case = but

    while case is not None:
        chemin.append(case)       
        case = parent.get(case)   

    chemin.reverse()             

    return chemin

def astar(grille: Grille, depart: Case, but: Case) -> list[Case] | None:
    """Retourne le plus court chemin de depart à but (les deux inclus),
    ou None s'il n'existe pas."""

    # vérifier la validité du départ et du but
    if not grille.est_valide(depart) or not grille.est_valide(but):
        return None

    file = [(distance_manhattan(depart, but), 0, depart)]
    meilleur_g = {depart: 0}
    parent = {depart: None}

    while file:
        f, g, courant = heapq.heappop(file)

        if g > meilleur_g[courant]:
            continue

        if courant == but:
            # retourne le chemin reconstruit
            return reconstruire_chemin(parent, but)

        for v in voisins(courant, grille):
            nouveau_g = g + 1

            # vérifie si le voisin est inconnu
            # ou si on a trouvé un meilleur chemin
            if v not in meilleur_g or nouveau_g < meilleur_g[v]:

                # met à jour le meilleur coût
                meilleur_g[v] = nouveau_g

                # enregistre le parent
                parent[v] = courant

                # ajoute le voisin dans la file
                heapq.heappush(
                    file,
                    (nouveau_g + distance_manhattan(v, but),
                     nouveau_g,
                     v)
                )

    return None