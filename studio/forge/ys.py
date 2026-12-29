"""Décors 3D de « La ville d'Ys » : mer, digue, cité, vague, Paris. Brouillard calculé dans les matières (pas de volume) : rapide sur processeur.
python ys.py <séquence> <dossier> <indices> [largeur] [échantillons]"""
import math, os, sys, time
import bpy, numpy as np
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chair as C, scene as S

BR = [(.075, .125, .235), 1.0, 40.0, 420.0]  # couleur, force, début, fin du brouillard


def brouillard(m, emit=False):
    """Mélange la matière avec la couleur de l'air selon la distance à la caméra."""
    n = m.node_tree; out = next(k for k in n.nodes if k.type == "OUTPUT_MATERIAL"); src = out.inputs["Surface"].links[0].from_socket; cd = n.nodes.new("ShaderNodeCameraData"); r = n.nodes.new("ShaderNodeMapRange"); r.inputs[1].default_value = BR[2]; r.inputs[2].default_value = BR[3]; r.interpolation_type = "SMOOTHSTEP"; e = n.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*BR[0], 1); e.inputs[1].default_value = BR[1]; x = n.nodes.new("ShaderNodeMixShader"); n.links.new(cd.outputs["View Distance"], r.inputs[0]); n.links.new(r.outputs[0], x.inputs[0]); n.links.new(src, x.inputs[1]); n.links.new(e.outputs[0], x.inputs[2]); n.links.new(x.outputs[0], out.inputs["Surface"]); return m


def pierre(nom="pierre", c=(.16, .17, .20), ech=.6, blocs=None):
    """Pierre sombre, usée ; blocs = (longueur, hauteur) dessine un appareil de pierres taillées."""
    m = S.mat(nom, Roughness=.9); n = m.node_tree; L = n.links; b = n.nodes["Principled BSDF"]; g = n.nodes.new("ShaderNodeNewGeometry"); t = n.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = ech * 2.2; t.inputs["Detail"].default_value = 11; t.inputs["Roughness"].default_value = .68; k = n.nodes.new("ShaderNodeValToRGB"); k.color_ramp.elements[0].position = .30; k.color_ramp.elements[0].color = (*[v * .16 for v in c], 1); k.color_ramp.elements[1].position = .74; k.color_ramp.elements[1].color = (*[v * .62 for v in c], 1); L.new(g.outputs["Position"], t.inputs["Vector"]); L.new(t.outputs[0], k.inputs[0]); w = n.nodes.new("ShaderNodeBump"); w.inputs["Strength"].default_value = .6; w.inputs["Distance"].default_value = .12; L.new(t.outputs[0], w.inputs["Height"]); L.new(w.outputs[0], b.inputs["Normal"])
    if not blocs: L.new(k.outputs[0], b.inputs["Base Color"]); return brouillard(m)
    x = n.nodes.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Position"], x.inputs[0]); a = n.nodes.new("ShaderNodeMath"); a.operation = "ADD"; L.new(x.outputs[0], a.inputs[0]); L.new(x.outputs[1], a.inputs[1]); v = n.nodes.new("ShaderNodeCombineXYZ"); L.new(a.outputs[0], v.inputs[0]); L.new(x.outputs[2], v.inputs[1]); q = n.nodes.new("ShaderNodeTexBrick"); q.inputs["Scale"].default_value = 1; q.inputs["Brick Width"].default_value = blocs[0]; q.inputs["Row Height"].default_value = blocs[1]; q.inputs["Mortar Size"].default_value = .035 * blocs[1]; q.inputs["Color1"].default_value = (1, 1, 1, 1); q.inputs["Color2"].default_value = (.55, .57, .62, 1); q.inputs["Mortar"].default_value = (.12, .12, .14, 1); L.new(v.outputs[0], q.inputs["Vector"]); mx = n.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; L.new(k.outputs[0], mx.inputs[6]); L.new(q.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], b.inputs["Base Color"]); w2 = n.nodes.new("ShaderNodeBump"); w2.inputs["Strength"].default_value = .8; w2.inputs["Distance"].default_value = .10; w2.invert = True; L.new(q.outputs[1], w2.inputs["Height"]); L.new(w.outputs[0], w2.inputs["Normal"]); L.new(w2.outputs[0], b.inputs["Normal"]); return brouillard(m)


