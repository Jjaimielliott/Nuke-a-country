"""Axiom Collective parts kit: precise, angular hard-light tech in white ceramic and gold.

Built on the same lofts as the Veydran kit, but with sharper (low-exponent) faceted sections,
crisp chamfers and thin gold inlay lines. Palette (owner's choice): white + gold, amber-gold glow,
black polymer undercarriage. Muzzle +X, top +Z, left +Y, metres.
"""
from veydran_kit import curve, section, loft, loft_plate, band, mirror_plate
from wlib import *

B, T, D, G = "Body", "Trim", "Dark", "Glow"


def materials():
    return {
        "ceramic": surface("AX_Ceramic", srgb(228, 230, 234), 0.34, 0.0, wear=srgb(150, 152, 158), wear_amt=0.35, wear_metal=0.6, grime=0.35, noise=0.03, edge_dist=0.002),
        "pearl": surface("AX_Pearl", srgb(196, 200, 208), 0.28, 0.3, wear=srgb(240, 240, 244), wear_amt=0.4, grime=0.35, noise=0.03),
        "gold": surface("AX_Gold", srgb(214, 166, 64), 0.24, 1.0, wear=srgb(250, 220, 150), wear_amt=0.4, grime=0.35, noise=0.05),
        "black": surface("AX_Black", srgb(26, 27, 31), 0.42, 0.25, wear=srgb(90, 92, 98), wear_amt=0.35, grime=0.4, noise=0.04),
        "lens": surface("AX_Lens", srgb(30, 24, 10), 0.05, 0.6, grime=0.0, noise=0.0),
        "glow": surface("AX_Glow", srgb(255, 200, 80), 0.4, 0.0, grime=0.0, noise=0.0, emit=srgb(255, 190, 70), emit_strength=14.0),
    }


def inlay(M, x0, x1, z, y, h=0.0024, both=True):
    """thin gold inlay line along a side face at |y|"""
    for s in ((-1, 1) if both else (1,)):
        finish(rbox("inlay", ((x0 + x1) / 2, s * y, z), (x1 - x0, 0.0016, h), h * 0.45), T, M["gold"], bevel=0.0)


def glow_line(M, x0, x1, z, y, h=0.0022, both=True):
    for s in ((-1, 1) if both else (1,)):
        finish(rbox("glowline", ((x0 + x1) / 2, s * y, z), (x1 - x0, 0.0014, h), h * 0.45), G, M["glow"], bevel=0.0)


def black_grip(M, x, z, rake=1.0, h=0.105, w=0.030):
    """angular black pistol grip with a gold palm inlay; (x, z) = top front corner"""
    pts = [(x - 0.050, z), (x, z), (x - 0.010 * rake, z - 0.030), (x - 0.022 * rake, z - h * 0.75), (x - 0.030 * rake, z - h),
           (x - 0.068 * rake, z - h + 0.004), (x - 0.062 * rake, z - h * 0.55), (x - 0.056, z - 0.020)]
    g = ext_xz("grip", rounded(pts, [0.004, 0.003, 0.006, 0.006, 0.006, 0.006, 0.008, 0.004]), -w / 2, w / 2)
    cut(g, [rbox("grip_cut", (x - 0.036 * rake, s * w / 2, z - h * 0.55), (0.020, 0.004, h * 0.6), 0.004) for s in (-1, 1)])
    finish(g, D, M["black"], bevel=0.0022, angle=30)
    for s in (-1, 1):
        finish(rbox("palm", (x - 0.036 * rake, s * (w / 2 - 0.0012), z - h * 0.55), (0.016, 0.002, h * 0.5), 0.003), T, M["gold"], bevel=0.0)


def guard_trigger(M, x, z, length=0.060):
    guard = ext_xz("guard", rounded(band([(x + 0.012, z), (x + 0.012, z - 0.022), (x - 0.010, z - 0.032), (x - length + 0.010, z - 0.030)], 0.006), 0.0015), -0.005, 0.005)
    finish(guard, D, M["black"], bevel=0.0012)
    t = ext_xz("trigger", [(x - 0.016, z), (x - 0.008, z), (x - 0.010, z - 0.014), (x - 0.020, z - 0.024), (x - 0.022, z - 0.020), (x - 0.016, z - 0.012)], -0.0028, 0.0028)
    finish(t, T, M["gold"], bevel=0.0006)


def power_cell(M, x0, x1, z, r=0.011, y=0.0):
    """horizontal Axiom power cell: amber glow core in a gold-ringed white sleeve (a reload part)"""
    finish(cyl("cell_core", r * 0.82, x0 + 0.006, x1 - 0.006, "X", y, z, segs=32), G, M["glow"], bevel=0.0)
    for a, b in ((x0, x0 + 0.008), (x1 - 0.008, x1)):
        cap = cyl("cell_cap", r, a, b, "X", y, z, segs=32)
        finish(cap, B, M["pearl"], bevel=0.0008)
    n = 3
    for i in range(n):
        xc = x0 + 0.012 + (x1 - x0 - 0.024) * (i + 0.5) / n
        finish(cyl("cell_ring", r * 0.9, xc - 0.0016, xc + 0.0016, "X", y, z, segs=32), T, M["gold"], bevel=0.0003)
