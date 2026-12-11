"""Kethar Dominion - Red Plasma SMG (primary, high rate). Original design: a low black SMG with a fat red
plasma chamber glowing through a cage of jagged ribs on top, twin stubby barrels, saw-tooth side fins,
a crimson magazine-style heat sink and a folding spiked stock.

Reload (plasma vent): the rib cage hinges up, the red heat sink drops out, a fresh one slots in, cage slams.
"""
from kethar_kit import *

GAME_ID = "KetharPlasmaSMG"
ID = "KDPlasmaSMG"
DETAILS = [((0.0, 0, 0.04), (0.4, -1.0, 0.5), 0.32)]


def build(M):
    rec = loft("receiver", -0.15, 0.16, section([(-0.15, 0.030, -0.030, 0.022), (-0.08, 0.036, -0.036, 0.025), (0.12, 0.034, -0.034, 0.025), (0.16, 0.026, -0.024, 0.020)], p=4.0), na=24 if high() else 12)
    finish(rec, B, M["gunmetal"], bevel=0.0014)
    finish(cyl("chamber", 0.020, -0.08, 0.10, "X", 0, 0.040, segs=24), G, M["glow"], bevel=0.0)
    for x in (-0.09, 0.11):
        finish(cyl("chamber_cap", 0.024, x - 0.008, x + 0.008, "X", 0, 0.040, segs=8), B, M["gunmetal"], bevel=0.0008)
    with rig("Cage"):
        for i in range(6):
            x = -0.07 + i * 0.032
            rib = ext_yz("rib", rounded([(-0.026, 0.030), (-0.020, 0.064), (0.0, 0.076), (0.020, 0.064), (0.026, 0.030), (0.020, 0.030), (0.012, 0.060), (0.0, 0.066),
                                         (-0.012, 0.060), (-0.020, 0.030)], 0.002), x - 0.005, x + 0.005)
            finish(rib, B, M["black"], bevel=0.0008)
            finish(spike("rib_spike", (x, 0, 0.074), (-0.5, 0, 1.0), 0.020, 0.0045), T, M["bone"], bevel=0.0)
        finish(rbox("cage_spine", (0.01, 0, 0.074), (0.18, 0.010, 0.006), 0.002), B, M["crimson"], bevel=0.0006)
    for s in (-1, 1):
        fin = ext_xz("side_fin", saw(-0.12, 0.14, -0.012, 6, 0.014, back=0.55) + [(0.14, -0.020), (-0.12, -0.020)], min(s * 0.025, s * 0.029), max(s * 0.025, s * 0.029))
        finish(fin, B, M["crimson"], bevel=0.0008)
    for z in (0.012, -0.012):
        finish(cyl("barrel", 0.0085, 0.15, 0.25, "X", 0, z, segs=8), D, M["black"], bevel=0.0006)
        finish(cyl("barrel_glow", 0.0050, 0.245, 0.252, "X", 0, z, segs=12), G, M["glow"], bevel=0.0)
    with rig("Sink"):
        sk = ext_xz("heat_sink", rounded([(0.010, -0.030), (0.060, -0.030), (0.070, -0.110), (0.024, -0.114)], 0.004), -0.012, 0.012)
        cut(sk, [box("sink_fin", (0.040, s * 0.012, -0.050 - i * 0.014), (0.05, 0.004, 0.004)) for s in (-1, 1) for i in range(4)])
        finish(sk, B, M["crimson"], bevel=0.0010)
        finish(rbox("sink_glow", (0.044, 0, -0.104), (0.036, 0.020, 0.006), 0.002), G, M["glow"], bevel=0.0)
    grip(M, -0.050, -0.030, h=0.100, w=0.030)
    trigger(M, -0.016, -0.032)
    for y in (-0.012, 0.012):
        finish(cyl("stock_rail", 0.004, -0.30, -0.14, "X", y, -0.004, segs=8), D, M["black"], bevel=0.0)
    bp = ext_xz("stock_butt", rounded([(-0.31, 0.022), (-0.29, 0.022), (-0.29, -0.052), (-0.31, -0.058)], 0.004), -0.017, 0.017)
    finish(bp, B, M["black"], bevel=0.0012)
    for k in range(2):
        finish(spike("butt_spike", (-0.30, 0, 0.020 - k * 0.07), (-0.6, 0, 1.0 - k * 2), 0.024, 0.005), T, M["bone"], bevel=0.0)


RELOAD = {
    "length": 1.8,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Cage": (-0.09, 0.0, 0.070), "Sink": (0.040, 0.0, -0.070)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, -0.01), (22, -6, 0)), (1.35, (0, 0, -0.01), (22, -6, 0)), (1.55, (0, 0, 0), (0, 0, 0)), (1.8, (0, 0, 0), (0, 0, 0))],
        "Cage": [(0.0, (0, 0, 0), (0, 0, 0)), (0.15, (0, 0, 0), (0, 0, 0)), (0.35, (0, 0, 0), (0, -35, 0)), (1.10, (0, 0, 0), (0, -35, 0)), (1.25, (0, 0, 0), (0, 0, 0)), (1.8, (0, 0, 0), (0, 0, 0))],
        "Sink": [(0.0, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0, 0), (0, 0, 0)), (0.50, (0.01, 0, -0.16), (0, 12, 0)), (0.52, (0.01, 0, -0.17), (0, 12, 0), 0.0),
                 (0.75, (0, 0, -0.13), (0, 0, 0), 0.0), (0.77, (0, 0, -0.13), (0, 0, 0)), (1.00, (0, 0, -0.004), (0, 0, 0)), (1.06, (0, 0, 0), (0, 0, 0)), (1.8, (0, 0, 0), (0, 0, 0))],
    },
}
