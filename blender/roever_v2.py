"""ROEVER v2 — modul hidrokinetik modular "seperti baterai" + hub pusat + scene sungai (Blender 5.x CLI).

blender -b --factory-startup -P blender/roever_v2.py -- <out_dir> [jobs...]
jobs: pod attached hub lego wide canal pod_turn fly_wide fly_canal assembly glb
Sumbu: X = arah aliran (hilir +X), Z = atas. Satuan meter. Aset lingkungan: Sketchfab CC-BY (sketchfab/CREDITS.json).
"""
import bpy, bmesh, math, sys, os, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roever_model as R

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(argv[0]); JOBS = argv[1:]
os.makedirs(OUT, exist_ok=True)
SKF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sketchfab")
CYCLES = "--eevee" not in JOBS

POD = dict(L=1.0, duct_r=.18, duct_t=.014, hub_r=.035, blade_turns=1.15, gen_r=.11, gen_L=.26, float_r=.05, float_L=.9)

# ---------------------------------------------------------------- material
def mats():
    M = R.materials()
    M.update(
        shell=R.mat("shell", "#0EA5E9", .15, .22, coat=.8), white=R.mat("whiteg", "#F4F8FB", 0, .3, coat=.6),
        alu=R.mat("alu", "#B9C4CE", 1, .3), dark=R.mat("darkp", "#16212D", .3, .45), volt=R.mat("voltE", "#FACC15", 0, .3, emit=3),
        led=R.mat("ledE", "#22D3EE", 0, .2, emit=8), cell=R.mat("cellE", "#22D3EE", 0, .2, emit=2.2), cellv=R.mat("cellV", "#FACC15", 0, .2, emit=2.5),
        cable=R.mat("cableE", "#22D3EE", 0, .3, emit=4), cablek=R.mat("cablek", "#1E2A36", 0, .5), solar=R.mat("solar", "#0E2A55", .6, .15, coat=1),
        grass=R.mat("grass2", "#4C8F3E", 0, .9), soil=R.mat("soil2", "#7A5B3A", 0, .95), concrete=R.mat("concrete", "#A7A9A6", 0, .85),
        bed=R.mat("bed", "#5B4A36", 0, .95), rotor=R.mat("rotor", "#FACC15", .2, .3, coat=.5))
    w = bpy.data.materials.new("water"); w.use_nodes = True
    b = w.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = R.rgb("#2BA6C9"); b.inputs["Roughness"].default_value = .04
    b.inputs["Alpha"].default_value = .55
    if "Transmission Weight" in b.inputs: b.inputs["Transmission Weight"].default_value = .6
    b.inputs["IOR"].default_value = 1.33
    if hasattr(w, "surface_render_method"): w.surface_render_method = "BLENDED"
    M["water"] = w
    return M

def tube(r, L, t, loc, m, name, axis="X", verts=48, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=L, location=loc, end_fill_type="NOTHING")
    o = bpy.context.object; o.name = name
    if axis == "X": o.rotation_euler = (0, math.pi / 2, 0)
    elif axis == "Y": o.rotation_euler = (math.pi / 2, 0, 0)
    s = o.modifiers.new("t", "SOLIDIFY"); s.thickness = t; s.offset = 1
    return R.link(o, m, parent)

def cylx(r, L, loc, m, name, verts=40, parent=None, r2=None):
    o = R.cyl(r, L, loc, m, verts, name, parent, r2); o.rotation_euler = (0, math.pi / 2, 0); return o

