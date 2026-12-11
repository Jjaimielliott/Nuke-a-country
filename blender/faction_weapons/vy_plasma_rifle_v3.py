"""Veydran Covenant - Plasma Rifle, v3 (alien redesign; v1 / v2 are discarded as final designs).

No human firearm parts. The weapon is one organism-like construction:
  * a dark biomechanical exoskeleton (hull frame, vertebral belly ribs, a spine between the jaws)
  * a beetle-like carapace of overlapping violet armour scales, with a hooded crest over the reactor
  * a plasma REACTOR bulging from the right flank: a glowing core inside a slotted shell
  * an upper and a lower JAW instead of a barrel; between them twin plasma rails held by rib clamps
  * a lens-shaped firing APERTURE (iris + chrome rim + mandibles) where the jaws converge
  * curved energy CONDUITS (glowing + dark) running over the left flank and from the reactor forward
  * GILL vents on both sides of the lower jaw, behind hinged armour covers
  * a sculpted handle loop (grip + support sweep back to the tail) instead of a stock / pistol grip,
    a talon trigger hanging free from the belly, a sensor eye instead of a sight
Asymmetric: reactor on the right, conduit bundle on the left. Muzzle +X, top +Z, left +Y, metres.

Reload (vent): the core overheats -> the crest hood lifts and both gill covers swing open -> cyan heat
vents -> the chamber stabilises -> armour closes and the weapon recharges.
"""
from veydran_kit import *
import veydran_kit

GAME_ID = "VeydranPlasmaRifle"
ID = "VYPlasmaRifleV3"
TEXTURE_SETS = "per_group"  # Body / Dark / Trim / moving parts each get their own 1024 texture set
BORE_Z = 0.038
APERTURE_X = 0.495
VENT_X = [0.190 + 0.033 * i for i in range(5)]
DETAILS = [((-0.03, -0.04, 0.05), (0.35, -1.0, 0.35), 0.40), ((0.26, 0.03, 0.0), (0.35, 1.0, 0.2), 0.36)]

# (x, top z, bottom z, half width)
HULL = [(-0.400, 0.042, 0.028, 0.006), (-0.360, 0.072, 0.006, 0.026), (-0.290, 0.100, -0.010, 0.040), (-0.200, 0.114, -0.014, 0.045),
        (-0.110, 0.112, -0.008, 0.045), (-0.020, 0.104, 0.000, 0.042), (0.060, 0.094, 0.004, 0.037), (0.125, 0.084, 0.010, 0.029)]
UPPER = [(0.040, 0.092, 0.046, 0.034), (0.160, 0.086, 0.052, 0.028), (0.300, 0.078, 0.057, 0.021), (0.440, 0.069, 0.058, 0.013),
         (0.530, 0.062, 0.056, 0.006), (0.565, 0.058, 0.055, 0.0012)]
LOWER = [(0.040, 0.026, -0.026, 0.034), (0.160, 0.024, -0.032, 0.030), (0.300, 0.022, -0.026, 0.023), (0.420, 0.022, -0.012, 0.015),
         (0.500, 0.024, 0.004, 0.007), (0.535, 0.026, 0.016, 0.0012)]
REACTOR_C = (-0.030, -0.034, 0.050)
CLOSEUPS = [("plasma chamber", (-0.030, -0.034, 0.055), (0.30, -1.0, 0.40), 0.40),
            ("vent mechanism", (0.258, -0.020, 0.000), (0.20, -1.0, -0.30), 0.34)]


def materials():
    import vy_family
    return vy_family.add_relief(base_materials())


def base_materials():
    M = veydran_kit.materials()
    M.update({
        "armour": surface("VY3_Armour", srgb(112, 58, 198), 0.30, 0.85, wear=srgb(210, 192, 246), wear_amt=0.6, grime=0.5, noise=0.06, edge_dist=0.0016),
        "crest": surface("VY3_Crest", srgb(70, 36, 128), 0.34, 0.8, wear=srgb(176, 146, 232), wear_amt=0.55, grime=0.55, noise=0.09, flecks=0.04, edge_dist=0.0018),
        "frame": surface("VY3_Exo", srgb(34, 30, 44), 0.44, 0.9, wear=srgb(140, 132, 160), wear_amt=0.65, grime=0.6, noise=0.10, flecks=0.05, edge_dist=0.0014),
        "sinew": surface("VY3_Sinew", srgb(46, 32, 58), 0.62, 0.2, wear=srgb(110, 90, 130), wear_amt=0.35, wear_metal=0.0, grime=0.5, noise=0.12, flecks=0.06),
        "steel": surface("VY3_Steel", srgb(72, 66, 86), 0.30, 1.0, wear=srgb(190, 184, 206), wear_amt=0.5, grime=0.45, noise=0.06),
        "plasma": surface("VY3_Plasma", srgb(40, 170, 255), 0.3, 0.0, grime=0.0, noise=0.0, emit=srgb(30, 160, 255), emit_strength=4.5),
    })
    return M