def lueur(c=(1, .55, .18), f=6): m = bpy.data.materials.new("feu"); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); o = n.nodes.new("ShaderNodeOutputMaterial"); e = n.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = f; n.links.new(e.outputs[0], o.inputs[0]); return brouillard(m)


class Masse:
    """Accumule des volumes simples dans un seul maillage."""
    def __init__(s): s.V, s.F = [], []
    def ajoute(s, V, F): b = sum(len(v) for v in s.V); s.V.append(np.array(V, float)); s.F += [tuple(i + b for i in f) for f in F]
    def boite(s, x, y, z, l, p, h, a=0): c, d = math.cos(a), math.sin(a); s.ajoute([(x + c * u * l / 2 - d * v * p / 2, y + d * u * l / 2 + c * v * p / 2, z + w * h) for w in (0, 1) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)])
    def toit(s, x, y, z, l, p, h, a=0): c, d = math.cos(a), math.sin(a); s.ajoute([(x + c * u * l / 2 - d * v * p / 2, y + d * u * l / 2 + c * v * p / 2, z + w * h) for u, v, w in ((-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0), (-1, 0, 1), (1, 0, 1))], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (3, 2, 1, 0)])
    def tour(s, x, y, z, r, h, n=14, r2=None): r2 = r if r2 is None else r2; s.ajoute([(x + q * math.cos(2 * math.pi * i / n), y + q * math.sin(2 * math.pi * i / n), k) for q, k in ((r, z), (r2, z + h)) for i in range(n)], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n))])
    def objet(s, nom, m): M = bpy.data.meshes.new(nom); M.from_pydata([tuple(v) for v in np.concatenate(s.V)], [], s.F); M.update(); o = bpy.data.objects.new(nom, M); M.materials.append(m); bpy.context.collection.objects.link(o); return o


def cite(cx=0, cy=0, z0=-26.0, graine=4, feux=6):
    """La ville basse : maisons, remparts, tours et cathédrale, sous le niveau de la mer."""
    g = np.random.default_rng(graine); P, T, W = Masse(), Masse(), Masse()
    for i in range(620):
        r = 88 * math.sqrt(g.random()); a = g.uniform(0, 6.283); x, y = cx + r * math.cos(a), cy + r * math.sin(a) * .8
        if math.hypot(x - cx, (y - cy) * 1.2) < 17: continue
        k = 1 - r / 105; z = z0 + 9 * k * k; l, p, h, o = g.uniform(3.2, 6), g.uniform(3.4, 5), g.uniform(4, 8.5) + 4 * k, g.integers(0, 4) * math.pi / 4 + g.normal(0, .08); P.boite(x, y, z - 4, l, p, h + 4, o); T.toit(x, y, z + h, l * 1.12, p * 1.16, g.uniform(2.4, 4.2), o)
        for q in range(int(g.integers(0, 4))):
            s, u, v = g.choice([-1, 1]), g.uniform(-.34, .34), g.uniform(.25, .8); W.boite(x + math.cos(o) * u * l - math.sin(o) * s * p * .505, y + math.sin(o) * u * l + math.cos(o) * s * p * .505, z + h * v, .55, .06, .95, o)
    for i in range(16): a = i / 16 * 6.283; x, y = cx + 94 * math.cos(a), cy + 76 * math.sin(a); P.tour(x, y, z0 - 2, 3.4, 17); T.tour(x, y, z0 + 15, 4.2, 7, r2=.05); W.boite(x * .97 + cx * .03, y * .97 + cy * .03, z0 + 11, .8, .8, 1.3)
    z = z0 + 8; P.boite(cx, cy, z - 3, 13, 30, 22); T.toit(cx, cy, z + 19, 30.5, 14, 9, math.pi / 2)  # cathédrale
    for sx in (-1, 1): P.boite(cx + sx * 6.5, cy - 17, z - 3, 6, 6, 37); T.tour(cx + sx * 6.5, cy - 17, z + 34, 4.4, 21, 8, .05)
    P.boite(cx, cy + 4, z - 3, 27, 9, 20); T.toit(cx, cy + 4, z + 17, 27.5, 9.6, 7); T.tour(cx, cy + 3, z + 24, 2.6, 27, 8, .04)
    for k in range(9): W.boite(cx - 6.6, cy - 11 + k * 3, z + 5, .1, 1.1, 8); W.boite(cx + 6.6, cy - 11 + k * 3, z + 5, .1, 1.1, 8)
    for q in range(12): W.boite(cx + 2.1 * math.cos(q * .5236), cy - 20.2, z + 15 + 2.1 * math.sin(q * .5236), .8, .1, .8)
    P.objet("murs", pierre("murs", (.24, .22, .23), 1, (1.1, .5))); T.objet("toits", pierre("toits", (.09, .11, .16), 1.4, (.7, .35))); W.objet("fenetres", lueur(f=feux))
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=130, fill_type="NGON", location=(cx, cy, z0 - .5)); bpy.context.object.data.materials.append(pierre("sol", (.07, .07, .08)))


