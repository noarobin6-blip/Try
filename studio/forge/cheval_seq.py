"""Séquences du cheval 3D sur fond transparent, vues de profil sans perspective : 1 unité du dessin = 3 mm.
python cheval_seq.py <séquence> <dossier> <indices séparés par des virgules>"""
import math, os, sys, time
import bpy, numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chair as C, scene as S

# nom : (images, cadre x0 x1 y0 y1 en unités du dessin, pixels par unité, lumière)
SEQ = {"pas": (52, (-560, 480, -860, 40), 1.35, "lune"), "pose": (24, (-560, 480, -860, 40), 1.35, "lune"), "etire": (32, (-680, 480, -860, 40), 1.35, "lune"), "tete": (24, (-60, 480, -860, -330), 2.7, "lune"), "tetefeu": (24, (-60, 480, -860, -330), 2.7, "feu"), "sabots": (40, (-60, 330, -400, 40), 3.2, "lune"), "galop": (20, (-900, 560, -1060, 60), 1.0, "lune"), "dos": (32, (-560, 60, -620, -180), 2.7, "lune")}


def voile_(nom, A, B, longueur, u, m, creux=.10, n=(26, 30), chute=.35):
    """Étoffe au vent, accrochée entre A et B, qui file vers l'arrière."""
    A, B = np.array(A, float), np.array(B, float); V = []
    for i in range(n[0]):
        a = i / (n[0] - 1)
        for k in range(n[1]): v = k / (n[1] - 1); p = A + (B - A) * (a + (.35 - a) * .62 * v ** 1.3 + .05 * v * math.sin(a * 23)); w = np.sin(2 * np.pi * (v * 1.5 - u * 2) + a * 1.6) * creux * v; V.append(p + [-longueur * v * (1 - .12 * v), (a - .5) * .30 * v + w * .7, -chute * v ** 1.7 + w])
    i = np.arange(n[0] * n[1]).reshape(n); a, b, c, d = i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]; return S.objet(nom, np.array(V), np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)]), m)


def cavaliers(u):
    """Le roi couronné, et Dahut en croupe, serrée contre lui."""
    r = .05 * math.sin(2 * math.pi * u + .6); noir = S.mat("roi", Base_Color=(.008, .009, .014, 1), Roughness=.6); robe = S.mat("dahut", Base_Color=(.16, .20, .34, 1), Roughness=.5); g = np.random.default_rng(5); w = np.linspace(0, 1, 14)
    for nom, x, h, p, m in (("roi", -.08, 1.36, .34, noir), ("dahut", -.50, 1.20, .26, noir)):
        f, (a, b) = C.enfant(p=p, tete=0, h=h); V, T = C.mailler(f, a, b, .012); o = S.objet(nom, V, T, m); o.location = (x, 0, 1.46 + r); q = np.array([x, 0, 1.46 + r]); c, s = math.cos(p), math.sin(p); pt = lambda X, Y, Z: q + np.array([c * X + s * Z, Y, -s * X + c * Z]) * h
        if nom == "roi":
            voile_("cape", pt(.05, -.17, .50), pt(-.12, -.12, .02), 1.75, u, S.mat("cape", Base_Color=(.42, .012, .016, 1), Roughness=.7), .16, chute=.30); L = [np.array([pt(.0 + .105 * math.cos(k * .7854), .105 * math.sin(k * .7854), .73), pt(.0 + .12 * math.cos(k * .7854), .12 * math.sin(k * .7854), .84)]) for k in range(8)]; S.meches("couronne", L, .013, S.mat("or", Base_Color=(.9, .55, .16, 1), Metallic=1, Roughness=.25)); S.meches("cercle", [np.array([pt(.112 * math.cos(k * .1571), .112 * math.sin(k * .1571), .735) for k in range(41)])], .013, bpy.data.materials["or"])
            S.meches("barbe", [np.c_[[pt(.085 + .01 * math.sin(k), g.uniform(-.05, .05), .57) + np.array([-.10 * v - .22 * v * v, .02 * math.sin(k + v * 4), -.16 * v + .02 * math.sin(6 * v - 12.57 * u + k)]) for v in w]] for k in range(260)], .0045, S.mat("poil", Base_Color=(.55, .56, .60, 1), Roughness=.5))
        else:
            voile_("traine", pt(-.04, -.20, .26), pt(.10, -.46, -.34), 1.45, u + .3, robe, .12, chute=.22); voile_("jupe", pt(.08, -.19, .26), pt(.28, -.42, -.18), .70, u + .1, robe, .05, chute=.20); K = []
            for k in range(1500): a_ = g.uniform(0, 6.283); b_ = g.uniform(-.2, 1.25); y0, z0 = .094 * math.cos(a_) * math.cos(b_), .665 + .118 * abs(math.sin(a_)) * math.cos(b_ * .8); l = g.uniform(.75, 1.35); K.append(np.array([pt(-.05 + .125 * math.sin(b_) * (z0 > .66), y0, z0) + np.array([-l * v, y0 * .8 * v + .05 * math.sin(k) * v + .05 * v * math.sin(5 * v - 12.57 * u + a_), -.20 * v ** 1.5 * l + .085 * v * math.sin(6.5 * v - 12.57 * u + .5 * math.sin(a_))]) for v in w]))
            S.meches("cheveux", K, .0036, S.mat("cheveux", Base_Color=(.52, .15, .045, 1), Roughness=.35))