# ------------------------------------------------------------------ organic helpers
def shrink(keys, d):
    return [(x, t - d, b + d, max(w - d, 0.0012)) for x, t, b, w in keys]


def surf(sec, x, a_deg, off=0.0):
    zc, w, top, bot, p, ridge = sec(x)
    return tuple(veydran_kit._ring(x, (zc, w + off, top + off, bot + off, p, ridge), math.radians(a_deg)))


def tube(name, pts, r, r1=None, segs=14, per=None):
    """smooth tube through 3D points (Catmull-Rom), parallel-transport frames, optional taper to r1"""
    P = [Vector(p) for p in pts]
    per = per or (7 if high() else 3)
    S = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for k in range(per):
            t = k / per
            S.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    S.append(P[-1])
    n = nseg(segs)
    bm = bmesh.new()
    rings, prev = [], None
    for i, c in enumerate(S):
        tg = (S[min(i + 1, len(S) - 1)] - S[max(i - 1, 0)]).normalized()
        ref = prev if prev is not None else (Vector((0, 0, 1)) if abs(tg.z) < 0.9 else Vector((0, 1, 0)))
        nr = (ref - tg * ref.dot(tg)).normalized()
        prev = nr
        bi = tg.cross(nr)
        rr = r if r1 is None else r + (r1 - r) * i / (len(S) - 1)
        rings.append([bm.verts.new(c + (nr * math.cos(2 * math.pi * k / n) + bi * math.sin(2 * math.pi * k / n)) * rr) for k in range(n)])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    return mesh_object(name, bm)


def ellipsoid(name, c, radii, u=32, v=16):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u if high() else max(6, int(u * 0.5)), v_segments=v if high() else max(4, int(v * 0.5)), radius=1.0)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(c)) @ Matrix.Diagonal((radii[0], radii[1], radii[2], 1.0)), verts=bm.verts)
    return mesh_object(name, bm)


def ellipse_ring(name, c, ra, rb, tr, plane="YZ", nu=48, nv=10):
    """ring whose centre line is an ellipse (ra, rb) in the given plane, tube radius tr"""
    nu, nv = nseg(nu), max(6, nseg(nv))
    bm = bmesh.new()
    C = Vector(c)
    rings = []
    for i in range(nu):
        t = 2 * math.pi * i / nu
        if plane == "YZ":
            e, rad, ax = Vector((0, ra * math.cos(t), rb * math.sin(t))), Vector((0, math.cos(t), math.sin(t))), Vector((1, 0, 0))
        else:  # XZ
            e, rad, ax = Vector((ra * math.cos(t), 0, rb * math.sin(t))), Vector((math.cos(t), 0, math.sin(t))), Vector((0, 1, 0))
        rings.append([bm.verts.new(C + e + (rad * math.cos(2 * math.pi * k / nv) + ax * math.sin(2 * math.pi * k / nv)) * tr) for k in range(nv)])
    for i in range(nu):
        a, b = rings[i], rings[(i + 1) % nu]
        for k in range(nv):
            j = (k + 1) % nv
            bm.faces.new((a[k], a[j], b[j], b[k]))
    return mesh_object(name, bm)


def node(M, p, r=0.0024, mat="chrome"):
    """organic bolt node: a small domed boss"""
    if high():
        o = ellipsoid("node", p, (r, r, r), u=14, v=8)
    else:
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=6, v_segments=4, radius=1.0)
        bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(p)) @ Matrix.Diagonal((r, r, r, 1.0)), verts=bm.verts)
        o = mesh_object("node", bm)
    finish(o, T, M[mat], bevel=0.0)


def lres(nx, na):
    """explicit loft resolution on the game mesh only (None = kit default on high)"""
    return (None, None) if high() else (nx, na)


FORM = {"on": True}  # sculpted plates (dome + lifted front edge + rolled lip) on every V3-family weapon


