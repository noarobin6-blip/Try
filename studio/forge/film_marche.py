"""« La douzième marche » : marionnettes en décors miniatures, 12 images par seconde.
python film_marche.py vue <plan> <u> <sortie.png> [largeur] | film_marche.py rendu <numéro de plan> <dossier> [largeur] | liste"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector, Matrix
import scene as S, marionnettes as N
from marionnettes import boite, sphere, cyl, tore, pivot, feutre, bois, simple, lumineux, Tube, lerp
ICI = os.path.dirname(os.path.abspath(__file__)); IPS = 12
ad = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1, max(0, u))); seg = lambda u, a, b: ad((u - a) / (b - a)); rebond = lambda u: 1 - math.exp(-6 * max(0, u)) * math.cos(9 * max(0, u))
CHAUD, FROID, MATIN = (1, .56, .22), (.34, .52, 1), (1, .80, .58)


class Cam:
    def __init__(s, pos, cible, foc=45, ouv=2.8): s.o = S.camera(pos, cible, foc, ouv); s.o.data.sensor_height = 36
    def va(s, pos, cible, roulis=0.0, net=None): s.o.location = pos; q = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y"); s.o.rotation_euler = q.to_euler(); s.o.rotation_euler.rotate_axis("Z", roulis); s.o.data.dof.focus_distance = (Vector(net or cible) - Vector(pos)).length
def aire(pos, cible, w, c, t=.5): return S.lampe("AREA", pos, cible, w, c, t)
def point(pos, w, c, t=.05): return S.lampe("POINT", pos, (0, 0, 0), w, c, t)
def papier(nom, c, c2, larg=.09):
    if nom in N.MAT: return N.MAT[nom]
    m = feutre(nom, c, .9, .25, 30); t, n, L, b = N._noeuds(m); geo = n.new("ShaderNodeNewGeometry"); x = n.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], x.inputs[0]); a = n.new("ShaderNodeMath"); a.operation = "ADD"; L.new(x.outputs[0], a.inputs[0]); L.new(x.outputs[1], a.inputs[1]); q = n.new("ShaderNodeMath"); q.operation = "PINGPONG"; q.inputs[1].default_value = larg; L.new(a.outputs[0], q.inputs[0]); k = n.new("ShaderNodeMath"); k.operation = "GREATER_THAN"; k.inputs[1].default_value = larg * .72; L.new(q.outputs[0], k.inputs[0]); mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(k.outputs[0], mx.inputs[0]); src = b.inputs["Base Color"].links[0].from_socket; L.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*c2, 1); L.new(mx.outputs[2], b.inputs["Base Color"]); return m
def flaque(x, y, z, r=.10, e=1.0, parent=None, graine=1):
    g = np.random.default_rng(graine); f = g.uniform(0, 6.28, 4); n = 40; V = [(0, 0, .004)] + [(k * r * (1 + .16 * math.sin(3 * a + f[0]) + .10 * math.sin(5 * a + f[1])) * math.cos(a), k * r * (1 + .16 * math.sin(3 * a + f[0]) + .10 * math.sin(5 * a + f[1])) * math.sin(a), h) for k, h in ((.8, .004), (1, 0)) for a in np.linspace(0, 6.283, n, endpoint=False)]; F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)]
    M = bpy.data.meshes.new("flaque"); M.from_pydata(V, [], F); [setattr(p, "use_smooth", True) for p in M.polygons]; o = bpy.data.objects.new("flaque", M); M.materials.append(simple("mouille", (.012, .028, .040), Roughness=.03, IOR=1.33, Coat_Weight=1.0)); bpy.context.collection.objects.link(o); o.location = (x, y, z); o.scale = (e, e, 1); o.parent = parent; return o
def empreinte(x, y, z, k, parent=None):
    R = pivot("pied", (x, y, z), parent); flaque(-.035, 0, 0, .036, parent=R, graine=3); flaque(.045, 0, 0, .044, parent=R, graine=5)
    for i in range(5): flaque(.098 - .006 * abs(i - 1.2), k * (.036 - i * .018), 0, .0135 - .0012 * i, parent=R, graine=7 + i)
    return R
def gouttes(n, r=.012, m=None): m = m or N.eau_(); return [sphere(r * (.5 + 1.0 * ((i * 37 % 11) / 11)), m, (0, 0, -9), n=14) for i in range(n)]
def gicle(G, u, c, force=.35, haut=.4, graine=2):
    r = np.random.default_rng(graine)
    for o in G: a, v, h = r.uniform(0, 6.283), r.uniform(.2, 1) * force, r.uniform(.4, 1) * haut; t = u; o.location = (c[0] + math.cos(a) * v * t, c[1] + math.sin(a) * v * t, c[2] + 4 * h * t * (1 - t)) if 0 < t < 1 else (0, 0, -9)

# ------------------------------------------------------------------ lieux
def escalier(jour=False, porte=True, traces=9, lum=1.0, fond=True):
    """Marche i : dessus à z = .19 i ; la douzième est le palier, avec la porte de la chambre."""
    b = bois("marche", (.17, .080, .036), (14, 1.2, 14), .42); q = bois("plinthe", (.085, .042, .022), (1.4, 14, 14), .5); mur = papier("mur_e", (.075, .115, .120) if not jour else (.20, .26, .25), (.050, .080, .085) if not jour else (.15, .20, .19))
    for i in range(1, 12): x = .26 * i; boite((x + .13, 0, .19 * i - .02), (.30, 1.10, .04), b); boite((x, 0, .19 * i - .115), (.025, 1.10, .16), q)
    boite((3.75, 0, 2.26), (1.30, 1.10, .04), b); boite((3.12, 0, 2.165), (.025, 1.10, .16), q); boite((-.6, 0, -.02), (1.7, 1.6, .04), b)
    for y in (-.60, .60): boite((1.6, y, 2.2), (6.2, .06, 5.2), mur, bis=0)
    fond and boite((4.42, 0, 3.4), (.06, 1.3, 2.4), mur, bis=0); boite((1.6, 0, 4.7), (6.2, 1.3, .06), mur, bis=0); rampe = Tube("rampe", .026, q, 3, None, 1); rampe.trace([(-.1, .52, .62), (1.5, .52, 1.79), (3.1, .52, 2.96)])
    for i in range(0, 12, 2): cyl(.014, .56, q, (.26 * i + .16, .52, .19 * i + .28 + .1))
    if porte: porte_(4.36, 0, 2.28, 0)
    if traces:
        for i in range(1, traces + 1): empreinte(.26 * i + .13, .13 * (-1) ** i, .19 * i + .001, -(-1) ** i); flaque(.26 * i + .16, .13 * (-1) ** i + .10, .19 * i + .001, .03 + .012 * (i % 3), graine=i)
    if jour: aire((.2, -.2, 4.3), (2.2, 0, 1.3), 90, MATIN, .5); aire((4.0, 0, 4.2), (3.2, 0, 2.3), 26, (1, .9, .75), .5)
    else: point((4.24, 0, 2.34), 5.0 * lum, CHAUD, .03); point((3.95, .1, 2.75), 5.5 * lum, CHAUD, .10); aire((-.9, -.1, 2.9), (1.6, 0, .6), 42, FROID, .9)
    boite((-1.45, 0, 2), (.06, 1.3, 5), mur, bis=0); boite((-1.40, 0, 2.95), (.02, .50, .80), lumineux('vitre', (.30, .48, 1) if not jour else (1, .85, .6), 3.2), bis=0); [boite((-1.38, y, z), d, q) for y, z, d in ((0, 2.95, (.03, .03, .8)), (0, 2.95, (.03, .5, .03)), (.27, 2.95, (.05, .05, .9)), (-.27, 2.95, (.05, .05, .9)), (0, 3.37, (.05, .6, .05)), (0, 2.53, (.08, .6, .05)))]
def porte_(x, y, z, sens, ouvre=0.0):
    """Porte de planches ; charnière côté y = -.36 ; renvoie (pivot, poignée)."""
    q = bois("chambranle", (.075, .036, .018), (14, 14, 1.4), .5); b = bois("porte", (.19, .090, .040), (14, 14, 1.3), .5); f = simple("laiton", (.55, .36, .12), Metallic=1.0, Roughness=.28)
    for k in (-1, 1): boite((x, y + k * .43, z + .74), (.11, .09, 1.52), q)
    boite((x, y, z + 1.52), (.11, .95, .10), q); D = pivot("gond", (x, y - .38, z + .02))
    for i in range(5): boite((0, .076 + i * .152, .72), (.045, .146, 1.44), b, 0, .008, D)
    for h in (.28, 1.16): boite((.0, .38, h), (.062, .70, .085), q, 0, .008, D)
    H = pivot("bec", (0, .66, .70), D)
    for k in (-1, 1): cyl(.032, .012, f, (k * .030, 0, 0), (0, math.pi / 2, 0), H); Tube("bec", .012, f, 8, H, .8).trace([(k * (.03 + .045 * min(1, v * 2.5)), -.12 * max(0, v - .3), -.012 * math.sin(v * 3)) for v in np.linspace(0, 1, 8)])
    boite((-.028, .66, .61), (.010, .05, .12), f, 0, .003, D); boite((.028, .66, .61), (.010, .05, .12), f, 0, .003, D); D.rotation_euler[2] = -ouvre; return D, H
def chambre(ouvre=0.0, lampe_=1.0, lune_=1.0, craies=9, dehors=1.0, cote_=True):
    """Porte dans le mur x = 0, la chambre s'étend vers +x. Fenêtre ronde côté y = 1.5."""
    sol = bois("parquet", (.135, .066, .032), (1.1, 13, 13), .45); mur = papier("mur_c", (.060, .120, .150), (.042, .088, .115), .12); q = bois("poutre", (.085, .042, .022), (1.4, 14, 14), .55); boite((1.6, 0, -.03), (3.6, 3.2, .06), sol, bis=0)
    for i in range(12): boite((1.6, -1.5 + i * .27, .0005), (3.6, .006, .002), simple("joint", (.01, .006, .004)), bis=0)
    boite((0, -1.02, 1.3), (.08, 1.10, 2.7), mur, bis=0); boite((0, 1.02, 1.3), (.08, 1.10, 2.7), mur, bis=0); boite((0, 0, 2.2), (.08, 1.0, 1.26), mur, bis=0); cote_ and boite((1.6, -1.55, 1.3), (3.6, .08, 2.7), mur, bis=0); LX, LY = (1.05, -1.15) if cote_ else (2.35, 1.05); boite((3.3, 0, 1.3), (.08, 3.2, 2.7), mur, bis=0); boite((1.6, 1.55, 1.3), (3.6, .08, 2.7), mur, bis=0)
    for x in (.5, 1.5, 2.5): boite((x, 0, 2.52), (.13, 3.2, .14), q)
    boite((1.6, 0, 2.62), (3.6, 3.2, .05), q, bis=0); [boite((.05, k * 1.02, .06), (.03, 1.1, .12), q) for k in (-1, 1)]; D, H = porte_(0, 0, 0, 0, ouvre); boite((-1.2, 0, 1.3), (.06, 3, 3), simple("nuit", (.006, .010, .020), Roughness=.9), bis=0); boite((-.6, 0, -.03), (1.2, 1.4, .06), sol, bis=0)
    craie = simple("craie", (.80, .78, .70), Roughness=.95); T = []
    for i in range(12): k = i // 5; j = i % 5; T.append(boite((.046, .70 + k * .26 + j * .042, .74), (.004, .010, .13), craie, bis=0)) if j < 4 else T.append(boite((.046, .70 + k * .26 + .062, .74), (.004, .012, .20), craie, bis=0))
    for i, o in enumerate(T):
        o.rotation_euler[0] = .06 * math.sin(i * 5) if i % 5 < 4 else 1.0; o.hide_render = i >= craies
    L = [aire((2.0, 1.2, 2.3), (.6, -.3, .3), 34 * lune_, FROID, .30), aire((-.95, 0, 1.6), (.5, 0, .2), 60 * dehors, (.40, .66, 1), .30)]; lamp = pivot("lampe", (LX, LY, .52)); boite((0, 0, -.27), (.34, .34, .50), q, 0, .012, lamp); cyl(.055, .06, simple("laiton", (.55, .36, .12), Metallic=1.0, Roughness=.28), (0, 0, .02), parent=lamp, r2=.035); sphere(.026, lumineux("flamme", (1, .52, .16), 55 * lampe_), (0, 0, .10), (1, 1, 1.9), lamp, 16); point((LX, LY, .70), 24 * lampe_, CHAUD, .05); return D, H, T, L
