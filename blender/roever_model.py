"""ROEVER — model parametrik 3D modul PLTMH vertikal (Blender 5.x CLI).

blender -b --factory-startup -P blender/roever_model.py -- <out_dir> [hero exploded array runner turntable]

Semua dimensi dalam meter (DIM). Revisi = ubah konstanta lalu jalankan ulang.
"""
import bpy, bmesh, math, sys, os
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "renders")
JOBS = argv[1:] or ["hero", "exploded", "array", "runner", "turntable"]
os.makedirs(OUT, exist_ok=True)

DIM = dict(
    frame_w=0.62, frame_h=0.34, drum_r=0.29, drum_h=0.30,      # rumah turbin (drum baja bekas)
    scroll_R=0.24, scroll_r0=0.085, inlet_len=0.55,             # rumah keong + pipa masuk
    draft_r1=0.075, draft_r2=0.12, draft_h=0.32,                # pipa isap
    shaft_r=0.022, shaft_h=0.30, gen_r=0.17, gen_h=0.24,        # poros + generator PMG
    runner_r=0.12, blades=13, guide_vanes=16,
)

# ---------- palet (sama dengan web: css/tokens) ----------
HEX = dict(ink="#0B1B2B", steel="#8A97A6", drum="#2E5C6E", pvc="#E8EEF3", water="#22D3EE",
           energy="#FACC15", gen="#14324A", rust="#9C5B3A", resin="#F2B33D", black="#111820")

