"""Veydran Covenant - Plasma Launcher, v2 (Veydran family, unique anatomy; v1 kept untouched). Energy: ORANGE.

Unique to the launcher (heavy, shoulder-fired):
  * THE MAW: an armoured upper lip and a hinged lower jaw, both toothed, round a glowing ribbed throat;
    the plasma EGG (the projectile) sits visibly in the throat
  * RHINO HORN: a great curved horn arching over the back doubles as the carry handle
  * VENT CHIMNEYS: three capped chimneys on each upper flank
  * PORE CELL: the tail is a domed energy cell pierced with glowing pores
  * a shoulder SADDLE pad under the rear, a rear and a front grip limb
Muzzle +X, top +Z, left +Y, metres.

Reload (regrow): overheat -> the jaw drops and the chimney caps lift -> orange heat vents from the
chimneys -> a new plasma egg grows in the throat -> the jaw closes and the caps settle.
"""
from veydran_kit import *
import veydran_kit
from vy_plasma_rifle_v3 import shrink, surf, tube, ellipsoid, ellipse_ring, node, scale, lres
import vy_family

GAME_ID = "VeydranPlasmaLauncher"
ID = "VYPlasmaLauncherV2"
TEXTURE_SETS = "per_group"  # Body / Dark / Trim / moving parts each get their own 1024 texture set
ENERGY = (255, 122, 24)
BORE_Z = 0.064
EGG = (0.330, 0.0, 0.066)
CHIM_X = [-0.150, -0.095, -0.040]
DETAILS = [((0.36, 0, 0.066), (0.8, -1.0, 0.25), 0.44), ((-0.12, -0.04, 0.13), (-0.1, -1.0, 0.55), 0.44)]
CLOSEUPS = [("maw + plasma egg", (0.360, 0, 0.066), (0.85, -1.0, 0.25), 0.46),
            ("vent chimneys + pore cell", (-0.170, -0.030, 0.110), (-0.20, -1.0, 0.50), 0.46)]

HULL = [(-0.320, 0.074, 0.044, 0.010), (-0.290, 0.112, 0.012, 0.040), (-0.200, 0.140, -0.006, 0.054), (-0.060, 0.150, -0.010, 0.058),
        (0.080, 0.146, -0.006, 0.056), (0.200, 0.132, 0.000, 0.050), (0.252, 0.124, 0.006, 0.044)]
MAW = [(0.226, 0.128, 0.002, 0.050), (0.330, 0.126, 0.006, 0.052), (0.420, 0.118, 0.016, 0.047), (0.452, 0.110, 0.024, 0.040)]
_HS = section(HULL, p=2.4, ridge=0.008)


def _pt(sec, x, a, off):
    zc, w, top, bot, p, ridge = sec(x)
    return tuple(veydran_kit._ring(x, (zc, w + off, top + off, bot + off, p, ridge), math.radians(a)))


def materials():
    return vy_family.aaa_materials(ENERGY)