def digue(y=-104.0, haut=9.0, bas=-32.0, larg=420, porte=0.0):
    P = Masse(); e = 13
    for s in (-1, 1): P.boite(s * (larg / 4 + e / 2), y, bas, larg / 2 - e, 14, haut - bas)
    P.boite(0, y, haut - 7, 26, 14, 7)
    for i in range(-15, 16):
        if abs(i) > 0: P.boite(i * 13.0, y - 8.5, bas, 4, 5, haut - bas - 1.5)
    for i in range(-80, 81): P.boite(i * 2.6, y - 6, haut, 1.5, 1.2, 1.7)
    for s in (-1, 1): P.boite(s * 14, y, bas, 7, 20, haut - bas + 13); P.tour(s * 14, y, haut + 13, 5.2, 9, 8, .05)
    P.objet("digue", pierre("digue", (.22, .23, .27), .5, (3.4, 1.5))); D = Masse()
    for s in (-1, 1): a = s * porte * 1.35; D.boite(s * 13 - s * math.cos(a) * 6.5 * 1, y + math.sin(abs(a)) * 6.5, bas, 13, 1.6, haut - 7 - bas, -a)
    D.objet("porte", pierre("bronze", (.16, .10, .05), 1.2))


def mer(t, z=0.0, force=1.0, xmin=-420, xmax=420, y0=-900, y1=-104, houle=1.0, n=(420, 460), ecume=.72, trou=None):
    """Nappe d'eau en relief : somme de houles orientées, crêtes pincées, écume sur les sommets."""
    u = np.linspace(-1, 1, n[0]); X = np.sign(u) * np.abs(u) ** 1.6 * xmax; v = np.linspace(0, 1, n[1]); Y = y1 - (y1 - y0) * v ** 2.1; X, Y = np.meshgrid(X, Y, indexing="ij"); Z = np.zeros_like(X); dx, dy = np.zeros_like(X), np.zeros_like(X); g = np.random.default_rng(7)
    for L, A in ((64, 1.5), (41, 1.0), (27, .72), (17, .44), (10.5, .27), (6.3, .15), (3.9, .085), (2.4, .05)):
        for q in range(3): a = g.normal(1.57, .55); k = 2 * math.pi / L; w = round(math.sqrt(9.81 * k) * 4 / (2 * math.pi)) * 2 * math.pi / 4 if L < 20 else math.sqrt(9.81 * k); p = k * (X * math.cos(a) + Y * math.sin(a)) - w * t + g.uniform(0, 6.283); f = A * houle * .62; Z += f * np.sin(p); dx += .75 * f * math.cos(a) * np.cos(p); dy += .75 * f * math.sin(a) * np.cos(p)
    X2, Y2 = X + dx, Y + dy
    if trou: Z, X2, Y2 = trou(X2, Y2, Z)
    i = np.arange(n[0] * n[1]).reshape(n); a, b, c, d = i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]; T = np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)])
    m = S.mat("mer", Base_Color=(.006, .014, .024, 1), Roughness=.13, IOR=1.33); nt = m.node_tree; B = nt.nodes["Principled BSDF"]; ge = nt.nodes.new("ShaderNodeNewGeometry"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .55; nz.inputs["Detail"].default_value = 12; nz.inputs["Roughness"].default_value = .72; nz.inputs["Distortion"].default_value = 1.4; fx = nt.nodes.new("ShaderNodeAttribute"); fx.attribute_name = "flux"; nt.links.new(fx.outputs["Vector"], nz.inputs["Vector"]); bu = nt.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .35; bu.inputs["Distance"].default_value = .22; nt.links.new(nz.outputs[0], bu.inputs["Height"]); nt.links.new(bu.outputs[0], B.inputs["Normal"])
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "ecume"; mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; r1 = nt.nodes.new("ShaderNodeMapRange"); r1.inputs[1].default_value = .50; r1.inputs[2].default_value = .64; nt.links.new(nz.outputs[0], r1.inputs[0]); nt.links.new(at.outputs["Fac"], mu.inputs[0]); nt.links.new(r1.outputs[0], mu.inputs[1]); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (.006, .014, .024, 1); mx.inputs[7].default_value = (.62, .70, .80, 1); nt.links.new(mu.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], B.inputs["Base Color"]); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[3].default_value = .13; mr.inputs[4].default_value = .85; nt.links.new(mu.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], B.inputs["Roughness"]); brouillard(m)
    o = S.objet("mer", np.stack([X2, Y2, Z * force + z], -1).reshape(-1, 3), T, m); s = Z.std() + 1e-6; E = np.clip((Z / s - ecume) / 1.3, 0, 1); A = o.data.attributes.new("ecume", "FLOAT", "POINT"); F_ = o.data.attributes.new("flux", "FLOAT_VECTOR", "POINT"); F_.data.foreach_set("vector", (trou.F if trou and hasattr(trou, "F") else np.stack([X2 * .62, Y2 * .62, Z * .3 + t * .12], -1)).astype(np.float32).ravel()); A.data.foreach_set("value", (E if not trou or not hasattr(trou, "E") else np.clip(E * .5 + trou.E, 0, 1)).astype(np.float32).ravel()); return o


