"""Axiom Collective - Hard-Light Blade (melee). Original design: a straight, faceted, diamond-section blade of
solid gold light with a stepped spine, projected from a white hilt with a split gold crossguard and a
gold pommel ring. Blade axis +X.
"""
from axiom_kit import *

GAME_ID = "AxiomHardlightBlade"
ID = "AXHardlightBlade"
DETAILS = [((0.05, 0, 0.0), (0.4, -1.0, 0.4), 0.30)]


def build(M):
    hilt = loft("hilt", -0.17, 0.0, section([(-0.17, 0.014, -0.014, 0.013), (-0.08, 0.016, -0.016, 0.015), (0.0, 0.017, -0.017, 0.016)], p=1.6), na=8)
    cut(hilt, [rbox("hilt_groove", (-0.15 + i * 0.024, 0, 0), (0.005, 0.05, 0.05), 0.001) for i in range(6)])
    finish(hilt, B, M["ceramic"], bevel=0.0012)
    for i in range(6):
        finish(cyl("grip_band", 0.0150, -0.15 + i * 0.024 - 0.0022, -0.15 + i * 0.024 + 0.0022, "X", 0, 0, segs=8), D, M["black"], bevel=0.0)
    ring = cyl("pommel_ring", 0.022, -0.195, -0.180, "X", 0, 0, segs=8)
    cut(ring, [cyl("pommel_hole", 0.013, -0.2, -0.17, "X", 0, 0, segs=8)])
    finish(ring, T, M["gold"], bevel=0.0008)
    finish(cyl("pommel_glow", 0.010, -0.192, -0.184, "X", 0, 0, segs=8), G, M["glow"], bevel=0.0)
    for s in (-1, 1):  # split crossguard
        g = ext_xz("guard", rounded([(0.0, s * 0.012), (0.030, s * 0.016), (0.050, s * 0.070), (0.034, s * 0.074), (0.004, s * 0.034)], 0.003), -0.008, 0.008)
        finish(g, T, M["gold"], bevel=0.0012)
    finish(cyl("emitter", 0.020, 0.0, 0.028, "X", 0, 0, segs=8, r2=0.012), B, M["ceramic"], bevel=0.0008)
    # faceted diamond-section blade + stepped spine
    blade = loft("blade", 0.026, 0.70, section([(0.026, 0.012, -0.012, 0.004), (0.10, 0.020, -0.018, 0.0045), (0.50, 0.018, -0.016, 0.0040),
                                                  (0.64, 0.012, -0.010, 0.0030), (0.70, 0.001, 0.000, 0.0006)], p=1.0), na=4)
    finish(blade, G, M["glow"], bevel=0.0006, angle=20)
    spine = loft("spine", 0.03, 0.56, section([(0.03, 0.020, 0.012, 0.0022), (0.40, 0.018, 0.012, 0.0020), (0.56, 0.010, 0.008, 0.0010)], p=1.2), na=4)
    finish(spine, T, M["gold"], bevel=0.0003)