def lit(x=2.1, y=-.55):
    q = bois("lit", (.13, .062, .030), (14, 14, 1.4), .5); boite((x + .62, y, .52), (.06, .92, .95), q, 0, .02); boite((x - .85, y, .34), (.05, .92, .52), q, 0, .02); boite((x - .1, y, .20), (1.45, .88, .12), q); m = feutre("matelas", (.62, .58, .50), .95, .4, 30); boite((x - .1, y, .33), (1.42, .84, .17), m, 0, .06); o = sphere(.3, m, (x + .42, y, .52), (.45, 1.05, .52)); o.rotation_euler[1] = -.7
    c = feutre("couverture", (.24, .055, .050), .98, .8, 26); t, n, L, b = N._noeuds(c); v = n.new("ShaderNodeTexVoronoi"); v.distance = "CHEBYCHEV"; v.inputs["Scale"].default_value = 5.5; v.inputs["Randomness"].default_value = .12; ge = n.new("ShaderNodeNewGeometry"); L.new(ge.outputs["Position"], v.inputs["Vector"]); r = n.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"; E = r.color_ramp.elements; E[0].color = (.26, .050, .045, 1); E[1].position = .3; E[1].color = (.060, .120, .160, 1); [setattr(E.new(p), "color", k) for p, k in ((.5, (.50, .30, .08, 1)), (.7, (.10, .17, .10, 1)), (.85, (.45, .38, .28, 1)))]; se = n.new("ShaderNodeSeparateColor"); L.new(v.outputs["Color"], se.inputs[0]); L.new(se.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs["Base Color"])
    def f(P): import chair as C; h = .025 * np.sin(P[:, 0] * 9 + P[:, 1] * 6) + .02 * np.sin(P[:, 1] * 13 - P[:, 0] * 4); return C.union([C.boule(P, (-.25, 0, .42), (.72, .52, .16)), C.boule(P, (.12, 0, .54), (.24, .30, .20)), C.cone(P, (-.1, .12, .55), (-.65, .14, .48), .11, .08), C.cone(P, (-.1, -.12, .55), (-.65, -.14, .48), .11, .08)], .10) + h * .5
    o = N.sculpte("couverture", f, (-1.05, -.62, .15), (.45, .62, .85), .016, c); o.location = (x, y, 0); return o
def chaise(x, y, a=0.0):
    q = bois("chaise", (.20, .105, .045), (14, 14, 1.4), .5); R = pivot("chaise", (x, y, 0)); R.rotation_euler[2] = a; boite((0, 0, .40), (.36, .36, .035), q, 0, .01, R)
    for i in (-1, 1):
        for j in (-1, 1): cyl(.018, .40, q, (i * .15, j * .15, .20), parent=R)
        cyl(.018, .52, q, (.16, i * .15, .66), parent=R)
    for h in (.62, .74, .86): boite((.16, 0, h), (.018, .30, .05), q, 0, .008, R)
    return R
