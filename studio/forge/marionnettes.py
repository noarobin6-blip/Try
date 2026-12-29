"""Marionnettes miniatures façon image par image : garçon, grand-mère, chat, seaux, maison. Les pièces sont rigides et animées par des pivots.
Repère d'un personnage : x vers l'avant, y vers sa gauche, z vers le haut ; pieds à z = 0."""
import math, os, sys
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chair as C, scene as S
g = np.random.default_rng(3)
MAT = {}


def _noeuds(m): return m.node_tree, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]


def feutre(nom, c, rug=.95, relief=.35, ech=60.0, motif=None, brillant=0.0):
    """Laine feutrée ou argile peinte : grain fin, duvet clair sur les bords, léger marbrage."""
    if nom in MAT: return MAT[nom]
    m = S.mat(nom, Roughness=rug); t, n, L, b = _noeuds(m); co = n.new("ShaderNodeTexCoord"); x = n.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = ech; x.inputs["Detail"].default_value = 6; L.new(co.outputs["Object"], x.inputs["Vector"]); u = n.new("ShaderNodeBump"); u.inputs["Strength"].default_value = relief; u.inputs["Distance"].default_value = .008; L.new(x.outputs[0], u.inputs["Height"]); L.new(u.outputs[0], b.inputs["Normal"])
    y = n.new("ShaderNodeTexNoise"); y.inputs["Scale"].default_value = 7; y.inputs["Detail"].default_value = 3; L.new(co.outputs["Object"], y.inputs["Vector"]); r = n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[0].color = (*[v * .72 for v in c], 1); r.color_ramp.elements[1].position = .7; r.color_ramp.elements[1].color = (*[min(1, v * 1.15) for v in c], 1); L.new(y.outputs[0], r.inputs[0]); sortie = r.outputs[0]
    if motif:  # rayures horizontales
        s = n.new("ShaderNodeSeparateXYZ"); L.new(co.outputs["Object"], s.inputs[0]); q = n.new("ShaderNodeMath"); q.operation = "PINGPONG"; q.inputs[1].default_value = motif[1]; L.new(s.outputs[2], q.inputs[0]); k = n.new("ShaderNodeMath"); k.operation = "GREATER_THAN"; k.inputs[1].default_value = motif[1] * motif[2]; L.new(q.outputs[0], k.inputs[0]); mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(k.outputs[0], mx.inputs[0]); L.new(sortie, mx.inputs[6]); mx.inputs[7].default_value = (*motif[0], 1); sortie = mx.outputs[2]
    L.new(sortie, b.inputs["Base Color"]); b.inputs["Sheen Weight"].default_value = .35; b.inputs["Sheen Roughness"].default_value = .5; b.inputs["Coat Weight"].default_value = brillant; MAT[nom] = m; return m


def bois(nom="bois", c=(.20, .10, .045), axe=(1.2, 14, 14), rug=.6):
    if nom in MAT: return MAT[nom]
    m = S.mat(nom, Roughness=rug); t, n, L, b = _noeuds(m); co = n.new("ShaderNodeNewGeometry"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = axe; L.new(co.outputs["Position"], mp.inputs[0]); oi = n.new("ShaderNodeObjectInfo"); L.new(oi.outputs["Random"], mp.inputs["Location"]); x = n.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = 1.6; x.inputs["Detail"].default_value = 8; x.inputs["Distortion"].default_value = 1.2; L.new(mp.outputs[0], x.inputs["Vector"]); r = n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[0].color = (*[v * .30 for v in c], 1); r.color_ramp.elements[1].position = .70; r.color_ramp.elements[1].color = (*[v * 1.25 for v in c], 1); L.new(x.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs["Base Color"]); u = n.new("ShaderNodeBump"); u.inputs["Strength"].default_value = .5; u.inputs["Distance"].default_value = .01; L.new(x.outputs[0], u.inputs["Height"]); L.new(u.outputs[0], b.inputs["Normal"]); MAT[nom] = m; return m


def simple(nom, c, **k):
    if nom not in MAT: MAT[nom] = S.mat(nom, Base_Color=(*c, 1), **k)
    return MAT[nom]


def lumineux(nom, c, f):
    if nom in MAT: return MAT[nom]
    m = bpy.data.materials.new(nom); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); o = n.nodes.new("ShaderNodeOutputMaterial"); e = n.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = f; n.links.new(e.outputs[0], o.inputs[0]); MAT[nom] = m; return m