def scale(M, sec, x0, x1, a0, a1, off, thick, mat, taper=0.18, cracks=0, nodes=()):
    """one armour scale hugging a shell (loft_plate), optional crack grooves (bake), bolt nodes"""
    nx, na = lres(8, 4)
    sculpt = dict(dome=0.9, flare=min(0.0016, thick * 0.35), lip=0.55) if FORM["on"] else {}
    p = loft_plate("scale", x0, x1, sec, a0, a1, off=off, thick=thick, taper=taper, nx=nx, na=na, **sculpt)
    if cracks:
        cs = []
        for k in range(cracks):
            x = x0 + (x1 - x0) * (k + 1) / (cracks + 1)
            a = (a0 + a1) / 2 + (k % 2 * 2 - 1) * (a1 - a0) * 0.18
            q = surf(sec, x, a, off + thick)
            cs.append(box("crack", q, (0.0016, 0.03, 0.03), rot=[("Z", 18 * (1 if k % 2 else -1)), ("Y", 30 if k % 2 else -22)]))
        cut(p, fine(cs))
    if high():  # bake-only surface detail: inset border grooves, a transverse growth seam, pitting
        span, L = a1 - a0, x1 - x0
        d = off + thick * 0.55
        g = [loft_plate("groove", x0 + 0.12 * L, x1 - 0.12 * L, sec, a, a + 0.9, off=d, thick=thick, nx=24, na=2, taper=1.0)
             for a in (a0 + 0.2 * span, a1 - 0.2 * span - 0.9)]
        xs = x0 + 0.30 * L
        g.append(loft_plate("seam", xs, xs + 0.0013, sec, a0 + 0.2 * span, a1 - 0.2 * span, off=d, thick=thick, nx=1, na=16, taper=1.0))
        for k in range(6):
            h = abs(math.sin((x0 * 97.0 + a0) * 13.1 + k * 7.7))
            px, pa = x0 + L * (0.38 + 0.5 * ((h * 3.3) % 1.0)), a0 + span * (0.28 + 0.44 * ((h * 5.9) % 1.0))
            g.append(ellipsoid("pit", surf(sec, px, pa, off + thick), (0.0012, 0.0012, 0.0012), u=10, v=6))
        cut(p, g)
    finish(p, B, M[mat], bevel=0.0010 if high() else 0.0, angle=30)
    for (x, a) in nodes:
        node(M, surf(sec, x, a, off + thick))
    return p


