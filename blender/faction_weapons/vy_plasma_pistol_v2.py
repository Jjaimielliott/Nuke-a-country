"""Veydran Covenant - Plasma Pistol, v2 (Veydran family language, but its own anatomy; v1 kept untouched).

Energy is GREEN (the rifle's is cyan). Shared with the rifle: violet carapace scales over a dark exoskeleton, chrome bolt nodes, a
sinew grip limb and a talon trigger. Unique to the pistol:
  * CLAWS: an upper and a lower claw close around a caged CHARGE ORB (the rifle has jaws + a lens aperture)
  * CHARGE COLLAR: a segmented ring of armour wrapped around the body, glowing through its slots
    (the rifle has a flank reactor)
  * TAIL PETALS: the tail is a closed bud of three armour petals that BLOOM open to vent (the rifle has gills)
  * twin swept dorsal fins in a V, glowing capsules in sockets on the left flank, and an open grip with a
    backward-hooked spur (no support loop)
Muzzle +X, top +Z, left +Y, metres.

Reload (bloom): the orb overheats -> the three tail petals bloom open -> the vent bed glows and heat
vents out of the tail -> stabilise -> petals close and the orb recharges.
"""
from veydran_kit import *
import veydran_kit
import vy_plasma_rifle_v3
from vy_plasma_rifle_v3 import shrink, surf, tube, ellipsoid, ellipse_ring, node, scale, lres, _steam_mat

GREEN = srgb(70, 255, 130)


def materials():
    """the rifle's material set, with the pistol's energy shifted from cyan to green"""
    M = vy_plasma_rifle_v3.materials()  # includes the sculpted relief
    M["glow"] = surface("VYP_GlowGreen", srgb(110, 255, 150), 0.4, 0.0, grime=0.0, noise=0.0, emit=GREEN, emit_strength=14.0)
    M["plasma"] = surface("VYP_PlasmaGreen", srgb(40, 220, 110), 0.3, 0.0, grime=0.0, noise=0.0, emit=srgb(30, 230, 100), emit_strength=4.5)
    return M


GAME_ID = "VeydranPlasmaPistol"
ID = "VYPlasmaPistolV2"
TEXTURE_SETS = "per_group"  # Body / Dark / Trim / moving parts each get their own 1024 texture set
BORE_Z = 0.040
ORB = (0.150, 0.0, 0.040)
DETAILS = [((0.13, 0, 0.04), (0.5, -1.0, 0.3), 0.26), ((-0.03, -0.02, 0.04), (0.3, -1.0, 0.2), 0.26)]
CLOSEUPS = [("charge orb + claws", (0.150, 0, 0.042), (0.55, -1.0, 0.30), 0.22),
            ("tail petals (vent)", (-0.090, 0.0, 0.046), (-0.75, -1.0, 0.45), 0.24)]

HULL = [(-0.112, 0.052, 0.036, 0.005), (-0.090, 0.076, 0.012, 0.022), (-0.050, 0.090, 0.002, 0.030), (0.000, 0.090, 0.002, 0.030),
        (0.045, 0.084, 0.008, 0.026), (0.080, 0.076, 0.014, 0.018)]
UPPER = [(0.060, 0.086, 0.054, 0.023), (0.110, 0.082, 0.058, 0.018), (0.160, 0.074, 0.058, 0.012), (0.198, 0.060, 0.050, 0.005),
         (0.212, 0.052, 0.046, 0.0012)]
LOWER = [(0.012, 0.030, 0.012, 0.010), (0.040, 0.029, -0.002, 0.020), (0.060, 0.028, -0.006, 0.023), (0.110, 0.024, -0.004, 0.018), (0.160, 0.024, 0.006, 0.011), (0.195, 0.032, 0.018, 0.005),
         (0.208, 0.036, 0.028, 0.0012)]
COLLAR = (-0.040, -0.010)
PETALS = {"PetalT": (40, 140), "PetalL": (-80, 35), "PetalR": (145, 260)}
PETAL_X = (-0.114, -0.062)
_HS = section(HULL, p=2.3, ridge=0.006)


def _ring_pt(x, a, off):
    zc, w, top, bot, p, ridge = _HS(x)
    return tuple(veydran_kit._ring(x, (zc, w + off, top + off, bot + off, p, ridge), math.radians(a)))


