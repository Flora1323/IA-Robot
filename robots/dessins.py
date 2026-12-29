"""Dessins de l'interface : robots, entrepôts, matériaux, obstacles.

Chaque fonction reçoit (x, y), le coin en haut à gauche de la case, en pixels.
Les nombres ajoutés à x et y sont prévus pour des cases de 80 pixels.
"""


def dessiner_sol(canvas, x, y, taille):
    canvas.create_rectangle(x, y, x + taille, y + taille, fill="#f4f1ea", outline="#cfc8ba")


def dessiner_obstacle(canvas, x, y, taille):
    """Un mur de briques."""
    canvas.create_rectangle(x, y, x + taille, y + taille, fill="#8d8d8d", outline="#cfc8ba")
    hauteur = taille // 4
    for rangee in range(4):
        haut = y + rangee * hauteur
        # une rangée sur deux est décalée, comme dans un vrai mur
        if rangee % 2 == 0:
            limites = [0, 40, 80]
        else:
            limites = [0, 20, 60, 80]
        for gauche, droite in zip(limites, limites[1:]):
            canvas.create_rectangle(x + gauche + 1, haut + 1, x + droite - 1, haut + hauteur - 1,
                                    fill="#b5533c", outline="")


def dessiner_entrepot(canvas, x, y, nom, couleur):
    """Un entrepôt : toit, murs et porte de garage à la couleur du robot."""
    canvas.create_rectangle(x + 10, y + 32, x + 70, y + 74, fill="#e3e7ec", outline="#4a5563", width=2)
    canvas.create_polygon(x + 4, y + 33, x + 40, y + 6, x + 76, y + 33,
                          fill=couleur, outline="#4a5563", width=2)
    canvas.create_rectangle(x + 20, y + 44, x + 60, y + 74, fill="#7b8794", outline="#4a5563")
    for h in (50, 56, 62, 68):
        canvas.create_line(x + 20, y + h, x + 60, y + h, fill="#5d6875")
    canvas.create_text(x + 40, y + 24, text=nom, fill="white", font=("Arial", 13, "bold"))


def dessiner_robot(canvas, x, y, robot, couleur):
    """Un petit robot, avec sa charge écrite en bas."""
    contour = "#2b2f36"
    # antenne
    canvas.create_line(x + 40, y + 13, x + 40, y + 6, fill=contour, width=2)
    canvas.create_oval(x + 37, y + 2, x + 43, y + 8, fill="#ffd43b", outline=contour)
    # tête, yeux
    canvas.create_rectangle(x + 23, y + 12, x + 57, y + 32, fill=couleur, outline=contour, width=2)
    for oeil in (32, 48):
        canvas.create_oval(x + oeil - 5, y + 16, x + oeil + 5, y + 26, fill="white", outline=contour)
        canvas.create_oval(x + oeil - 2, y + 19, x + oeil + 2, y + 23, fill=contour, outline="")
    # bras
    canvas.create_line(x + 20, y + 38, x + 12, y + 50, fill=contour, width=4)
    canvas.create_line(x + 60, y + 38, x + 68, y + 50, fill=contour, width=4)
    # corps
    canvas.create_rectangle(x + 20, y + 34, x + 60, y + 56, fill=couleur, outline=contour, width=2)
    canvas.create_text(x + 40, y + 45, text=robot.id, fill="white", font=("Arial", 13, "bold"))
    # roues
    for roue in (28, 52):
        canvas.create_oval(x + roue - 5, y + 54, x + roue + 5, y + 64, fill=contour, outline="")
    # charge, sur une étiquette blanche qui cache le texte du matériau en dessous
    canvas.create_rectangle(x + 3, y + 63, x + 77, y + 78, fill="white", outline=couleur)
    canvas.create_text(x + 40, y + 71, text=f"{robot.charge}/{robot.capacite} kg",
                       fill=contour, font=("Arial", 10, "bold"))


def dessiner_materiau(canvas, x, y, materiau):
    """Choisit le dessin selon la nature du matériau, puis écrit son nom et son poids."""
    if materiau.nature == "Bois":
        dessiner_bois(canvas, x, y)
    elif materiau.nature == "Acier":
        dessiner_acier(canvas, x, y)
    elif materiau.nature == "Plastique":
        dessiner_plastique(canvas, x, y)
    else:
        dessiner_aluminium(canvas, x, y)
    canvas.create_text(x + 40, y + 68, text=f"{materiau.id} · {materiau.poids} kg",
                       fill="#2b2f36", font=("Arial", 11, "bold"))


def dessiner_bois(canvas, x, y):
    """Trois rondins empilés."""
    for cx, cy in [(27, 44), (53, 44), (40, 22)]:
        canvas.create_oval(x + cx - 13, y + cy - 13, x + cx + 13, y + cy + 13,
                           fill="#d9a566", outline="#6b4423", width=3)
        canvas.create_oval(x + cx - 7, y + cy - 7, x + cx + 7, y + cy + 7, outline="#a8743f")
        canvas.create_oval(x + cx - 2, y + cy - 2, x + cx + 2, y + cy + 2, fill="#a8743f", outline="")


def dessiner_acier(canvas, x, y):
    """Une poutre en I."""
    points = [16, 10, 64, 10, 64, 21, 46, 21, 46, 45, 64, 45,
              64, 56, 16, 56, 16, 45, 34, 45, 34, 21, 16, 21]
    decales = []
    for i in range(0, len(points), 2):
        decales.append(x + points[i])
        decales.append(y + points[i + 1])
    canvas.create_polygon(decales, fill="#5f7183", outline="#2f3b47", width=2)
    canvas.create_line(x + 19, y + 13, x + 61, y + 13, fill="#a9b8c6", width=2)


def dessiner_plastique(canvas, x, y):
    """Un bidon bleu."""
    canvas.create_rectangle(x + 32, y + 7, x + 48, y + 15, fill="#e8590c", outline="#0b5394")
    canvas.create_rectangle(x + 22, y + 15, x + 58, y + 57, fill="#3fa7e0", outline="#0b5394", width=2)
    canvas.create_rectangle(x + 28, y + 27, x + 52, y + 45, fill="white", outline="#0b5394")
    canvas.create_text(x + 40, y + 36, text="PET", fill="#0b5394", font=("Arial", 9, "bold"))


def dessiner_aluminium(canvas, x, y):
    """Trois lingots brillants empilés."""
    for gauche, haut in [(9, 36), (41, 36), (25, 15)]:
        canvas.create_polygon(x + gauche + 5, y + haut, x + gauche + 25, y + haut,
                              x + gauche + 30, y + haut + 20, x + gauche, y + haut + 20,
                              fill="#d5dbe1", outline="#7c8791", width=2)
        canvas.create_line(x + gauche + 9, y + haut + 5, x + gauche + 20, y + haut + 5,
                           fill="white", width=2)
