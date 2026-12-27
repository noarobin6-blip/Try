"""Biscotteville sous Blender (Cycles) : la grand-rue, la mairie, les personnages.

    python ville.py sortie.jpg [largeur hauteur echantillons] [plan]     plan : rue | duo | cle
"""

import math
import random
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
sortie = args[0]
L, H, N = (int(a) for a in args[1:4]) if len(args) > 3 else (720, 1280, 64)
PLAN = args[4] if len(args) > 4 else "rue"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
random.seed(11)
_mats, _mailles = {}, {}


def lineaire(hexa):
    rgb = [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb)


def mat(couleur, rugosite=0.55, metal=0.0, lueur=0.0, grain=0.0):
    """Matière mise en cache. `grain` ajoute un relief procédural (pierre, crépi)."""
    cle = (couleur, rugosite, metal, lueur, grain)
    if cle not in _mats:
        m = bpy.data.materials.new(couleur)
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        rgb = (*lineaire(couleur), 1)
        b.inputs["Base Color"].default_value = rgb
        b.inputs["Roughness"].default_value = rugosite
        b.inputs["Metallic"].default_value = metal
        if lueur:
            b.inputs["Emission Color"].default_value = rgb
            b.inputs["Emission Strength"].default_value = lueur
        if grain:
            coord = nt.nodes.new("ShaderNodeNewGeometry")
            bruit = nt.nodes.new("ShaderNodeTexNoise")
            bruit.inputs["Scale"].default_value = 7
            bruit.inputs["Detail"].default_value = 6
            relief = nt.nodes.new("ShaderNodeBump")
            relief.inputs["Strength"].default_value = grain
            relief.inputs["Distance"].default_value = 0.12
            nt.links.new(coord.outputs["Position"], bruit.inputs["Vector"])
            nt.links.new(bruit.outputs["Fac"], relief.inputs["Height"])
            nt.links.new(relief.outputs["Normal"], b.inputs["Normal"])
        _mats[cle] = m
    return _mats[cle]


def poser(maille, pos, rot=(0, 0, 0)):
    o = bpy.data.objects.new("o", maille)
    o.location, o.rotation_euler = pos, rot
    scene.collection.objects.link(o)
    return o


def bloc(dim, pos, m, rot=(0, 0, 0), arrondi=0.06):
    """Bloc aux arêtes adoucies ; la géométrie est partagée entre blocs identiques."""
    cle = (tuple(round(d, 3) for d in dim), m.name, arrondi)
    if cle not in _mailles:
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.object
        o.scale = dim
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        r = min(arrondi, min(dim) * 0.3)
        if r > 0.005:
            mod = o.modifiers.new("b", "BEVEL")
            mod.width, mod.segments = r, 3
            bpy.ops.object.modifier_apply(modifier=mod.name)
        maille = o.data
        maille.materials.clear()
        maille.materials.append(m)
        for p in maille.polygons:
            p.use_smooth = True
        maille.set_sharp_from_angle(angle=math.radians(35))
        bpy.data.objects.remove(o)
        _mailles[cle] = maille
    return poser(_mailles[cle], pos, rot)


def rond(genre, pos, m, rot=(0, 0, 0), **k):
    getattr(bpy.ops.mesh, f"primitive_{genre}_add")(location=pos, rotation=rot, **k)
    o = bpy.context.object
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.set_sharp_from_angle(angle=math.radians(35))
    return o


def ecrire(texte, pos, taille, m, rot=(math.pi / 2, 0, 0)):
    bpy.ops.object.text_add(location=pos, rotation=rot)
    o = bpy.context.object
    o.data.body, o.data.size, o.data.extrude = texte, taille, 0.02
    o.data.align_x = o.data.align_y = "CENTER"
    o.data.materials.append(m)


def point(pos, energie, couleur, rayon=0.2):
    l = bpy.data.lights.new("p", "POINT")
    l.energy, l.color, l.shadow_soft_size = energie, couleur, rayon
    o = bpy.data.objects.new("p", l)
    o.location = pos
    scene.collection.objects.link(o)


def aire(pos, energie, couleur, taille, cible):
    l = bpy.data.lights.new("a", "AREA")
    l.energy, l.color, l.size = energie, couleur, taille
    o = bpy.data.objects.new("a", l)
    o.location = pos
    o.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(o)