def lumiere(f=1.0, lune=(-420, -700, 420), contre=.9): S.lampe("SUN", lune, (0, 0, 0), 10 * f, (.66, .80, 1), .02); S.lampe("SUN", (380, 600, 300), (0, 0, 0), contre * f, (.42, .56, .98), .2)


lerp = lambda a, b, u: a + (b - a) * u
ad = lambda u: min(1, max(0, u)) ** 2 * (3 - 2 * min(1, max(0, u)))
SEQ = {}
def seq(n, larg=648, ech=18, ciel=True):
    def d(f): SEQ[f.__name__] = (f, n, larg, ech, ciel); return f
    return d


class Vague:
    """Lame géante : crête en y = c, hauteur h, enroulement vers +y (la ville). L'écume monte le long de la paroi."""
    def __init__(s, c, h, larg=26.0, boucle=.9, t=0): s.c, s.h, s.l, s.b, s.t = c, h, larg, boucle, t
    def __call__(s, X, Y, Z):
        c = s.c + 9 * np.sin(X * .021 + s.t * .5) + 4 * np.sin(X * .057 + 1); d = Y - c; g = np.where(d > 0, np.exp(-np.abs(d / (s.l * .46)) ** 2.4), np.exp(-(d / (s.l * 2.1)) ** 2)); h = s.h * (1 + .055 * np.sin(X * .031 + 1) + .030 * np.sin(X * .083 + s.t) + .022 * np.sin(X * .23 - s.t) + .012 * np.sin(X * .61 + s.t * 2)); H = g * h; u = np.clip(H / s.h, 0, 1.25); levre = np.exp(-((u - 1) / .22) ** 2); b = s.b * s.h * .62 * u ** 3.4; pli = np.sin(X * .33 + .9 * np.sin(X * .09)) * .5 + np.sin(X * .71 + 1.3) * .3 + np.sin(X * 1.37 + s.t * 2) * .16
        av = d > 0; s.E = np.clip(levre * 1.9, 0, 1.4) + av * np.clip(.34 + .5 * pli, 0, 1) * np.clip(u * 2.2, 0, 1) * .85 + np.clip(1 - np.abs(d - s.l * .62) / 9, 0, 1) * .95; s.F = np.stack([X * .55, (H - 9 * s.t) * .075, d * .02], -1); return Z * (1 - .6 * np.clip(u, 0, 1)) + H - .30 * b * levre + pli * u * 1.1, X, Y + b + pli * u * 1.6


