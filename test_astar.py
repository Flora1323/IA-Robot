from robots.astar import astar
from robots.environnement import creer_environnement, deplacer, Grille

g, robots, materiaux = creer_environnement()

# T1 : contournement de (2, 2), coût 4
chemin = astar(g, (2, 1), (2, 3))
assert chemin == [(2, 1), (1, 1), (1, 2), (1, 3), (2, 3)]
assert len(chemin) - 1 == 4

# départ = but
assert astar(g, (1, 1), (1, 1)) == [(1, 1)]

# but inaccessible (case enfermée) et but dans un obstacle
g2 = Grille(3, 3, {(0, 1), (1, 0), (1, 1)})
assert astar(g2, (0, 0), (2, 2)) is None
assert astar(g, (1, 1), (2, 2)) is None

# coût optimal = distance de Manhattan quand rien ne gêne
assert len(astar(g, (1, 3), (5, 4))) - 1 == 5

# le chemin est exécutable : on le rejoue avec deplacer (étape 1 + étape 2)
r1 = robots[0]
chemin = astar(g, r1.position, (1, 3))
for case in chemin[1:]:
    deplacer(r1, case, g)
assert r1.position == (1, 3)

print("tous les tests A* passent")