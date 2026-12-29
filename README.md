# IA-Robot

# Module environnement (étape 1)

Fichier : `robots/environnement.py`. Il décrit l'entrepôt (grille, robots, matériaux)
et les trois actions possibles : se déplacer, charger, décharger.

## Convention de coordonnées

Une case est un couple `(ligne, colonne)`, numérotés à partir de 0.
`(0, 0)` est en haut à gauche. La première valeur est la ligne (de haut en bas),
la seconde la colonne (de gauche à droite). Type : `Case = tuple[int, int]`.

## Structures de données

| Élément | Attributs |
|---|---|
| `EtatMateriau` (Enum) | `AU_STOCK`, `TRANSPORTE`, `LIVRE` |
| `Materiau` | `id`, `nature`, `poids`, `position`, `etat` (`AU_STOCK` par défaut) |
| `Robot` | `id`, `capacite`, `position`, `depot`, `charge` (0), `materiaux_portes` (liste vide) |
| `Grille` | `nb_lignes`, `nb_colonnes`, `obstacles` (ensemble de cases) |

## Fonctions

| Fonction | Rôle | Refus (`ActionImpossible`) si... |
|---|---|---|
| `Grille.est_valide(case)` | `True` si la case est dans la grille et n'est pas un obstacle | (ne lève rien) |
| `distance_manhattan(a, b)` | distance en pas orthogonaux entre deux cases | (ne lève rien) |
| `deplacer(robot, destination, grille)` | déplace le robot d'une case | case invalide, ou distance différente de 1 |
| `charger(robot, materiau)` | le robot charge le matériau situé sur sa case | matériau pas au stock, robot pas sur sa case, capacité dépassée |
| `decharger(robot)` | le robot dépose tout ce qu'il porte, sur son dépôt | robot pas sur son dépôt, ou rien à décharger |
| `afficher(grille, robots, materiaux)` | affiche la grille en texte | (ne lève rien) |
| `creer_environnement()` | retourne `(grille, robots, materiaux)` de l'énoncé | (ne lève rien) |

## Gestion des refus

Toute action invalide lève `ActionImpossible` (dans `robots/exceptions.py`).
Le message est de la forme `action impossible car <raison>`, et la raison seule
est disponible dans `e.raison`. Une action refusée ne modifie rien.

## Exemple

```python
from robots.environnement import creer_environnement, deplacer, charger
from robots.exceptions import ActionImpossible

grille, robots, materiaux = creer_environnement()
r1, m1 = robots[0], materiaux[0]
try:
    deplacer(r1, (1, 1), grille)
except ActionImpossible as e:
    print(e)
```

## Limites assumées

- `deplacer` ne vérifie pas si la case est occupée par un autre robot :
  c'est le rôle du protocole d'échange d'intentions (étape 5).
- Un robot ne reste pas sur place avec `deplacer` : pour attendre, on n'appelle rien.

## Lancer les tests

Depuis la racine du projet : `python3 test_environnement.py`

## 2. Recherche heuristique : A*

### 2.1 Formalisation du problème

Le problème consiste à trouver le plus court chemin d'une case de départ à une case
but dans la grille 6 × 6, en contournant les obstacles (2, 2), (3, 2) et (3, 3).

- **États** : les cases libres de la grille, notées (ligne, colonne). Les obstacles
  appartiennent à l'environnement et non à l'état.
