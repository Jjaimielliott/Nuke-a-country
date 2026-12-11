"""Axiom Collective - Particle Rifle (primary, rapid beam). Original design after the four-faction sheet:
a long white ceramic receiver with a swept dorsal fin, a twin gold emitter rail with a glowing beam
channel between the prongs, a sleek optic, a skeletal white stock, black undercarriage and an amber
power cell in a cradle under the receiver.

Reload (energy cell): Release (latch flips, spent cell drops) -> Insert (fresh cell rises in) ->
Charge (latch locks, beam channel lights).
"""
from axiom_kit import *

GAME_ID = "AxiomParticleRifle"
ID = "AXParticleRifle"
DETAILS = [((0.08, 0, -0.04), (0.4, -1.0, -0.2), 0.40), ((0.40, 0, 0.005), (0.4, -1.0, 0.45), 0.38)]

BODY = [(-0.20, 0.046, -0.024, 0.022), (-0.10, 0.058, -0.034, 0.026), (0.05, 0.060, -0.036, 0.027),
        (0.18, 0.052, -0.030, 0.024), (0.27, 0.034, -0.014, 0.018)]
CELL = (0.030, 0.150, -0.050)  # x0, x1, z of the power cell


def build(M):
    body_sec = section(BODY, p=1.7, ridge=0.003)
    body = loft("receiver", -0.20, 0.27, body_sec, na=32 if high() else 16)
    cut(body, [rbox("side_recess", (0.02, s * 0.028, 0.010), (0.20, 0.006, 0.020), 0.004) for s in (-1, 1)] +
        [box("chamfer_cut", (0.22, s * 0.026, 0.050), (0.14, 0.012, 0.012), rot=[("X", s * 40)]) for s in (-1, 1)])
    finish(body, B, M["ceramic"], bevel=0.0016, angle=30)
    for s in (-1, 1):  # recessed pearl panel with gold inlay in each side
        finish(rbox("panel", (0.02, s * 0.0262, 0.010), (0.192, 0.003, 0.016), 0.003), B, M["pearl"], bevel=0.0006)
    inlay(M, -0.17, 0.24, 0.032, 0.0262)
    glow_line(M, -0.07, 0.11, 0.010, 0.0278)
    mirror_plate("shoulder", -0.18, 0.02, body_sec, 18, 62, B, M["ceramic"], thick=0.004, taper=0.2)

    # black undercarriage + power-cell cradle
    under = ext_xz("under", rounded([(-0.17, -0.020), (0.22, -0.020), (0.20, -0.040), (0.160, -0.046), (0.020, -0.046), (-0.040, -0.040), (-0.17, -0.034)], 0.004), -0.021, 0.021)
    cut(under, [cyl("cradle", 0.0128, CELL[0] - 0.004, CELL[1] + 0.004, "X", 0, CELL[2], segs=32)])
    finish(under, D, M["black"], bevel=0.0016)
    for s in (-1, 1):
        cr = ext_xz("cradle_arm", rounded([(CELL[0] - 0.006, -0.040), (CELL[1] + 0.006, -0.040), (CELL[1] + 0.002, -0.062), (CELL[0] - 0.002, -0.062)], 0.004), s * 0.0125, s * 0.0155) if s > 0 else \
            ext_xz("cradle_arm", rounded([(CELL[0] - 0.006, -0.040), (CELL[1] + 0.006, -0.040), (CELL[1] + 0.002, -0.062), (CELL[0] - 0.002, -0.062)], 0.004), -0.0155, -0.0125)
        cut(cr, [rbox("cradle_win", ((CELL[0] + CELL[1]) / 2, s * 0.014, CELL[2]), (0.085, 0.01, 0.010), 0.004)])
        finish(cr, B, M["ceramic"], bevel=0.0008)
    with rig("Cell"):
        power_cell(M, CELL[0], CELL[1], CELL[2], r=0.0115)
    with rig("Latch"):
        lt = ext_xz("latch", rounded([(CELL[1] + 0.004, -0.044), (CELL[1] + 0.016, -0.044), (CELL[1] + 0.014, -0.066), (CELL[1] + 0.006, -0.066)], 0.002), -0.008, 0.008)
        finish(lt, T, M["gold"], bevel=0.0008)

    # swept dorsal fin with a gold edge
    fin = ext_xz("fin", rounded([(-0.15, 0.050), (0.26, 0.044), (0.34, 0.050), (0.24, 0.064), (0.02, 0.074), (-0.12, 0.070)], [0.004, 0.006, 0.002, 0.010, 0.012, 0.006]), -0.007, 0.007)
    finish(fin, B, M["ceramic"], bevel=0.0022, angle=28)
    edge = ext_xz("fin_edge", rounded(band([(0.02, 0.0745), (0.18, 0.068), (0.30, 0.054), (0.34, 0.050)], 0.003), 0.001), -0.0045, 0.0045)
    finish(edge, T, M["gold"], bevel=0.0005)

    # optic: white housing, gold rings, amber lens
    op = loft("optic", -0.075, 0.035, section([(-0.075, 0.094, 0.074, 0.010), (-0.05, 0.098, 0.072, 0.013), (0.01, 0.098, 0.072, 0.013), (0.035, 0.094, 0.076, 0.011)], p=2.2), na=28 if high() else 14)
    finish(op, B, M["ceramic"], bevel=0.001)
    for x in (-0.072, 0.033):
        finish(cyl("optic_ring", 0.0105, x - 0.002, x + 0.002, "X", 0, 0.085, segs=32), T, M["gold"], bevel=0.0004)
    finish(cyl("optic_lens", 0.0080, 0.034, 0.0375, "X", 0, 0.085, segs=32), G, M["glow"], bevel=0.0)
    finish(rbox("optic_mount", (-0.020, 0, 0.068), (0.040, 0.012, 0.012), 0.003), D, M["black"], bevel=0.0008)

    # twin gold emitter prongs, black core barrel, glowing beam channel between them
    for s in (-1, 1):
        pr = loft("prong", 0.20, 0.565, section([(0.20, 0.022, -0.008, 0.007), (0.40, 0.018, -0.006, 0.0065), (0.53, 0.014, -0.004, 0.005), (0.565, 0.010, 0.002, 0.0015)], p=1.6), na=16 if high() else 8)
        move(pr, (0, s * 0.0135, 0))
        finish(pr, T, M["gold"], bevel=0.0008, angle=30)
        for x in (0.30, 0.40, 0.48):  # white collars
            finish(rbox("collar", (x, s * 0.0135, 0.006), (0.010, 0.017, 0.034), 0.003), B, M["ceramic"], bevel=0.0006)
    finish(cyl("core_barrel", 0.0072, 0.25, 0.50, "X", 0, 0.004, segs=28), D, M["black"], bevel=0.0006)
    finish(rbox("beam_channel", (0.39, 0, 0.004), (0.28, 0.0045, 0.0045), 0.0018, axis="X"), G, M["glow"], bevel=0.0)
    finish(cyl("emitter_tip", 0.0058, 0.50, 0.53, "X", 0, 0.004, segs=28, r2=0.0032), G, M["glow"], bevel=0.0)

    # grip, trigger, skeletal stock
    black_grip(M, -0.040, -0.034, rake=1.0, h=0.110, w=0.030)
    guard_trigger(M, 0.010, -0.040, length=0.065)
    st = ext_xz("stock", rounded([(-0.20, 0.040), (-0.20, -0.026), (-0.29, -0.060), (-0.37, -0.066), (-0.385, -0.050), (-0.38, 0.034), (-0.36, 0.046)], [0.004, 0.006, 0.010, 0.006, 0.006, 0.006, 0.006]), -0.016, 0.016)
    cut(st, [ext_xz("stock_hole", rounded([(-0.22, 0.026), (-0.22, -0.016), (-0.29, -0.044), (-0.355, -0.046), (-0.355, 0.026)], 0.008), -0.03, 0.03)])
    finish(st, B, M["ceramic"], bevel=0.0020, angle=30)
    finish(rbox("butt", (-0.388, 0, -0.008), (0.010, 0.030, 0.100), 0.004), D, M["black"], bevel=0.0012)
    inlay(M, -0.35, -0.23, 0.038, 0.0162)