def image(nom, i, sortie):
    n, (x0, x1, y0, y1), ppu, lum = SEQ[nom]; s = S.raz(); S.ciel(s, f=.12); u = i / n; t = 2 * math.pi * u
    m, ext, b = None, 0.0, 0.0
    if nom in ("pas", "sabots", "galop"): m = u
    if nom == "galop": b = .16 + .05 * math.sin(t)
    if nom == "etire" or nom == "dos": q = i / (n - 1); ext = .30 * q * q * (3 - 2 * q)
    if nom in ("tete", "tetefeu", "pose"): b = .035 + .03 * math.sin(t)
    f, (a, bb), R = C.cheval(m, ext, b, foulee=.40, galop=nom == "galop"); V, T = C.mailler(f, a, bb, .0095 if ppu < 2 else .0065); S.objet("cheval", V, T, S.robe()); S.crins(R, ext, t / 2, S.mat("crin", Base_Color=(.80, .82, .86, 1), Roughness=.38), vent=.42 if nom == "galop" else .10)
    for k in (-1, 1): bpy.ops.mesh.primitive_uv_sphere_add(radius=.0265, location=R["oeil"] + [0, k * .060, 0]); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(S.mat("oeil", Base_Color=(.004, .004, .006, 1), Roughness=.03))
    if lum == "lune": S.lampe("SUN", (-4, 7, 7), (0, 0, 1), 6.5, (.74, .84, 1), .02); S.lampe("SUN", (5, 6, 3), (0, 0, 1), 2.2, (.55, .68, 1), .1); S.lampe("AREA", (1, -6, 5), (0, 0, 1), 150, (.36, .48, .86), 4)
    else: S.lampe("POINT", (-.35, -1.7, 1.35), (0, 0, 0), 40, (1, .50, .17), .06); S.lampe("SUN", (3, 7, 6), (0, 0, 1), 1.6, (.5, .64, 1), .03)
    if nom == "galop": cavaliers(u)
    d = bpy.data.cameras.new("c"); d.type = "ORTHO"; w, h = x1 - x0, y1 - y0; d.ortho_scale = max(w, h) * .003; o = bpy.data.objects.new("c", d); o.location = ((x0 + x1) / 2 * .003, -8, -(y0 + y1) / 2 * .003); o.rotation_euler = (math.pi / 2, 0, 0); bpy.context.collection.objects.link(o); s.camera = o
    S.regler(s, sortie, 100, 20); s.render.resolution_x, s.render.resolution_y = round(w * ppu), round(h * ppu); s.render.film_transparent = True; s.render.image_settings.color_mode = "RGBA"; s.cycles.max_bounces = 2; bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    nom, dossier, L = sys.argv[1], sys.argv[2], [int(k) for k in sys.argv[3].split(",")]; os.makedirs(dossier, exist_ok=True)
    for i in L:
        p = f"{dossier}/{nom}_{i:03d}.png"
        if os.path.exists(p): continue
        a = time.time(); image(nom, i, p); print("SEQ", nom, i, round(time.time() - a, 1), "s", flush=True)
