"""Scene naratif ROEVER yang memadukan model parametrik + aset Sketchfab (CC-BY, lihat sketchfab/CREDITS.json).

blender -b --factory-startup -P blender/scenes.py -- <out_dir> [village recycle genset esp32 flythrough]
"""
import bpy, sys, os, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roever_model as R

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(argv[0]); JOBS = argv[1:] or ["village", "recycle", "genset", "esp32", "flythrough"]
os.makedirs(OUT, exist_ok=True)
SKF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sketchfab")

def imp(key, height, loc=(0, 0, 0), rotz=0., axis="z"):
    """Impor glTF, bungkus dalam empty, skala ke tinggi target, alas di loc."""
    before = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(SKF, key, "scene.gltf"))
    new = [o for o in bpy.context.scene.objects if o not in before]
    root = bpy.data.objects.new(key, None); bpy.context.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    bpy.context.view_layer.update()
    ms = [o for o in new if o.type == "MESH"]
    pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    size = hi - lo; ref = {"z": size.z, "x": size.x, "max": max(size)}[axis]
    s = height / ref; c = (lo + hi) / 2
    root.scale = (s, s, s); root.rotation_euler = (0, 0, rotz)
    root.location = Vector(loc) - Vector((c.x * s, c.y * s, lo.z * s))
    # putar di sekitar pusat: geser setelah rotasi
    off = Vector((c.x * s, c.y * s, 0)); off.rotate(root.rotation_euler)
    root.location = Vector(loc) - off - Vector((0, 0, lo.z * s))
    return root

def plane(size, loc, m, name="plane", sx=1, sy=1):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc)
    o = bpy.context.object; o.name = name; o.scale = (sx, sy, 1); o.data.materials.append(m)
    return o

def point(loc, energy, col="#FFC46B", r=.15):
    bpy.ops.object.light_add(type="POINT", location=loc)
    l = bpy.context.object; l.data.energy = energy; l.data.color = R.rgb(col)[:3]; l.data.shadow_soft_size = r

def world(col, strength):
    w = bpy.context.scene.world; bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = R.rgb(col); bg.inputs[1].default_value = strength

def village(M, dusk=True):
    """Desa tepi sungai pada senja: 3 modul ROEVER menyalakan rumah & lampu jalan."""
    grass = R.mat("grass", "#3E7F4A", 0, .9); soil = R.mat("soil", "#6B4F35", 0, .95)
    water = R.mat("river", "#1C8FB8", .0, .08, emit=.35)
    plane(80, (0, 0, -.02), grass, "ground")
    plane(1, (0, 5.2, -.01), soil, "bank", 80, 3.6)
    plane(1, (0, 5.2, 0.005), water, "river", 80, 2.6)
    for i in range(3): R.build_module(M, f"M{i}", (i * 1.25 - 1.25, 2.2, 0))
    R.tube_sweep([(-2.6, 1.65, .47), (2.4, 1.65, .47)], [.09, .09], M["pvc"], "header")
    # pipa pesat dari hulu
    R.tube_sweep([(-14, 7.5, 3.2), (-8, 4.6, 2.2), (-4.2, 2.4, 1.1), (-2.7, 1.65, .47)], [.13] * 4, M["pvc"], "penstock")
    # saluran buang ke sungai
    R.tube_sweep([(-1.25, 2.2, .1), (-1.25, 3.6, .02)], [.11, .11], M["pvc"], "tail")
    # kabel energi (glow) ke rumah dan lampu
    cable = R.mat("cable", "water", 0, .3, emit=6)
    for tgt in ((-6, -6, 2.6), (0, -9, 2.6), (6.5, -6.5, 2.6), (9, -1, 2.6)):
        a = Vector((1.25, 2.2, 1.3)); b = Vector(tgt)
        pts = [a.lerp(b, t) + Vector((0, 0, .6 * math.sin(math.pi * t))) for t in [i / 16 for i in range(17)]]
        R.tube_sweep([tuple(p) for p in pts], [.018] * len(pts), cable, "cable")
    imp("hut", 3.0, (-6, -7.5, 0), .4); imp("hut", 3.0, (0.5, -10.5, 0), -.1); imp("hut", 3.0, (7, -8, 0), -.5)
    for x, y, h in ((-10, 1, 9), (-12.5, -4, 11), (11, 2.8, 10), (13, -5, 9), (4.5, -14, 12), (-3, -15, 10)):
        imp("coconut", h, (x, y, 0), x)
    imp("tree", 5, (-4.2, -1.8, 0), 1.2); imp("tree", 6, (9.5, -11, 0), .3)
    for x, y in ((-3.2, -2.6), (3.8, -3.2), (9, -1)):
        imp("lamp", 3.4, (x, y, 0), 0, "z")
        point((x, y, 3.2), 260 if dusk else 0)
    for x, y in ((-6, -6.6), (0.5, -9.6), (7, -7.1)):   # jendela rumah menyala
        point((x, y, 1.6), 380 if dusk else 0, "#FFB25B", .6)
    if dusk:
        world("#1B2A4A", .35)
        bpy.ops.object.light_add(type="SUN"); s = bpy.context.object
        s.data.energy = 1.6; s.data.color = R.rgb("#FF9A5A")[:3]; s.rotation_euler = (math.radians(78), 0, math.radians(-120))
    else:
        world("#BFD9F2", 1.); bpy.ops.object.light_add(type="SUN"); bpy.context.object.data.energy = 4