PIVOTS = {tag: _ring_pt(PETAL_X[1], (a0 + a1) / 2, 0.008) for tag, (a0, a1) in PETALS.items()}


def build(M):
    HS = section(HULL, p=2.3, ridge=0.006)
    US = section(UPPER, p=2.2, ridge=0.003)
    LS = section(LOWER, p=2.0)

    # ================================================================ exoskeleton + belly vertebrae
    finish(loft("hull_exo", -0.108, 0.082, section(shrink(HULL, 0.003), p=2.3, ridge=0.003), *lres(12, 12)), D, M["frame"], bevel=0.0010)
    for i in range(4):
        x = -0.080 + i * 0.026
        rib = loft_plate("belly_rib", x, x + 0.010, HS, 240, 300, off=-0.0012, thick=0.0036, taper=0.5,
                         nx=None if high() else 2, na=None if high() else 5)
        finish(rib, T, M["steel"], bevel=0.0005 if high() else 0.0, angle=30)
    finish(loft_plate("belly_glow", -0.075, 0.035, HS, 262, 278, off=-0.0024, thick=0.0014, taper=1.0, nx=None if high() else 10, na=None if high() else 2), G, M["plasma"], bevel=0.0)

    # ================================================================ carapace (the tail petals lap over the body scales)
    for (x0, x1, off, mat) in ((-0.070, -0.034, 0.0040, "crest"), (-0.016, 0.020, 0.0028, "armour")):
        scale(M, HS, x0, x1, 52, 86, off, 0.0048, mat, cracks=1, nodes=[(x1 - 0.008, 58)])
        scale(M, HS, x0, x1, 94, 128, off, 0.0048, mat, cracks=1, nodes=[(x1 - 0.008, 122)])
    finish(tube("spine_channel", [surf(HS, x, 90, -0.0005) for x in [-0.064 + k * 0.024 for k in range(6)]], 0.0026, segs=12), G, M["plasma"], bevel=0.0)
    for (x0, x1, off, mat) in ((-0.070, -0.034, 0.0034, "armour"), (-0.016, 0.082, 0.0022, "crest")):
        scale(M, HS, x0, x1, 8, 48, off, 0.0046, mat, cracks=2, nodes=[(x0 + 0.008, 40)])
        scale(M, HS, x0, x1, 132, 172, off, 0.0046, mat, cracks=2, nodes=[(x0 + 0.008, 140)])
    scale(M, HS, -0.070, 0.044, 184, 232, 0.0022, 0.0042, "armour", cracks=2, nodes=[(-0.062, 190)])

    # ================================================================ brow plate over the claws' root (static)
    finish(loft_plate("brow_glow", 0.010, 0.070, HS, 50, 130, off=0.0004, thick=0.0012, taper=1.0, nx=None if high() else 10, na=None if high() else 6), G, M["plasma"], bevel=0.0)
    brow = loft_plate("brow", 0.004, 0.082, HS, 40, 140, off=0.0050, thick=0.0060, taper=0.15, nx=None if high() else 10, na=None if high() else 8)
    cut(brow, [box("brow_slit", (0.020 + k * 0.020, 0, 0.10), (0.005, 0.100, 0.05), rot=[("Y", -28)]) for k in range(3)])
    finish(brow, B, M["armour"], bevel=0.0011 if high() else 0.0, angle=30)
    for x, a in ((0.012, 48), (0.012, 132)):
        node(M, surf(HS, x, a, 0.0110))

    # ================================================================ twin swept dorsal fins (V)
    fin = [(-0.066, 0.082), (-0.036, 0.096), (-0.006, 0.110), (0.012, 0.122), (0.002, 0.106), (-0.030, 0.090)]
    for s in (1, -1):
        y0, y1 = sorted((s * 0.008, s * 0.014))
        f = ext_xz("dorsal_fin", rounded(fin, [0.003, 0.008, 0.008, 0.001, 0.006, 0.006]), y0, y1)
        cut(f, fine([box("fin_crack", (-0.04 + k * 0.025, s * 0.011, 0.10), (0.0014, 0.02, 0.03), rot=[("Y", 35)]) for k in range(2)]))
        g = ext_xz("fin_glow", rounded(band([(-0.052, 0.088), (-0.024, 0.099), (0.002, 0.112)], 0.0016), 0.0007), *sorted((s * 0.0140, s * 0.0148)))
        for o in (f, g):
            rotate(o, -24 * s, "X", (0, 0, 0.084))
        finish(f, B, M["crest"], bevel=0.0018, angle=25, segs=3)
        finish(g, G, M["plasma"], bevel=0.0)

    # ================================================================ charge collar: a segmented armour ring round the body
    c0, c1 = COLLAR
    for a0, a1 in ((-75, 75), (105, 255)):
        finish(loft_plate("collar_glow", c0 + 0.003, c1 - 0.003, HS, a0, a1, off=0.0078, thick=0.0016, taper=1.0,
                          nx=None if high() else 3, na=None if high() else 12), G, M["plasma"], bevel=0.0)
        col = loft_plate("collar", c0, c1, HS, a0, a1, off=0.0095, thick=0.0065, taper=0.6, nx=None if high() else 4, na=None if high() else 20)
        n = int((a1 - a0) / 18)
        cut(col, [loft_plate("collar_slot", c0 + 0.006, c1 - 0.006, HS, a0 + 9 + k * 18 - 3, a0 + 9 + k * 18 + 3, off=0.008, thick=0.014,
                             nx=2, na=2, taper=1.0) for k in range(n)])
        finish(col, B, M["armour"], bevel=0.0009 if high() else 0.0, angle=30)
        for xr in (c0 - 0.002, c1 - 0.001):
            finish(loft_plate("collar_rim", xr, xr + 0.003, HS, a0, a1, off=0.0090, thick=0.0085, taper=1.0,
                              nx=None if high() else 1, na=None if high() else 16), T, M["chrome"], bevel=0.0)
        for a in (a0 + 3, a1 - 3):
            node(M, surf(HS, (c0 + c1) / 2, a, 0.0165), r=0.0026)
    # collar -> orb feed (right side)
    finish(tube("collar_feed", [surf(HS, c1, 200, 0.012), (0.020, -0.030, 0.034), (0.060, -0.024, 0.036), (0.100, -0.014, 0.040), (0.124, -0.012, 0.041)], 0.0030),
           G, M["plasma"], bevel=0.0)
    finish(ellipsoid("feed_clamp", (0.060, -0.024, 0.036), (0.0045, 0.0055, 0.0055), u=16, v=8), T, M["steel"], bevel=0.0)

    # ================================================================ glowing capsules in sockets (left flank)
    for k in range(3):
        x = -0.004 + k * 0.026
        q = surf(HS, x, -22, 0.0042)
        finish(ellipsoid("capsule_socket", q, (0.0105, 0.0055, 0.0075), u=24, v=12), D, M["frame"], bevel=0.0)
        finish(ellipsoid("capsule", (q[0], q[1] + 0.0016, q[2]), (0.0080, 0.0040, 0.0054), u=24, v=12), G, M["plasma"], bevel=0.0)
        node(M, (q[0] - 0.0115, q[1], q[2]), r=0.0018)

    # ================================================================ upper claw
    finish(loft("upper_exo", 0.058, 0.210, section(shrink(UPPER, 0.0024), p=2.2, ridge=0.002), *lres(12, 12)), D, M["frame"], bevel=0.0010)
    for (x0, x1, off, mat) in ((0.062, 0.140, 0.0036, "crest"), (0.128, 0.214, 0.0022, "armour")):
        scale(M, US, x0, x1, 30, 150, off, 0.0046, mat, cracks=2, nodes=[(x0 + 0.010, 40), (x0 + 0.010, 140)] if x0 < 0.1 else ())
    finish(loft_plate("upper_glow", 0.080, 0.190, US, 250, 290, off=-0.0016, thick=0.0014, taper=1.0, nx=None if high() else 12, na=None if high() else 2), G, M["plasma"], bevel=0.0)
    q = surf(US, 0.100, 90, 0.0090)
    finish(ellipsoid("eye_socket", (0.100, 0, q[2] - 0.001), (0.016, 0.0070, 0.0036), u=24, v=10), D, M["frame"], bevel=0.0)
    finish(ellipsoid("eye", (0.102, 0, q[2] + 0.0010), (0.011, 0.0042, 0.0026), u=24, v=10), G, M["glow"], bevel=0.0)

    # ================================================================ lower claw + talon blade
    lj = loft("lower_claw", 0.014, 0.206, LS, *lres(14, 12))
    if high():
        cut(lj, [loft_plate("claw_rib", x, x + 0.0012, LS, 200, 340, off=-0.0006, thick=0.0035, nx=1, na=20, taper=1.0)
                 for x in [0.066 + 0.010 * k for k in range(13)]])
    finish(lj, D, M["frame"], bevel=0.0010)
    for s, a0, a1 in ((1, -40, 30), (-1, 150, 220)):
        scale(M, LS, 0.064, 0.168, a0, a1, 0.0016, 0.0040, "armour", cracks=1, nodes=[(0.074, 0 if s > 0 else 180)])
    blade = [(0.060, -0.004), (0.150, -0.004), (0.196, 0.016), (0.170, 0.000), (0.120, -0.020), (0.080, -0.020)]
    bl = ext_xz("claw_blade", rounded(blade, [0.004, 0.008, 0.001, 0.008, 0.008, 0.004]), -0.0045, 0.0045)
    cut(bl, fine([box("blade_crack", (0.09 + k * 0.03, 0, -0.012), (0.0014, 0.02, 0.03), rot=[("Y", 30)]) for k in range(2)]))
    finish(bl, B, M["crest"], bevel=0.0018, angle=25, segs=3)
    finish(ext_xz("blade_glow", rounded(band([(0.085, -0.017), (0.125, -0.017), (0.165, -0.003)], 0.0020), 0.0008), -0.0030, 0.0030), G, M["plasma"], bevel=0.0)

    # ================================================================ charge orb in a chrome cradle between the claws
    finish(ellipsoid("orb_core", ORB, (0.0105, 0.0105, 0.0105), u=32, v=16), G, M["glow"], bevel=0.0)
    for k, ang in enumerate((0, 60, 120)):
        r = ellipse_ring("cradle", ORB, 0.0150, 0.0150, 0.0011, plane="YZ", nu=40, nv=6)
        rotate(r, ang, "Z", ORB)
        finish(r, T, M["chrome"], bevel=0.0)
    for s in (-1, 1):
        finish(tube("cradle_arm", [(0.118, s * 0.012, 0.050 if s > 0 else 0.030), (0.134, s * 0.014, 0.040), (0.140, s * 0.012, 0.040)], 0.0024, r1=0.0014, segs=12),
               T, M["chrome"], bevel=0.0)
    for s in (-1, 1):
        finish(tube("mandible", [(0.180, s * 0.010, 0.052), (0.200, s * 0.012, 0.042), (0.212, s * 0.006, 0.036)], 0.0030, r1=0.0005, segs=12), T, M["chrome"], bevel=0.0)

    # ================================================================ grip limb, spur, talon trigger
    gpath = [(-0.044, 0, 0.006), (-0.050, 0, -0.026), (-0.060, 0, -0.058), (-0.072, 0, -0.084), (-0.082, 0, -0.096)]
    gr = tube("grip", gpath, 0.0140, r1=0.0118, segs=20)
    cut(gr, fine([box("wrap", (-0.058, 0, -0.008 - k * 0.010), (0.05, 0.05, 0.0013), rot=[("Y", 24 - k * 2)]) for k in range(8)]))
    finish(gr, D, M["sinew"], bevel=0.0, angle=25)
    back = [(-0.054, 0.000), (-0.064, -0.040), (-0.078, -0.072), (-0.092, -0.092)]
    bk = ext_xz("grip_back", rounded(band(back, [0.010, 0.012, 0.010, 0.007]), 0.003), -0.0095, 0.0095)
    bk.data.transform(Matrix.Translation((-0.008, 0, 0)))
    finish(bk, B, M["crest"], bevel=0.0026, angle=25, segs=3)
    finish(ellipsoid("knuckle", (-0.082, 0, -0.096), (0.017, 0.0135, 0.0115), u=24, v=12), B, M["armour"], bevel=0.0)

    # backward-hooked spur off the knuckle (open grip: no loop back to the tail)
    def qb(a, c, b, n):
        return [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1]) for t in [k / (n - 1) for k in range(n)]]
    spts = qb((-0.084, -0.098), (-0.128, -0.104), (-0.146, -0.060), 8)
    sp = ext_xz("spur", rounded(band(spts, [0.020 - 0.0024 * k for k in range(8)]), [0.003] * 16, None if high() else 1), -0.0085, 0.0085)
    cut(sp, fine([box("spur_crack", (-0.105 - k * 0.014, 0, -0.10 + k * 0.012), (0.0014, 0.04, 0.03), rot=[("Y", -50)]) for k in range(2)]))
    finish(sp, B, M["crest"], bevel=0.0030, angle=25, segs=3)
    for s in (-1, 1):
        y0, y1 = sorted((s * 0.0084, s * 0.0092))
        finish(ext_xz("spur_channel", rounded(band(spts[1:-2], 0.0024), 0.0010), y0, y1), G, M["plasma"], bevel=0.0)
        node(M, (-0.076, s * 0.0130, -0.092), r=0.0026)
    tal = ext_xz("talon", rounded([(-0.022, 0.004), (-0.014, 0.004), (-0.015, -0.014), (-0.021, -0.026), (-0.030, -0.031), (-0.031, -0.025), (-0.025, -0.014)], 0.0013), -0.0028, 0.0028)
    finish(tal, T, M["chrome"], bevel=0.0005)

    # ================================================================ tail: vent bed under three blooming petals
    px0, px1 = PETAL_X
    for tag, (a0, a1) in PETALS.items():
        finish(loft_plate("vent_bed", px0 + 0.004, px1, HS, a0 + 2, a1 - 2, off=0.0010, thick=0.0018, taper=1.0,
                          nx=None if high() else 6, na=None if high() else 8), G, M["plasma"], bevel=0.0)
        for k in range(4):  # dark heat-sink fins standing on the bed
            a = a0 + (a1 - a0) * (k + 0.5) / 4
            finish(loft_plate("vent_fin", px0 + 0.010, px1 - 0.002, HS, a - 1.2, a + 1.2, off=0.0010, thick=0.0042, taper=0.6,
                              nx=None if high() else 4, na=1), T, M["steel"], bevel=0.0)
        with rig(tag):
            pt = loft_plate("petal", px0, px1, HS, a0, a1, off=0.0060, thick=0.0050, taper=0.2, nx=None if high() else 9, na=None if high() else 7)
            if high():
                m = (a0 + a1) / 2
                cut(pt, [loft_plate("petal_vein", px0 + 0.012, px1 - 0.006, HS, m + d - 0.5, m + d + 0.5, off=0.0088, thick=0.004, nx=16, na=1, taper=1.0)
                         for d in (-(a1 - a0) * 0.28, (a1 - a0) * 0.28)])
            finish(pt, B, M["crest"] if tag == "PetalT" else M["armour"], bevel=0.0010 if high() else 0.0, angle=30)
            m = (a0 + a1) / 2
            finish(loft_plate("petal_rib", px0 + 0.006, px1 - 0.002, HS, m - 2.5, m + 2.5, off=0.0108, thick=0.0020, taper=0.5,
                              nx=None if high() else 6, na=1), T, M["chrome"], bevel=0.0)
            node(M, surf(HS, px1 - 0.005, m, 0.0128), r=0.0026)

