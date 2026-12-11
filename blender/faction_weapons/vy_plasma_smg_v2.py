"""Veydran Covenant - Plasma SMG, v2 (Veydran family, unique anatomy; v1 kept untouched). Energy: MAGENTA.

Unique to the SMG:
  * ROTARY EMITTER: six magenta plasma tubes in a caged drum round a spindle, under a hooded shroud,
    tipped by a crown of converging claws (high rate of fire reads at a glance)
  * TWIN POD CELLS: a glowing plasma pod caged in sinew ribs on each flank
  * QUILL VENTS: five quills lie flat along the back; on reload they rise like hackles and vent
  * an ANTLER fore-handle (curved, branching), a rear grip limb, and a fan of three tail fins
Muzzle +X, top +Z, left +Y, metres.

Reload (quills): overheat (the drum spins hot) -> quills rise in a wave -> magenta heat vents from the
spine -> stabilise -> quills fold flat and the pods recharge.
"""
from veydran_kit import *
import veydran_kit
from vy_plasma_rifle_v3 import shrink, surf, tube, ellipsoid, ellipse_ring, node, scale, lres
import vy_family

GAME_ID = "VeydranPlasmaSMG"
ID = "VYPlasmaSMGV2"
TEXTURE_SETS = "per_group"  # Body / Dark / Trim / moving parts each get their own 1024 texture set
ENERGY = (255, 70, 200)
BORE_Z = 0.044
DRUM = (0.110, 0.292)
DETAILS = [((0.21, 0, 0.044), (0.6, -1.0, 0.3), 0.30), ((-0.09, 0, 0.10), (0.2, -1.0, 0.6), 0.32)]
CLOSEUPS = [("rotary emitter", (0.205, 0, 0.046), (0.55, -1.0, 0.30), 0.28),
            ("quill vents (open on reload)", (-0.095, 0, 0.108), (0.25, -1.0, 0.75), 0.30)]

HULL = [(-0.200, 0.050, 0.034, 0.006), (-0.170, 0.084, 0.010, 0.026), (-0.110, 0.108, 0.000, 0.036), (-0.040, 0.112, 0.004, 0.038),
        (0.040, 0.098, 0.010, 0.034), (0.110, 0.076, 0.016, 0.024), (0.135, 0.064, 0.022, 0.016)]
SHROUD = [(0.100, 0.078, 0.012, 0.031), (0.180, 0.076, 0.014, 0.031), (0.260, 0.072, 0.018, 0.029), (0.300, 0.066, 0.024, 0.024)]
QX = [-0.040 - 0.026 * i for i in range(5)]
_HS = section(HULL, p=2.3, ridge=0.006)


def _top(x, off):
    zc, w, top, bot, p, ridge = _HS(x)
    return tuple(veydran_kit._ring(x, (zc, w + off, top + off, bot + off, p, ridge), math.radians(90)))


QPIV = {"Q%d" % i: _top(x, 0.0050) for i, x in enumerate(QX)}


def materials():
    return vy_family.aaa_materials(ENERGY)