def build(M):
    HS = section(HULL, p=2.3, ridge=0.008)
    US = section(UPPER, p=2.2, ridge=0.004)
    LS = section(LOWER, p=2.0)

    # ================================================================ exoskeleton: hull frame + belly vertebrae
    fr = loft("hull_exo", -0.396, 0.124, section(shrink(HULL, 0.004), p=2.3, ridge=0.004), *lres(14, 14))
    finish(fr, D, M["frame"], bevel=0.0010)
    for i in range(10):  # vertebral ribs along the exposed belly
        x = -0.330 + i * 0.038
        rib = loft_plate("belly_rib", x, x + 0.013, HS, 238, 302, off=-0.0015, thick=0.0042, taper=0.5, nx=None if high() else 2, na=None if high() else 5)
        finish(rib, T, M["steel"], bevel=0.0006 if high() else 0.0, angle=30)
    finish(loft_plate("belly_glow", -0.300, 0.020, HS, 262, 278, off=-0.0030, thick=0.0016, taper=1.0), G, M["plasma"], bevel=0.0)

    # ================================================================ carapace: overlapping scales (rear ones on top)
    # top, split by an exposed plasma channel down the spine
    for (x0, x1, off, mat) in ((-0.392, -0.296, 0.0046, "crest"), (-0.308, -0.204, 0.0034, "armour"), (-0.216, -0.112, 0.0022, "crest")):
        scale(M, HS, x0, x1, 50, 86, off, 0.0055, mat, cracks=2, nodes=[(x1 - 0.012, 56)])
        scale(M, HS, x0, x1, 94, 130, off, 0.0055, mat, cracks=2, nodes=[(x1 - 0.012, 124)])
    tops = [surf(HS, x, 90, -0.0006) for x in [-0.372 + k * 0.04 for k in range(11)]]
    finish(tube("spine_channel", tops, 0.0030, segs=12), G, M["plasma"], bevel=0.0)
    scale(M, HS, 0.040, 0.124, 46, 134, 0.0030, 0.0050, "armour", cracks=1)
    # left flank (conduit side): four staggered scales
    for (x0, x1, off, mat) in ((-0.384, -0.252, 0.0040, "armour"), (-0.264, -0.132, 0.0030, "crest"), (-0.144, -0.010, 0.0020, "armour"), (-0.022, 0.124, 0.0012, "crest")):
        scale(M, HS, x0, x1, -42, 46, off, 0.0050, mat, cracks=2, nodes=[(x0 + 0.014, 38), (x0 + 0.014, -34)])
    # right flank: rear scales, the reactor, a front scale
    for (x0, x1, off, mat) in ((-0.384, -0.252, 0.0040, "armour"), (-0.264, -0.108, 0.0030, "crest"), (0.040, 0.124, 0.0012, "armour")):
        scale(M, HS, x0, x1, 134, 222, off, 0.0050, mat, cracks=2, nodes=[(x0 + 0.014, 142), (x0 + 0.014, 214)])

    # ================================================================ dorsal horn: swept, hooked forward, left of the spine
    horn = [(-0.380, 0.070), (-0.320, 0.108), (-0.250, 0.128), (-0.180, 0.138), (-0.110, 0.146), (-0.062, 0.152), (-0.090, 0.138),
            (-0.160, 0.124), (-0.240, 0.112), (-0.310, 0.094)]
    hn = ext_xz("dorsal_horn", rounded(horn, [0.004, 0.010, 0.012, 0.012, 0.008, 0.0012, 0.006, 0.010, 0.010, 0.008]), 0.0150, 0.0250)
    cut(hn, fine([box("horn_crack", (-0.30 + k * 0.05, 0.02, 0.13), (0.0016, 0.03, 0.03), rot=[("Y", 35)]) for k in range(4)]))
    finish(hn, B, M["crest"], bevel=0.0028, angle=25, segs=3)
    finish(ext_xz("horn_glow", rounded(band([(-0.300, 0.110), (-0.220, 0.126), (-0.140, 0.136)], 0.0022), 0.0009), 0.0252, 0.0262), G, M["plasma"], bevel=0.0)
    for x, z in ((-0.290, 0.104), (-0.200, 0.120)):
        node(M, (x, 0.0262, z - 0.006))

    # ================================================================ crest hood over the chamber (opens on reload)
    finish(loft_plate("chamber_glow", -0.112, 0.042, HS, 48, 132, off=0.0004, thick=0.0012, taper=1.0), G, M["plasma"], bevel=0.0)
    with rig("Crest"):
        hood = loft_plate("crest_hood", -0.126, 0.060, HS, 36, 144, off=0.0060, thick=0.0068, taper=0.15, nx=None if high() else 12, na=None if high() else 10)
        cut(hood, [box("hood_slit", (-0.070 + k * 0.034, 0, 0.11), (0.006, 0.110, 0.05), rot=[("Y", -28)]) for k in range(4)])
        finish(hood, B, M["armour"], bevel=0.0012, angle=30)
        lip = loft("hood_lip", 0.030, 0.084, section([(0.030, 0.124, 0.104, 0.030), (0.060, 0.122, 0.100, 0.020), (0.084, 0.106, 0.098, 0.004)], p=2.0, ridge=0.004), *lres(8, 12))
        finish(lip, B, M["crest"], bevel=0.0010)  # hooked front lip of the hood
        top = loft_plate("crest_top", -0.104, 0.034, HS, 66, 114, off=0.0130, thick=0.0045, taper=0.2)
        cut(top, fine([box("top_crack", (-0.06 + k * 0.04, 0, 0.13), (0.0016, 0.03, 0.03), rot=[("Z", 20), ("Y", -25)]) for k in range(3)]))
        finish(top, B, M["crest"], bevel=0.0010, angle=30)
        for x, a in ((-0.112, 44), (-0.112, 136), (0.048, 46), (0.048, 134)):
            node(M, surf(HS, x, a, 0.0128))

    # ================================================================ reactor (right flank)
    cx, cy, cz = REACTOR_C
    shell = ellipsoid("reactor_shell", REACTOR_C, (0.075, 0.028, 0.040), u=40 if high() else 24, v=20 if high() else 12)
    cut(shell, [ellipsoid("reactor_hollow", REACTOR_C, (0.070, 0.024, 0.035), u=40 if high() else 24, v=20 if high() else 12)] +
        [rbox("reactor_slit", (cx - 0.044 + k * 0.022, -0.062, cz), (0.009, 0.034, 0.060 * math.sqrt(1 - ((-0.044 + k * 0.022) / 0.075) ** 2)), 0.004) for k in range(5)])
    finish(shell, D, M["frame"], bevel=0.0010)
    finish(ellipsoid("reactor_core", (cx, cy - 0.002, cz), (0.062, 0.020, 0.030), u=32, v=16), G, M["plasma"], bevel=0.0)
    finish(ellipse_ring("reactor_rim", (cx, -0.046, cz), 0.069, 0.037, 0.0030, plane="XZ"), T, M["chrome"], bevel=0.0)
    for k in range(5):  # bright filaments inside each slit
        f = math.sqrt(1 - ((-0.044 + k * 0.022) / 0.075) ** 2)
        finish(rbox("filament", (cx - 0.044 + k * 0.022, cy - 0.024 * f + 0.001, cz), (0.0022, 0.002, 0.050 * f), 0.001), G, M["plasma"], bevel=0.0)
    for x in (cx - 0.074, cx + 0.074):
        node(M, (x, cy - 0.004, cz), r=0.0062, mat="steel")
    # energy conduits leaving the reactor (glowing) - forward into the jaws, back under the scales
    finish(tube("reactor_fwd", [(0.040, -0.048, 0.052), (0.080, -0.047, 0.060), (0.116, -0.036, 0.058), (0.160, -0.026, 0.050)], 0.0036), G, M["plasma"], bevel=0.0)
    finish(tube("reactor_back", [(-0.100, -0.050, 0.054), (-0.140, -0.051, 0.066), (-0.186, -0.049, 0.078), (-0.230, -0.046, 0.084)], 0.0036), G, M["plasma"], bevel=0.0)
    for p in ((0.080, -0.047, 0.060), (-0.140, -0.051, 0.066)):
        finish(ellipsoid("conduit_clamp", p, (0.0050, 0.0062, 0.0062), u=16, v=8), T, M["steel"], bevel=0.0)

    # ================================================================ conduit bundle (left flank)
    xs = [-0.340 + k * 0.05 for k in range(10)]
    finish(tube("bundle_glow", [surf(HS, x, -18, 0.0080) for x in xs] + [(0.150, 0.024, 0.008)], 0.0034), G, M["plasma"], bevel=0.0)
    for a, rr in ((-6, 0.0032), (-30, 0.0030)):
        finish(tube("bundle_sinew", [surf(HS, x, a, 0.0074) for x in xs] + [(0.150, 0.020 if a < -10 else 0.026, 0.002 if a < -10 else 0.016)], rr), D, M["sinew"], bevel=0.0)
    for x in xs[1:-1:2]:
        q = surf(HS, x, -18, 0.0080)
        finish(ellipsoid("bundle_clamp", q, (0.0048, 0.0060, 0.0150), u=16, v=8), T, M["steel"], bevel=0.0)

    # ================================================================ upper jaw
    finish(loft("upper_exo", 0.040, 0.563, section(shrink(UPPER, 0.0028), p=2.2, ridge=0.002), *lres(16, 12)), D, M["frame"], bevel=0.0010)
    for (x0, x1, off, mat) in ((0.046, 0.192, 0.0046, "crest"), (0.176, 0.322, 0.0034, "armour"), (0.306, 0.452, 0.0022, "crest"), (0.436, 0.566, 0.0010, "armour")):
        scale(M, US, x0, x1, 32, 148, off, 0.0050, mat, cracks=2, nodes=[(x0 + 0.012, 40), (x0 + 0.012, 140)] if x0 < 0.4 else ())
    for (x0, x1) in ((0.060, 0.252), (0.236, 0.424)):
        scale(M, US, x0, x1, -28, 36, 0.0016, 0.0040, "armour", cracks=1)
        scale(M, US, x0, x1, 144, 208, 0.0016, 0.0040, "armour", cracks=1)
    finish(loft_plate("upper_glow", 0.100, 0.480, US, 250, 290, off=-0.0018, thick=0.0016, taper=1.0), G, M["plasma"], bevel=0.0)
    # sensor eye
    q = surf(US, 0.150, 90, 0.0100)
    finish(ellipsoid("eye_socket", (0.150, 0, q[2] - 0.001), (0.022, 0.0085, 0.0042), u=24, v=10), D, M["frame"], bevel=0.0)
    finish(ellipsoid("eye", (0.152, 0, q[2] + 0.0012), (0.016, 0.0050, 0.0030), u=24, v=10), G, M["glow"], bevel=0.0)

    # ================================================================ lower jaw, gill vents, ventral blade
    lj = loft("lower_jaw", 0.040, 0.535, LS, *lres(18, 14))
    slots = lambda s, depth=0.022: [(rbox("gill_slot", (x, s * 0.026, -0.004), (0.011, depth, 0.030), 0.004) if high() else box("gill_slot", (x, s * 0.026, -0.004), (0.011, depth, 0.030))) for x in VENT_X]
    def tilt(objs):
        for o, x in zip(objs, VENT_X):
            rotate(o, 25, "Y", (x, 0, -0.004))
        return objs
    cut(lj, tilt(slots(1)) + tilt(slots(-1)))
    if high():  # bake-only segment ribbing under the jaw
        cut(lj, [loft_plate("jaw_rib", x, x + 0.0013, LS, 200, 340, off=-0.0007, thick=0.004, nx=1, na=24, taper=1.0)
                 for x in [0.050 + 0.011 * k for k in range(40)]])
    finish(lj, D, M["frame"], bevel=0.0012)
    for s in (-1, 1):
        finish(rbox("gill_glow", (0.256, s * 0.0168, -0.004), (0.165, 0.002, 0.034), 0.004), G, M["plasma"], bevel=0.0)
        for x in VENT_X:  # fins between the slots
            f = rbox("gill_fin", (x + 0.0165, s * 0.0215, -0.004), (0.0030, 0.010, 0.026), 0.001)
            rotate(f, 25, "Y", (x + 0.0165, 0, -0.004))
            finish(f, T, M["steel"], bevel=0.0)
    for tag, s, a0, a1 in (("VentL", 1, -55, 28), ("VentR", -1, 152, 235)):
        with rig(tag):
            cv = loft_plate("gill_cover", 0.172, 0.344, LS, a0, a1, off=0.0008, thick=0.0042, taper=0.25, nx=None if high() else 11, na=None if high() else 5)
            cut(cv, tilt(slots(s, 0.040)))
            finish(cv, B, M["armour"], bevel=0.0010, angle=30)
            for x in (0.182, 0.334):
                node(M, surf(LS, x, 8 if s > 0 else 172, 0.0050))
            ridge = loft_plate("gill_ridge", 0.176, 0.340, LS, (20 if s > 0 else 152), (28 if s > 0 else 160), off=0.0048, thick=0.0030, taper=0.3, nx=None if high() else 10, na=None if high() else 2)
            finish(ridge, T, M["chrome"], bevel=0.0004 if high() else 0.0, angle=30)
    blade = [(0.080, -0.018), (0.300, -0.020), (0.420, -0.008), (0.470, -0.002), (0.380, -0.028), (0.260, -0.052), (0.150, -0.050), (0.090, -0.034)]
    bl = ext_xz("ventral_blade", rounded(blade, [0.006, 0.010, 0.006, 0.001, 0.016, 0.012, 0.012, 0.006]), -0.0055, 0.0055)
    cut(bl, fine([box("blade_crack", (0.18 + k * 0.06, 0, -0.03), (0.0016, 0.02, 0.03), rot=[("Y", 30)]) for k in range(4)]))
    finish(bl, B, M["crest"], bevel=0.0022, angle=25, segs=3)
    finish(ext_xz("blade_glow", rounded(band([(0.160, -0.0475), (0.260, -0.0495), (0.380, -0.0255), (0.455, -0.004)], 0.0024), 0.001), -0.0036, 0.0036), G, M["plasma"], bevel=0.0)

    # ================================================================ plasma rails, rib clamps, spine (between the jaws)
    for s in (-1, 1):
        pts = [(x, s * (0.0066 - 0.0012 * k / 7), BORE_Z + 0.0016 * math.sin(k * 1.3)) for k, x in enumerate([0.120 + 0.053 * k for k in range(8)])]
        finish(tube("plasma_rail", pts, 0.0031), G, M["plasma"], bevel=0.0)
        for x in (0.150, 0.225, 0.300, 0.375, 0.450):
            finish(tube("rib_clamp", [(x, s * 0.012, 0.020), (x + 0.006, s * 0.0185, BORE_Z + 0.001), (x + 0.012, s * 0.012, 0.059)], 0.0034, segs=12), D, M["sinew"], bevel=0.0)
            node(M, (x + 0.006, s * 0.0205, BORE_Z + 0.001), r=0.0026, mat="steel")
    finish(tube("spine", [(0.120, 0, BORE_Z), (0.300, 0, BORE_Z - 0.001), (0.470, 0, BORE_Z)], 0.0040), D, M["frame"], bevel=0.0)
    for k in range(12):
        x = 0.135 + k * 0.028
        finish(ellipsoid("vertebra", (x, 0, BORE_Z), (0.0040, 0.0068, 0.0068), u=16 if high() else 8, v=8 if high() else 4), T, M["steel"], bevel=0.0)

    # ================================================================ firing aperture
    finish(ellipse_ring("aperture_rim", (APERTURE_X, 0, BORE_Z), 0.0120, 0.0160, 0.0026, plane="YZ"), T, M["chrome"], bevel=0.0)
    finish(ellipse_ring("aperture_inner", (APERTURE_X - 0.006, 0, BORE_Z), 0.0095, 0.0130, 0.0018, plane="YZ", nu=40, nv=8), D, M["frame"], bevel=0.0)
    finish(ellipsoid("iris", (APERTURE_X + 0.001, 0, BORE_Z), (0.0032, 0.0100, 0.0138), u=28, v=12), G, M["glow"], bevel=0.0)
    for s in (-1, 1):
        finish(tube("mandible", [(0.468, s * 0.016, BORE_Z - 0.008), (0.505, s * 0.019, BORE_Z - 0.012), (0.540, s * 0.010, BORE_Z - 0.007)], 0.0040, r1=0.0005, segs=12),
               T, M["chrome"], bevel=0.0)

    # ================================================================ handle loop (grip + support sweep), talon trigger, spur
    # grip: a curved sinew limb (no pistol-grip block), raked back, swelling at the palm, wrapped in grooves
    gpath = [(-0.076, 0, 0.006), (-0.082, 0, -0.030), (-0.094, 0, -0.070), (-0.108, 0, -0.104), (-0.120, 0, -0.124)]
    gr = tube("grip", gpath, 0.0150, r1=0.0125, segs=20)
    gr.data.transform(Matrix.Translation((-0.1, 0, -0.06)) @ Matrix.Diagonal((1.12, 1.0, 1.0, 1.0)) @ Matrix.Translation((0.1, 0, 0.06)))
    cut(gr, fine([box("wrap", (-0.092, 0, -0.012 - k * 0.010), (0.05, 0.05, 0.0014), rot=[("Y", 22 - k * 2)]) for k in range(10)]))
    finish(gr, D, M["sinew"], bevel=0.0, angle=25)
    # carapace guard over the back of the grip, and a knuckle where the grip meets the support loop
    back = [(-0.088, 0.000), (-0.100, -0.046), (-0.116, -0.090), (-0.132, -0.118)]
    bk = ext_xz("grip_back", rounded(band(back, [0.012, 0.014, 0.012, 0.008]), 0.004), -0.0105, 0.0105)
    bk.data.transform(Matrix.Translation((-0.010, 0, 0)))
    finish(bk, B, M["crest"], bevel=0.0030, angle=25, segs=3)
    finish(ellipsoid("knuckle", (-0.118, 0, -0.124), (0.020, 0.0150, 0.0130), u=24, v=12), B, M["armour"], bevel=0.0)
    for s in (-1, 1):
        node(M, (-0.112, s * 0.0150, -0.121), r=0.0030)
        node(M, (-0.104, s * 0.0105, -0.040), r=0.0022)
    def qb(a, c, b, n):
        return [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1]) for t in [k / (n - 1) for k in range(n)]]
    spts = qb((-0.118, -0.124), (-0.290, -0.134), (-0.352, -0.004), 11)
    sp = ext_xz("support", rounded(band(spts, [0.030 - 0.007 * math.sin(math.pi * k / 10) for k in range(11)]), 0.004, None if high() else 1), -0.013, 0.013)
    cut(sp, fine([box("sup_crack", (-0.20 + k * 0.06, 0, -0.08 + k * 0.02), (0.0016, 0.04, 0.03), rot=[("Y", 25)]) for k in range(3)]))
    finish(sp, B, M["crest"], bevel=0.0050, angle=25, segs=3)
    for s in (-1, 1):
        y0, y1 = sorted((s * 0.0128, s * 0.0140))
        finish(ext_xz("support_channel", rounded(band(spts[2:-1], 0.0036), 0.0014), y0, y1), G, M["plasma"], bevel=0.0)
        for x, z in (spts[1], spts[-2]):
            node(M, (x, s * 0.0135, z))
    tal = ext_xz("talon", rounded([(-0.050, 0.000), (-0.040, 0.000), (-0.041, -0.018), (-0.048, -0.032), (-0.058, -0.038), (-0.060, -0.031), (-0.052, -0.018)], 0.0015), -0.0032, 0.0032)
    finish(tal, T, M["chrome"], bevel=0.0005)
    spur = ext_xz("spur", rounded([(-0.016, 0.004), (0.020, 0.006), (0.004, -0.020), (-0.012, -0.036), (-0.018, -0.030), (-0.012, -0.012)], [0.004, 0.004, 0.006, 0.001, 0.003, 0.004]), -0.0050, 0.0050)
    finish(spur, B, M["crest"], bevel=0.0016, angle=25, segs=3)