def eau_(): return simple("larmes", (.10, .30, .42), Roughness=.04, IOR=1.33, Transmission_Weight=.55, Coat_Weight=1.0)
def pivot(nom, pos=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(nom, None); bpy.context.collection.objects.link(o); o.location = pos
    if parent: o.parent = parent
    return o
def sous(o, parent, pos=None):
    o.parent = parent
    if pos is not None: o.location = pos
    return o
def boite(pos, dim, m, rot=0.0, bis=.012, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos, rotation=(0, 0, rot)); o = bpy.context.object; o.scale = dim; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m)
    if bis: b = o.modifiers.new("b", "BEVEL"); b.width = bis; b.segments = 2
    if parent: o.parent = parent
    return o
def sphere(r, m, pos=(0, 0, 0), ech=(1, 1, 1), parent=None, n=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=n, ring_count=n // 2, radius=r, location=pos); o = bpy.context.object; o.scale = ech; bpy.ops.object.shade_smooth(); o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def cyl(r, h, m, pos=(0, 0, 0), rot=(0, 0, 0), parent=None, r2=None, n=36, bis=.006):
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r, radius2=r if r2 is None else r2, depth=h, location=pos, rotation=rot); o = bpy.context.object; o.data.materials.append(m)
    if bis: b = o.modifiers.new("b", "BEVEL"); b.width = bis; b.segments = 2; b.limit_method = "ANGLE"
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    if parent: o.parent = parent
    return o
def tore(R, r, m, pos=(0, 0, 0), rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=pos, rotation=rot, major_segments=40, minor_segments=10); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def sculpte(nom, f, a, b, pas, m, parent=None): V, T = C.mailler(f, a, b, pas); o = S.objet(nom, V, T, m); o.parent = parent; return o


class Tube:
    """Tube souple repositionnable (bras, bouche, sourcil, anse)."""
    def __init__(s, nom, r, m, n=12, parent=None, bout=.75):
        c = bpy.data.curves.new(nom, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 4; c.use_fill_caps = True; p = c.splines.new("POLY"); p.points.add(n - 1); p.points.foreach_set("radius", np.linspace(1, bout, n)); p.use_smooth = True; c.materials.append(m); s.o = bpy.data.objects.new(nom, c); bpy.context.collection.objects.link(s.o); s.o.parent = parent; s.n, s.p, s.c = n, p, c
    def trace(s, P): s.p.points.foreach_set("co", np.c_[np.array(P, float), np.ones(s.n)].ravel()); s.c.update_tag()
    def arc(s, a, b, creux): a, b, k = np.array(a, float), np.array(b, float), np.array(creux, float); u = np.linspace(0, 1, s.n)[:, None]; s.trace(a * (1 - u) + b * u + k * 4 * u * (1 - u))


class Visage:
    """Yeux ronds mobiles, paupières, sourcils et bouche, sur un pivot de tête."""
    def __init__(s, tete, peau, poil, r=.062, x=.205, ecart=.098, z=.02, iris=(.10, .05, .02), sourcil=.013, bouche=(.219, -.125)):
        s.t, s.r, s.pos, s.b = tete, r, [], bouche; blanc = simple("blanc_oeil", (.86, .84, .78), Roughness=.12, Coat_Weight=.6); noir = simple("pupille", (.004, .003, .004), Roughness=.05); ir = simple("iris" + str(iris), iris, Roughness=.1, Coat_Weight=1.0); s.pup, s.paup, s.sour = [], [], []
        for k in (-1, 1):
            p = np.array([x, k * ecart, z]); s.pos.append(p); sphere(r, blanc, p, parent=tete); q = pivot("regard", p, tete); sphere(r * .52, ir, (r * .80, 0, 0), (.42, 1, 1), q); sphere(r * .30, noir, (r * .97, 0, 0), (.32, 1, 1), q); s.pup.append(q); P = []
            for bas in (0, 1):
                w = pivot("paupiere", p, tete); bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=r * 1.10); o = bpy.context.object; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.0001], context="VERTS"); bm.to_mesh(o.data); bpy.ops.object.shade_smooth(); o.data.materials.append(peau); o.parent = w; e = o.modifiers.new("e", "SOLIDIFY"); e.thickness = .006; P.append(w)
            s.paup.append(P); s.sour.append(Tube("sourcil", sourcil, poil, 7, tete, .6))
        s.levre = Tube("levre", .0085, simple("levre", (.20, .05, .045), Roughness=.5), 12, tete, .8); s.trou = sphere(.05, simple("gueule", (.035, .006, .008), Roughness=.6), parent=tete); s.dent = sphere(.03, simple("dents", (.80, .76, .64), Roughness=.3), parent=tete); s.regle()
    def regle(s, regard=(0, 0), ouvert=1.0, bas=.0, sourcil=0.0, haut=0.0, sourire=0.0, bouche=0.0, large=.06):
        """ouvert : 0 fermé, 1 grand ouvert ; bas : paupière du bas qui remonte ; sourcil : + inquiet, - fâché."""
        for i, k in enumerate((-1, 1)):
            s.pup[i].rotation_euler = (0, -regard[1], regard[0]); s.paup[i][0].rotation_euler = (0, lerp(1.25, -.62, ouvert), 0); s.paup[i][1].rotation_euler = (math.pi, -lerp(1.30, -.62, 1 - bas) if bas else .55, 0); p = s.pos[i]; h = s.r * 1.55 + .035 * haut; X = p[0] + s.r * .62
            s.sour[i].arc((X, p[1] - k * .050, p[2] + h + .038 * sourcil), (X - .035, p[1] + k * .058, p[2] + h - .030 * sourcil), (.012, 0, .014))
        x, z = s.b; s.levre.arc((x - .006, -large, z + .030 * sourire), (x - .006, large, z + .030 * sourire), (.012, 0, -.034 * sourire)); o = bouche > .03; s.levre.o.hide_render = o; s.trou.hide_render = not o; s.dent.hide_render = bouche < .35; s.trou.location = (x - .012, 0, z - .01); s.trou.scale = (.34, (large / .05) * (1 - .25 * bouche), .15 + 1.0 * bouche); s.dent.location = (x - .006, 0, z + .030 * bouche); s.dent.scale = (.42, large / .052, .26)


