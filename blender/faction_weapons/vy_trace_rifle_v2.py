"""Veydran Covenant - Trace Rifle, v2 (redesign 2: a long beam rifle; v1 kept untouched). Energy: CRIMSON.

Unique to the trace rifle (continuous beam):
  * RIBCAGE CHANNEL: the front half is an exposed crimson plasma channel lying on a dark keel, enclosed
    by a ribcage of armour ribs under an armoured top blade; it ends in an arrowhead focusing nozzle
  * DORSAL SAIL: a tall swept sail fin with glowing veins along the back
  * FLANK VIALS: a crimson energy vial set into each flank, banded in chrome
  * a bladed FIN fore-grip under the channel, a rear grip limb, a pointed tail cap
Muzzle +X, top +Z, left +Y, metres.

Reload (ribcage): overheat -> both halves of the ribcage flare outward -> crimson heat vents off the
exposed channel -> stabilise -> the ribs close and the vials recharge.
"""
from veydran_kit import *
import veydran_kit
import vy_plasma_rifle_v3
from vy_plasma_rifle_v3 import shrink, surf, tube, ellipsoid, ellipse_ring, node, scale, lres
import vy_family

GAME_ID = "VeydranTraceRifle"
ID = "VYTraceRifleV2"
ENERGY = (255, 52, 64)
BORE_Z = 0.046
TEXTURE_SETS = "per_group"  # Body / Dark / Trim / moving ribs each get their own 1024 texture set
CH = (0.150, 0.590)
RIB_X = [0.190 + 0.044 * k for k in range(9)]
DETAILS = [((0.36, 0, 0.05), (0.5, -1.0, 0.35), 0.38), ((-0.12, 0, 0.10), (0.3, -1.0, 0.35), 0.36)]
CLOSEUPS = [("ribcage channel (flares on reload)", (0.360, 0, 0.050), (0.45, -1.0, 0.40), 0.36),
            ("dorsal sail + flank vial", (-0.140, -0.030, 0.090), (0.20, -1.0, 0.30), 0.40)]

HULL = [(-0.360, 0.052, 0.036, 0.006), (-0.330, 0.080, 0.014, 0.026), (-0.240, 0.098, 0.002, 0.034), (-0.100, 0.102, 0.002, 0.036),
        (0.040, 0.094, 0.008, 0.032), (0.140, 0.080, 0.018, 0.024), (0.172, 0.072, 0.024, 0.018)]
KEEL = [(0.140, 0.040, 0.000, 0.020), (0.300, 0.038, 0.010, 0.015), (0.480, 0.038, 0.018, 0.011), (0.600, 0.040, 0.028, 0.006)]
BLADE = [(0.140, 0.086, 0.066, 0.022), (0.300, 0.082, 0.068, 0.016), (0.480, 0.076, 0.066, 0.011), (0.620, 0.068, 0.062, 0.002)]


def rib_pts(x, side):
    """half a rib: from the top blade's underside, arching out round the channel, down to the keel"""
    s = side
    return [(x, 0.0, 0.066), (x - 0.004, s * 0.012, 0.064), (x - 0.008, s * 0.019, 0.052), (x - 0.010, s * 0.018, 0.038), (x - 0.010, s * 0.012, 0.030)]


def materials():
    return vy_family.aaa_materials(ENERGY)