- **État initial** : la case de départ, passée en paramètre (position du robot).
- **But** : la case but, passée en paramètre (position d'un matériau ou dépôt du robot).
- **Opérateurs** : les quatre pas orthogonaux (haut, bas, gauche, droite). Un pas est
  applicable si la case d'arrivée est dans la grille et n'est pas un obstacle. Cette
  condition est celle de `Grille.est_valide`, utilisée par la fonction `voisins`.
- **Transition** : (l, c) devient (l + dl, c + dc), avec (dl, dc) parmi
  (−1, 0), (1, 0), (0, −1), (0, 1).
- **Coût** : 1 par pas. Le coût d'un chemin est donc son nombre de pas.

### 2.2 Algorithme et choix d'implémentation

A* est implémenté dans `robots/astar.py`, sans bibliothèque de recherche. Il explore
en priorité la case dont f(n) = g(n) + h(n) est minimal, où g(n) est le coût déjà
parcouru et h(n) l'estimation du coût restant.

Trois structures de données :

- une **file de priorité** (`heapq`) contenant des triplets (f, g, case), qui restitue
  toujours la case de plus petit f ;
- un dictionnaire **`meilleur_g`** qui retient, pour chaque case rencontrée, le plus
  petit coût connu depuis le départ ;
- un dictionnaire **`parent`** qui retient, pour chaque case, la case d'où l'on vient.
  Il permet de reconstruire le chemin en remontant du but vers le départ
  (`reconstruire_chemin`).

Une même case peut être ajoutée plusieurs fois à la file si l'on découvre un chemin
moins coûteux pour y arriver. Quand une ancienne entrée ressort, son g est supérieur
à `meilleur_g` : l'entrée est périmée et ignorée.

Le test du but est fait **à la sortie de la file**, et non quand on découvre le but
parmi les voisins. À la découverte, un chemin moins coûteux pourrait encore se trouver
dans la file. À la sortie, toute autre entrée a un f supérieur ou égal, donc aucun
chemin ne peut être meilleur.

La fonction `astar(grille, depart, but)` retourne la liste des cases du chemin,
**départ et but compris**, ou `None` s'il n'existe pas de chemin. Le coût vaut
`len(chemin) - 1`. Pour exécuter le chemin avec `deplacer`, on parcourt `chemin[1:]`.

### 2.3 Heuristique : admissibilité et cohérence

L'heuristique choisie est la distance de Manhattan :

h(n) = |ligne_n − ligne_but| + |colonne_n − colonne_but|

**Admissibilité.** Un pas orthogonal modifie une seule des deux coordonnées, de
exactement 1. Il fait donc varier h d'au plus 1. Tout chemin de n au but doit amener
h de h(n) à 0 (valeur au but), donc il compte au moins h(n) pas. Le coût réel minimal
est donc supérieur ou égal à h(n) : h ne surestime jamais. Dans l'exemple de l'énoncé,
de (2, 1) à (2, 3) avec (2, 2) bloquée, h = 2 alors que le coût optimal vaut 4 (chemin
(2, 1) → (1, 1) → (1, 2) → (1, 3) → (2, 3)) : l'obstacle impose un détour, et h
sous-estime, ce qui est permis.

**Cohérence.** Pour deux cases voisines n et n', reliées par un pas de coût 1,
h(n) ≤ 1 + h(n'), car un pas fait varier h d'au plus 1. Une heuristique cohérente est
admissible, et garantit que f ne diminue jamais le long d'un chemin : chaque case est
alors expansée avec son coût optimal. Le code reste correct même sans cette propriété,
puisqu'il réinsère une case lorsqu'un meilleur coût est trouvé.

### 2.4 Cas limites

- **Départ = but** : le chemin retourné est `[départ]`, de coût 0, sans cas particulier.
- **Départ ou but invalide** (hors grille ou obstacle) : `None` immédiatement.
- **Absence de chemin** : l'espace d'états est fini (au plus 36 cases) et une case n'est
  réinsérée que si son coût strictement diminue, donc l'algorithme termine toujours. Si
  la file se vide sans avoir atteint le but, toutes les cases accessibles ont été
  explorées : il n'existe pas de chemin et la fonction retourne `None`.

### 2.5 Validation (test T1)

Le fichier `test_astar.py` vérifie avec des `assert` :

- le contournement de (2, 2) de l'énoncé : chemin
  [(2, 1), (1, 1), (1, 2), (1, 3), (2, 3)], de coût 4 ;
- départ = but, but enfermé par des obstacles, et but situé dans un obstacle
  (résultat `None` pour les deux derniers) ;
- un cas sans détour, (1, 3) vers (5, 4), de coût 5 égal à la distance de Manhattan ;
- l'exécution du chemin trouvé avec `deplacer` : le robot arrive bien à destination.

Tous les tests passent.