def helix(name, m, r0, r1, L, turns, blades=2, x0=0., parent=None, n=60):
    bm = bmesh.new()
    for k in range(blades):
        rows = []
        for i in range(n + 1):
            u = i / n; a = 2 * math.pi * turns * u + k * 2 * math.pi / blades; x = x0 - L / 2 + L * u
            rows.append([bm.verts.new((x, rr * math.cos(a), rr * math.sin(a))) for rr in (r0, r1)])
        for a_, b_ in zip(rows, rows[1:]): bm.faces.new((a_[0], a_[1], b_[1], b_[0]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .008
    return R.link(o, m, parent)

def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e); e.location = loc; e.parent = parent; return e

# ---------------------------------------------------------------- POD submersible (bentuk baterai)
def build_pod(M, name="POD", loc=(0, 0, 0), led=1.0, dock=True, cable_up=True):
    P = POD; root = empty(name, loc)
    # duct utama (badan baterai) + pita putih
    tube(P["duct_r"], P["L"], P["duct_t"], (0, 0, 0), M["shell"], "duct", parent=root)
    for x in (-.33, .33): tube(P["duct_r"] + .003, .05, .008, (x, 0, 0), M["white"], "band", parent=root)
    # mulut duct (lip) depan & belakang
    for x in (-P["L"] / 2, P["L"] / 2):
        bpy.ops.mesh.primitive_torus_add(major_radius=P["duct_r"] + .006, minor_radius=.016, location=(x, 0, 0), rotation=(0, math.pi / 2, 0))
        R.link(bpy.context.object, M["white"], root).name = "lip"
    # rotor ulir (Archimedes) di dalam duct
    rot = empty("ROTOR", (0, 0, 0), root)
    cylx(P["hub_r"], P["L"] * .92, (0, 0, 0), M["alu"], "shaft", parent=rot)
    helix("screw", M["rotor"], P["hub_r"], P["duct_r"] - .02, P["L"] * .82, P["blade_turns"], 2, parent=rot)
    # penyaring sampah depan (kerucut kisi)
    for k in range(8):
        a = 2 * math.pi * k / 8
        R.tube_sweep([(-P["L"] / 2 - .17, 0, 0), (-P["L"] / 2 - .01, (P["duct_r"] - .01) * math.cos(a), (P["duct_r"] - .01) * math.sin(a))], [.005, .005], M["alu"], "guard", ring=8, parent=root)
    # nacelle generator di belakang = "tutup baterai" + terminal + cincin LED
    gx = P["L"] / 2 + P["gen_L"] / 2 + .05
    for k in range(3):
        a = 2 * math.pi * k / 3 + .5
        R.tube_sweep([(P["L"] / 2 - .02, (P["duct_r"] - .02) * math.cos(a), (P["duct_r"] - .02) * math.sin(a)), (gx - .05, P["gen_r"] * .8 * math.cos(a), P["gen_r"] * .8 * math.sin(a))], [.01, .01], M["alu"], "strut", ring=8, parent=root)
    cylx(P["gen_r"], P["gen_L"], (gx, 0, 0), M["dark"], "generator", parent=root)
    cylx(P["gen_r"] + .004, .03, (gx + P["gen_L"] / 2 - .02, 0, 0), M["white"], "cap", parent=root)
    led_m = M["led"] if led > .5 else M["dark"]
    bpy.ops.mesh.primitive_torus_add(major_radius=P["gen_r"] * .72, minor_radius=.008, location=(gx + P["gen_L"] / 2 + .002, 0, 0), rotation=(0, math.pi / 2, 0))
    R.link(bpy.context.object, led_m, root).name = "led_ring"
    cylx(.03, .04, (gx + P["gen_L"] / 2 + .02, 0, 0), M["volt"], "terminal_plus", parent=root)      # kutub + (kuning)
    cylx(.11, .02, (-P["L"] / 2 - .19, 0, 0), M["dark"], "nose", parent=root, r2=.02)
    # pelampung kiri-kanan (seperti referensi: tabung di kedua sisi)
    for y in (-1, 1):
        cylx(P["float_r"], P["float_L"], (0, y * (P["duct_r"] + P["float_r"] + .02), .16), M["white"], "float", parent=root)
        for x in (-P["float_L"] / 2, P["float_L"] / 2): cylx(P["float_r"] * .98, .05, (x, y * (P["duct_r"] + P["float_r"] + .02), .16), M["volt"], "float_cap", parent=root)
        for x in (-.3, .3): R.box((.03, P["float_r"] + .05, .025), (x, y * (P["duct_r"] + .05), .1), M["alu"], "clamp", root)
    # pelat dok "lego" (stud 2x4) + konektor IP68 kuning
    if dock:
        R.box((.42, .2, .03), (0, 0, P["duct_r"] + .04), M["white"], "dock", root, .006)
        for i in range(4):
            for j in range(2): R.cyl(.022, .025, (-.15 + .1 * i, -.05 + .1 * j, P["duct_r"] + .068), M["white"], 24, "stud", root)
        R.cyl(.03, .07, (.26, 0, P["duct_r"] + .07), M["volt"], 24, "plug", root)
    return root

# ---------------------------------------------------------------- modul ATTACHED (Archimedes di setengah drum, rangka bentang)
def build_attached(M, name="ATT", loc=(0, 0, 0), span=1.6, led=1.0):
    root = empty(name, loc); L = 1.0
    # setengah drum (trough) — tabung terbuka di atas
    bm = bmesh.new(); seg = 28; rings = []
    for x in (-L / 2, L / 2):
        rings.append([bm.verts.new((x, .26 * math.cos(math.pi + math.pi * k / seg), .26 * math.sin(math.pi + math.pi * k / seg))) for k in range(seg + 1)])
    for k in range(seg): bm.faces.new((rings[0][k], rings[0][k + 1], rings[1][k + 1], rings[1][k]))
    me = bpy.data.meshes.new("trough"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("trough", me); bpy.context.collection.objects.link(o)
    o.modifiers.new("s", "SOLIDIFY").thickness = .012; R.link(o, M["shell"], root)
    rot = empty("ROTOR", (0, 0, 0), root)
    cylx(.04, 1.36, (-.1, 0, 0), M["alu"], "shaft", parent=rot)
    helix("screw", M["rotor"], .04, .23, L * .9, 1.3, 2, parent=rot)
    # rangka bentang: dua balok aluminium melintang (sumbu Y) + tiang ke poros
    for x in (-L / 2 - .05, L / 2 + .05):
        R.box((.05, span, .06), (x, 0, .42), M["alu"], "beam", root, .004)
        R.box((.03, .03, .42), (x, 0, .2), M["alu"], "hanger", root)
        for y in (-span / 2, span / 2): R.box((.14, .14, .03), (x, y, .45), M["dark"], "clamp_pad", root, .004)
    # generator "baterai" di atas balok + sabuk/puli
    R.box((1.25, .3, .025), (0, -.34, .46), M["white"], "deck", root, .006)
    g = cylx(.09, .3, (.15, -.34, .58), M["dark"], "generator", parent=root); cylx(.04, .2, (-.05, -.34, .58), M["alu"], "coupler", parent=root)
    cylx(.094, .025, (.31, -.34, .58), M["white"], "cap", parent=root)
    bpy.ops.mesh.primitive_torus_add(major_radius=.065, minor_radius=.007, location=(.325, -.34, .58), rotation=(0, math.pi / 2, 0))
    R.link(bpy.context.object, M["led"] if led > .5 else M["dark"], root).name = "led_ring"
    cylx(.025, .035, (.345, -.34, .58), M["volt"], "terminal_plus", parent=root)
    # puli poros rotor (x = -.64) & puli generator di bidang yang sama, dihubungkan sabuk
    cylx(.025, .5, (-.36, -.34, .58), M["alu"], "gen_shaft", parent=root)
    cylx(.12, .03, (-.64, 0, 0), M["alu"], "pulley_rotor", parent=rot)
    cylx(.05, .03, (-.64, -.34, .58), M["alu"], "pulley_gen", parent=root)
    import math as _m
    d = Vector((0, -.34, .58)); n = Vector((0, -d.z, d.y)).normalized()
    for sgn in (1, -1):
        a = Vector((-.64, 0, 0)) + n * .12 * sgn; b = Vector((-.64, -.34, .58)) + n * .05 * sgn
        R.tube_sweep([tuple(a), tuple(b)], [.009, .009], M["cablek"], "belt", ring=8, parent=root)
    R.cyl(.03, .07, (.45, -.34, .5), M["volt"], 24, "plug", root)
    return root


# ---------------------------------------------------------------- modul TWIN-PROP (dua baling-baling aksial dalam bingkai)
def propeller(name, m, R_, hub, n=5, parent=None, loc=(0, 0, 0), pitch=.32):
    root = empty(name, loc, parent); bm = bmesh.new()
    for k in range(n):
        rows = []
        for i in range(9):
            u = i / 8; r = hub + (R_ - hub) * u; c = (.6 + .45 * math.sin(math.pi * u)) * R_ * (1 - .3 * u); phi = math.atan(pitch / (2 * math.pi * r))
            row = []
            for j in range(7):
                v = (j / 6 - .5) * c; th = 2 * math.pi * k / n + v * math.cos(phi) / r
                row.append(bm.verts.new((v * math.sin(phi), r * math.cos(th), r * math.sin(th))))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            for j in range(6): bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    me = bpy.data.meshes.new(name + "_bl"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name + "_bl", me); bpy.context.collection.objects.link(o); o.parent = root
    o.modifiers.new("s", "SOLIDIFY").thickness = .012; R.link(o, m)
    cylx(hub, .12, (0, 0, 0), M_cache["white"], "hubcap", parent=root, r2=hub * .4)
    return root

def build_twinprop(M, name="TWIN", loc=(0, 0, 0), span=1.5, led=1.0):
    global M_cache; M_cache = M
    root = empty(name, loc); Rp = .23; ys = (-.27, .27)
    # bingkai baja ringan: dua rel atas melintang + tiang + palang bawah
    for x in (-.45, .45):
        R.box((.05, span, .06), (x, 0, .46), M["alu"], "beam", root, .004)
        for y in (-.55, .55): R.box((.04, .04, .7), (x, y, .12), M["alu"], "post", root)
        R.box((.04, 1.14, .04), (x, 0, -.22), M["alu"], "lower", root)
        for y in (-span / 2, span / 2): R.box((.14, .14, .03), (x, y, .49), M["dark"], "clamp_pad", root, .004)
    for y in (-.55, .55): R.box((.94, .04, .04), (0, y, -.22), M["alu"], "side", root)
    R.box((1.0, .62, .03), (0, 0, .5), M["white"], "deck", root, .006)
    props = []
    for i, y in enumerate(ys):
        rot = empty(f"ROTOR{i}", (0, y, 0), root)
        cylx(.022, .9, (0, 0, 0), M["alu"], "shaft", parent=rot)
        propeller(f"prop{i}", M["shell"], Rp, .05, 4, rot, (.18, 0, 0), pitch=.5)
        cylx(.09, .025, (-.4, 0, 0), M["alu"], "pulley", parent=rot)
        for x in (-.32, .32): R.box((.05, .06, .05), (x, y, 0), M["dark"], "bearing", root)
        props.append(rot)
        # sabuk dari puli poros ke puli generator di dek
        for sgn in (1, -1):
            R.tube_sweep([(-.4, y + sgn * .085, 0), (-.4, sgn * .04 + y * .2, .6)], [.008, .008], M["cablek"], "belt", ring=8, parent=root)
    # generator "baterai" bersama di atas dek
    cylx(.025, .2, (-.4, 0, .6), M["alu"], "gshaft", parent=root); cylx(.05, .03, (-.4, 0, .6), M["alu"], "gpulley", parent=root)
    cylx(.09, .32, (-.12, 0, .6), M["dark"], "generator", parent=root); cylx(.094, .025, (.05, 0, .6), M["white"], "cap", parent=root)
    bpy.ops.mesh.primitive_torus_add(major_radius=.065, minor_radius=.007, location=(.065, 0, .6), rotation=(0, math.pi / 2, 0))
    R.link(bpy.context.object, M["led"] if led > .5 else M["dark"], root).name = "led_ring"
    cylx(.025, .035, (.085, 0, .6), M["volt"], "terminal_plus", parent=root)
    R.cyl(.03, .07, (.35, .22, .55), M["volt"], 24, "plug", root)
    return root

# ---------------------------------------------------------------- HUB pusat / command center
def build_hub(M, name="HUB", loc=(0, 0, 0), rotz=0.):
    root = empty(name, loc); root.rotation_euler = (0, 0, rotz)
    R.box((1.6, .9, .12), (0, 0, .06), M["concrete"], "pad", root, .01)
    R.box((1.2, .6, 1.5), (0, 0, .87), M["white"], "cabinet", root, .04)
    R.box((1.08, .02, 1.05), (0, -.305, .95), M["dark"], "glass", root, .01)
    # sel baterai bercahaya (4 kolom x 5 baris) — level terisi kuning/cyan
    for i in range(4):
        for j in range(5):
            m = M["cellv"] if (j < 4 - (i % 2)) else M["dark"]
            R.box((.2, .015, .14), (-.38 + .253 * i, -.318, .55 + .17 * j), m, "cell", root, .006)
    R.box((.5, .02, .22), (0, -.32, 1.52), M["screen"], "screen", root, .01)
    R.box((1.35, .75, .04), (0, .05, 1.72), M["dark"], "roof", root, .01)
    sp = R.box((1.3, .7, .03), (0, .05, 1.8), M["solar"], "solar", root, .005); sp.rotation_euler = (math.radians(-12), 0, 0)
    R.cyl(.012, .55, (.5, .2, 2.05), M["dark"], 12, "antenna", root); R.cyl(.025, .05, (.5, .2, 2.34), M["volt"], 12, "ant_tip", root)
    for k in range(6): R.cyl(.035, .06, (-.45 + .18 * k, -.3, .2), M["volt"], 20, "port", root).rotation_euler = (math.pi / 2, 0, 0)
    R.box((.9, .02, .08), (0, -.31, 1.36), M["led"], "logo_bar", root, .01)
    return root

# ---------------------------------------------------------------- rail "lego" (spine bentang) & kabel energi
def build_rail(M, a, b, z, name="RAIL", studs=True):
    a, b = Vector(a), Vector(b); d = b - a; L = d.length; mid = (a + b) / 2
    o = R.box((L, .12, .08), (mid.x, mid.y, z), M["alu"], name, None, .01); o.rotation_euler = (0, 0, math.atan2(d.y, d.x))
    if studs:
        n = int(L / .25)
        for i in range(n):
            p = a + d * ((i + .5) / n); R.cyl(.02, .02, (p.x, p.y, z + .05), M["white"], 16, "rstud")
    return o

def cable(M, pts, name="CABLE", glow=True, r=.018):
    return R.tube_sweep(pts, [r] * len(pts), M["cable"] if glow else M["cablek"], name, ring=10)

def sag(a, b, n=14, droop=.25):
    a, b = Vector(a), Vector(b); return [tuple(a.lerp(b, t) - Vector((0, 0, droop * math.sin(math.pi * t)))) for t in [i / n for i in range(n + 1)]]

# ---------------------------------------------------------------- impor aset Sketchfab
def imp(key, height, loc=(0, 0, 0), rotz=0., axis="z"):
    before = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(SKF, key, "scene.gltf"))
    new = [o for o in bpy.context.scene.objects if o not in before]
    root = bpy.data.objects.new(key, None); bpy.context.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    size = hi - lo; s = height / {"z": size.z, "x": size.x, "y": size.y, "max": max(size)}[axis]; c = (lo + hi) / 2
    root.scale = (s, s, s); root.rotation_euler = (0, 0, rotz)
    off = Vector((c.x * s, c.y * s, 0)); off.rotate(root.rotation_euler)
    root.location = Vector(loc) - off - Vector((0, 0, lo.z * s))
    return root

# ---------------------------------------------------------------- terrain sungai
def terrain(M, W, Lx, depth=1.0, bank=.5, Ly=60, res=(120, 90), name="terrain", wave=.12):
    """Grid medan dengan alur sungai selebar W sepanjang sumbu X (lembah di |y| < W/2)."""
    bm = bmesh.new(); nx, ny = res; rnd = random.Random(4); grid = []
    for i in range(nx + 1):
        row = []
        for j in range(ny + 1):
            x = -Lx / 2 + Lx * i / nx; y = -Ly / 2 + Ly * j / ny
            yy = abs(y + wave * W * math.sin(x / 9)); edge = W / 2
            if yy < edge * .8: z = -depth
            elif yy < edge * 1.25: t = (yy - edge * .8) / (edge * .45); z = -depth + (depth + bank) * (3 * t * t - 2 * t * t * t)
            else: z = bank + .25 * math.sin(x * .17 + y * .11) * min(1, (yy - edge * 1.25) / 6)
            row.append(bm.verts.new((x, y, z + rnd.uniform(-.03, .03))))
        grid.append(row)
    for i in range(nx):
        for j in range(ny): bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    # material berdasar ketinggian: tanah di tebing/dasar, rumput di atas
    m = bpy.data.materials.new("terrainM"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); ramp = nt.nodes.new("ShaderNodeValToRGB")
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = bank - .35; mr.inputs[2].default_value = bank + .05
    nt.links.new(geo.outputs["Position"], sep.inputs[0]); nt.links.new(sep.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], ramp.inputs[0])
    ramp.color_ramp.elements[0].color = R.rgb("#6B5236"); ramp.color_ramp.elements[1].color = R.rgb("#4E8F3A")
    nt.links.new(ramp.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .92
    o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o

def water_plane(M, x0, x1, W, z, wave=.12, name="water"):
    bm = bmesh.new(); n = 80; rows = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; yc = -wave * W * math.sin(x / 9)
        rows.append([bm.verts.new((x, yc + s * W * .62, z)) for s in (-1, 1)])
    for a, b in zip(rows, rows[1:]): bm.faces.new((a[0], b[0], b[1], a[1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.data.materials.append(M["water"])
    sub = o.modifiers.new("sub", "SUBSURF"); sub.levels = sub.render_levels = 3; sub.subdivision_type = "SIMPLE"
    tex = bpy.data.textures.new("ripple", "CLOUDS"); tex.noise_scale = .9
    d = o.modifiers.new("disp", "DISPLACE"); d.texture = tex; d.strength = .035
    return o

def env_light(day=True):
    sc = bpy.context.scene; w = sc.world; bg = w.node_tree.nodes["Background"]
    if day:
        bg.inputs[0].default_value = R.rgb("#BFDCF5"); bg.inputs[1].default_value = .9
        bpy.ops.object.light_add(type="SUN"); s = bpy.context.object; s.data.energy = 3.6; s.data.color = R.rgb("#FFF1D6")[:3]
        s.rotation_euler = (math.radians(48), 0, math.radians(-35)); s.data.angle = math.radians(2)
    else:
        bg.inputs[0].default_value = R.rgb("#1B2A4A"); bg.inputs[1].default_value = .35
        bpy.ops.object.light_add(type="SUN"); s = bpy.context.object; s.data.energy = 1.4; s.data.color = R.rgb("#FF9A5A")[:3]; s.rotation_euler = (math.radians(80), 0, math.radians(-120))

def setup(engine, res, transparent=False, samples=96):
    R.scene_setup("CYCLES" if engine == "C" else "EEVEE", res, samples)
    sc = bpy.context.scene; sc.render.film_transparent = transparent
    try: sc.eevee.use_raytracing = True
    except Exception: pass


def rocks(M, n, x0, x1, ys, seed=3):
    """Batu prosedural kecil di tepian (icosphere + displace)."""
    rnd = random.Random(seed); m = R.mat("rockM", "#8C8A84", 0, .85)
    tex = bpy.data.textures.get("rockn") or bpy.data.textures.new("rockn", "VORONOI")
    for i in range(n):
        y = rnd.choice(ys) + rnd.uniform(-.6, .6); s = rnd.uniform(.25, .7)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=s, location=(rnd.uniform(x0, x1), y, rnd.uniform(-.2, .25)))
        o = bpy.context.object; o.scale = (1, rnd.uniform(.7, 1.1), rnd.uniform(.45, .7)); o.rotation_euler = (0, 0, rnd.uniform(0, 6))
        d = o.modifiers.new("d", "DISPLACE"); d.texture = tex; d.strength = s * .35; o.data.materials.append(m)

def paddies(M, x0, x1, y0, y1, plot=7.0, seed=2):
    """Sawah prosedural: petak tergenang + pematang + barisan rumpun padi (array)."""
    rnd = random.Random(seed); pw = R.mat("paddyw", "#5E8F6A", 0, .08); dike = R.mat("dike", "#6F8C3E", 0, .9)
    rice = R.mat("rice", "#7DBA3A", 0, .7)
    bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=.07, radius2=.0, depth=.38, location=(0, 0, -100)); proto = bpy.context.object; proto.data.materials.append(rice)
    x = x0
    while x < x1 - 1:
        y = y0
        while y < y1 - 1:
            w = min(plot, x1 - x); h = min(plot * rnd.uniform(.7, 1.2), y1 - y)
            R.box((w, h, .05), (x + w / 2, y + h / 2, -.06), pw, "paddy")
            for dx, dy, sx, sy in ((w / 2, 0, w, .25), (w / 2, h, w, .25), (0, h / 2, .25, h), (w, h / 2, .25, h)):
                R.box((sx, sy, .16), (x + dx, y + dy, .02), dike, "dike")
            c = proto.copy(); c.data = proto.data; bpy.context.collection.objects.link(c); c.location = (x + .35, y + .35, .1)
            a1 = c.modifiers.new("ax", "ARRAY"); a1.count = max(1, int((w - .7) / .35)); a1.relative_offset_displace = (0, 0, 0); a1.use_relative_offset = False; a1.use_constant_offset = True; a1.constant_offset_displace = (.35, 0, 0)
            a2 = c.modifiers.new("ay", "ARRAY"); a2.count = max(1, int((h - .7) / .35)); a2.use_relative_offset = False; a2.use_constant_offset = True; a2.constant_offset_displace = (0, .35, 0)
            y += h
        x += plot

# ---------------------------------------------------------------- SCENE: sungai lebar, pod paralel melintang
def scene_wide(M, day=True, n=6):
    W = 24.0
    terrain(M, W, 120, depth=1.8, bank=.7, Ly=100, res=(150, 120), wave=.03)
    water_plane(M, -60, 60, W, -.12, wave=.03)
    # rail bentang (sling cable) melintang + pod tergantung di bawah air
    x0 = 0.0; ys = [(-W / 2 + 2.6) + i * (W - 5.2) / (n - 1) for i in range(n)]
    for side in (-1, 1):   # tiang angkur di kedua tebing
        R.cyl(.08, 2.2, (x0 - .6, side * (W / 2 + 2.2), 1.6), M["alu"], 16, "anchor")
        R.cyl(.08, 2.2, (x0 + .6, side * (W / 2 + 2.2), 1.6), M["alu"], 16, "anchor")
    for xo in (-.6, .6): R.tube_sweep(sag((x0 + xo, -(W / 2 + 2.2), 2.6), (x0 + xo, W / 2 + 2.2, 2.6), 24, .55), [.012] * 25, M["alu"], "sling", ring=6)
    pods = []
    for i, y in enumerate(ys):
        p = build_pod(M, f"POD{i}", (x0, y, -.75)); p.scale = (1.8, 1.8, 1.8); pods.append(p)
        zt = 2.6 - .55 * math.sin(math.pi * (y + W / 2 + 2.2) / (W + 4.4))
        for xo in (-.5, .5): R.tube_sweep([(x0 + xo, y, zt), (x0 + xo, y, -.25)], [.01, .01], M["alu"], "hang", ring=6)
        R.cyl(.12, .25, (x0, y, .05), M["volt"], 24, "buoy")          # pelampung penanda kuning
    # kabel paralel: tiap pod -> trunk di sepanjang sling -> hub
    trunk = sag((x0 - .9, -(W / 2 + 2.2), 2.4), (x0 - .9, W / 2 + 2.2, 2.4), 24, .5)
    cable(M, trunk, "trunk")
    for y in ys:
        zt = 2.4 - .5 * math.sin(math.pi * (y + W / 2 + 2.2) / (W + 4.4)); cable(M, [(x0 - .9, y, zt), (x0 - .4, y, .9), (x0 + .26, y, -.2)], "drop", r=.012)
    hub = build_hub(M, "HUB", (x0 - 3.2, W / 2 + 6.5, .75), math.radians(180)); hub.scale = (1.35, 1.35, 1.35)
    cable(M, [(x0 - .9, W / 2 + 2.2, 2.4), (x0 - 2, W / 2 + 4.5, 1.2), (x0 - 3.2, W / 2 + 6.2, .9)], "to_hub")
    # lingkungan
    for k, (x, y, rz) in enumerate([(-8, W / 2 + 11, .3), (4, W / 2 + 13, -.4), (12, W / 2 + 9, 2.8)]): imp("bamboohouse" if k % 2 == 0 else "idhouse", 4.2, (x, y, .75), rz)
    for x, y, h in [(-14, W / 2 + 5, 10), (-36, -(W / 2 + 6), 11), (16, -(W / 2 + 7), 9), (22, W / 2 + 6, 11), (-26, W / 2 + 14, 12), (8, -(W / 2 + 12), 10)]: imp("coconut", h, (x, y, .75), x)
    imp("tree", 6, (-30, -(W / 2 + 14), .75), .4); imp("tree", 7, (28, W / 2 + 18, .75), 2.0); imp("tree", 5.5, (-18, W / 2 + 16, .75), 1.0)
    rocks(M, 70, -40, 40, [-(W / 2) - .3, W / 2 + .3])
    for x, y in [(-4, W / 2 + .6), (3.5, -(W / 2 + .4)), (11, W / 2 + .5), (-10, -(W / 2 + .5))]: imp("reeds", 1.1, (x, y, .3), x)
    for x in (-3.2 + 6, -3.2 + 14): imp("pole", 7, (x, W / 2 + 7.5, .75), 0)
    env_light(day)
    return pods, hub

# ---------------------------------------------------------------- SCENE: saluran irigasi sempit, pod seri memanjang
def scene_canal(M, day=True, n=7, spacing=4.2):
    Wc = 1.3; L = 80
    # tanah sawah datar
    for sgn in (-1, 1): R.box((L, 25, .4), (0, sgn * (Wc / 2 + .15 + 12.5), -.2 - .001), M["grass"], "ground")
    R.box((L, Wc + .3, .4), (0, 0, -1.2), M["concrete"], "under")
    # saluran beton (U-ditch)
    R.box((L, Wc, .08), (0, 0, -.95), M["concrete"], "canal_bed")
    for s in (-1, 1): R.box((L, .15, 1.0), (0, s * (Wc / 2 + .075), -.45), M["concrete"], "canal_wall")
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -.25)); wtr = bpy.context.object; wtr.scale = (L, Wc, 1); wtr.data.materials.append(M["water"])
    sub = wtr.modifiers.new("sub", "SUBSURF"); sub.levels = sub.render_levels = 4; sub.subdivision_type = "SIMPLE"
    tex = bpy.data.textures.new("ripple2", "CLOUDS"); tex.noise_scale = .5; d = wtr.modifiers.new("disp", "DISPLACE"); d.texture = tex; d.strength = .025
    pods = []
    for i in range(n):
        x = -spacing * (n - 1) / 2 + i * spacing
        R.box((.12, Wc + .5, .08), (x, 0, .06), M["alu"], "crossbar", None, .01)            # palang "lego" di atas saluran
        kind = ("pod", "twin", "att")[i % 3]
        if kind == "pod":
            p = build_pod(M, f"POD{i}", (x, 0, -.44)); p.scale = (.85, .85, .85); pods.append(p)
            R.tube_sweep([(x, 0, .06), (x, 0, -.25)], [.012, .012], M["alu"], "hang", ring=6)
        elif kind == "twin":
            p = build_twinprop(M, f"TWIN{i}", (x, 0, -.45), span=Wc + .5); pods.append(p)
        else:
            p = build_attached(M, f"ATT{i}", (x, 0, -.5), span=Wc + .5); p.scale = (.95, .95, .95); pods.append(p)
    # kabel seri daisy-chain sepanjang tepi saluran -> hub kecil di ujung
    pts = [(-spacing * (n - 1) / 2 - 1, Wc / 2 + .35, .08)] + [(-spacing * (n - 1) / 2 + i * spacing, Wc / 2 + .35, .08) for i in range(n)] + [(spacing * (n - 1) / 2 + 3.5, Wc / 2 + 1.6, .2)]
    cable(M, pts, "series")
    for i in range(n): x = -spacing * (n - 1) / 2 + i * spacing; cable(M, [(x, Wc / 2 + .35, .08), (x, .25, .08)], "tap", r=.01)
    hub = build_hub(M, "HUB", (spacing * (n - 1) / 2 + 4.3, Wc / 2 + 2.4, 0), math.radians(200)); hub.scale = (.8, .8, .8)
    # sawah, rumah, pohon, tiang
    paddies(M, -38, 38, Wc / 2 + 1.2, 16); paddies(M, -38, 38, -16, -(Wc / 2 + 1.2), seed=7)
    imp("bamboohouse", 3.6, (spacing * (n - 1) / 2 + 9, 6, 0), 3.4); imp("idhouse", 3.8, (-24, 20, 0), .2)
    for x, y, h in [(-34, 6, 10), (36, -6, 11), (30, 18, 9), (-30, -18, 12)]: imp("coconut", h, (x, y, 0), x)
    imp("pole", 6.5, (spacing * (n - 1) / 2 + 6.5, 3.5, 0), 0)
    for x in (-30, -15, 0, 15, 30): imp("grass", .45, (x, Wc / 2 + .9, 0), x); imp("grass", .45, (x + 6, -(Wc / 2 + .9), 0), x)
    env_light(day)
    return pods, hub