class Deferle:
    """L'eau entre dans la ville : nappe qui descend de la digue, front d'écume en y = f."""
    def __init__(s, f, t, haut=0.0, bas=-25.0, etroit=None): s.f, s.t, s.a, s.z, s.e = f, t, haut, bas, etroit
    def __call__(s, X, Y, Z):
        l = s.f + 9 * np.sin(X * .06 + s.t) + 4 * np.sin(X * .21 - s.t * 2) - (0 if s.e is None else np.abs(X) ** 1.35 * s.e); u = np.clip((l - Y) / 46, 0, 1); q = u * u * (3 - 2 * u); k = 1 - np.clip((l - Y) / 14, 0, 1); T = np.sin(X * .5 + s.t * 6) * np.sin(Y * .41 - s.t * 7) + .6 * np.sin(X * 1.1 - Y * .9 + s.t * 9) + .5 * np.sin(X * .23 + Y * .7); s.E = np.clip(k * (l > Y) + .45 + .3 * T, 0, 1) * (l > Y); s.F = np.stack([X * .42, (Y - s.t * 26) * .13, T * .25], -1); return np.where(l > Y, s.z + (s.a - s.z) * q + Z * .5 + T * 1.5 * (1 - .5 * q) + 5 * np.exp(-((l - Y) / 7) ** 2), s.z - 9), X, Y


def bonhomme(x, y, z, e=1.0, a=1.57):
    """Homme en cape, sculpté."""
    def f(P):
        P = P / e; d = C.union([C.cone(P, (0, 0, 1.38), (0, 0, .04), .17, .30, 1.25), C.boule(P, (0, 0, 1.43), (.17, .30, .11))], .08); d = C.union([d, C.cone(P, (0, 0, 1.5), (0, 0, 1.62), .06, .06), C.boule(P, (0, 0, 1.76), (.105, .085, .125)), C.boule(P, (-.02, 0, 1.86), (.17, .16, .022))], .03); return d * e
    V, T = C.mailler(f, (-.5 * e, -.5 * e, -.02), (.5 * e, .5 * e, 2.05 * e), .03 * e); o = S.objet("homme", V, T, S.mat("cape", Base_Color=(.16, .008, .010, 1), Roughness=.8)); o.location = (x, y, z); o.rotation_euler[2] = a; return o


@seq(42)
def survol(s, u, t):  # par-dessus la digue : la mer d'un côté, la ville en contrebas de l'autre
    mer(t, 0, houle=.7); digue(); cite(feux=9); lumiere(.62); q = ad(u); S.camera((lerp(-46, -18, q), lerp(-200, -133, q), lerp(11, 33, q)), (lerp(-4, 0, q), lerp(-96, 0, q), lerp(9, -13, q)), 25)

@seq(32)
def porte(s, u, t):  # au pied de la porte de bronze, côté ville
    mer(t, 0, houle=.7); digue(); lumiere(.28, lune=(-500, 260, 300), contre=.6); S.lampe("POINT", (-9, -88, -24), (0, 0, 0), 5200, (1, .46, .14), .5); S.lampe("POINT", (10, -90, -23), (0, 0, 0), 4200, (1, .46, .14), .5); bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -29)); bpy.context.object.data.materials.append(pierre("quai", (.10, .10, .11))); bonhomme(lerp(-3.2, -2.4, u), lerp(-80, -84, u), -29, 1.7); S.camera((lerp(-7, -5, u), lerp(-56, -62, u), -26.6), (0, -104, lerp(-14, -11, u)), 22)