# ---------------------------------------------------------------- matières
BOIS, FER, BLANC = mat("#5a3624", 0.6), mat("#1d1b24", 0.35, 0.8), mat("#f3ead9", 0.6)
OR = mat("#ffbe33", 0.18, 1.0)
VITRE_ON = mat("#ffc46b", 0.2, 0, 3.2)
VITRE_OFF = mat("#1f2c46", 0.08, 0.6)
FEUILLE = [mat(c, 0.7, grain=0.5) for c in ("#2f7a4a", "#3f9457", "#256a44")]
FLEURS = [mat(c, 0.5) for c in ("#ff4f7a", "#ffd23f", "#ff8a3c")]


def arbre(x, y):
    bloc((0.5, 0.5, 0.45), (x, y, 0.22), mat("#9b8a78", 0.8, grain=0.4))
    bloc((0.14, 0.14, 1.3), (x, y, 1.05), BOIS)
    for dx, dz, r in ((0, 2.0, 0.55), (0.28, 1.75, 0.38), (-0.3, 1.82, 0.4), (0.05, 2.45, 0.34)):
        rond("ico_sphere", (x + dx, y, dz), random.choice(FEUILLE), subdivisions=3, radius=r)


def reverbere(x, y):
    bloc((0.34, 0.34, 0.2), (x, y, 0.1), FER)
    bloc((0.11, 0.11, 2.9), (x, y, 1.5), FER)
    bloc((0.42, 0.42, 0.1), (x, y, 3.42), FER)
    rond("uv_sphere", (x, y, 3.15), mat("#ffd99a", 0.3, 0, 8), radius=0.21)
    point((x, y, 3.15), 110, (1, 0.66, 0.32), 0.22)


def facade(cote, y, profondeur, hauteur, couleur, toit, enseigne=None):
    """Immeuble bordant la rue : `cote` vaut -1 (gauche) ou 1 (droite)."""
    x = cote * 4.6
    face = x - cote * 1.0  # plan de la façade côté rue
    mur = mat(couleur, 0.85, grain=0.35)
    bloc((2.0, profondeur, hauteur), (x, y, hauteur / 2), mur, arrondi=0.04)
    bloc((2.3, profondeur + 0.12, 0.22), (x, y, hauteur + 0.08), BLANC)
    bloc((1.9, profondeur - 0.15, 0.75), (x + cote * 0.1, y, hauteur + 0.55), mat(toit, 0.55, grain=0.3), arrondi=0.2)
    bloc((0.28, 0.28, 0.55), (x, y + profondeur * 0.25, hauteur + 1.1), mat("#a4523c", 0.8))
    bloc((0.12, profondeur, 0.14), (face - cote * 0.03, y, 1.75), BLANC)
    n = max(2, int(profondeur / 0.95))
    pas = profondeur / n
    volet = mat(toit, 0.5)
    for i in range(n):
        yy = y - profondeur / 2 + pas * (i + 0.5)
        for etage, z in enumerate((2.55, 3.85, 5.15)):
            if z + 0.6 > hauteur:
                continue
            allume = random.random() < 0.55
            bloc((0.1, pas * 0.52, 0.86), (face - cote * 0.01, yy, z), BLANC, arrondi=0.02)
            bloc((0.11, pas * 0.4, 0.72), (face - cote * 0.03, yy, z), VITRE_ON if allume else VITRE_OFF, arrondi=0.0)
            bloc((0.13, 0.035, 0.72), (face - cote * 0.035, yy, z), BLANC, arrondi=0.0)
            bloc((0.08, pas * 0.14, 0.86), (face - cote * 0.04, yy - pas * 0.34, z), volet)
            bloc((0.08, pas * 0.14, 0.86), (face - cote * 0.04, yy + pas * 0.34, z), volet)
            if etage == 0:
                bloc((0.34, pas * 0.56, 0.1), (face - cote * 0.16, yy, z - 0.5), FER)
                for k in range(4):
                    bloc((0.14, 0.14, 0.14), (face - cote * 0.2, yy - pas * 0.2 + k * pas * 0.13, z - 0.38),
                         random.choice(FLEURS), arrondi=0.05)
    bloc((0.1, profondeur * 0.55, 1.15), (face - cote * 0.02, y, 0.68), VITRE_ON if enseigne else BOIS)
    for k in (-0.5, 0, 0.5):
        bloc((0.14, 0.06, 1.15), (face - cote * 0.05, y + k * profondeur * 0.55, 0.68), BOIS)
    if enseigne:
        store = [mat("#d8334a", 0.6), BLANC]
        for i in range(10):
            w = profondeur * 0.7 / 10
            bloc((0.75, w, 0.07), (face - cote * 0.36, y - profondeur * 0.35 + w * (i + 0.5), 1.38), store[i % 2],
                 rot=(0, cote * 0.32, 0), arrondi=0.01)
        ecrire(enseigne, (face - cote * 0.12, y, 1.92), 0.36, mat("#ffe9b0", 0.4, 0, 2.0),
               rot=(math.pi / 2, 0, -cote * math.pi / 2))