def cam(loc, tgt, lens=35):
    bpy.ops.object.camera_add(location=loc); c = bpy.context.object; c.data.lens = lens
    c.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.camera = c; return c

def anim_cam(c, keys, frames):
    t = empty("tgt"); tr = c.constraints.new("TRACK_TO"); tr.target = t; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
    for f, p, q in keys:
        c.location = p; c.keyframe_insert("location", frame=f); t.location = q; t.keyframe_insert("location", frame=f)
    sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, frames

def spin_rotors(pods, frames, turns=3):
    for p in pods:
      for r in [o for o in p.children if o.name.startswith("ROTOR")]:
        r.rotation_euler = (0, 0, 0); r.keyframe_insert("rotation_euler", frame=1)
        r.rotation_euler = (turns * 2 * math.pi, 0, 0); r.keyframe_insert("rotation_euler", frame=frames)
        try:
            for layer in r.animation_data.action.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags:
                        for fc in cb.fcurves:
                            for k in fc.keyframe_points: k.interpolation = "LINEAR"
        except Exception:
            for fc in r.animation_data.action.fcurves:
                for k in fc.keyframe_points: k.interpolation = "LINEAR"

def seq(name):
    d = f"{OUT}/{name}"; os.makedirs(d, exist_ok=True); bpy.context.scene.render.filepath = f"{d}/f_"; bpy.ops.render.render(animation=True); print("[v2]", name, "done")

