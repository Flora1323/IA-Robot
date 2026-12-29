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