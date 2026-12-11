"""Veydran Covenant - Plasma SMG (primary, high rate of fire). Original design: a short humped carapace,
twin stacked emitters, a forward claw grip, glowing heat ribs along both flanks under pop-out vent
covers and a stubby organic stock pad.

Reload (vent): covers pop out, steam, the twin cells cycle (cap lifts), covers seal.
"""
from veydran_kit import *

GAME_ID = "VeydranPlasmaSMG"
ID = "VYPlasmaSMG"
DETAILS = [((0.10, 0, 0.0), (0.4, -1.0, 0.3), 0.36)]

HUMP = [(-0.20, 0.030, -0.006, 0.014), (-0.16, 0.074, -0.020, 0.032), (-0.06, 0.088, -0.022, 0.036), (0.06, 0.074, -0.018, 0.032),
        (0.16, 0.052, -0.012, 0.024), (0.22, 0.036, -0.004, 0.012)]
RIB_X = [-0.040 + i * 0.024 for i in range(5)]


def build(M):
    sec = section(HUMP, p=2.3, ridge=0.008)
    shell = loft("shell", -0.20, 0.22, sec)
    cut(shell, [box("crack", (x, s * 0.036, 0.040), (0.0018, 0.03, 0.09), rot=[("Y", a), ("X", s * 6)]) for s in (-1, 1) for x, a in ((-0.12, -20), (0.11, 22))])
    finish(shell, B, M["carapace"], bevel=0.0015)
    for x0, x1, a0, a1 in ((-0.17, -0.06, -20, 40), (-0.10, 0.02, 30, 70), (0.07, 0.18, -10, 45)):
        mirror_plate("scale", x0, x1, sec, a0, a1, B, M["violet"], thick=0.0050, taper=0.15)
    crest = loft_plate("crest", -0.15, 0.12, sec, 72, 108, thick=0.0060, taper=0.15)
    finish(crest, B, M["violet"], bevel=0.0008, angle=35)

    # glowing heat ribs (behind the covers)
    for s in (-1, 1):
        for x in RIB_X:
            finish(rbox("rib_glow", (x, s * 0.0335, 0.010), (0.007, 0.003, 0.030), 0.002), G, M["glow"], bevel=0.0)
    for tag, s in (("VentL", 1), ("VentR", -1)):
        with rig(tag):
            a0, a1 = (-40, 35) if s > 0 else (145, 220)
            cov = loft_plate("vent_cover", -0.060, 0.070, sec, a0, a1, off=0.0008, thick=0.0035, taper=0.6)
            cut(cov, [rbox("cov_slot", (x, s * 0.04, 0.010), (0.009, 0.03, 0.032), 0.003) for x in RIB_X])
            finish(cov, B, M["violet"], bevel=0.0008, angle=35)

    # twin stacked emitters
    for z, r in ((0.026, 0.010), (0.000, 0.012)):
        em = loft("emitter", 0.18, 0.30, section([(0.18, z + r, z - r, r), (0.27, z + r * 0.9, z - r * 0.9, r * 0.85), (0.30, z + r * 0.6, z - r * 0.6, r * 0.5)], p=2.2), na=24 if high() else 12)
        finish(em, D, M["gunmetal"], bevel=0.0008)
        ring = cyl("em_ring", r * 0.95, 0.292, 0.306, "X", 0, z, segs=32)
        cut(ring, [cyl("em_bore", r * 0.55, 0.28, 0.31, "X", 0, z, segs=32)])
        finish(ring, T, M["chrome"], bevel=0.0004)
        finish(cyl("em_glow", r * 0.58, 0.293, 0.303, "X", 0, z, segs=32), G, M["glow"], bevel=0.0)
    with rig("Cap"):
        cap = loft_plate("cell_cap", -0.05, 0.05, sec, 80, 100, off=0.006, thick=0.006, taper=0.3)
        finish(cap, T, M["chrome"], bevel=0.0008, angle=35)

    # frame, claw foregrip, rear grip, trigger
    frame = loft("frame", -0.16, 0.19, section([(-0.16, -0.004, -0.040, 0.016), (0.10, -0.006, -0.042, 0.018), (0.19, 0.000, -0.026, 0.012)], p=3.2), na=24 if high() else 12)
    finish(frame, D, M["gunmetal"], bevel=0.0012)
    claw = ext_xz("claw", rounded(band([(0.150, -0.036), (0.160, -0.070), (0.150, -0.104), (0.130, -0.120)], [0.026, 0.024, 0.020, 0.012]), 0.004), -0.013, 0.013)
    finish(claw, D, M["flesh"], bevel=0.0045, angle=25, segs=3)
    finish(rbox("claw_glow", (0.160, 0, -0.072), (0.004, 0.028, 0.040), 0.002), G, M["glow"], bevel=0.0)
    g = ext_xz("grip", rounded([(-0.080, -0.036), (-0.030, -0.036), (-0.040, -0.080), (-0.054, -0.128), (-0.090, -0.124), (-0.086, -0.080)], 0.008), -0.016, 0.016)
    finish(g, D, M["flesh"], bevel=0.0055, angle=25, segs=3)
    guard = ext_xz("guard", rounded(band([(0.020, -0.040), (0.020, -0.062), (-0.008, -0.072), (-0.034, -0.068)], 0.007), 0.002), -0.0055, 0.0055)
    finish(guard, D, M["gunmetal"], bevel=0.0015)
    t = ext_xz("trigger", [(-0.004, -0.040), (0.004, -0.040), (0.002, -0.054), (-0.008, -0.062), (-0.010, -0.058), (-0.004, -0.050)], -0.0028, 0.0028)
    finish(t, T, M["chrome"], bevel=0.0006)
    pad = loft("stock_pad", -0.26, -0.18, section([(-0.26, 0.030, -0.040, 0.010), (-0.235, 0.040, -0.050, 0.018), (-0.18, 0.030, -0.030, 0.016)], p=2.4))
    finish(pad, B, M["carapace"], bevel=0.0015)
    finish(rbox("pad_glow", (-0.236, 0, -0.005), (0.004, 0.038, 0.060), 0.002), G, M["glow"], bevel=0.0)