# ================================================================ JOBS
if __name__ == "__main__" and "pod" in JOBS:
    R.reset(); setup("C", (1800, 1200), True); M = mats(); build_pod(M); R.lights()
    cam((1.75, -1.75, .75), (.12, 0, .02), 48); R.render(f"{OUT}/v2_pod.png")
if __name__ == "__main__" and "attached" in JOBS:
    R.reset(); setup("C", (1800, 1200), True); M = mats(); build_attached(M); R.lights()
    cam((-1.6, -2.6, 1.5), (0, -.1, .2), 50); R.render(f"{OUT}/v2_attached.png")
if __name__ == "__main__" and "twinprop" in JOBS:
    R.reset(); setup("C", (1800, 1200), True); M = mats(); build_twinprop(M); R.lights()
    cam((2.1, -2.0, 1.15), (0, 0, .15), 46); R.render(f"{OUT}/v2_twinprop.png")
if __name__ == "__main__" and "hub" in JOBS:
    R.reset(); setup("C", (1400, 1600), True); M = mats(); build_hub(M); R.lights()
    cam((1.6, -3.4, 1.9), (0, 0, 1.05), 45); R.render(f"{OUT}/v2_hub.png")
if __name__ == "__main__" and "lego" in JOBS:
    # konsep bongkar-pasang: rail ber-stud, 3 pod terpasang, 1 pod melayang hendak "klik", + hub kecil
    R.reset(); setup("C", (2400, 1350), True); M = mats()
    build_rail(M, (-2.6, 0, 0), (2.6, 0, 0), .3)
    for i, x in enumerate((-1.8, -.6, .6)):
        p = build_pod(M, f"P{i}", (x, 0, 0)); p.rotation_euler = (0, 0, math.pi / 2)
    p = build_pod(M, "P3", (1.8, 0, .75), led=0); p.rotation_euler = (0, 0, math.pi / 2)
    for i, x in enumerate((-1.8, -.6, .6, 1.8)): cable(M, sag((x, .0, .37), (x + 1.2 if i < 3 else 3.5, 0, .37), 8, .04), "link", r=.014)
    build_hub(M, "HUB", (3.8, .4, -.25), math.radians(-20)).scale = (.55, .55, .55)
    R.lights(); cam((.2, -7.4, 2.7), (.9, 0, .1), 34); R.render(f"{OUT}/v2_lego.png")
