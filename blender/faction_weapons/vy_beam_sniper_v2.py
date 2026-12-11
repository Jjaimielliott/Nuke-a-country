"""Veydran Covenant - Beam Sniper, v2 (Veydran family, unique anatomy; v1 kept untouched). Energy: AMBER.

Unique to the sniper:
  * TUNING-FORK PROJECTOR: two long armoured tines with a beam channel between them, threaded through
    five floating focusing HALOS that shrink towards the tip (no barrel)
  * EYE STALK: an organic periscope neck rising from the back, ending in a lidded lens eye (no scope)
  * BELLY CORE: a long amber core slung under the body, bound by chrome straps between two keel rails
  * CRESCENT BRACE: a moon-shaped shoulder brace at the tail (no stock)
  * ELYTRA: two long wing covers on the flanks hinge open like a beetle's to expose glowing coils
Muzzle +X, top +Z, left +Y, metres.

Reload (elytra): overheat -> the wings lift and the halos draw back -> the coils glow and vent amber
heat -> stabilise -> the wings fold shut and the halos slide forward as it recharges.
"""
from veydran_kit import *
import veydran_kit
from vy_plasma_rifle_v3 import shrink, surf, tube, ellipsoid, ellipse_ring, node, scale, lres
import vy_family

GAME_ID = "VeydranBeamSniper"
ID = "VYBeamSniperV2"
TEXTURE_SETS = "per_group"  # Body / Dark / Trim / moving parts each get their own 1024 texture set
ENERGY = (255, 168, 40)
BORE_Z = 0.045
HALO_X = [0.200, 0.290, 0.380, 0.470, 0.560]
DETAILS = [((0.38, 0, 0.045), (0.5, -1.0, 0.3), 0.40), ((-0.02, 0, 0.12), (0.5, -1.0, 0.3), 0.30)]
CLOSEUPS = [("focusing halos + tines", (0.400, 0, 0.046), (0.45, -1.0, 0.35), 0.40),
            ("elytra vent + coil", (-0.120, -0.035, 0.046), (0.15, -1.0, 0.25), 0.40)]

HULL = [(-0.400, 0.050, 0.034, 0.006), (-0.360, 0.074, 0.014, 0.022), (-0.280, 0.088, 0.004, 0.030), (-0.150, 0.092, 0.002, 0.032),
        (-0.020, 0.088, 0.008, 0.030), (0.080, 0.076, 0.016, 0.024), (0.130, 0.066, 0.024, 0.014)]
UT = [(0.090, 0.076, 0.054, 0.016), (0.300, 0.068, 0.055, 0.010), (0.520, 0.064, 0.055, 0.007), (0.640, 0.061, 0.056, 0.0015)]
LT = [(0.090, 0.036, 0.012, 0.016), (0.300, 0.035, 0.022, 0.010), (0.520, 0.035, 0.027, 0.007), (0.630, 0.034, 0.031, 0.0015)]
WING = {"WingL": (1, -34, 40), "WingR": (-1, 140, 214)}
WX = (-0.300, 0.060)
_HS = section(HULL, p=2.3, ridge=0.006)


def _pt(x, a, off):
    zc, w, top, bot, p, ridge = _HS(x)
    return tuple(veydran_kit._ring(x, (zc, w + off, top + off, bot + off, p, ridge), math.radians(a)))


WPIV = {tag: _pt(-0.120, a1 if s > 0 else a0, 0.0080) for tag, (s, a0, a1) in WING.items()}


def materials():
    return vy_family.aaa_materials(ENERGY)


