"""Shared setup for the Axiom Meshy weapons (blender/axiom_meshy).

Model space used by every script here: muzzle along +X, up +Z, 1 unit = 1 stud, the whole weapon's
bounding box centred on the origin. export_game() then turns +X into +Y like blender/faction_weapons/run.py.
"""
import math
import os

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "source")
EXPORT = os.path.join(HERE, "export")
RENDERS = os.path.join(HERE, "renders")

# tag (file name in source/) -> game id, overall length in studs (sized against the Terran set
# and the earlier Axiom models), and which way the Meshy model points.
WEAPONS = {
    "A_22_Laser_Pistol": dict(id="AxiomLaserPistol", length=1.7, tip="-X"),
    "A_71_Particle_Rifle": dict(id="AxiomParticleRifle", length=4.0, tip="-X"),
    "A_91_Convergence_SMG": dict(id="AxiomConvergenceSMG", length=2.7, tip="-X"),
    "A_63_Rupture_Shotgun": dict(id="AxiomRuptureShotgun", length=4.0, tip="-X"),
    "A_150_Coherence_Sniper": dict(id="AxiomCoherenceSniper", length=5.8, tip="-X"),
    "A_180_Annihilator": dict(id="AxiomAnnihilator", length=4.9, tip="-X"),
    "A_54_Disruptor": dict(id="AxiomDisruptor", length=3.6, tip="-X"),
    "A_80_Solstice_Blade": dict(id="AxiomSolsticeBlade", length=3.4, tip="+Z"),
}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def load(tag):
    """import source/<tag>.glb and bake it into model space; returns the mesh object"""
    w = WEAPONS[tag]
    bpy.ops.import_scene.gltf(filepath=os.path.join(SRC, tag + ".glb"))
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    assert len(meshes) == 1, meshes
    o = meshes[0]
    for p in [p for p in bpy.context.scene.objects if p is not o]:
        bpy.data.objects.remove(p)
    o.data.transform(o.matrix_world)
    o.matrix_world = Matrix.Identity(4)
    if w["tip"] == "-X":
        o.data.transform(Matrix.Rotation(math.pi, 4, "Z"))
    elif w["tip"] == "+Z":
        o.data.transform(Matrix.Rotation(math.radians(90), 4, "Y"))
    pts = [v.co for v in o.data.vertices]
    mn = Vector([min(p[i] for p in pts) for i in range(3)])
    mx = Vector([max(p[i] for p in pts) for i in range(3)])
    s = w["length"] / (mx.x - mn.x)
    o.data.transform(Matrix.Scale(s, 4) @ Matrix.Translation(-(mn + mx) / 2))
    o.data.update()
    o.name = "Weapon_" + w["id"]
    return o


def bounds(objs):
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    mn = Vector([min(p[i] for p in pts) for i in range(3)])
    mx = Vector([max(p[i] for p in pts) for i in range(3)])
    return mn, mx


def setup_render(res=(1600, 900), bg=(0.42, 0.44, 0.48)):
    sc = bpy.context.scene
    eng = [x.identifier for x in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*bg, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    for d, e in [((0.6, -1, 1.2), 3.5), ((-1, 0.6, 0.3), 1.2), ((0, 1, -0.4), 0.7)]:
        L = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        L.data.energy = e
        sc.collection.objects.link(L)
        L.rotation_euler = Vector(d).to_track_quat("Z", "Y").to_euler()


def shoot(path, direction, centre, ortho):
    sc = bpy.context.scene
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = ortho
    cam.data.clip_end = 100
    d = Vector(direction).normalized()
    cam.location = centre + d * 20
    up = "Y" if abs(d.z) > 0.9 else "Z"
    cam.rotation_euler = (-d).to_track_quat("-Z", up).to_euler() if up == "Z" else (-d).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)
