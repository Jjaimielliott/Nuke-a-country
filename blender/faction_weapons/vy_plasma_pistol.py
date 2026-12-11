"""Veydran Covenant - Plasma Pistol (sidearm, charged; free faction starter). Original design after the
Veydran sheet: a compact swept carapace, a glowing ring emitter between two forward fins, a curved
claw under the muzzle that becomes the trigger guard, a raked organic grip with a plasma cell window,
and a hinged vent hood on top.

Reload (vent): hood lifts, steam vents from the chamber, the cell window dims and recharges, hood seals.
"""
from veydran_kit import *

GAME_ID = "VeydranPlasmaPistol"
ID = "VYPlasmaPistol"
DETAILS = [((0.10, 0, 0.02), (0.6, -1.0, 0.3), 0.30)]

SHELL = [(-0.075, 0.034, 0.000, 0.010), (-0.050, 0.054, -0.010, 0.021), (0.02, 0.058, -0.014, 0.025),
         (0.09, 0.048, -0.012, 0.022), (0.125, 0.034, -0.004, 0.014), (0.14, 0.026, 0.002, 0.006)]


def build(M):
    sec = section(SHELL, p=2.3, ridge=0.004)
    rear = loft("shell_rear", -0.075, -0.034, sec)
    finish(rear, B, M["carapace"], bevel=0.0014)
    front = loft("shell_front", 0.072, 0.14, sec)
    finish(front, B, M["carapace"], bevel=0.0014)
    mid = loft("shell_mid", -0.031, 0.069, section([(x, t - 0.012, b, w - 0.001) for x, t, b, w in SHELL], p=2.5))
    finish(mid, D, M["gunmetal"], bevel=0.0012)
    with rig("Hood"):
        hood = loft_plate("hood", -0.036, 0.074, sec, 25, 155, off=0.0, thick=0.0050, taper=0.25)
        cut(hood, [rbox("hood_vent", (0.020 + i * 0.016, 0, 0.060), (0.008, 0.030, 0.012), 0.003, axis="Y") for i in range(3)])
        finish(hood, B, M["violet"], bevel=0.0009, angle=35)
    for i in range(3):
        finish(rbox("chamber_glow", (0.020 + i * 0.016, 0, 0.040), (0.006, 0.020, 0.004), 0.002), G, M["glow"], bevel=0.0)
    mirror_plate("side_scale", -0.068, -0.030, sec, -20, 40, B, M["violet"], thick=0.0045, taper=0.15)
    mirror_plate("side_scale", 0.074, 0.128, sec, -10, 45, B, M["violet"], thick=0.0040, taper=0.15)

    # ring emitter between two forward fins
    ring = cyl("emitter_ring", 0.0170, 0.136, 0.150, "X", 0, 0.014, segs=40)
    cut(ring, [cyl("ring_bore", 0.0115, 0.13, 0.16, "X", 0, 0.014, segs=40)])
    finish(ring, T, M["chrome"], bevel=0.0006)
    finish(cyl("emitter_glow", 0.0118, 0.138, 0.147, "X", 0, 0.014, segs=40), G, M["glow"], bevel=0.0)
    for s in (-1, 1):
        fin = loft("fin", 0.10, 0.185, section([(0.10, 0.030, 0.008, 0.004), (0.16, 0.026, 0.012, 0.0035), (0.185, 0.020, 0.016, 0.001)], p=2.0), na=12)
        move(fin, (0, s * 0.017, 0))
        finish(fin, B, M["violet"], bevel=0.0006)

    # claw under the muzzle that sweeps back into the trigger guard
    claw = ext_xz("claw", rounded(band([(0.150, -0.004), (0.140, -0.030), (0.100, -0.050), (0.045, -0.056), (0.010, -0.048), (-0.010, -0.032)],
                                       [0.006, 0.009, 0.010, 0.009, 0.008, 0.007]), 0.003), -0.0065, 0.0065)
    finish(claw, B, M["carapace"], bevel=0.0024, angle=25, segs=3)
    finish(crystal_tip := cyl("claw_glow", 0.0035, 0.146, 0.158, "X", 0, -0.008, segs=16, r2=0.0005), G, M["glow"], bevel=0.0)
    t = ext_xz("trigger", [(0.020, -0.012), (0.028, -0.012), (0.026, -0.026), (0.016, -0.036), (0.012, -0.033), (0.019, -0.024)], -0.0028, 0.0028)
    finish(t, T, M["chrome"], bevel=0.0006)

    # raked organic grip with a plasma cell window on each side
    grip = ext_xz("grip", rounded([(-0.060, -0.008), (-0.004, -0.010), (-0.014, -0.040), (-0.030, -0.090), (-0.044, -0.104), (-0.074, -0.098),
                                   (-0.066, -0.060), (-0.062, -0.030)], 0.008), -0.0155, 0.0155)
    cut(grip, [rbox("cell_win", (-0.036, s * 0.0155, -0.052), (0.016, 0.006, 0.040), 0.005) for s in (-1, 1)])
    finish(grip, D, M["flesh"], bevel=0.0050, angle=25, segs=3)
    with rig("Cell"):
        finish(rbox("grip_cell", (-0.036, 0, -0.052), (0.013, 0.027, 0.037), 0.005), G, M["glow"], bevel=0.0)
    for s in (-1, 1):
        sc = ext_xz("grip_scale", rounded([(-0.058, -0.016), (-0.020, -0.018), (-0.024, -0.032), (-0.060, -0.034)], 0.004),
                    min(s * 0.0150, s * 0.0185), max(s * 0.0150, s * 0.0185))
        finish(sc, B, M["violet"], bevel=0.0008)


