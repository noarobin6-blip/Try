"""Anime un épisode sous Blender (Cycles) à partir des états image par image.

    python film.py plan.json dossier debut fin [largeur hauteur echantillons]

plan.json : {"ciel": "jour|soir|nuit", "etats": [...]}, les états venant de monter.etats_3d.
Les décors reprennent les briques de ville.py (placé à côté de ce fichier).
"""

import json
import math
import os
import random
import sys

import bpy
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
PLAN_FILM, DOSSIER, DEBUT, FIN = ARGS[0], ARGS[1], int(ARGS[2]), int(ARGS[3])
LARG, HAUT, ECH = (int(a) for a in ARGS[4:7]) if len(ARGS) > 6 else (720, 1280, 20)

# reprend les fonctions de ville.py (matières, blocs, façades, mairie, clé...) sans sa mise en scène
source = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ville.py"), encoding="utf-8").read()
sys.argv = ["ville.py", "inutile.jpg"]
exec(source.split("# ---------------------------------------------------------------- mise en place")[0])

film = json.load(open(PLAN_FILM))
CIELS = {  # horizon, milieu, zénith, force de la lumière principale, couleur, étoiles
    "nuit": ("#d9788f", "#46357c", "#0a0d33", 1.0, (0.5, 0.6, 1.0), True),
    "soir": ("#ffb27a", "#d0668f", "#2b2a6e", 1.7, (1.0, 0.72, 0.55), False),
    "jour": ("#dff2ff", "#8fc8ff", "#2f7fd8", 3.0, (1.0, 0.95, 0.86), False),
}