def gateau(R, bougies=True, part=False):
    p = feutre("genoise", (.48, .25, .08), .95, .9, 60); c = feutre("creme", (.80, .70, .60), .45, .25, 14, brillant=.4); f = simple("fraise", (.48, .015, .015), Roughness=.2, Coat_Weight=.6)
    if not part:
        cyl(.20, .07, p, (0, 0, .045), parent=R); cyl(.205, .03, c, (0, 0, .092), parent=R, bis=.012); cyl(.20, .06, p, (0, 0, .135), parent=R); cyl(.208, .045, c, (0, 0, .182), parent=R, bis=.016)
        for i in range(8): sphere(.028, f, (.155 * math.cos(i * .785), .155 * math.sin(i * .785), .215), (1, 1, 1.15), R, 16)
        B = [cyl(.008, .10, simple("bougie", (.30, .55, .68), Roughness=.4), (.08 * math.cos(i * .785 + .4), .08 * math.sin(i * .785 + .4), .25), parent=R) for i in range(8)]; [sphere(.011, lumineux("feu_b", (1, .55, .18), 60), (.08 * math.cos(i * .785 + .4), .08 * math.sin(i * .785 + .4), .318), (1, 1, 1.9), R, 12) for i in range(8)]
cote = lambda t: math.sin(t * 2.1) * .5 + math.sin(t * 3.7) * .5

# ------------------------------------------------------------------ plans : fabrique(d) -> maj(u, t, voix)
P = {}
def plan(f): P[f.__name__] = f; return f
@plan
def pas(d):
    escalier(traces=8, lum=2.2); aire((2.2, .45, 3.5), (2.6, 0, 1.8), 20, (.55, .70, 1), .4); A = empreinte(.26 * 9 + .13, -.10, 1.711, 1); B = empreinte(.26 * 10 + .13, .13, 1.901, -1); G, H = gouttes(16), gouttes(16); k = Cam((1.2, -.40, 1.72), (2.6, 0, 1.75), 32, 2.2); fl = [flaque(.26 * i + .14, .2 * (-1) ** i, .19 * i + .002, .055, graine=i + 20) for i in (9, 10)]
    def maj(u, t, v):
        a, b = u > .16, u > .62; A.scale = (1, 1, 1) if a else (0, 0, 0); B.scale = (1, 1, 1) if b else (0, 0, 0); fl[0].scale = (min(1, max(0, (u - .16) * 5)),) * 2 + (1,); fl[1].scale = (min(1, max(0, (u - .62) * 5)),) * 2 + (1,); gicle(G, (u - .16) * d / .55, (.26 * 9 + .15, -.10, 1.72), .30, .16); gicle(H, (u - .62) * d / .55, (.26 * 10 + .15, .13, 1.91), .30, .16, 5); s = .012 * (math.exp(-max(0, u - .16) * 14) * a + math.exp(-max(0, u - .62) * 14) * b); k.va((lerp(1.10, 1.42, u), -.30, lerp(2.38, 2.52, u) + s), (2.65, .02, lerp(1.80, 1.96, u) + s), 0, (2.55, 0, 1.8))
    return maj
def au_lit(d, z=.40):
    D, H, T, L = chambre(); lit(); g = N.Garcon(2.26, -.55, z, math.pi); return D, T, L, g
@plan
def yeux(d):
    D, T, L, g = au_lit(d); k = Cam((1.2, -.5, 1.0), (2.2, -.55, 1.05), 50, 2.0)
    def maj(u, t, v): q = seg(u, .45, .60); g.pose((.17, .11, .27), (.17, -.11, .27), penche=.05, tete=(.06, .16 * (q - .5), .03)); g.V.regle((lerp(-.45, .40, q), lerp(-.1, .05, q)), 0 if .30 < u < .36 else 1, 0, 1, 1, -.6, .10, .035); k.va((lerp(.42, .72, u), -.47, 1.30), (2.24, -.55, 1.19))
    return maj
@plan
def cage(d):
    escalier(traces=9, lum=2.4); aire((1.5, .4, 4.5), (1.6, 0, 1), 55, (.45, .62, 1), .5); k = Cam((-.9, 0, 1.7), (2.6, 0, 1.8), 34, 5.6)
    def maj(u, t, v): k.va((lerp(-.95, -.25, ad(u)), .06, lerp(1.75, 2.25, ad(u))), (2.6, 0, lerp(1.75, 1.95, u)), .04 * math.sin(u * 2), (2.2, 0, 1.7))
    return maj
@plan
def craie(d):
    D, H, T, L = chambre(craies=8); g = N.Garcon(.44, 1.27, 0, 3.0); b = cyl(.010, .06, simple("craie", (.80, .78, .70), Roughness=.95), (0, 0, 0)); k = Cam((1.3, .2, 1.0), (.1, .9, .85), 45, 2.8); aire((1.5, .1, 1.6), (.1, .9, .8), 16, CHAUD, .3)
    def maj(u, t, v): q = seg(u, .12, .52); T[8].hide_render = u < .30; a = lerp(.52, .40, q) if u < .55 else .12; g.pose((.345 if u < .55 else .16, .17, a), (.12, -.16, .02), .06, (.05, .1 if u < .6 else -.75 * seg(u, .62, .75), .04)); g.V.regle((-.3 if u > .6 else 0, .1), 1, 0, .9, .6, -.5); bpy.context.view_layer.update(); m = g.mains[1].matrix_world.translation; b.location = (m.x - .055, m.y, m.z + .025); k.va((lerp(1.95, 1.75, u), lerp(.30, .40, u), 1.0), (.22, 1.09, .80))
    return maj
@plan
def maison(d):
    pierre = feutre("pierre", (.13, .13, .15), .95, 1.0, 9); ch = feutre("chaume", (.115, .080, .050), .98, 1.0, 20); neige = feutre("neige", (.42, .50, .66), .8, .5, 4); H = pivot("maison", (0, 0, 0)); a = [boite((0, 0, .7), (1.5, 1.1, 1.5), pierre, 0, .05, H)]; import chair as C
    N.sculpte("toit", lambda Q: np.maximum(np.maximum(np.abs(Q[:, 1]) * .86 + (Q[:, 2] - 2.35) * .62, np.abs(Q[:, 0]) - .92), 1.36 - Q[:, 2]) + .018 * np.sin(Q[:, 0] * 21 + Q[:, 2] * 5) + .02 * np.sin(Q[:, 2] * 16), (-1.1, -1.0, 1.25), (1.1, 1.0, 2.5), .024, ch, H); boite((.5, .1, 2.35), (.26, .26, .75), pierre, 0, .03, H); f = lumineux("fenetre", (1, .55, .20), 9); cyl(.15, .02, f, (0, -.575, 1.06), (math.pi / 2, 0, 0), H, n=24); cr = bois("croisee", (.05, .026, .015)); boite((0, -.595, 1.06), (.30, .02, .02), cr, parent=H); boite((0, -.595, 1.06), (.02, .02, .30), cr, parent=H); tore(.155, .024, cr, (0, -.585, 1.06), (math.pi / 2, 0, 0), H); boite((-.42, -.56, .36), (.34, .05, .72), cr, parent=H); H.rotation_euler = (0, .035, .30)
    r = np.random.default_rng(4); N.sculpte("colline", lambda Q: Q[:, 2] - .10 * np.sin(Q[:, 0] * .9 + 1) - .08 * np.sin(Q[:, 1] * 1.3) + .02 * np.sin(Q[:, 0] * 5 + Q[:, 1] * 4), (-6, -4, -.5), (6, 6, .45), .06, neige)
    for i in range(7): x, y = [(-1.7, .6), (1.75, .9), (-2.6, 1.8), (2.8, 2.2), (-1.2, 2.4), (1.0, 2.9), (3.6, .8)][i]; t = Tube("tronc", .07, cr, 8, None, .3); t.trace([(x + .08 * math.sin(v * 5 + i), y, 2.3 * v) for v in np.linspace(0, 1, 8)]); [Tube("branche", .025, cr, 6, None, .2).trace([(x + s * v * .55, y + .1 * math.sin(i + j), .8 + .3 * j + .45 * v - .15 * v * v) for v in np.linspace(0, 1, 6)]) for j, s in enumerate((1, -1, 1, -1))]
    S.lune((-1.5, 9, 5.2), 1.35, 2.6); aire((-3, 5, 5), (0, 0, 1), 420, (.55, .70, 1), 1.0); aire((3, -4, 3), (0, 0, .8), 60, (.30, .42, .9), 2); point((0, -.95, 1.05), 10, CHAUD, .08); F = gouttes(70, .016, simple("flocon", (.8, .85, 1), Roughness=.8)); k = Cam((0, -5, 1), (0, 0, 1.4), 40, 5.6); q = np.random.default_rng(6); pos = q.uniform((-2.2, -4, 0), (2.2, 2, 4), (70, 3))
    def maj(u, t, v):
        for o, p in zip(F, pos): o.location = (p[0] + .08 * math.sin(t * 2 + p[1] * 9), p[1], (p[2] - t * .45) % 4)
        k.va((lerp(.5, .15, u), lerp(-6.0, -4.6, ad(u)), lerp(.75, 1.0, u)), (-.05, 0, lerp(1.75, 1.62, u)), 0, (0, -.5, 1))
    return maj
