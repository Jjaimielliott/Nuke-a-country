"""Veydran Covenant parts kit: smooth organic shells instead of the Terran kit's flat extrusions.

Everything is built from lofts: a cross-section (a rounded "superellipse") swept along the
barrel axis, with its size and height driven by smooth key tables. Armour scales are partial
lofts that hug a shell. Palette: violet metal over dark organic carapace, gunmetal frame,
cyan plasma glow. Muzzle +X, top +Z, left +Y, metres (same as every faction module).
"""
import math
import bmesh
from mathutils import Vector
from wlib import *

B, T, D, G = "Body", "Trim", "Dark", "Glow"


def materials():
    return {
        "violet": surface("VY_Violet", srgb(112, 56, 196), 0.26, 0.9, wear=srgb(196, 168, 240), wear_amt=0.55, grime=0.5, noise=0.09, edge_dist=0.0025),
        "carapace": surface("VY_Carapace", srgb(38, 22, 66), 0.36, 0.6, wear=srgb(150, 112, 212), wear_amt=0.55, grime=0.6, noise=0.22, flecks=0.08, edge_dist=0.003),
        "gunmetal": surface("VY_Gunmetal", srgb(40, 38, 52), 0.40, 1.0, wear=srgb(132, 128, 150), wear_amt=0.5, grime=0.5, noise=0.07),
        "flesh": surface("VY_Grip", srgb(30, 22, 40), 0.70, 0.0, wear=srgb(90, 70, 110), wear_amt=0.3, wear_metal=0.0, grime=0.5, flecks=0.05),
        "chrome": surface("VY_Chrome", srgb(160, 150, 182), 0.18, 1.0, grime=0.3, noise=0.04),
        "glow": surface("VY_Plasma", srgb(80, 215, 255), 0.4, 0.0, grime=0.0, noise=0.0, emit=srgb(60, 205, 255), emit_strength=14.0),
    }


# ------------------------------------------------------------------ smooth key tables
def curve(keys):
    """keys: [(x, a, b, ...)] sorted by x -> f(x) giving smoothly interpolated (a, b, ...)
    (cubic Hermite with averaged slopes; flat at the ends)"""
    xs = [k[0] for k in keys]
    vals = [k[1:] for k in keys]
    n = len(keys)
    m = len(vals[0])

    def slope(i, j):
        if i == 0 or i == n - 1:
            return 0.0
        return 0.5 * ((vals[i + 1][j] - vals[i][j]) / (xs[i + 1] - xs[i]) + (vals[i][j] - vals[i - 1][j]) / (xs[i] - xs[i - 1]))

    def f(x):
        if x <= xs[0]:
            return vals[0]
        if x >= xs[-1]:
            return vals[-1]
        i = max(k for k in range(n - 1) if xs[k] <= x)
        h = xs[i + 1] - xs[i]
        t = (x - xs[i]) / h
        h00, h10, h01, h11 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t, -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
        return tuple(h00 * vals[i][j] + h10 * h * slope(i, j) + h01 * vals[i + 1][j] + h11 * h * slope(i + 1, j) for j in range(m))
    return f


def section(keys, p=2.4, ridge=0.0):
    """key table [(x, z_top, z_bottom, half_width)] -> section function for loft()"""
    f = curve(keys)

    def sec(x):
        top, bot, w = f(x)
        zc = (top + bot) / 2
        h = max(0.0006, (top - bot) / 2)
        return zc, max(0.0006, w), h, h, p, ridge
    return sec


def _ring(x, s, a):
    zc, w, top, bot, p, ridge = s
    c, sn = math.cos(a), math.sin(a)
    e = 2.0 / p
    y = w * math.copysign(abs(c) ** e, c)
    h = top if sn >= 0 else bot
    z = zc + h * math.copysign(abs(sn) ** e, sn)
    if ridge and sn > 0:
        z += ridge * sn ** 8
    return Vector((x, y, z))


