"""Veydran Covenant - Trace Rifle (primary, continuous beam). Original design: a long low carapace with a
beak-like front, a barrel housing split open along both flanks to show a chain of glowing coil rings,
chrome coil clamps, a top heat spine and a thumbhole stock.

Reload (vent): the heat spine lifts on its hinge, steam pours from the coil channel, the spine seals.
"""
from veydran_kit import *

GAME_ID = "VeydranTraceRifle"
ID = "VYTraceRifle"
DETAILS = [((0.30, 0, 0.0), (0.35, -1.0, 0.3), 0.40)]

CAR = [(-0.40, 0.020, 0.000, 0.010), (-0.37, 0.064, -0.018, 0.030), (-0.24, 0.086, -0.020, 0.040), (-0.06, 0.080, 0.004, 0.036),
       (0.12, 0.062, 0.014, 0.028), (0.24, 0.046, 0.020, 0.016), (0.30, 0.036, 0.024, 0.004)]
HOUSE = [(0.06, 0.030, -0.040, 0.030), (0.30, 0.026, -0.034, 0.028), (0.52, 0.018, -0.022, 0.020), (0.62, 0.010, -0.012, 0.010)]
COIL_X = [0.14 + i * 0.026 for i in range(14)]


def build(M):
    car = section(CAR, p=2.3, ridge=0.006)
    shell = loft("shell", -0.40, 0.30, car)
    cut(shell, [box("crack", (x, s * 0.040, 0.040), (0.0018, 0.03, 0.09), rot=[("Y", a), ("X", s * 6)]) for s in (-1, 1) for x, a in ((-0.30, -18), (-0.12, 22), (0.10, -20))])
    finish(shell, B, M["carapace"], bevel=0.0015)
    for x0, x1, a0, a1 in ((-0.36, -0.20, -25, 35), (-0.24, -0.04, 20, 62), (0.02, 0.22, -10, 45)):
        mirror_plate("scale", x0, x1, car, a0, a1, B, M["violet"], thick=0.0050, taper=0.15)

    hs = section(HOUSE, p=2.6, ridge=0.003)
    house = loft("coil_house", 0.06, 0.62, hs)
    cut(house, [rbox("coil_slot", (0.31, s * 0.030, -0.004), (0.38, 0.024, 0.020), 0.008) for s in (-1, 1)])
    finish(house, B, M["violet"], bevel=0.0014)
    finish(cyl("coil_core", 0.0070, 0.11, 0.52, "X", 0, -0.004, segs=24), D, M["gunmetal"], bevel=0.0)
    for x in COIL_X:
        ring = cyl("coil", 0.0145, x - 0.0045, x + 0.0045, "X", 0, -0.004, segs=32)
        cut(ring, [cyl("coil_hole", 0.0072, x - 0.01, x + 0.01, "X", 0, -0.004, segs=24)])
        finish(ring, G, M["glow"], bevel=0.0)
    for x in (0.13, 0.31, 0.49):
        for s in (-1, 1):
            finish(rbox("clamp", (x, s * 0.024, -0.004), (0.010, 0.010, 0.034), 0.003), T, M["chrome"], bevel=0.0005)
    em = cyl("emitter", 0.0115, 0.60, 0.632, "X", 0, -0.003, segs=36, r2=0.0080)
    cut(em, [cyl("em_bore", 0.0055, 0.59, 0.64, "X", 0, -0.003, segs=24)])
    finish(em, T, M["chrome"], bevel=0.0005)
    finish(cyl("em_glow", 0.0058, 0.612, 0.628, "X", 0, -0.003, segs=24), G, M["glow"], bevel=0.0)
    beak = loft("beak", 0.24, 0.50, section([(0.24, 0.050, 0.028, 0.012), (0.40, 0.042, 0.026, 0.008), (0.50, 0.032, 0.026, 0.0015)], p=2.1, ridge=0.003))
    finish(beak, B, M["carapace"], bevel=0.0010)

    with rig("Spine"):
        sp = loft_plate("heat_spine", -0.20, 0.20, car, 66, 114, off=0.0006, thick=0.0070, taper=0.2)
        cut(sp, [rbox("spine_vent", (-0.12 + i * 0.05, 0, 0.088), (0.012, 0.030, 0.020), 0.003) for i in range(7)])
        finish(sp, B, M["violet"], bevel=0.0009, angle=35)
    for i in range(7):
        finish(rbox("spine_glow", (-0.12 + i * 0.05, 0, 0.080), (0.010, 0.018, 0.004), 0.002), G, M["glow"], bevel=0.0)

    frame = loft("frame", -0.26, 0.10, section([(-0.26, 0.010, -0.036, 0.016), (0.0, 0.012, -0.044, 0.020), (0.10, 0.010, -0.036, 0.020)], p=3.2), na=24 if high() else 12)
    finish(frame, D, M["gunmetal"], bevel=0.0012)
    g = ext_xz("grip", rounded([(-0.090, -0.040), (-0.030, -0.040), (-0.040, -0.086), (-0.054, -0.144), (-0.092, -0.138), (-0.088, -0.086)], 0.008), -0.016, 0.016)
    finish(g, D, M["flesh"], bevel=0.0055, angle=25, segs=3)
    guard = ext_xz("guard", rounded(band([(0.030, -0.042), (0.030, -0.066), (0.002, -0.078), (-0.032, -0.072)], 0.007), 0.002), -0.0055, 0.0055)
    finish(guard, D, M["gunmetal"], bevel=0.0015)
    t = ext_xz("trigger", [(0.006, -0.042), (0.014, -0.042), (0.012, -0.056), (0.002, -0.066), (-0.002, -0.062), (0.006, -0.052)], -0.0028, 0.0028)
    finish(t, T, M["chrome"], bevel=0.0006)
    pts = [(-0.095, -0.132), (-0.18, -0.112), (-0.27, -0.084), (-0.34, -0.054), (-0.385, -0.018), (-0.39, 0.010)]
    st = ext_xz("stock", rounded(band(pts, [0.028, 0.032, 0.034, 0.032, 0.028, 0.022]), 0.005), -0.018, 0.018)
    finish(st, B, M["carapace"], bevel=0.0075, angle=25, segs=3)
    fin = ext_xz("fin", rounded([(0.06, -0.040), (0.40, -0.030), (0.44, -0.036), (0.30, -0.056), (0.10, -0.064)], 0.006), -0.006, 0.006)
    finish(fin, B, M["carapace"], bevel=0.0025, angle=25, segs=3)


