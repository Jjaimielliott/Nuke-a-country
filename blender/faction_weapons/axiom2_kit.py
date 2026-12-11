"""Axiom Collective parts kit, v2: precursor-machine design language (owner's choice 2026-12-09:
silver + blue hard-light; the v1 white/gold kit, axiom_kit.py, is kept untouched).

  * PRISMS: hard-edged faceted slabs, lofted LINEARLY through chamfered octagonal cross-sections
    (no curves: every surface is a flat facet)
  * FLOATING PLATES: armour stands off the core with deliberate gaps; blue hard-light glows in the gaps
  * GLYPHS: thin glowing circuit lines with 45-degree jogs, set into the plates
  * materials: white armour (owner's choice), brushed silver accents, dark graphite core, bright steel trim, blue hard-light
Muzzle +X, top +Z, left +Y, metres.
"""
import math
import bmesh
from mathutils import Vector
from wlib import *
from veydran_kit import band

B, T, D, G = "Body", "Trim", "Dark", "Glow"
BLUE = (70, 150, 255)


def materials():
    return {
        "silver": surface("AX2_White", srgb(232, 235, 240), 0.30, 0.15, wear=srgb(170, 176, 188), wear_amt=0.35, wear_metal=0.9, grime=0.40, noise=0.02,
                          edge_dist=0.0020, flecks=0.02),
        "silver2": surface("AX2_Silver", srgb(186, 192, 204), 0.24, 0.9, wear=srgb(236, 240, 246), wear_amt=0.5, grime=0.45, noise=0.02, edge_dist=0.0020,
                           relief="fiber", relief_scale=1400.0, relief_amt=0.00008, crack_dark=0.03),
        "graphite": surface("AX2_Graphite", srgb(34, 37, 44), 0.40, 0.85, wear=srgb(120, 126, 140), wear_amt=0.45, grime=0.55, noise=0.06, flecks=0.04, edge_dist=0.0015),
        "steel": surface("AX2_Steel", srgb(208, 212, 220), 0.16, 1.0, grime=0.3, noise=0.03),
        "glow": surface("AX2_Glow", srgb(150, 205, 255), 0.4, 0.0, grime=0.0, noise=0.0, emit=srgb(*BLUE), emit_strength=24.0),
        "plasma": surface("AX2_HardLight", srgb(90, 160, 255), 0.3, 0.0, grime=0.0, noise=0.0, emit=srgb(60, 140, 255), emit_strength=10.0),
    }


def prism(name, keys, yc=0.0):
    """faceted slab lofted LINEARLY through chamfered octagons.
    keys: [(x, ztop, zbot, halfwidth, chamfer_top, chamfer_bottom)] sorted by x; yc shifts it sideways"""
    bm = bmesh.new()
    rings = []
    for (x, zt, zb, w, ct, cb) in keys:
        h = max(zt - zb, 0.0004)
        w = max(w, 0.0004)
        ct = min(ct, w * 0.95, h * 0.48)
        cb = min(cb, w * 0.95, h * 0.48)
        pts = [(w, zb + cb), (w, zt - ct), (w - ct, zt), (-w + ct, zt), (-w, zt - ct), (-w, zb + cb), (-w + cb, zb), (w - cb, zb)]
        rings.append([bm.verts.new((x, yc + y, z)) for (y, z) in pts])
    n = 8
    for a, b in zip(rings, rings[1:]):
        for j in range(n):
            bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_object(name, bm)


def side_plate(name, x0, x1, zt, zb, yc, t=0.0040, rake=0.010, ch=0.0026):
    """a floating armour plate on one flank: trapezoid in side view (ends raked), chamfered top/bottom"""
    return prism(name, [(x0, zt - rake, zb + rake * 0.4, t, ch, ch), (x0 + rake, zt, zb, t, ch, ch),
                        (x1 - rake, zt, zb, t, ch, ch), (x1, zt - rake * 0.5, zb + rake, t, ch, ch)], yc=yc)