def mairie(y):
    pierre = mat("#e2cca0", 0.85, grain=0.45)
    bloc((7.6, 2.0, 4.4), (0, y + 1.2, 2.2), pierre)
    for k, z in enumerate((0.1, 0.28, 0.46)):
        bloc((6.6 - k * 0.3, 1.3 - k * 0.3, 0.2), (0, y - 0.2 + k * 0.12, z), BLANC)
    for x in (-2.6, -1.3, 0, 1.3, 2.6):
        rond("cylinder", (x, y - 0.05, 2.25), BLANC, radius=0.2, depth=3.2, vertices=32)
        for z in (0.68, 3.9):
            bloc((0.55, 0.55, 0.14), (x, y - 0.05, z), BLANC)
    for x in (-1.95, -0.65, 0.65, 1.95):
        bloc((0.6, 0.1, 1.5), (x, y + 0.18, 2.6), VITRE_ON)
    bloc((0.9, 0.1, 1.5), (0, y + 0.17, 1.1), BOIS)
    bloc((7.0, 1.4, 0.45), (0, y + 0.1, 4.2), BLANC)
    ecrire("MAIRIE", (0, y - 0.62, 4.2), 0.42, mat("#3b2a1f", 0.5))
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=3.6, depth=1.3, location=(0, y + 0.3, 5.08),
                                    rotation=(0, 0, math.pi / 4))
    o = bpy.context.object
    o.scale = (1.35, 0.3, 1)
    o.data.materials.append(mat("#46618f", 0.45, grain=0.3))
    bloc((1.3, 1.0, 1.3), (0, y + 0.5, 6.0), pierre)
    rond("cylinder", (0, y - 0.02, 6.05), mat("#fff3cf", 0.4, 0, 2.2), rot=(math.pi / 2, 0, 0),
         radius=0.45, depth=0.08, vertices=48)
    bloc((0.05, 0.06, 0.34), (0, y - 0.09, 6.2), FER)
    bloc((0.26, 0.06, 0.05), (0.12, y - 0.09, 6.05), FER)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.05, depth=1.0, location=(0, y + 0.5, 7.15),
                                    rotation=(0, 0, math.pi / 4))
    bpy.context.object.data.materials.append(mat("#46618f", 0.45))
    for x in (-3.1, 3.1):
        bloc((0.05, 0.05, 1.3), (x, y - 0.6, 5.0), FER)
        for i, c in enumerate(("#2449c9", "#f4f4f4", "#e8323c")):
            bloc((0.22, 0.04, 0.5), (x + 0.14 + i * 0.22, y - 0.6, 5.35), mat(c, 0.6), arrondi=0.0)


def sol():
    bloc((40, 70, 0.1), (0, 12, -0.13), mat("#4a4258", 0.9))
    teintes = [mat(c, r, grain=0.25) for c, r in (("#8d86a3", 0.32), ("#a096b0", 0.42), ("#77708f", 0.27))]
    for j in range(-30, 62):
        for i in range(-9, 10):
            bloc((0.44, 0.3, 0.12), (i * 0.47 + (j % 2) * 0.235, j * 0.33, -0.05 + random.uniform(-0.012, 0.012)),
                 teintes[(i * 7 + j * 3 + random.randint(0, 1)) % 3], rot=(0, 0, random.uniform(-0.03, 0.03)),
                 arrondi=0.035)