def build(M):
    HS = section(HULL, p=2.3, ridge=0.006)
    US = section(UT, p=2.0, ridge=0.003)
    LS = section(LT, p=2.0)

    # ================================================================ exoskeleton
    finish(loft("hull_exo", -0.396, 0.132, section(shrink(HULL, 0.003), p=2.3, ridge=0.003), *lres(16, 12)), D, M["frame"], bevel=0.0010)

    # ================================================================ carapace: top scales, lower flank scales
    xs = [(-0.398, -0.300, 0.0044, "crest"), (-0.312, -0.200, 0.0034, "armour"), (-0.212, -0.090, 0.0024, "crest"), (-0.102, 0.020, 0.0016, "armour"), (0.008, 0.132, 0.0010, "crest")]
    for (x0, x1, off, mat) in xs:
        scale(M, HS, x0, x1, 46, 88, off, 0.0050, mat, cracks=2, nodes=[(x1 - 0.012, 52)])
        scale(M, HS, x0, x1, 92, 134, off, 0.0050, mat, cracks=2, nodes=[(x1 - 0.012, 128)])
    for (x0, x1, off) in ((-0.398, -0.290, 0.0040), (0.050, 0.132, 0.0014)):
        for a0, a1 in ((-40, 42), (138, 220)):
            scale(M, HS, x0, x1, a0, a1, off, 0.0046, "armour", cracks=2)
    for a0, a1 in ((-78, -36), (216, 258)):
        scale(M, HS, -0.300, 0.060, a0, a1, 0.0020, 0.0040, "crest", cracks=3)
    finish(tube("spine_channel", [surf(HS, x, 90, -0.0005) for x in [-0.380 + k * 0.05 for k in range(10)]], 0.0026, segs=12), G, M["plasma"], bevel=0.0)

    # ================================================================ elytra: coils under hinged wing covers
    for tag, (s, a0, a1) in WING.items():
        yc = s * 0.031
        finish(cyl("coil_core", 0.0045, WX[0] + 0.012, WX[1] - 0.012, "X", yc, 0.046, segs=14), D, M["frame"], bevel=0.0)
        n = 64 if high() else 40
        pts = [(WX[0] + 0.014 + (WX[1] - WX[0] - 0.028) * k / n, yc + 0.0068 * math.cos(k * 2 * math.pi / 4.2), 0.046 + 0.0068 * math.sin(k * 2 * math.pi / 4.2)) for k in range(n + 1)]
        finish(tube("coil", pts, 0.0019, segs=10, per=2 if high() else 1), G, M["glow"], bevel=0.0)
        finish(loft_plate("coil_bed", WX[0], WX[1], HS, a0 + 4, a1 - 4, off=0.0004, thick=0.0012, taper=1.0, nx=None if high() else 12, na=None if high() else 4),
               G, M["plasma"], bevel=0.0)
        with rig(tag):
            segs3 = ((WX[0], -0.170, 0.0126, "crest"), (-0.182, -0.040, 0.0118, "armour"), (-0.052, WX[1], 0.0110, "crest"))
            for (sx0, sx1, soff, smat) in segs3:  # three overlapping wing plates, rear on top
                w = loft_plate("wing", sx0, sx1, HS, a0, a1, off=soff, thick=0.0042, taper=0.18, nx=None if high() else 7, na=None if high() else 6)
                if high():
                    mid = (a0 + a1) / 2
                    cut(w, [loft_plate("wing_vein", sx0 + 0.016, sx1 - 0.010, HS, mid + d - 0.5, mid + d + 0.5, off=soff + 0.0028, thick=0.004, nx=16, na=1, taper=1.0)
                            for d in (-14, 14)])
                finish(w, B, M[smat], bevel=0.0010 if high() else 0.0, angle=30)
            edge = a1 if s > 0 else a0
            finish(loft_plate("wing_hinge", WX[0] + 0.01, WX[1] - 0.01, HS, edge - 3 * s, edge, off=0.0150, thick=0.0026, taper=0.5,
                              nx=None if high() else 8, na=1), T, M["chrome"], bevel=0.0)
            for x in (WX[0] + 0.020, -0.120, WX[1] - 0.020):
                node(M, _pt(x, edge - 4 * s, 0.0160), r=0.0024)
            finish(loft_plate("wing_glow", WX[0] + 0.04, WX[1] - 0.04, HS, (a0 + a1) / 2 - 1.2, (a0 + a1) / 2 + 1.2, off=0.0156, thick=0.0010, taper=1.0,
                              nx=None if high() else 8, na=1), G, M["plasma"], bevel=0.0)

    # ================================================================ tuning-fork projector + halos
    finish(loft("upper_tine", 0.088, 0.640, US, *lres(18, 10)), D, M["frame"], bevel=0.0010)
    finish(loft("lower_tine", 0.088, 0.630, LS, *lres(18, 10)), D, M["frame"], bevel=0.0010)
    for (x0, x1, off, mat) in ((0.092, 0.230, 0.0040, "crest"), (0.218, 0.360, 0.0030, "armour"), (0.348, 0.500, 0.0020, "crest"), (0.488, 0.642, 0.0010, "armour")):
        scale(M, US, x0, x1, 20, 160, off, 0.0040, mat, cracks=2, nodes=[(x0 + 0.010, 30), (x0 + 0.010, 150)] if x0 < 0.4 else ())
        scale(M, LS, x0, min(x1, 0.632), 200, 340, off, 0.0040, mat, cracks=1)
    finish(cyl("beam_channel", 0.0022, 0.120, 0.630, "X", 0, BORE_Z, segs=12), G, M["glow"], bevel=0.0)
    for s in (1, -1):
        finish(tube("channel_rail", [(0.110, s * 0.0060, BORE_Z), (0.380, s * 0.0050, BORE_Z), (0.620, s * 0.0030, BORE_Z)], 0.0016, segs=8), T, M["chrome"], bevel=0.0)
    with rig("Halos"):
        for k, x in enumerate(HALO_X):
            r = 0.0300 - 0.0022 * k
            finish(ellipse_ring("halo", (x, 0, BORE_Z), r, r * 1.1, 0.0036, plane="YZ", nu=40, nv=8), T, M["chrome"], bevel=0.0)
            finish(ellipse_ring("halo_glow", (x - 0.002, 0, BORE_Z), r - 0.0040, (r - 0.0040) * 1.1, 0.0015, plane="YZ", nu=40, nv=6), G, M["glow"], bevel=0.0)
            for a in (0, 120, 240):  # three teeth pointing inward
                aa = math.radians(a + 90)
                finish(tube("halo_tooth", [(x, r * math.cos(aa), BORE_Z + r * 1.1 * math.sin(aa)), (x + 0.004, (r - 0.010) * math.cos(aa), BORE_Z + (r - 0.010) * 1.1 * math.sin(aa))],
                            0.0022, r1=0.0005, segs=8, per=2), T, M["steel"], bevel=0.0)
    for s in (1, -1):
        finish(tube("tip_mandible", [(0.600, s * 0.010, BORE_Z), (0.640, s * 0.013, BORE_Z + 0.004 * s), (0.668, s * 0.004, BORE_Z)], 0.0026, r1=0.0005, segs=12), T, M["chrome"], bevel=0.0)

    # ================================================================ eye stalk (periscope organ)
    neck = [(-0.070, 0, 0.088), (-0.062, 0, 0.116), (-0.044, 0, 0.136), (-0.016, 0, 0.144), (0.004, 0, 0.145)]
    finish(tube("eye_neck", neck, 0.0075, r1=0.0058, segs=16), D, M["sinew"], bevel=0.0)
    for q in neck[1:4]:
        finish(ellipsoid("neck_ring", q, (0.0050, 0.0090, 0.0090), u=16, v=8), T, M["steel"], bevel=0.0)
    E = (0.018, 0, 0.145)
    finish(ellipsoid("eye_shell", E, (0.020, 0.0145, 0.0140), u=32, v=16), D, M["frame"], bevel=0.0)
    finish(ellipse_ring("eye_rim", (E[0] + 0.016, 0, E[2]), 0.0105, 0.0100, 0.0018, plane="YZ", nu=32, nv=6), T, M["chrome"], bevel=0.0)
    finish(ellipsoid("eye_lens", (E[0] + 0.016, 0, E[2]), (0.0030, 0.0090, 0.0085), u=24, v=12), G, M["glow"], bevel=0.0)
    lid = loft_plate("eye_lid", E[0] - 0.024, E[0] + 0.020, section([(E[0] - 0.024, E[2] + 0.010, E[2] - 0.006, 0.010), (E[0], E[2] + 0.016, E[2] - 0.012, 0.016),
                                                                    (E[0] + 0.020, E[2] + 0.012, E[2] - 0.010, 0.013)], p=2.0), 20, 160, off=0.0010, thick=0.0040, taper=0.2,
                     nx=None if high() else 8, na=None if high() else 6)
    finish(lid, B, M["crest"], bevel=0.0010 if high() else 0.0, angle=30)

    # ================================================================ belly core between keel rails
    C = (-0.020, 0.0, 0.000)
    finish(ellipsoid("belly_core", C, (0.098, 0.0120, 0.0130), u=36 if high() else 20, v=16 if high() else 10), G, M["plasma"], bevel=0.0)
    for s in (1, -1):
        rail = [(-0.130, 0.010), (-0.020, -0.018), (0.088, 0.012)]
        finish(ext_xz("keel_rail", rounded(band(rail, 0.006), 0.002), *sorted((s * 0.012, s * 0.018))), D, M["frame"], bevel=0.0010)
    for k in range(6):
        x = C[0] - 0.075 + k * 0.030
        f = math.sqrt(max(0.0, 1 - ((x - C[0]) / 0.100) ** 2))
        finish(ellipse_ring("core_strap", (x, 0, C[2]), 0.0135 * f + 0.003, 0.0145 * f + 0.003, 0.0016, plane="YZ", nu=28, nv=6), T, M["chrome"], bevel=0.0)

    # ================================================================ grip limb, talon, crescent brace
    gr = tube("grip", [(-0.196, 0, 0.006), (-0.202, 0, -0.030), (-0.212, 0, -0.064), (-0.224, 0, -0.090), (-0.234, 0, -0.102)], 0.0145, r1=0.0122, segs=20)
    cut(gr, fine([box("wrap", (-0.212, 0, -0.008 - k * 0.010), (0.05, 0.05, 0.0013), rot=[("Y", 24 - k * 2)]) for k in range(9)]))
    finish(gr, D, M["sinew"], bevel=0.0)
    finish(ellipsoid("knuckle", (-0.234, 0, -0.102), (0.017, 0.0135, 0.0115), u=24, v=12), B, M["armour"], bevel=0.0)
    tal = ext_xz("talon", rounded([(-0.172, 0.004), (-0.164, 0.004), (-0.165, -0.014), (-0.171, -0.026), (-0.180, -0.031), (-0.181, -0.025), (-0.175, -0.014)], 0.0013), -0.0028, 0.0028)
    finish(tal, T, M["chrome"], bevel=0.0005)
    cc, ro, ri = (-0.392, 0.012), 0.088, 0.072
    outer = [(cc[0] - ro * math.cos(math.radians(a)) * 0.55, cc[1] + ro * math.sin(math.radians(a))) for a in range(-80, 81, 10)]
    inner = [(cc[0] + 0.012 - ri * math.cos(math.radians(a)) * 0.40, cc[1] + ri * math.sin(math.radians(a))) for a in range(70, -71, -10)]
    cr = ext_xz("crescent", rounded(outer + inner, 0.0025, None if high() else 1), -0.0110, 0.0110)
    cut(cr, fine([box("cres_crack", (-0.43, 0, -0.04 + k * 0.04), (0.03, 0.04, 0.0014), rot=[("Y", 20)]) for k in range(3)]))
    finish(cr, B, M["crest"], bevel=0.0030, angle=25, segs=3)
    for s in (1, -1):
        g = [(cc[0] - (ro - 0.007) * math.cos(math.radians(a)) * 0.55, cc[1] + (ro - 0.007) * math.sin(math.radians(a))) for a in range(-60, 61, 12)]
        finish(ext_xz("cres_glow", rounded(band(g, 0.0026), 0.001), *sorted((s * 0.0110, s * 0.0118))), G, M["plasma"], bevel=0.0)
        for z in (-0.050, 0.074):
            node(M, (cc[0] - ro * 0.55 * math.cos(math.asin((z - cc[1]) / ro)) + 0.006, s * 0.0118, z), r=0.0026)