def build(M):
    vy_plasma_rifle_v3.FORM["on"] = True
    HS = section(HULL, p=2.3, ridge=0.006)
    KS = section(KEEL, p=2.0)
    BS = section(BLADE, p=2.2, ridge=0.004)

    # ================================================================ body: exoskeleton, carapace, belly ribs
    finish(loft("hull_exo", -0.356, 0.172, section(shrink(HULL, 0.003), p=2.3, ridge=0.003), *lres(16, 14)), D, M["frame"], bevel=0.0010)
    rows = [(-0.358, -0.250, 0.0044, "crest"), (-0.262, -0.150, 0.0034, "armour"), (-0.162, -0.040, 0.0024, "crest"), (-0.052, 0.070, 0.0016, "armour"), (0.058, 0.172, 0.0010, "crest")]
    for (x0, x1, off, mat) in rows:
        scale(M, HS, x0, x1, 50, 84, off, 0.0050, mat, cracks=2, nodes=[(x1 - 0.012, 56)])
        scale(M, HS, x0, x1, 96, 130, off, 0.0050, mat, cracks=2, nodes=[(x1 - 0.012, 124)])
    for (x0, x1, off) in ((-0.358, -0.230, 0.0040), (0.020, 0.172, 0.0016)):
        for a0, a1 in ((-40, 46), (134, 220)):
            scale(M, HS, x0, x1, a0, a1, off, 0.0046, "armour", cracks=2, nodes=[(x0 + 0.012, (a0 + a1) / 2)])
    for a0, a1 in ((-72, -36), (216, 252)):
        scale(M, HS, -0.240, 0.040, a0, a1, 0.0022, 0.0040, "crest", cracks=3)
    for i in range(6):
        x = -0.250 + i * 0.044
        finish(loft_plate("belly_rib", x, x + 0.012, HS, 244, 296, off=-0.0012, thick=0.0040, taper=0.5, nx=None if high() else 2, na=None if high() else 5),
               T, M["steel"], bevel=0.0005 if high() else 0.0, angle=30)

    # ================================================================ flank vials (energy store)
    for s in (1, -1):
        yc = s * 0.037
        seat = loft_plate("vial_seat", -0.236, 0.034, HS, (-36 if s > 0 else 144), (36 if s > 0 else 216), off=0.0006, thick=0.0050, taper=0.6,
                          nx=None if high() else 10, na=None if high() else 6)
        cut(seat, [ellipsoid("vial_slot", (-0.100, yc, 0.050), (0.134, 0.014, 0.0140), u=32, v=12)])
        finish(seat, B, M["crest"], bevel=0.0010 if high() else 0.0, angle=30)
        finish(ellipsoid("vial", (-0.100, yc, 0.050), (0.124, 0.0090, 0.0100), u=36 if high() else 20, v=14 if high() else 8), G, M["plasma"], bevel=0.0)
        for k in range(5):
            x = -0.190 + k * 0.045
            f = math.sqrt(max(0.0, 1 - ((x + 0.100) / 0.126) ** 2))
            finish(ellipse_ring("vial_band", (x, yc, 0.050), 0.0095 * f + 0.0022, 0.0105 * f + 0.0022, 0.0012, plane="YZ", nu=24, nv=6), T, M["chrome"], bevel=0.0)
        for x in (-0.228, 0.028):
            finish(ellipsoid("vial_cap", (x, yc, 0.050), (0.0060, 0.0080, 0.0080), u=16, v=8), T, M["chrome"], bevel=0.0)
        finish(tube("vial_feed", [(0.028, yc, 0.050), (0.080, s * 0.026, 0.052), (0.140, s * 0.012, BORE_Z), (0.160, s * 0.006, BORE_Z)], 0.0022), G, M["glow"], bevel=0.0)

    # ================================================================ dorsal sail
    sail = [(-0.300, 0.094), (-0.250, 0.124), (-0.180, 0.150), (-0.120, 0.160), (-0.080, 0.156), (-0.030, 0.118), (0.010, 0.100), (-0.060, 0.104), (-0.200, 0.100)]
    sl = ext_xz("sail", rounded(sail, [0.003, 0.012, 0.016, 0.006, 0.004, 0.010, 0.003, 0.010, 0.010]), -0.0042, 0.0042)
    cut(sl, fine([box("sail_crack", (-0.22 + k * 0.04, 0, 0.13), (0.0014, 0.02, 0.05), rot=[("Y", -30)]) for k in range(5)]))
    finish(sl, B, M["crest"], bevel=0.0022, angle=25, segs=3)
    for s in (1, -1):
        for (a, b, c) in (((-0.250, 0.110), (-0.170, 0.138), (-0.100, 0.150)), ((-0.200, 0.106), (-0.120, 0.124), (-0.060, 0.128))):
            finish(ext_xz("sail_vein", rounded(band([a, b, c], 0.0020), 0.0008), *sorted((s * 0.0042, s * 0.0050))), G, M["plasma"], bevel=0.0)
    for x in (-0.260, -0.200, -0.140, -0.080, -0.020):
        node(M, surf(HS, x, 90, 0.0095), r=0.0028)

    # ================================================================ channel: keel, plasma, top blade, ribcage, arrowhead nozzle
    c0, c1 = CH
    keel = loft("keel", 0.140, 0.600, KS, *lres(16, 12))
    if high():
        cut(keel, [loft_plate("keel_groove", x, x + 0.0013, KS, 200, 340, off=-0.0006, thick=0.0035, nx=1, na=20, taper=1.0) for x in [0.16 + 0.012 * k for k in range(36)]])
    finish(keel, D, M["frame"], bevel=0.0010)
    finish(cyl("channel", 0.0058, c0, c1, "X", 0, BORE_Z, segs=16), G, M["plasma"], bevel=0.0)
    finish(cyl("channel_core", 0.0026, c0 - 0.004, c1 + 0.004, "X", 0, BORE_Z, segs=12), G, M["glow"], bevel=0.0)
    for x in RIB_X:
        finish(ellipse_ring("channel_clamp", (x + 0.020, 0, BORE_Z), 0.0072, 0.0072, 0.0012, plane="YZ", nu=20, nv=6), T, M["chrome"], bevel=0.0)
    finish(loft("top_blade", 0.140, 0.620, BS, *lres(18, 12)), D, M["frame"], bevel=0.0010)
    for (x0, x1, off, mat) in ((0.142, 0.290, 0.0038, "crest"), (0.278, 0.430, 0.0028, "armour"), (0.418, 0.560, 0.0018, "crest"), (0.548, 0.622, 0.0010, "armour")):
        scale(M, BS, x0, x1, 14, 166, off, 0.0042, mat, cracks=2, nodes=[(x0 + 0.010, 26), (x0 + 0.010, 154)] if x0 < 0.5 else ())
    for (x0, x1) in ((0.150, 0.330), (0.320, 0.500)):
        for a0, a1 in ((200, 250), (290, 340)):
            scale(M, KS, x0, x1, a0, a1, 0.0016, 0.0036, "armour", cracks=1)
    for tag, s in (("RibsL", 1), ("RibsR", -1)):
        with rig(tag):
            for k, x in enumerate(RIB_X):
                r = tube("rib", rib_pts(x, s), 0.0032, r1=0.0024, segs=10, per=4 if high() else 2)
                finish(r, B, M["crest"] if k % 2 else M["armour"], bevel=0.0)
                node(M, rib_pts(x, s)[2], r=0.0020)
    # arrowhead focusing nozzle
    finish(cyl("nozzle", 0.0090, c1 - 0.002, c1 + 0.030, "X", 0, BORE_Z, segs=24, r2=0.0020), T, M["chrome"], bevel=0.0)
    for k in range(3):
        fin = ext_xz("nozzle_fin", rounded([(c1 - 0.004, 0.0), (c1 + 0.020, 0.0), (c1 + 0.044, 0.0004), (c1 + 0.010, 0.016), (c1 - 0.004, 0.012)], [0.001, 0.002, 0.0005, 0.003, 0.001]),
                     -0.0012, 0.0012)
        rotate(fin, 120 * k, "X", (0, 0, 0))
        fin.data.transform(Matrix.Translation((0, 0, BORE_Z)))
        finish(fin, B, M["crest"], bevel=0.0004)
    finish(ellipsoid("nozzle_focus", (c1 + 0.032, 0, BORE_Z), (0.0040, 0.0040, 0.0040), u=16, v=8), G, M["glow"], bevel=0.0)

    # ================================================================ grips: rear limb, talon, bladed fin fore-grip; tail cap
    gr = tube("grip", [(-0.150, 0, 0.006), (-0.156, 0, -0.030), (-0.166, 0, -0.064), (-0.178, 0, -0.090), (-0.188, 0, -0.102)], 0.0145, r1=0.0122, segs=20)
    cut(gr, fine([box("wrap", (-0.166, 0, -0.008 - k * 0.010), (0.05, 0.05, 0.0013), rot=[("Y", 24 - k * 2)]) for k in range(9)]))
    finish(gr, D, M["sinew"], bevel=0.0)
    finish(ellipsoid("knuckle", (-0.188, 0, -0.102), (0.017, 0.0135, 0.0115), u=24, v=12), B, M["armour"], bevel=0.0)
    bk = ext_xz("grip_back", rounded(band([(-0.160, 0.000), (-0.170, -0.040), (-0.184, -0.072), (-0.198, -0.094)], [0.010, 0.012, 0.010, 0.007]), 0.003), -0.0095, 0.0095)
    finish(bk, B, M["crest"], bevel=0.0026, angle=25, segs=3)
    tal = ext_xz("talon", rounded([(-0.126, 0.004), (-0.118, 0.004), (-0.119, -0.014), (-0.125, -0.026), (-0.134, -0.031), (-0.135, -0.025), (-0.129, -0.014)], 0.0013), -0.0028, 0.0028)
    finish(tal, T, M["chrome"], bevel=0.0005)
    fg = [(0.150, 0.004), (0.230, 0.012), (0.210, -0.020), (0.186, -0.060), (0.170, -0.078), (0.156, -0.070), (0.160, -0.030)]
    fn = ext_xz("fin_grip", rounded(fg, [0.004, 0.006, 0.010, 0.006, 0.004, 0.006, 0.006]), -0.0070, 0.0070)
    cut(fn, fine([box("fin_wrap", (0.176, 0, -0.020 - k * 0.010), (0.05, 0.05, 0.0013), rot=[("Y", -20)]) for k in range(5)]))
    finish(fn, B, M["crest"], bevel=0.0030, angle=25, segs=3)
    for s in (1, -1):
        finish(ext_xz("fin_glow", rounded(band([(0.196, 0.000), (0.186, -0.034), (0.172, -0.064)], 0.0022), 0.0009), *sorted((s * 0.0070, s * 0.0078))), G, M["plasma"], bevel=0.0)
        node(M, (0.200, s * 0.0078, 0.004), r=0.0024)
    tail = ext_xz("tail_cap", rounded([(-0.340, 0.074), (-0.392, 0.050), (-0.340, 0.030), (-0.350, 0.052)], [0.004, 0.0008, 0.004, 0.004]), -0.010, 0.010)
    finish(tail, B, M["crest"], bevel=0.0024, angle=25, segs=3)


