"""Rendu Cycles : brume en volume, eau, lune, crins. Usage : python scene.py <plan> <sortie.png> [largeur] [échantillons]"""
import math, sys, time
import bpy, numpy as np
from mathutils import Vector
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
import chair as C

def raz():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = "CYCLES"; s.world = bpy.data.worlds.new("m"); return s

def mat(nom, **k):
    m = bpy.data.materials.new(nom); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    for a, v in k.items(): b.inputs[a.replace("_", " ")].default_value = v
    return m

def objet(nom, V, T, m, lisse=True):
    M = bpy.data.meshes.new(nom); M.from_pydata([], [], []); M.vertices.add(len(V)); M.vertices.foreach_set("co", V.astype(np.float32).ravel()); M.loops.add(len(T) * 3); M.loops.foreach_set("vertex_index", T.astype(np.int32).ravel()); M.polygons.add(len(T)); M.polygons.foreach_set("loop_start", np.arange(0, len(T) * 3, 3, dtype=np.int32)); M.update(calc_edges=True); M.validate()
    if lisse: M.polygons.foreach_set("use_smooth", np.ones(len(T), bool))
    o = bpy.data.objects.new(nom, M); M.materials.append(m); bpy.context.collection.objects.link(o); return o

def meches(nom, L, r, m):
    c = bpy.data.curves.new(nom, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 1; c.use_fill_caps = False
    for P in L:
        s = c.splines.new("POLY"); s.points.add(len(P) - 1); s.points.foreach_set("co", np.c_[P, np.ones(len(P))].ravel()); s.points.foreach_set("radius", np.linspace(1, .15, len(P)))
    c.materials.append(m); o = bpy.data.objects.new(nom, c); bpy.context.collection.objects.link(o); return o

def crins(R, ext, t, m, graine=3, vent=.12):
    g = np.random.default_rng(graine); L = []; T, N = R["toupet"], R["nuque"]; G = np.array([.02, 0, 1.52]); u = np.linspace(0, 1, 12)
    for i in range(1500):
        v = g.random(); a = (T + [-.05, 0, .085]) * (1 - v) ** 2 + 2 * v * (1 - v) * (N + [-.17, 0, .10]) + v * v * G; l = g.uniform(.34, .62); s = g.choice([-1, -1, 1]) * g.uniform(.08, .20); w = np.sin(t * 2 + v * 5 + g.random()) * vent
        L.append(np.c_[a[0] - u * (.10 + vent) - u ** 2 * w, a[1] + s * np.sin(u * 1.7) + g.normal(0, .008), a[2] + .03 * np.sin(u * 3) - l * u ** 1.5])
    for i in range(320): v = g.random(); s = g.uniform(-.055, .055); l = g.uniform(.14, .30); L.append(np.c_[T[0] - .04 + u * (.12 + .05 * v), T[1] + s * (1 + u * .8), T[2] + .095 + .03 * np.sin(u * 3) - l * u ** 1.4])
    for i in range(900): s = g.normal(0, .035); l = g.uniform(.75, 1.15); w = np.sin(t * 2 + g.random()) * vent; fl = max(0, vent - .15) * 2.6; L.append(np.c_[-1.36 - ext - .20 * np.sin(u * 2.2) - u * w * (1 - .6 * fl) - g.random() * .05 * u - fl * l * u, s * (1 + 2.2 * u), 1.36 - .02 * g.random() - l * (1 - .85 * min(1, fl)) * u ** 1.25 + .07 * fl * np.sin(6 * u - 2 * t * 2 + s * 9) * u])
    return meches("crins", L, .0028, m)

def camera(pos, cible, foc=50, ouv=None):
    d = bpy.data.cameras.new("c"); d.lens = foc; d.sensor_fit = "VERTICAL"; d.sensor_height = 36; o = bpy.data.objects.new("c", d); o.location = pos; o.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o
    if ouv: d.dof.use_dof = True; d.dof.aperture_fstop = ouv; d.dof.focus_distance = (Vector(cible) - Vector(pos)).length
    return o

def lampe(genre, pos, cible, w, coul, taille=1.0):
    d = bpy.data.lights.new("l", genre); d.energy = w; d.color = coul
    if genre == "AREA": d.size = taille
    if genre == "SUN": d.angle = taille
    if genre == "POINT": d.shadow_soft_size = taille
    o = bpy.data.objects.new("l", d); o.location = pos; o.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); bpy.context.collection.objects.link(o); return o

