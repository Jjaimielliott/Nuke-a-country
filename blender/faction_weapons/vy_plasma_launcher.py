"""Veydran Covenant - Plasma Rocket Launcher (heavy, explosive plasma). Original design: a fat shoulder tube
under a heavy armoured carapace, a raised finned collar at the middle, a flared emitter mouth with a
plasma iris, glowing side vents, a shoulder cradle and two grips.

Reload (vent): the top hatch swings open, steam, a glowing plasma charge drops into the chamber, hatch seals.
"""
from veydran_kit import *

GAME_ID = "VeydranPlasmaLauncher"
ID = "VYPlasmaLauncher"
DETAILS = [((0.40, 0, 0.0), (0.5, -1.0, 0.3), 0.50)]

TUBE = [(-0.42, 0.040, -0.040, 0.036), (-0.36, 0.060, -0.056, 0.054), (0.10, 0.064, -0.060, 0.058), (0.42, 0.060, -0.056, 0.054), (0.52, 0.066, -0.062, 0.060), (0.56, 0.070, -0.066, 0.064)]
TOP = [(-0.38, 0.090, 0.010, 0.050), (-0.20, 0.108, 0.020, 0.060), (0.20, 0.100, 0.020, 0.058), (0.42, 0.080, 0.020, 0.048), (0.50, 0.068, 0.026, 0.030)]


def build(M):
    tube = loft("tube", -0.42, 0.56, section(TUBE, p=2.2))
    cut(tube, [cyl("bore", 0.040, 0.40, 0.60, "X", 0, 0, segs=48)] +
        [box("vent", (0.20 + i * 0.04, s * 0.058, -0.020), (0.012, 0.016, 0.040), rot=[("Y", 28)]) for s in (-1, 1) for i in range(4)])
    finish(tube, D, M["gunmetal"], bevel=0.0015)
    for s in (-1, 1):
        finish(rbox("vent_glow", (0.26, s * 0.050, -0.020), (0.17, 0.004, 0.044), 0.004), G, M["glow"], bevel=0.0)
    iris = cyl("iris", 0.040, 0.50, 0.52, "X", 0, 0, segs=48)
    cut(iris, [cyl("iris_hole", 0.020, 0.49, 0.53, "X", 0, 0, segs=40)] + [box("iris_cut", (0.51, 0, 0), (0.03, 0.006, 0.09), rot=[("X", a)]) for a in (0, 60, 120)])
    finish(iris, T, M["chrome"], bevel=0.0006)
    finish(cyl("iris_core", 0.020, 0.495, 0.515, "X", 0, 0, segs=40), G, M["glow"], bevel=0.0)

    top = section(TOP, p=2.3, ridge=0.010)
    rear = loft("top_rear", -0.38, -0.08, top)
    finish(rear, B, M["carapace"], bevel=0.0016)
    front = loft("top_front", 0.12, 0.50, top)
    cut(front, [box("crack", (0.30, s * 0.055, 0.06), (0.002, 0.03, 0.09), rot=[("Y", -20)]) for s in (-1, 1)])
    finish(front, B, M["carapace"], bevel=0.0016)
    for x0, x1, a0, a1 in ((-0.36, -0.10, -10, 50), (0.14, 0.46, -10, 50)):
        mirror_plate("scale", x0, x1, top, a0, a1, B, M["violet"], thick=0.0060, taper=0.15)
    with rig("Hatch"):
        h = loft("hatch", -0.076, 0.116, top)
        finish(h, B, M["violet"], bevel=0.0016)
        finish(loft_plate("hatch_crest", -0.07, 0.11, top, 70, 110, thick=0.006, taper=0.2), T, M["chrome"], bevel=0.0008, angle=35)
    with rig("Charge"):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=0.032)
        orb = mesh_object("charge", bm)
        orb.location = (0.02, 0, 0.040)
        apply_mods(orb)
        orb.data.transform(orb.matrix_world); orb.matrix_world.identity()
        finish(orb, G, M["glow"], bevel=0.0)
    # finned collar around the middle
    collar = loft("collar", -0.10, 0.14, section([(-0.10, 0.074, -0.068, 0.068), (0.02, 0.084, -0.076, 0.076), (0.14, 0.074, -0.068, 0.068)], p=2.2))
    cut(collar, [cyl("collar_bore", 0.062, -0.12, 0.16, "X", 0, 0, segs=48), box("collar_top", (0.02, 0, 0.09), (0.30, 0.13, 0.08))])
    finish(collar, B, M["violet"], bevel=0.0015)
    for s in (-1, 1):
        fin = ext_xz("collar_fin", rounded([(-0.06, 0.000), (0.10, 0.000), (0.14, 0.040), (0.02, 0.074), (-0.04, 0.050)], 0.006), s * 0.076 - 0.005, s * 0.076 + 0.005)
        finish(fin, B, M["carapace"], bevel=0.0020)

    # grips + shoulder cradle
    for x, h in ((-0.04, 0.12), (0.26, 0.10)):
        g = ext_xz("grip", rounded([(x - 0.030, -0.054), (x + 0.020, -0.054), (x + 0.010, -0.054 - h * 0.5), (x - 0.004, -0.054 - h), (x - 0.040, -0.050 - h), (x - 0.036, -0.054 - h * 0.5)], 0.008), -0.016, 0.016)
        finish(g, D, M["flesh"], bevel=0.0055, angle=25, segs=3)
    t = ext_xz("trigger", [(-0.010, -0.058), (-0.002, -0.058), (-0.004, -0.072), (-0.014, -0.082), (-0.018, -0.078), (-0.010, -0.068)], -0.003, 0.003)
    finish(t, T, M["chrome"], bevel=0.0006)
    cr = ext_xz("cradle", rounded(band([(-0.10, -0.050), (-0.18, -0.080), (-0.30, -0.086), (-0.40, -0.060)], 0.026), 0.006), -0.024, 0.024)
    finish(cr, B, M["carapace"], bevel=0.0070, angle=25, segs=3)


RELOAD = {
    "length": 2.8,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Hatch": (-0.076, 0.0, 0.10), "Charge": (0.02, 0.0, 0.04)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0, -0.02), (14, -8, 0)), (2.25, (0, 0, -0.02), (14, -8, 0)), (2.55, (0, 0, 0), (0, 0, 0)), (2.8, (0, 0, 0), (0, 0, 0))],
        "Hatch": [(0.0, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0, 0), (0, 0, 0)), (0.60, (0, 0, 0), (0, -55, 0)), (1.95, (0, 0, 0), (0, -55, 0)), (2.25, (0, 0, 0), (0, 0, 0)), (2.8, (0, 0, 0), (0, 0, 0))],
        "Charge": [(0.0, (0, 0, 0), (0, 0, 0), 0.0), (0.90, (0, 0, 0.22), (0, 0, 0), 0.0), (0.92, (0, 0, 0.22), (0, 0, 0), 0.4), (1.40, (0, 0, 0.05), (0, 0, 0), 1.0),
                   (1.70, (0, 0, 0), (0, 0, 0), 1.0), (2.8, (0, 0, 0), (0, 0, 0), 1.0)],
    },
}