def rgb(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return [((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92 for x in c] + [1]

def mat(name, col, metal=0., rough=.4, emit=0., alpha=1., coat=0.):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = rgb(HEX.get(col, col))
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if "Coat Weight" in b.inputs: b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = rgb(HEX.get(col, col))
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        if hasattr(m, "surface_render_method"): m.surface_render_method = "BLENDED"
    return m

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def link(ob, m=None, parent=None):
    if m: ob.data.materials.append(m)
    if parent: ob.parent = parent
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def cyl(r, h, loc, m, verts=48, name="cyl", parent=None, r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=h, location=loc)
    o = bpy.context.object; o.name = name
    return link(o, m, parent)

def box(size, loc, m, name="box", parent=None, bevel=0.):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.scale = size; o.name = name
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        md = o.modifiers.new("bv", "BEVEL"); md.width = bevel; md.segments = 3
    return link(o, m, parent)

def tube_sweep(pts, radii, m, name="sweep", ring=28, parent=None):
    """Sweep lingkaran sepanjang poliline pts dengan jari-jari radii (mesh manual)."""
    bm = bmesh.new(); rings = []
    for i, p in enumerate(pts):
        p = Vector(p)
        t = (Vector(pts[min(i+1, len(pts)-1)]) - Vector(pts[max(i-1, 0)])).normalized()
        up = Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))
        n1 = t.cross(up).normalized(); n2 = t.cross(n1).normalized()
        rings.append([bm.verts.new(p + radii[i] * (math.cos(a) * n1 + math.sin(a) * n2))
                      for a in [2 * math.pi * k / ring for k in range(ring)]])
    for a, b in zip(rings, rings[1:]):
        for k in range(ring):
            bm.faces.new((a[k], a[(k+1) % ring], b[(k+1) % ring], b[k]))
    bm.faces.new(rings[-1][::-1])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    return link(o, m, parent)

def blade_surface(name, m, r_in, r_out, z0, z1, wrap, n=10, thick=.006, parent=None, rot=0.):
    """Sudu melengkung: permukaan (r,z) -> sudut theta terpuntir, lalu solidify."""
    bm = bmesh.new(); grid = []
    for i in range(n + 1):
        u = i / n; row = []
        for j in range(n + 1):
            v = j / n
            r = r_in + (r_out - r_in) * u * (1 - .35 * v)
            z = z0 + (z1 - z0) * v
            th = rot + wrap * (u ** 1.4) + .5 * wrap * v
            row.append(bm.verts.new((r * math.cos(th), r * math.sin(th), z)))
        grid.append(row)
    for i in range(n):
        for j in range(n):
            bm.faces.new((grid[i][j], grid[i+1][j], grid[i+1][j+1], grid[i][j+1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    s = o.modifiers.new("sol", "SOLIDIFY"); s.thickness = thick
    return link(o, m, parent)

# ---------------------------------------------------------------------------
def build_runner(M, parent=None, z=0.):
    root = bpy.data.objects.new("RUNNER", None); bpy.context.collection.objects.link(root)
    root.location = (0, 0, z); root.parent = parent
    cyl(.045, .07, (0, 0, .02), M["resin"], name="hub", parent=root, r2=.03)
    cyl(DIM["runner_r"], .012, (0, 0, .06), M["resin"], name="crown", parent=root)
    cyl(DIM["runner_r"] * .78, .01, (0, 0, -.035), M["resin"], name="band", parent=root, r2=DIM["runner_r"] * .7)
    for k in range(DIM["blades"]):
        blade_surface(f"blade{k}", M["resin"], .045, DIM["runner_r"], .055, -.03, .9,
                      parent=root, rot=2 * math.pi * k / DIM["blades"])
    return root

def build_module(M, name="ROEVER", loc=(0, 0, 0), explode=0.):
    """explode>0 memisahkan komponen secara vertikal (tampilan teardown)."""
    root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(root)
    root.location = loc
    e = explode
    fh = DIM["frame_h"]
    # rangka besi siku bekas
    w = DIM["frame_w"] / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((.04, .04, fh), (sx * w, sy * w, fh / 2), M["rust"], "post", root, .003)
    for z in (.02, fh - .02):
        for sx in (-1, 1):
            box((.04, 2 * w + .04, .04), (sx * w, 0, z), M["rust"], "rail", root, .003)
            box((2 * w + .04, .04, .04), (0, sx * w, z), M["rust"], "rail", root, .003)
    box((2 * w + .1, 2 * w + .1, .03), (0, 0, -.015), M["ink"], "skid", root, .006)
    # pipa isap (draft tube) di bawah, menembus ke saluran buang
    zt = fh + .02
    cyl(DIM["draft_r1"], DIM["draft_h"], (0, 0, zt - DIM["draft_h"] / 2 + .05), M["pvc"],
        name="draft", parent=root, r2=None)
    # rumah turbin dari drum bekas
    zc = zt + DIM["drum_h"] / 2 + e * .4
    cyl(DIM["drum_r"] * .62, DIM["drum_h"], (0, 0, zc), M["drum"], 64, "casing", root)
    for dz in (-.11, 0, .11):   # rib drum
        cyl(DIM["drum_r"] * .64, .018, (0, 0, zc + dz), M["drum"], 64, "rib", root)
    # rumah keong (scroll) — spiral jari-jari mengecil
    pts, rad = [], []
    for i in range(60):
        a = math.radians(i * 5.5)
        R = DIM["scroll_R"] - .03 * i / 60
        pts.append((R * math.cos(a), R * math.sin(a), zc - .04))
        rad.append(DIM["scroll_r0"] * (1 - .62 * i / 60))
    # pipa masuk tangensial
    inlet = [(DIM["scroll_R"] + 0, -DIM["inlet_len"] * t, zc - .04) for t in (1, .66, .33, .05)]
    tube_sweep(inlet + pts, [DIM["scroll_r0"]] * 4 + rad, M["drum"], "scroll", parent=root)
    cyl(DIM["scroll_r0"] * 1.25, .03, (DIM["scroll_R"], -DIM["inlet_len"], zc - .04), M["steel"],
        name="flange_in", parent=root).rotation_euler = (math.pi / 2, 0, 0)
    # sudu pengarah (guide vanes) — terlihat saat explode
    gv = bpy.data.objects.new("GUIDE", None); bpy.context.collection.objects.link(gv); gv.parent = root
    gv.location = (0, 0, zc + e * .25)
    for k in range(DIM["guide_vanes"]):
        a = 2 * math.pi * k / DIM["guide_vanes"]
        o = box((.05, .006, .06), (.15 * math.cos(a), .15 * math.sin(a), 0), M["resin"], "vane", gv)
        o.rotation_euler = (0, 0, a + .7)
    build_runner(M, root, zc + e * .55)
    # tutup atas + kopling berpelindung + poros
    zl = zc + DIM["drum_h"] / 2 + .01 + e * .8
    cyl(DIM["drum_r"] * .66, .025, (0, 0, zl), M["steel"], 64, "lid", root)
    zs = zl + DIM["shaft_h"] / 2 + e * .2
    cyl(DIM["shaft_r"], DIM["shaft_h"], (0, 0, zs), M["steel"], 24, "shaft", root)
    guard = cyl(.075, .16, (0, 0, zs), M["glass"], 32, "guard", root)
    for k in range(6):
        a = 2 * math.pi * k / 6
        box((.008, .008, .16), (.075 * math.cos(a), .075 * math.sin(a), zs), M["steel"], "cage", root)
    # generator PMG dengan sirip
    zg = zl + DIM["shaft_h"] + DIM["gen_h"] / 2 + e * .5
    cyl(DIM["gen_r"], DIM["gen_h"], (0, 0, zg), M["gen"], 64, "generator", root)
    for k in range(24):
        a = 2 * math.pi * k / 24
        box((.012, .03, DIM["gen_h"] * .8), (DIM["gen_r"] * math.cos(a), DIM["gen_r"] * math.sin(a), zg),
            M["gen"], "fin", root).rotation_euler = (0, 0, a)
    cyl(DIM["gen_r"] * .9, .03, (0, 0, zg + DIM["gen_h"] / 2 + .01), M["steel"], 64, "gen_cap", root)
    cyl(DIM["gen_r"] * 1.01, .02, (0, 0, zg + DIM["gen_h"] * .15), M["water"], 64, "ring_glow", root)
    # panel AIoT (ESP32 + LoRa) di sisi rangka
    px, pz = w + .1 + e * .3, zt + .25
    box((.04, .22, .28), (px, 0, pz), M["pvc"], "panel", root, .01)
    box((.006, .17, .1), (px + .022, 0, pz + .05), M["screen"], "screen", root)
    for i, c in enumerate(("water", "energy", "ok")):
        cyl(.009, .01, (px + .022, -.06 + .06 * i, pz - .07), M[c], 16, "led", root).rotation_euler = (0, math.pi / 2, 0)
    cyl(.006, .22, (px, .08, pz + .25), M["black"], 12, "antenna", root)
    cyl(.012, .03, (px, .08, pz + .37), M["energy"], 12, "antenna_tip", root)
    return root

def scene_setup(engine="CYCLES", res=(1600, 1600), samples=96):
    sc = bpy.context.scene
    if engine == "CYCLES":
        sc.render.engine = "CYCLES"
        try:
            pr = bpy.context.preferences.addons["cycles"].preferences
            for dev in ("OPTIX", "CUDA"):
                try:
                    pr.compute_device_type = dev; pr.get_devices()
                    for d in pr.devices: d.use = True
                    sc.cycles.device = "GPU"; break
                except Exception: pass
        except Exception: pass
        sc.cycles.samples = samples; sc.cycles.use_denoising = True
    else:
        for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
            try: sc.render.engine = e; break
            except Exception: pass
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = -0.2
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = rgb("#C9DCEB"); bg.inputs[1].default_value = .55

def lights():
    def area(name, loc, energy, size, col="#FFFFFF", rot=None):
        bpy.ops.object.light_add(type="AREA", location=loc)
        l = bpy.context.object; l.name = name; l.data.energy = energy; l.data.size = size
        l.data.color = rgb(col)[:3]
        d = Vector((0, 0, .5)) - Vector(loc); l.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    area("key", (2.2, -2.4, 2.8), 650, 2.5)
    area("fill", (-2.6, -1.2, 1.4), 220, 3, "#DCEBFF")
    area("rim", (-.6, 2.8, 2.2), 520, 1.5, "#22D3EE")

def camera(target=(0, 0, .55), dist=3.0, elev=18, azim=-38, lens=50, ortho=None):
    a, e = math.radians(azim), math.radians(elev)
    loc = Vector(target) + dist * Vector((math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)))
    bpy.ops.object.camera_add(location=loc)
    c = bpy.context.object; c.data.lens = lens
    if ortho: c.data.type = "ORTHO"; c.data.ortho_scale = ortho
    c.rotation_euler = (Vector(target) - loc).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = c
    return c

def materials():
    return dict(
        ink=mat("ink", "ink", .2, .6), steel=mat("steel", "steel", 1., .28),
        drum=mat("drum", "drum", .55, .42, coat=.4), pvc=mat("pvc", "pvc", 0, .35),
        gen=mat("gen", "gen", .6, .35, coat=.5), rust=mat("rust", "rust", .7, .55),
        resin=mat("resin", "resin", 0, .25, coat=.6), water=mat("waterE", "water", 0, .2, emit=4),
        energy=mat("energyE", "energy", 0, .2, emit=5), ok=mat("okE", "#22C55E", 0, .2, emit=4),
        black=mat("black", "black", .1, .5), screen=mat("screen", "water", 0, .1, emit=1.6),
        glass=mat("glass", "#DDF4FF", 0, .05, alpha=.25),
    )

def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("[roever] wrote", path)

# ---------------------------------------------------------------------------
if __name__ == "__main__" and "hero" in JOBS:
    reset(); scene_setup(); M = materials(); build_module(M); lights()
    camera(dist=3.1, elev=16, azim=-35, lens=55); render(f"{OUT}/roever_hero.png")
if __name__ == "__main__" and "exploded" in JOBS:
    reset(); scene_setup(res=(1400, 2000)); M = materials(); build_module(M, explode=.5); lights()
    camera(target=(0, 0, .95), dist=4.4, elev=12, azim=-30, lens=55); render(f"{OUT}/roever_exploded.png")
if __name__ == "__main__" and "array" in JOBS:
    reset(); scene_setup(res=(2400, 1350)); M = materials()
    for i in range(3): build_module(M, f"M{i}", (i * 1.05 - 1.05, 0, 0))
    # header pipa paralel
    tube_sweep([(-1.9, -.55, .47), (1.9, -.55, .47)], [.09, .09], M["pvc"], "header")
    lights(); camera(target=(0, 0, .5), dist=5.4, elev=20, azim=-28, lens=45)
    render(f"{OUT}/roever_array.png")
if __name__ == "__main__" and "runner" in JOBS:
    reset(); scene_setup(res=(1200, 1200)); M = materials(); build_runner(M); lights()
    camera(target=(0, 0, .01), dist=.95, elev=-14, azim=-20, lens=60); render(f"{OUT}/roever_runner.png")
if __name__ == "__main__" and "turntable" in JOBS:
    reset(); scene_setup("EEVEE", (900, 900)); M = materials(); root = build_module(M); lights()
    camera(dist=3.1, elev=14, azim=-35, lens=55)
    sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, 72
    root.rotation_euler = (0, 0, 0); root.keyframe_insert("rotation_euler", frame=1)
    root.rotation_euler = (0, 0, 2 * math.pi); root.keyframe_insert("rotation_euler", frame=73)
    for fc in getattr(root.animation_data.action, "fcurves", []):
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
    try:  # Blender 5 layered actions
        for layer in root.animation_data.action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    for fc in cb.fcurves:
                        for k in fc.keyframe_points: k.interpolation = "LINEAR"
    except Exception: pass
    os.makedirs(f"{OUT}/turntable", exist_ok=True)
    sc.render.filepath = f"{OUT}/turntable/f_"
    bpy.ops.render.render(animation=True)
    print("[roever] turntable done")
if __name__ == "__main__" and "glb" in JOBS:
    # model web (three.js): nama objek dipakai untuk animasi explode di browser
    reset(); M = materials(); root = build_module(M)
    for o in bpy.data.objects:
        if o.type == "MESH" and o.modifiers:
            bpy.context.view_layer.objects.active = o
            for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.ops.export_scene.gltf(filepath=f"{OUT}/roever.glb", export_format="GLB", export_apply=True,
                              export_yup=True, export_materials="EXPORT")
    print("[roever] glb", os.path.getsize(f"{OUT}/roever.glb"))