lerp = lambda a, b, u: a + (b - a) * u


def cheveux(tete, poil, n=900, graine=2):
    """Laine courte en épis, implantée sur le crâne."""
    r = np.random.default_rng(graine); L = []; u = np.linspace(0, 1, 7)
    while len(L) < n:
        d = r.normal(size=3); d /= np.linalg.norm(d)
        if d[2] < -.25 + .95 * max(0, d[0]) or (d[0] > .55 and d[2] < .62): continue
        p = d * [.232, .238, .235] + [-.015, 0, .035]; v = d * .5 + np.array([.30 if d[0] > 0 else -.35, d[1] * .5, .35 - .5 * (1 - d[2])]) + r.normal(size=3) * .22; l = r.uniform(.07, .15); L.append(p + v * l * u[:, None] + np.array([0, 0, -1]) * .07 * u[:, None] ** 2)
    o = S.meches("cheveux", L, .0085, poil); o.parent = tete; return o


class Garcon:
    def __init__(s, x=0, y=0, z=0, a=0.0):
        peau = feutre("peau_g", (.66, .36, .23), .7, .22, 90); jaune = feutre("pyjama", (.72, .40, .035), .95, .5, 55, ((.62, .55, .42), .042, .78)); poil = feutre("laine_g", (.075, .032, .016), .95, .3); s.R = pivot("garcon", (x, y, z)); s.R.rotation_euler[2] = a; s.B = pivot("buste", (0, 0, .27), s.R)
        sculpte("corps", lambda P: C.union([C.cone(P, (0, 0, .02), (0, 0, .30), .150, .092), C.boule(P, (.02, 0, .06), (.158, .168, .13)), C.cone(P, (0, 0, .30), (0, 0, .36), .075, .062)], .05), (-.25, -.25, -.12), (.25, .25, .46), .011, jaune, s.B)
        for k in (-1, 1): sculpte("jambe", lambda P: C.union([C.cone(P, (0, k * .075, .27), (.005, k * .080, .06), .078, .060), C.cone(P, (0, k * .08, .045), (.085, k * .084, .036), .050, .043)], .02), (-.13, k * .08 - .13, -.02), (.18, k * .08 + .13, .38), .010, jaune, s.R)
        s.T = pivot("tete", (.01, 0, .355), s.B); s.C = pivot("crane", (0, 0, .235), s.T)
        sculpte("tete", lambda P: C.union([C.boule(P, (0, 0, .02), (.232, .240, .232)), C.boule(P, (.085, .095, -.085), (.125, .120, .105)), C.boule(P, (.085, -.095, -.085), (.125, .120, .105)), C.boule(P, (.06, 0, -.15), (.13, .12, .08))], .07), (-.30, -.30, -.30), (.30, .30, .32), .012, peau, s.C)
        sphere(.030, feutre("nez_g", (.72, .27, .18), .7, .2), (.238, 0, -.050), (1, 1.1, .95), s.C)
        for k in (-1, 1): sphere(.052, peau, (-.01, k * .240, -.03), (.55, .5, 1.1), s.C)
        cheveux(s.C, poil); s.V = Visage(s.C, peau, poil); s.bras, s.mains = [], []
        for k in (-1, 1): s.bras.append(Tube("bras", .050, jaune, 14, s.B, .82)); s.mains.append(sculpte("main", lambda P: C.union([C.boule(P, (.03, 0, 0), (.052, .040, .030)), C.cone(P, (.02, k * -.03, .005), (.055, k * -.062, .01), .016, .012)], .02), (-.05, -.10, -.06), (.11, .10, .06), .006, peau, s.B))
        s.pose()
    def pose(s, g=(.10, .20, .05), d=(.10, -.20, .05), penche=0.0, tete=(0, 0, 0)):
        """g, d : mains dans le repère du buste ; tete : (oui, non, penché)."""
        for i, (k, m) in enumerate(((-1, d), (1, g))): e = np.array([0, k * .085, .255]); m = np.array(m, float); l = np.linalg.norm(m - e); s.bras[i].arc(e, m, (-.04, k * max(0, .36 - l) * .45, -max(0, .36 - l) * .25)); v = m - e; s.mains[i].location = m; s.mains[i].rotation_euler = Vector(v).to_track_quat("X", "Z").to_euler()
        s.B.rotation_euler = (0, penche, 0); s.T.rotation_euler = (tete[2], tete[0], tete[1])


