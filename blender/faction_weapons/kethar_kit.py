"""Kethar Dominion parts kit: brutal hybrid weapons in black gunmetal with jagged spikes,
red plasma glow and crimson crystal ammunition. Muzzle +X, top +Z, left +Y, metres.
Crystals are Glow parts (lit crimson); spikes and saw-tooth plates give the aggressive silhouette.
"""
import math
import bmesh
from mathutils import Vector, Matrix
from veydran_kit import curve, section, loft, loft_plate, band, mirror_plate
from wlib import *

B, T, D, G = "Body", "Trim", "Dark", "Glow"


def materials():
    return {
        "gunmetal": surface("KD_Gunmetal", srgb(54, 56, 62), 0.38, 1.0, wear=srgb(150, 150, 156), wear_amt=0.75, grime=0.6, noise=0.08, flecks=0.04, edge_dist=0.003),
        "black": surface("KD_Black", srgb(20, 20, 23), 0.5, 0.6, wear=srgb(96, 92, 92), wear_amt=0.6, grime=0.55, noise=0.06, flecks=0.05),
        "crimson": surface("KD_Crimson", srgb(128, 20, 30), 0.42, 0.7, wear=srgb(190, 80, 84), wear_amt=0.55, grime=0.5, noise=0.08),
        "bone": surface("KD_Spike", srgb(70, 64, 62), 0.45, 0.8, wear=srgb(180, 172, 168), wear_amt=0.8, grime=0.5, noise=0.08),
        "rubber": surface("KD_Grip", srgb(24, 20, 22), 0.85, 0.0, grime=0.35, flecks=0.06),
        "glow": surface("KD_Plasma", srgb(255, 50, 50), 0.4, 0.0, grime=0.0, noise=0.0, emit=srgb(255, 40, 40), emit_strength=14.0),
        "crystal": surface("KD_Crystal", srgb(220, 20, 70), 0.15, 0.0, grime=0.0, noise=0.0, emit=srgb(235, 18, 72), emit_strength=4.0),
    }


def saw(x0, x1, z, teeth, h, back=0.35):
    """points for a saw-tooth top edge from x0 to x1 at height z (teeth lean back towards -X)"""
    pts = []
    step = (x1 - x0) / teeth
    for i in range(teeth):
        a = x0 + i * step
        pts.append((a, z))
        pts.append((a + step * back, z + h))
    pts.append((x1, z))
    return pts


def spike(name, base, direction, length, r, sides=5):
    """pyramidal spike from base pointing along direction"""
    d = Vector(direction).normalized()
    ob = cyl(name, r, 0.0, length, "X", 0, 0, segs=sides, r2=0.0003)
    rot = Vector((1, 0, 0)).rotation_difference(d).to_matrix().to_4x4()
    ob.data.transform(rot)
    ob.data.transform(Matrix.Translation(Vector(base)))
    return ob


def crystal(name, base, direction, length, r, sides=6, tip=0.35):
    """faceted crystal: hexagonal prism with a pointed tip, growing from base along direction"""
    bm = bmesh.new()
    rings = []
    for k, (u, rr) in enumerate(((0.0, r * 0.85), (1.0 - tip, r), (1.0, 0.0))):
        if rr == 0.0:
            rings.append([bm.verts.new((u * length, 0, 0))])
            continue
        rings.append([bm.verts.new((u * length, rr * math.cos(2 * math.pi * j / sides + 0.3), rr * math.sin(2 * math.pi * j / sides + 0.3))) for j in range(sides)])
    a, b, tipv = rings[0], rings[1], rings[2][0]
    for j in range(sides):
        k = (j + 1) % sides
        bm.faces.new((a[j], a[k], b[k], b[j]))
        bm.faces.new((b[j], b[k], tipv))
    bm.faces.new(list(reversed(a)))
    ob = mesh_object(name, bm)
    d = Vector(direction).normalized()
    ob.data.transform(Vector((1, 0, 0)).rotation_difference(d).to_matrix().to_4x4())
    ob.data.transform(Matrix.Translation(Vector(base)))
    return ob


def crystal_cluster(M, x, z, n=3, length=0.05, r=0.008, spread=25, lean=-35, y=0.0, group=G):
    """a fan of crystals growing up from (x, z), leaning back"""
    out = []
    for i in range(n):
        a = math.radians(lean + (i - (n - 1) / 2) * spread * 0.4)
        side = (i - (n - 1) / 2) * 0.006
        c = crystal("crystal", (x + side * 0.5, y + side, z), (math.sin(-a) * -1, side * 3, math.cos(a)), length * (1.0 - 0.18 * abs(i - (n - 1) / 2)), r)
        out.append(finish(c, group, M["crystal"], bevel=0.0, angle=60))
    return out


