"""Rendu en couches : un décor calculé une fois par plan, puis les personnages seuls, image par image.

    python plateau.py plan.json dossier [n°vue,n°vue...] [apercu]

Pour chaque vue : `vNNN.png` (décor, avec l'ombre des personnages) et `vNNN_KK.png` (personnages détourés),
plus `vNNN.json` (cadre du détourage, nombre d'images, boucle ou non).
Repère : x à droite, y vers le fond, z en haut ; un personnage à cap 0 regarde la caméra, 90 la droite.
"""

import json
import math
import os
import random
import sys
import time

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
FICHIER, DOSSIER = A[0], A[1]
CHOIX = [int(x) for x in A[2].split(",")] if len(A) > 2 and A[2] != "tout" else None
APERCU = "apercu" in A
CROQUIS = "croquis" in A  # une seule petite image par vue, pour vérifier les cadrages
ICI = os.path.dirname(os.path.abspath(__file__))
sys.argv = ["ville.py", "inutile.jpg"]
exec(open(os.path.join(ICI, "ville.py"), encoding="utf-8").read()
     .split("# ---------------------------------------------------------------- mise en place")[0])

import bmesh
from mathutils import Matrix


# Versions rapides (accès direct aux maillages) des briques de ville.py
def finir(bm, m, angle=35):
    maille = bpy.data.meshes.new("m")
    bm.to_mesh(maille)
    bm.free()
    maille.materials.append(m)
    maille.polygons.foreach_set("use_smooth", [True] * len(maille.polygons))
    maille.set_sharp_from_angle(angle=math.radians(angle))
    return maille


def bloc(dim, pos, m, rot=(0, 0, 0), arrondi=0.06):
    cle_m = (tuple(round(d, 3) for d in dim), m.name, arrondi)
    if cle_m not in _mailles:
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        bmesh.ops.scale(bm, vec=dim, verts=bm.verts)
        ray = min(arrondi, min(dim) * 0.3 if arrondi < 0.2 else min(dim) * 0.42)
        if ray > 0.005:
            bmesh.ops.bevel(bm, geom=[*bm.edges, *bm.verts], offset=ray, segments=3 if ray < 0.12 else 6, profile=0.5, affect="EDGES")
        _mailles[cle_m] = finir(bm, m)
    return poser(_mailles[cle_m], pos, rot)


def rond(genre, pos, m, rot=(0, 0, 0), **k):
    cle_m = (genre, m.name, tuple(sorted(k.items())))
    if cle_m not in _mailles:
        bm = bmesh.new()
        if genre == "uv_sphere":
            bmesh.ops.create_uvsphere(bm, u_segments=k.get("segments", 32), v_segments=k.get("ring_count", 16), radius=k["radius"])
        elif genre == "ico_sphere":
            bmesh.ops.create_icosphere(bm, subdivisions=k.get("subdivisions", 2), radius=k["radius"])
        elif genre in ("cylinder", "cone"):
            r1 = k.get("radius", k.get("radius1", 1))
            bmesh.ops.create_cone(bm, cap_ends=True, segments=k.get("vertices", 32), radius1=r1,
                                  radius2=k.get("radius", k.get("radius2", 0)), depth=k["depth"])
        else:
            R, q, N, M = k["major_radius"], k["minor_radius"], 48, 12
            v = [[bm.verts.new(((R + q * math.cos(b)) * math.cos(a), (R + q * math.cos(b)) * math.sin(a), q * math.sin(b)))
                  for b in (2 * math.pi * j / M for j in range(M))] for a in (2 * math.pi * i / N for i in range(N))]
            for i in range(N):
                for j in range(M):
                    bm.faces.new((v[i][j], v[(i + 1) % N][j], v[(i + 1) % N][(j + 1) % M], v[i][(j + 1) % M]))
        _mailles[cle_m] = finir(bm, m)
    return poser(_mailles[cle_m], pos, rot)


LARG, HAUT = (270, 480) if CROQUIS else (540, 960) if APERCU else (1080, 1920)
CADENCE = 12