RELOAD = {
    "length": 2.6,
    "pivots": dict({"Gun": (0.0, 0.0, 0.0), "Halos": (0.38, 0.0, BORE_Z)}, **WPIV),
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.10, (0, 0, 0), (0, 0, 1.2)), (0.20, (0, 0, 0), (0, 0, -1.2)), (0.30, (0, 0, 0), (0, 0, 0.8)),
                (0.46, (0, 0, -0.010), (10, -4, 0)), (2.04, (0, 0, -0.010), (10, -4, 0)), (2.30, (0, 0, 0), (-2, -1, 0)), (2.6, (0, 0, 0), (0, 0, 0))],
        "WingL": [(0.0, (0, 0, 0), (0, 0, 0)), (0.40, (0, 0, 0), (0, 0, 0)), (0.68, (0, 0.002, 0.002), (72, 0, 0)), (1.82, (0, 0.002, 0.002), (72, 0, 0)),
                  (2.08, (0, 0, 0), (0, 0, 0)), (2.6, (0, 0, 0), (0, 0, 0))],
        "WingR": [(0.0, (0, 0, 0), (0, 0, 0)), (0.40, (0, 0, 0), (0, 0, 0)), (0.68, (0, -0.002, 0.002), (-72, 0, 0)), (1.82, (0, -0.002, 0.002), (-72, 0, 0)),
                  (2.08, (0, 0, 0), (0, 0, 0)), (2.6, (0, 0, 0), (0, 0, 0))],
        "Halos": [(0.0, (0, 0, 0), (0, 0, 0)), (0.42, (0, 0, 0), (0, 0, 0)), (0.70, (-0.028, 0, 0), (0, 0, 0)), (1.90, (-0.028, 0, 0), (0, 0, 0)),
                  (2.30, (0.004, 0, 0), (0, 0, 0)), (2.6, (0, 0, 0), (0, 0, 0))],
    },
}


def reload_fx(sc, empties, fps):
    vy_family.glow_keys(sc, fps, ((0.0, 6.0), (0.30, 24.0), (0.62, 16.0), (1.00, 3.0), (1.70, 2.5), (2.00, 6.0), (2.28, 14.0), (2.55, 6.0)))
    puffs = []
    for s in (1, -1):
        for k in range(6):
            x = WX[0] + 0.03 + k * 0.058
            puffs.append(((x, s * 0.045, 0.050), (0.0, s * 0.050, 0.050), 0.70 + 0.05 * k))
            puffs.append(((x, s * 0.045, 0.050), (-0.01, s * 0.060, 0.070), 1.10 + 0.05 * k))
    vy_family.steam(sc, empties, fps, puffs, ENERGY, r=0.008)


def fx_shots(shoot, bounds, renders, prefix):
    vy_family.shot_fx(shoot, bounds, renders, prefix, (0.660, 0.0, BORE_Z), ENERGY, dist=3.2, bolt_x=1.20, beam=True)