def glyph(M, pts, y, w=0.0028, depth=0.0010, both=True, mat="glow"):
    """glowing circuit line [(x, z)] (use 45-degree jogs) on a flank face at |y|"""
    out = []
    for s in ((1, -1) if both else (1,)):
        y0, y1 = sorted((s * (y - depth * 0.5), s * (y + depth)))
        out.append(finish(ext_xz("glyph", band(pts, w), y0, y1), G, M[mat], bevel=0.0))
    return out


def gap_glow(M, x0, x1, z, y, h=0.0030, both=True):
    """hard-light seam lying on a core face, seen through the gap between floating plates"""
    for s in ((1, -1) if both else (1,)):
        y0, y1 = sorted((s * y, s * (y + 0.0010)))
        finish(box("gap_glow", ((x0 + x1) / 2, (y0 + y1) / 2, z), (x1 - x0, y1 - y0, h)), G, M["plasma"], bevel=0.0)


def shard(name, c, r, stretch=1.6):
    """floating hard-light shard: an octahedron stretched along X"""
    bm = bmesh.new()
    x, y, z = c
    v = [bm.verts.new(p) for p in ((x + r * stretch, y, z), (x - r * stretch, y, z), (x, y + r, z), (x, y - r, z), (x, y, z + r), (x, y, z - r))]
    for a, b in ((2, 4), (4, 3), (3, 5), (5, 2)):
        bm.faces.new((v[0], v[a], v[b]))
        bm.faces.new((v[1], v[b], v[a]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_object(name, bm)


def frame_ring(name, c, sx, sz, t, w):
    """rectangular open frame in the XZ plane (outer size sx x sz, bar thickness t, depth w)"""
    x, y, z = c
    outer = [(x - sx / 2, z - sz / 2), (x + sx / 2, z - sz / 2), (x + sx / 2, z + sz / 2), (x - sx / 2, z + sz / 2)]
    o = ext_xz(name, outer, y - w / 2, y + w / 2)
    cut(o, [box(name + "_hole", (x, y, z), (sx - 2 * t, w * 3, sz - 2 * t))])
    return o


def neon(M, pts, y, h=0.0028, both=True, mat="glow"):
    """neon edge-light strip along a flank [(x, z)] at |y| (sits just proud of the face)"""
    for s in ((1, -1) if both else (1,)):
        y0, y1 = sorted((s * (y - 0.0004), s * (y + 0.0009)))
        finish(ext_xz("neon", band(pts, h), y0, y1), G, M[mat], bevel=0.0)


def neon_top(M, x0, x1, z, w=0.0028, y=0.0, mat="glow"):
    """neon strip lying on a top face"""
    finish(box("neon_top", ((x0 + x1) / 2, y, z + 0.0004), (x1 - x0, w, 0.0012)), G, M[mat], bevel=0.0)


def frame_yz(name, x, z, sy, sz, t, depth, y=0.0, sides=4, rot=0.0):
    """open frame around the X axis (a focusing ring): rectangle (sides=4) or polygon, outer size sy x sz, bar t"""
    if sides == 4:
        outer = [(y - sy / 2, z - sz / 2), (y + sy / 2, z - sz / 2), (y + sy / 2, z + sz / 2), (y - sy / 2, z + sz / 2)]
        inner = [(y - sy / 2 + t, z - sz / 2 + t), (y + sy / 2 - t, z - sz / 2 + t), (y + sy / 2 - t, z + sz / 2 - t), (y - sy / 2 + t, z + sz / 2 - t)]
    else:
        outer = [(y + sy / 2 * math.cos(math.radians(rot + 360 * k / sides)), z + sz / 2 * math.sin(math.radians(rot + 360 * k / sides))) for k in range(sides)]
        inner = [(y + (sy / 2 - t) * math.cos(math.radians(rot + 360 * k / sides)), z + (sz / 2 - t) * math.sin(math.radians(rot + 360 * k / sides))) for k in range(sides)]
    o = ext_yz(name, outer, x - depth / 2, x + depth / 2)
    cut(o, [ext_yz(name + "_hole", inner, x - depth, x + depth)])
    return o


def ax_grip(M, x, z, s=1.0, rake=1.0):
    """angular graphite grip with white side plates and neon; (x, z) = top front corner"""
    P = lambda pts: [(x + (px * rake) * s, z + pz * s) for px, pz in pts]
    gp = ext_xz("grip", P([(0.0, 0.0), (-0.038, 0.0), (-0.078, -0.092), (-0.064, -0.102), (-0.038, -0.102), (-0.016, -0.058), (0.002, -0.016)]), -0.0125 * s, 0.0125 * s)
    if high():
        cut(gp, [box("grip_groove", (x - 0.038 * s, 0, z - (0.018 + k * 0.012) * s), (0.08, 0.04, 0.0014), rot=[("Y", -24)]) for k in range(6)])
    finish(gp, D, M["graphite"], bevel=0.0030, segs=1)
    for sy in (1, -1):
        sp = ext_xz("grip_plate", P([(-0.010, -0.008), (-0.034, -0.008), (-0.066, -0.082), (-0.052, -0.090), (-0.038, -0.058)]), *sorted((sy * 0.0125 * s, sy * 0.0150 * s)))
        finish(sp, B, M["silver"], bevel=0.0008, segs=1)
        finish(ext_xz("grip_neon", band(P([(-0.004, -0.010), (-0.020, -0.058), (-0.038, -0.096)]), 0.0030), *sorted((sy * 0.0125 * s, sy * 0.0133 * s))), G, M["glow"], bevel=0.0)
    trig = ext_xz("trigger", P([(0.014, 0.0), (0.022, 0.0), (0.018, -0.020), (0.010, -0.028), (0.008, -0.022)]), -0.0030, 0.0030)
    finish(trig, T, M["steel"], bevel=0.0005)


def chevron_tail(M, x, z, n=3, w0=0.022, h0=0.030, step=0.020):
    """stepped arrowhead tail of floating chevron plates pointing back from x"""
    for k in range(n):
        xk = x - k * step
        w = w0 - k * w0 * 0.23
        h = h0 - k * h0 * 0.2
        ch = ext_xz("chevron", [(xk + 0.012, z + h), (xk - 0.010, z + h * 0.35), (xk - 0.010, z - h * 0.35), (xk + 0.012, z - h),
                                (xk + 0.004, z - h * 0.35), (xk + 0.004, z + h * 0.35)], -w, w)
        finish(ch, B, M["silver"] if k % 2 == 0 else M["silver2"], bevel=0.0010, segs=1)
        neon(M, [(xk + 0.010, z + h * 0.92), (xk - 0.008, z + h * 0.35)], w + 0.0004, h=0.0014)
        if k < n - 1:
            finish(box("tail_glow", (xk - 0.012, 0.0, z), (0.0020, w * 1.4, h * 0.9)), G, M["plasma"], bevel=0.0)


def flank_plates(M, plates, yc, t=0.0050, rigs=None, mats=("silver", "silver2")):
    """floating armour plates on both flanks [(x0, x1, ztop, zbot)], each with a neon underline + glyph.
    rigs = (left_tag, right_tag) to make each flank a moving part"""
    import contextlib
    for i, s in enumerate((1, -1)):
        ctx = rig(rigs[i]) if rigs else contextlib.nullcontext()
        with ctx:
            for k, (x0, x1, zt, zb) in enumerate(plates):
                L = x1 - x0
                p = side_plate("flank_plate", x0, x1, zt, zb, s * yc, t=t, rake=min(0.014, L * 0.12), ch=t * 0.65)
                finish(p, B, M[mats[k % len(mats)]], bevel=0.0008)
                yo = yc + t
                y0, y1 = sorted((s * (yo - 0.0004), s * (yo + 0.0010)))
                if zt - zb > 0.018 and L > 0.05:
                    finish(box("plate_neon", ((x0 + x1) / 2, (y0 + y1) / 2, zb + 0.0042), (L - 0.032, y1 - y0, 0.0026)), G, M["glow"], bevel=0.0)
                    zc = (zt + zb) / 2 + 0.002
                    j = min(0.032, L * 0.25)
                    pts = [(x0 + 0.014, zc - 0.005), (x0 + j, zc - 0.005), (x0 + j + 0.008, zc + 0.003), (x1 - 0.016, zc + 0.003)]
                    finish(ext_xz("glyph", band(pts, 0.0028), y0, y1), G, M["glow"], bevel=0.0)
