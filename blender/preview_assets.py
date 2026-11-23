"""Thumbnail cepat tiap aset Sketchfab + ukuran bbox (cek skala/orientasi)."""
import bpy, sys, os, math
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT = argv[0], argv[1]; os.makedirs(OUT, exist_ok=True)
for k in sorted(os.listdir(SRC)):
    g = os.path.join(SRC, k, "scene.gltf")
    if not os.path.exists(g): continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=g)
    ms = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c, size = (lo + hi) / 2, (hi - lo)
    print(f"[bbox] {k} size={tuple(round(v,3) for v in size)} meshes={len(ms)}")
    sc = bpy.context.scene
    for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try: sc.render.engine = e; break
        except Exception: pass
    sc.render.resolution_x = sc.render.resolution_y = 360
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.2
    d = max(size) * 1.8
    bpy.ops.object.camera_add(location=c + Vector((d * .7, -d, d * .6)))
    cam = bpy.context.object; sc.camera = cam
    cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.ops.object.light_add(type="SUN"); bpy.context.object.rotation_euler = (.7, .2, .5)
    sc.render.filepath = os.path.join(OUT, k + ".png")
    bpy.ops.render.render(write_still=True)
