"""Shared setup for the owner's Meshy faction weapons (blender/faction_meshy). Read-only on the source folder.

Source: NukeACountry/faction weapons/<faction folder>/<meshy folder>/<file>.glb|.fbx (never modified).
Model space used here: muzzle along +X, up +Z, 1 unit = 1 stud, bounding box centred on the origin.
The export turns +X into +Y, like blender/faction_weapons/run.py and blender/axiom_meshy/build.py.
"""
import glob
import math
import os
import re

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "faction weapons"))
EXPORT = os.path.join(HERE, "export")
RENDERS = os.path.join(HERE, "renders")
os.makedirs(EXPORT, exist_ok=True)
os.makedirs(RENDERS, exist_ok=True)

FACTION_DIRS = {"Axiom Collective weapons": "Axiom", "Veydran Ascendancy": "Veydran", "Kethar Dominion": "Kethar", "human union": "Human"}


def tag_of(path):
    """short stable name from a Meshy file name: Meshy_AI_Kethar_Rupture_SMG_3D_20261211_texture.glb -> Kethar_Rupture_SMG"""
    n = os.path.splitext(os.path.basename(path))[0]
    n = re.sub(r"^Meshy_AI_", "", n)
    n = re.sub(r"_20\d{6}.*$", "", n)
    for _ in range(3):
        n = re.sub(r"_(3D|Roblox_\d+k|roblox|Final|Revised|\d+k|compact)$", "", n, flags=re.I)
    return TAG_ALIAS.get(n, n)


# re-exported files whose names differ from the first export
TAG_ALIAS = {"veydran_crystal_rifle_purple": "veydran_crystal_rifle", "veydran_plasma_pistol": "veydran_plasma_pistol_green"}


def sources():
    """[(faction, tag, path)] for every model in the source folder"""
    out = []
    for d, fac in FACTION_DIRS.items():
        for p in sorted(glob.glob(os.path.join(ROOT, d, "**", "*.glb"), recursive=True) + glob.glob(os.path.join(ROOT, d, "**", "*.fbx"), recursive=True)):
            out.append((fac, tag_of(p), p))
    # several files can share a tag (old high-poly + new low-poly re-export): keep the newest
    newest = {}
    for fac, tag, p in out:
        if tag not in newest or os.path.getmtime(p) > os.path.getmtime(newest[tag][2]):
            newest[tag] = (fac, tag, p)
    return [e for e in out if newest[e[1]][2] == e[2]]


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_any(path):
    """import a glb/fbx, join every mesh into one object with transforms applied; returns it"""
    before = set(bpy.context.scene.objects)
    if path.lower().endswith(".glb"):
        bpy.ops.import_scene.gltf(filepath=path)
    else:
        bpy.ops.import_scene.fbx(filepath=path)
    new = [o for o in bpy.context.scene.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    for o in meshes:
        o.data = o.data.copy() if o.data.users > 1 else o.data
        o.data.transform(o.matrix_world)
        o.parent = None
        o.matrix_world = Matrix.Identity(4)
    for o in new:
        if o.type != "MESH":
            bpy.data.objects.remove(o)
    if len(meshes) > 1:
        bpy.ops.object.select_all(action="DESELECT")
        for o in meshes:
            o.select_set(True)
        bpy.context.view_layer.objects.active = meshes[0]
        bpy.ops.object.join()
    return meshes[0]


def bounds(objs):
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    mn = Vector([min(p[i] for p in pts) for i in range(3)])
    mx = Vector([max(p[i] for p in pts) for i in range(3)])
    return mn, mx


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def setup_render(res=(1200, 700), bg=(0.42, 0.44, 0.48)):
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


def shoot(path, direction, centre, ortho, up=None):
    sc = bpy.context.scene
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = ortho
    cam.data.clip_end = 1000
    d = Vector(direction).normalized()
    cam.location = centre + d * 200
    cam.rotation_euler = (-d).to_track_quat("-Z", up or ("Y" if abs(d.z) > 0.9 else "Z")).to_euler()
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)