def plate_spikes(M, pts, y, thick=0.004, mat="black"):
    """side armour plate with a jagged outline, both sides"""
    for s in (-1, 1):
        p = ext_xz("jag_plate", pts, min(s * y, s * (y + thick)), max(s * y, s * (y + thick)))
        finish(p, B, M[mat], bevel=0.0010, angle=30)


def grip(M, x, z, h=0.11, w=0.032):
    pts = [(x - 0.052, z), (x, z), (x - 0.012, z - 0.04), (x - 0.024, z - h), (x - 0.064, z - h - 0.006), (x - 0.070, z - h + 0.012),
           (x - 0.060, z - 0.05)]
    g = ext_xz("grip", rounded(pts, 0.006), -w / 2, w / 2)
    cut(g, [box("grip_tex", (x - 0.040, s * w / 2, z - 0.025 - i * 0.016), (0.05, 0.003, 0.004), rot=[("Y", 20)]) for s in (-1, 1) for i in range(5)])
    finish(g, D, M["rubber"], bevel=0.0035, angle=30)


def trigger(M, x, z):
    guard = ext_xz("guard", rounded(band([(x + 0.010, z), (x + 0.012, z - 0.024), (x - 0.006, z - 0.034), (x - 0.050, z - 0.032)], 0.007), 0.0015), -0.006, 0.006)
    finish(guard, B, M["gunmetal"], bevel=0.0012)
    t = ext_xz("trigger", [(x - 0.014, z), (x - 0.006, z), (x - 0.008, z - 0.016), (x - 0.018, z - 0.024), (x - 0.020, z - 0.020), (x - 0.014, z - 0.012)], -0.003, 0.003)
    finish(t, T, M["crimson"], bevel=0.0006)


def brutal_stock(M, x, z_top=0.038, length=0.20, w=0.017):
    """angular open stock with bone spikes on the comb and a rubber butt; x = front edge"""
    x1 = x - length
    st = ext_xz("stock", rounded([(x, z_top), (x, -0.028), (x - length * 0.5, -0.056), (x1, -0.066), (x1 - 0.005, z_top), (x1 + 0.04, z_top + 0.010)],
                                 [0.004, 0.006, 0.008, 0.004, 0.004, 0.006]), -w, w)
    cut(st, [ext_xz("stock_hole", rounded([(x - 0.03, z_top - 0.016), (x - 0.03, -0.012), (x - length * 0.5, -0.036), (x1 + 0.045, -0.040), (x1 + 0.045, z_top - 0.014)], 0.006), -0.03, 0.03)])
    finish(st, B, M["black"], bevel=0.0018, angle=30)
    for k in range(3):
        finish(spike("stock_spike", (x1 + 0.10 - k * 0.035, 0, z_top + 0.008 - k * 0.002), (-0.6, 0, 1.0), 0.028 - k * 0.004, 0.0055), T, M["bone"], bevel=0.0)
    finish(rbox("butt", (x1 - 0.002, 0, -0.012), (0.012, w * 1.9, 0.100), 0.004), D, M["rubber"], bevel=0.0012)
    for s in (-1, 1):
        finish(rbox("stock_glow", (x - length * 0.5, s * (w + 0.0002), z_top - 0.007), (length * 0.5, 0.0016, 0.0030), 0.0012), G, M["glow"], bevel=0.0)


def spiked_brake(M, x, z, r=0.014, length=0.035, teeth=4):
    b = cyl("brake", r, x, x + length, "X", 0, z, segs=8)
    cut(b, [cyl("brake_bore", r * 0.55, x - 0.01, x + length + 0.01, "X", 0, z, segs=20)] +
        [box("brake_port", (x + length * 0.5, s * r, z), (length * 0.35, r, r * 0.5)) for s in (-1, 1)])
    finish(b, B, M["gunmetal"], bevel=0.0010)
    for k in range(teeth):
        a = math.radians(45 + 360 / teeth * k)
        finish(spike("brake_spike", (x + length - 0.008, r * 0.8 * math.cos(a), z + r * 0.8 * math.sin(a)), (1.0, 0.55 * math.cos(a), 0.55 * math.sin(a)), 0.028, 0.0042),
               T, M["bone"], bevel=0.0)