@seq(38)
def breche(s, u, t):  # les battants cèdent, la mer entre
    mer(t, 0, houle=1.0); digue(porte=ad(u * 2.2)); lumiere(lune=(-300, 500, 420)); S.lampe("SUN", (0, -900, 300), (0, 0, 0), 5, (.7, .84, 1), .02); mer(t * 1.6, 0, 1, -140, 140, -110, 40, n=(300, 330), trou=Deferle(lerp(-108, 6, u ** 1.3), t * 1.4, -3, -29, .075)); S.camera((lerp(-13, -11, u), lerp(-34, -26, u), lerp(-22, -17, u)), (0, -104, -9), 24)

@seq(44)
def vague(s, u, t):  # la lame géante se dresse derrière la digue, vue des toits
    mer(t, 0, 1, -230, 230, y0=-420, n=(560, 600), trou=Vague(lerp(-196, -132, u), lerp(36, 66, ad(u)), 34, lerp(.25, 1.0, u), t)); digue(); cite(feux=7); S.lampe("SUN", (-260, -900, 520), (0, 0, 0), 12, (.70, .84, 1), .02); S.lampe("SUN", (420, 460, 420), (0, 0, 0), 4.5, (.42, .56, .98), .2); S.camera((lerp(47, 43, u), lerp(16, 8, u), lerp(-3, -8, u)), (lerp(14, 6, u), -110, lerp(10, 30, ad(u))), 23)

@seq(32)
def submerge(s, u, t):  # l'eau avale la ville, vue du ciel
    mer(t * 1.4, 0, 1, -170, 170, -100, 130, n=(420, 460), trou=Deferle(lerp(-70, 120, u ** 1.2), t * 1.3, lerp(-10, 2, u), -25)); digue(porte=1); cite(feux=8); lumiere(); S.camera((lerp(66, 54, u), lerp(70, 84, u), lerp(46, 58, u)), (0, lerp(-46, -14, u), -14), 25)

@seq(36)
def rempart(s, u, t):  # le mur d'eau derrière les cavaliers : fond de poursuite
    u = u * 35 / 36; v = Vague(-46 + 2 * math.sin(u * 6.283), 40, 26, .95, u * 6.283); mer(u * 4, 0, 1, -110, 110, y0=-190, y1=46, n=(560, 600), houle=.35, trou=v); S.lampe("SUN", (-420, -700, 620), (0, 0, 0), 9, (.70, .84, 1), .02); S.lampe("SUN", (-500, 420, 300), (0, 0, 0), 5, (.46, .62, 1), .1); S.camera((0, 36, 5.0), (0, -46, 19), 24)

@seq(36, ciel=False)
def engloutie(s, u, t):  # la ville au fond de la baie
    BR[0], BR[2], BR[3] = (.010, .085, .125), 6.0, 150.0; cite(feux=0.0); S.lampe("SUN", (60, -40, 300), (0, 0, 0), 7, (.35, .80, .95), .3); S.lampe("SUN", (-200, 100, 200), (0, 0, 0), 1.2, (.2, .55, .8), .5); S.ciel(s, (.010, .085, .125), 1.0); S.camera((lerp(-34, -20, u), lerp(-66, -52, u), lerp(-6, 3, u)), (0, -8, lerp(6, 14, u)), 26)