def eau(t, z=0.0):
    bpy.ops.mesh.primitive_plane_add(size=900, location=(0, 0, z)); o = bpy.context.object; m = mat("eau", Base_Color=(.004, .007, .012, 1), Roughness=.04, IOR=1.33); n = m.node_tree; b = n.nodes["Principled BSDF"]; co = n.nodes.new("ShaderNodeTexCoord"); h = None
    for e, f, d in ((.55, .30, 2), (2.6, .10, 3)):
        x = n.nodes.new("ShaderNodeTexNoise"); x.noise_dimensions = "4D"; x.inputs["Scale"].default_value = e; x.inputs["Detail"].default_value = d; x.inputs["W"].default_value = t * .35; n.links.new(co.outputs["Object"], x.inputs["Vector"]); u = n.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = f; u.inputs["Distance"].default_value = .10; n.links.new(x.outputs[0], u.inputs["Height"])
        if h: n.links.new(h.outputs[0], u.inputs["Normal"])
        h = u
    n.links.new(h.outputs[0], b.inputs["Normal"]); o.data.materials.append(m); return o

def brume(t, dens=.03, haut=5.0, c=(.62, .72, .92)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, haut / 2)); o = bpy.context.object; o.scale = (160, 160, haut); m = bpy.data.materials.new("brume"); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); s = n.nodes.new("ShaderNodeOutputMaterial"); v = n.nodes.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (*c, 1); v.inputs["Anisotropy"].default_value = .55; co = n.nodes.new("ShaderNodeTexCoord"); g = n.nodes.new("ShaderNodeNewGeometry"); x = n.nodes.new("ShaderNodeTexNoise"); x.noise_dimensions = "4D"; x.inputs["Scale"].default_value = .22; x.inputs["Detail"].default_value = 4; x.inputs["W"].default_value = t * .06; n.links.new(g.outputs["Position"], x.inputs["Vector"])
    r = n.nodes.new("ShaderNodeMapRange"); r.inputs[1].default_value = .38; r.inputs[2].default_value = .72; n.links.new(x.outputs[0], r.inputs[0]); z = n.nodes.new("ShaderNodeSeparateXYZ"); n.links.new(g.outputs["Position"], z.inputs[0]); k = n.nodes.new("ShaderNodeMapRange"); k.inputs[1].default_value = 0; k.inputs[2].default_value = haut; k.inputs[3].default_value = 1; k.inputs[4].default_value = 0; n.links.new(z.outputs[2], k.inputs[0]); p = n.nodes.new("ShaderNodeMath"); p.operation = "MULTIPLY"; n.links.new(r.outputs[0], p.inputs[0]); n.links.new(k.outputs[0], p.inputs[1]); q = n.nodes.new("ShaderNodeMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = dens * 2; n.links.new(p.outputs[0], q.inputs[0]); n.links.new(q.outputs[0], v.inputs["Density"]); n.links.new(v.outputs[0], s.inputs["Volume"]); o.data.materials.append(m); return o

def lune(pos, r, force=6):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=r, location=pos); o = bpy.context.object; bpy.ops.object.shade_smooth(); m = bpy.data.materials.new("lune"); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); s = n.nodes.new("ShaderNodeOutputMaterial"); e = n.nodes.new("ShaderNodeEmission"); co = n.nodes.new("ShaderNodeTexCoord"); x = n.nodes.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = 1.7; x.inputs["Detail"].default_value = 9; k = n.nodes.new("ShaderNodeValToRGB"); k.color_ramp.elements[0].position = .40; k.color_ramp.elements[0].color = (.30, .33, .40, 1); k.color_ramp.elements[1].position = .62; k.color_ramp.elements[1].color = (1, .97, .90, 1); n.links.new(co.outputs["Generated"], x.inputs["Vector"]); n.links.new(x.outputs[0], k.inputs[0]); n.links.new(k.outputs[0], e.inputs[0]); e.inputs[1].default_value = force; n.links.new(e.outputs[0], s.inputs[0]); o.data.materials.append(m); return o

def monter(o, m): o.data.materials.clear(); o.data.materials.append(m)
def robe():
    m = mat("robe", Roughness=.50, Sheen_Weight=.25); n = m.node_tree; b = n.nodes["Principled BSDF"]; g = n.nodes.new("ShaderNodeNewGeometry"); x = n.nodes.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = 5.5; x.inputs["Detail"].default_value = 6; k = n.nodes.new("ShaderNodeValToRGB"); k.color_ramp.elements[0].position = .30; k.color_ramp.elements[0].color = (.46, .48, .53, 1); k.color_ramp.elements[1].position = .62; k.color_ramp.elements[1].color = (.80, .81, .83, 1); n.links.new(g.outputs["Position"], x.inputs["Vector"]); n.links.new(x.outputs[0], k.inputs[0]); n.links.new(k.outputs[0], b.inputs["Base Color"])
    f = n.nodes.new("ShaderNodeTexNoise"); f.inputs["Scale"].default_value = 210; f.inputs["Detail"].default_value = 2; u = n.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = .22; u.inputs["Distance"].default_value = .004; n.links.new(g.outputs["Position"], f.inputs["Vector"]); n.links.new(f.outputs[0], u.inputs["Height"]); n.links.new(u.outputs[0], b.inputs["Normal"]); return m