RELOAD = {
    "length": 2.4,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "RibsL": (0.366, 0.0, 0.066), "RibsR": (0.366, 0.0, 0.066)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.08, (0, 0, 0), (0, 0, 1.6)), (0.16, (0, 0, 0), (0, 0, -1.6)), (0.24, (0, 0, 0), (0, 0, 1.0)),
                (0.40, (0, 0, -0.008), (12, -5, 0)), (1.86, (0, 0, -0.008), (12, -5, 0)), (2.10, (0, 0, 0), (-3, -2, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
        "RibsL": [(0.0, (0, 0, 0), (0, 0, 0)), (0.36, (0, 0, 0), (0, 0, 0)), (0.62, (0, 0.002, 0.001), (48, 0, 0)), (1.70, (0, 0.002, 0.001), (48, 0, 0)),
                  (1.94, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
        "RibsR": [(0.0, (0, 0, 0), (0, 0, 0)), (0.36, (0, 0, 0), (0, 0, 0)), (0.62, (0, -0.002, 0.001), (-48, 0, 0)), (1.70, (0, -0.002, 0.001), (-48, 0, 0)),
                  (1.94, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
    },
}


def reload_fx(sc, empties, fps):
    vy_family.glow_keys(sc, fps, ((0.0, 6.0), (0.24, 24.0), (0.56, 16.0), (0.95, 3.0), (1.55, 2.5), (1.86, 6.0), (2.10, 14.0), (2.35, 6.0)))
    puffs = []
    for k, x in enumerate(RIB_X):
        for s in (1, -1):
            puffs.append(((x + 0.020, s * 0.012, BORE_Z + 0.004), (-0.006, s * 0.040, 0.050), 0.64 + 0.035 * k))
    vy_family.steam(sc, empties, fps, puffs, ENERGY, r=0.007)


def fx_shots(shoot, bounds, renders, prefix):
    vy_family.shot_fx(shoot, bounds, renders, prefix, (CH[1] + 0.034, 0.0, BORE_Z), ENERGY, dist=3.0, bolt_x=1.10, beam=True)