# tag -> game id, overall length in studs (sized against the Terran set and the prepared Axiom models:
# pistol 1.7, SMG 2.7, rifle / shotgun 4.0, LMG 4.4, heavy 4.9, sniper 5.8, melee 3.4-3.6), and which way
# the raw Meshy model points (checked on renders/probe_sheet_y.jpg).
CATALOG = {
    # Axiom: the other 8 are already prepared in blender/axiom_meshy
    "A_38_Cataclysm": dict(id="AxiomCataclysm", length=4.6, tip="-X"),
    "A_97_Singularity": dict(id="AxiomSingularity", length=4.4, tip="-X"),
    # human union
    "M16_Grenade_Launcher": dict(id="HumanM16GrenadeLauncher", length=4.3, tip="-X"),
    "M41_Rocket_Launcher": dict(id="HumanM41RocketLauncher", length=4.9, tip="-X"),
    "M6C_Sidearm": dict(id="HumanM6CSidearm", length=1.7, tip="-X"),
    "M739_LMG": dict(id="HumanM739LMG", length=4.4, tip="-X"),
    "M7_SMG": dict(id="HumanM7SMG", length=2.7, tip="-X"),
    "M90_Shotgun": dict(id="HumanM90Shotgun", length=4.0, tip="-X"),
    "MASC_Battle_Rifle": dict(id="HumanMASCBattleRifle", length=4.0, tip="-X"),
    "SRS99_Sniper_Rifle": dict(id="HumanSRS99Sniper", length=5.8, tip="-X"),
    # Kethar
    "Kethar_Bloodspike_Sniper": dict(id="KetharBloodspikeSniper", length=5.8, tip="-X"),
    "Kethar_Crimson_Annihilator": dict(id="KetharCrimsonAnnihilator", length=4.9, tip="-X"),
    "Kethar_Dominion_Repeater": dict(id="KetharDominionRepeater", length=4.0, tip="-X"),
    "Kethar_Energy_Mace_Blades": dict(id="KetharEnergyMace", length=3.6, tip="+X"),
    "Kethar_Hellforged_Plasma": dict(id="KetharHellforgedPlasma", length=4.0, tip="-X"),
    "Kethar_Ravager_Shotgun": dict(id="KetharRavagerShotgun", length=4.0, tip="-X"),
    "Kethar_Rupture_SMG": dict(id="KetharRuptureSMG", length=2.7, tip="-X"),
    "Kethar_Scourge_Launcher": dict(id="KetharScourgeLauncher", length=4.9, tip="+X"),
    "Kethar_Scrapfire_LMG": dict(id="KetharScrapfireLMG", length=4.4, tip="-X"),
    # Veydran (8 more coming as low-poly re-exports from the owner)
    "veydran_beam_sniper": dict(id="VeydranBeamSniper", length=5.8, tip="-X"),
    "veydran_crystal_rifle": dict(id="VeydranCrystalRifle", length=4.0, tip="-X"),
    "veydran_crystal_shotgun": dict(id="VeydranCrystalShotgun", length=4.0, tip="-X"),
    "veydran_gravity_hammer": dict(id="VeydranGravityHammer", length=3.6, tip="+X"),
    "veydran_plasma_launcher": dict(id="VeydranPlasmaLauncher", length=4.9, tip="-X"),
    "veydran_plasma_pistol_green": dict(id="VeydranPlasmaPistol", length=2.0, tip="-X"),
    "veydran_plasma_rifle_purple": dict(id="VeydranPlasmaRifle", length=4.0, tip="-X"),
    "veydran_plasma_smg": dict(id="VeydranPlasmaSMG", length=2.7, tip="-X"),
    "veydran_trace_rifle_green": dict(id="VeydranTraceRifle", length=4.4, tip="-X"),
    "veydran_triple_energy_blade": dict(id="VeydranEnergyBlade", length=3.4, tip="-X"),
}
MAX_TRIS = 50000  # anything above this is a high-poly source; wait for the owner's low-poly export
