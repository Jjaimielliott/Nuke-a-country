"""Axiom Collective - Coherence Sniper (special, precision beam). Original design: a very long white
barrel shroud wrapped in gold coherence bands with a glowing focusing line, a long precision scope
on a gold mount, a sliding side cell port, black chassis, adjustable white stock with cheek riser.

Reload (energy cell): the side port cover slides forward, the cell ejects sideways, a fresh one seats.
"""
from axiom_kit import *

GAME_ID = "AxiomCoherenceSniper"
ID = "AXCoherenceSniper"
DETAILS = [((0.02, 0, 0.0), (0.4, -1.0, 0.4), 0.40), ((0.55, 0, 0.01), (0.3, -1.0, 0.3), 0.40)]
CELL = (-0.050, 0.050, 0.006)


def build(M):
    rec = loft("receiver", -0.20, 0.20, section([(-0.20, 0.038, -0.030, 0.022), (-0.10, 0.046, -0.038, 0.027), (0.14, 0.046, -0.036, 0.026), (0.20, 0.036, -0.026, 0.022)], p=1.7), na=28 if high() else 14)
    cut(rec, [rbox("cell_port", (0.0, 0.027, CELL[2]), (0.110, 0.020, 0.026), 0.006)])
    finish(rec, B, M["ceramic"], bevel=0.0014)
    inlay(M, -0.18, 0.18, 0.030, 0.0265)
    with rig("Cell"):
        power_cell(M, CELL[0], CELL[1], CELL[2], r=0.0105)
    with rig("Port"):
        pc = rbox("port_cover", (0.0, 0.0285, CELL[2]), (0.112, 0.003, 0.028), 0.006)
        cut(pc, [rbox("port_win", (0.0, 0.0285, CELL[2]), (0.070, 0.01, 0.008), 0.003)])
        finish(pc, B, M["pearl"], bevel=0.0006)
    shroud = loft("shroud", 0.19, 0.80, section([(0.19, 0.022, -0.018, 0.019), (0.50, 0.018, -0.014, 0.016), (0.80, 0.013, -0.009, 0.011)], p=1.8), na=24 if high() else 12)
    finish(shroud, B, M["ceramic"], bevel=0.0010)
    for i in range(7):
        x = 0.24 + i * 0.075
        r = 0.022 - i * 0.0012
        finish(cyl("coh_band", r, x - 0.006, x + 0.006, "X", 0, 0.002, segs=6), T, M["gold"], bevel=0.0006)
    for s in (-1, 1):
        finish(rbox("focus_line", (0.50, s * 0.016, 0.002), (0.56, 0.0016, 0.0024), 0.001), G, M["glow"], bevel=0.0)
    em = cyl("emitter", 0.012, 0.79, 0.83, "X", 0, 0.002, segs=6, r2=0.008)
    cut(em, [cyl("em_bore", 0.0045, 0.78, 0.84, "X", 0, 0.002, segs=20)])
    finish(em, T, M["gold"], bevel=0.0006)
    finish(cyl("em_lens", 0.0046, 0.80, 0.825, "X", 0, 0.002, segs=20), G, M["glow"], bevel=0.0)
    # scope on a gold mount
    sc = loft("scope", -0.12, 0.16, section([(-0.12, 0.096, 0.064, 0.016), (-0.08, 0.090, 0.070, 0.012), (0.08, 0.090, 0.070, 0.012), (0.16, 0.100, 0.060, 0.020)], p=2.0), na=28 if high() else 14)
    finish(sc, B, M["ceramic"], bevel=0.0010)
    for x in (-0.12, 0.16):
        finish(cyl("scope_ring", 0.0185, x - 0.003, x + 0.003, "X", 0, 0.080, segs=32), T, M["gold"], bevel=0.0004)
    finish(cyl("scope_lens", 0.0150, 0.158, 0.164, "X", 0, 0.080, segs=32), G, M["glow"], bevel=0.0)
    finish(rbox("mount", (0.02, 0, 0.056), (0.12, 0.014, 0.016), 0.004), T, M["gold"], bevel=0.0008)
    # chassis, grip, trigger, stock with cheek riser
    ch = ext_xz("chassis", rounded([(-0.20, -0.028), (0.24, -0.028), (0.24, -0.044), (0.10, -0.048), (-0.20, -0.044)], 0.004), -0.020, 0.020)
    finish(ch, D, M["black"], bevel=0.0014)
    black_grip(M, -0.050, -0.040, rake=1.1, h=0.110, w=0.030)
    guard_trigger(M, 0.000, -0.046, length=0.060)
    st = ext_xz("stock", rounded([(-0.20, 0.036), (-0.20, -0.040), (-0.30, -0.074), (-0.42, -0.080), (-0.44, 0.030), (-0.40, 0.040)], [0.004, 0.006, 0.010, 0.006, 0.006, 0.006]), -0.016, 0.016)
    cut(st, [ext_xz("stock_hole", rounded([(-0.23, 0.020), (-0.23, -0.030), (-0.30, -0.054), (-0.38, -0.058), (-0.38, 0.020)], 0.008), -0.03, 0.03)])
    finish(st, B, M["ceramic"], bevel=0.0020)
    finish(rbox("cheek", (-0.33, 0, 0.050), (0.12, 0.026, 0.016), 0.006, axis="X"), D, M["black"], bevel=0.0012)
    finish(rbox("butt", (-0.446, 0, -0.022), (0.012, 0.032, 0.110), 0.004), D, M["black"], bevel=0.0012)
    inlay(M, -0.42, -0.22, 0.034, 0.0162)


RELOAD = {
    "length": 2.4,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Cell": (0.0, 0.0, CELL[2]), "Port": (0.0, 0.0285, CELL[2])},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.25, (0, 0, -0.01), (24, -6, 0)), (1.95, (0, 0, -0.01), (24, -6, 0)), (2.20, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
        "Port": [(0.0, (0, 0, 0), (0, 0, 0)), (0.25, (0, 0, 0), (0, 0, 0)), (0.45, (0.090, 0.002, 0), (0, 0, 0)), (1.60, (0.090, 0.002, 0), (0, 0, 0)), (1.80, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
        "Cell": [(0.0, (0, 0, 0), (0, 0, 0)), (0.50, (0, 0, 0), (0, 0, 0)), (0.70, (0, 0.12, 0.02), (0, 0, 20)), (0.72, (0, 0.13, 0.02), (0, 0, 20), 0.0),
                 (0.95, (0, 0.10, 0), (0, 0, 0), 0.0), (0.97, (0, 0.10, 0), (0, 0, 0)), (1.30, (0, 0.003, 0), (0, 0, 0)), (1.40, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
    },
}