class Mamie:
    def __init__(s, x=0, y=0, z=0, a=0.0):
        peau = feutre("peau_m", (.62, .43, .35), .55, .30, 45, brillant=.25); robe = feutre("robe", (.030, .038, .060), .55, .5, 40, brillant=.35); chale = feutre("chale", (.17, .045, .055), .6, .8, 34, brillant=.25); laine = feutre("laine_m", (.66, .66, .66), .8, .3); toile = feutre("coiffe", (.74, .74, .70), .85, .35, 70); s.R = pivot("mamie", (x, y, z)); s.R.rotation_euler[2] = a; s.B = pivot("dos", (0, 0, .42), s.R)
        def jupe(P): w = np.arctan2(P[:, 1], P[:, 0]); return C.cone(P, (0, 0, .50), (0, 0, .05), .175, .285) + .012 * np.sin(w * 13) * np.clip((.45 - P[:, 2]) * 3, 0, 1)
        s.J = sculpte("jupe", jupe, (-.36, -.36, -.02), (.36, .36, .70), .013, robe, s.R); sculpte("torse", lambda P: C.union([C.boule(P, (0, 0, .06), (.19, .20, .17)), C.cone(P, (0, 0, .10), (.05, 0, .32), .165, .135), C.boule(P, (-.045, 0, .27), (.15, .19, .14))], .07), (-.30, -.30, -.16), (.30, .30, .52), .013, robe, s.B)
        def ch(P): w = np.arctan2(P[:, 1], P[:, 0] + .02); return np.abs(C.union([C.cone(P, (-.01, 0, .13), (.035, 0, .36), .225, .115), C.boule(P, (-.05, 0, .25), (.185, .235, .165))], .06)) - .011 + np.clip(.11 - P[:, 2] + .06 * np.cos(w * 2) + .010 * np.sin(w * 26), 0, 1)
        sculpte("chale", ch, (-.34, -.34, .02), (.34, .34, .50), .011, chale, s.B)
        s.T = pivot("tete", (.085, 0, .375), s.B); s.C = pivot("crane", (.03, 0, .165), s.T)
        def tt(P): q = C.union([C.boule(P, (0, 0, .015), (.195, .195, .205)), C.boule(P, (.075, .085, -.075), (.100, .100, .080)), C.boule(P, (.075, -.085, -.075), (.100, .100, .080)), C.boule(P, (.085, 0, -.165), (.095, .090, .060))], .06); return q + .0045 * np.sin(P[:, 2] * 150 + 2 * np.cos(P[:, 1] * 14)) * np.clip((P[:, 2] - .085) * 30, 0, 1) * (P[:, 0] > .05) + .005 * np.sin(np.abs(P[:, 1]) * 130 + P[:, 2] * 40) * np.clip((np.abs(P[:, 1]) - .10) * 30, 0, 1) * (P[:, 0] > .03)
        sculpte("tete", tt, (-.26, -.26, -.27), (.26, .26, .27), .0085, peau, s.C); sculpte("nez", lambda P: C.union([C.cone(P, (.17, 0, .035), (.235, 0, -.045), .018, .030), C.boule(P, (.232, 0, -.052), (.036, .040, .032))], .02), (.12, -.07, -.12), (.30, .07, .08), .006, peau, s.C)
        s.V = Visage(s.C, peau, laine, .043, .168, .076, .012, (.06, .16, .20), .010, (.190, -.122)); metal = simple("monture", (.62, .42, .16), Metallic=1.0, Roughness=.25)
        for k in (-1, 1): tore(.062, .0052, metal, (.222, k * .076, .006), (0, math.pi / 2, 0), s.C); Tube("branche", .004, metal, 4, s.C).trace([(.222, k * .138, .012), (.15, k * .185, .02), (.06, k * .200, .02), (-.02, k * .200, .0)])
        Tube("pont", .0045, metal, 5, s.C, 1).arc((.222, -.016, .012), (.222, .016, .012), (.006, 0, .012)); r = np.random.default_rng(8); u = np.linspace(0, 1, 9); L = []
        for i in range(900):
            w = r.uniform(-2.0, 2.0) if i < 480 else r.uniform(-.35, .35) if i < 620 else r.uniform(1.8, 4.48); el = min(.42, .55 - .30 * abs(w)) if i < 620 else -.45; a0 = np.array([math.cos(w), math.sin(w), 0]) * math.cos(el) + [0, 0, math.sin(el)]; a1 = np.array([-.30, .18 * math.sin(w), .94]); k = 1.045 + .06 * r.random(); L.append(np.array([(lambda d: d / np.linalg.norm(d) * [.195, .197, .205] * (k + .05 * math.sin(v * 3.14)) + [0, 0, .015])(a0 * (1 - v) + a1 * v + np.array([0, 0, .25]) * v * (1 - v)) for v in u]))
        S.meches("chignon", L, .0072, laine).parent = s.C; cyl(.088, .22, toile, (-.035, 0, .315), (0, -.10, 0), s.C, .074, 40, .012); tore(.093, .012, toile, (-.024, 0, .212), (0, -.10, 0), s.C)
        for q in range(9): tore(.0125, .0035, toile, (-.024 + .098 * math.cos(q * .698), .098 * math.sin(q * .698), .235), (0, math.pi / 2, q * .698), s.C)
        for k in (-1, 1): t = Tube("ruban", .012, toile, 10, s.C, 1); t.trace([(-.08 - .02 * v, k * (.075 + .05 * v), .22 - .42 * v) for v in np.linspace(0, 1, 10)])
        s.bras, s.mains = [], []
        for k in (-1, 1):
            s.bras.append(Tube("manche", .058, robe, 14, s.B, .72)); m = pivot("main", (0, 0, 0), s.B); s.mains.append(m); sculpte("paume", lambda P: C.boule(P, (.03, 0, 0), (.046, .040, .024)), (-.05, -.07, -.05), (.11, .07, .05), .006, peau, m)
            for q in range(4): Tube("doigt", .0125, peau, 7, m, .8).trace([(.05 + .062 * v, (q - 1.5) * .020 * (1 + .3 * v), -.030 * v ** 2 + .004 * math.sin(v * 9)) for v in np.linspace(0, 1, 7)])
            Tube("pouce", .013, peau, 6, m, .8).trace([(.02 + .045 * v, -k * (.030 + .035 * v), -.01 * v) for v in np.linspace(0, 1, 6)])
        s.pose()
    def pose(s, g=(.16, .24, -.02), d=(.16, -.24, -.02), penche=.25, tete=(0, 0, 0)):
        for i, (k, m) in enumerate(((-1, d), (1, g))): e = np.array([.02, k * .150, .27]); m = np.array(m, float); l = np.linalg.norm(m - e); s.bras[i].arc(e, m, (-.05, k * max(0, .46 - l) * .4, -max(0, .46 - l) * .3)); s.mains[i].location = m; s.mains[i].rotation_euler = Vector(m - e).to_track_quat("X", "Z").to_euler()
        s.B.rotation_euler = (0, penche, 0); s.T.rotation_euler = (tete[2], tete[0] - penche * .7, tete[1])


