"""Prepare the owner's Meshy faction turrets for Roblox (one static textured mesh each; read-only on the source).

    blender -b --factory-startup --python build.py

Per turret (common.CATALOG + FACING below):
  * import + join, turn so the gun points Blender +Y (exported as Roblox forward, -Z), up +Z
  * scale so the largest dimension is SIZE studs, centre X/Y, base on z = 0
  * export export/<Id>_GAME.fbx (mesh Turret_<Id>_Body, the Meshy textures embedded) and game_import/ALL/
  * renders/<Id>_check.png (side view, gun should point left... see the log) and build_log.txt
Same FBX axis settings as blender/faction_meshy/build.py (Blender +Y -> Roblox forward).
"""
import math
import os
import shutil
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

SIZE = 14.0  # studs, largest dimension (the game rescales to Config.TurretTypes[id].Size anyway)
# which way the raw Meshy model's gun points (read from renders/sheet.jpg and top_sheet.jpg)
FACING = {
    "Fortress_Duo_MAC_Battery": "-Y",
    "Triple_Heavy_Cannon_Turret": "-X",
    "Triple_Linear_Coilgun_Turret": "-Y",
    "Triple_Rotary_Autocannon_Turret": "-Y",
    "Triple_SAM_Missile_Pod": "-Y",
    "Turret_Pedestal_Mount": "-Y",
    "Kethar_Shrapnel_MAC_3D": "-X",
    "veydran_turret_anti_air_lowpoly": "-Y",
    "veydran_turret_crystal_beam_lowpoly": "-Y",
    "veydran_turret_heavy_cannon_lowpoly": "-X",
    "veydran_turret_light_plasma_lowpoly": "-X",
    "veydran_turret_plasma_mortar_lowpoly": "-X",
}
TURN = {"-X": -90, "-Y": 180, "+X": 90, "+Y": 0}  # degrees about Z to bring the gun to +Y

GAME = os.path.join(C.HERE, "game_import", "ALL")
os.makedirs(GAME, exist_ok=True)
LOG = os.path.join(C.RENDERS, "build_log.txt")
open(LOG, "w").close()


def log(*a):
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(" ".join(str(x) for x in a) + "\n")


for fac, tag, path in C.sources():
    gid = C.CATALOG[tag]["id"]
    try:
        C.reset()
        o = C.import_any(path)
        me = o.data
        me.transform(Matrix.Rotation(math.radians(TURN[FACING[tag]]), 4, "Z"))
        mn, mx = C.bounds([o])
        s = SIZE / max(mx - mn)
        centre = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
        me.transform(Matrix.Scale(s, 4) @ Matrix.Translation(-centre))
        me.update()
        o.name = me.name = f"Turret_{gid}_Body"
        mn, mx = C.bounds([o])
        # review render: camera on -X looking +X, so a gun pointing +Y shows pointing LEFT... use +X camera:
        C.setup_render(res=(700, 520))
        C.shoot(os.path.join(C.RENDERS, gid + "_check.png"), (1, 0, 0), (mn + mx) / 2, max(mx - mn) * 1.15)
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        fbx = os.path.join(C.EXPORT, gid + "_GAME.fbx")
        bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, axis_forward="-Z", axis_up="Y",
                                 apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=True, use_mesh_modifiers=True,
                                 mesh_smooth_type="FACE", use_tspace=True, object_types={"MESH"}, path_mode="COPY", embed_textures=True)
        shutil.copy2(fbx, os.path.join(GAME, gid + "_GAME.fbx"))
        log("OK", fac, tag, "->", gid, "tris", C.tris(o), "size", [round(mx[i] - mn[i], 2) for i in range(3)])
    except Exception:
        import traceback
        log("FAILED", tag, traceback.format_exc())
log("DONE")