# Reload (energy cell): release -> spent cell drops -> fresh cell rises in -> latch locks
RELOAD = {
    "length": 2.0,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Cell": (0.09, 0.0, CELL[2]), "Latch": (CELL[1] + 0.010, 0.0, -0.044)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.25, (0, 0, -0.01), (-20, -6, 0)), (1.55, (0, 0, -0.01), (-20, -6, 0)),
                (1.75, (0, 0, 0), (0, 0, 0)), (2.0, (0, 0, 0), (0, 0, 0))],
        "Latch": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, 0), (0, 0, 0)), (0.32, (0, 0, 0), (0, 35, 0)), (1.25, (0, 0, 0), (0, 35, 0)),
                  (1.38, (0, 0, 0), (0, 0, 0)), (2.0, (0, 0, 0), (0, 0, 0))],
        "Cell": [(0.0, (0, 0, 0), (0, 0, 0)), (0.32, (0, 0, 0), (0, 0, 0)), (0.55, (0, 0, -0.14), (8, 0, 0)), (0.58, (0, 0, -0.15), (8, 0, 0), 0.0),
                 (0.80, (0, 0, -0.12), (0, 0, 0), 0.0), (0.83, (0, 0, -0.12), (0, 0, 0)), (1.15, (0, 0, -0.004), (0, 0, 0)), (1.25, (0, 0, 0), (0, 0, 0)), (2.0, (0, 0, 0), (0, 0, 0))],
    },
}