def ciel():
    monde = bpy.data.worlds.new("ciel")
    scene.world = monde
    monde.use_nodes = True
    nt = monde.node_tree
    coord = nt.nodes.new("ShaderNodeTexCoord")
    axes = nt.nodes.new("ShaderNodeSeparateXYZ")
    rampe = nt.nodes.new("ShaderNodeValToRGB")
    els = rampe.color_ramp.elements
    els[0].position, els[0].color = 0.0, (*lineaire("#d9788f"), 1)
    els[1].position, els[1].color = 0.55, (*lineaire("#0a0d33"), 1)
    milieu = els.new(0.2)
    milieu.color = (*lineaire("#46357c"), 1)
    nt.links.new(coord.outputs["Generated"], axes.inputs[0])
    nt.links.new(axes.outputs["Z"], rampe.inputs["Fac"])
    nt.links.new(rampe.outputs["Color"], nt.nodes["Background"].inputs["Color"])
    etoile = mat("#ffffff", 1, 0, 5)
    for _ in range(220):
        bloc((0.09, 0.09, 0.09), (random.uniform(-30, 30), 45, random.uniform(9, 44)), etoile, arrondi=0.0)
    rond("uv_sphere", (-9, 42, 21), mat("#fff4d6", 0.8, 0, 3.0), radius=1.9, segments=48, ring_count=24)


# ---------------------------------------------------------------- personnages
def personnage(genre, pos, angle=0.0):
    """Personnage en blocs, face à -y avant rotation. Renvoie l'objet parent."""
    parent = bpy.data.objects.new(genre, None)
    scene.collection.objects.link(parent)

    def p(dim, at, m, rot=(0, 0, 0), arrondi=0.09):
        o = bloc(dim, at, m, rot, arrondi)
        o.parent = parent
        return o

    noir, oeil = mat("#15121c", 0.12), mat("#1a1420", 0.2)
    if genre == "maire":
        rose, poil, corne = mat("#ff2f86", 0.45), mat("#fbf3e8", 0.65, grain=0.12), mat("#f2b13f", 0.35)
        for s in (-1, 1):
            p((0.36, 0.4, 0.8), (s * 0.27, 0, 0.45), mat("#2a2140", 0.5))
            p((0.42, 0.56, 0.2), (s * 0.27, -0.06, 0.1), noir)
            p((0.3, 0.34, 0.95), (s * 0.74, 0, 1.38), rose, (0, -s * 0.16, 0))
            p((0.3, 0.34, 0.22), (s * 0.82, 0, 0.82), poil)
            p((0.52, 0.18, 0.26), (s * 0.9, 0.05, 2.62), poil, (0, s * 0.3, 0))
            p((0.2, 0.2, 0.5), (s * 0.4, 0.05, 3.12), corne, (0, s * 0.3, 0))
            p((0.16, 0.16, 0.34), (s * 0.6, 0.05, 3.42), corne, (0, s * 0.85, 0))
            p((0.5, 0.1, 0.32), (s * 0.3, -0.48, 2.56), noir, arrondi=0.1)
            p((0.14, 0.02, 0.05), (s * 0.3 - 0.11, -0.54, 2.66), mat("#ffffff", 0.3, 0, 1.5), arrondi=0.0)
            p((0.08, 0.06, 0.08), (s * 0.13, -0.81, 2.24), oeil)
        p((1.14, 0.66, 1.15), (0, 0, 1.38), rose, arrondi=0.22)
        p((0.34, 0.08, 0.42), (0, -0.33, 1.72), BLANC)
        for k, c in enumerate(("#2449c9", "#f4f4f4", "#e8323c")):
            p((0.13, 0.05, 1.45), (-0.13 + k * 0.13, -0.36 - k * 0.002, 1.4), mat(c, 0.5), (0, -0.72, 0), 0.02)
        p((1.22, 0.92, 1.02), (0, 0, 2.47), poil, arrondi=0.3)
        p((0.14, 0.04, 0.06), (0, -0.5, 2.6), noir)
        p((0.76, 0.36, 0.44), (0, -0.6, 2.17), mat("#ffc9b4", 0.55), arrondi=0.17)
        p((0.3, 0.05, 0.06), (0, -0.8, 2.07), mat("#7a1f45", 0.4))
        p((0.22, 0.18, 0.34), (0, -0.5, 1.82), poil)
    else:  # lulu
        peau, pull, cheveux = mat("#ffc996", 0.55), mat("#ffd23f", 0.6, grain=0.15), mat("#6e3418", 0.45, grain=0.3)
        for s in (-1, 1):
            p((0.26, 0.3, 0.55), (s * 0.17, 0, 0.34), mat("#2449c9", 0.55))
            p((0.3, 0.42, 0.16), (s * 0.17, -0.05, 0.08), mat("#e8323c", 0.35))
            p((0.2, 0.26, 0.68), (s * 0.52, 0, 0.98), pull, (0, -s * 0.22, 0))
            p((0.2, 0.24, 0.16), (s * 0.6, 0, 0.58), peau)
            p((0.2, 0.05, 0.24), (s * 0.2, -0.43, 1.82), BLANC, arrondi=0.08)
            p((0.11, 0.04, 0.14), (s * 0.18, -0.47, 1.8), oeil, arrondi=0.05)
            p((0.035, 0.02, 0.035), (s * 0.18 + 0.03, -0.5, 1.84), mat("#ffffff", 0.3, 0, 2), arrondi=0.0)
            p((0.14, 0.02, 0.07), (s * 0.32, -0.43, 1.6), mat("#ff8f8f", 0.6))
        p((0.78, 0.48, 0.78), (0, 0, 1.0), pull, arrondi=0.18)
        p((1.0, 0.84, 0.94), (0, 0, 1.79), peau, arrondi=0.3)
        p((1.08, 0.92, 0.34), (0, 0.02, 2.24), cheveux, arrondi=0.16)
        p((1.08, 0.22, 0.8), (0, 0.4, 1.83), cheveux, arrondi=0.1)
        for k in range(5):
            p((0.22, 0.16, 0.2 + 0.05 * (k % 2)), (-0.4 + k * 0.2, -0.4, 2.14), cheveux, arrondi=0.07)
        p((0.34, 0.34, 0.34), (0.45, 0.1, 2.52), cheveux, arrondi=0.15)
        p((0.2, 0.04, 0.05), (0, -0.43, 1.52), mat("#7a1f45", 0.4))
    parent.location, parent.rotation_euler.z = pos, angle
    return parent