@plan
def lampe(d):
    escalier(porte=False, traces=9, lum=.05, fond=False); [boite((4.42, q * .53, 3.3), (.06, .2, 2.2), papier('mur_e', (.075, .115, .120), (.050, .080, .085)), bis=0) for q in (-1, 1)]; boite((4.42, 0, 4.35), (.06, 1.3, 1.0), papier('mur_e', (0, 0, 0), (0, 0, 0)), bis=0); aire((2.6, .2, 4.3), (4.2, 0, 2.6), 22, FROID, .5); D, H = porte_(4.36, 0, 2.28, 0, .0); g = N.Garcon(4.55, .16, 2.28, math.pi); boite((5.1, 0, 3.0), (.05, 1.6, 1.8), simple("fond_c", (.05, .10, .12), Roughness=.9), bis=0); boite((4.8, 0, 2.26), (.9, 1.2, .04), bois("marche"), bis=0); l = pivot("l", (0, 0, 0)); cyl(.05, .05, simple("laiton", (.55, .36, .12), Metallic=1.0, Roughness=.28), (0, 0, 0), parent=l); sphere(.024, lumineux("flamme", (1, .52, .16), 60), (0, 0, .07), (1, 1, 1.9), l, 16); p = point((0, 0, .1), 16, CHAUD, .04); k = Cam((2.6, -.2, 2.4), (4.4, .1, 2.9), 42, 2.5); aire((4.9, 0, 3.6), (4.2, .1, 2.6), 5, CHAUD, .3)
    def maj(u, t, v): q = seg(u, .05, .45); D.rotation_euler[2] = -1.05 * q; x = lerp(4.72, 4.36, q); g.R.location.x = x; g.pose((.20, .14, .10), (.27, -.15, .24), .12 * q, (.18 * seg(u, .5, .7), .06, .10 * q)); g.V.regle((.1, -.25 * q), 1, 0, 1, .8, -.5, .12, .035); bpy.context.view_layer.update(); m = g.mains[0].matrix_world.translation; l.location = (m.x - .03, m.y, m.z + .05); p.location = (m.x - .12, m.y - .02, m.z + .16); p.data.energy = 16 * (1 + .12 * cote(t * 6)); k.o.data.lens = 38; k.va((lerp(1.95, 2.40, u), -.25, lerp(2.95, 3.0, u)), (4.4, .02, 2.98), 0, (4.3, .15, 3.1))
    return maj
@plan
def flaques(d):
    escalier(traces=9, lum=.6); F = flaque(2.47, .05, 1.713, .17, graine=9); G = gouttes(8, .010); k = Cam((1.5, -.3, 1.9), (2.5, 0, 1.75), 60, 2.0); p = point((3.05, -.1, 2.45), 14, CHAUD, .08); aire((2.3, .45, 3.0), (2.5, 0, 1.7), 14, (.55, .70, 1), .4)
    def maj(u, t, v): F.scale = (lerp(.85, 1.1, u), lerp(.85, 1.1, u), 1); c = (t * 1.6) % 1; G[0].location = (2.50, .10, 2.15 - .43 * c * c * 1.0); gicle(G[1:], (c * 1.0) if t > .3 else 0, (2.5, .10, 1.72), .10, .06, 4); k.va((lerp(1.55, 1.75, u), lerp(-.42, -.30, u), 2.42), (2.52, .04, 1.72))
    return maj
@plan
def doigt(d):
    escalier(traces=8, lum=.5, porte=False); F = flaque(2.47, -.02, 1.713, .15, graine=9); g = N.Garcon(2.80, .02, 1.90, math.pi); p = point((2.75, -.38, 2.35), 9, CHAUD, .05); k = Cam((1.4, -.3, 2.2), (2.6, 0, 2.1), 42, 2.4); aire((1.2, .4, 3.2), (2.6, 0, 2.0), 9, FROID, .3)
    def maj(u, t, v): q = seg(u, .10, .55); g.B.location.z = lerp(.27, .20, q); g.pose((.14, .19, -.02), (lerp(.22, .33, q), -.07, lerp(.12, -.26, q)), lerp(.25, .52, q), (.10, 0, 0)); g.V.regle((0, -.42), 1, 0, .4, .3, -.1, .10, .03); k.o.data.lens = 38; k.va((lerp(1.0, 1.2, u), -.36, 2.62), (2.68, .0, lerp(2.42, 2.26, q)))
    return maj
@plan
def gout(d):
    escalier(traces=8, lum=.5, porte=False); g = N.Garcon(2.80, .02, 1.90, math.pi); point((2.30, -.45, 2.70), 9, CHAUD, .08); aire((1.4, .5, 3.4), (2.8, 0, 2.6), 14, FROID, .3); k = Cam((1.75, 0, 2.75), (2.75, 0, 2.74), 52, 2.0)
    def maj(u, t, v):
        a = seg(u, .02, .12); q = seg(u, .15, .28); r = seg(u, .55, .66); g.pose((.13, .18, -.02), (lerp(.22, .235, a), lerp(-.10, -.02, a) - .10 * q, lerp(.20, .335, a) - .28 * q), .03, (-.05 + .10 * q - .1 * r, .14 * math.sin(t * 16) * (q - r) * .6 - .0 * r, 0))
        if u < .15: g.V.regle((0, 0), 1, 0, .3, .5, 0, .0)
        elif u < .55: g.V.regle((0, 0), .12, .55, -.9, -.6, -1, .0, .05)
        else: g.V.regle((0, 0), .10 if .74 < u < .79 else 1, 0, .8, 1, .1, .0, .045)
        k.va((lerp(1.12, 1.35, u), -.06, 2.80), (2.76, .0, 2.71))
    return maj
@plan
def pousse(d):
    D, H, T, L = chambre(craies=10); c = chaise(.4, 0, math.pi); g = N.Garcon(.95, .0, 0, math.pi); k = Cam((1.9, 1.2, .9), (.4, 0, .6), 34, 3.2)
    def maj(u, t, v): q = min(1, seg(u, 0, .75) + .012 * math.sin(t * 22)); x = lerp(.95, .30, q); c.location.x = x; c.rotation_euler[2] = math.pi + .03 * math.sin(t * 19) * (u < .75); g.R.location = (x + .40, 0, abs(math.sin(t * 9)) * .02 * (u < .75)); g.pose((.24, .13, .30), (.24, -.13, .30), .42 if u < .75 else .10, (-.1, .0, .05 * math.sin(t * 9))); g.V.regle((0, .1), .75, .2, -.5, 0, -.6, .15 if u < .75 else 0, .04); k.va((lerp(1.75, 1.60, u), 1.12, .92), (.45, .0, .58))
    return maj
@plan
def garde(d):
    D, H, T, L = chambre(craies=10); chaise(.30, 0, math.pi); c = N.Chat(.92, 0, .0, 0); g = N.Garcon(1.02, -.44, 0, 1.75); aire((2.0, .5, 1.2), (.8, 0, .3), 9, CHAUD, .4); k = Cam((2.4, 0, .45), (.8, 0, .4), 42, 2.8)
    def maj(u, t, v): q = seg(u, 0, .28); c.R.location.z = lerp(.40, 0, q); c.queue(t * 1.5); r = seg(u, .55, .62); c.T.rotation_euler = (.0, .05, lerp(.45, 0, r)); w = u < .34; g.pose((.30, .13, lerp(.27, -.10, q)) if w else (.13, .15, .0), (.30, -.13, lerp(.27, -.10, q)) if w else (.13, -.15, .0), .35 if w else 0, (.10, .0, 0)); g.V.regle((-.1, -.3), 1, 0, .5, .4, .2); k.o.data.lens = 34; k.va((lerp(2.75, 2.50, u), .16, .56), (.8, -.13, .50), 0, (.95, 0, .33))
    return maj
