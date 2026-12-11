"""Veydran Covenant - Beam Sniper (special, charged beam). Original design: a long lean carapace with a
high swept crest carrying an organic sensor sight, an open twin-rail barrel with a glowing beam core
running between the rails, a capacitor sleeve with vents, and a hooked shoulder stock.

Reload (vent): the capacitor sleeve slides back exposing its glow, vents steam, slides home.
"""
from veydran_kit import *

GAME_ID = "VeydranBeamSniper"
ID = "VYBeamSniper"
DETAILS = [((0.02, 0, 0.09), (0.4, -1.0, 0.5), 0.40), ((0.55, 0, 0.0), (0.3, -1.0, 0.3), 0.42)]

CAR = [(-0.44, 0.020, 0.000, 0.010), (-0.41, 0.058, -0.016, 0.026), (-0.30, 0.080, -0.020, 0.034), (-0.12, 0.084, 0.000, 0.034),
       (0.06, 0.070, 0.010, 0.028), (0.20, 0.050, 0.012, 0.018), (0.26, 0.040, 0.014, 0.006)]


def build(M):
    car = section(CAR, p=2.3, ridge=0.006)
    shell = loft("shell", -0.44, 0.26, car)
    cut(shell, [box("crack", (x, s * 0.034, 0.040), (0.0018, 0.03, 0.09), rot=[("Y", a), ("X", s * 6)]) for s in (-1, 1) for x, a in ((-0.33, -18), (-0.20, 20), (0.05, -22))])
    finish(shell, B, M["carapace"], bevel=0.0015)
    for x0, x1, a0, a1 in ((-0.40, -0.26, -25, 35), (-0.30, -0.12, 20, 62), (-0.05, 0.16, -10, 45)):
        mirror_plate("scale", x0, x1, car, a0, a1, B, M["violet"], thick=0.0050, taper=0.15)

    # high swept crest + sensor sight
    crest = ext_xz("crest", rounded([(-0.20, 0.070), (0.10, 0.060), (0.18, 0.066), (0.06, 0.094), (-0.08, 0.104), (-0.18, 0.090)], [0.004, 0.008, 0.002, 0.012, 0.010, 0.006]), -0.006, 0.006)
    finish(crest, B, M["violet"], bevel=0.0020, angle=28)
    sens = loft("sensor", -0.10, 0.06, section([(-0.10, 0.118, 0.096, 0.008), (-0.06, 0.124, 0.094, 0.013), (0.03, 0.122, 0.096, 0.012), (0.06, 0.114, 0.102, 0.006)], p=2.2))
    finish(sens, B, M["carapace"], bevel=0.0012)
    finish(cyl("sensor_eye", 0.0085, 0.050, 0.062, "X", 0, 0.110, segs=28), G, M["glow"], bevel=0.0)
    finish(cyl("sensor_rear", 0.0090, -0.104, -0.096, "X", 0, 0.109, segs=28), T, M["chrome"], bevel=0.0005)

    # open twin-rail barrel with a beam core between the rails
    for s in (-1, 1):
        rail = loft("rail", 0.20, 0.80, section([(0.20, 0.026, -0.012, 0.008), (0.55, 0.020, -0.010, 0.007), (0.80, 0.012, -0.006, 0.0035)], p=1.9), na=16 if high() else 8)
        move(rail, (0, s * 0.014, 0))
        finish(rail, B, M["violet"], bevel=0.0009)
        for x in (0.36, 0.50, 0.64):
            finish(rbox("rail_clamp", (x, s * 0.012, 0.006), (0.012, 0.010, 0.038), 0.003), T, M["chrome"], bevel=0.0005)
    finish(cyl("beam_core", 0.0042, 0.24, 0.78, "X", 0, 0.006, segs=20), G, M["glow"], bevel=0.0)
    finish(cyl("beam_tip", 0.0062, 0.78, 0.80, "X", 0, 0.006, segs=20, r2=0.0015), G, M["glow"], bevel=0.0)
    with rig("Sleeve"):
        sl = loft("capacitor", 0.20, 0.32, section([(0.20, 0.022, -0.020, 0.026), (0.26, 0.024, -0.022, 0.027), (0.32, 0.018, -0.016, 0.022)], p=2.6))
        cut(sl, [box("cap_vent", (0.23 + i * 0.022, s * 0.027, 0.0), (0.008, 0.012, 0.028), rot=[("Y", 25)]) for s in (-1, 1) for i in range(4)])
        finish(sl, B, M["violet"], bevel=0.0012)
    finish(cyl("cap_core", 0.0165, 0.205, 0.315, "X", 0, 0.001, segs=32), G, M["glow"], bevel=0.0)

    # frame, grip, guard, hooked stock
    frame = loft("frame", -0.30, 0.22, section([(-0.30, 0.010, -0.034, 0.016), (0.10, 0.012, -0.040, 0.020), (0.22, 0.010, -0.026, 0.018)], p=3.2), na=24 if high() else 12)
    finish(frame, D, M["gunmetal"], bevel=0.0012)
    g = ext_xz("grip", rounded([(-0.090, -0.034), (-0.032, -0.034), (-0.042, -0.080), (-0.056, -0.140), (-0.094, -0.134), (-0.090, -0.080)], 0.008), -0.016, 0.016)
    finish(g, D, M["flesh"], bevel=0.0055, angle=25, segs=3)
    guard = ext_xz("guard", rounded(band([(0.028, -0.036), (0.028, -0.060), (0.000, -0.072), (-0.034, -0.066)], 0.007), 0.002), -0.0055, 0.0055)
    finish(guard, D, M["gunmetal"], bevel=0.0015)
    t = ext_xz("trigger", [(0.004, -0.036), (0.012, -0.036), (0.010, -0.050), (0.000, -0.060), (-0.004, -0.056), (0.004, -0.046)], -0.0028, 0.0028)
    finish(t, T, M["chrome"], bevel=0.0006)
    pts = [(-0.10, -0.128), (-0.20, -0.104), (-0.30, -0.074), (-0.38, -0.050), (-0.425, -0.014), (-0.43, 0.010)]
    st = ext_xz("stock", rounded(band(pts, [0.028, 0.032, 0.034, 0.032, 0.028, 0.022]), 0.005), -0.018, 0.018)
    finish(st, B, M["carapace"], bevel=0.0075, angle=25, segs=3)
    for s in (-1, 1):
        finish(ext_xz("stock_glow", rounded(band([(x, z - 0.010) for x, z in pts[1:4]], 0.003), 0.001), s * 0.018 - 0.001, s * 0.018 + 0.001), G, M["glow"], bevel=0.0)


