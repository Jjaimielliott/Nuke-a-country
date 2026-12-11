"""Wireframe review renders of an exported game mesh (read-only: loads export/<ID>/<ID>.glb, writes PNGs only).

  blender -b --factory-startup --python wire_render.py -- <ID> <out_prefix>

Writes renders/<out_prefix>_wire_side.png and _wire_34.png: a flat light-grey clay model with the game
topology drawn over it in dark blue, so the polygon flow of what actually ships in Roblox can be checked.
"""
import os
import sys
import math
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ID, PREFIX = sys.argv[sys.argv.index("--") + 1:][:2]
LOG = os.path.join(HERE, "renders", PREFIX + "_wire_log.txt")


def log(*a):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(" ".join(str(x) for x in a) + "\n")


def flat(name, rgb, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = 0.65
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def shoot(path, direction, c, dist, ortho=None):
    cam_d = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cam_d)
    bpy.context.scene.collection.objects.link(cam)
    d = Vector(direction).normalized()
    cam.location = c + d * dist
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    if ortho:
        cam_d.type = "ORTHO"; cam_d.ortho_scale = ortho
    else:
        cam_d.lens = 60
    cam_d.clip_start = 0.001
    bpy.context.scene.camera = cam
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)


def main():
    if os.path.exists(LOG):
        os.remove(LOG)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, "export", ID, ID + ".glb"))
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    clay, glow, wire = flat("clay", (0.62, 0.64, 0.68)), flat("clayglow", (0.55, 0.75, 1.0), 1.5), flat("wire", (0.03, 0.10, 0.32))
    tris = 0
    wires = []
    for o in meshes:
        o.data.materials.clear()
        o.data.materials.append(glow if o.name.endswith("Glow") else clay)
        tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
        w = o.copy(); w.data = o.data.copy()
        bpy.context.scene.collection.objects.link(w)
        w.data.materials.clear(); w.data.materials.append(wire)
        wires.append(w)
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    c, sz = (lo + hi) / 2, hi - lo
    span = max(sz.x, sz.z * 1.8, sz.y * 1.8)
    for w in wires:  # thickness scaled to the model so it reads the same at any export scale; no even-offset (spikes)
        md = w.modifiers.new("wf", "WIREFRAME")
        md.thickness = span * 0.0009 / max(w.matrix_world.to_scale()); md.use_replace = True
        md.use_even_offset = False; md.use_relative_offset = False; md.offset = 0.0
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 1800, 1000
    sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.92, 0.93, 0.95, 1)
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.55
    sc.view_settings.view_transform = "Standard"
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 2.5; sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    sc.collection.objects.link(sun)
    R = os.path.join(HERE, "renders")
    shoot(os.path.join(R, PREFIX + "_wire_side.png"), (0, -1, 0), c, span * 2, ortho=span * 1.08)
    shoot(os.path.join(R, PREFIX + "_wire_34.png"), (0.55, -1.0, 0.32), c, span * 2.15)
    log("tris", tris, "parts", len(meshes))
    log("DONE")


try:
    main()
except Exception:
    import traceback
    log(traceback.format_exc())
    log("FAILED")
