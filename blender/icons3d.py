"""Ikon 3D ROEVER bergaya clay-glossy (Blender CLI) untuk web.
blender -b --factory-startup -P blender/icons3d.py -- <out_dir> [still] [anim] [names...]
-> <out>/<name>.png (512 px, transparan)  dan  <out>/anim/<name>/f_XXXX.png (48 frame loop, 256 px)"""
import bpy, bmesh, math, sys, os
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roever_model as R
import roever_v2 as V2

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(argv[0]); MODES = [a for a in argv[1:] if a in ("still", "anim")] or ["still"]
NAMES = [a for a in argv[1:] if a not in ("still", "anim")]
os.makedirs(OUT, exist_ok=True)
ANIM = ["drop", "bolt", "sensor", "chip", "antenna", "gateway", "dashboard", "pod", "hub", "house", "shield"]

def M():
    return dict(
        blue=R.mat("i_blue", "#1E9BF0", .05, .18, coat=1), deep=R.mat("i_deep", "#0B5C84", .1, .25, coat=1),
        cyan=R.mat("i_cyan", "#22D3EE", 0, .2, coat=1), white=R.mat("i_white", "#F5F9FC", 0, .25, coat=.8),
        yellow=R.mat("i_yel", "#FACC15", 0, .25, coat=1), glowc=R.mat("i_glowc", "#22D3EE", 0, .2, emit=4), glowy=R.mat("i_glowy", "#FACC15", 0, .2, emit=4),
        dark=R.mat("i_dark", "#16212D", .2, .35, coat=.8), gray=R.mat("i_gray", "#94A3B8", .1, .4), green=R.mat("i_green", "#22C55E", 0, .25, coat=1),
        red=R.mat("i_red", "#F43F5E", 0, .25, coat=1), glass=R.mat("i_glass", "#DDF4FF", 0, .05, alpha=.35))

def soft(o, bevel=.06, sub=2):
    b = o.modifiers.new("bv", "BEVEL"); b.width = bevel; b.segments = 4; b.limit_method = "ANGLE"
    s = o.modifiers.new("ss", "SUBSURF"); s.levels = s.render_levels = sub
    for p in o.data.polygons: p.use_smooth = True
    return o

def box(size, loc, m, bevel=.08, parent=None, rot=(0, 0, 0)):
    o = R.box(size, loc, m, "b", parent); o.rotation_euler = rot; return soft(o, bevel, 1)
def cyl(r, h, loc, m, parent=None, rot=(0, 0, 0), v=48, r2=None, bevel=.03):
    o = R.cyl(r, h, loc, m, v, "c", parent, r2); o.rotation_euler = rot
    b = o.modifiers.new("bv", "BEVEL"); b.width = bevel; b.segments = 4; return o
def sphere(r, loc, m, parent=None, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=48, ring_count=24); o = bpy.context.object; o.scale = scale; o.parent = parent
    o.data.materials.append(m); [setattr(p, "use_smooth", True) for p in o.data.polygons]; return o
def torus(R_, r, loc, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R_, minor_radius=r, location=loc, rotation=rot, major_segments=64, minor_segments=16)
    o = bpy.context.object; o.parent = parent; o.data.materials.append(m); [setattr(p, "use_smooth", True) for p in o.data.polygons]; return o