def vide(nom, pos=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(nom, None)
    scene.collection.objects.link(o)
    o.location, o.parent = pos, parent
    return o


def groupe(fonction, *a, **k):
    avant = set(scene.collection.objects)
    parent = vide("groupe")
    fonction(*a, **k)
    for o in set(scene.collection.objects) - avant - {parent}:
        if o.parent is None:
            o.parent = parent
    return parent


def membres(g):
    return [g, *g.children_recursive]


# ---------------------------------------------------------------- lumière et ciel
CIELS = {  # horizon, milieu, zénith, soleil (force, couleur, angle), ambiance, étoiles, exposition
    "jour": ("#fff0d6", "#a9dcff", "#3f8fe0", (3.4, (1.0, 0.93, 0.8), (50, -35)), 1.0, False, -0.25),
    "matin": ("#ffd9b0", "#ffc4b8", "#7db4ea", (3.0, (1.0, 0.8, 0.6), (66, -50)), 0.9, False, -0.1),
    "soir": ("#ff9d5c", "#d9628a", "#2c2a72", (1.8, (1.0, 0.6, 0.4), (72, 48)), 0.7, False, 0.15),
    "reve": ("#c86bb8", "#4a2f9a", "#0a0b3a", (0.9, (0.75, 0.6, 1.0), (38, -30)), 0.8, True, 0.3),
    "nuit": ("#7a5aa8", "#2a2a6e", "#070a26", (0.55, (0.55, 0.66, 1.0), (42, -30)), 0.9, True, 0.35),
}
_ciels = {}


def ciel_actif(nom):
    if nom not in _ciels:
        horizon, milieu, zenith, (force, teinte, angle), ambiance, etoiles, _ = CIELS[nom]
        monde = bpy.data.worlds.new(nom)
        monde.use_nodes = True
        nt = monde.node_tree
        coord, axes = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
        rampe = nt.nodes.new("ShaderNodeValToRGB")
        els = rampe.color_ramp.elements
        els[0].position, els[0].color = 0.0, (*lineaire(horizon), 1)
        els[1].position, els[1].color = 0.6, (*lineaire(zenith), 1)
        els.new(0.2).color = (*lineaire(milieu), 1)
        fond = next(n for n in nt.nodes if n.type == "BACKGROUND")
        fond.inputs["Strength"].default_value = ambiance
        nt.links.new(coord.outputs["Generated"], axes.inputs[0])
        nt.links.new(axes.outputs["Z"], rampe.inputs["Fac"])
        nt.links.new(rampe.outputs["Color"], fond.inputs["Color"])

        def astres():
            soleil = bpy.data.lights.new("soleil", "SUN")
            soleil.energy, soleil.color, soleil.angle = force, teinte, 0.06
            o = bpy.data.objects.new("soleil", soleil)
            o.rotation_euler = (math.radians(angle[0]), 0, math.radians(angle[1]))
            scene.collection.objects.link(o)
            if etoiles:
                for _ in range(200):
                    t = random.choice((0.05, 0.07, 0.11))
                    bloc((t, t, t), (random.uniform(-32, 32), 46, random.uniform(8, 46)), mat("#ffffff", 1, 0, 5), arrondi=0)
                rond("uv_sphere", (-8, 44, 22), mat("#fff4d6", 0.8, 0, 2.6), radius=2.0, segments=48, ring_count=24)
            elif nom in ("jour", "matin"):
                for x, z, e in ((-10, 17, 1.2), (7, 21, 1.6), (15, 13, 1.0)):
                    for dx, dz, t in ((0, 0, 2.2), (1.7, -0.3, 1.5), (-1.7, -0.25, 1.4), (0.7, 0.8, 1.3)):
                        rond("ico_sphere", (x + dx * e, 44, z + dz * e), mat("#ffffff", 1, 0, 0.9), subdivisions=3, radius=t * e * 0.75)
        _ciels[nom] = (monde, groupe(astres))
    for n, (_, g) in _ciels.items():
        for o in membres(g):
            o.hide_render = n != nom
    scene.world = _ciels[nom][0]
    scene.view_settings.exposure = CIELS[nom][6]


# ---------------------------------------------------------------- décors
def decor_rue():
    random.seed(11)
    sol()
    mairie(15.5)
    for cote, liste in ((-1, [("#e0957c", "#3f5d86", "BOULANGERIE"), ("#efcb86", "#8a3f56", None),
                             ("#8fb9ae", "#4b3f73", None), ("#cf9abb", "#35607a", "CAFÉ"), ("#e0ad72", "#4a6b4a", None)]),
                        (1, [("#9db1da", "#8a3f56", None), ("#e08d9e", "#3f5d86", "FLEURS"), ("#d8c298", "#4b3f73", None),
                             ("#97bfd2", "#7a4a35", None), ("#c3a0d2", "#35607a", "LIBRAIRIE")])):
        y = -4.4
        for couleur, toit, enseigne in [liste[-1], *liste]:
            prof = random.uniform(2.6, 3.2)
            facade(cote, y + prof / 2, prof - 0.06, random.uniform(4.5, 6.3), couleur, toit, enseigne)
            y += prof
    for y in (1.0, 6.0, 11.0):
        reverbere(-2.75, y)
        reverbere(2.75, y + 1.2)
    for x, y in ((-2.9, 4.2), (2.9, 4.4), (-2.9, 8.6), (2.9, 9.4)):
        arbre(x, y)
    banc(-2.55, 2.55)


def banc(x, y):
    bois, fer = mat("#8a5a36", 0.6, grain=0.3), mat("#1d1b24", 0.35, 0.8)
    for k in range(3):
        bloc((0.16, 1.5, 0.07), (x - 0.2 + k * 0.19, y, 0.52), bois)
    for k in range(3):
        bloc((0.07, 1.5, 0.15), (x - 0.36 - k * 0.03, y, 0.72 + k * 0.2), bois)
    for dy in (-0.6, 0.6):
        bloc((0.5, 0.08, 0.08), (x, y + dy, 0.46), fer)
        for dx in (-0.2, 0.2):
            bloc((0.07, 0.07, 0.46), (x + dx, y + dy, 0.23), fer)


def lampe(pos, energie, couleur=(1.0, 0.79, 0.55), rayon=0.25):
    point(pos, energie, couleur, rayon)


def piece(mur, plinthe, plancher, ciel_fenetre=True):
    """Pièce ouverte côté caméra ; mur du fond à y=3,2."""
    m = mat(mur, 0.85, grain=0.12)
    bloc((9, 11, 0.1), (0, 0, -0.17), mat("#2a1a12", 0.9), arrondi=0)
    for k in range(13):
        bloc((0.525, 9, 0.12), (-3.2 + k * 0.54, 0, -0.06), mat(plancher, 0.45 + 0.05 * (k % 3), grain=0.3), arrondi=0.015)
    # mur du fond percé d'une fenêtre
    bloc((2.33, 0.2, 4.4), (-2.185, 3.2, 2.2), m, arrondi=0)
    bloc((3.23, 0.2, 4.4), (1.735, 3.2, 2.2), m, arrondi=0)
    bloc((1.14, 0.2, 1.44), (-0.45, 3.2, 0.72), m, arrondi=0)
    bloc((1.14, 0.2, 1.24), (-0.45, 3.2, 3.78), m, arrondi=0)
    for s in (-1, 1):
        bloc((0.2, 9, 4.4), (s * 3.45, -0.8, 2.2), m, arrondi=0)
    bloc((7, 9, 0.15), (0, -0.8, 4.45), mat("#e9dfcf", 0.9), arrondi=0)
    bloc((7, 0.08, 0.24), (0, 3.08, 0.12), mat(plinthe, 0.6))
    cadre = mat("#f3ead9", 0.5)
    for x in (-1.02, 0.12, -0.45):
        bloc((0.07 if x == -0.45 else 0.11, 0.24, 1.75), (x, 3.16, 2.3), cadre, arrondi=0.02)
    for z in (1.44, 2.3, 3.16):
        bloc((1.25, 0.24, 0.07 if z == 2.3 else 0.12), (-0.45, 3.16, z), cadre, arrondi=0.02)
    for s in (-1, 1):  # rideaux
        for k in range(3):
            bloc((0.17, 0.12, 2.15), (-0.45 + s * (0.7 + k * 0.15), 3.0 - 0.03 * (k % 2), 2.2), mat("#c9574f", 0.8, grain=0.2), arrondi=0.08)
    bloc((2.3, 0.08, 0.08), (-0.45, 2.98, 3.32), mat("#6b4a2c", 0.4))


def cadre_mural(x, z, l, h, c):
    bloc((l, 0.07, h), (x, 3.06, z), mat("#6b4a2c", 0.4))
    bloc((l - 0.12, 0.08, h - 0.12), (x, 3.045, z), mat(c, 0.7), arrondi=0)


def suspension(z=2.95):
    bloc((0.03, 0.03, 4.4 - z), (0, 1.0, (4.4 + z) / 2), FER, arrondi=0)
    rond("cone", (0, 1.0, z), mat("#c94b3c", 0.4), vertices=40, radius1=0.52, radius2=0.12, depth=0.36)
    rond("uv_sphere", (0, 1.0, z - 0.16), mat("#ffe2a8", 0.4, 0, 10), radius=0.13)
    lampe((0, 1.0, z - 0.36), 95)


def decor_cuisine():
    piece("#f0c98f", "#8a5a36", "#a9713f")
    suspension()
    bloc((1.5, 0.6, 1.0), (2.3, 2.75, 0.5), mat("#5f8f86", 0.5))
    bloc((1.6, 0.66, 0.08), (2.3, 2.75, 1.04), mat("#e9dcc3", 0.35))
    for dx in (-0.37, 0.37):
        bloc((0.62, 0.04, 0.76), (2.3 + dx, 2.43, 0.5), mat("#79a89f", 0.5))
        rond("uv_sphere", (2.3 + dx * 0.4, 2.39, 0.55), OR, radius=0.035)
    rond("cylinder", (2.1, 2.7, 1.25), mat("#c94b3c", 0.25, 0.3), radius=0.2, depth=0.34, vertices=40)
    bloc((1.5, 0.3, 0.06), (2.3, 2.95, 2.15), mat("#8a5a36", 0.5))
    for k, c in enumerate(("#e8b04a", "#5f8f86", "#c94b3c", "#f3ead9", "#7a6aa8")):
        rond("cylinder", (1.75 + k * 0.27, 2.93, 2.3), mat(c, 0.35), radius=0.09, depth=0.24, vertices=24)
    cadre_mural(-2.3, 2.7, 0.85, 1.05, "#8fb9ae")
    cadre_mural(-1.6, 2.35, 0.5, 0.6, "#e08d9e")
    cadre_mural(-2.95, 1.95, 0.5, 0.5, "#efcb86")
    bloc((2.5, 1.7, 0.03), (0, 1.0, 0.012), mat("#b5483f", 0.95, grain=0.4))


def decor_salle():
    piece("#5d7f8c", "#2f4550", "#7a4d30")
    suspension(2.85)
    cadre_mural(2.2, 2.75, 1.0, 0.75, "#d8c298")
    bloc((1.7, 0.55, 1.15), (2.2, 2.78, 0.57), mat("#6b4027", 0.45, grain=0.25))
    for k in range(4):
        rond("cylinder", (1.6 + k * 0.4, 2.7, 1.3), mat(("#f3ead9", "#c9574f")[k % 2], 0.3), radius=0.1, depth=0.28, vertices=24)
    for k in range(4):  # quatre crochets, quatre manteaux
        x = -3.05 + k * 0.42
        rond("uv_sphere", (x, 3.0, 2.72), OR, radius=0.05)
        petit = k in (2, 3)
        h = 0.72 if petit else 1.15
        bloc((0.34, 0.16, h), (x, 2.95, 2.62 - h / 2), mat(("#3d4a5c", "#8a3f56", "#e0a23a", "#e0a23a")[k], 0.8, grain=0.3), arrondi=0.08)
    bloc((3.0, 2.0, 0.03), (0, 1.0, 0.012), mat("#8a3f45", 0.95, grain=0.4))


def decor_boulangerie():
    piece("#f2dcae", "#8a5a36", "#b98a5a")
    for s, z in ((0, 1.55), (0, 2.2), (0, 2.85)):
        bloc((2.5, 0.42, 0.07), (2.05, 2.9, z), mat("#8a5a36", 0.5))
        for k in range(7):
            c = random.choice(("#d9943f", "#c97f30", "#e6ab58"))
            bloc((0.24, 0.3, 0.17), (1.0 + k * 0.34, 2.85, z + 0.13), mat(c, 0.6, grain=0.5), arrondi=0.08)
    brique = mat("#a4523c", 0.85, grain=0.6)
    bloc((1.75, 0.8, 2.3), (-2.45, 2.75, 1.15), brique)
    bloc((0.95, 0.2, 0.75), (-2.45, 2.32, 1.15), mat("#120a08", 0.9), arrondi=0.25)
    for k in range(4):
        rond("ico_sphere", (-2.75 + k * 0.2, 2.2, 0.95 + 0.06 * (k % 2)), mat("#ff8a2a", 0.5, 0, 14), subdivisions=2, radius=0.09)
    lampe((-2.45, 1.7, 1.2), 90, (1.0, 0.45, 0.15), 0.3)
    lampe((0.6, 0.4, 3.6), 120)


def decor_porte():
    """Façade vue de face, avec la porte d'une maison."""
    mur = mat("#e6b98a", 0.85, grain=0.35)
    bloc((9, 0.4, 7), (0, 1.4, 3.5), mur, arrondi=0)
    bloc((30, 12, 0.1), (0, -3, -0.13), mat("#4a4258", 0.9))
    teintes = [mat(c, r, grain=0.25) for c, r in (("#a79fb8", 0.4), ("#b8aec4", 0.5), ("#918aa6", 0.35))]
    for j in range(-20, 4):
        for i in range(-10, 11):
            bloc((0.44, 0.3, 0.12), (i * 0.47 + (j % 2) * 0.235, j * 0.33, -0.05), teintes[(i * 7 + j * 3) % 3], arrondi=0.035)
    bloc((1.75, 0.3, 2.95), (0, 1.22, 1.5), BLANC)
    bloc((1.4, 0.12, 2.65), (0, 1.08, 1.4), mat("#2f6f73", 0.4))
    for z in (0.75, 1.75):
        bloc((1.0, 0.05, 0.75), (0, 1.01, z), mat("#3b8488", 0.4))
    rond("uv_sphere", (0.52, 0.97, 1.3), OR, radius=0.06)
    bloc((2.1, 0.8, 0.2), (0, 0.85, 0.02), mat("#cfc4b2", 0.7, grain=0.3))
    for s in (-1, 1):
        bloc((1.15, 0.14, 1.4), (s * 2.2, 1.18, 2.0), BLANC)
        bloc((0.95, 0.1, 1.2), (s * 2.2, 1.1, 2.0), VITRE_ON, arrondi=0)
        bloc((0.05, 0.12, 1.2), (s * 2.2, 1.08, 2.0), BLANC, arrondi=0)
        for t in (-1, 1):
            bloc((0.34, 0.08, 1.4), (s * 2.2 + t * 0.78, 1.14, 2.0), mat("#8a3f56", 0.5))
        bloc((1.3, 0.3, 0.2), (s * 2.2, 1.0, 1.2), mat("#8a5a36", 0.6))
        for k in range(6):
            rond("ico_sphere", (s * 2.2 - 0.5 + k * 0.2, 0.95, 1.38), random.choice(FLEURS), subdivisions=2, radius=0.1)
        rond("cylinder", (s * 1.2, 0.75, 0.25), mat("#b5623f", 0.7), radius=0.2, depth=0.42, vertices=32)
        rond("ico_sphere", (s * 1.2, 0.75, 0.75), FEUILLE[1], subdivisions=3, radius=0.36)
    rond("uv_sphere", (0, 0.8, 3.35), mat("#ffd99a", 0.3, 0, 7), radius=0.14)
    lampe((0, 0.45, 3.25), 60)


def souvenir(x, y, z, l, teinte, allume, tourne):
    """Cadre doré flottant : une petite scène lumineuse, ou un trou noir quand le souvenir est perdu."""
    def pieces():
        bloc((l, 0.09, l * 0.78), (0, 0, 0), mat("#d9a23a", 0.25, 0.9), arrondi=0.04)
        bloc((l * 0.86, 0.1, l * 0.64), (0, -0.012, 0), mat(teinte, 0.6, 0, 0.75) if allume else mat("#05050c", 0.9), arrondi=0)
        if allume:
            for dx, h, c in ((-0.13, 0.34, "#b5342c"), (0.12, 0.24, "#2c7a45")):
                bloc((l * 0.15, 0.05, l * h * 0.6), (l * dx, -0.08, l * (-0.32 + h * 0.3)), mat(c, 0.6), arrondi=0.02)
                rond("uv_sphere", (l * dx, -0.08, l * (-0.32 + h * 0.6 + 0.07)), mat("#ffd2ab", 0.6), radius=l * 0.085)
    g = groupe(pieces)
    g.location, g.rotation_euler = (x, y, z), (random.uniform(-0.1, 0.1), random.uniform(-0.16, 0.16), tourne)


def decor_memoire():
    """L'intérieur d'une mémoire : une mer calme et des souvenirs suspendus."""
    random.seed(4)
    teintes = ["#ff8a1f", "#ff5c3d", "#ffb92e", "#2fa4ff", "#ff4f94", "#3fd07a"]
    for k in range(44):
        cote = -1 if k % 2 else 1
        y = random.uniform(1.5, 26)
        x = cote * (random.uniform(1.5, 3.2) + y * random.uniform(0.18, 0.48))
        souvenir(x, y, random.uniform(0.9, 3.0 + y * 0.5), random.uniform(0.7, 1.5) * (1 + y * 0.03), random.choice(teintes), random.random() > 0.3, cote * -0.35)
    for k in range(26):  # couronne de souvenirs au-dessus du géant
        a = math.pi * (0.04 + 0.92 * k / 25)
        q = random.uniform(8.5, 12.5)
        souvenir(math.cos(a) * q * 0.72, random.uniform(15, 22), 5.5 + math.sin(a) * q, random.uniform(1.3, 2.3), random.choice(teintes), random.random() > 0.3, 0)
    for k in range(90):
        rond("ico_sphere", (random.uniform(-9, 9), random.uniform(0, 24), random.uniform(0.2, 11)), mat("#ffdf9a", 0.5, 0, 9), subdivisions=1, radius=random.uniform(0.015, 0.05))
    for x, y in ((-3, 3), (3, 6), (-4, 11), (4, 15)):
        lampe((x, y, 3.5), 260, (1.0, 0.68, 0.4), 0.8)


DECORS = {"memoire": decor_memoire, "rue": decor_rue, "cuisine": decor_cuisine, "salle": decor_salle, "boulangerie": decor_boulangerie, "porte": decor_porte}
_decors = {}


def decor_actif(nom):
    if nom not in _decors:
        _decors[nom] = groupe(DECORS[nom])
    for n, g in _decors.items():
        for o in membres(g):
            o.hide_render = n != nom
    return _decors[nom]


# ---------------------------------------------------------------- objets
def o_table():
    bloc((2.3, 1.2, 0.1), (0, 0, 0.92), mat("#8a5530", 0.4, grain=0.25))
    for x in (-1, 1):
        for y in (-0.45, 0.45):
            bloc((0.12, 0.12, 0.88), (x, y, 0.44), mat("#734424", 0.5))


def o_eau():
    bloc((90, 90, 0.1), (0, 25, -0.05), mat("#0d1550", 0.09, 0.35, grain=0.12), arrondi=0)


def o_lanternes():
    """Deux cents lanternes suspendues au-dessus de la rue."""
    random.seed(8)
    for k in range(200):
        y = 1.5 + 27 * (k / 200) ** 1.1
        x, z = random.uniform(-1, 1) * (1.9 + y * 0.3), random.uniform(3.3, 5.0 + y * 0.5)
        c, t = random.choice(("#ff7a14", "#ff8f1f", "#ff5a22", "#ffab2b")), random.uniform(0.8, 1.25)
        bloc((0.3 * t, 0.3 * t, 0.4 * t), (x, y, z), mat(c, 0.6, 0, 1.5), rot=(0, 0, random.uniform(0, 1.5)), arrondi=0.1)
        for dz in (-0.21, 0.21):
            bloc((0.2 * t, 0.2 * t, 0.05), (x, y, z + dz * t), mat("#7a2f1d", 0.6), arrondi=0.02)
    for y in (2, 6, 11):
        lampe((0, y, 4.2), 330, (1.0, 0.6, 0.28), 1.2)


def o_chaise():
    b = mat("#9a6236", 0.5, grain=0.25)
    bloc((0.6, 0.56, 0.08), (0, 0, 0.52), b)
    for x in (-0.24, 0.24):
        for y in (-0.22, 0.22):
            bloc((0.07, 0.07, 0.5), (x, y, 0.25), b)
        bloc((0.07, 0.07, 0.95), (x, 0.25, 1.0), b)
    for z in (0.95, 1.2, 1.42):
        bloc((0.5, 0.05, 0.13), (0, 0.25, z), b)


def o_assiette():
    rond("cylinder", (0, 0, 0.015), mat("#fbf7ee", 0.15), radius=0.25, depth=0.03, vertices=48)
    rond("torus", (0, 0, 0.035), mat("#3f6fb0", 0.2), major_radius=0.22, minor_radius=0.014)
    rond("cylinder", (0.38, 0.12, 0.11), mat("#cfe8f5", 0.05, 0.1), radius=0.07, depth=0.22, vertices=32)
    for x in (-0.33, 0.31):
        bloc((0.035, 0.3, 0.02), (x, -0.04, 0.012), mat("#d8dce4", 0.15, 1.0), arrondi=0.006)


def o_tasse():
    rond("cylinder", (0, 0, 0.1), mat("#c94b3c", 0.25), radius=0.1, depth=0.2, vertices=32)
    rond("cylinder", (0, 0, 0.2), mat("#5a2f1a", 0.2), radius=0.085, depth=0.02, vertices=32)
    rond("torus", (0.12, 0, 0.1), mat("#c94b3c", 0.25), rot=(math.pi / 2, 0, 0), major_radius=0.055, minor_radius=0.018)


def o_piece():
    rond("cylinder", (0, -0.012, 0), mat("#e8a51c", 0.3, 0.9), rot=(math.pi / 2, 0, 0), radius=0.095, depth=0.045, vertices=5)
    rond("cylinder", (0, 0, 0), mat("#ffc83d", 0.16, 1.0), rot=(math.pi / 2, 0, 0), radius=0.15, depth=0.04, vertices=40)
    rond("torus", (0, -0.02, 0), mat("#ffb21f", 0.2, 1.0), rot=(math.pi / 2, 0, 0), major_radius=0.13, minor_radius=0.018)


def o_tas():
    random.seed(4)
    for k in range(150):
        a, r = random.uniform(0, 6.3), random.uniform(0, 0.75)
        z = max(0.03, (0.8 - r) * 0.75 * random.random())
        rond("cylinder", (r * math.cos(a), r * math.sin(a), z), mat("#ffc83d", 0.18, 1.0), radius=0.11, depth=0.03, vertices=20,
             rot=(random.uniform(-0.6, 0.6), random.uniform(-0.6, 0.6), 0))


def o_comptoir():
    bloc((3.0, 0.7, 1.0), (0, 0, 0.5), mat("#8a5a36", 0.5, grain=0.25))
    bloc((3.15, 0.82, 0.08), (0, 0, 1.03), mat("#f0e4cc", 0.3))
    for k in range(5):
        bloc((0.46, 0.05, 0.72), (-1.2 + k * 0.6, -0.36, 0.5), mat("#a06b42", 0.5))
    for k in range(3):
        bloc((0.17, 0.6, 0.15), (0.75 + k * 0.24, 0.02, 1.15), mat("#d9943f", 0.55, grain=0.5), rot=(0, 0, 0.1), arrondi=0.07)


def o_brosses():
    rond("cylinder", (0, 0, 0.2), mat("#bfe3ea", 0.1, 0.1), radius=0.22, depth=0.4, vertices=40)
    for k, c in enumerate(("#3f6fb0", "#c94b3c", "#ffb02e", "#ff7fae")):
        x = -0.13 + k * 0.09
        bloc((0.045, 0.045, 0.75), (x * 1.5, 0, 0.5), mat(c, 0.3), rot=(0, x * 1.6, 0), arrondi=0.02)
        bloc((0.08, 0.11, 0.17), (x * 2.35, -0.03, 0.88), mat("#ffffff", 0.7), rot=(0, x * 1.6, 0), arrondi=0.02)


def o_toise():
    """Deux colonnes de traits sur un montant de porte : l'une s'arrête à sept ans."""
    bloc((1.5, 0.1, 3.3), (0, 0, 1.65), mat("#efe5d0", 0.6))
    for col, jusque, c in ((-0.36, 10, "#2f5fa8"), (0.36, 7, "#c9405e")):
        for a in range(3, jusque + 1):
            z = 0.55 + (a - 3) * 0.33
            bloc((0.42, 0.03, 0.045), (col, -0.055, z), mat(c, 0.6), arrondi=0)
            ecrire(str(a), (col + (0.29 if col > 0 else -0.3), -0.06, z), 0.2, mat(c, 0.6))
    ecrire("SAM", (-0.36, -0.06, 3.08), 0.2, mat("#2f5fa8", 0.6))


def o_fourchette():
    m = mat("#dfe4ec", 0.12, 1.0)
    bloc((0.06, 0.55, 0.03), (0, 0, 0.03), m, arrondi=0.012)
    bloc((0.17, 0.09, 0.03), (0, 0.3, 0.03), m, arrondi=0.012)
    for k in range(4):
        bloc((0.026, 0.24, 0.026), (-0.066 + k * 0.044, 0.44, 0.03), m, arrondi=0.008)


def gomme(fache):
    """La gomme géante : fourreau rayé en haut, visage sur la partie rose qui efface."""
    bloc((3.2, 1.5, 2.1), (0, 0, 0.95), mat("#ff6f9f", 0.7, grain=0.35), arrondi=0.42)
    bloc((3.34, 1.62, 2.3), (0, 0, 2.75), mat("#f4efe6", 0.55), arrondi=0.1)
    for z, c in ((2.0, "#2a4fd0"), (3.55, "#2a4fd0")):
        bloc((3.38, 1.66, 0.5), (0, 0, z), mat(c, 0.5), arrondi=0.08)
    ecrire("GOMME", (0, -0.84, 2.77), 0.66, mat("#14122a", 0.6))
    for c in (-1, 1):
        rond("uv_sphere", (c * 0.62, -0.68, 1.05), mat("#ffffff", 0.2, 0, 0.6), radius=0.4, segments=40, ring_count=20)
        rond("uv_sphere", (c * 0.57, -1.0, 0.93), mat("#0b0812", 0.12), radius=0.19)
        bloc((0.85, 0.16, 0.19), (c * 0.62, -0.99, 1.5), mat("#4a1230", 0.6), rot=(0, c * (-0.42 if fache else 0.34), 0))
    if fache:
        bloc((1.15, 0.12, 0.13), (0, -0.78, 0.42), mat("#4a1230", 0.6))
    else:
        rond("torus", (0, -0.77, 0.4), mat("#4a1230", 0.6), rot=(math.pi / 2, 0, 0), major_radius=0.13, minor_radius=0.05)
    random.seed(3)
    for _ in range(46):
        a, d = random.uniform(0, 6.3), random.uniform(1.2, 3.0)
        t = random.uniform(0.05, 0.15)
        bloc((t * 2, t, t), (math.cos(a) * d, math.sin(a) * d * 0.6 - 0.3, random.uniform(-1.6, 1.0)), mat("#ff8fb4", 0.8),
             rot=tuple(random.uniform(0, 3) for _ in range(3)), arrondi=0.02)
    lampe((0, -1.6, -0.9), 420, (1.0, 0.35, 0.6), 1.0)


def o_gomme():
    gomme(True)


def o_gommeperdue():
    gomme(False)


def o_pnj():
    """Étiquette de jeu vidéo au-dessus d'une tête."""
    bloc((1.0, 0.09, 0.42), (0, 0, 0), mat("#17142b", 0.4), arrondi=0.05)
    ecrire("PNJ", (0, -0.06, 0), 0.33, mat("#ffe14d", 0.5, 0, 2.2))
    rond("cone", (0, 0, -0.33), mat("#ffe14d", 0.4, 0, 2.2), rot=(math.pi, 0, 0), vertices=4, radius1=0.12, radius2=0, depth=0.2)


def o_canne():
    bloc((0.05, 0.05, 1.2), (0, 0, 0.6), mat("#3a2416", 0.3), arrondi=0.02)
    rond("uv_sphere", (0, 0, 1.22), OR, radius=0.075)


OBJETS = {n[2:]: f for n, f in list(globals().items()) if n.startswith("o_")}


# ---------------------------------------------------------------- personnages
FICHES = {
    # taille : 1 = adulte ; peau, cheveux (forme, couleur), haut, bas, chaussures, accessoires
    "noe": (0.72, "#f2b78c", ("epis", "#7a4426"), "#33a06b", "#345b9c", "#e8493c", ("sac",)),
    "papi": (0.96, "#f0b893", ("couronne", "#f2f0ea"), "#9c3f45", "#5b5048", "#3b2a22", ("lunettes", "moustache")),
    "maman": (0.97, "#f0b48c", ("long", "#5a3222"), "#4a7fc0", "#2f3f63", "#8a3f56", ()),
    "facteur": (1.0, "#d99a70", ("court", "#2a1c18"), "#ffc22e", "#2a4fa8", "#26202c", ("casquette", "sacoche")),
    "odette": (0.88, "#efc3a6", ("chignon", "#e6e2dc"), "#d3313f", "#7a2a38", "#5a2a2a", ("lunettes",)),
    "maitresse": (0.98, "#c98a62", ("chignon", "#241816"), "#7a55b0", "#3f3560", "#26202c", ("lunettes",)),
    "copain": (0.72, "#9c6240", ("court", "#1c1412"), "#ff8a2a", "#3b6e8f", "#f3f0ea", ()),
    "zoe": (0.72, "#f6c4a2", ("couettes", "#d9622b"), "#ffcf3a", "#3f7fb8", "#e8493c", ()),
    "boulangere": (0.98, "#f0b48c", ("chignon", "#d9622b"), "#f7f2e8", "#8a5a36", "#5a3a2a", ("tablier",)),
    "victor": (1.06, "#f2b795", ("court", "#3b3338"), "#33264a", "#1f1a2c", "#0f0d14", ("chapeau", "moustache_fine", "chaine")),
    "boucher": (1.05, "#eaa98a", ("court", "#4a2a1c"), "#f3efe8", "#6b2a30", "#2a1c1c", ("tablier", "moustache")),
    "sam": (0.74, "#eab48e", ("epis", "#241a1c"), "#d9a02e", "#33415f", "#e8e2d6", ()),
    "lea": (0.62, "#eab48e", ("long", "#241a1c"), "#d9a02e", "#8a3f56", "#e8e2d6", ("lueur",)),
    "papa": (1.02, "#e2a67e", ("court", "#2a1c18"), "#4f6b52", "#3a3a48", "#2a201c", ("barbe",)),
}
for k in range(16):  # habitants
    random.seed(100 + k)
    FICHES[f"h{k}"] = (random.choice((0.75, 0.9, 0.97, 1.0, 1.04)), random.choice(("#f2b78c", "#c98a62", "#8f5a3a", "#f6c4a2")),
                       (random.choice(("court", "long", "chignon", "epis")), random.choice(("#2a1c18", "#7a4426", "#d9a24a", "#c9c4bc"))),
                       random.choice(("#d3313f", "#2f8f7a", "#e0a23a", "#5a55b0", "#cf6f9c", "#3f7fb8")), random.choice(("#33415f", "#5b5048", "#6b2a30")),
                       "#26202c", random.choice(((), ("lunettes",), ("casquette",), ("moustache",))))
_acteurs = {}


def arc(points, epaisseur, m, parent):
    cu = bpy.data.curves.new("arc", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", epaisseur, 3
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(points) - 1)
    for bp, pt in zip(sp.bezier_points, points):
        bp.co, bp.handle_left_type, bp.handle_right_type = pt, "AUTO", "AUTO"
    cu.use_fill_caps = True
    cu.materials.append(m)
    o = bpy.data.objects.new("arc", cu)
    scene.collection.objects.link(o)
    o.parent = parent
    return o


def acteur(cle, qui):
    """Construit un personnage ; `cle` distingue deux exemplaires du même."""
    if cle in _acteurs:
        return _acteurs[cle]
    taille, peau_c, (forme, cheveux_c), haut_c, bas_c, pied_c, acc = FICHES[qui]
    enfant = taille < 0.8
    couleurs = []

    def m(c, rug=0.55, metal=0.0, lueur=0.0, grain=0.0):
        """Matière propre au personnage, pour pouvoir le décolorer."""
        nom = f"{cle}{c}{rug}{metal}{lueur}{grain}"
        if nom not in _mats:
            base = mat(c, rug, metal, lueur, grain)
            copie = base.copy()
            _mats[nom] = copie
        b = next(n for n in _mats[nom].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        couleurs.append((b, lineaire(c)))
        return _mats[nom]

    racine = vide(cle)
    buste = vide("buste", (0, 0, 0), racine)

    def p(parent, dim, at, mm, rot=(0, 0, 0), arrondi=0.1):
        o = bloc(dim, at, mm, rot, arrondi)
        o.parent = parent
        return o

    def boule(parent, at, r, mm, ech=(1, 1, 1)):
        o = rond("uv_sphere", at, mm, radius=r, segments=32, ring_count=16)
        o.scale, o.parent = ech, parent
        return o

    peau, haut, bas = m(peau_c, 0.5), m(haut_c, 0.75, grain=0.15), m(bas_c, 0.75, grain=0.12)
    pied, poil = m(pied_c, 0.35), m(cheveux_c, 0.55, grain=0.35)
    noir = m("#17121c", 0.15)
    hanche, ht = (0.5, 0.66) if enfant else (0.84, 0.92)
    large = 0.66 if enfant else 0.86
    jambes, bras = [], []
    for s in (-1, 1):
        j = vide("hanche", (s * large * 0.24, 0, hanche), racine)
        p(j, (large * 0.36, 0.32, hanche - 0.06), (0, 0, -(hanche - 0.06) / 2), bas)
        p(j, (large * 0.4, 0.5, 0.18), (0, -0.07, -hanche + 0.09), pied, arrondi=0.07)
        jambes.append(j)
    robe = qui in ("maman", "odette", "lea", "maitresse")
    p(buste, (large, 0.48, ht), (0, 0, hanche + ht / 2 - 0.04), haut, arrondi=0.2)
    if robe:
        p(buste, (large * 1.16, 0.6, ht * 0.5), (0, 0, hanche + 0.02), haut, arrondi=0.16)
    for s in (-1, 1):
        b = vide("epaule", (s * (large / 2 + 0.05), 0, hanche + ht - 0.2), buste)
        l = 0.5 if enfant else 0.72
        p(b, (0.22, 0.25, l), (s * 0.03, 0, -l / 2 + 0.06), haut, arrondi=0.1)
        boule(b, (s * 0.03, 0, -l - 0.0), 0.135, peau)
        bras.append(b)
    cou = vide("cou", (0, 0, hanche + ht - 0.06), buste)
    tl, tp, th = (0.98, 0.86, 0.88) if enfant else (0.92, 0.82, 0.92)
    p(cou, (tl, tp, th), (0, 0, th / 2), peau, arrondi=0.34)
    f = -tp / 2  # plan du visage
    yz = th * 0.47
    yeux, sourcils = [], []
    for s in (-1, 1):
        boule(cou, (s * tl * 0.5, 0.02, yz - 0.02), 0.11, peau, (0.6, 1, 1.1))
        oeil = vide("oeil", (s * 0.2, f - 0.005, yz), cou)
        boule(oeil, (0, 0, 0), 0.092 if enfant else 0.078, noir, (0.8, 0.35, 1.2))
        boule(oeil, (0.028, -0.032, 0.045), 0.027, m("#ffffff", 0.3, 0, 1.6), (1, 0.5, 1))
        yeux.append(oeil)
        sc = p(cou, (0.19, 0.05, 0.05), (s * 0.2, f - 0.015, yz + 0.2), poil if qui not in ("papi", "odette") else m("#cfc9bf", 0.7), arrondi=0.02)
        sourcils.append(sc)
        boule(cou, (s * 0.32, f + 0.045, yz - 0.17), 0.085, m("#ef8f86", 0.7), (1, 0.35, 0.7))
    boule(cou, (0, f - 0.03, yz - 0.09), 0.055 if enfant else 0.075, peau, (1, 0.9, 0.9))
    levre = m("#7a2c38", 0.5)
    bz = yz - 0.25
    bouches = {
        "content": arc([(-0.12, f - 0.012, bz + 0.03), (0, f - 0.03, bz - 0.035), (0.12, f - 0.012, bz + 0.03)], 0.017, levre, cou),
        "triste": arc([(-0.1, f - 0.012, bz - 0.04), (0, f - 0.03, bz + 0.015), (0.1, f - 0.012, bz - 0.04)], 0.017, levre, cou),
        "neutre": arc([(-0.08, f - 0.02, bz), (0, f - 0.03, bz - 0.004), (0.08, f - 0.02, bz)], 0.016, levre, cou),
        "ouverte": boule(cou, (0, f - 0.005, bz - 0.01), 0.1, m("#5a1624", 0.5), (0.85, 0.3, 0.9)),
    }
    # coiffures
    if forme != "couronne":
        p(cou, (tl + 0.08, tp + 0.08, 0.32), (0, 0.03, th - 0.05), poil, arrondi=0.17)
        p(cou, (tl + 0.08, 0.26, th * 0.72), (0, tp / 2 - 0.05, th * 0.58), poil, arrondi=0.13)
    if forme == "epis":
        for k in range(5):
            p(cou, (0.24, 0.24, 0.26), (-0.36 + k * 0.18, -tp / 2 + 0.03, th - 0.13 + 0.05 * (k % 2)), poil, (0.25, 0.25 * (k - 2), 0), 0.08)
        for k in range(4):
            p(cou, (0.24, 0.3, 0.3), (-0.3 + k * 0.2, 0.05, th + 0.12), poil, (0.3 * (-1) ** k, 0.3 * (k - 1.5), 0), 0.09)
    if forme == "court":
        p(cou, (tl + 0.02, 0.2, 0.18), (0, -tp / 2 + 0.05, th - 0.04), poil, arrondi=0.08)
    if forme == "long":
        for s in (-1, 1):
            p(cou, (0.2, tp * 0.75, th * 1.05), (s * (tl / 2 + 0.0), 0.12, th * 0.42), poil, arrondi=0.1)
            p(cou, (tl * 0.5, 0.18, 0.22), (s * 0.24, -tp / 2 + 0.04, th - 0.08), poil, (0, s * 0.3, 0), 0.09)
        p(cou, (tl, 0.26, th * 1.05), (0, tp / 2 - 0.02, th * 0.4), poil, arrondi=0.12)
    if forme == "chignon":
        boule(cou, (0, 0.18, th + 0.22), 0.23, poil)
        for s in (-1, 1):
            p(cou, (tl * 0.5, 0.16, 0.2), (s * 0.24, -tp / 2 + 0.05, th - 0.07), poil, (0, s * 0.35, 0), 0.08)
    if forme == "couettes":
        for s in (-1, 1):
            boule(cou, (s * (tl / 2 + 0.17), 0.08, th * 0.72), 0.2, poil, (0.85, 0.9, 1.25))
            boule(cou, (s * (tl / 2 + 0.05), 0.06, th * 0.82), 0.07, m("#33a0c8", 0.4))
        for k in range(4):
            p(cou, (0.25, 0.18, 0.2), (-0.32 + k * 0.21, -tp / 2 + 0.04, th - 0.09), poil, arrondi=0.08)
    if forme == "couronne":
        p(cou, (tl + 0.1, 0.4, 0.42), (0, tp / 2 - 0.16, th * 0.55), poil, arrondi=0.17)
        for s in (-1, 1):
            boule(cou, (s * tl / 2, 0.02, th * 0.72), 0.15, poil, (0.7, 1.2, 1.1))
    # accessoires
    if "lunettes" in acc:
        mo = m("#3a2c22", 0.3)
        for s in (-1, 1):
            o = rond("torus", (s * 0.2, f - 0.05, yz), mo, rot=(math.pi / 2, 0, 0), major_radius=0.145, minor_radius=0.017)
            o.parent = cou
        p(cou, (0.12, 0.025, 0.025), (0, f - 0.055, yz + 0.02), mo, arrondi=0.01)
    if "moustache" in acc:
        c = m("#f2f0ea" if qui == "papi" else cheveux_c, 0.7, grain=0.4)
        for s in (-1, 1):
            p(cou, (0.22, 0.11, 0.1), (s * 0.095, f - 0.045, yz - 0.165), c, (0, s * 0.35, 0), 0.05)
    if "moustache_fine" in acc:
        for s in (-1, 1):
            arc([(0, f - 0.05, yz - 0.15), (s * 0.13, f - 0.05, yz - 0.18), (s * 0.24, f - 0.03, yz - 0.1)], 0.022, m("#1c1418", 0.4), cou)
    if "barbe" in acc:
        p(cou, (tl * 0.86, 0.3, 0.32), (0, f + 0.12, 0.1), poil, arrondi=0.13)
    if "casquette" in acc:
        c = m("#2a4fa8" if qui == "facteur" else "#8a3f45", 0.6)
        p(cou, (tl + 0.13, tp + 0.13, 0.26), (0, 0.02, th + 0.08), c, arrondi=0.13)
        p(cou, (tl * 0.8, 0.4, 0.06), (0, f - 0.12, th - 0.02), c, (0.15, 0, 0), 0.03)
    if "chapeau" in acc:
        for r_, d_, z_, c_ in ((0.72, 0.06, 0.02, "#17121f"), (0.45, 0.72, 0.38, "#17121f"), (0.46, 0.12, 0.12, "#a5273a")):
            o = rond("cylinder", (0, 0.02, th + z_), m(c_, 0.35), radius=r_, depth=d_, vertices=48)
            o.parent = cou
    if "sacoche" in acc:
        p(buste, (0.5, 0.2, 0.42), (0.42, -0.2, hanche + 0.05), m("#8a5530", 0.6, grain=0.3), arrondi=0.07)
        p(buste, (0.09, 0.53, 1.1), (0.02, 0, hanche + ht * 0.55), m("#734424", 0.6), (0, -0.6, 0), 0.03)
    if "sac" in acc:
        p(buste, (0.56, 0.26, 0.56), (0, 0.34, hanche + ht * 0.55), m("#e8493c", 0.6, grain=0.2), arrondi=0.1)
        for s in (-1, 1):
            p(buste, (0.09, 0.52, 0.5), (s * 0.2, 0.0, hanche + ht * 0.62), m("#c93a30", 0.6), arrondi=0.03)
    if "tablier" in acc:
        p(buste, (large * 0.78, 0.06, ht * 1.0), (0, -0.25, hanche + ht * 0.36), m("#d9483f" if qui == "boulangere" else "#ffffff", 0.8), arrondi=0.03)
    if "chaine" in acc:
        arc([(-0.25, -0.25, hanche + 0.4), (0, -0.3, hanche + 0.28), (0.25, -0.25, hanche + 0.4)], 0.02, OR, buste)
        p(buste, (0.18, 0.05, 0.5), (0, -0.24, hanche + ht - 0.32), m("#f3efe6", 0.6), arrondi=0.02)
        p(buste, (0.26, 0.08, 0.13), (0, -0.27, hanche + ht - 0.13), m("#a5273a", 0.4), arrondi=0.04)
    racine.scale = (taille / (0.72 if enfant else 1.0) * (0.92 if enfant else 1.0),) * 3
    a = {"racine": racine, "buste": buste, "cou": cou, "bras": bras, "jambes": jambes, "bouches": bouches, "yeux": yeux,
         "sourcils": sourcils, "hanche": hanche, "ech": racine.scale[0], "couleurs": couleurs, "yz": yz,
         "haut": (hanche + ht + th) * racine.scale[0], "yeux_z": (hanche + ht - 0.06 + yz) * racine.scale[0]}
    _acteurs[cle] = a
    return a


def decolorer(a, g):
    for b, (r_, v, bl) in a["couleurs"]:
        lum = (0.3 * r_ + 0.55 * v + 0.15 * bl) * 0.62 + 0.05
        b.inputs["Base Color"].default_value = (r_ + (lum - r_) * g, v + (lum * 1.02 - v) * g, bl + (lum * 1.1 - bl) * g, 1)


def poser_acteur(a, d, k, n, boucle):
    """Pose à l'image k d'un plan de n images. Les mouvements en boucle se referment exactement."""
    ph = 2 * math.pi * k / n
    u = 0.0 if n < 2 else (k / n if boucle else k / (n - 1))
    anim, hum = d.get("anim", "calme"), d.get("hum", "neutre")
    x, y = d["p"]
    z = d.get("z", 0.0)
    cap = math.radians(d.get("cap", 0))
    if "vers" in d:
        e = u * u * (3 - 2 * u) if d.get("doux") else u
        x, y = x + (d["vers"][0] - x) * e, y + (d["vers"][1] - y) * e
    g = d.get("gris", 0)
    decolorer(a, g if not isinstance(g, list) else g[0] + (g[1] - g[0]) * min(1, max(0, (u - 0.25) / 0.5)))
    r0 = math.sin(ph)
    buste, tete = [0.0, 0.0, 0.0], [0.0, r0 * 0.025, 0.0]
    bras = [[0.0, 0.1 + 0.02 * r0], [0.0, 0.1 + 0.02 * r0]]
    jambes = [0.0, 0.0]
    ouverture = 0.0
    if anim in ("marche", "court"):
        pas = 2 * math.pi * k * (1.35 if anim == "marche" else 2.2) / CADENCE
        amp = 0.55 if anim == "marche" else 0.95
        jambes = [math.sin(pas) * amp, -math.sin(pas) * amp]
        bras = [[-math.sin(pas) * amp, 0.1], [math.sin(pas) * amp, 0.1]]
        z += abs(math.cos(pas)) * (0.05 if anim == "marche" else 0.13)
        buste[0] = 0.05 if anim == "marche" else 0.22
        buste[1] = math.sin(pas) * 0.04
    if "assis" in anim:
        z += 0.56 - a["hanche"] * a["ech"] + 0.04
        jambes = [-1.45, -1.45]
        bras = [[-0.75 + 0.04 * r0, 0.12], [-0.75 - 0.04 * r0, 0.12]]
        buste[0] = 0.02 * r0
    if "parle" in anim:
        ouverture = 0.35 + 0.65 * abs(math.sin(ph * 2 + 0.4)) * abs(math.cos(ph * 1.0))
        tete = [0.05 * math.sin(ph * 2), 0.05 * r0, 0.06 * r0]
        if "assis" not in anim:
            bras[1] = [-0.75 - 0.3 * math.sin(ph), 0.28]
    if "tend" in anim:
        bras[1] = [-1.45 + 0.05 * r0, 0.05]
    if "montre" in anim:
        bras[1] = [-1.35 + 0.06 * r0, 0.35]
    if "frappe" in anim:
        bras[1] = [-1.75 + 0.35 * max(0, math.sin(ph * 2)), 0.05]
    if "mains" in anim:  # regarde ses mains
        bras = [[-1.15 + 0.04 * r0, -0.22], [-1.15 - 0.04 * r0, -0.22]]
        tete[0] = 0.2
    if "leve" in anim:
        bras = [[-2.75 + 0.15 * r0, -0.6], [-2.75 - 0.15 * r0, -0.6]]
        z += 0.12 * abs(math.sin(ph))
    if "baisse" in anim:
        tete[0], buste[0] = 0.42 + 0.02 * r0, 0.1
    if "pousse" in anim:
        bras = [[-1.4 + 0.25 * math.sin(ph * 2), 0.0], [-1.4 - 0.25 * math.sin(ph * 2), 0.0]]
        buste[0] = 0.2 + 0.08 * math.sin(ph * 2)
    if "crie" in anim:
        ouverture, tete[0] = 1.0, -0.22 + 0.05 * math.sin(ph * 3)
        bras = [[-0.5, 0.8 + 0.15 * r0], [-0.5, 0.8 - 0.15 * r0]]
    if "trebuche" in anim:
        q = min(1, u * 1.6)
        buste[0], z = 0.55 * q, z + 0.2 * math.sin(q * math.pi)
        bras = [[-2.1 * q, -0.4], [-1.9 * q, -0.5]]
        jambes = [0.7 * q, -0.3 * q]
    if "tremble" in anim:
        x += 0.012 * math.sin(ph * 5)
        tete[2] += 0.02 * math.sin(ph * 4)
    if "caresse" in anim:
        bras[1] = [-1.1 + 0.12 * r0, 0.2]
    for i, v in enumerate(d.get("tete", [])):
        tete[i] += math.radians(v)
    r_ = a["racine"]
    r_.scale = (a["ech0"] * d.get("e", 1),) * 3
    r_.location, r_.rotation_euler = (x, y, z), (0, 0, cap)
    a["buste"].rotation_euler = buste
    a["cou"].rotation_euler = tete
    for i in (0, 1):
        s = 1 if i else -1
        a["bras"][i].rotation_euler = (bras[i][0], -s * bras[i][1], 0)
        a["jambes"][i].rotation_euler = (jambes[i], 0, 0)
        cligne = boucle and n >= 8 and k == n - 2
        ferme = hum == "ferme" or cligne
        a["yeux"][i].scale = (1.05 if ferme else 1, 1, 0.12 if ferme else (1.25 if hum == "surpris" else 0.72 if hum == "mechant" else 1))
        inc = {"triste": 0.32, "peur": 0.35, "mechant": -0.42, "surpris": 0.1}.get(hum, 0.06)
        a["sourcils"][i].rotation_euler = (0, s * inc, 0)
        a["sourcils"][i].location.z = a["yz"] + {"surpris": 0.27, "peur": 0.25, "mechant": 0.145}.get(hum, 0.2)
    forme = {"content": "content", "triste": "triste", "peur": "ouverte", "surpris": "ouverte", "mechant": "neutre"}.get(hum, "neutre")
    if ouverture:
        forme = "ouverte"
    for nom, o in a["bouches"].items():
        o.hide_render = nom != forme
    o = a["bouches"]["ouverte"]
    q = ouverture or (0.55 if hum == "peur" else 0.75)
    o.scale = (0.75 if hum == "surpris" else 1.0, 0.3, max(0.18, q))
    return a


# ---------------------------------------------------------------- caméra et rendu
cam = bpy.data.cameras.new("cam")
camera = bpy.data.objects.new("cam", cam)
scene.collection.objects.link(camera)
scene.camera = camera
cam.dof.use_dof = True
r = scene.render
r.engine = "CYCLES"
if os.environ.get("GPU"):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = os.environ["GPU"]
    prefs.get_devices()
    for q in prefs.devices:
        q.use = q.type != "CPU"
    scene.cycles.device = "GPU"
    print("GPU", [q.name for q in prefs.devices if q.use], flush=True)
r.use_persistent_data = True
r.resolution_x, r.resolution_y = LARG, HAUT
r.image_settings.file_format = "PNG"
r.image_settings.compression = 20
scene.cycles.use_adaptive_sampling = True
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 5
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
remplissage = bpy.data.lights.new("remplissage", "AREA")
remplissage.size = 2.2
o_rempl = bpy.data.objects.new("remplissage", remplissage)
scene.collection.objects.link(o_rempl)
liseré = bpy.data.lights.new("lisere", "AREA")
liseré.size = 1.6
o_lis = bpy.data.objects.new("lisere", liseré)
scene.collection.objects.link(o_lis)
_objets = {}
PROFONDEUR = bpy.data.materials.new("profondeur")  # gris = 1 / distance à la caméra
PROFONDEUR.use_nodes = True
_nt = PROFONDEUR.node_tree
_nt.nodes.clear()
_cam, _inv, _em, _out = (_nt.nodes.new(q) for q in ("ShaderNodeCameraData", "ShaderNodeMath", "ShaderNodeEmission", "ShaderNodeOutputMaterial"))
_inv.operation = "DIVIDE"
_inv.inputs[0].default_value = 1.0
_nt.links.new(_cam.outputs["View Z Depth"], _inv.inputs[1])
_nt.links.new(_inv.outputs[0], _em.inputs["Color"])
_nt.links.new(_em.outputs[0], _out.inputs["Surface"])


def rendre_profondeur(chemin):
    couche, vs = bpy.context.view_layer, scene.view_settings
    garde = vs.view_transform, vs.look, vs.exposure, scene.world, scene.cycles.samples
    couche.material_override = PROFONDEUR
    vs.view_transform, vs.look, vs.exposure, scene.world = "Raw", "None", 0, None
    scene.cycles.samples, scene.cycles.use_denoising, cam.dof.use_dof = 1, False, False
    r.resolution_percentage, r.image_settings.color_mode, r.image_settings.color_depth = 50, "BW", "16"
    r.filepath = chemin
    bpy.ops.render.render(write_still=True)
    r.image_settings.color_mode, r.image_settings.color_depth = "RGBA", "8"
    couche.material_override = None
    scene.cycles.use_denoising, cam.dof.use_dof = True, True
    vs.view_transform, vs.look, vs.exposure, scene.world, scene.cycles.samples = garde



def cadrage(v):
    """`cam` : [x, y, z, cible x, y, z, focale], ou un plan prédéfini sur un personnage."""
    c = v["cam"]
    if isinstance(c, list):
        return c[:3], c[3:6], c[6]
    genre, qui = c.split(":")
    d = next(a for a in v["acteurs"] if a.get("cle", a["q"]) == qui)
    a = _acteurs[d.get("cle", d["q"])]
    x, y = d["p"]
    z = d.get("z", 0) + a["yeux_z"] + (0.56 - a["hanche"] * a["ech"] + 0.04 if "assis" in d.get("anim", "") else 0)
    cap = math.radians(d.get("cap", 0) * 0.62)
    dx, dy = math.sin(cap), -math.cos(cap)
    dist, dz, cz, foc = {"tresgros": (2.5, 0.02, 0.0, 50), "gros": (3.5, 0.08, -0.14, 48), "moyen": (4.9, 0.2, -0.45, 42),
                         "plongee": (3.3, 0.75, -0.3, 40), "contre": (3.3, -0.95, -0.05, 34)}[genre]
    return (x + dx * dist, y + dy * dist, max(0.18, z + dz)), (x, y, z + cz), foc


def rendre(i, v):
    t0 = time.time()
    v["i"] = i
    os.makedirs(DOSSIER, exist_ok=True)
    nom_vue = v.get("cle") or f"v{i:03d}"  # la clé dépend du contenu : un plan déjà rendu n'est jamais refait
    fiche = os.path.join(DOSSIER, f"{nom_vue}.json")
    if os.path.exists(fiche):
        return
    ciel_actif(v.get("ciel", "jour"))
    decor = decor_actif(v["set"])
    acteurs = [(d, acteur(d.get("cle", d["q"]), d["q"])) for d in v.get("acteurs", [])]
    for _, a in acteurs:
        a.setdefault("ech0", a["racine"].scale[0])
    presents = {id(a) for _, a in acteurs}
    for a in _acteurs.values():
        for o in membres(a["racine"]):
            o.hide_render = id(a) not in presents
    for g in _objets.values():
        for o in membres(g):
            o.hide_render = True
    fixes, mobiles = [], []
    for j, ob in enumerate(v.get("objets", [])):
        cle = (ob["n"], sum(1 for q in v["objets"][:j] if q["n"] == ob["n"]))
        if cle not in _objets:
            _objets[cle] = groupe(OBJETS[ob["n"]])
        g = _objets[cle]
        for o in membres(g):
            o.hide_render = False
        g.location, g.scale = ob["p"], (ob.get("e", 1.0),) * 3
        g.rotation_euler = [math.radians(q) for q in ob.get("r", (0, 0, 0))]
        (mobiles if "vers" in ob else fixes).append((ob, g))

    duree = v["duree"]
    boucle = not any("vers" in d or d.get("anim") in ("marche", "court", "trebuche") or isinstance(d.get("gris"), list) for d, _ in acteurs) and not mobiles
    total = max(1, math.ceil(duree * CADENCE))
    n = 8 if boucle else total  # les boucles ne dépendent pas de la durée du plan
    if not acteurs and not mobiles:
        n = 0

    def pose(k):
        for d, a in acteurs:
            poser_acteur(a, d, k, max(n, 1), boucle)
        for ob, g in mobiles:
            u = k / max(n - 1, 1)
            de, vers = ob["p"], ob["vers"]
            g.location = [de[q] + (vers[q] - de[q]) * u for q in range(3)]
            g.location.z += ob.get("arc", 0) * 4 * u * (1 - u)
            g.rotation_euler = (0, 0, u * math.pi * 2 * ob.get("tours", 0))

    pose(n // 2)
    bpy.context.view_layer.update()
    pos, cible, foc = cadrage(v)
    camera.location = pos
    camera.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    cam.lens = foc
    cam.dof.focus_distance = v.get("nette", (Vector(cible) - Vector(pos)).length)
    cam.dof.aperture_fstop = v.get("ouv", 1.1)
    direction = (Vector(pos) - Vector(cible)).normalized()
    cote = Vector((-direction.y, direction.x, 0)).normalized()
    interieur = v["set"] in ("cuisine", "salle", "boulangerie")
    o_rempl.location = Vector(cible) + direction * 3.2 + cote * 1.6 + Vector((0, 0, 1.6))
    o_rempl.rotation_euler = (Vector(cible) - o_rempl.location).to_track_quat("-Z", "Y").to_euler()
    remplissage.energy = {"nuit": 55, "soir": 70}.get(v.get("ciel"), 60 if interieur else 45) * v.get("rempl", 1.0)
    remplissage.color = (1.0, 0.86, 0.72) if v.get("ciel") != "nuit" or interieur else (0.75, 0.82, 1.0)
    o_lis.location = Vector(cible) - Vector((direction.x, direction.y, 0)) * 1.8 - cote * 1.5 + Vector((0, 0, 1.7))
    o_lis.rotation_euler = (Vector(cible) - o_lis.location).to_track_quat("-Z", "Y").to_euler()
    liseré.energy = 0 if interieur else {"nuit": 90, "soir": 110}.get(v.get("ciel"), 40)
    liseré.color = {"nuit": (0.55, 0.65, 1.0), "soir": (1.0, 0.55, 0.45)}.get(v.get("ciel"), (1.0, 0.95, 0.85))

    noir = v.get("eteint", False)
    for nom, mm in _mats.items():
        if isinstance(nom, tuple) and nom[3] > 0 and nom[0] != "#ffffff" and nom[0] != "#fff4d6":
            b = next(q for q in mm.node_tree.nodes if q.type == "BSDF_PRINCIPLED")
            b.inputs["Emission Strength"].default_value = 0 if noir else nom[3]
    for o in membres(decor):
        if o.type == "LIGHT":
            o.hide_render = noir

    corps = [o for _, a in acteurs for o in membres(a["racine"])] + [o for _, g in mobiles for o in membres(g)]
    if CROQUIS:
        r.use_border, r.film_transparent, scene.cycles.samples = False, False, 4
        r.filepath = os.path.join(DOSSIER, f"c{i:03d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"CROQUIS {i} {time.time() - t0:.1f} s", flush=True)
        return
    # 1. décor, avec les ombres des personnages mais sans eux
    fige = any("vers" in d for d, _ in acteurs)
    r.use_border, r.film_transparent = False, False
    r.resolution_percentage = 100 if APERCU else 80
    caches = [o.hide_render for o in corps]
    for o in corps:
        o.visible_camera = False
        if fige:
            o.hide_render = True
    scene.cycles.samples = 10 if APERCU else 24
    scene.cycles.adaptive_threshold = 0.04
    r.filepath = os.path.join(DOSSIER, f"{nom_vue}.png")
    bpy.ops.render.render(write_still=True)
    rendre_profondeur(os.path.join(DOSSIER, f"{nom_vue}_z.png"))
    t1 = time.time()
    infos = {"n": n, "boucle": boucle, "cadence": CADENCE, "duree": duree, "distance": (Vector(cible) - Vector(pos)).length, "focale": foc}
    if n:
        for o, h in zip(corps, caches):
            o.visible_camera, o.hide_render = True, h
        # 2. personnages seuls ; les objets posés devant eux les masquent
        gardes = {o for _, g in fixes for o in membres(g)}
        etat = [(o, o.hide_render) for o in membres(decor)]
        for o, _ in etat:
            if o.type != "LIGHT":
                o.hide_render = True
        astres = [(o, o.hide_render) for o in membres(_ciels[v.get("ciel", "jour")][1]) if o.type != "LIGHT"]
        for o, _ in astres:
            o.hide_render = True
        for o in gardes:
            o.is_holdout = True
        r.film_transparent = True
        xs, ys = [], []
        for k in {0, n // 3, n // 2, 2 * n // 3, n - 1}:
            pose(k)
            bpy.context.view_layer.update()
            for o in corps:
                if o.type in ("MESH", "CURVE") and not o.hide_render:
                    for c in o.bound_box:
                        q = world_to_camera_view(scene, camera, o.matrix_world @ Vector(c))
                        if q.z > 0:
                            xs.append(q.x)
                            ys.append(q.y)
        m = 0.05
        bx0, bx1 = max(0, min(xs) - m), min(1, max(xs) + m)
        by0, by1 = max(0, min(ys) - m), min(1, max(ys) + m)
        r.use_border = True
        r.use_crop_to_border = True
        r.resolution_percentage = 75
        infos["cadre"] = [bx0, by0, bx1, by1]
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = bx0, bx1, by0, by1
        scene.cycles.samples = 6 if APERCU else 9
        scene.cycles.adaptive_threshold = 0.08
        cam.dof.use_dof = False
        for k in ([n // 2] if APERCU else range(n)):
            pose(k)
            r.filepath = os.path.join(DOSSIER, f"{nom_vue}_{k:02d}.png")
            bpy.ops.render.render(write_still=True)
        cam.dof.use_dof = True
        r.use_border = False
        r.resolution_percentage = 100
        for o in gardes:
            o.is_holdout = False
        for o, h in etat + astres:
            o.hide_render = h
    json.dump(infos, open(fiche, "w"))
    print(f"VUE {i} {v['set']} décor {t1 - t0:.1f} s, {n} images en {time.time() - t1:.1f} s", flush=True)


vues = json.load(open(FICHIER))["vues"]
for i, v in enumerate(vues):
    if CHOIX is None or i in CHOIX:
        rendre(i, v)