RELOAD = {
    "length": 1.8,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "VentL": (0.0, 0.036, 0.0), "VentR": (0.0, -0.036, 0.0), "Cap": (-0.05, 0.0, 0.095)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, -0.01), (20, -6, 0)), (1.35, (0, 0, -0.01), (20, -6, 0)), (1.55, (0, 0, 0), (0, 0, 0)), (1.8, (0, 0, 0), (0, 0, 0))],
        "VentL": [(0.0, (0, 0, 0), (0, 0, 0)), (0.12, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0.014, 0.003), (0, 0, 0)), (1.20, (0, 0.014, 0.003), (0, 0, 0)), (1.38, (0, 0, 0), (0, 0, 0)), (1.8, (0, 0, 0), (0, 0, 0))],
        "VentR": [(0.0, (0, 0, 0), (0, 0, 0)), (0.12, (0, 0, 0), (0, 0, 0)), (0.30, (0, -0.014, 0.003), (0, 0, 0)), (1.20, (0, -0.014, 0.003), (0, 0, 0)), (1.38, (0, 0, 0), (0, 0, 0)), (1.8, (0, 0, 0), (0, 0, 0))],
        "Cap": [(0.0, (0, 0, 0), (0, 0, 0)), (0.35, (0, 0, 0), (0, 0, 0)), (0.55, (0, 0, 0.01), (0, -40, 0)), (1.05, (0, 0, 0.01), (0, -40, 0)), (1.25, (0, 0, 0), (0, 0, 0)), (1.8, (0, 0, 0), (0, 0, 0))],
    },
}


def reload_fx(sc, empties, fps):
    from vy_plasma_rifle import _emit_mat, _sphere
    steam = _emit_mat("FX_Steam", (0.78, 0.92, 1.0, 1), 1.6, alpha=0.45)
    gun = empties["Gun"]
    sc.frame_set(1)
    n = 0
    for s in (-1, 1):
        for i, x in enumerate(RIB_X):
            loc = (x, s * 0.045, 0.010)
            p = _sphere("steam%d" % n, loc, 0.009, steam); n += 1
            p.parent = gun; p.matrix_parent_inverse = gun.matrix_world.inverted()
            t0 = 0.30 + i * 0.05
            for t, l, k in ((t0 - 0.01, loc, 0.0), (t0, loc, 0.3), (t0 + 0.35, (x, s * 0.08, 0.05), 1.5), (t0 + 0.7, (x - 0.01, s * 0.10, 0.09), 0.0)):
                p.location = l; p.scale = (k, k, k)
                p.keyframe_insert("location", frame=1 + t * fps); p.keyframe_insert("scale", frame=1 + t * fps)