def build(M):
    HS = section(HULL, p=2.3, ridge=0.006)
    SS = section(SHROUD, p=2.4, ridge=0.004)

    # ================================================================ exoskeleton, belly ribs
    finish(loft("hull_exo", -0.196, 0.136, section(shrink(HULL, 0.003), p=2.3, ridge=0.003), *lres(14, 12)), D, M["frame"], bevel=0.0010)
    for i in range(6):
        x = -0.150 + i * 0.030
        finish(loft_plate("belly_rib", x, x + 0.011, HS, 242, 298, off=-0.0012, thick=0.0038, taper=0.5,
                          nx=None if high() else 2, na=None if high() else 5), T, M["steel"], bevel=0.0005 if high() else 0.0, angle=30)

    # ================================================================ carapace (scales either side of the quill spine)
    for (x0, x1, off, mat) in ((-0.198, -0.120, 0.0040, "crest"), (-0.130, -0.040, 0.0030, "armour"), (-0.050, 0.040, 0.0020, "crest"), (0.030, 0.138, 0.0012, "armour")):
        scale(M, HS, x0, x1, 40, 80, off, 0.0048, mat, cracks=2, nodes=[(x1 - 0.010, 46)])
        scale(M, HS, x0, x1, 100, 140, off, 0.0048, mat, cracks=2, nodes=[(x1 - 0.010, 134)])
    for (x0, x1, off, mat) in ((-0.196, -0.110, 0.0034, "armour"), (0.000, 0.136, 0.0016, "crest")):
        for a0, a1 in ((-36, 30), (150, 216)):
            scale(M, HS, x0, x1, a0, a1, off, 0.0046, mat, cracks=1, nodes=[(x0 + 0.010, (a0 + a1) / 2)])
    # the spine under the quills: a glowing vent channel with dark septa
    finish(loft_plate("spine_vent", -0.180, -0.020, HS, 82, 98, off=0.0004, thick=0.0016, taper=1.0, nx=None if high() else 10, na=None if high() else 2),
           G, M["plasma"], bevel=0.0)
    for x in QX:
        finish(loft_plate("septum", x - 0.003, x, HS, 80, 100, off=0.0004, thick=0.0050, taper=0.8, nx=None if high() else 1, na=None if high() else 3),
               T, M["steel"], bevel=0.0)

    # ================================================================ quills (rise on reload)
    for i, x in enumerate(QX):
        with rig("Q%d" % i):
            px, py, pz = QPIV["Q%d" % i]
            tz = _top(x - 0.058, 0.0062)[2]
            pts = [(px + 0.004, pz - 0.001), (px - 0.006, pz + 0.007), (px - 0.040, tz + 0.006), (px - 0.062, tz + 0.001), (px - 0.030, tz - 0.0005), (px - 0.004, pz - 0.002)]
            q = ext_xz("quill", rounded(pts, [0.002, 0.004, 0.004, 0.0008, 0.004, 0.002]), -0.0040, 0.0040)
            if high():
                cut(q, [box("quill_groove", (px - 0.030, s * 0.0044, (pz + tz) / 2 + 0.004), (0.040, 0.002, 0.0012), rot=[("Y", 8)]) for s in (-1, 1)])
            finish(q, B, M["crest"] if i % 2 else M["armour"], bevel=0.0012, angle=25, segs=3)
            node(M, (px - 0.002, 0, pz + 0.004), r=0.0022)

    # ================================================================ twin pod cells (both flanks)
    for s in (1, -1):
        pc = (-0.070, s * 0.044, 0.050)
        finish(ellipsoid("pod_seat", (pc[0], s * 0.036, pc[2]), (0.058, 0.010, 0.032), u=28, v=14), D, M["frame"], bevel=0.0)
        finish(ellipsoid("pod_core", pc, (0.050, 0.0150, 0.0250), u=32 if high() else 18, v=16 if high() else 10), G, M["plasma"], bevel=0.0)
        for k in range(5):  # sinew ribs caging the pod
            x = pc[0] - 0.040 + k * 0.020
            f = math.sqrt(max(0.0, 1 - ((x - pc[0]) / 0.052) ** 2))
            ry, rz = 0.0175 * f + 0.002, 0.0275 * f + 0.002
            pts = [(x, s * 0.036, pc[2] + rz)] + [(x, pc[1] + s * ry * math.sin(t), pc[2] + rz * math.cos(t)) for t in (0.6, 1.2, 1.9, 2.5)] + [(x, s * 0.036, pc[2] - rz)]
            finish(tube("pod_rib", pts, 0.0022, segs=10), D, M["sinew"], bevel=0.0)
        for x in (pc[0] - 0.056, pc[0] + 0.056):
            finish(ellipse_ring("pod_cap", (x, s * 0.040, pc[2]), 0.0050, 0.0070, 0.0016, plane="YZ", nu=24, nv=6), T, M["chrome"], bevel=0.0)
        finish(tube("pod_feed", [(pc[0] + 0.050, s * 0.040, pc[2]), (0.020, s * 0.034, 0.048), (0.080, s * 0.026, 0.046), (DRUM[0] + 0.004, s * 0.012, BORE_Z)], 0.0026),
               G, M["glow"], bevel=0.0)

    # ================================================================ rotary emitter: shroud, drum cage, six plasma tubes, claw crown
    d0, d1 = DRUM
    with rig("Drum"):
        finish(cyl("spindle", 0.0060, d0, d1 + 0.006, "X", 0, BORE_Z, segs=20), D, M["frame"], bevel=0.0006)
        for x in (d0 + 0.012, (d0 + d1) / 2, d1 - 0.010):
            finish(ellipse_ring("drum_ring", (x, 0, BORE_Z), 0.0215, 0.0215, 0.0028, plane="YZ", nu=40, nv=8), T, M["chrome"], bevel=0.0)
        for k in range(6):
            a = 2 * math.pi * k / 6 + math.pi / 6
            y, z = 0.0158 * math.cos(a), BORE_Z + 0.0158 * math.sin(a)
            finish(cyl("plasma_tube", 0.0027, d0 + 0.006, d1 - 0.002, "X", y, z, segs=14), G, M["plasma"], bevel=0.0)
            finish(cyl("tube_cap", 0.0040, d1 - 0.004, d1 + 0.002, "X", y, z, segs=14), T, M["chrome"], bevel=0.0)
            finish(tube("crown_claw", [(d1, y * 1.05, z), (d1 + 0.016, y * 1.25, BORE_Z + (z - BORE_Z) * 1.25), (d1 + 0.030, y * 0.45, BORE_Z + (z - BORE_Z) * 0.45)],
                        0.0026, r1=0.0005, segs=10), T, M["chrome"], bevel=0.0)
        for x in (d0 + 0.040, (d0 + d1) / 2 + 0.030):  # dark cage bars between the rings
            for k in range(6):
                a = 2 * math.pi * k / 6
                finish(cyl("cage_bar", 0.0016, x - 0.020, x + 0.020, "X", 0.0215 * math.cos(a), BORE_Z + 0.0215 * math.sin(a), segs=8), D, M["frame"], bevel=0.0)
    shroud = loft_plate("shroud", d0 - 0.010, d1 - 0.004, SS, 28, 152, off=0.0, thick=0.0060, taper=0.2, nx=None if high() else 12, na=None if high() else 10)
    if high():
        cut(shroud, [loft_plate("shroud_vein", d0 + 0.010, d1 - 0.020, SS, a - 0.6, a + 0.6, off=0.0035, thick=0.006, nx=24, na=1, taper=1.0) for a in (60, 120)])
    finish(shroud, B, M["armour"], bevel=0.0012 if high() else 0.0, angle=30)
    scale(M, SS, d0 - 0.004, d0 + 0.090, 50, 130, 0.0058, 0.0044, "crest", cracks=2, nodes=[(d0 + 0.004, 56), (d0 + 0.004, 124)])
    for s in (1, -1):  # twin feelers at the shroud tip
        q = surf(SS, d1 - 0.020, 90 - s * 30, 0.0060)
        finish(tube("feeler", [q, (q[0] + 0.020, q[1] + s * 0.006, q[2] + 0.012), (q[0] + 0.044, q[1] + s * 0.010, q[2] + 0.014)], 0.0018, r1=0.0004, segs=10),
               T, M["chrome"], bevel=0.0)
    tusk = [(d0 + 0.004, 0.012), (d0 + 0.110, 0.008), (d1 + 0.010, 0.020), (d1 - 0.020, 0.006), (d0 + 0.080, -0.004), (d0 + 0.010, 0.000)]
    tk = ext_xz("tusk", rounded(tusk, [0.003, 0.010, 0.001, 0.010, 0.010, 0.003]), -0.0060, 0.0060)
    cut(tk, fine([box("tusk_crack", (d0 + 0.040 + k * 0.05, 0, 0.004), (0.0014, 0.02, 0.03), rot=[("Y", 30)]) for k in range(2)]))
    finish(tk, B, M["crest"], bevel=0.0018, angle=25, segs=3)

    # ================================================================ grips: rear limb + antler fore-handle, talon trigger
    gr = tube("grip", [(-0.062, 0, 0.006), (-0.068, 0, -0.030), (-0.078, 0, -0.066), (-0.090, 0, -0.094), (-0.100, 0, -0.106)], 0.0145, r1=0.0122, segs=20)
    cut(gr, fine([box("wrap", (-0.078, 0, -0.008 - k * 0.010), (0.05, 0.05, 0.0013), rot=[("Y", 24 - k * 2)]) for k in range(9)]))
    finish(gr, D, M["sinew"], bevel=0.0)
    finish(ellipsoid("knuckle", (-0.100, 0, -0.106), (0.017, 0.0135, 0.0115), u=24, v=12), B, M["armour"], bevel=0.0)
    bk = ext_xz("grip_back", rounded(band([(-0.072, 0.000), (-0.082, -0.040), (-0.096, -0.072), (-0.110, -0.096)], [0.010, 0.012, 0.010, 0.007]), 0.003), -0.0095, 0.0095)
    finish(bk, B, M["crest"], bevel=0.0026, angle=25, segs=3)
    tal = ext_xz("talon", rounded([(-0.040, 0.004), (-0.032, 0.004), (-0.033, -0.014), (-0.039, -0.026), (-0.048, -0.031), (-0.049, -0.025), (-0.043, -0.014)], 0.0013), -0.0028, 0.0028)
    finish(tal, T, M["chrome"], bevel=0.0005)
    ant = [(0.074, 0, 0.012), (0.080, 0, -0.024), (0.092, 0, -0.056), (0.112, 0, -0.076), (0.134, 0, -0.080)]
    ah = tube("antler", ant, 0.0110, r1=0.0040, segs=16)
    cut(ah, fine([box("antler_ring", (0.082 + k * 0.004, 0, -0.010 - k * 0.012), (0.04, 0.04, 0.0012), rot=[("Y", 18 + k * 6)]) for k in range(5)]))
    finish(ah, D, M["sinew"], bevel=0.0)
    for (a, b) in (((0.088, 0, -0.046), (0.070, 0, -0.064)), ((0.100, 0, -0.066), (0.096, 0, -0.088))):
        finish(tube("tine", [a, ((a[0] + b[0]) / 2 - 0.004, 0, (a[2] + b[2]) / 2), b], 0.0046, r1=0.0010, segs=12), B, M["armour"], bevel=0.0)
    finish(ext_xz("antler_glow", rounded(band([(0.084, -0.010), (0.090, -0.040), (0.104, -0.064)], 0.0020), 0.0008), *sorted((0.0098, 0.0106))), G, M["plasma"], bevel=0.0)

    # ================================================================ tail fan: three short fins radiating from the tail
    for k, ang in enumerate((-35, 0, 35)):
        fin = ext_xz("tail_fin", rounded([(-0.180, 0.046), (-0.222, 0.060), (-0.236, 0.056), (-0.210, 0.042), (-0.180, 0.038)], [0.003, 0.004, 0.001, 0.004, 0.003]), -0.0022, 0.0022)
        rotate(fin, ang, "X", (-0.190, 0, 0.044))
        finish(fin, B, M["crest"] if k == 1 else M["armour"], bevel=0.0010)
    finish(ellipsoid("tail_node", (-0.198, 0, 0.044), (0.010, 0.008, 0.008), u=16, v=8), T, M["chrome"], bevel=0.0)