if __name__ == "__main__" and "wide" in JOBS:
    R.reset(); setup("C", (2400, 1350), samples=128); M = mats(); scene_wide(M, True)
    cam((-22, -24, 12), (0, 2, -.2), 30); R.render(f"{OUT}/v2_river_wide.png")
    bpy.context.scene.camera.location = (-7.5, -9.5, 1.6); c = bpy.context.scene.camera
    c.rotation_euler = (Vector((0, -3, -.5)) - c.location).to_track_quat("-Z", "Y").to_euler(); R.render(f"{OUT}/v2_river_wide_close.png")
if __name__ == "__main__" and "wide_dusk" in JOBS:
    R.reset(); setup("C", (2400, 1350), samples=128); M = mats(); scene_wide(M, False)
    cam((-22, -24, 12), (0, 2, -.2), 30); R.render(f"{OUT}/v2_river_wide_dusk.png")
if __name__ == "__main__" and "canal" in JOBS:
    R.reset(); setup("C", (2400, 1350), samples=128); M = mats(); scene_canal(M, True)
    cam((-19, -7.5, 5.8), (2, 0, -.3), 32); R.render(f"{OUT}/v2_canal_series.png")
    c = bpy.context.scene.camera; c.location = (-6.5, -2.2, .9); c.rotation_euler = (Vector((-2, 0, -.45)) - c.location).to_track_quat("-Z", "Y").to_euler()
    R.render(f"{OUT}/v2_canal_close.png")