def vide(nom, pos=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(nom, None)
    scene.collection.objects.link(o)
    o.location = pos
    o.parent = parent
    return o


def groupe(fonction, *a):
    """Range sous un même parent tout ce que `fonction` ajoute à la scène."""
    avant = set(scene.collection.objects)
    parent = vide("groupe")
    fonction(*a)
    for o in set(scene.collection.objects) - avant - {parent}:
        if o.parent is None:
            o.parent = parent
    return parent


def montrer(parent, oui):
    for o in [parent, *parent.children_recursive]:
        o.hide_render = not oui


def ciel_de(nom):
    horizon, milieu_c, zenith, force, teinte, etoiles = CIELS[nom]
    monde = bpy.data.worlds.new(nom)
    scene.world = monde
    monde.use_nodes = True
    nt = monde.node_tree
    coord, axes = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
    rampe = nt.nodes.new("ShaderNodeValToRGB")
    els = rampe.color_ramp.elements
    els[0].position, els[0].color = 0.0, (*lineaire(horizon), 1)
    els[1].position, els[1].color = 0.55, (*lineaire(zenith), 1)
    els.new(0.18).color = (*lineaire(milieu_c), 1)
    nt.links.new(coord.outputs["Generated"], axes.inputs[0])
    nt.links.new(axes.outputs["Z"], rampe.inputs["Fac"])
    nt.links.new(rampe.outputs["Color"], nt.nodes["Background"].inputs["Color"])
    soleil = bpy.data.lights.new("soleil", "SUN")
    soleil.energy, soleil.color, soleil.angle = force, teinte, 0.08
    o = bpy.data.objects.new("soleil", soleil)
    o.rotation_euler = (math.radians(48), math.radians(-28), 0)
    scene.collection.objects.link(o)
    if etoiles:
        e = mat("#ffffff", 1, 0, 5)
        for _ in range(180):
            bloc((0.09, 0.09, 0.09), (random.uniform(-30, 30), 45, random.uniform(9, 44)), e, arrondi=0.0)
        rond("uv_sphere", (-9, 42, 21), mat("#fff4d6", 0.8, 0, 3.0), radius=1.9, segments=48, ring_count=24)


# ---------------------------------------------------------------- décors
def decor_rue():
    sol()
    mairie(15.5)
    for cote, liste in ((-1, [("#d98a72", "#3f5d86", "BOULANGERIE"), ("#e8c27a", "#8a3f56", None),
                             ("#7fa9a0", "#4b3f73", None), ("#c78fb2", "#35607a", "CAFÉ"), ("#d9a066", "#4a6b4a", None)]),
                        (1, [("#8fa3cf", "#8a3f56", None), ("#d97f92", "#3f5d86", "FLEURS"), ("#cdb68a", "#4b3f73", None),
                             ("#86b0c4", "#7a4a35", None), ("#b990c9", "#35607a", "LIBRAIRIE")])):
        y = -1.5
        for couleur, toit, enseigne in liste:
            prof = random.uniform(2.6, 3.2)
            facade(cote, y + prof / 2, prof - 0.06, random.uniform(4.5, 6.3), couleur, toit, enseigne)
            y += prof
    for y in (1.0, 6.0, 11.0):
        reverbere(-2.75, y)
        reverbere(2.75, y + 1.2)
    for x, y in ((-2.9, 3.4), (2.9, 4.4), (-2.9, 8.6), (2.9, 9.4)):
        arbre(x, y)


def decor_tatami():
    bloc((40, 40, 0.1), (0, 8, -0.16), mat("#1b1e33", 0.7))
    for i in range(-5, 6):
        for j in range(-4, 7):
            centre = abs(i) <= 2 and abs(j - 1) <= 2
            bloc((0.98, 0.98, 0.14), (i, j, -0.06), mat("#e9c23f" if centre else "#c8373f", 0.75, grain=0.35))
    for rang in range(6):
        bloc((24, 1.2, 0.8), (0, 9 + rang * 1.2, 0.4 + rang * 0.6), mat("#2b2f4a", 0.8))
        for k in range(-13, 14):
            x, y, z = k * 0.82 + random.uniform(-0.1, 0.1), 9 + rang * 1.2, 1.05 + rang * 0.6
            couleur = random.choice(["#3d7bd9", "#e8e4da", "#d8434f", "#f2b53a", "#5aa56a", "#8a5cc0"])
            bloc((0.45, 0.34, 0.5), (x, y, z), mat(couleur, 0.7), arrondi=0.1)
            bloc((0.32, 0.3, 0.3), (x, y, z + 0.42), mat("#c98f66", 0.6), arrondi=0.1)
    for x in (-6, -2, 2, 6):
        bloc((1.2, 0.3, 0.6), (x, 10, 7.5), mat("#fff3d8", 0.4, 0, 9))
        aire((x, 4, 7.5), 260, (1.0, 0.93, 0.82), 2.5, (0, 2, 0))


def decor_montagne():
    bloc((60, 70, 0.1), (0, 15, -0.12), mat("#3f5c40", 0.95, grain=0.8))
    roche, neige = mat("#6c6478", 0.95, grain=1.0), mat("#a79cb6", 0.8, grain=0.6)
    for x, y, r, h in ((0, 24, 9, 11), (-12, 30, 8, 7), (13, 28, 9, 8)):
        rond("cone", (x, y, h / 2), roche, vertices=9, radius1=r, depth=h)
    bloc((6.4, 5.0, 2.2), (0, 23.4, 11.2), roche, rot=(0, 0.04, 0.3), arrondi=0.8)
    bloc((3.6, 3.0, 1.0), (-0.4, 23.0, 12.6), neige, arrondi=0.4)
    for _ in range(90):
        x, y = random.uniform(-9, 9), random.uniform(3, 20)
        if abs(x) < 2.2 and y < 10:
            continue
        if random.random() < 0.55:
            h = random.uniform(0.9, 2.0)
            bloc((0.14, 0.14, 0.4), (x, y, 0.2), BOIS)
            rond("cone", (x, y, 0.3 + h / 2), random.choice(FEUILLE), vertices=7, radius1=h * 0.32, depth=h)
        else:
            bloc((random.uniform(0.2, 0.7),) * 3, (x, y, 0.1), roche, arrondi=0.15)
    for i in range(30):
        bloc((0.7, 0.55, 0.08), (math.sin(i * 0.5) * 0.5, -3 + i * 0.6, -0.03), mat("#b49b74", 0.9, grain=0.5))


DECORS = {"rue": decor_rue, "tatami": decor_tatami, "montagne": decor_montagne}


# ---------------------------------------------------------------- personnages articulés
def acteur(nom):
    """Renvoie racine, buste, tête, bras, jambes, bouche, hauteur des yeux."""
    racine = vide(nom)
    buste = vide("buste", (0, 0, 0), racine)

    def p(parent, dim, at, m, rot=(0, 0, 0), arrondi=0.09):
        o = bloc(dim, at, m, rot, arrondi)
        o.parent = parent
        return o

    noir, oeil, blanc_vif = mat("#15121c", 0.12), mat("#1a1420", 0.2), mat("#ffffff", 0.3, 0, 1.5)
    peau, levres = mat("#ffc996", 0.55), mat("#7a1f45", 0.4)
    reglages = {  # torse, jambes, chaussures, bras, main, largeur, hauteur des hanches, peau
        "biquette": ("#ff2f86", "#2a2140", "#15121c", "#ff2f86", "#fbf3e8", 1.14, 0.85, "#fbf3e8"),
        "lulu": ("#ffd23f", "#2449c9", "#e8323c", "#ffd23f", "#ffc996", 0.78, 0.62, "#ffc996"),
        "judoka": ("#f6f4ee", "#f6f4ee", "#8d5a3b", "#f6f4ee", "#8d5a3b", 1.35, 1.05, "#8d5a3b"),
        "roi": ("#f4f0ff", "#d9d2f0", "#c9a14a", "#f4f0ff", "#f0c39a", 0.95, 0.85, "#f0c39a"),
        "jeanmi": ("#e59a3c", "#3a2416", "#1c1420", "#3a2416", "#e59a3c", 0.9, 0.7, "#e59a3c"),
        "gerard": ("#8c93ab", "#ff7a45", "#ff7a45", "#6b728a", "#6b728a", 1.3, 0.55, "#a3aabf"),
    }
    torse, c_jambe, c_pied, c_bras, c_main, large, hanche, c_peau = reglages[nom]
    jambes, bras = [], []
    for s in (-1, 1):
        j = vide("hanche", (s * large * 0.24, 0, hanche), racine)
        p(j, (large * 0.3, 0.38, hanche - 0.1), (0, 0, -(hanche - 0.1) / 2), mat(c_jambe, 0.55))
        p(j, (large * 0.34, 0.52, 0.18), (0, -0.06, -hanche + 0.1), mat(c_pied, 0.35))
        jambes.append(j)
    ht = {"jeanmi": 2.3, "lulu": 0.78, "judoka": 1.45}.get(nom, 1.15)
    bas = hanche - 0.02
    epaule = bas + ht - 0.14
    p(buste, (large, 0.64 if nom != "lulu" else 0.48, ht), (0, 0, bas + ht / 2), mat(torse, 0.55, grain=0.12), arrondi=0.24)
    for s in (-1, 1):
        b = vide("epaule", (s * (large / 2 + 0.15), 0, epaule), buste)
        longueur = 0.62 if nom == "lulu" else 0.95
        p(b, (0.26 if nom != "judoka" else 0.38, 0.3, longueur), (0, 0, -longueur / 2), mat(c_bras, 0.55))
        p(b, (0.28, 0.32, 0.2), (0, 0, -longueur - 0.07), mat(c_main, 0.55))
        bras.append(b)
    cou = vide("cou", (0, 0, bas + ht), buste)
    tl, th = (1.0, 0.94) if nom in ("lulu", "roi", "judoka") else (1.22, 1.02)
    if nom != "jeanmi":
        p(cou, (tl, 0.86, th), (0, 0, th / 2 - 0.03), mat(c_peau, 0.55), arrondi=0.3)
        yz, devant = th * 0.55, -0.44
    else:
        p(cou, (large, 0.6, 0.35), (0, 0, 0.1), mat(torse, 0.6), arrondi=0.2)
        yz, devant = -0.35, -0.33
    for s in (-1, 1):
        if nom != "biquette":
            p(cou, (0.2, 0.05, 0.22), (s * 0.2, devant, yz), BLANC, arrondi=0.08)
            p(cou, (0.11, 0.04, 0.13), (s * 0.18, devant - 0.04, yz - 0.02), oeil, arrondi=0.05)
            p(cou, (0.035, 0.02, 0.035), (s * 0.18 + 0.03, devant - 0.07, yz + 0.02), blanc_vif, arrondi=0.0)
    bouche = p(cou, (0.24, 0.05, 0.06), (0, devant - (0.36 if nom == "biquette" else 0.0), yz - (0.46 if nom == "biquette" else 0.26)),
               levres, arrondi=0.02)
    if nom == "biquette":
        for s in (-1, 1):
            p(cou, (0.52, 0.18, 0.26), (s * 0.9, 0.05, 0.62), mat("#fbf3e8", 0.65), (0, s * 0.3, 0))
            p(cou, (0.2, 0.2, 0.5), (s * 0.4, 0.05, 1.12), mat("#f2b13f", 0.35), (0, s * 0.3, 0))
            p(cou, (0.16, 0.16, 0.34), (s * 0.6, 0.05, 1.42), mat("#f2b13f", 0.35), (0, s * 0.85, 0))
            p(cou, (0.5, 0.1, 0.32), (s * 0.3, -0.48, 0.58), noir, arrondi=0.1)
            p(cou, (0.14, 0.02, 0.05), (s * 0.3 - 0.11, -0.54, 0.68), blanc_vif, arrondi=0.0)
            p(cou, (0.08, 0.06, 0.08), (s * 0.13, -0.81, 0.26), oeil)
        p(cou, (0.76, 0.36, 0.44), (0, -0.6, 0.19), mat("#ffc9b4", 0.55), arrondi=0.17)
        for k, c in enumerate(("#2449c9", "#f4f4f4", "#e8323c")):
            p(buste, (0.13, 0.05, 1.45), (-0.13 + k * 0.13, -0.36 - k * 0.002, 1.42), mat(c, 0.5), (0, -0.72, 0), 0.02)
    elif nom == "lulu":
        cheveux = mat("#6e3418", 0.45, grain=0.3)
        p(cou, (1.08, 0.92, 0.34), (0, 0.02, 0.92), cheveux, arrondi=0.16)
        p(cou, (1.08, 0.22, 0.8), (0, 0.4, 0.5), cheveux, arrondi=0.1)
        for k in range(5):
            p(cou, (0.22, 0.16, 0.2 + 0.05 * (k % 2)), (-0.4 + k * 0.2, -0.4, 0.82), cheveux, arrondi=0.07)
        p(cou, (0.34, 0.34, 0.34), (0.45, 0.1, 1.2), cheveux, arrondi=0.15)
    elif nom == "judoka":
        p(cou, (1.04, 0.9, 0.2), (0, 0.02, 0.93), mat("#1d1512", 0.8, grain=0.4), arrondi=0.08)
        p(buste, (large + 0.04, 0.68, 0.2), (0, 0, bas + 0.25), mat("#17141c", 0.6), arrondi=0.05)
        p(buste, (0.16, 0.08, 0.6), (-0.12, -0.38, bas - 0.05), mat("#17141c", 0.6), (0, 0.18, 0), 0.03)
        p(buste, (0.16, 0.08, 0.55), (0.13, -0.38, bas - 0.03), mat("#17141c", 0.6), (0, -0.16, 0), 0.03)
        for s in (-1, 1):
            p(buste, (0.16, 0.06, 1.0), (s * 0.2, -0.34, bas + ht - 0.45), mat("#dcd8cc", 0.7), (0, s * 0.45, 0), 0.02)
    elif nom == "roi":
        barbe = mat("#8a6a4a", 0.7, grain=0.5)
        p(cou, (1.1, 0.95, 0.3), (0, 0.03, 0.92), barbe, arrondi=0.14)
        for s in (-1, 1):
            p(cou, (0.2, 0.7, 1.1), (s * 0.55, 0.1, 0.35), barbe, arrondi=0.08)
        p(cou, (1.0, 0.2, 1.1), (0, 0.45, 0.35), barbe, arrondi=0.1)
        p(buste, (large + 0.1, 0.2, 1.7), (0, 0.4, bas + ht - 0.95), mat("#5b3fae", 0.5, grain=0.2), arrondi=0.08)
    elif nom == "gerard":
        for s in (-1, 1):
            p(cou, (0.46, 0.1, 0.1), (s * 0.24, -0.47, 0.84), noir, (0, s * 0.35, 0), 0.03)
        p(cou, (0.36, 0.5, 0.18), (0, -0.62, 0.3), mat("#ffab2e", 0.35), arrondi=0.07)
        p(buste, (0.2, 0.06, 0.75), (0, -0.34, bas + 0.55), mat("#c92a3a", 0.5), arrondi=0.03)
        p(buste, (large * 0.82, 0.68, 0.24), (0, 0, bas + ht - 0.1), mat("#3fb597", 0.3, 0.3), arrondi=0.1)
    elif nom == "jeanmi":
        for z in (0.95, 1.4, 2.55):
            p(buste, (large * 0.85, 0.05, 0.14), (0, -0.34, z), mat("#ffe0a3", 0.7), (0, 0.32, 0), 0.02)
    haut = bas + ht + (th if nom != "jeanmi" else 0.3)
    return {"racine": racine, "buste": buste, "cou": cou, "bras": bras, "jambes": jambes, "bouche": bouche, "haut": haut}


# ---------------------------------------------------------------- objets
def o_halo():
    rond("torus", (0, 0, 0), mat("#ffe27a", 0.3, 0, 6), major_radius=0.55, minor_radius=0.06)


def o_couronne():
    rond("cylinder", (0, 0, 0), OR, radius=0.45, depth=0.24, vertices=40)
    for k in range(8):
        a = k * math.pi / 4
        rond("cone", (0.42 * math.cos(a), 0.42 * math.sin(a), 0.28), OR, vertices=12, radius1=0.11, depth=0.36)
        rond("ico_sphere", (0.45 * math.cos(a), 0.45 * math.sin(a), 0),
             mat(("#e8324c", "#2f8fff", "#2fd27a")[k % 3], 0.1, 0.2, 1.5), subdivisions=2, radius=0.08)


def o_urne():
    bloc((1.1, 0.8, 0.9), (0, 0, 0.45), mat("#cfe8ff", 0.05, 0.1), arrondi=0.05)
    bloc((1.2, 0.9, 0.14), (0, 0, 0.96), mat("#2b3a67", 0.4))
    bloc((0.55, 0.08, 0.05), (0, -0.1, 1.05), mat("#0c0c14", 0.5), arrondi=0.0)
    bloc((0.42, 0.04, 0.34), (0.03, -0.1, 1.24), BLANC, rot=(0, 0.2, 0), arrondi=0.0)
    ecrire("VOTE", (0, -0.42, 0.45), 0.3, mat("#1b2450", 0.5))


def o_medailles():
    for k, x in enumerate((-1.5, -0.75, 0, 0.75, 1.5)):
        z = 0.25 * math.cos(x)
        bloc((0.12, 0.05, 0.55), (x, 0, z + 0.45), mat(("#2449c9", "#e8323c")[k % 2], 0.6), arrondi=0.02)
        rond("cylinder", (x, 0, z), OR, rot=(math.pi / 2, 0, 0), radius=0.3, depth=0.1, vertices=40)
        rond("torus", (x, -0.06, z), OR, rot=(math.pi / 2, 0, 0), major_radius=0.2, minor_radius=0.03)


def o_ovni():
    o = rond("uv_sphere", (0, 0, 0), mat("#c9cede", 0.18, 1.0), radius=1.5, segments=48, ring_count=24)
    o.scale = (1.5, 1.5, 0.32)
    rond("uv_sphere", (0, 0, 0.34), mat("#8ff7ff", 0.05, 0.2, 2.5), radius=0.7)
    for k in range(10):
        a = k * math.pi / 5
        rond("ico_sphere", (2.05 * math.cos(a), 2.05 * math.sin(a), -0.05), mat("#ffe66b", 0.4, 0, 9),
             subdivisions=2, radius=0.13)
    point((0, 0, -1.2), 900, (0.55, 0.95, 1.0), 0.8)


def o_vasque():
    bloc((0.3, 0.3, 1.0), (0, 0, 0.5), OR)
    rond("cone", (0, 0, 1.25), OR, rot=(math.pi, 0, 0), vertices=32, radius1=0.65, depth=0.5)
    for k, (dx, dz, r, c) in enumerate(((0, 1.8, 0.4, "#ff7a1f"), (0.2, 2.15, 0.26, "#ffb02e"),
                                         (-0.18, 2.3, 0.2, "#ffd23f"), (0.05, 2.6, 0.13, "#ffe89a"))):
        rond("ico_sphere", (dx, 0, dz), mat(c, 0.6, 0, 7), subdivisions=2, radius=r)
    point((0, -0.4, 2.0), 260, (1.0, 0.55, 0.2), 0.3)


def o_machine():
    bloc((1.5, 1.0, 1.4), (0, 0, 0.7), mat("#7b8299", 0.3, 0.9), arrondi=0.1)
    bloc((1.1, 0.06, 0.4), (0, -0.52, 1.0), mat("#39ff9a", 0.4, 0, 4), arrondi=0.02)
    for k in range(3):
        rond("cylinder", (-0.4 + k * 0.4, -0.52, 0.45), mat(("#ff3b4f", "#ffd23f", "#2f8fff")[k], 0.3, 0, 1.5),
             rot=(math.pi / 2, 0, 0), radius=0.13, depth=0.12, vertices=24)
    for s in (-1, 1):
        rond("cone", (s * 0.95, 0, 1.75), OR, rot=(0, s * 1.0, 0), vertices=32, radius1=0.45, depth=0.8)


def o_colis():
    for k, (x, z) in enumerate(((-0.5, 0), (0.1, 0.55), (0.55, 0.15))):
        bloc((0.42, 0.42, 0.34), (x, 0, z), mat("#c99a5e", 0.8, grain=0.3), rot=(0.3 * k, 0.2, 0.4 * k))
        bloc((0.1, 0.45, 0.36), (x, 0, z), mat("#d8434f", 0.6), rot=(0.3 * k, 0.2, 0.4 * k))


def o_horloge():
    rond("cylinder", (0, 0, 0), mat("#fff6dd", 0.4, 0, 1.4), rot=(math.pi / 2, 0, 0), radius=0.85, depth=0.12, vertices=64)
    rond("torus", (0, 0, 0), OR, rot=(math.pi / 2, 0, 0), major_radius=0.88, minor_radius=0.09)
    bloc((0.07, 0.06, 0.55), (0, -0.1, 0.27), FER)
    bloc((0.05, 0.06, 0.7), (-0.07, -0.1, 0.33), FER, rot=(0, -0.21, 0))


def o_cle_geante():
    rond("torus", (0, 0, 0.72), OR, rot=(math.pi / 2, 0, 0), major_radius=0.4, minor_radius=0.12)
    rond("cylinder", (0, 0, -0.34), OR, radius=0.11, depth=1.45, vertices=32)
    bloc((0.42, 0.18, 0.17), (0.27, 0, -0.95), OR)
    bloc((0.3, 0.18, 0.15), (0.21, 0, -0.62), OR)


def o_foule():
    for k in range(10):
        x = (-1) ** k * (2.3 + (k % 3) * 0.55)
        y = 3.2 + (k // 2) * 0.75
        g = vide("passant", (x, y, 0))
        couleur = ["#2f7dff", "#ffb02e", "#3fae5a", "#e8323c", "#9b59ff"][k % 5]
        for dim, at, c in (((0.2, 0.25, 0.55), (-0.15, 0, 0.3), "#2a2140"), ((0.2, 0.25, 0.55), (0.15, 0, 0.3), "#2a2140"),
                           ((0.65, 0.4, 0.75), (0, 0, 0.98), couleur), ((0.55, 0.5, 0.52), (0, 0, 1.65), "#ffc996"),
                           ((0.16, 0.2, 0.65), (-0.45, 0, 1.45), couleur), ((0.16, 0.2, 0.65), (0.45, 0, 1.45), couleur)):
            o = bloc(dim, at, mat(c, 0.6))
            o.parent = g


OBJETS = {  # fonction, position, échelle
    "halo": (o_halo, (0, 0, 0), 1.0), "couronne": (o_couronne, (0, 0, 0), 1.0), "urne": (o_urne, (1.45, -0.5, 0), 0.9),
    "medailles": (o_medailles, (0, 0.6, 3.75), 0.85), "ovni": (o_ovni, (0, 11, 9), 1.3), "vasque": (o_vasque, (-1.9, 1.0, 0), 1.0),
    "machine": (o_machine, (1.55, 0.2, 0), 0.9), "colis": (o_colis, (0, -0.5, 2.3), 0.9), "horloge": (o_horloge, (0, 2.0, 3.6), 1.0),
    "cle_geante": (o_cle_geante, (0, 9.0, 8.5), 2.5), "foule": (o_foule, (0, 0, 0), 1.0),
}

# ---------------------------------------------------------------- montage de la scène
etats = film["etats"]
fond = {e["decor"] for e in etats}
ciel_de(film["ciel"])
decors = {nom: groupe(DECORS[nom]) for nom in fond}
acteurs = {n: acteur(n) for n in {p for e in etats for p in e["persos"]}}
objets = {}
for nom in {o for e in etats for o in e["objets"]}:
    fonction, pos, echelle = OBJETS[nom]
    g = groupe(fonction)
    g.location, g.scale = pos, (echelle,) * 3
    objets[nom] = (g, Vector(pos))

panneaux = {}
for texte in {e["panneau"] for e in etats if e["panneau"]}:
    g = vide("panneau")
    plaque = bloc((min(0.27 * len(texte) + 0.5, 3.9), 0.14, 0.78), (0, 0, 0), mat("#fff6e0", 0.5), arrondi=0.1)
    bord = bloc((min(0.27 * len(texte) + 0.66, 4.05), 0.1, 0.94), (0, 0.06, 0), mat("#d0105a", 0.4), arrondi=0.1)
    plaque.parent = bord.parent = g
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.align_x, cu.align_y = texte, "CENTER", "CENTER"
    cu.size = min(0.42, 6.2 / max(len(texte), 1))
    cu.extrude = 0.02
    cu.materials.append(mat("#1c1420", 0.5))
    t = bpy.data.objects.new("t", cu)
    t.location, t.rotation_euler, t.parent = (0, -0.1, 0), (math.pi / 2, 0, 0), g
    scene.collection.objects.link(t)
    panneaux[texte] = g

aire((-6, -6, 9), 550, (0.6, 0.68, 1.0), 5, (0, 3, 1))
aire((5, -3, 4), 200, (1.0, 0.68, 0.75), 3, (0, 2, 1.5))
aire((0.4, -4.5, 3.0), 90, (1.0, 0.88, 0.74), 2, (0, 1, 1.8))

cam = bpy.data.cameras.new("cam")
camera = bpy.data.objects.new("cam", cam)
scene.collection.objects.link(camera)
scene.camera = camera
cam.dof.use_dof = True


def poser_etat(e):
    for nom, g in decors.items():
        montrer(g, nom == e["decor"])
    t, temps = e["t"], e["temps"]
    avance = min(t / max(e["duree"] * 0.8, 0.1), 1.0)
    presents = e["persos"]
    places = {0: [], 1: [0.0], 2: [-0.95, 0.95]}.get(len(presents), [-1.6, 0.0, 1.6])
    positions = {}
    for nom, a in acteurs.items():
        visible = nom in presents
        montrer(a["racine"], visible)
        if not visible:
            continue
        rang = presents.index(nom)
        parle = nom == e["cadre"]
        x, y, z = places[rang], 0.0, 0.0
        depart = e["marche"].get(nom)
        pas, cap = 0.0, -places[rang] * 0.18
        if depart:  # [dx, dz] au sens de l'ancien moteur : dz positif = vers la caméra
            reste = 1 - avance
            x += depart[0] * reste
            y -= depart[1] * reste
            if reste > 0.03:
                pas = math.sin(t * 9)
                z += abs(pas) * 0.1
                cap = math.atan2(-depart[0], max(abs(depart[1]), 0.6)) * reste
        geste = e["action"].get(nom)
        if geste == "sursaut":
            z += math.sin(min(t / 0.45, 1) * math.pi) * 0.75
        respire = math.sin(temps * 2.4 + rang * 2)
        a["racine"].location = (x, y, z)
        a["racine"].rotation_euler.z = cap
        a["buste"].rotation_euler = (0.33 * math.sin(min(t / 0.8, 1) * math.pi / 2) if geste == "penche" else 0.0,
                                     respire * 0.025 + (math.sin(t * 5) * 0.04 if parle else 0), 0)
        hoche = math.sin(t * 7) * 0.22 if geste == "hoche" else 0.0
        a["cou"].rotation_euler = (hoche + (math.sin(t * 4.3) * 0.06 if parle else 0), respire * 0.04,
                                   math.sin(temps * 0.9 + rang) * 0.12)
        for i, b in enumerate(a["bras"]):
            s = 1 if i else -1
            rx, ry = pas * (0.7 if i else -0.7), -s * (0.12 + 0.03 * respire)
            if parle and not geste and not depart:
                rx = -0.35 - 0.3 * math.sin(t * 5 + i * 2.6)
                ry = -s * 0.3
            if geste == "sursaut":
                ry = -s * 2.5
            if geste == "pointe" and i == 1:
                rx, ry = -1.5 + math.sin(t * 6) * 0.08, -0.1
            if geste == "tourne_cle":
                rx, ry = -1.35 + math.sin(t * 11 + i * math.pi) * 0.45, math.cos(t * 11 + i * math.pi) * 0.35
            b.rotation_euler = (rx, ry, 0)
        for i, j in enumerate(a["jambes"]):
            j.rotation_euler = (pas * (-0.6 if i else 0.6), 0, 0)
        ouvert = e["niveau"] if e.get("parle") == nom else 0.0
        a["bouche"].scale = (1, 1, 1 + ouvert * 3.5)
        positions[nom] = (x, y, z, a["haut"])

    cadre = positions.get(e["cadre"])
    for nom, (g, base) in objets.items():
        actif = nom in e["objets"]
        montrer(g, actif)
        if not actif:
            continue
        entree = 1 - (1 - min(t / 0.45, 1)) ** 3
        g.location = base
        g.scale = (OBJETS[nom][2] * max(entree, 0.01),) * 3
        if nom in ("halo", "couronne") and cadre:
            chute = 1.6 * (1 - entree)
            g.location = (cadre[0], cadre[1], cadre[2] + cadre[3] + (0.38 if nom == "halo" else 0.22) + chute)
            g.rotation_euler.z = temps * 0.8
        if nom == "ovni":
            g.location = (base.x + math.sin(temps) * 1.5, base.y, base.z + math.sin(temps * 2.2) * 0.3)
            g.rotation_euler.z = temps * 1.6
        if nom == "cle_geante":
            g.rotation_euler = (0, 0.42, math.sin(temps * 1.2) * 0.6)
            g.location = (base.x, base.y, base.z + math.sin(temps * 1.7) * 0.2)
        if nom in ("medailles", "colis"):
            for k, o in enumerate(g.children):
                o.delta_location = (0, 0, 0.14 * math.sin(temps * 4 + (k // 2) * 1.3)) if nom == "colis" else (0, 0, 0)
            g.location = (base.x, base.y, base.z + 0.1 * math.sin(temps * 3))
        if nom == "foule":
            for k, o in enumerate(g.children):
                o.location.z = abs(math.sin(temps * 6 + k)) * 0.25

    panneau = e["panneau"]
    for texte, g in panneaux.items():
        montrer(g, texte == panneau)
    cadre_x = positions.get(e["cadre"], (0,))[0]
    haut_max = max((p[3] + p[2] for p in positions.values()), default=3.0)
    if panneau:
        entree = 1 - (1 - min(t / 0.3, 1)) ** 3
        g = panneaux[panneau]
        g.location = (cadre_x, -0.4, haut_max + 0.85 + (1 - entree) * 2) if positions else (0, 1.0, 4.6)
        g.scale = (0.78, 0.78, 0.78) if positions else (1, 1, 1)
        g.rotation_euler.y = math.sin(temps * 2.5) * 0.03

    plan, u = e["plan"], e["u"]
    n = len(presents)
    if cadre is None:  # pas de personnage : grand plan du décor et du ciel
        pos, vise, focale, ouverture = (-2 + 4 * u, -7 + u, 2.6), (0, 14, 6.0), 26, 3.0
    else:
        cx, cy, cz, ch = cadre
        milieu_y = cz * 0.4 + ch * 0.58
        recul = {1: 0.0, 2: 1.6}.get(n, 3.0) + (0.8 if panneau else 0.0)
        if plan == "gros" and not panneau:
            pos = (cx * 0.7 + 0.5, cy - 4.4 - ch * 0.25 + 0.4 * u, ch * 0.72 + cz)
            vise, focale, ouverture = (cx, cy, ch * 0.68 + cz), 50, 1.1
        elif plan == "contre":
            pos = (cx + (-1.6 if cx > 0 else 1.6), cy - 5.6 - recul + 0.6 * u, 0.55)
            vise, focale, ouverture = (cx, cy, milieu_y + 0.55), 34, 1.8
        elif plan == "cote":
            pos = (cx - 3.6 + 1.4 * u, cy - 5.8 - recul, ch * 0.85 + cz)
            vise, focale, ouverture = (cx * 0.7, cy, milieu_y + 0.15), 40, 1.6
        else:
            pos = (0.9 - 1.8 * u, -8.2 - recul + 0.7 * u, 2.6)
            vise, focale, ouverture = (0, 0, milieu_y + 0.35), 40, 1.8
    if "cle_geante" in e["objets"] and e["scene"] == 0:  # ouverture : on lève les yeux vers la clé
        pos, vise, focale, ouverture = (0.0, -7.4 + 1.2 * u, 1.6), (0, 8.0, 5.0), 27, 2.6
    if e["effet"] == "secousse" and t < 0.5:
        pos = (pos[0] + math.sin(t * 90) * 0.14, pos[1], pos[2] + math.cos(t * 70) * 0.1)
    if e["effet"] in ("boom", "zoom") and t < 0.45:
        focale *= 1 + 0.22 * (1 - t / 0.45)
    camera.location = pos
    camera.rotation_euler = (Vector(vise) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    cam.lens, cam.dof.aperture_fstop = focale, ouverture
    cam.dof.focus_distance = (Vector(vise) - Vector(pos)).length


r = scene.render
r.engine = "CYCLES"
r.use_persistent_data = True
scene.cycles.samples = ECH
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.05
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 4
r.resolution_x, r.resolution_y = LARG, HAUT
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = {"jour": -0.15, "soir": 0.1, "nuit": 0.15}[film["ciel"]]
scene.use_nodes = True
nt = scene.node_tree
nt.nodes.clear()
couches, halo, sortie_c = (nt.nodes.new(n) for n in ("CompositorNodeRLayers", "CompositorNodeGlare", "CompositorNodeComposite"))
halo.glare_type, halo.quality = "BLOOM", "MEDIUM"
halo.threshold, halo.size, halo.mix = 1.2, 7, -0.4
nt.links.new(couches.outputs["Image"], halo.inputs["Image"])
nt.links.new(halo.outputs["Image"], sortie_c.inputs["Image"])
r.image_settings.file_format = "JPEG"
r.image_settings.quality = 92

os.makedirs(DOSSIER, exist_ok=True)
indices = [int(x) for x in ARGS[7].split(",")] if len(ARGS) > 7 else range(DEBUT, min(FIN, len(etats)))
for i in indices:
    poser_etat(etats[i])
    r.filepath = os.path.join(DOSSIER, f"{i:05d}.jpg")
    bpy.ops.render.render(write_still=True)
    print(f"IMAGE {i}", flush=True)