RELOAD = {
    "length": 2.6,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Crest": (-0.126, 0.0, 0.112), "VentL": (0.258, 0.025, 0.010), "VentR": (0.258, -0.025, 0.010)},
    "tracks": {
        # 1 overheat (shudder) -> 2 open -> 3 vent -> 4 stabilise -> 5 close + recharge
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.10, (0, 0, 0), (0, 0, 1.6)), (0.20, (0, 0, 0), (0, 0, -1.6)), (0.30, (0, 0, 0), (0, 0, 1.0)),
                (0.45, (0, 0, -0.01), (12, -6, 0)), (2.05, (0, 0, -0.01), (12, -6, 0)), (2.30, (0, 0, 0), (-3, -2, 0)), (2.6, (0, 0, 0), (0, 0, 0))],
        "Crest": [(0.0, (0, 0, 0), (0, 0, 0)), (0.38, (0, 0, 0), (0, 0, 0)), (0.62, (0, 0, 0.004), (0, -30, 0)), (1.80, (0, 0, 0.004), (0, -30, 0)),
                  (2.02, (0, 0, 0), (0, 0, 0)), (2.6, (0, 0, 0), (0, 0, 0))],
        "VentL": [(0.0, (0, 0, 0), (0, 0, 0)), (0.42, (0, 0, 0), (0, 0, 0)), (0.64, (0, 0.002, 0), (55, 0, 0)), (1.76, (0, 0.002, 0), (55, 0, 0)),
                  (1.98, (0, 0, 0), (0, 0, 0)), (2.6, (0, 0, 0), (0, 0, 0))],
        "VentR": [(0.0, (0, 0, 0), (0, 0, 0)), (0.42, (0, 0, 0), (0, 0, 0)), (0.64, (0, -0.002, 0), (-55, 0, 0)), (1.76, (0, -0.002, 0), (-55, 0, 0)),
                  (1.98, (0, 0, 0), (0, 0, 0)), (2.6, (0, 0, 0), (0, 0, 0))],
    },
}