RELOAD = {
    "length": 2.4,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Sleeve": (0.26, 0.0, 0.0)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.25, (0, 0, -0.01), (16, -6, 0)), (1.90, (0, 0, -0.01), (16, -6, 0)), (2.15, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
        "Sleeve": [(0.0, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0, 0), (0, 0, 0)), (0.55, (0.11, 0, 0), (0, 0, 0)), (1.60, (0.11, 0, 0), (0, 0, 0)), (1.85, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
    },
}


def reload_fx(sc, empties, fps):
    from vy_plasma_rifle import _emit_mat, _sphere
    steam = _emit_mat("FX_Steam", (0.78, 0.92, 1.0, 1), 1.6, alpha=0.45)
    gun = empties["Gun"]
    sc.frame_set(1)
    for n in range(10):
        x = 0.21 + (n % 5) * 0.022
        s = 1 if n < 5 else -1
        loc = (x, s * 0.03, 0.01)
        p = _sphere("steam%d" % n, loc, 0.010, steam)
        p.parent = gun; p.matrix_parent_inverse = gun.matrix_world.inverted()
        t0 = 0.55 + (n % 5) * 0.08
        for t, l, k in ((t0 - 0.01, loc, 0.0), (t0, loc, 0.3), (t0 + 0.4, (x, s * 0.06, 0.06), 1.6), (t0 + 0.8, (x - 0.01, s * 0.08, 0.10), 0.0)):
            p.location = l; p.scale = (k, k, k)
            p.keyframe_insert("location", frame=1 + t * fps); p.keyframe_insert("scale", frame=1 + t * fps)