def extrude_poly(pts, depth, m, parent=None, loc=(0, 0, 0), bevel=.05):
    bm = bmesh.new(); vs = [bm.verts.new((x, 0, z)) for x, z in pts]; f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, depth, 0), verts=[e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)])
    me = bpy.data.meshes.new("poly"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("poly", me); bpy.context.collection.objects.link(o)
    o.location = Vector(loc) - Vector((0, depth / 2, 0)); o.parent = parent; o.data.materials.append(m)
    b = o.modifiers.new("bv", "BEVEL"); b.width = bevel; b.segments = 5; [setattr(p, "use_smooth", True) for p in o.data.polygons]; return o
def root(): e = bpy.data.objects.new("ICON", None); bpy.context.collection.objects.link(e); return e

# ------------------------------------------------------------------ ikon
def i_drop(m, P):
    o = sphere(.55, (0, 0, -.1), m["blue"], P, (1, 1, 1))
    bm = bmesh.new(); bm.from_mesh(o.data)
    for v in bm.verts:
        if v.co.z > 0: k = min(1, v.co.z / .55); v.co.x *= (1 - k) ** 1.3; v.co.y *= (1 - k) ** 1.3; v.co.z *= 1 + 1.1 * k
    bm.to_mesh(o.data); bm.free()
    sphere(.12, (-.18, -.42, .05), m["white"], P, (1, .6, 1.4))
def i_bolt(m, P):
    pts = [(.15, .8), (-.35, -.05), (-.02, -.05), (-.2, -.8), (.38, .12), (.05, .12), (.25, .8)]
    extrude_poly(pts, .28, m["yellow"], P); extrude_poly([(x * .55, z * .55) for x, z in pts], .3, m["glowy"], P, (0, -.02, 0))
def i_fossil(m, P):
    box((1.1, .7, .5), (0, 0, -.45), m["gray"], .1, P); cyl(.14, 1.0, (.3, 0, .2), m["gray"], P)
    for i, (x, z, r) in enumerate([(.3, .85, .16), (.45, 1.05, .2), (.25, 1.25, .24)]): sphere(r, (x, 0, z), m["gray"], P)
    box((.18, .02, .18), (-.25, -.36, -.45), m["glowy"], .03, P)
def i_wrench(m, P):
    h = cyl(.09, 1.2, (0, 0, 0), m["blue"], P, (0, math.radians(45), 0), 32)
    t = torus(.2, .09, (.47, 0, .47), m["yellow"], P, (math.pi / 2, 0, 0))
    sphere(.14, (-.45, 0, -.45), m["blue"], P)
def i_sensor(m, P):
    box((1.0, .9, .18), (0, 0, -.2), m["deep"], .08, P)
    for i in range(3):
        for j in range(3): cyl(.07, .1, (-.3 + .3 * i, -.3 + .3 * j, -.05), m["glowc"] if (i + j) % 2 else m["white"], P)
    torus(.5, .03, (0, 0, .35), m["cyan"], P); torus(.32, .03, (0, 0, .52), m["cyan"], P)
def i_chip(m, P):
    box((1.0, 1.0, .2), (0, 0, 0), m["dark"], .08, P); box((.55, .55, .12), (0, 0, .14), m["blue"], .06, P)
    for k in range(5):
        for s in (-1, 1):
            box((.05, .16, .04), (-.36 + .18 * k, s * .58, 0), m["yellow"], .015, P); box((.16, .05, .04), (s * .58, -.36 + .18 * k, 0), m["yellow"], .015, P)
    sphere(.09, (0, 0, .24), m["glowc"], P)
def i_antenna(m, P):
    cyl(.32, .18, (0, 0, -.6), m["deep"], P); cyl(.05, 1.0, (0, 0, -.05), m["white"], P, v=24); sphere(.11, (0, 0, .5), m["glowy"], P)
    for i, r in enumerate((.35, .55, .75)): torus(r, .035, (0, 0, .5), m["cyan"], P, (math.radians(90), 0, 0)).scale = (1, 1, .5)
def i_gateway(m, P):
    box((1.1, .6, .35), (0, 0, -.2), m["white"], .1, P)
    for i, c in enumerate(("glowc", "glowy", "glowc")): sphere(.05, (-.3 + .3 * i, -.31, -.15), m[c], P)
    for x in (-.35, .35): cyl(.04, .7, (x, .1, .3), m["deep"], P, (0, 0, 0), 16)
def i_dashboard(m, P):
    box((1.3, .12, .85), (0, 0, .1), m["dark"], .06, P); box((1.15, .05, .7), (0, -.05, .1), m["blue"], .03, P)
    for i, h in enumerate((.2, .38, .28, .5)): box((.14, .04, h), (-.35 + .23 * i, -.09, -.12 + h / 2), m["glowy"] if i == 3 else m["white"], .02, P)
    cyl(.07, .35, (0, .05, -.5), m["gray"], P); box((.6, .35, .06), (0, .05, -.68), m["gray"], .03, P)
def i_pod(m, P):
    p = V2.build_pod(V2.mats(), "POD", (0, 0, 0)); p.parent = P; p.scale = (1.1, 1.1, 1.1); p.rotation_euler = (0, 0, math.radians(-20))
def i_hub(m, P):
    h = V2.build_hub(V2.mats(), "HUB", (0, 0, -.95)); h.parent = P; h.scale = (.75, .75, .75)
def i_house(m, P):
    box((1.0, .8, .65), (0, 0, -.25), m["white"], .08, P)
    roof = extrude_poly([(-.66, .05), (0, .6), (.66, .05)], .95, m["blue"], P, (0, 0, 0), .06)
    box((.25, .05, .25), (.22, -.41, -.2), m["glowy"], .03, P); box((.22, .05, .38), (-.22, -.41, -.38), m["deep"], .03, P)
def i_shield(m, P):
    pts = [(0, .8), (.6, .55), (.55, -.1), (0, -.75), (-.55, -.1), (-.6, .55)]
    extrude_poly(pts, .3, m["blue"], P, bevel=.08)
    extrude_poly([(-.28, .02), (-.08, -.2), (.3, .28), (.22, .36), (-.08, .0), (-.2, .1)], .35, m["white"], P, (0, -.02, 0), .02)
def i_gauge(m, P):
    cyl(.7, .2, (0, 0, 0), m["white"], P, (math.pi / 2, 0, 0)); torus(.55, .06, (0, -.1, 0), m["cyan"], P, (math.pi / 2, 0, 0))
    n = box((.06, .06, .5), (.12, -.15, .18), m["red"], .02, P, (0, math.radians(35), 0)); sphere(.09, (0, -.16, 0), m["dark"], P)
def i_coin(m, P):
    for i in range(4): cyl(.45, .12, (.08 * (i % 2), 0, -.5 + .14 * i), m["yellow"], P, v=64)
    c = cyl(.45, .12, (.15, -.1, .25), m["yellow"], P, (math.radians(70), 0, 0), 64); torus(.3, .03, (.15, -.16, .27), m["glowy"], P, (math.radians(70), 0, 0))
def i_leaf(m, P):
    o = sphere(.6, (0, 0, 0), m["green"], P, (.55, .12, 1)); o.rotation_euler = (0, math.radians(-35), 0)
    cyl(.025, 1.3, (0, -.06, 0), m["white"], P, (0, math.radians(-35), 0), 12)
def i_gear(m, P):
    cyl(.5, .25, (0, 0, 0), m["white"], P, (math.pi / 2, 0, 0), 64)
    for k in range(10):
        a = 2 * math.pi * k / 10; t = box((.2, .24, .2), (.56 * math.cos(a), 0, .56 * math.sin(a)), m["white"], .05, P); t.rotation_euler = (0, -a, 0)
    cyl(.22, .3, (0, -.02, 0), m["blue"], P, (math.pi / 2, 0, 0)); cyl(.1, .32, (0, -.03, 0), m["deep"], P, (math.pi / 2, 0, 0))
def i_pin(m, P):
    o = sphere(.42, (0, 0, .3), m["red"], P)
    cyl(.4, .7, (0, 0, -.25), m["red"], P, (0, 0, 0), 48, 0.0); sphere(.16, (0, -.33, .32), m["white"], P)
    torus(.35, .04, (0, 0, -.75), m["cyan"], P).scale = (1, 1, .4)
def i_chart(m, P):
    box((1.2, .5, .08), (0, 0, -.55), m["white"], .04, P)
    for i, (h, c) in enumerate(((.4, "cyan"), (.7, "blue"), (.55, "cyan"), (1.0, "yellow"))): box((.2, .3, h), (-.42 + .28 * i, 0, -.5 + h / 2), m[c], .05, P)
def i_sliders(m, P):
    for i, x in enumerate((-.35, 0, .35)):
        cyl(.04, 1.2, (x, 0, 0), m["gray"], P, (0, 0, 0), 16); sphere(.13, (x, 0, (-.3, .25, -.05)[i]), m["blue" if i != 1 else "yellow"], P)
def i_thermo(m, P):
    cyl(.14, 1.0, (0, 0, .15), m["glass"], P); sphere(.25, (0, 0, -.45), m["red"], P); cyl(.07, .7, (0, 0, -.05), m["red"], P)
def i_users(m, P):
    for x, y, sc_, c in ((-.42, .35, .82, "cyan"), (.42, .35, .82, "blue"), (0, -.15, 1, "yellow")):
        sphere(.19 * sc_, (x, y, .3 * sc_ + .12), m[c], P); sphere(.34 * sc_, (x, y, -.35), m[c], P, (1, 1, .78))

ICONS = {k[2:]: v for k, v in globals().items() if k.startswith("i_")}

def scene(engine, res):
    R.reset(); R.scene_setup(engine, (res, res), 64 if engine == "CYCLES" else 1)
    sc = bpy.context.scene; sc.render.film_transparent = True
    w = sc.world; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = R.rgb("#DCEBFF"); bg.inputs[1].default_value = .9
    def area(loc, e, size, col="#FFFFFF"):
        bpy.ops.object.light_add(type="AREA", location=loc); l = bpy.context.object; l.data.energy = e; l.data.size = size; l.data.color = R.rgb(col)[:3]
        l.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    area((2.5, -3, 3.5), 380, 3); area((-3, -1.5, 1), 140, 3, "#DCEBFF"); area((-.5, 3, 2.5), 260, 2, "#22D3EE")
    bpy.ops.object.camera_add(location=(2.6, -4.6, 2.3)); c = bpy.context.object; c.data.type = "ORTHO"; sc.camera = c
    c.rotation_euler = (Vector((0, 0, 0)) - c.location).to_track_quat("-Z", "Y").to_euler(); return c

def frame_fit(cam, P, pad=1.18):
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(cc) for o in P.children_recursive if o.type == "MESH" for cc in o.bound_box]
    mw = cam.matrix_world.inverted(); ps = [mw @ p for p in pts]
    cx = (max(p.x for p in ps) + min(p.x for p in ps)) / 2; cy = (max(p.y for p in ps) + min(p.y for p in ps)) / 2
    cam.location = cam.matrix_world @ Vector((cx, cy, 0)); cam.data.ortho_scale = max(max(p.x for p in ps) - min(p.x for p in ps), max(p.y for p in ps) - min(p.y for p in ps)) * pad

names = NAMES or list(ICONS)
for n in names:
    if "still" in MODES:
        cam = scene("CYCLES", 512); m = M(); P = root(); ICONS[n](m, P); frame_fit(cam, P)
        bpy.context.scene.render.filepath = f"{OUT}/{n}.png"; bpy.ops.render.render(write_still=True); print("[icon]", n)
    if "anim" in MODES and n in ANIM:
        cam = scene("EEVEE", 256); m = M(); P = root(); ICONS[n](m, P); frame_fit(cam, P, 1.35)
        sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, 48
        P.rotation_euler = (0, 0, -.35); P.keyframe_insert("rotation_euler", frame=1); P.rotation_euler = (0, 0, .35); P.keyframe_insert("rotation_euler", frame=25)
        P.rotation_euler = (0, 0, -.35); P.keyframe_insert("rotation_euler", frame=49)
        P.location.z = -.06; P.keyframe_insert("location", frame=1); P.location.z = .06; P.keyframe_insert("location", frame=25); P.location.z = -.06; P.keyframe_insert("location", frame=49)
        d = f"{OUT}/anim/{n}"; os.makedirs(d, exist_ok=True); sc.render.filepath = f"{d}/f_"; bpy.ops.render.render(animation=True); print("[anim]", n)