if __name__ == "__main__" and "pod_turn" in JOBS:
    R.reset(); setup("E", (900, 900), True); M = mats(); root = build_pod(M); R.lights()
    cam((1.75, -1.75, .75), (.12, 0, .02), 48); spin_rotors([root], 72, 2)
    root.rotation_euler = (0, 0, 0); root.keyframe_insert("rotation_euler", frame=1); root.rotation_euler = (0, 0, 2 * math.pi); root.keyframe_insert("rotation_euler", frame=73)
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, 72; seq("v2_pod_turn")
if __name__ == "__main__" and "fly_wide" in JOBS:
    R.reset(); setup("E", (1280, 720)); M = mats(); pods, hub = scene_wide(M, True); c = cam((-30, -30, 14), (0, 0, 0), 28)
    anim_cam(c, [(1, (-34, -26, 15), (0, 0, -.3)), (70, (-9, -10, 3.2), (0, 0, -.4)), (130, (-2.5, -1.2, .35), (0, 2, -.45)), (180, (2, 14, 4.5), (-3.2, 15.5, 1.2))], 180)
    spin_rotors(pods, 180, 6); seq("v2_fly_wide")
if __name__ == "__main__" and "fly_canal" in JOBS:
    R.reset(); setup("E", (1280, 720)); M = mats(); pods, hub = scene_canal(M, True); c = cam((-30, -12, 8), (0, 0, 0), 30)
    anim_cam(c, [(1, (-34, -14, 9), (0, 0, -.3)), (80, (-15, -2.6, 1.6), (0, 0, -.5)), (140, (4, -2.4, 1.2), (14, 0, -.4)), (180, (19, -4.5, 3.2), (17, 3.5, 1))], 180)
    spin_rotors(pods, 180, 6); seq("v2_fly_canal")