def build(M):
    HS = section(HULL, p=2.4, ridge=0.008)
    MS = section(MAW, p=2.2, ridge=0.006)

    # ================================================================ exoskeleton + carapace
    finish(loft("hull_exo", -0.316, 0.254, section(shrink(HULL, 0.003), p=2.4, ridge=0.004), *lres(16, 16)), D, M["frame"], bevel=0.0010)
    rows = [(-0.236, -0.140, 0.0044, "crest"), (-0.150, -0.050, 0.0034, "armour"), (-0.060, 0.040, 0.0024, "crest"), (0.030, 0.130, 0.0016, "armour"), (0.120, 0.254, 0.0010, "crest")]
    for (x0, x1, off, mat) in rows:
        scale(M, HS, x0, x1, 56, 88, off, 0.0056, mat, cracks=2, nodes=[(x1 - 0.012, 62)])
        scale(M, HS, x0, x1, 92, 124, off, 0.0056, mat, cracks=2, nodes=[(x1 - 0.012, 118)])
    for (x0, x1, off, mat) in ((-0.236, 0.010, 0.0030, "armour"), (-0.004, 0.254, 0.0018, "crest")):
        for a0, a1 in ((-30, 22), (158, 210)):
            scale(M, HS, x0, x1, a0, a1, off, 0.0050, mat, cracks=3, nodes=[(x0 + 0.012, (a0 + a1) / 2)])
    for (x0, x1, off, mat) in ((-0.236, -0.110, 0.0036, "crest"), (-0.122, 0.010, 0.0028, "armour"), (-0.002, 0.130, 0.0020, "crest"), (0.118, 0.254, 0.0012, "armour")):
        for a0, a1 in ((20, 58), (122, 160)):
            scale(M, HS, x0, x1, a0, a1, off, 0.0050, mat, cracks=1, nodes=[(x0 + 0.012, (a0 + a1) / 2)])
    finish(tube("spine_channel", [_pt(HS, x, 90, -0.0005) for x in [-0.230 + k * 0.06 for k in range(9)]], 0.0030, segs=12), G, M["plasma"], bevel=0.0)
    for i in range(8):
        x = -0.220 + i * 0.056
        finish(loft_plate("belly_rib", x, x + 0.014, HS, 246, 294, off=-0.0014, thick=0.0045, taper=0.5, nx=None if high() else 2, na=None if high() else 5),
               T, M["steel"], bevel=0.0006 if high() else 0.0, angle=30)

    # ================================================================ vent chimneys (caps lift on reload)
    for s, a in ((1, 34), (-1, 146)):
        for x in CHIM_X:
            b = _pt(HS, x, a, 0.0040)
            d = Vector((-0.30, s * 0.55, 0.78)).normalized()
            top = Vector(b) + d * 0.044
            ch = tube("chimney", [b, tuple(Vector(b) + d * 0.022), tuple(top)], 0.0125, r1=0.0108, segs=16, per=2)
            finish(ch, D, M["frame"], bevel=0.0)
            finish(tube("chimney_glow", [tuple(Vector(b) + d * 0.012), tuple(top + d * 0.0006)], 0.0088, segs=14, per=1), G, M["plasma"], bevel=0.0)
            finish(tube("chimney_ring", [tuple(top - d * 0.005), tuple(top)], 0.0136, segs=16, per=1), T, M["chrome"], bevel=0.0)
            with rig("Caps"):
                finish(ellipsoid("chimney_cap", tuple(top + d * 0.004), (0.0145, 0.0145, 0.0060), u=20, v=10), B, M["crest"], bevel=0.0)
                node(M, tuple(top + d * 0.0088), r=0.0022)

    # ================================================================ rhino horn (carry handle)
    horn = [(-0.050, 0, 0.150), (-0.020, 0, 0.186), (0.040, 0, 0.210), (0.120, 0, 0.214), (0.190, 0, 0.196), (0.236, 0, 0.174), (0.262, 0, 0.180)]
    hn = tube("horn", horn, 0.0130, r1=0.0024, segs=18)
    cut(hn, fine([box("horn_ring", (0.000 + k * 0.034, 0, 0.205), (0.0014, 0.05, 0.06), rot=[("Y", -20 + k * 10)]) for k in range(7)]))
    finish(hn, B, M["crest"], bevel=0.0)
    finish(tube("horn_glow", [(-0.030, 0, 0.180 + 0.010), (0.040, 0, 0.212 + 0.010), (0.120, 0, 0.216 + 0.010), (0.190, 0, 0.198 + 0.008)], 0.0020, segs=8), G, M["glow"], bevel=0.0)
    finish(tube("horn_strut", [(0.150, 0, 0.140), (0.160, 0, 0.170), (0.170, 0, 0.200)], 0.0070, r1=0.0050, segs=14), D, M["sinew"], bevel=0.0)
    finish(tube("small_horn", [(-0.150, 0, 0.150), (-0.160, 0, 0.170), (-0.150, 0, 0.184), (-0.136, 0, 0.186)], 0.0085, r1=0.0012, segs=14), B, M["armour"], bevel=0.0)

    # ================================================================ the maw: throat, egg, upper lip, toothed hinged jaw
    finish(ellipsoid("throat", (0.236, 0, BORE_Z), (0.024, 0.040, 0.048), u=32, v=16), G, M["plasma"], bevel=0.0)
    for x, r in ((0.270, 0.046), (0.310, 0.047), (0.350, 0.046), (0.390, 0.043)):
        finish(ellipse_ring("throat_rib", (x, 0, BORE_Z), r * 0.98, r, 0.0034, plane="YZ", nu=40, nv=8), D, M["sinew"], bevel=0.0)
    with rig("Egg"):
        finish(ellipsoid("egg", EGG, (0.036, 0.0240, 0.0240), u=32 if high() else 20, v=16 if high() else 10), G, M["glow"], bevel=0.0)
        for k in range(3):
            r = ellipse_ring("egg_band", EGG, 0.0372, 0.0252, 0.0010, plane="XZ", nu=36, nv=6)
            rotate(r, 60 * k, "X", EGG)
            finish(r, G, M["plasma"], bevel=0.0)
    lip = loft_plate("upper_lip", 0.226, 0.452, MS, 12, 168, off=0.0, thick=0.0080, taper=0.25, nx=None if high() else 12, na=None if high() else 12)
    if high():
        cut(lip, [loft_plate("lip_vein", 0.250, 0.430, MS, a - 0.5, a + 0.5, off=0.0050, thick=0.006, nx=24, na=1, taper=1.0) for a in (50, 90, 130)])
    finish(lip, B, M["armour"], bevel=0.0014 if high() else 0.0, angle=30)
    scale(M, MS, 0.226, 0.330, 40, 140, 0.0078, 0.0050, "crest", cracks=2, nodes=[(0.236, 48), (0.236, 132)])
    for k in range(7):  # upper teeth hanging from the lip edge
        a = 20 + k * (140 / 6)
        p = _pt(MS, 0.444, a, 0.002)
        c = Vector((0.444, 0, BORE_Z))
        q = Vector(p) + (c - Vector(p)) * 0.50 + Vector((0.008, 0, 0))
        finish(tube("tooth", [p, tuple(q)], 0.0060, r1=0.0006, segs=10, per=2), T, M["chrome"], bevel=0.0)
    with rig("Jaw"):
        jaw = loft_plate("lower_jaw", 0.226, 0.444, MS, 196, 344, off=0.0, thick=0.0090, taper=0.25, nx=None if high() else 12, na=None if high() else 10)
        if high():
            cut(jaw, [loft_plate("jaw_vein", 0.250, 0.420, MS, a - 0.5, a + 0.5, off=0.0060, thick=0.006, nx=24, na=1, taper=1.0) for a in (240, 300)])
        finish(jaw, B, M["crest"], bevel=0.0014 if high() else 0.0, angle=30)
        for k in range(5):
            a = 206 + k * (128 / 4)
            p = _pt(MS, 0.436, a, 0.002)
            c = Vector((0.436, 0, BORE_Z))
            q = Vector(p) + (c - Vector(p)) * 0.50 + Vector((0.008, 0, 0))
            finish(tube("tooth", [p, tuple(q)], 0.0058, r1=0.0006, segs=10, per=2), T, M["chrome"], bevel=0.0)
        finish(loft_plate("jaw_glow", 0.250, 0.420, MS, 262, 278, off=0.0092, thick=0.0012, taper=1.0, nx=None if high() else 8, na=1), G, M["plasma"], bevel=0.0)
        for s in (1, -1):
            node(M, _pt(MS, 0.236, 200 if s > 0 else 340, 0.0094), r=0.0030)
    for s in (1, -1):  # jaw hinge knuckles
        finish(ellipsoid("jaw_hinge", (0.232, s * 0.052, 0.020), (0.012, 0.008, 0.012), u=20, v=10), T, M["steel"], bevel=0.0)

    # ================================================================ pore cell (tail dome)
    dome = loft_plate("pore_dome", -0.322, -0.236, HS, -70, 250, off=0.0050, thick=0.0060, taper=0.4, nx=None if high() else 10, na=None if high() else 24)
    pores = []
    for i, x in enumerate((-0.300, -0.276, -0.252)):
        for k in range(9):
            a = -60 + k * 34 + (17 if i % 2 else 0)
            if a > 245:
                continue
            pores.append(ellipsoid("pore", _pt(HS, x, a, 0.0080), (0.0065, 0.0065, 0.0065), u=16 if high() else 8, v=8 if high() else 4))
    cut(dome, pores)
    finish(dome, B, M["armour"], bevel=0.0010 if high() else 0.0, angle=30)
    finish(loft_plate("pore_glow", -0.318, -0.236, HS, -70, 250, off=0.0034, thick=0.0016, taper=1.0, nx=None if high() else 8, na=None if high() else 20), G, M["plasma"], bevel=0.0)
    finish(ellipsoid("tail_node", (-0.322, 0, 0.060), (0.012, 0.012, 0.012), u=20, v=10), T, M["chrome"], bevel=0.0)

    # ================================================================ shoulder saddle, grips, talon
    sad = loft_plate("saddle", -0.250, -0.110, HS, 228, 312, off=0.0060, thick=0.0140, taper=0.35, nx=None if high() else 10, na=None if high() else 8)
    cut(sad, [cyl("saddle_curve", 0.060, -0.27, -0.09, "X", 0, -0.068, segs=48)])
    finish(sad, B, M["crest"], bevel=0.0020 if high() else 0.0, angle=30)
    for x in (-0.230, -0.130):
        for s in (1, -1):
            node(M, _pt(HS, x, 270 + s * 34, 0.0200), r=0.0028)
    for gx, tag in ((-0.070, "rear"), (0.150, "front")):
        tilt = 0.0 if tag == "rear" else 0.012
        gr = tube("grip", [(gx, 0, -0.004), (gx - 0.006 + tilt, 0, -0.040), (gx - 0.016 + tilt * 1.5, 0, -0.074), (gx - 0.028 + tilt * 2, 0, -0.100), (gx - 0.038 + tilt * 2, 0, -0.112)],
                  0.0150, r1=0.0125, segs=20)
        cut(gr, fine([box("wrap", (gx - 0.016, 0, -0.016 - k * 0.010), (0.05, 0.05, 0.0013), rot=[("Y", 24 - k * 2)]) for k in range(9)]))
        finish(gr, D, M["sinew"], bevel=0.0)
        finish(ellipsoid("knuckle", (gx - 0.038 + tilt * 2, 0, -0.112), (0.018, 0.014, 0.012), u=24, v=12), B, M["armour"], bevel=0.0)
    tal = ext_xz("talon", rounded([(-0.046, -0.006), (-0.038, -0.006), (-0.039, -0.024), (-0.045, -0.036), (-0.054, -0.041), (-0.055, -0.035), (-0.049, -0.024)], 0.0013), -0.0030, 0.0030)
    finish(tal, T, M["chrome"], bevel=0.0005)