def poser_cheval(t=0, m=None, ext=0.0, baisse=0.0, pas=.012, x=0, y=0):
    f, (a, b), R = C.cheval(m, ext, baisse); V, T = C.mailler(f, a, b, pas); o = objet("cheval", V, T, robe()); h = crins(R, ext, t, mat("crin", Base_Color=(.80, .82, .86, 1), Roughness=.38)); L = [o, h]
    for s in (-1, 1): bpy.ops.mesh.primitive_uv_sphere_add(radius=.0265, location=R["oeil"] + [0, s * .060, 0]); q = bpy.context.object; bpy.ops.object.shade_smooth(); q.data.materials.append(mat("oeil", Base_Color=(.004, .004, .006, 1), Roughness=.03)); L.append(q)
    for q in L: q.location = Vector(q.location) + Vector((x, y, 0))
    return R

def poser_enfants(n, ext, pas=.011, x=0, y=0, seed=0):
    et = [(.16, .17, .22), (.22, .15, .12), (.13, .18, .20), (.20, .19, .16)]
    for i in range(n): f, (a, b) = C.enfant(p=.05 + .05 * math.sin(i * 2.1), tete=.12 * math.sin(i * 1.7), tresse=i % 4 == 2, casquette=i % 4 == 0, h=.92 + .16 * ((i * 37 % 10) / 10)); V, T = C.mailler(f, a, b, pas); o = objet(f"e{i}", V, T, mat("tissu", Base_Color=(*et[i % 4], 1), Roughness=.85)); o.location = (-.10 - i * .34 + x, y, 1.47)

def gpu(c, s):
    import os
    if not os.environ.get("GPU"): return
    P = bpy.context.preferences.addons["cycles"].preferences; P.compute_device_type = os.environ["GPU"]; P.get_devices()
    for d in P.devices: d.use = d.type == os.environ["GPU"]
    s.cycles.device = "GPU"; s.cycles.denoiser = "OPTIX" if os.environ["GPU"] == "OPTIX" else "OPENIMAGEDENOISE"; print("GPU", [d.name for d in P.devices if d.use], flush=True)

def regler(s, sortie, larg=540, ech=48):
    s.render.resolution_x, s.render.resolution_y = larg, larg * 16 // 9; s.render.resolution_percentage = 100; c = s.cycles; c.samples = ech; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 5; c.volume_bounces = 1; c.volume_step_rate = 4 if hasattr(c, "volume_step_rate") else None; c.sample_clamp_indirect = 3; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.render.filepath = sortie; gpu(c, s); s.render.image_settings.file_format = "PNG"

def ciel(s, bas=(.020, .034, .066), f=.30):
    s.world.use_nodes = True; n = s.world.node_tree; n.nodes["Background"].inputs[0].default_value = (*bas, 1); n.nodes["Background"].inputs[1].default_value = f

def plan(nom, t):
    s = raz(); ciel(s)
    if nom == "portrait":
        poser_cheval(t, baisse=.08, pas=.007); lampe("SUN", (-3, 7, 6), (0, 0, 1), 5, (.72, .82, 1), .015); lampe("AREA", (3.6, 2.4, 3.0), (.8, 0, 1.7), 60, (.42, .56, .98), .8); lampe("POINT", (1.55, -1.25, .75), (0, 0, 0), 9, (1, .42, .12), .03); brume(t, .012, 6); camera((2.55, -2.75, 1.62), (.66, 0, 1.72), 62, 2.0)
    if nom == "lune":
        poser_cheval(t, m=.3, ext=4.2); poser_enfants(15, 4.2); lune((-13, 60, 14), 9.0, 2.2); lampe("SUN", (-13, 60, 17), (0, 0, 1), 4, (.80, .87, 1), .05); brume(t, .03, 6); eau(t); camera((-1.9, -11.5, .85), (-1.9, 0, 2.35), 50)
    if nom == "entree":
        poser_cheval(t, m=.12); lune((9, 60, 21), 4.0, 5); lampe("SUN", (9, 60, 26), (0, 0, 1), 6, (.80, .87, 1), .03); lampe("AREA", (5, -5, 4), (0, 0, 1.4), 40, (.4, .52, .9), 2); brume(t, .045, 6); eau(t, .42); camera((4.1, -4.3, .95), (.12, 0, 1.52), 48, 2.8)
    return s

if __name__ == "__main__":
    nom, sortie = sys.argv[1:3]; larg, ech = int(sys.argv[3]) if len(sys.argv) > 3 else 540, int(sys.argv[4]) if len(sys.argv) > 4 else 48
    a = time.time(); s = plan(nom, 1.3); regler(s, sortie, larg, ech); print("scène", round(time.time() - a, 1), "s", flush=True); a = time.time(); bpy.ops.render.render(write_still=True); print("IMAGE", nom, round(time.time() - a, 1), "s")
