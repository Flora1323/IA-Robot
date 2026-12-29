import tkinter as tk

from robots.astar import astar
from robots.dessins import (
    dessiner_entrepot, dessiner_materiau, dessiner_obstacle,
    dessiner_robot, dessiner_sol
)
from robots.environnement import (
    EtatMateriau, charger, creer_environnement, decharger, deplacer
)

TAILLE = 80
HAUTEUR_BAS = 50
COULEURS = {"R1": "#d6453d", "R2": "#e8890c"}


def dessiner(canvas, grille, robots, materiaux):
    canvas.delete("all")

    # 1. Les cases
    for ligne in range(grille.nb_lignes):
        for colonne in range(grille.nb_colonnes):
            x = colonne * TAILLE
            y = ligne * TAILLE

            if (ligne, colonne) in grille.obstacles:
                dessiner_obstacle(canvas, x, y, TAILLE)
            else:
                dessiner_sol(canvas, x, y, TAILLE)

    # 2. Les dépôts
    for robot in robots:
        ligne, colonne = robot.depot
        dessiner_entrepot(
            canvas, colonne * TAILLE, ligne * TAILLE,
            "D" + robot.id[1:], COULEURS[robot.id]
        )

    # 3. Les matériaux au stock
    for materiau in materiaux:
        if materiau.etat == EtatMateriau.AU_STOCK:
            ligne, colonne = materiau.position
            dessiner_materiau(
                canvas, colonne * TAILLE, ligne * TAILLE, materiau
            )

    # 4. Les robots
    for robot in robots:
        ligne, colonne = robot.position
        dessiner_robot(
            canvas, colonne * TAILLE, ligne * TAILLE,
            robot, COULEURS[robot.id]
        )


def preparer_plan(grille, robot, materiau):
    """Retourne la liste des actions pour livrer le matériau."""

    plan = []

    # Aller jusqu'au matériau
    chemin_aller = astar(grille, robot.position, materiau.position)

    for case in chemin_aller[1:]:
        plan.append(("deplacer", case))

    #  charger le matériau
    plan.append(("charger", materiau))

    #  calculer le chemin retour vers le dépôt
    chemin_retour = astar(grille, materiau.position, robot.depot)

    for case in chemin_retour[1:]:
        plan.append(("deplacer", case))

    # décharger le matériau
    plan.append(("decharger",))

    return plan


def executer_action(action, robot, grille):
    """Exécute une seule action du plan."""

    if action[0] == "deplacer":
        deplacer(robot, action[1], grille)

    # TODO 2a : charger le matériau
    elif action[0] == "charger":
        charger(robot, action[1])

    # TODO 2b : décharger le matériau
    elif action[0] == "decharger":
        decharger(robot)


def main():
    grille, robots, materiaux = creer_environnement()

    r1 = robots[0]
    m1 = materiaux[0]

    plan = preparer_plan(grille, r1, m1)

    largeur = grille.nb_colonnes * TAILLE
    hauteur = grille.nb_lignes * TAILLE

    fenetre = tk.Tk()
    fenetre.title("Robots autonomes")

    canvas = tk.Canvas(
        fenetre,
        width=largeur,
        height=hauteur,
        highlightthickness=0
    )
    canvas.pack()

    def pas_suivant():
        """Exécute la prochaine action et redessine."""

        action = plan.pop(0)
        executer_action(action, r1, grille)
        dessiner(canvas, grille, robots, materiaux)

        if not plan:
            bouton.config(text="Terminé", state="disabled")

    bouton = tk.Button(
        fenetre,
        text="Pas suivant",
        command=pas_suivant
    )
    bouton.pack(pady=10)

    fenetre.geometry(f"{largeur}x{hauteur + HAUTEUR_BAS}")
    fenetre.after(
        200,
        lambda: fenetre.geometry(
            f"{largeur}x{hauteur + HAUTEUR_BAS + 1}"
        )
    )

    dessiner(canvas, grille, robots, materiaux)

    fenetre.lift()
    fenetre.attributes("-topmost", True)
    fenetre.after(500, lambda: fenetre.attributes("-topmost", False))

    fenetre.mainloop()


if __name__ == "__main__":
    main()