@plan
def fuite(d):
    D, H, T, L = chambre(craies=11); chaise(.30, 0, math.pi); c = N.Chat(.92, 0, .0, 0); aire((2.0, .5, 1.2), (.8, 0, .3), 9, CHAUD, .4); k = Cam((2.3, .16, .5), (.8, 0, .42), 42, 2.8); W = flaque(.10, 0, .003, .30, .1, graine=4)
    def maj(u, t, v): a = seg(u, .22, .30) * (u < .5); q = max(0, (u - .50) / .16); c.T.rotation_euler = (0, 0, 2.6 * a if u < .5 else 0); c.R.rotation_euler[2] = -1.3 if u > .5 else 0; c.R.location = (.92 + .3 * q, -q * 2.0, abs(math.sin(q * 9)) * .16 * (q > 0)); c.queue(t * (6 if a else 1.5)); W.scale = (lerp(.1, .55, u), lerp(.15, .9, u), 1); k.va((2.30, .16, .50), (.8, 0, .42), 0, (.7, 0, .3))
    return maj
@plan
def dessous(d):
    D, H, T, L = chambre(craies=12, lampe_=.35); L[1].data.energy = 150; L[1].location = (-.9, .1, .9); D.location.z = .06; O = [boite((-.16, y, .06), (.20, .10, .30), simple("ombre", (.002, .002, .003)), bis=.03) for y in (-.09, .11)]; W = flaque(.18, .02, .003, .34, .3, graine=8); k = Cam((1.1, .2, .12), (0, 0, .08), 50, 2.2)
    def maj(u, t, v): O[0].location.y = lerp(-.60, -.09, seg(u, .05, .30)); O[1].location.y = lerp(-.40, .11, seg(u, .35, .6)); W.scale = (lerp(.15, 1.0, ad(u)), lerp(.4, 1.25, ad(u)), 1); k.va((lerp(1.15, .92, u), .14, .13), (0, .0, .10), .03)
    return maj
@plan
def souffle(d):
    D, T, L, g = au_lit(d); k = Cam((1.3, -.4, 1.05), (2.2, -.55, 1.03), 60, 1.8); L[1].data.energy = 100
    def maj(u, t, v): b = .012 * math.sin(t * 9); g.pose((.18, .10, .24 + b), (.18, -.10, .24 + b), .04 + b, (.02, .02 * math.sin(t * 31) * .4, .02)); g.V.regle((.0, .02 + .02 * math.sin(t * 27)), 1, 0, 1, 1, -.8, .12 + .08 * math.sin(t * 9), .04); k.va((lerp(.62, .95, ad(u)), -.50, 1.28), (2.24, -.55, 1.22))
    return maj
@plan
def seuil(d):
    D, H, T, L = chambre(craies=12, lampe_=.6); D.location.z = .05; L[1].data.energy = 130; c = chaise(.30, 0, math.pi); W = flaque(.35, .0, .003, .45, .8, graine=8); k = Cam((2.4, 0, .8), (0, 0, .75), 34, 3.2)
    def maj(u, t, v): b = max(0, math.sin(t * 2.6)) ** 6; D.rotation_euler[2] = -.022 * b; c.location.x = .30 + .012 * b; W.scale = (lerp(.7, 1.35, u), lerp(.8, 1.4, u), 1); k.va((lerp(2.45, 1.75, ad(u)), .08, lerp(.62, .72, u)), (0, .02, .74), .02 * math.sin(t))
    return maj
@plan
def poignee(d):
    D, H, T, L = chambre(craies=12, lampe_=.7); aire((.7, .6, 1.1), (0, .28, .72), 3, CHAUD, .2); k = Cam((.55, .05, .85), (.03, .24, .71), 60, 2.2)
    def maj(u, t, v): q = seg(u, .22, .62); H.rotation_euler[0] = .62 * q + .02 * math.sin(t * 25) * (q < 1); D.rotation_euler[2] = -.05 * seg(u, .75, 1); k.va((lerp(.62, .52, u), .04, .86), (.03, .23, .71))
    return maj
@plan
def main(d):
    D, H, T, L = chambre(craies=12, lampe_=.6, ouvre=.05); L[1].data.energy = 170; m = N.Mamie(-.50, .30, 0, 0); k = Cam((.8, .5, 1.0), (0, .3, .85), 52, 2.2); aire((.9, .9, 1.4), (0, .35, .8), 7, (.7, .8, 1), .25); N.montre_bras(m, 1)
    def maj(u, t, v): q = seg(u, .05, .9); a = lerp(.07, .34, q); D.rotation_euler[2] = -a; e = Vector((0, .74, .86)); y, x = -.38 + .74 * math.cos(a), .74 * math.sin(a); M = m.mains[1]; M.parent = None; B = Matrix(((0, 0, 1), (-1, 0, 0), (0, -1, 0))).to_4x4(); w = max(0, u - .08); dr = .10 * (1 - seg(u, .05, .30)); M.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(-a, 4, "Z") @ Matrix.Translation((.040, .045 + dr, .92 + .006 * math.sin(t * 9))) @ B; M.scale = (1.25,) * 3; m.bras[1].o.parent = None; m.bras[1].arc((x - .55, y + .22, .74), (x + .035, y + .035 + dr, .92), (.0, .06, -.02)); k.o.data.lens = 40; k.va((lerp(1.10, .98, u), lerp(.42, .46, u), 1.04), (.10, .24, .90), 0, (.12, .26, .92))
    return maj
def pose_seau(n):
    def f(d):
        D, H, T, L = chambre(craies=12, lampe_=.8, ouvre=1.35); L[1].data.energy = 90; s, w, a = N.seau(.45, .16 if n == 1 else -.20, 0, .93); (n == 2) and N.seau(.45, .22, 0, .93); G = gouttes(18, .013); k = Cam((1.5, 0, .3), (.45, 0, .16), 45, 2.4); y = .16 if n == 1 else -.20; W = flaque(.45, y, .003, .22, .2, graine=n)
        def maj(u, t, v): q = min(1, u * d / .22); s.location.z = lerp(.40, 0, q * q); r = max(0, u * d - .22); w.rotation_euler = (.10 * math.exp(-r * 3) * math.sin(r * 16), .10 * math.exp(-r * 3) * math.cos(r * 14), 0); gicle(G, r / .6, (.45, y, .26), .42, .24, n); W.scale = (min(1, r * 2.5),) * 2 + (1,); e = .010 * math.exp(-r * 7) * (r > 0); k.o.data.lens = 40; k.o.data.lens = 40 if n == 1 else 33; k.va((1.62 if n == 1 else 1.85, .16 if n == 1 else .02, .40 + e), (.45, y if n == 1 else .01, .19 + e))
        return maj
    return f
P["seau1"], P["seau2"] = pose_seau(1), pose_seau(2)
@plan
def ombre(d):
    D, H, T, L = chambre(craies=12, lampe_=.55, ouvre=1.45); L[1].data.energy = 330; L[1].location = (-1.05, .25, 1.75); m = N.Mamie(-.35, 0, 0, 0); a = N.seau(-.2, .34, .0, .93); b = N.seau(-.2, -.34, .0, .93); W = flaque(.2, 0, .003, .55, graine=3); k = Cam((2.4, 0, .5), (0, 0, .75), 34, 3.2)
    def maj(u, t, v):
        q = seg(u, .0, .75); x = lerp(-.55, .10, q); b1 = .03 * math.sin(t * 6) * (u < .75); m.R.location = (x, b1, 0); m.R.rotation_euler[0] = b1 * 1.5; m.pose((.10, .34, -.04), (.10, -.34, -.04), .50, (.10, 0, 0)); m.V.regle((0, .1), .7, 0, .3)
        for s, y in ((a[0], .345), (b[0], -.345)): s.location = (x + .20, y + b1, .10 + .02 * abs(math.sin(t * 6)) * (u < .75)); s.rotation_euler[0] = b1
        k.va((lerp(2.45, 2.05, ad(u)), .0, lerp(.42, .55, u)), (0, 0, .72))
    return maj
