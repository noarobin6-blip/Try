"""Séquences du cheval 3D sur fond transparent, vues de profil sans perspective : 1 unité du dessin = 3 mm.
python cheval_seq.py <séquence> <dossier> <indices séparés par des virgules>"""
import math, os, sys, time
import bpy, numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chair as C, scene as S

# nom : (images, cadre x0 x1 y0 y1 en unités du dessin, pixels par unité, lumière)
SEQ = {"pas": (52, (-560, 480, -860, 40), 1.35, "lune"), "pose": (24, (-560, 480, -860, 40), 1.35, "lune"), "etire": (32, (-680, 480, -860, 40), 1.35, "lune"), "tete": (24, (-60, 480, -860, -330), 2.7, "lune"), "tetefeu": (24, (-60, 480, -860, -330), 2.7, "feu"), "sabots": (40, (-60, 330, -400, 40), 3.2, "lune"), "dos": (32, (-560, 60, -620, -180), 2.7, "lune")}


def image(nom, i, sortie):
    n, (x0, x1, y0, y1), ppu, lum = SEQ[nom]; s = S.raz(); S.ciel(s, f=.12); u = i / n; t = 2 * math.pi * u
    m, ext, b = None, 0.0, 0.0
    if nom in ("pas", "sabots"): m = u
    if nom == "etire" or nom == "dos": q = i / (n - 1); ext = .30 * q * q * (3 - 2 * q)
    if nom in ("tete", "tetefeu", "pose"): b = .035 + .03 * math.sin(t)
    f, (a, bb), R = C.cheval(m, ext, b, foulee=.40); V, T = C.mailler(f, a, bb, .0095 if ppu < 2 else .0065); S.objet("cheval", V, T, S.robe()); S.crins(R, ext, t / 2, S.mat("crin", Base_Color=(.80, .82, .86, 1), Roughness=.38), vent=.10)
    for k in (-1, 1): bpy.ops.mesh.primitive_uv_sphere_add(radius=.0265, location=R["oeil"] + [0, k * .060, 0]); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(S.mat("oeil", Base_Color=(.004, .004, .006, 1), Roughness=.03))
    if lum == "lune": S.lampe("SUN", (-4, 7, 7), (0, 0, 1), 6.5, (.74, .84, 1), .02); S.lampe("SUN", (5, 6, 3), (0, 0, 1), 2.2, (.55, .68, 1), .1); S.lampe("AREA", (1, -6, 5), (0, 0, 1), 150, (.36, .48, .86), 4)
    else: S.lampe("POINT", (-.35, -1.7, 1.35), (0, 0, 0), 40, (1, .50, .17), .06); S.lampe("SUN", (3, 7, 6), (0, 0, 1), 1.6, (.5, .64, 1), .03)
    d = bpy.data.cameras.new("c"); d.type = "ORTHO"; w, h = x1 - x0, y1 - y0; d.ortho_scale = max(w, h) * .003; o = bpy.data.objects.new("c", d); o.location = ((x0 + x1) / 2 * .003, -8, -(y0 + y1) / 2 * .003); o.rotation_euler = (math.pi / 2, 0, 0); bpy.context.collection.objects.link(o); s.camera = o
    S.regler(s, sortie, 100, 20); s.render.resolution_x, s.render.resolution_y = round(w * ppu), round(h * ppu); s.render.film_transparent = True; s.render.image_settings.color_mode = "RGBA"; s.cycles.max_bounces = 2; bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    nom, dossier, L = sys.argv[1], sys.argv[2], [int(k) for k in sys.argv[3].split(",")]; os.makedirs(dossier, exist_ok=True)
    for i in L:
        p = f"{dossier}/{nom}_{i:03d}.png"
        if os.path.exists(p): continue
        a = time.time(); image(nom, i, p); print("SEQ", nom, i, round(time.time() - a, 1), "s", flush=True)
