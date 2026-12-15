"""Shared setup for the owner's Meshy faction turrets (blender/faction_turrets). Read-only on the source folder.

Source: NukeACountry/Faction Turrets/<faction> turrets/<meshy folder>/<file>.glb|.fbx (never modified).
The same Meshy export appears in several faction folders; each unique model is kept once, under the
faction it was made for (CATALOG). The SciFi_* guns in "human turrets" are hand weapons and are skipped.
"""
import glob
import importlib.util
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
# import / bounds / render helpers shared with the weapon pipeline (loaded by path: both files are "common")
_spec = importlib.util.spec_from_file_location("weapon_common", os.path.join(HERE, "..", "faction_meshy", "common.py"))
W = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(W)

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "Faction Turrets"))
EXPORT = os.path.join(HERE, "export")
RENDERS = os.path.join(HERE, "renders")
os.makedirs(EXPORT, exist_ok=True)
os.makedirs(RENDERS, exist_ok=True)

reset, import_any, bounds, tris, setup_render, shoot = W.reset, W.import_any, W.bounds, W.tris, W.setup_render, W.shoot


def tag_of(path):
    n = os.path.splitext(os.path.basename(path))[0]
    n = re.sub(r"^Meshy_AI_", "", n)
    n = re.sub(r"_20\d{6}.*$", "", n)
    return n


# tag -> game turret id, faction (turret type ids must not clash with Config.TurretTypes)
CATALOG = {
    "Fortress_Duo_MAC_Battery": dict(id="HumanMACBattery", faction="Terran"),
    "Triple_Heavy_Cannon_Turret": dict(id="HumanHeavyCannon", faction="Terran"),
    "Triple_Linear_Coilgun_Turret": dict(id="HumanCoilgun", faction="Terran"),
    "Triple_Rotary_Autocannon_Turret": dict(id="HumanAutocannon", faction="Terran"),
    "Triple_SAM_Missile_Pod": dict(id="HumanSAMPod", faction="Terran"),
    "Turret_Pedestal_Mount": dict(id="HumanPedestal", faction="Terran"),
    "Kethar_Shrapnel_MAC_3D": dict(id="KetharShrapnelMAC", faction="Kethar"),
    "veydran_turret_anti_air_lowpoly": dict(id="VeydranAntiAir", faction="Veydran"),
    "veydran_turret_crystal_beam_lowpoly": dict(id="VeydranCrystalBeam", faction="Veydran"),
    "veydran_turret_heavy_cannon_lowpoly": dict(id="VeydranHeavyCannon", faction="Veydran"),
    "veydran_turret_light_plasma_lowpoly": dict(id="VeydranLightPlasma", faction="Veydran"),
    "veydran_turret_plasma_mortar_lowpoly": dict(id="VeydranPlasmaMortar", faction="Veydran"),
}


def sources():
    """[(faction, tag, path)] one file per catalogued model (prefer .glb, then the newest)"""
    best = {}
    for p in glob.glob(os.path.join(ROOT, "**", "*.glb"), recursive=True) + glob.glob(os.path.join(ROOT, "**", "*.fbx"), recursive=True):
        tag = tag_of(p)
        if tag not in CATALOG:
            continue
        key = (p.lower().endswith(".glb"), os.path.getmtime(p))
        if tag not in best or key > best[tag][0]:
            best[tag] = (key, p)
    return [(CATALOG[t]["faction"], t, best[t][1]) for t in CATALOG if t in best]