@plan
def photo(d):
    D, H, T, L = chambre(lampe_=.8); q = bois("cadre", (.30, .16, .05), (9, 9, 9), .35); y = -1.50
    for a, b in (((1.3, y, 1.62), (.62, .05, .06)), ((1.3, y, .98), (.62, .05, .06)), ((1.02, y, 1.30), (.06, .05, .70)), ((1.58, y, 1.30), (.06, .05, .70))): boite(a, b, q)
    f = feutre("sepia", (.42, .32, .20), .9, .2, 20); boite((1.3, y + .0, 1.30), (.54, .02, .62), f, bis=0); m = N.Mamie(1.3, y + .02, .60, math.pi / 2); m.R.scale = (.72, .10, .72) if False else (.10, .72, .72); m.pose(penche=0, tete=(0, .12, 0)); m.V.regle((0, .05), .85, .2, .4, .3, .9); t = Tube("crepe", .022, feutre("crepe", (.006, .006, .008)), 8, None, 1); t.trace([(1.57 - .22 * v, y + .035, 1.42 + .22 * v) for v in np.linspace(0, 1, 8)]); point((1.05, -.95, 1.15), 6, CHAUD, .05); boite((1.3, -1.30, .885), (.80, .45, .03), q); k = Cam((1.3, -.2, 1.3), (1.3, -1.5, 1.3), 50, 2.8)
    def maj(u, t, v): k.o.data.lens = 46; k.va((lerp(1.12, 1.24, u), lerp(-.02, -.30, ad(u)), 1.34), (1.30, -1.5, 1.30))
    return maj
def face_mamie(d, k0, x=.35):
    D, H, T, L = chambre(craies=12, lampe_=1.0, ouvre=1.4); L[1].data.energy = 150; m = N.Mamie(x, 0, 0, 0); m.G = gouttes(3, .010); aire((1.6, -.7, 1.25), (x, 0, .95), 11, CHAUD, .35); aire((1.3, .9, 1.3), (x, 0, .9), 6, FROID, .35); return m, Cam((1.4, .1, .95), (x + .1, 0, .95), k0, 2.0)
@plan
def visage(d):
    m, k = face_mamie(d, 52)
    def maj(u, t, v): q = seg(u, .10, .45); m.pose((.12, .33, -.06), (.12, -.33, -.06), lerp(.52, .42, q), (lerp(.38, .02, q), .04, .03)); m.V.regle((0, lerp(-.3, .05, q)), 0 if .58 < u < .64 else .82, 0, .55, .3, .0); c = (t * .9) % 1; m.G[0].location = (.62, .03, .90 - .7 * c * c); k.va((lerp(2.25, 2.0, u), .06, .96), (.52, 0, .93), 0, (.66, 0, .95))
    return maj
@plan
def question(d):
    m, k = face_mamie(d, 58)
    def maj(u, t, v): m.pose((.12, .33, -.06), (.12, -.33, -.06), .42, (.02 + .03 * v, .10 * math.sin(u * 3), .14 * ad(u))); m.V.regle((0, .0), .82 if not .45 < u < .5 else 0, .1, .75, .5, .1, .75 * v, .040); k.va((lerp(2.0, 1.85, u), .05, .96), (.52, 0, .95), 0, (.66, 0, .95))
    return maj
def face_garcon(d, foc=55, z=0):
    D, H, T, L = chambre(craies=12, lampe_=1.0, ouvre=1.4); g = N.Garcon(1.85, 0, z, math.pi); aire((.75, .9, 1.4), (1.85, 0, .8), 17, FROID, .35); aire((.95, -.9, 1.1), (1.85, 0, .8), 14, CHAUD, .35); return g, Cam((.3, 0, .9), (1.25, 0, .85), foc, 2.0)
@plan
def petit(d):
    g, k = face_garcon(d)
    def maj(u, t, v): q = seg(u, .15, .35); g.pose((.13, .15, .02), (lerp(.13, .24, q), lerp(-.16, -.15, q), lerp(.02, .30, q)), 0, (.06, lerp(0, -.28, q), .06)); g.V.regle((lerp(0, .50, seg(u, .3, .45)), -.05), 0 if .52 < u < .60 else 1, .0, 1, .4, -.35, .4 * v, .032); k.va((lerp(.20, .34, u), -.05, .92), (1.80, -.0, .80))
    return maj
@plan
def seaux(d):
    D, H, T, L = chambre(craies=12, lampe_=1.0, ouvre=1.4); a = N.seau(.75, .20, 0, .96); b = N.seau(.75, -.20, 0, .96); G = gouttes(9, .010); R = [tore(.03, .003, N.eau_(), (.75, .20, .25)) for _ in range(3)]; k = Cam((.9, 0, 1.4), (.75, 0, .2), 40, 2.4); aire((.2, .2, 1.8), (.75, 0, .2), 14, FROID, .4)
    def maj(u, t, v):
        c = (t * 1.0) % 1; f = min(1, c / .45); G[0].location = (.75, .20, lerp(1.0, .245, f * f)) if c < .45 else (0, 0, -9); gicle(G[1:], (c - .45) / .4, (.75, .20, .25), .10, .10, 3)
        for i, o in enumerate(R): q = ((c - .45) / .55 - i * .18); o.scale = (max(.01, q * 4.4),) * 2 + (1,) if 0 < q < 1 else (0, 0, 0)
        k.va((lerp(1.05, .98, u), .0, lerp(1.35, 1.12, ad(u))), (.76, 0, .15), .06 * u, (.75, .1, .25))
    return maj
def duo(d):
    D, H, T, L = chambre(craies=12, lampe_=1.2, ouvre=2.95, cote_=False); m = N.Mamie(.36, 0, 0, 0); g = N.Garcon(1.24, 0, 0, math.pi); a = N.seau(.60, .42, 0, .94); b = N.seau(.60, -.42, 0, .94); aire((.8, -1.3, 1.5), (.8, 0, .7), 24, CHAUD, .5); aire((-.2, 1.2, 1.6), (.7, 0, .7), 12, FROID, .4); return m, g, a, b, Cam((.8, -2.2, .8), (.8, 0, .70), 42, 2.6)
@plan
def porte_larmes(d):
    m, g, a, b, k = duo(d)
    def maj(u, t, v): m.pose((.14, .36, -.10), (.14, -.36, -.10), .55, (-.05 + .03 * v, -.38, .0)); m.V.regle((.28, -.12), .72, .1, .8, .4, .2, .7 * v, .038); g.pose((.12, .15, .0), (.12, -.15, .0), 0, (-.12, .62, 0)); g.V.regle((-.42, .18), 1, .0, .9, .5, -.4); k.va((lerp(1.10, 1.0, u), lerp(-2.95, -2.5, ad(u)), .90), (.80, 0, .70))
    return maj
@plan
def larme(d):
    g, k = face_garcon(d, 62); T = sphere(.013, N.eau_(), (0, 0, 0), (1, 1, 1.35), g.C, 16); B = sphere(.011, N.eau_(), (.252, .098, -.046), (.6, 2.4, .7), g.C, 16)
    def maj(u, t, v): q = seg(u, .35, .95); g.pose((.12, .10, .10), (.12, -.10, .10), .0, (-.05 + .03 * math.sin(t * 17) * .5, .0, .04)); g.V.regle((0, .10), .96, .12, 1, .5, -.8, .45 * v, .035); T.location = (.262 - .012 * q, -.10 - .015 * q, lerp(-.035, -.20, q)); T.scale = (1, 1, 1.35) if u > .12 else (.5, .5, .5); k.va((lerp(.42, .60, u), -.05, .90), (1.80, .0, .85))
    return maj