def loft(name, x0, x1, sec, nx=None, na=None):
    """closed smooth shell swept along X from x0 to x1"""
    nx = nx or (72 if high() else 26)
    na = na or (48 if high() else 18)
    bm = bmesh.new()
    rings = []
    for i in range(nx + 1):
        x = x0 + (x1 - x0) * i / nx
        s = sec(x)
        rings.append([bm.verts.new(_ring(x, s, 2 * math.pi * j / na)) for j in range(na)])
    for i in range(nx):
        for j in range(na):
            k = (j + 1) % na
            bm.faces.new((rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return mesh_object(name, bm)


def loft_plate(name, x0, x1, sec, a0, a1, off=0.0006, thick=0.0028, nx=None, na=None, taper=0.35, dome=0.0, flare=0.0, lip=0.0):
    """curved armour scale hugging a loft: angles a0..a1 (degrees; 0 = +Y side, 90 = top, 180 = -Y side).
    Thinner towards its edges so it reads as a grown plate, not a cut-out.
    Sculpted form (all 0 = the original flat plate):
      dome   extra outward swell in the middle (fraction of thick)
      flare  the front (x1) edge lifts off the shell by this many metres -> an overlap shadow gap
      lip    a thick rolled rim just behind the front edge (fraction of thick)"""
    nx = nx or (40 if high() else 12)
    na = na or (20 if high() else 7)
    us = [i / nx for i in range(nx + 1)]
    if lip and not high():  # make sure the low mesh has rows on the rim
        us = sorted(set(us + [0.84, 0.91, 0.96]))
    bm = bmesh.new()
    O, I = [], []
    for u in us:
        x = x0 + (x1 - x0) * u
        zc, w, top, bot, p, ridge = sec(x)
        ro, ri = [], []
        lift = flare * max(0.0, (u - 0.55) / 0.45) ** 2
        for j in range(na + 1):
            v = j / na
            a = math.radians(a0 + (a1 - a0) * v)
            ev = min(1.0, 4 * v * (1 - v) * 1.6)
            edge = min(1.0, 4 * u * (1 - u) * 1.6) * ev
            t = thick * (taper + (1 - taper) * edge)
            if dome:
                t += thick * dome * math.sin(math.pi * u) * math.sin(math.pi * v)
            if lip:
                t += thick * lip * math.exp(-((u - 0.91) / 0.055) ** 2) * min(1.0, ev * 1.5)
            o_ = off + lift
            inner = (zc, w + o_, top + o_, bot + o_, p, ridge)
            outer = (zc, w + o_ + t, top + o_ + t, bot + o_ + t, p, ridge)
            ri.append(bm.verts.new(_ring(x, inner, a)))
            ro.append(bm.verts.new(_ring(x, outer, a)))
        O.append(ro); I.append(ri)
    nx = len(us) - 1
    for i in range(nx):
        for j in range(na):
            bm.faces.new((O[i][j], O[i][j + 1], O[i + 1][j + 1], O[i + 1][j]))
            bm.faces.new((I[i][j], I[i + 1][j], I[i + 1][j + 1], I[i][j + 1]))
    for i in range(nx):  # side walls along the two angle edges
        bm.faces.new((O[i][0], O[i + 1][0], I[i + 1][0], I[i][0]))
        bm.faces.new((O[i][na], I[i][na], I[i + 1][na], O[i + 1][na]))
    for j in range(na):  # front / back walls
        bm.faces.new((O[0][j], I[0][j], I[0][j + 1], O[0][j + 1]))
        bm.faces.new((O[nx][j], O[nx][j + 1], I[nx][j + 1], I[nx][j]))
    return mesh_object(name, bm)


def band(pts, thick):
    """centre polyline [(x, z)] -> closed outline of a band of the given thickness (number or list)"""
    left, right = [], []
    n = len(pts)
    for i, p in enumerate(pts):
        a = Vector(pts[max(i - 1, 0)]); b = Vector(pts[min(i + 1, n - 1)])
        d = (b - a).normalized()
        nrm = Vector((-d.y, d.x))
        t = (thick[i] if isinstance(thick, (list, tuple)) else thick) / 2
        q = Vector(p)
        left.append(tuple(q + nrm * t)); right.append(tuple(q - nrm * t))
    return left + list(reversed(right))


def mirror_plate(name, x0, x1, sec, a0, a1, group, mat, **kw):
    """the same scale on both sides (a0..a1 on +Y, mirrored on -Y)"""
    out = []
    for lo_, hi_ in ((a0, a1), (180 - a1, 180 - a0)):
        out.append(finish(loft_plate(name, x0, x1, sec, lo_, hi_, **kw), group, mat, bevel=0.0008, angle=35))
    return out