def finish(res, transparent):
    sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.film_transparent = transparent

if "village" in JOBS:
    R.reset(); R.scene_setup(samples=128); M = R.materials(); village(M); finish((1920, 1080), False)
    R.camera(target=(0, -2.5, 1.0), dist=17, elev=13, azim=152, lens=30)
    R.render(f"{OUT}/village_dusk.png")
if "recycle" in JOBS:
    R.reset(); R.scene_setup(res=(2000, 1100)); M = R.materials()
    imp("drum", 1.0, (-1.45, .25, 0), .3)
    for i, (x, y) in enumerate(((-1.75, -.55), (-1.55, -.62), (-1.35, -.69))):   # pipa PVC sisa
        o = R.cyl(.05, .9, (x, y, .05 + .1 * (i == 1)), M["pvc"], 24, "pvc_scrap")
        o.rotation_euler = (math.pi / 2, 0, 1.45 + .05 * i)
    for i in range(3):   # besi siku bekas
        R.box((.04, .04, .95), (-.95 + .06 * i, -.75, .02), M["rust"], "angle").rotation_euler = (0, math.pi / 2, .2 + .15 * i)
    arrow = R.mat("arrow", "water", 0, .3, emit=3)
    R.build_module(M, "ROEVER", (1.1, 0, 0)); R.lights()
    R.camera(target=(-.1, 0, .5), dist=5.6, elev=14, azim=-8, lens=40); R.render(f"{OUT}/recycle_story.png")
if "genset" in JOBS:
    R.reset(); R.scene_setup(res=(1400, 1100)); imp("generator", .75, (0, 0, 0), -.5); R.lights()
    R.camera(target=(0, 0, .38), dist=2.4, elev=16, azim=-30, lens=50); R.render(f"{OUT}/genset_diesel.png")
if "esp32" in JOBS:
    R.reset(); R.scene_setup(res=(1600, 1200)); M = R.materials()
    imp("esp32", .052, (0, 0, 0), .4, "max")
    ring = R.mat("ring", "water", 0, .3, emit=5)
    for i, r in enumerate((.010, .017, .024)):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=.0007, location=(.0, .0, .03 + .006 * i))
        bpy.context.object.data.materials.append(ring)
    R.lights(); [setattr(l.data, "energy", l.data.energy * .02) for l in bpy.data.objects if l.type == "LIGHT"]
    R.camera(target=(0, 0, .008), dist=.16, elev=34, azim=-25, lens=50); R.render(f"{OUT}/esp32_aiot.png")
if "flythrough" in JOBS:
    R.reset(); R.scene_setup("EEVEE", (1280, 720)); M = R.materials(); village(M); finish((1280, 720), False)
    sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, 150
    cam = R.camera(target=(0, -2.5, 1.2), dist=19, elev=20, azim=-24, lens=32)
    tgt = bpy.data.objects.new("tgt", None); bpy.context.collection.objects.link(tgt)
    tr = cam.constraints.new("TRACK_TO"); tr.target = tgt; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
    KEYS = [(1, (10, 22, 9), (0, 0, 1)), (55, (4, 9, 2.6), (0, 2.2, .8)), (100, (-3.5, 4.8, 1.5), (0, 2.2, .7)),
            (150, (-9, 12, 4.5), (0, -7, 1.6))]
    for f, p, t in KEYS:
        cam.location = p; cam.keyframe_insert("location", frame=f)
        tgt.location = t; tgt.keyframe_insert("location", frame=f)
    os.makedirs(f"{OUT}/flythrough", exist_ok=True)
    sc.render.filepath = f"{OUT}/flythrough/f_"; bpy.ops.render.render(animation=True)
    print("[roever] flythrough done")
