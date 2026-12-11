"""Axiom Collective - Gauss Cannon (heavy, anti-armour). Original design: a massive white shoulder cannon with
an open rectangular twin-rail accelerator wrapped in gold coil collars and amber field lines, a boxy
breech body with a top carry fin, a heavy slug drum under the breech and two black grips.

Reload: the slug drum drops and a fresh drum is pushed up; the breech cover slams forward.
"""
from axiom_kit import *

GAME_ID = "AxiomGaussCannon"
ID = "AXGaussCannon"
DETAILS = [((0.30, 0, 0.0), (0.4, -1.0, 0.3), 0.50)]


def build(M):
    sec = section([(-0.42, 0.050, -0.050, 0.040), (-0.34, 0.072, -0.066, 0.052), (0.08, 0.072, -0.066, 0.052), (0.16, 0.060, -0.054, 0.046)], p=1.6, ridge=0.006)
    body = loft("breech", -0.42, 0.16, sec, na=32 if high() else 16)
    cut(body, [rbox("drum_well", (-0.10, 0, -0.064), (0.110, 0.070, 0.030), 0.006, axis="Z")])
    finish(body, B, M["ceramic"], bevel=0.0018)
    mirror_plate("plate", -0.38, -0.12, sec, -15, 40, B, M["pearl"], thick=0.0045, taper=0.2)
    mirror_plate("plate", -0.06, 0.14, sec, 10, 55, B, M["pearl"], thick=0.0045, taper=0.2)
    inlay(M, -0.40, 0.14, 0.040, 0.0522)
    glow_line(M, -0.30, 0.00, -0.020, 0.0522)
    # twin-rail accelerator
    for s in (-1, 1):
        r = ext_xz("rail", rounded([(0.10, -0.030), (0.78, -0.024), (0.80, -0.010), (0.80, 0.030), (0.10, 0.034)], 0.004), s * 0.022 - 0.008, s * 0.022 + 0.008)
        cut(r, [rbox("rail_win", (0.30 + i * 0.12, s * 0.022, 0.002), (0.070, 0.03, 0.030), 0.006) for i in range(4)])
        finish(r, B, M["ceramic"], bevel=0.0014)
        finish(rbox("field_line", (0.45, s * 0.0135, 0.002), (0.62, 0.002, 0.010), 0.002), G, M["glow"], bevel=0.0)
    for i in range(5):
        x = 0.22 + i * 0.12
        col = rbox("coil_collar", (x, 0, 0.002), (0.022, 0.070, 0.082), 0.010, axis="X")
        cut(col, [rbox("collar_hole", (x, 0, 0.002), (0.04, 0.028, 0.050), 0.006, axis="X")])
        finish(col, T, M["gold"], bevel=0.0010)
    finish(rbox("slug_glow", (0.46, 0, 0.002), (0.66, 0.010, 0.010), 0.004, axis="X"), G, M["glow"], bevel=0.0)
    # top carry fin, grips, trigger
    fin = ext_xz("fin", rounded([(-0.32, 0.070), (0.10, 0.068), (0.16, 0.074), (0.04, 0.104), (-0.26, 0.106)], 0.008), -0.008, 0.008)
    cut(fin, [rbox("fin_hole", (-0.10, 0, 0.090), (0.20, 0.03, 0.016), 0.006)])
    finish(fin, B, M["ceramic"], bevel=0.0020)
    finish(rbox("fin_edge", (-0.10, 0, 0.106), (0.30, 0.010, 0.003), 0.0015), T, M["gold"], bevel=0.0)
    black_grip(M, 0.010, -0.066, rake=1.0, h=0.110, w=0.032)
    guard_trigger(M, 0.060, -0.070, length=0.060)
    fg = ext_xz("foregrip", rounded([(0.12, -0.054), (0.16, -0.054), (0.156, -0.130), (0.124, -0.134)], 0.008), -0.014, 0.014)
    finish(fg, D, M["black"], bevel=0.0024)
    finish(rbox("shoulder_pad", (-0.425, 0, -0.004), (0.014, 0.070, 0.120), 0.008, axis="X"), D, M["black"], bevel=0.0016)
    with rig("Drum"):
        d = cyl("drum", 0.040, -0.150, -0.050, "X", 0, -0.088, segs=12)
        finish(d, B, M["pearl"], bevel=0.0012)
        for x in (-0.14, -0.10, -0.06):
            finish(cyl("drum_ring", 0.0412, x - 0.003, x + 0.003, "X", 0, -0.088, segs=12), T, M["gold"], bevel=0.0004)
        for k in range(6):
            a = 2 * math.pi * k / 6
            finish(cyl("slug", 0.0065, -0.152, -0.146, "X", 0.024 * math.cos(a), -0.088 + 0.024 * math.sin(a), segs=12), G, M["glow"], bevel=0.0)
    with rig("Cover"):
        cv = loft_plate("breech_cover", -0.30, -0.10, sec, 50, 130, off=0.0008, thick=0.005, taper=0.3)
        finish(cv, T, M["gold"], bevel=0.0008, angle=35)


RELOAD = {
    "length": 3.0,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Drum": (-0.10, 0.0, -0.088), "Cover": (-0.20, 0.0, 0.07)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0, -0.02), (-18, -6, 0)), (2.40, (0, 0, -0.02), (-18, -6, 0)), (2.70, (0, 0, 0), (0, 0, 0)), (3.0, (0, 0, 0), (0, 0, 0))],
        "Cover": [(0.0, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0, 0), (0, 0, 0)), (0.55, (-0.08, 0, 0.004), (0, 0, 0)), (2.10, (-0.08, 0, 0.004), (0, 0, 0)), (2.30, (0, 0, 0), (0, 0, 0)), (3.0, (0, 0, 0), (0, 0, 0))],
        "Drum": [(0.0, (0, 0, 0), (0, 0, 0)), (0.55, (0, 0, 0), (0, 0, 0)), (0.85, (0, 0, -0.20), (20, 0, 0)), (0.88, (0, 0, -0.22), (20, 0, 0), 0.0),
                 (1.20, (0, 0, -0.18), (0, 0, 0), 0.0), (1.23, (0, 0, -0.18), (0, 0, 0)), (1.70, (0, 0, -0.006), (0, 0, 0)), (1.85, (0, 0, 0), (0, 0, 0)), (3.0, (0, 0, 0), (0, 0, 0))],
    },
}