@seq(42)
def paris(s, u, t):  # Paris sous l'eau
    BR[0], BR[2], BR[3] = (.10, .13, .20), 60.0, 620.0; z = lerp(-9, 13, ad(u)); mer(t, z, 1, -500, 500, -160, 700, n=(420, 460), houle=.45, ecume=1.3); g = np.random.default_rng(3); P, T, W = Masse(), Masse(), Masse()
    for i in range(420):
        x, y = g.uniform(-330, 330), g.uniform(-60, 560)
        if abs(x) < 62 and y < 420 or math.hypot(x, y - 230) < 85: continue
        l, p, h, a = g.uniform(16, 30), g.uniform(12, 16), g.uniform(19, 25), g.integers(0, 2) * math.pi / 2; P.boite(x, y, -3, l, p, h, a); T.boite(x, y, h - 3, l * .94, p * .82, 5, a)
        for q in range(int(g.integers(1, 7))): v, k = g.uniform(-.42, .42), int(g.integers(1, 6)); c_, s_ = math.cos(a), math.sin(a); W.boite(x + c_ * v * l + s_ * p * .505, y + s_ * v * l - c_ * p * .505, k * 3.4, 1.1, .12, 1.9, a)
    E = Masse()
    def poutre(a, b, e): a, b = Vector(a), Vector(b); d = (b - a).normalized(); n1 = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized() * e; n2 = d.cross(n1).normalized() * e; E.ajoute([tuple(p + n1 * i + n2 * j) for p in (a, b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    larg = lambda h: 62 * math.exp(-h / 78) + 1.6; pied = lambda h: max(1.5, 13 * math.exp(-h / 95)); H = [0, 14, 28, 42, 57, 74, 92, 115, 140, 168, 198, 230, 262, 292]; cx, cy = 0, 230
    for h0, h1 in zip(H, H[1:]):
        for sx in (-1, 1):
            for sy in (-1, 1):
                q = lambda h, i, j: (cx + sx * (larg(h) - (0 if i else 2 * pied(h))), cy + sy * (larg(h) - (0 if j else 2 * pied(h))), h)
                if h0 < 115:
                    for i in (0, 1):
                        for j in (0, 1): poutre(q(h0, i, j), q(h1, i, j), .75)
                    for i, j, k, l in ((0, 0, 1, 0), (1, 0, 1, 1), (1, 1, 0, 1), (0, 1, 0, 0)): poutre(q(h0, i, j), q(h1, k, l), .32); poutre(q(h0, k, l), q(h1, i, j), .32); poutre(q(h1, i, j), q(h1, k, l), .32)
                else: poutre(q(h0, 1, 1), q(h1, 1, 1), .8)
        if h0 >= 115:
            for k in range(4): a, b = [(-1, -1), (1, -1), (1, 1), (-1, 1)][k], [(-1, -1), (1, -1), (1, 1), (-1, 1)][(k + 1) % 4]; w0, w1 = larg(h0), larg(h1); poutre((cx + a[0] * w0, cy + a[1] * w0, h0), (cx + b[0] * w1, cy + b[1] * w1, h1), .35); poutre((cx + b[0] * w0, cy + b[1] * w0, h0), (cx + a[0] * w1, cy + a[1] * w1, h1), .35)
    for h, e in ((57, 5), (115, 4), (276, 3)): E.boite(cx, cy, h, 2 * larg(h) + 3, 2 * larg(h) + 3, e)
    E.tour(cx, cy, 292, 2.4, 14, 10); E.tour(cx, cy, 306, .7, 18, 6, .2); P.objet("immeubles", pierre("calcaire", (.34, .32, .30), .4, (3.2, 3.4))); T.objet("zinc", pierre("zinc", (.08, .09, .12), .3)); W.objet("vitres", lueur(f=5)); E.objet("tour", pierre("fer", (.13, .10, .09), .4)); S.lampe("SUN", (-500, 200, 380), (0, 200, 0), 8, (.70, .82, 1), .02); S.lampe("SUN", (400, -500, 260), (0, 200, 0), 1.6, (.42, .56, .98), .2); S.camera((lerp(-24, -10, u), lerp(-98, -84, u), lerp(17, 24, u)), (0, 230, lerp(104, 112, u)), 25)


def une(nom, i, sortie, larg=None, ech=None):
    f, n, L, E, cl = SEQ[nom]; s = S.raz(); S.ciel(s, (.035, .062, .125), 1.0); s.render.film_transparent = cl; f(s, i / max(1, n - 1), 3 + i / 12); S.regler(s, sortie, larg or L, ech or E); s.cycles.max_bounces = 3; s.render.image_settings.color_mode = 'RGBA'; s.cycles.adaptive_threshold = .05; bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    nom, dossier, idx = sys.argv[1:4]; os.makedirs(dossier, exist_ok=True); L = int(sys.argv[4]) if len(sys.argv) > 4 else None; E = int(sys.argv[5]) if len(sys.argv) > 5 else None
    for i in (int(k) for k in idx.split(",")):
        p = f"{dossier}/{nom}_{i:03d}.png"
        if os.path.exists(p): continue
        a = time.time(); une(nom, i, p, L, E); print("SEQ", nom, i, round(time.time() - a, 1), "s", flush=True)