RELOAD = {
    "length": 2.2,
    "pivots": dict({"Gun": (0.0, 0.0, 0.0)}, **PIVOTS),
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.08, (0, 0, 0), (0, 0, 1.8)), (0.16, (0, 0, 0), (0, 0, -1.8)), (0.24, (0, 0, 0), (0, 0, 1.0)),
                (0.38, (0, 0, -0.008), (10, 8, -12)), (1.70, (0, 0, -0.008), (10, 8, -12)), (1.92, (0, 0, 0), (-3, -2, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
        # bloom: each petal hinges at its front edge and swings its tip out of the tail
        "PetalT": [(0.0, (0, 0, 0), (0, 0, 0)), (0.34, (0, 0, 0), (0, 0, 0)), (0.58, (0, 0, 0.002), (0, 48, 0)), (1.46, (0, 0, 0.002), (0, 48, 0)),
                   (1.68, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
        "PetalL": [(0.0, (0, 0, 0), (0, 0, 0)), (0.36, (0, 0, 0), (0, 0, 0)), (0.60, (0, 0.002, -0.001), (0, -18, -44)), (1.48, (0, 0.002, -0.001), (0, -18, -44)),
                   (1.70, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
        "PetalR": [(0.0, (0, 0, 0), (0, 0, 0)), (0.36, (0, 0, 0), (0, 0, 0)), (0.60, (0, -0.002, -0.001), (0, -18, 44)), (1.48, (0, -0.002, -0.001), (0, -18, 44)),
                   (1.70, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
    },
}


def reload_fx(sc, empties, fps):
    """video only: overheat flare -> dim while the tail blooms and vents -> recharge flare"""
    from vy_plasma_rifle import _sphere
    sc.frame_set(1)
    glow_mats = {m for o in sc.objects if o.type == "MESH" and o.name.endswith("Glow") for m in o.data.materials if m and m.use_nodes}
    for m in glow_mats:
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not b:
            continue
        s = b.inputs["Emission Strength"]
        for t, v in ((0.0, 6.0), (0.24, 24.0), (0.50, 14.0), (0.85, 3.0), (1.30, 2.5), (1.60, 6.0), (1.85, 12.0), (2.15, 6.0)):
            s.default_value = v
            s.keyframe_insert("default_value", frame=1 + t * fps)
    steam = _steam_mat()
    next(n for n in steam.node_tree.nodes if n.type == "EMISSION").inputs["Color"].default_value = (0.62, 1.0, 0.72, 1)
    gun = empties["Gun"]
    puffs = []
    for k in range(12):  # heat leaves the opened tail in rings, drifting back and up
        ang = 2 * math.pi * k / 6
        loc = (-0.104, 0.016 * math.cos(ang), 0.046 + 0.018 * math.sin(ang))
        puffs.append((loc, (0.03 * math.cos(ang), 0.05 + 0.02 * math.sin(ang)), 0.60 + 0.06 * (k % 6) + 0.30 * (k // 6)))
    for n, (loc, (dy, dz), t0) in enumerate(puffs):
        p = _sphere("steam%d" % n, loc, 0.006, steam)
        p.parent = gun
        p.matrix_parent_inverse = gun.matrix_world.inverted()
        for t, l, s in ((t0 - 0.01, loc, 0.0), (t0, loc, 0.3), (t0 + 0.30, (loc[0] - 0.03, loc[1] + dy * 0.6, loc[2] + dz * 0.6), 2.0),
                        (t0 + 0.65, (loc[0] - 0.06, loc[1] + dy, loc[2] + dz), 3.0), (t0 + 0.66, (loc[0] - 0.06, loc[1] + dy, loc[2] + dz), 0.0)):
            p.location = l
            p.scale = (s, s, s)
            p.keyframe_insert("location", frame=1 + t * fps)
            p.keyframe_insert("scale", frame=1 + t * fps)


def fx_shots(shoot, bounds, renders, prefix):
    """still: the orb discharging forward between the claws, a bolt in flight"""
    import os
    from vy_plasma_rifle import _emit_mat, _sphere
    core = _emit_mat("FX_Core", (0.86, 1.0, 0.90, 1), 40.0)
    hot = _emit_mat("FX_Plasma", (0.25, 1.0, 0.45, 1), 18.0)
    halo = _emit_mat("FX_Halo", (0.20, 0.95, 0.40, 1), 4.0, alpha=0.35)
    made = [_sphere("flash", (ORB[0] + 0.012, 0, ORB[2]), 0.016, core, scale=(1.2, 1, 1)),
            _sphere("flash_halo", (ORB[0] + 0.02, 0, ORB[2]), 0.034, halo, scale=(1.4, 1, 1)),
            _sphere("bolt", (0.42, 0, ORB[2] + 0.004), 0.016, core, scale=(2.4, 1, 1)),
            _sphere("bolt_halo", (0.41, 0, ORB[2] + 0.004), 0.030, halo, scale=(2.2, 1, 1))]
    trail = cyl("trail", 0.0015, 0.18, 0.40, "X", 0, ORB[2] + 0.002, segs=24, r2=0.010)
    trail.data.materials.append(hot)
    made.append(trail)
    c = bounds["c"]
    shoot(os.path.join(renders, prefix + "_fx.png"), (0.40, -1.0, 0.22), focus=(c[0] + 0.12, 0, c[2]), lens=60, dist=1.6)
    for o in made:
        bpy.data.objects.remove(o)