def _steam_mat():
    """soft heat haze: opacity falls off towards the silhouette (facing), so puffs read as vapour, not balls"""
    m = bpy.data.materials.new("FX_Steam")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    out = N.new("ShaderNodeOutputMaterial")
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.62, 0.88, 1.0, 1); em.inputs["Strength"].default_value = 0.9
    tr = N.new("ShaderNodeBsdfTransparent")
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 3.0
    mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 0.22
    mix = N.new("ShaderNodeMixShader")
    L.new(lw.outputs["Facing"], inv.inputs[1]); L.new(inv.outputs[0], pw.inputs[0]); L.new(pw.outputs[0], mul.inputs[0])
    L.new(mul.outputs[0], mix.inputs["Fac"]); L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs["Surface"])
    for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND"), ("use_backface_culling", True)):
        try:
            setattr(m, attr, val)
        except Exception:
            pass
    return m


def reload_fx(sc, empties, fps):
    """video only: overheat flare -> dim while venting (steam from gills + under the hood) -> stabilise -> recharge flare"""
    from vy_plasma_rifle import _emit_mat, _sphere
    sc.frame_set(1)
    glow_mats = {m for o in sc.objects if o.type == "MESH" and o.name.endswith("Glow") for m in o.data.materials if m and m.use_nodes}
    for m in glow_mats:
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not b:
            continue
        s = b.inputs["Emission Strength"]
        for t, v in ((0.0, 6.0), (0.30, 24.0), (0.60, 14.0), (1.00, 3.0), (1.55, 2.5), (1.85, 6.0), (2.15, 12.0), (2.50, 6.0)):
            s.default_value = v
            s.keyframe_insert("default_value", frame=1 + t * fps)
    steam = _steam_mat()
    gun = empties["Gun"]
    puffs = []
    for side in (-1, 1):
        for i, x in enumerate(VENT_X):
            puffs.append(((x, side * 0.034, -0.004), (side * 0.05, 0.05), 0.62 + i * 0.05))
            puffs.append(((x, side * 0.034, -0.004), (side * 0.06, 0.07), 1.05 + i * 0.05))
    for k in range(4):
        puffs.append(((-0.07 + k * 0.034, 0.0, 0.118), (0.0, 0.09), 0.66 + k * 0.05))
    for n, (loc, (dy, dz), t0) in enumerate(puffs):
        p = _sphere("steam%d" % n, loc, 0.008, steam)
        p.parent = gun
        p.matrix_parent_inverse = gun.matrix_world.inverted()
        for t, l, s in ((t0 - 0.01, loc, 0.0), (t0, loc, 0.3), (t0 + 0.35, (loc[0], loc[1] + dy * 0.6, loc[2] + dz * 0.6), 2.0),
                        (t0 + 0.75, (loc[0] + 0.01, loc[1] + dy, loc[2] + dz), 3.0), (t0 + 0.76, (loc[0] + 0.01, loc[1] + dy, loc[2] + dz), 0.0)):
            p.location = l
            p.scale = (s, s, s)
            p.keyframe_insert("location", frame=1 + t * fps)
            p.keyframe_insert("scale", frame=1 + t * fps)