def seau(x, y, z, plein=.85, e=1.0, parent=None):
    """Seau de bois cerclé, rempli de larmes. Renvoie (pivot, eau, anse)."""
    R = pivot("seau", (x, y, z), parent); R.scale = (e, e, e); b = bois("douelle", (.16, .085, .04), (14, 14, 1.0), .35); f = simple("fer", (.20, .20, .22), Metallic=1.0, Roughness=.35)
    for i in range(16): a = i * math.pi / 8; o = boite((0, 0, 0), (.022, .058, .26), b, 0, .005, R); o.location = (.142 * math.cos(a), .142 * math.sin(a), .13); o.rotation_euler = (0, .13, a); o.rotation_mode = "XYZ"; o.matrix_basis = Matrix.Translation((.142 * math.cos(a), .142 * math.sin(a), .13)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(.13, 4, "Y")
    cyl(.128, .02, b, (0, 0, .012), parent=R)
    for h, r in ((.055, .147), (.205, .167)): tore(r, .008, f, (0, 0, h), parent=R)
    w = cyl(.150, .012, eau_(), (0, 0, .235), parent=R, n=48, bis=0); w.scale = (1, 1, 1); w.location.z = .02 + .23 * plein; a = Tube("anse", .008, f, 16, R, 1); a.trace([(0, .172 * math.cos(v), .235 + .17 * math.sin(v)) for v in np.linspace(0, math.pi, 16)]); return R, w, a


class Chat:
    def __init__(s, x=0, y=0, z=0, a=0.0):
        n = feutre("poil_c", (.014, .013, .017), .8, .9, 80); s.R = pivot("chat", (x, y, z)); s.R.rotation_euler[2] = a
        sculpte("corps", lambda P: C.union([C.cone(P, (-.05, 0, .11), (.045, 0, .27), .115, .070), C.boule(P, (-.06, .06, .07), (.10, .06, .07)), C.boule(P, (-.06, -.06, .07), (.10, .06, .07)), C.cone(P, (.07, .035, .20), (.095, .035, .02), .028, .024), C.cone(P, (.07, -.035, .20), (.095, -.035, .02), .028, .024), C.boule(P, (.115, .035, .018), (.034, .024, .018)), C.boule(P, (.115, -.035, .018), (.034, .024, .018))], .03), (-.24, -.18, -.01), (.18, .18, .38), .009, n, s.R)
        s.T = pivot("tete", (.06, 0, .33), s.R); sculpte("tete", lambda P: C.union([C.boule(P, (.03, 0, .05), (.095, .110, .088)), C.boule(P, (.105, 0, .018), (.038, .050, .030)), C.cone(P, (.015, .060, .11), (.005, .082, .185), .035, .006), C.cone(P, (.015, -.060, .11), (.005, -.082, .185), .035, .006)], .022), (-.10, -.15, -.06), (.17, .15, .21), .007, n, s.T); s.y = []
        for k in (-1, 1): sphere(.031, simple("oeil_c", (.80, .55, .03), Roughness=.08, Coat_Weight=1.0, Emission_Color=(.8, .5, .03, 1), Emission_Strength=.25), (.100, k * .046, .066), (.6, 1, 1), s.T); s.y.append(sphere(.017, simple("pupille", (.004, .003, .004), Roughness=.05), (.116, k * .046, .066), (.35, .55, 1.2), s.T))
        sphere(.010, simple("truffe", (.22, .07, .07), Roughness=.3), (.142, 0, .032), (1, 1.3, .9), s.T); s.q = Tube("queue", .022, n, 14, s.R, .7); s.queue(0)
    def queue(s, t): s.q.trace([(-.14 - .05 * v, .10 * math.sin(v * 2 + t) * v - .10 * v, .05 + .26 * v ** 2 + .03 * math.sin(v * 5 + t)) for v in np.linspace(0, 1, 14)])


def montre_bras(m, i):
    """Ne garde visibles que le bras et la main i d'un personnage."""
    garde = {m.bras[i].o} | set(m.mains[i].children_recursive)
    for o in m.R.children_recursive:
        if o not in garde: o.hide_render = True
