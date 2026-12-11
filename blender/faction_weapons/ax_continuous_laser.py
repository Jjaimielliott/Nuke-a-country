"""Axiom Collective - Continuous Laser (primary, sustained beam). Original design: a bullpup with a big
white body, a stacked lens-array front (gold rings around amber lenses that step down to the muzzle),
a glowing heat-sink ladder on both flanks, a black carry rail and the power cell loaded into the butt.

Reload (energy cell): butt plate swings down, the spent cell slides out the back, a fresh one slides in.
"""
from axiom_kit import *

GAME_ID = "AxiomContinuousLaser"
ID = "AXContinuousLaser"
DETAILS = [((0.30, 0, 0.0), (0.4, -1.0, 0.3), 0.40), ((-0.30, 0, -0.01), (-0.6, -1.0, 0.2), 0.36)]


def build(M):
    sec = section([(-0.36, 0.044, -0.044, 0.028), (-0.20, 0.060, -0.054, 0.032), (0.10, 0.058, -0.050, 0.031), (0.24, 0.046, -0.036, 0.028)], p=1.7, ridge=0.004)
    body = loft("body", -0.36, 0.24, sec, na=32 if high() else 16)
    cut(body, [rbox("ladder", (-0.05, s * 0.032, -0.006), (0.20, 0.010, 0.040), 0.006) for s in (-1, 1)] +
        [cyl("cell_bore", 0.0150, -0.40, -0.18, "X", 0, -0.016, segs=32)])
    finish(body, B, M["ceramic"], bevel=0.0016)
    for s in (-1, 1):
        for i in range(8):
            finish(rbox("rung", (-0.14 + i * 0.026, s * 0.0285, -0.006), (0.010, 0.003, 0.034), 0.002), G, M["glow"], bevel=0.0)
        fr = rbox("ladder_frame", (-0.05, s * 0.0300, -0.006), (0.212, 0.0016, 0.050), 0.006)
        cut(fr, [rbox("frame_hole", (-0.05, s * 0.0300, -0.006), (0.196, 0.01, 0.036), 0.004)])
        finish(fr, T, M["gold"], bevel=0.0)
    inlay(M, -0.34, 0.22, 0.034, 0.0305)
    mirror_plate("plate", -0.34, -0.16, sec, 20, 62, B, M["pearl"], thick=0.004, taper=0.2)
    # lens array: stepped gold rings + amber lenses
    for i in range(5):
        x = 0.24 + i * 0.045
        r = 0.034 - i * 0.004
        ring = cyl("lens_ring", r, x, x + 0.030, "X", 0, 0.0, segs=8)
        cut(ring, [cyl("lens_bore", r - 0.006, x - 0.01, x + 0.04, "X", 0, 0.0, segs=32)])
        finish(ring, T if i % 2 == 0 else B, M["gold"] if i % 2 == 0 else M["ceramic"], bevel=0.0010)
        finish(cyl("lens", r - 0.006, x + 0.010, x + 0.016, "X", 0, 0.0, segs=32), G, M["glow"], bevel=0.0)
    finish(cyl("array_core", 0.008, 0.23, 0.47, "X", 0, 0.0, segs=24), D, M["black"], bevel=0.0)
    # carry rail, grip ahead of the cell, guard
    rail = ext_xz("rail", rounded([(-0.26, 0.058), (0.14, 0.058), (0.14, 0.072), (0.10, 0.080), (-0.22, 0.080), (-0.26, 0.070)], 0.004), -0.008, 0.008)
    cut(rail, [rbox("rail_hole", (-0.06 + i * 0.05, 0, 0.069), (0.030, 0.03, 0.008), 0.003) for i in range(3)])
    finish(rail, D, M["black"], bevel=0.0012)
    black_grip(M, 0.040, -0.050, rake=1.0, h=0.105, w=0.030)
    guard_trigger(M, 0.090, -0.054, length=0.060)
    with rig("Butt"):
        bp = rbox("butt_plate", (-0.366, 0, -0.004), (0.012, 0.050, 0.090), 0.006, axis="X")
        finish(bp, D, M["black"], bevel=0.0012)
        finish(rbox("butt_inlay", (-0.373, 0, -0.004), (0.002, 0.030, 0.060), 0.003, axis="X"), T, M["gold"], bevel=0.0)
    with rig("Cell"):
        power_cell(M, -0.355, -0.195, -0.016, r=0.0135)


RELOAD = {
    "length": 2.2,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Butt": (-0.366, 0.0, -0.049), "Cell": (-0.275, 0.0, -0.016)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.25, (0.04, 0, -0.02), (0, 18, -20)), (1.75, (0.04, 0, -0.02), (0, 18, -20)), (2.0, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
        "Butt": [(0.0, (0, 0, 0), (0, 0, 0)), (0.25, (0, 0, 0), (0, 0, 0)), (0.45, (0, 0, 0), (0, 80, 0)), (1.50, (0, 0, 0), (0, 80, 0)), (1.70, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
        "Cell": [(0.0, (0, 0, 0), (0, 0, 0)), (0.45, (0, 0, 0), (0, 0, 0)), (0.70, (-0.20, 0, 0), (0, 0, 0)), (0.72, (-0.21, 0, 0), (0, 0, 0), 0.0),
                 (0.95, (-0.18, 0, 0), (0, 0, 0), 0.0), (0.97, (-0.18, 0, 0), (0, 0, 0)), (1.35, (-0.004, 0, 0), (0, 0, 0)), (1.45, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
    },
}