RELOAD = {
    "length": 2.8,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Jaw": (0.232, 0.0, 0.020), "Caps": (-0.095, 0.0, 0.140), "Egg": EGG},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.10, (0, 0, 0), (0, 0, 1.2)), (0.20, (0, 0, 0), (0, 0, -1.2)), (0.30, (0, 0, 0), (0, 0, 0.8)),
                (0.50, (0, 0, -0.012), (8, -6, 0)), (2.20, (0, 0, -0.012), (8, -6, 0)), (2.50, (0, 0, 0), (-2, -2, 0)), (2.8, (0, 0, 0), (0, 0, 0))],
        "Jaw": [(0.0, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0, 0), (0, 0, 0)), (0.56, (0, 0, -0.002), (0, 26, 0)), (2.02, (0, 0, -0.002), (0, 26, 0)),
                (2.26, (0, 0, 0), (0, 0, 0)), (2.8, (0, 0, 0), (0, 0, 0))],
        "Caps": [(0.0, (0, 0, 0), (0, 0, 0)), (0.36, (0, 0, 0), (0, 0, 0)), (0.56, (0, 0, 0.012), (0, 0, 0)), (1.90, (0, 0, 0.012), (0, 0, 0)),
                 (2.10, (0, 0, 0), (0, 0, 0)), (2.8, (0, 0, 0), (0, 0, 0))],
        "Egg": [(0.0, (0, 0, 0), (0, 0, 0), 0.05), (1.00, (0, 0, 0), (0, 0, 0), 0.05), (1.60, (0, 0, 0), (0, 0, 0), 0.7), (1.95, (0, 0, 0), (0, 0, 0), 1.0),
                (2.8, (0, 0, 0), (0, 0, 0), 1.0)],
    },
}


def reload_fx(sc, empties, fps):
    vy_family.glow_keys(sc, fps, ((0.0, 6.0), (0.30, 24.0), (0.62, 16.0), (1.00, 3.0), (1.90, 4.0), (2.20, 8.0), (2.45, 14.0), (2.75, 6.0)))
    puffs = []
    for s, a in ((1, 34), (-1, 146)):
        for i, x in enumerate(CHIM_X):
            b = Vector(_pt(_HS, x, a, 0.0040))
            d = Vector((-0.30, s * 0.55, 0.78)).normalized()
            top = b + d * 0.054
            for j in range(2):
                puffs.append((tuple(top), tuple(d * (0.07 + 0.02 * j)), 0.60 + 0.06 * i + 0.40 * j))
    vy_family.steam(sc, empties, fps, puffs, ENERGY, r=0.010)


def fx_shots(shoot, bounds, renders, prefix):
    vy_family.shot_fx(shoot, bounds, renders, prefix, (0.450, 0.0, BORE_Z), ENERGY, dist=3.0, bolt_x=1.05)