def fx_shots(shoot, bounds, renders, prefix):
    """still: a lens-shaped plasma discharge in the aperture and a bolt in flight"""
    import os
    from vy_plasma_rifle import _emit_mat, _sphere
    core = _emit_mat("FX_Core", (0.85, 0.97, 1.0, 1), 40.0)
    hot = _emit_mat("FX_Plasma", (0.25, 0.80, 1.0, 1), 18.0)
    halo = _emit_mat("FX_Halo", (0.20, 0.70, 1.0, 1), 4.0, alpha=0.35)
    made = [_sphere("flash", (APERTURE_X + 0.012, 0, BORE_Z), 0.012, core, scale=(0.8, 0.9, 1.3)),
            _sphere("flash_halo", (APERTURE_X + 0.02, 0, BORE_Z), 0.030, halo, scale=(1.0, 0.8, 1.2))]
    for z in (-1, 1):
        made.append(_sphere("petal", (APERTURE_X + 0.03, 0, BORE_Z + z * 0.014), 0.010, hot, scale=(2.0, 0.5, 0.6)))
    made.append(_sphere("bolt", (0.86, 0, BORE_Z + 0.006), 0.016, core, scale=(2.6, 1, 1)))
    made.append(_sphere("bolt_halo", (0.85, 0, BORE_Z + 0.006), 0.030, halo, scale=(2.4, 1, 1)))
    trail = cyl("trail", 0.0015, 0.56, 0.84, "X", 0, BORE_Z + 0.004, segs=24, r2=0.010)
    trail.data.materials.append(hot)
    made.append(trail)
    c = bounds["c"]
    shoot(os.path.join(renders, prefix + "_fx.png"), (0.40, -1.0, 0.22), focus=(c[0] + 0.2, 0, c[2]), lens=60, dist=2.8)
    for o in made:
        bpy.data.objects.remove(o)
