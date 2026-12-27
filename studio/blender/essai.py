"""Essai de rendu Blender (Cycles) : la maire de dos avec sa clé, devant la mairie, la nuit.

Usage (dans une machine avec bpy) : python essai.py sortie.jpg [largeur hauteur echantillons]
"""

import math
import random
import sys
import time

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
sortie = args[0]
L, H, N = (int(a) for a in args[1:4]) if len(args) > 3 else (720, 1280, 96)
IMAGES = int(args[4]) if len(args) > 4 else 1  # plus d'une : travelling, pour chronométrer

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
random.seed(3)


def matiere(nom, couleur, rugosite=0.45, metal=0.0, lueur=0.0):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    rgb = [int(couleur[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    b.inputs["Base Color"].default_value = (*lin, 1)
    b.inputs["Roughness"].default_value = rugosite
    b.inputs["Metallic"].default_value = metal
    if lueur:
        b.inputs["Emission Color"].default_value = (*lin, 1)
        b.inputs["Emission Strength"].default_value = lueur
    return m


def bloc(dim, pos, mat, rot=(0, 0, 0), arrondi=0.09):
    """Bloc aux arêtes adoucies. Repère : x à droite, y vers le fond, z en haut."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos, rotation=rot)
    o = bpy.context.object
    o.scale = dim
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b = o.modifiers.new("arrondi", "BEVEL")
    b.width = min(arrondi, min(dim) * 0.3)
    b.segments = 4
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


rose = matiere("rose", "#ff2f86", 0.55)
blanc = matiere("blanc", "#fbf3e8", 0.6)
sombre = matiere("sombre", "#2a2140", 0.5)
noir = matiere("noir", "#141018", 0.25)
or_ = matiere("or", "#ffc53d", 0.22, 1.0)
corne = matiere("corne", "#f0b044", 0.4)
pierre = matiere("pierre", "#d9c49a", 0.85)
colonne = matiere("colonne", "#f4ecdd", 0.6)
toit = matiere("toit", "#b9854c", 0.7)

# pavés : chaque pierre est un bloc, avec sa hauteur et sa teinte
paves = [matiere(f"pave{i}", c, 0.35 + 0.15 * i) for i, c in enumerate(["#6f6894", "#827aa8", "#5b557e"])]
modeles = []
for m in paves:
    o = bloc((0.78, 0.5, 0.16), (0, 0, -5), m, arrondi=0.05)
    modeles.append(o)
for j in range(-18, 26):
    for i in range(-10, 11):
        o = random.choice(modeles).copy()
        o.location = (i * 0.84 + (j % 2) * 0.42, j * 0.55, -0.08 + random.uniform(-0.02, 0.02))
        o.rotation_euler.z = random.uniform(-0.03, 0.03)
        scene.collection.objects.link(o)
for o in modeles:
    bpy.data.objects.remove(o)

# mairie
bloc((8.4, 2.4, 5.0), (0, 9.2, 2.5), pierre, arrondi=0.06)
for x in (-3.4, -1.7, 0, 1.7, 3.4):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.3, depth=4.2, vertices=32, location=(x, 7.7, 2.1))
    o = bpy.context.object
    o.data.materials.append(colonne)
    bpy.ops.object.shade_auto_smooth()
    bloc((0.85, 0.85, 0.22), (x, 7.7, 4.3), colonne)
    bloc((0.85, 0.85, 0.22), (x, 7.7, 0.11), colonne)
for k, (w, z) in enumerate([(9.4, 4.8), (7.0, 5.4), (4.2, 6.0), (1.8, 6.6)]):
    bloc((w, 2.8, 0.6), (0, 8.6, z), toit)
bloc((3.6, 0.2, 0.75), (0, 7.1, 4.85), colonne)
bpy.ops.object.text_add(location=(0, 6.98, 4.85), rotation=(math.pi / 2, 0, 0))
texte = bpy.context.object
texte.data.body = "MAIRIE"
texte.data.align_x = texte.data.align_y = "CENTER"
texte.data.size = 0.62
texte.data.extrude = 0.03
texte.data.materials.append(noir)

# fenêtres allumées et maisons voisines
fenetre = matiere("fenetre", "#ffcf7a", 0.3, 0.0, 3.5)
for x0, c in ((-7.4, "#6b4a8a"), (7.4, "#3f6f74")):
    bloc((3.6, 2.4, 5.4), (x0, 7.6, 2.7), matiere(f"mur{x0}", c, 0.8))
    for dx in (-0.8, 0.8):
        for z in (1.6, 3.6):
            bloc((0.8, 0.1, 0.9), (x0 + dx, 6.36, z), fenetre if random.random() < 0.7 else noir)

# réverbères
globe = matiere("globe", "#ffd595", 0.2, 0.0, 14)
for x, y in ((-3.6, 2.5), (3.8, 4.5)):
    bloc((0.14, 0.14, 3.2), (x, y, 1.6), noir)
    bloc((0.45, 0.45, 0.45), (x, y, 3.4), globe)
    lampe = bpy.data.lights.new("rv", "POINT")
    lampe.energy, lampe.color, lampe.shadow_soft_size = 260, (1, 0.68, 0.35), 0.3
    o = bpy.data.objects.new("rv", lampe)
    o.location = (x, y - 0.4, 3.4)
    scene.collection.objects.link(o)

# la maire, de dos (la caméra est côté -y)
for s in (-1, 1):
    bloc((0.42, 0.42, 0.95), (s * 0.3, 0, 0.48), sombre)
    bloc((0.46, 0.55, 0.2), (s * 0.3, 0.04, 0.1), noir)
    bloc((0.34, 0.4, 1.05), (s * 0.84, 0, 1.68), rose, (0, -s * 0.12, 0))
    bloc((0.36, 0.42, 0.24), (s * 0.91, 0, 1.08), blanc)
    bloc((0.55, 0.2, 0.28), (s * 0.94, 0, 3.0), blanc, (0, s * 0.25, 0))
    bloc((0.22, 0.22, 0.55), (s * 0.44, 0.08, 3.62), corne, (0, s * 0.3, 0))
    bloc((0.18, 0.18, 0.36), (s * 0.66, 0.08, 3.96), corne, (0, s * 0.9, 0))
bloc((1.3, 0.72, 1.3), (0, 0, 1.62), rose, arrondi=0.2)
bloc((1.34, 1.0, 1.12), (0, 0, 2.84), blanc, arrondi=0.26)

# la clé : un axe et deux oreilles percées
def anneau(x):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.25, minor_radius=0.095, location=(x, -1.02, 1.72),
                                     rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object
    o.data.materials.append(or_)
    bpy.ops.object.shade_smooth()


bpy.ops.mesh.primitive_cylinder_add(radius=0.1, depth=0.7, vertices=32, location=(0, -0.68, 1.72),
                                    rotation=(math.pi / 2, 0, 0))
bpy.context.object.data.materials.append(or_)
anneau(-0.32)
anneau(0.32)
bloc((0.34, 0.16, 0.16), (0, -1.02, 1.72), or_)

# éclairage de nuit : lune froide, contre-jour, lumière chaude sur la clé
monde = bpy.data.worlds.new("nuit")
scene.world = monde
monde.use_nodes = True
fond = monde.node_tree.nodes["Background"]
fond.inputs["Color"].default_value = (0.012, 0.014, 0.06, 1)
fond.inputs["Strength"].default_value = 1.0
for _ in range(140):
    bloc((0.05, 0.05, 0.05), (random.uniform(-22, 22), 24, random.uniform(7, 30)),
         matiere("etoile", "#ffffff", 1, 0, 6), arrondi=0.01)


def aire(pos, energie, couleur, taille, cible=(0, 0, 1.8)):
    lampe = bpy.data.lights.new("aire", "AREA")
    lampe.energy, lampe.color, lampe.size = energie, couleur, taille
    o = bpy.data.objects.new("aire", lampe)
    o.location = pos
    o.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(o)


aire((-6, -4, 8), 650, (0.45, 0.55, 1.0), 4)
aire((4, 3, 4.5), 420, (0.75, 0.45, 1.0), 2)
aire((2.2, -3.6, 2.0), 90, (1.0, 0.72, 0.4), 1.2, (0, -1, 1.7))
aire((0, 4.5, 6.5), 380, (1.0, 0.7, 0.45), 3, (0, 8, 3))

cam = bpy.data.cameras.new("cam")
cam.lens = 42
cam.dof.use_dof = True
cam.dof.focus_distance = 5.6
cam.dof.aperture_fstop = 0.7
camera = bpy.data.objects.new("cam", cam)
camera.location = (1.7, -6.4, 2.5)
camera.rotation_euler = (Vector((0.05, 0, 2.25)) - camera.location).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(camera)
scene.camera = camera

scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
for genre in ("OPTIX", "CUDA"):
    try:
        prefs.compute_device_type = genre
        prefs.get_devices()
        if any(d.type == genre for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == genre
            scene.cycles.device = "GPU"
            break
    except Exception as e:
        print("GPU", genre, e)
print("rendu sur", scene.cycles.device, prefs.compute_device_type)
scene.cycles.samples = N
scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = L, H
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 90
scene.render.filepath = sortie
scene.render.use_persistent_data = True
for i in range(IMAGES):
    camera.location.x = 1.7 - 0.04 * i
    camera.rotation_euler = (Vector((0.05, 0, 2.25)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = sortie if i == 0 else sortie.replace(".jpg", f"_{i:03d}.jpg")
    debut = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"IMAGE {i} {time.time() - debut:.2f} s", flush=True)