def cle(pos, echelle=1.0):
    """Clé mécanique dorée : un axe et deux grandes ailettes."""
    parent = bpy.data.objects.new("cle", None)
    scene.collection.objects.link(parent)

    def suivre(o):
        o.parent = parent

    suivre(rond("cylinder", (0, 0, 0), OR, rot=(math.pi / 2, 0, 0), radius=0.11, depth=0.7, vertices=32))
    suivre(rond("torus", (0, 0.3, 0), OR, rot=(math.pi / 2, 0, 0), major_radius=0.15, minor_radius=0.05))
    for s in (-1, 1):
        o = rond("torus", (s * 0.36, -0.42, 0), OR, rot=(math.pi / 2, 0, 0), major_radius=0.24, minor_radius=0.09)
        o.scale = (1.15, 1.45, 1)
        suivre(o)
    suivre(bloc((0.3, 0.16, 0.2), (0, -0.42, 0), OR))
    parent.location, parent.scale = pos, (echelle,) * 3
    return parent


def grande_cle(pos, echelle=1.0):
    """Clé ancienne, lisible de face : anneau, longue tige, deux dents."""
    parent = bpy.data.objects.new("grande_cle", None)
    scene.collection.objects.link(parent)
    pieces = [rond("torus", (0, 0, 0.72), OR, rot=(math.pi / 2, 0, 0), major_radius=0.4, minor_radius=0.12),
              rond("cylinder", (0, 0, -0.34), OR, radius=0.11, depth=1.45, vertices=32),
              rond("torus", (0, 0, 0.24), OR, major_radius=0.13, minor_radius=0.06),
              bloc((0.42, 0.18, 0.17), (0.27, 0, -0.95), OR),
              bloc((0.3, 0.18, 0.15), (0.21, 0, -0.62), OR)]
    for o in pieces:
        o.parent = parent
    parent.location, parent.scale = pos, (echelle,) * 3
    return parent


