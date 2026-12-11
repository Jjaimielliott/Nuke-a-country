"""Kethar Dominion - Red Plasma Blade (melee, superheated). Original design: a broad brutal cleaver-sword whose
serrated edge is a band of superheated red plasma over a black gunmetal core with crimson vents, a
spiked crossguard, a rubber-wrapped grip and a skull-crusher pommel spike. Blade axis +X.
"""
from kethar_kit import *

GAME_ID = "KetharPlasmaBlade"
ID = "KDPlasmaBlade"
DETAILS = [((0.30, 0, 0.0), (0.3, -1.0, 0.3), 0.40)]


def build(M):
    hilt = loft("hilt", -0.18, 0.0, section([(-0.18, 0.015, -0.015, 0.014), (-0.08, 0.017, -0.017, 0.016), (0.0, 0.018, -0.018, 0.017)], p=3.0), na=8)
    cut(hilt, [box("wrap", (-0.16 + i * 0.022, 0, 0), (0.005, 0.05, 0.05), rot=[("Z", 30)]) for i in range(8)])
    finish(hilt, D, M["rubber"], bevel=0.0012)
    finish(cyl("pommel", 0.022, -0.21, -0.18, "X", 0, 0, segs=6), B, M["gunmetal"], bevel=0.0012)
    finish(spike("pommel_spike", (-0.21, 0, 0), (-1, 0, 0), 0.040, 0.012), T, M["bone"], bevel=0.0)
    guard = ext_xz("guard", rounded([(0.0, -0.060), (0.030, -0.050), (0.030, 0.050), (0.0, 0.060), (-0.012, 0.030), (-0.012, -0.030)], 0.004), -0.016, 0.016)
    finish(guard, B, M["gunmetal"], bevel=0.0016)
    for s in (-1, 1):
        finish(spike("guard_spike", (0.010, 0, s * 0.058), (0.3, 0, s * 1.0), 0.040, 0.008), T, M["bone"], bevel=0.0)
    # cleaver blade: black core, crimson vents, serrated red plasma edge
    core_pts = [(0.030, -0.030), (0.62, -0.040), (0.70, -0.010), (0.66, 0.040), (0.40, 0.050), (0.030, 0.036)]
    core = ext_xz("blade_core", rounded(core_pts, [0.004, 0.010, 0.010, 0.020, 0.020, 0.004]), -0.0055, 0.0055)
    cut(core, [box("vent", (0.12 + i * 0.09, 0, 0.012), (0.040, 0.03, 0.008), rot=[("Y", -12)]) for i in range(5)])
    finish(core, B, M["gunmetal"], bevel=0.0012)
    for i in range(5):
        finish(box("vent_glow", (0.12 + i * 0.09, 0, 0.012), (0.036, 0.006, 0.005), rot=[("Y", -12)]), G, M["glow"], bevel=0.0)
    edge = saw(0.04, 0.66, -0.036, 14, -0.016, back=0.6)
    edge_ol = edge + [(0.70, -0.012), (0.66, -0.026)] + [(x, -0.028) for x in (0.40, 0.04)]
    pe = ext_xz("plasma_edge", edge_ol, -0.0035, 0.0035)
    finish(pe, G, M["glow"], bevel=0.0)
    spine = ext_xz("spine", rounded(band([(0.04, 0.040), (0.40, 0.052), (0.64, 0.042)], 0.008), 0.002), -0.008, 0.008)
    finish(spine, B, M["crimson"], bevel=0.0010)