if __name__ == "__main__" and "assembly" in JOBS:
    # animasi plug-and-play: pod turun ke rail, cincin LED menyala setelah "klik"
    R.reset(); setup("E", (1280, 720), True); M = mats()
    build_rail(M, (-2.6, 0, 0), (2.6, 0, 0), .3)
    pods = []
    for i, x in enumerate((-1.8, -.6, .6, 1.8)):
        p = build_pod(M, f"P{i}", (x, 0, 0), led=1); p.rotation_euler = (0, 0, math.pi / 2); pods.append(p)
        f0 = 1 + i * 22; p.location.z = -1.5; p.keyframe_insert("location", frame=f0); p.location.z = 0; p.keyframe_insert("location", frame=f0 + 18)
    build_hub(M, "HUB", (3.8, .4, -.25), math.radians(-20)).scale = (.55, .55, .55)
    R.lights(); cam((.4, -6.6, 1.5), (.9, 0, -.25), 34); bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, 120
    spin_rotors(pods, 120, 3); seq("v2_assembly")
if __name__ == "__main__" and "glb" in JOBS:
    R.reset(); M = mats(); build_pod(M)
    for o in bpy.data.objects:
        if o.type == "MESH" and o.modifiers:
            bpy.context.view_layer.objects.active = o
            for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.ops.export_scene.gltf(filepath=f"{OUT}/roever_pod.glb", export_format="GLB", export_apply=True, export_yup=True)
    print("[v2] glb", os.path.getsize(f"{OUT}/roever_pod.glb"))
