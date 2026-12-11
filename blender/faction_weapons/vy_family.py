"""Shared helpers for the Veydran V3-family weapons (each weapon has its own anatomy and energy colour).
  energy_materials(rgb)          the V3 material set with glow/plasma recoloured
  glow_keys(sc, fps, keys)       keyframe the emission strength of every Glow material [(t, strength)]
  steam(sc, empties, fps, puffs, rgb)  soft vapour puffs [(loc, (dx, dy, dz), t0)] parented to the Gun rig
  shot_fx(shoot, bounds, renders, prefix, origin, rgb, dist, bolt_x)  still of a discharge + bolt in flight
"""
from veydran_kit import *
import vy_plasma_rifle_v3
from vy_plasma_rifle_v3 import _steam_mat


def _mix(rgb, t):
    return tuple(c + (255 - c) * t for c in rgb)


def energy_materials(rgb):
    M = vy_plasma_rifle_v3.base_materials()
    hi = _mix(rgb, 0.35)
    M["glow"] = surface("VYE_Glow_%d_%d_%d" % rgb, srgb(*[int(c) for c in hi]), 0.4, 0.0, grime=0.0, noise=0.0, emit=srgb(*rgb), emit_strength=14.0)
    M["plasma"] = surface("VYE_Plasma_%d_%d_%d" % rgb, srgb(*[int(c * 0.85) for c in rgb]), 0.3, 0.0, grime=0.0, noise=0.0,
                          emit=srgb(*[int(c * 0.9) for c in rgb]), emit_strength=4.5)
    return M


def aaa_materials(rgb):
    return add_relief(energy_materials(rgb))


def add_relief(M):
    """sculpted relief: chitin cells on the armour, muscle fibres on the frame and grip,
    a slow hue drift across the plates (blue-violet <-> red-violet)"""
    M.update({
        "armour": surface("VYA_Armour", srgb(112, 58, 198), 0.30, 0.85, wear=srgb(214, 196, 250), wear_amt=0.6, grime=0.5, noise=0.06, edge_dist=0.0016,
                          relief="chitin", relief_scale=40.0, relief_amt=0.0007, crack_dark=0.24, tint2=srgb(122, 56, 192), tint_scale=5.0),
        "crest": surface("VYA_Crest", srgb(70, 36, 128), 0.34, 0.8, wear=srgb(180, 150, 236), wear_amt=0.55, grime=0.55, noise=0.09, flecks=0.04, edge_dist=0.0018,
                         relief="chitin", relief_scale=32.0, relief_amt=0.0008, crack_dark=0.30, tint2=srgb(64, 38, 136), tint_scale=5.0),
        "frame": surface("VYA_Exo", srgb(34, 30, 44), 0.44, 0.9, wear=srgb(140, 132, 160), wear_amt=0.65, grime=0.6, noise=0.10, flecks=0.05, edge_dist=0.0014,
                         relief="fiber", relief_scale=160.0, relief_amt=0.0005, crack_dark=0.35),
        "sinew": surface("VYA_Sinew", srgb(46, 32, 58), 0.62, 0.2, wear=srgb(110, 90, 130), wear_amt=0.35, wear_metal=0.0, grime=0.5, noise=0.12, flecks=0.06,
                         relief="fiber", relief_scale=220.0, relief_amt=0.0005, crack_dark=0.40),
    })
    return M


def glow_keys(sc, fps, keys):
    sc.frame_set(1)
    mats = {m for o in sc.objects if o.type == "MESH" and o.name.endswith("Glow") for m in o.data.materials if m and m.use_nodes}
    for m in mats:
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not b:
            continue
        s = b.inputs["Emission Strength"]
        for t, v in keys:
            s.default_value = v
            s.keyframe_insert("default_value", frame=1 + t * fps)


def steam(sc, empties, fps, puffs, rgb, r=0.007):
    from vy_plasma_rifle import _sphere
    m = _steam_mat()
    c = _mix(rgb, 0.55)
    next(n for n in m.node_tree.nodes if n.type == "EMISSION").inputs["Color"].default_value = (c[0] / 255, c[1] / 255, c[2] / 255, 1)
    gun = empties["Gun"]
    for n, (loc, d, t0) in enumerate(puffs):
        p = _sphere("steam%d" % n, loc, r, m)
        p.parent = gun
        p.matrix_parent_inverse = gun.matrix_world.inverted()
        end = (loc[0] + d[0], loc[1] + d[1], loc[2] + d[2])
        mid = tuple(a + (b - a) * 0.6 for a, b in zip(loc, end))
        for t, l, s in ((t0 - 0.01, loc, 0.0), (t0, loc, 0.3), (t0 + 0.30, mid, 2.0), (t0 + 0.65, end, 3.0), (t0 + 0.66, end, 0.0)):
            p.location = l
            p.scale = (s, s, s)
            p.keyframe_insert("location", frame=1 + t * fps)
            p.keyframe_insert("scale", frame=1 + t * fps)


def shot_fx(shoot, bounds, renders, prefix, origin, rgb, dist=2.4, bolt_x=None, beam=False):
    import os
    from vy_plasma_rifle import _emit_mat, _sphere
    c = [v / 255 for v in rgb]
    w = [v / 255 for v in _mix(rgb, 0.75)]
    core = _emit_mat("FX_Core", (*w, 1), 40.0)
    hot = _emit_mat("FX_Plasma", (*c, 1), 18.0)
    halo = _emit_mat("FX_Halo", (*c, 1), 4.0, alpha=0.35)
    x0, y0, z0 = origin
    bx = bolt_x if bolt_x is not None else x0 + 0.30
    made = [_sphere("flash", (x0 + 0.012, y0, z0), 0.014, core, scale=(1.3, 1, 1)),
            _sphere("flash_halo", (x0 + 0.02, y0, z0), 0.034, halo, scale=(1.5, 1, 1))]
    if beam:
        t = cyl("beam", 0.0035, x0, bx, "X", y0, z0, segs=24); t.data.materials.append(core); made.append(t)
        t = cyl("beam_halo", 0.010, x0, bx, "X", y0, z0, segs=24); t.data.materials.append(halo); made.append(t)
    else:
        made += [_sphere("bolt", (bx, y0, z0 + 0.004), 0.016, core, scale=(2.4, 1, 1)),
                 _sphere("bolt_halo", (bx - 0.01, y0, z0 + 0.004), 0.030, halo, scale=(2.2, 1, 1))]
        t = cyl("trail", 0.0015, x0 + 0.03, bx - 0.02, "X", y0, z0 + 0.002, segs=24, r2=0.010); t.data.materials.append(hot); made.append(t)
    cb = bounds["c"]
    shoot(os.path.join(renders, prefix + "_fx.png"), (0.40, -1.0, 0.22), focus=(cb[0] + 0.15, 0, cb[2]), lens=60, dist=dist)
    for o in made:
        bpy.data.objects.remove(o)