RELOAD = {
    "length": 2.1,
    "pivots": dict({"Gun": (0.0, 0.0, 0.0), "Drum": (0.2, 0.0, BORE_Z)}, **QPIV),
    "tracks": dict({
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.06, (0, 0, 0), (0, 0, 1.5)), (0.12, (0, 0, 0), (0, 0, -1.5)), (0.18, (0, 0, 0), (0, 0, 1.0)),
                (0.34, (0, 0, -0.006), (16, -8, 0)), (1.62, (0, 0, -0.006), (16, -8, 0)), (1.84, (0, 0, 0), (-3, -2, 0)), (2.1, (0, 0, 0), (0, 0, 0))],
        "Drum": [(0.0, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0, 0), (420, 0, 0)), (0.90, (0, 0, 0), (690, 0, 0)), (1.30, (0, 0, 0), (720, 0, 0)), (2.1, (0, 0, 0), (720, 0, 0))],
    }, **{"Q%d" % i: [(0.0, (0, 0, 0), (0, 0, 0)), (0.30 + 0.05 * i, (0, 0, 0), (0, 0, 0)), (0.50 + 0.05 * i, (0, 0, 0.001), (0, 62, 0)),
                      (1.36 + 0.04 * i, (0, 0, 0.001), (0, 62, 0)), (1.56 + 0.04 * i, (0, 0, 0), (0, 0, 0)), (2.1, (0, 0, 0), (0, 0, 0))] for i in range(5)}),
}


def reload_fx(sc, empties, fps):
    vy_family.glow_keys(sc, fps, ((0.0, 6.0), (0.22, 24.0), (0.50, 14.0), (0.85, 3.0), (1.30, 2.5), (1.60, 6.0), (1.82, 12.0), (2.05, 6.0)))
    puffs = []
    for i, x in enumerate(QX):
        q = QPIV["Q%d" % i]
        puffs.append(((x - 0.012, 0.0, q[2] + 0.002), (-0.020, 0.0, 0.060), 0.56 + 0.05 * i))
        puffs.append(((x - 0.012, 0.0, q[2] + 0.002), (-0.030, 0.006, 0.080), 0.92 + 0.05 * i))
    vy_family.steam(sc, empties, fps, puffs, ENERGY)


def fx_shots(shoot, bounds, renders, prefix):
    vy_family.shot_fx(shoot, bounds, renders, prefix, (DRUM[1] + 0.030, 0.0, BORE_Z), ENERGY, dist=2.4, bolt_x=0.62)