@plan
def joue(d):
    m, g, a, b, k = duo(d); k.o.data.lens = 52; g.R.location.x = 1.16
    def maj(u, t, v): q = seg(u, .02, .28); m.pose((.14, .36, -.10), (lerp(.20, .39, q), lerp(-.30, -.27, q), lerp(-.05, .46, q)), .42, (-.10 + .03 * v, -.42, .10 * q)); m.V.regle((.30, -.15), .66, .30, .6, .4, 1.0, .65 * v, .042); g.pose((.12, .15, .0), (.12, -.15, .0), 0, (-.10, .66, -.14 * q)); w = seg(u, .55, .7); g.V.regle((-.42, .18), lerp(1, .95, w), .12 * w, 1, .4, lerp(-.5, .6, w)); k.va((1.06, lerp(-2.45, -2.2, u), .98), (.87, 0, .87))
    return maj
@plan
def gateau_(d):
    mur = papier("mur_f", (.50, .30, .12), (.42, .24, .09), .14); boite((0, 1.6, 1.3), (6, .08, 3), mur, bis=0); boite((0, 0, -.03), (6, 4, .06), bois("parquet_f", (.26, .13, .05), (1.1, 13, 13))); c = chaise(0, 0, -math.pi / 2 + math.pi); G = pivot("gat", (0, 0, .42)); gateau(G); cyl(.23, .012, simple("plat", (.75, .73, .68), Roughness=.15), (0, 0, .43)); m = N.Mamie(0, -.15, 0, -math.pi / 2); m.J.scale = (1, 1, .42); m.B.location.z = .185; [Tube('jambe', .045, feutre('bas', (.05, .05, .07)), 8, m.R, 1).trace([(.16 + .13 * min(1, v * 2), q * .085, .10 - .34 * max(0, v - .35)) for v in np.linspace(0, 1, 8)]) for q in (-1, 1)]; [sphere(.055, bois('sabot', (.22, .11, .04)), (.33, q * .085, -.14), (1.5, .9, .8), m.R, 20) for q in (-1, 1)]; g = N.Garcon(.72, .05, 0, -2.4); ch = cyl(.10, .24, feutre("chapeau", (.16, .30, .42), .8, .3), (0, 0, .34), parent=g.C, r2=.004); sphere(.03, feutre("pompon", (.7, .2, .15)), (0, 0, .47), parent=g.C); E = gouttes(34, .020, feutre("creme", (.80, .70, .60), .45, .25, 14, brillant=.4))
    for i in range(9): x = -1.6 + i * .4; f = boite((x, 1.50, 1.78 - .10 * math.sin(i / 8 * 3.14)), (.17, .01, .17), feutre(f"fanion{i % 3}", [(.45, .06, .05), (.06, .22, .30), (.55, .32, .05)][i % 3])); f.rotation_euler[1] = .785
    aire((-1.4, -2.0, 2.6), (0, 0, .7), 120, (1, .78, .50), .8); aire((2.0, -1.2, 1.8), (0, 0, .7), 45, (1, .62, .35), .6); k = Cam((.2, -2.9, .85), (.15, 0, .72), 40, 3.2)
    def maj(u, t, v):
        q = min(1, max(0, (u - .36) / .10)) ** 2; r = max(0, (u - .46) * d); m.R.location.y = lerp(-.30, .04, min(1, u / .34)) ; m.R.location.z = lerp(.0, .0, q) + lerp(.80, .45, q) - .03 * math.exp(-r * 5) * math.cos(r * 20); m.R.scale = (1, 1, 1 - .10 * math.exp(-r * 5) * (r > 0)); G.scale = (lerp(1, 1.75, q), lerp(1, 1.75, q), lerp(1, .30, q)); m.pose((.18, .20 + .2 * q * math.exp(-r * 2), .10 + .25 * q * math.exp(-r * 2)), (.18, -.20 - .2 * q * math.exp(-r * 2), .10 + .25 * q * math.exp(-r * 2)), .06, (0, 0, 0))
        if u < .46: m.V.regle((0, .1), .7, .3, .5, .3, 1.0)
        else: m.V.regle((.45 if u > .72 else 0, -.1), 1, 0, .6, 1.4, 0, .55, .030)
        g.pose((.12, .16, .02) if u < .5 else (.17, .10, .30), (.12, -.16, .02) if u < .5 else (.17, -.10, .30), 0, (0, .15, 0)); g.V.regle((.0, 0), 1, 0, .4 if u < .46 else .9, .5 if u < .46 else 1.2, .8 if u < .46 else 0, 0 if u < .46 else .8, .045); gicle(E, r / .75, (0, -.08, .52), .95, .55, 7); k.va((lerp(.35, .22, u), lerp(-3.2, -2.9, ad(u)), .95 + .02 * math.exp(-r * 6) * (r > 0) * math.cos(r * 40)), (.26, 0, .78))
    return maj
@plan
def rire(d):
    m, k = face_mamie(d, 50)
    def maj(u, t, v): w = abs(math.sin(t * 9.5)); m.pose((.20, .24, .06), (.20, -.24, .06), .16 + .04 * w, (-.26 + .07 * w, .08 * math.sin(t * 3), .05)); m.V.regle((0, .1), .06, .75, .5, .6, 1, .55 + .45 * w, .052); k.va((2.05, .05, 1.0), (.42, 0, 1.0), .02 * math.sin(t * 3))
    return maj
@plan
def envol(d):
    m, g, a, b, k = duo(d); r = np.random.default_rng(12); lum = lumineux("goutte_l", (.55, .85, 1), 5.5); G = [sphere(.008 + .014 * r.random() ** 2, lum if i % 3 else N.eau_(), (0, 0, -9), n=12) for i in range(150)]; q0 = r.random((150, 5)); p = point((.7, -.1, 1.5), 0, (.55, .82, 1), .3)
    def maj(u, t, v):
        w = abs(math.sin(t * 9.5)); m.pose((.24, .30, .16 + .1 * ad(u)), (.24, -.30, .16 + .1 * ad(u)), lerp(.40, .10, ad(u * 1.6)), (-.20 + .06 * w, -.35, 0)); m.V.regle((.1, .3), .30, .55, .5, .8, 1, .4 + .4 * w, .050); g.pose((.14, .24, .28), (.14, -.24, .28), -.06, (-.30, .55, .05 * math.sin(t * 6))); g.V.regle((0, .35), 1, .15, .6, 1.2, 1, .45 + .3 * w, .048)
        for s, y in ((a, .42), (b, -.42)): s[1].location.z = lerp(.236, .03, ad(u * 1.25))
        for i, o in enumerate(G): n0, n1, n2, n3, n4 = q0[i]; z = (u * d - n0 * d * .75) * (.55 + .7 * n1); y = .42 if i % 2 else -.42; e = min(1, max(0, z)); o.location = (.60 + (n2 - .5) * (.22 + 1.6 * e) + .05 * math.sin(t * 2 + i), y * (1 - .35 * e) + (n3 - .5) * (.22 + 1.5 * e), .24 + z) if z > 0 else (0, 0, -9)
        p.data.energy = 26 * ad(u); k.va((lerp(.92, .80, u), lerp(-2.6, -3.3, ad(u)), lerp(.80, .92, u)), (.78, 0, lerp(.72, .95, u)))
    return maj
@plan
def matin(d):
    escalier(jour=True, traces=0); k = Cam((-.6, 0, .9), (2.6, 0, 1.8), 26, 5.6); A = pivot("as", (3.30, .0, 2.285)); cyl(.12, .010, simple("plat", (.75, .73, .68), Roughness=.15), (0, 0, .006), parent=A); r = np.random.default_rng(2); G = [sphere(.0035, lumineux("poussiere", (1, .85, .6), 3), (0, 0, 0), n=8) for i in range(60)]; p0 = r.uniform((0, -.5, .4), (3.6, .5, 3.4), (60, 3))
    def maj(u, t, v): [setattr(o, "location", (p[0] + .05 * math.sin(t + p[1] * 9), p[1], p[2] + .04 * math.sin(t * .7 + p[0] * 5))) for o, p in zip(G, p0)]; k.va((lerp(-.75, .1, ad(u)), -.05, lerp(.95, 1.55, ad(u))), (3.2, 0, lerp(2.2, 2.5, u)))
    return maj