RELOAD = {
    "length": 1.8,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Hood": (-0.036, 0.0, 0.058), "Cell": (-0.036, 0.0, -0.052)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, -0.005), (24, -10, 0)), (1.35, (0, 0, -0.005), (24, -10, 0)),
                (1.55, (0, 0, 0), (0, 0, 0)), (1.8, (0, 0, 0), (0, 0, 0))],
        "Hood": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, 0), (0, 0, 0)), (0.40, (0, 0, 0), (0, -35, 0)), (1.15, (0, 0, 0), (0, -35, 0)),
                 (1.35, (0, 0, 0), (0, 0, 0)), (1.8, (0, 0, 0), (0, 0, 0))],
        "Cell": [(0.0, (0, 0, 0), (0, 0, 0)), (0.45, (0, 0, 0), (0, 0, 0)), (0.60, (0, 0, -0.08), (0, 0, 0)), (0.62, (0, 0, -0.09), (0, 0, 0), 0.0),
                 (0.80, (0, 0, -0.09), (0, 0, 0), 0.0), (0.82, (0, 0, -0.08), (0, 0, 0)), (1.05, (0, 0, 0), (0, 0, 0)), (1.8, (0, 0, 0), (0, 0, 0))],
    },
}


def reload_fx(sc, empties, fps):
    from vy_plasma_rifle import _emit_mat, _sphere
    steam = _emit_mat("FX_Steam", (0.78, 0.92, 1.0, 1), 1.6, alpha=0.45)
    gun = empties["Gun"]
    sc.frame_set(1)
    for n in range(6):
        loc = (0.020 + (n % 3) * 0.016, 0.0, 0.065)
        p = _sphere("steam%d" % n, loc, 0.008, steam)
        p.parent = gun
        p.matrix_parent_inverse = gun.matrix_world.inverted()
        t0 = 0.40 + n * 0.08
        for t, l, s in ((t0 - 0.01, loc, 0.0), (t0, loc, 0.4), (t0 + 0.35, (loc[0], loc[1], loc[2] + 0.06), 1.6), (t0 + 0.7, (loc[0] - 0.01, loc[1], loc[2] + 0.10), 0.0)):
            p.location = l; p.scale = (s, s, s)
            p.keyframe_insert("location", frame=1 + t * fps); p.keyframe_insert("scale", frame=1 + t * fps)
