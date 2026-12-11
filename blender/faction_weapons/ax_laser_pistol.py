"""Axiom Collective - Laser Pistol (sidearm, focused beam; free faction starter). Original design: a crisp white
ceramic upper with a gold heat-sink fin, a faceted gold emitter with a glowing focusing lens, a black
grip holding a vertical amber power cell (seen through a slot) and a gold release button.

Reload (energy cell): release button -> cell drops out of the grip -> fresh cell slides up -> charge.
"""
from axiom_kit import *

GAME_ID = "AxiomLaserPistol"
ID = "AXLaserPistol"
DETAILS = [((0.09, 0, 0.02), (0.55, -1.0, 0.35), 0.30)]


def build(M):
    up_sec = section([(-0.060, 0.036, -0.004, 0.012), (-0.040, 0.046, -0.012, 0.016), (0.08, 0.046, -0.012, 0.016), (0.135, 0.036, -0.006, 0.013)], p=1.8)
    upper = loft("upper", -0.060, 0.135, up_sec, na=28 if high() else 14)
    cut(upper, [rbox("serr", (-0.035 + i * 0.006, s * 0.016, 0.022), (0.0025, 0.004, 0.020), 0.0008) for s in (-1, 1) for i in range(5)] +
        [rbox("side_win", (0.055, s * 0.0165, 0.016), (0.060, 0.004, 0.010), 0.003) for s in (-1, 1)])
    finish(upper, B, M["ceramic"], bevel=0.0012, angle=30)
    glow_line(M, 0.028, 0.082, 0.016, 0.0142)
    inlay(M, -0.050, 0.125, 0.036, 0.0158)
    mirror_plate("upper_plate", -0.020, 0.115, up_sec, 40, 75, B, M["pearl"], thick=0.003, taper=0.25)

    # gold heat-sink fin on top
    fin = ext_xz("fin", rounded([(-0.040, 0.044), (0.10, 0.044), (0.125, 0.050), (0.090, 0.058), (-0.020, 0.056)], 0.003), -0.004, 0.004)
    cut(fin, [box("fin_slot", (0.000 + i * 0.020, 0, 0.054), (0.006, 0.02, 0.012)) for i in range(5)])
    finish(fin, T, M["gold"], bevel=0.0006)

    # faceted gold emitter + glowing lens
    em = loft("emitter", 0.130, 0.175, section([(0.130, 0.030, -0.002, 0.011), (0.16, 0.026, 0.002, 0.009), (0.175, 0.021, 0.007, 0.0055)], p=1.3), na=8)
    cut(em, [cyl("em_bore", 0.0045, 0.16, 0.18, "X", 0, 0.014, segs=24)])
    finish(em, T, M["gold"], bevel=0.0007, angle=30)
    finish(cyl("lens", 0.0048, 0.160, 0.174, "X", 0, 0.014, segs=24), G, M["glow"], bevel=0.0)

    # frame, guard, trigger
    frame = ext_xz("frame", rounded([(-0.055, -0.002), (0.110, -0.002), (0.110, -0.016), (0.030, -0.018), (-0.050, -0.016)], 0.003), -0.013, 0.013)
    finish(frame, D, M["black"], bevel=0.0012)
    guard_trigger(M, 0.026, -0.016, length=0.050)

    # grip with a vertical power cell behind a slot
    g = ext_xz("grip", rounded([(-0.052, -0.010), (-0.008, -0.010), (-0.016, -0.050), (-0.028, -0.100), (-0.066, -0.100), (-0.058, -0.050)], 0.005), -0.015, 0.015)
    cut(g, [rbox("cell_slot", (-0.034, s * 0.015, -0.058), (0.010, 0.008, 0.070), 0.004) for s in (-1, 1)] +
        [rbox("cell_well", (-0.034, 0, -0.070), (0.020, 0.024, 0.070), 0.005, axis="Z")])
    finish(g, D, M["black"], bevel=0.0022, angle=30)
    for s in (-1, 1):
        finish(rbox("grip_inlay", (-0.050, s * 0.0148, -0.056), (0.004, 0.002, 0.060), 0.0015), T, M["gold"], bevel=0.0)
    with rig("Cell"):
        finish(cyl("cell_core", 0.0082, -0.098, -0.040, "Z", -0.034, 0.0, segs=28), G, M["glow"], bevel=0.0)
        finish(cyl("cell_base", 0.0110, -0.106, -0.096, "Z", -0.034, 0.0, segs=28), B, M["pearl"], bevel=0.0008)
        for z in (-0.080, -0.062):
            finish(cyl("cell_ring", 0.0090, z - 0.0015, z + 0.0015, "Z", -0.034, 0.0, segs=28), T, M["gold"], bevel=0.0)
    with rig("Release"):
        finish(cyl("release", 0.0040, 0.012, 0.0175, "Y", -0.006, -0.020, segs=20), T, M["gold"], bevel=0.0005)


RELOAD = {
    "length": 1.7,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Cell": (-0.034, 0.0, -0.070), "Release": (-0.006, 0.015, -0.020)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, 0), (-18, 0, 0)), (1.30, (0, 0, 0), (-18, 0, 0)), (1.50, (0, 0, 0), (0, 0, 0)), (1.7, (0, 0, 0), (0, 0, 0))],
        "Release": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, 0), (0, 0, 0)), (0.26, (0, -0.003, 0), (0, 0, 0)), (0.36, (0, 0, 0), (0, 0, 0)), (1.7, (0, 0, 0), (0, 0, 0))],
        "Cell": [(0.0, (0, 0, 0), (0, 0, 0)), (0.28, (0, 0, 0), (0, 0, 0)), (0.48, (0, 0, -0.12), (0, 0, 0)), (0.50, (0, 0, -0.13), (0, 0, 0), 0.0),
                 (0.70, (0, 0, -0.10), (0, 0, 0), 0.0), (0.72, (0, 0, -0.10), (0, 0, 0)), (1.00, (0, 0, -0.004), (0, 0, 0)), (1.08, (0, 0, 0), (0, 0, 0)), (1.7, (0, 0, 0), (0, 0, 0))],
    },
}