def part_(x, y, z, a=2.6):
    R = pivot("part", (x, y, z)); R.rotation_euler[2] = a; cyl(.145, .010, simple("plat", (.75, .73, .68), Roughness=.15), (0, 0, .006), parent=R); tore(.138, .007, simple("bord", (.10, .20, .34), Roughness=.2), (0, 0, .012), parent=R); ge = feutre("genoise", (.48, .25, .08), .95, .9, 60); cr = feutre("creme", (.80, .70, .60), .45, .25, 14, brillant=.4)
    def coin(z0, z1, e, bo): 
        def f(Q): an = np.arctan2(Q[:, 1], Q[:, 0] + .10); ra = np.hypot(Q[:, 0] + .10, Q[:, 1]); s = -.022 * np.exp(-((Q[:, 0] - .02) ** 2 + (Q[:, 1] - .015) ** 2) / .0032); return np.maximum(np.maximum((np.abs(an) - .36) * ra, ra - .215 - bo * .006 * np.sin(an * 40)), np.maximum(z0 + s * .5 - Q[:, 2], Q[:, 2] - z1 - s)) - e
        return f
    for z0, z1, m, e, bo in ((.018, .040, ge, .002, 0), (.042, .050, cr, .005, 1), (.055, .076, ge, .002, 0), (.080, .090, cr, .006, 1)): N.sculpte("couche", coin(z0, z1, e, bo), (-.12, -.10, 0), (.14, .10, .13), .0036, m, R)
    sphere(.022, simple("fraise", (.48, .015, .015), Roughness=.2, Coat_Weight=.6), (.075, -.018, .108), (1, 1.1, .8), R, 20); b = Tube("bougie", .0065, simple("bougie", (.30, .55, .68), Roughness=.4), 7, R, 1); b.trace([(.028, .012, .066), (.028, .012, .085), (.027, .013, .102), (.018, .018, .114), (.002, .026, .118), (-.014, .034, .114), (-.026, .040, .106)]); return R
@plan
def part(d):
    escalier(jour=True, traces=0); part_(3.30, 0, 2.285); k = Cam((2.3, -.2, 2.6), (3.3, 0, 2.33), 50, 2.8)
    def maj(u, t, v): k.va((lerp(1.75, 2.45, ad(u)), lerp(-.35, -.22, u), lerp(2.45, 2.62, u)), (3.30, 0, 2.33))
    return maj
@plan
def ecrasee(d):
    escalier(jour=True, traces=0); part_(3.30, 0, 2.285); k = Cam((2.9, -.2, 2.55), (3.3, 0, 2.35), 60, 3.2); aire((3.0, .3, 3.0), (3.3, 0, 2.3), 5, MATIN, .3)
    def maj(u, t, v): a = lerp(-.9, -.4, u); k.va((3.30 - .46 * math.cos(a), .46 * math.sin(a), 2.285 + lerp(.25, .30, u)), (3.30, 0, 2.350))
    return maj
@plan
def sourire(d):
    escalier(jour=True, traces=0, porte=True); g = N.Garcon(3.42, .12, 2.10, math.pi); c = N.Chat(3.45, -.28, 2.28, math.pi + .2); A = part_(3.16, .0, 2.285, 2.6); aire((1.6, -.3, 3.6), (3.3, 0, 2.6), 15, MATIN, .5); k = Cam((1.9, -.1, 2.75), (3.3, -.03, 2.62), 42, 2.8); cr = sphere(.022, feutre("creme", (.80, .70, .60), .45, .25, 14, brillant=.4), (.262, .0, -.045), (.6, 1.1, .8), g.C, 16)
    def maj(u, t, v): q = seg(u, .42, .60); g.pose((.20, .15, .04), (.20, -.15, .04), .04, (lerp(.20, -.12, q), 0, .06 * math.sin(t * 1.5))); g.V.regle((0, lerp(-.35, .08, q)), 0 if .36 < u < .44 else 1, .10, .8, .6, 1.15, large=.075); c.T.rotation_euler = (0, .15, lerp(.0, .9, seg(u, .15, .3))); c.queue(t * 1.5); k.va((lerp(1.35, 1.60, ad(u)), -.16, 2.84), (3.30, -.07, 2.70), 0, (3.2, .1, 2.8))
    return maj


# ------------------------------------------------------------------ montage : (plan, part) pour chaque réplique
FILM = [[("pas", .52), ("yeux", .48)], [("cage", .50), ("craie", .50)], [("maison", 1)], [("lampe", .52), ("flaques", .48)], [("doigt", .34), ("gout", .66)], [("pousse", .50), ("garde", .50)], [("fuite", 1)], [("dessous", .55), ("souffle", .45)], [("seuil", 1)], [("poignee", 1)], [("main", .40), ("seau1", .28), ("seau2", .32)], [("ombre", 1)], [("photo", .55), ("visage", .45)], [("question", 1)], [("petit", 1)], [("seaux", 1)], [("porte_larmes", 1)], [("larme", 1)], [("joue", 1)], [("gateau_", 1)], [("rire", .38), ("envol", .62)], [("matin", 1)], [("part", 1)], [("ecrasee", .38), ("sourire", .62)]]
def decoupe():
    T = json.load(open(os.path.join(ICI, "../pantins/temps_marche.json"))); t = T["t"] + [T["fin"]]; L = []
    for i, l in enumerate(FILM):
        a = 0 if i == 0 else t[i]; D = t[i + 1] - a
        for n, p in l: L.append((n, a, a + D * p, i)); a += D * p
    return L, T
def preparer(nom, d, larg, ech=8):
    N.MAT.clear(); s = S.raz(); S.ciel(s, (.030, .050, .11) if nom not in ("gateau_",) else (.5, .35, .2), .42); maj = P[nom](d); S.regler(s, "", larg, ech); s.cycles.max_bounces = 3; s.cycles.transmission_bounces = 3; s.cycles.adaptive_threshold = .1; s.cycles.adaptive_min_samples = 4; s.render.use_persistent_data = True; s.render.film_transparent = nom == 'maison'; s.render.image_settings.color_mode = 'RGBA' if nom == 'maison' else 'RGB'; s.render.threads_mode = "FIXED"; s.render.threads = int(os.environ.get("FILS", 4)); s.view_settings.exposure = .35; return s, maj
def main_():
    if sys.argv[1] == "liste": L, _ = decoupe(); print(json.dumps([[n, round(a, 3), round(b, 3), i] for n, a, b, i in L])); return
    if sys.argv[1] == "vue":
        for q in sys.argv[2].split(","): nom, u = q.split(":"); s, maj = preparer(nom, 3.0, int(sys.argv[4]) if len(sys.argv) > 4 else 270, 12); maj(float(u), float(u) * 3, .6); s.render.filepath = f"{sys.argv[3]}/{nom}.png"; bpy.ops.render.render(write_still=True); print("VUE", nom, flush=True)
        return
    L, T = decoupe(); j = int(sys.argv[2]); n, a, b, r = L[j]; larg = int(sys.argv[4]) if len(sys.argv) > 4 else 648; s, maj = preparer(n, b - a, larg); os.makedirs(sys.argv[3], exist_ok=True); i0, i1 = math.ceil(a * IPS - 1e-6), math.ceil(b * IPS - 1e-6)
    for i in range(i0, i1):
        p = f"{sys.argv[3]}/f_{i:04d}.png"
        if os.path.exists(p): continue
        t = i / IPS - a; e = T["env"][min(len(T["env"]) - 1, int(i / IPS * 30) + 1)]; maj(min(1, max(0, t / (b - a))), t, min(1, e)); s.render.filepath = p; bpy.ops.render.render(write_still=True)
    print("PLAN", j, n, i1 - i0, flush=True)
if __name__ == "__main__": main_()