RELOAD = {
    "length": 2.2,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Spine": (-0.20, 0.0, 0.086)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.25, (0, 0, -0.01), (18, -6, 0)), (1.70, (0, 0, -0.01), (18, -6, 0)), (1.95, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
        "Spine": [(0.0, (0, 0, 0), (0, 0, 0)), (0.25, (0, 0, 0), (0, 0, 0)), (0.50, (0, 0, 0.004), (0, -16, 0)), (1.45, (0, 0, 0.004), (0, -16, 0)), (1.70, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
    },
}


def reload_fx(sc, empties, fps):
    from vy_plasma_rifle import _emit_mat, _sphere
    steam = _emit_mat("FX_Steam", (0.78, 0.92, 1.0, 1), 1.6, alpha=0.45)
    gun = empties["Gun"]
    sc.frame_set(1)
    n = 0
    for s in (-1, 1):
        for x in COIL_X[::2]:
            loc = (x, s * 0.034, -0.004)
            p = _sphere("steam%d" % n, loc, 0.010, steam)
            p.parent = gun; p.matrix_parent_inverse = gun.matrix_world.inverted()
            t0 = 0.45 + (n % 7) * 0.07; n += 1
            for t, l, k in ((t0 - 0.01, loc, 0.0), (t0, loc, 0.3), (t0 + 0.4, (x, s * 0.07, 0.04), 1.5), (t0 + 0.8, (x - 0.01, s * 0.09, 0.08), 0.0)):
                p.location = l; p.scale = (k, k, k)
                p.keyframe_insert("location", frame=1 + t * fps); p.keyframe_insert("scale", frame=1 + t * fps)