# ---------------------------------------------------------------- mise en place
sol()
ciel()
mairie(15.5)
gauche = [("#d98a72", "#3f5d86", "BOULANGERIE"), ("#e8c27a", "#8a3f56", None), ("#7fa9a0", "#4b3f73", None),
          ("#c78fb2", "#35607a", "CAFÉ"), ("#d9a066", "#4a6b4a", None)]
droite = [("#8fa3cf", "#8a3f56", None), ("#d97f92", "#3f5d86", "FLEURS"), ("#cdb68a", "#4b3f73", None),
          ("#86b0c4", "#7a4a35", None), ("#b990c9", "#35607a", "LIBRAIRIE")]
for cote, liste in ((-1, gauche), (1, droite)):
    y = -1.5
    for couleur, toit, enseigne in liste:
        prof = random.uniform(2.6, 3.2)
        facade(cote, y + prof / 2, prof - 0.06, random.uniform(4.5, 6.3), couleur, toit, enseigne)
        y += prof
for y in (1.0, 6.0, 11.0):
    reverbere(-2.75, y)
    reverbere(2.75, y + 1.2)
for x, y in ((-2.9, 3.4), (2.9, 4.4), (-2.9, 8.6), (2.9, 9.4), (-4.4, 14.2), (4.4, 14.2)):
    arbre(x, y)

if PLAN == "cle":
    personnage("maire", (0, 2.4, 0), math.pi - 0.18)
    cle((-0.08, 1.75, 1.45), 1.15)
    camera_pos, cible, focale, ouverture = (0.9, -2.5, 2.1), (0, 2.4, 2.0), 45, 0.9
elif PLAN == "duo":
    personnage("maire", (0.72, 3.2, 0), -0.22)
    personnage("lulu", (-0.85, 2.3, 0), 0.3)
    camera_pos, cible, focale, ouverture = (0.0, -3.7, 1.75), (0, 3.0, 2.05), 42, 1.2
else:  # ouverture : la clé géante au-dessus de la ville, la maire au milieu de la rue
    personnage("maire", (0, 4.6, 0), 0.0)
    o = grande_cle((0, 9.0, 8.5), 2.5)
    o.rotation_euler = (0.0, 0.42, 0.0)
    point((0, 7.0, 8.6), 700, (1, 0.74, 0.3), 1.0)
    camera_pos, cible, focale, ouverture = (0.0, -6.2, 1.7), (0, 8.0, 4.7), 27, 2.4

aire((-6, -6, 9), 900, (0.5, 0.6, 1.0), 5, (0, 4, 1))       # lune
aire((5, -3, 4), 260, (1.0, 0.62, 0.75), 3, (0, 3, 1.5))    # contre-teinte rose
aire((0, 9.5, 8), 500, (0.62, 0.55, 1.0), 4, (0, 15, 3))    # mairie
aire((0.5, camera_pos[1] + 1.0, 3.2), 70, (1.0, 0.86, 0.7), 2, (0, 4, 1.8))  # visages

cam = bpy.data.cameras.new("cam")
cam.lens = focale
cam.dof.use_dof = True
cam.dof.aperture_fstop = ouverture
cam.dof.focus_distance = {"rue": 10.8, "duo": 6.4, "cle": 4.1}[PLAN]
camera = bpy.data.objects.new("cam", cam)
camera.location = camera_pos
camera.rotation_euler = (Vector(cible) - Vector(camera_pos)).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(camera)
scene.camera = camera

r = scene.render
r.engine = "CYCLES"
scene.cycles.samples = N
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.03
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 6
r.resolution_x, r.resolution_y = L, H
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = 0.1

# halos autour des sources lumineuses
scene.use_nodes = True
nt = scene.node_tree
nt.nodes.clear()
couches = nt.nodes.new("CompositorNodeRLayers")
halo = nt.nodes.new("CompositorNodeGlare")
halo.glare_type, halo.quality = "BLOOM", "HIGH"
halo.threshold, halo.size, halo.mix = 1.1, 7, -0.35
fin = nt.nodes.new("CompositorNodeComposite")
nt.links.new(couches.outputs["Image"], halo.inputs["Image"])
nt.links.new(halo.outputs["Image"], fin.inputs["Image"])

r.image_settings.file_format = "JPEG"
r.image_settings.quality = 92
r.filepath = sortie
bpy.ops.render.render(write_still=True)
