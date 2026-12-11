"""Axiom Collective - Beam SMG (primary, high rate). Original design: a short boxy white receiver with a
gold arch handle over the top, a three-prong gold emitter crown, a black vertical foregrip and a
vertical amber power cell in the mag well ahead of the trigger.

Reload (energy cell): release tab -> cell drops from the well -> fresh cell rises in.
"""
from axiom_kit import *

GAME_ID = "AxiomBeamSMG"
ID = "AXBeamSMG"
DETAILS = [((0.06, 0, -0.02), (0.45, -1.0, 0.3), 0.32)]


def build(M):
    sec = section([(-0.14, 0.040, -0.026, 0.022), (-0.10, 0.050, -0.034, 0.026), (0.10, 0.050, -0.034, 0.026), (0.18, 0.036, -0.020, 0.020)], p=1.6)
    body = loft("receiver", -0.14, 0.18, sec, na=28 if high() else 14)
    cut(body, [rbox("well", (0.040, 0, -0.030), (0.030, 0.024, 0.040), 0.004, axis="Z")] +
        [box("facet", (0.0, s * 0.026, 0.046), (0.40, 0.012, 0.012), rot=[("X", s * 45)]) for s in (-1, 1)])
    finish(body, B, M["ceramic"], bevel=0.0014)
    inlay(M, -0.12, 0.16, 0.012, 0.0262)
    glow_line(M, -0.08, 0.02, -0.010, 0.0262)
    mirror_plate("plate", -0.12, 0.04, sec, -20, 25, B, M["pearl"], thick=0.003, taper=0.25)
    arch = ext_xz("arch", rounded(band([(-0.09, 0.048), (-0.07, 0.080), (0.04, 0.086), (0.10, 0.074), (0.12, 0.048)], 0.010), 0.003), -0.006, 0.006)
    finish(arch, T, M["gold"], bevel=0.0012)
    finish(rbox("sight_glow", (0.0, 0, 0.092), (0.030, 0.006, 0.004), 0.002), G, M["glow"], bevel=0.0)
    # three-prong emitter crown
    finish(cyl("crown_base", 0.016, 0.17, 0.20, "X", 0, 0.008, segs=6), T, M["gold"], bevel=0.0008)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        pr = loft("prong", 0.19, 0.29, section([(0.19, 0.005, -0.005, 0.005), (0.25, 0.0045, -0.0045, 0.0045), (0.29, 0.002, -0.002, 0.0015)], p=1.4), na=8)
        move(pr, (0, 0.013 * math.cos(a), 0.008 + 0.013 * math.sin(a)))
        finish(pr, T, M["gold"], bevel=0.0005)
    finish(cyl("emitter_core", 0.0060, 0.195, 0.27, "X", 0, 0.008, segs=20, r2=0.0025), G, M["glow"], bevel=0.0)
    # vertical foregrip, pistol grip, guard
    fg = ext_xz("foregrip", rounded([(0.110, -0.030), (0.150, -0.030), (0.146, -0.100), (0.116, -0.104)], 0.006), -0.013, 0.013)
    cut(fg, [rbox("fg_ring", (0.131, s * 0.013, -0.050 - i * 0.016), (0.034, 0.004, 0.004), 0.0015) for s in (-1, 1) for i in range(3)])
    finish(fg, D, M["black"], bevel=0.0020)
    black_grip(M, -0.040, -0.026, rake=1.1, h=0.100, w=0.030)
    guard_trigger(M, 0.004, -0.032, length=0.055)
    cage = rbox("cell_cage", (0.040, 0, -0.074), (0.034, 0.034, 0.080), 0.006, axis="Z")
    cut(cage, [rbox("cage_win", (0.040, 0, -0.074), (0.020, 0.06, 0.060), 0.004, axis="Z"), rbox("cage_win2", (0.040, 0, -0.074), (0.06, 0.020, 0.060), 0.004, axis="Z"),
               cyl("cage_bore", 0.0140, -0.13, -0.02, "Z", 0.040, 0.0, segs=28)])
    finish(cage, T, M["gold"], bevel=0.0008)
    with rig("Cell"):
        finish(cyl("cell_core", 0.0095, -0.110, -0.036, "Z", 0.040, 0.0, segs=28), G, M["glow"], bevel=0.0)
        finish(cyl("cell_base", 0.0130, -0.118, -0.108, "Z", 0.040, 0.0, segs=28), B, M["pearl"], bevel=0.0008)
        for z in (-0.090, -0.070, -0.050):
            finish(cyl("cell_ring", 0.0105, z - 0.0015, z + 0.0015, "Z", 0.040, 0.0, segs=28), T, M["gold"], bevel=0.0)
    with rig("Tab"):
        finish(rbox("tab", (0.062, 0, -0.036), (0.008, 0.016, 0.008), 0.002), T, M["gold"], bevel=0.0005)
    st = ext_xz("stock_pad", rounded([(-0.14, 0.030), (-0.20, 0.024), (-0.21, -0.030), (-0.14, -0.024)], 0.006), -0.018, 0.018)
    cut(st, [rbox("pad_hole", (-0.172, 0, 0.0), (0.030, 0.04, 0.026), 0.008)])
    finish(st, B, M["ceramic"], bevel=0.0016)


RELOAD = {
    "length": 1.6,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Cell": (0.040, 0.0, -0.070), "Tab": (0.062, 0.0, -0.036)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, -0.01), (-20, -6, 0)), (1.20, (0, 0, -0.01), (-20, -6, 0)), (1.40, (0, 0, 0), (0, 0, 0)), (1.6, (0, 0, 0), (0, 0, 0))],
        "Tab": [(0.0, (0, 0, 0), (0, 0, 0)), (0.18, (0, 0, 0), (0, 0, 0)), (0.24, (-0.004, 0, 0), (0, 0, 0)), (0.34, (0, 0, 0), (0, 0, 0)), (1.6, (0, 0, 0), (0, 0, 0))],
        "Cell": [(0.0, (0, 0, 0), (0, 0, 0)), (0.26, (0, 0, 0), (0, 0, 0)), (0.46, (0, 0, -0.14), (0, 0, 0)), (0.48, (0, 0, -0.15), (0, 0, 0), 0.0),
                 (0.66, (0, 0, -0.12), (0, 0, 0), 0.0), (0.68, (0, 0, -0.12), (0, 0, 0)), (0.95, (0, 0, -0.004), (0, 0, 0)), (1.02, (0, 0, 0), (0, 0, 0)), (1.6, (0, 0, 0), (0, 0, 0))],
    },
}
