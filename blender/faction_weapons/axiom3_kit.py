"""Axiom Collective parts kit, v3 (2026-12-10 brief: "sophisticated, premium sci-fi weapons", exotic-weapon
level of detail, still recognisable guns). Builds on axiom2_kit (prisms, glyphs, neon) and adds:

  * curved receiver shells (lofted rounded-box sections) cut with panel seams, vents and windows
  * magnetically suspended parts: plates held off the body by glowing suspension nodes, field lines in the gaps
  * lathe-turned barrels / emitters with cooling fins, rotating hard-light rings, ribbed energy conduits
  * hardware: hex screws, pins, levers
  * materials: white ceramic, brushed titanium, dark internal mechanics, steel, blue-white hard-light,
    white-hot core, translucent hard-light aura
Muzzle +X, top +Z, left +Y, metres.
"""
import math
import bmesh
from mathutils import Vector, Matrix
from wlib import *
from veydran_kit import section, loft, loft_plate, band
from vy_plasma_rifle_v3 import tube, ellipsoid, ellipse_ring
from axiom2_kit import prism, side_plate, frame_yz, frame_ring, shard, neon, neon_top, glyph, gap_glow, B, T, D, G

BLUE = (80, 165, 255)


def materials():
    M = {
        "ceramic": surface("AX3_Ceramic", srgb(234, 236, 240), 0.28, 0.05, wear=srgb(168, 174, 186), wear_amt=0.30, wear_metal=0.9, grime=0.42,
                           noise=0.02, edge_dist=0.0016, flecks=0.015),
        "titanium": surface("AX3_Titanium", srgb(150, 156, 168), 0.30, 1.0, wear=srgb(222, 226, 234), wear_amt=0.55, grime=0.5, noise=0.03,
                            edge_dist=0.0016, relief="fiber", relief_scale=1600.0, relief_amt=0.00006, crack_dark=0.03),
        "inner": surface("AX3_Inner", srgb(30, 33, 40), 0.42, 0.85, wear=srgb(110, 116, 130), wear_amt=0.45, grime=0.6, noise=0.05, flecks=0.04,
                         edge_dist=0.0012),
        "polymer": surface("AX3_Polymer", srgb(40, 43, 50), 0.62, 0.05, wear=srgb(96, 100, 110), wear_amt=0.25, wear_metal=0.0, grime=0.5,
                           noise=0.04, flecks=0.05),
        "steel": surface("AX3_Steel", srgb(206, 210, 218), 0.18, 1.0, grime=0.35, noise=0.03, edge_dist=0.0010),
        "glow": surface("AX3_HardLight", srgb(170, 215, 255), 0.4, 0.0, grime=0.0, noise=0.0, emit=srgb(*BLUE), emit_strength=22.0),
        "core": surface("AX3_Core", srgb(225, 240, 255), 0.3, 0.0, grime=0.0, noise=0.0, emit=srgb(200, 230, 255), emit_strength=30.0),
        "plasma": surface("AX3_Field", srgb(100, 170, 255), 0.3, 0.0, grime=0.0, noise=0.0, emit=srgb(70, 150, 255), emit_strength=9.0),
        "aura": surface("AX3_Aura", srgb(120, 190, 255), 0.3, 0.0, grime=0.0, noise=0.0, emit=srgb(90, 170, 255), emit_strength=9.0),
    }
    b = M["aura"].node_tree.nodes["BSDF"]
    b.inputs["Alpha"].default_value = 0.30
    for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
        try:
            setattr(M["aura"], attr, val)
        except Exception:
            pass
    # axiom2 helpers look these names up
    M["silver"], M["silver2"], M["graphite"] = M["ceramic"], M["titanium"], M["inner"]
    return M


# ------------------------------------------------------------------ shells and cuts
def shell(name, keys, p=2.8, ridge=0.0, nx=None, na=None):
    """curved receiver shell: rounded-box sections [(x, ztop, zbot, halfwidth)] lofted along X"""
    return loft(name, keys[0][0], keys[-1][0], section(keys, p=p, ridge=ridge), nx=nx if high() else (nx or 20), na=na if high() else (na or 20))


def seams(xs, y, z, h, w=0.0011, depth=0.03):
    """vertical panel-seam cutters (bake-only) at the given x positions"""
    return fine([box("seam", (x, y, z), (w, depth, h)) for x in xs]) if high() else []


def slots(x0, x1, n, y, z, sx=0.004, sy=0.03, sz=0.010, rot=None):
    """a row of n vent-slot cutters between x0 and x1"""
    step = (x1 - x0) / max(n - 1, 1)
    return [rbox("slot", (x0 + i * step, y, z), (sx, sy, sz), min(sx, sz) * 0.45) for i in range(n)]


def screw(M, loc, axis="Y", outward=1, r=0.0020):
    return hex_screw("screw", loc, axis, outward, T, M["steel"], r=r, head=0.0011)


def mag_node(M, p, axis="Y", outward=1, r=0.0026):
    """magnetic suspension node: a steel boss with a glowing face, holds a floating part off the body"""
    x, y, z = p
    if axis == "Y":
        a0, a1, u, w = y, y + outward * 0.0016, x, z
    else:
        a0, a1, u, w = z, z + outward * 0.0016, x, y
    finish(cyl("mag_node", r, a0, a1, axis, u, w, segs=16), T, M["steel"], bevel=0.0003)
    if axis == "Y":
        finish(cyl("mag_face", r * 0.62, a1, a1 + outward * 0.0006, axis, u, w, segs=12), G, M["glow"], bevel=0.0)
    else:
        finish(cyl("mag_face", r * 0.62, a1, a1 + outward * 0.0006, axis, u, w, segs=12), G, M["glow"], bevel=0.0)


def field_line(M, p0, p1, r=0.0007):
    """thin hard-light filament across a suspension gap"""
    finish(tube("field", [p0, p1], r, segs=6, per=1), G, M["plasma"], bevel=0.0)


def finned_barrel(M, x0, x1, z, r, fins, fin_r, fin_t=0.0024, mat="inner", fin_mat="titanium", y=0.0):
    """inner barrel with a run of cooling fins"""
    finish(cyl("barrel", r, x0, x1, "X", y, z, segs=24), D, M[mat], bevel=0.0004)
    step = (x1 - x0 - 0.006) / max(fins, 1)
    for i in range(fins):
        x = x0 + 0.004 + i * step
        finish(cyl("fin", fin_r, x, x + fin_t, "X", y, z, segs=24), T, M[fin_mat], bevel=0.0003)


def conduit(M, pts, r=0.0026, ribs=6):
    """visible energy conduit: glowing core, steel ferrules at the ends, a ribbed cage along it"""
    finish(tube("conduit", pts, r, segs=10), G, M["plasma"], bevel=0.0)
    P = [Vector(p) for p in pts]
    for a, b in ((P[0], P[1]), (P[-1], P[-2])):
        d = (b - a).normalized()
        c = a + d * 0.004
        fr = tube("ferrule", [tuple(a - d * 0.001), tuple(c)], r * 1.9, segs=14, per=1)
        finish(fr, T, M["steel"], bevel=0.0)
    total = sum((P[i + 1] - P[i]).length for i in range(len(P) - 1))
    for k in range(1, ribs + 1):
        t = total * k / (ribs + 1)
        acc = 0.0
        for i in range(len(P) - 1):
            seg = (P[i + 1] - P[i]).length
            if acc + seg >= t:
                q = P[i] + (P[i + 1] - P[i]) * ((t - acc) / seg)
                d = (P[i + 1] - P[i]).normalized()
                finish(tube("rib", [tuple(q - d * 0.0008), tuple(q + d * 0.0008)], r * 1.55, segs=12, per=1), T, M["titanium"], bevel=0.0)
                break
            acc += seg


def ring_x(name, x, z, R, r, y=0.0, nu=40, nv=10):
    """torus around the X axis (a ring the bore passes through)"""
    return ellipse_ring(name, (x, y, z), R, R, r, plane="YZ", nu=nu, nv=nv)


def lever(M, x, y, z, length=0.016, ang=-20):
    """small steel control lever on a flank (selector / release)"""
    s = 1 if y > 0 else -1
    lv = ext_xz("lever", rounded([(x - 0.003, z + 0.002), (x + length, z + 0.0015), (x + length, z - 0.0015), (x - 0.003, z - 0.002)], 0.0012),
                *sorted((y, y + s * 0.0022)))
    rotate(lv, ang, "Y", (x, y, z))
    finish(lv, T, M["steel"], bevel=0.0004)
    finish(cyl("lever_pivot", 0.0030, y, y + s * 0.0028, "Y", x, z, segs=16), T, M["titanium"], bevel=0.0003)


def fire_group(M, dx=0.0, dz=0.0, guard_front=0.030, lever_side=True):
    """trigger guard + steel trigger + stippled polymer grip with ceramic side panels, neon and a selector lever.
    Laid out with the grip's top-front corner at (-0.062 + dx, dz); the guard runs forward to guard_front + dx."""
    def P(pts):
        return [(x + dx, z + dz) for x, z in pts]
    gf = guard_front
    guard = ext_xz("trigger_guard", rounded(P([(-0.074, 0.000), (gf, 0.000), (gf, -0.008), (gf - 0.018, -0.038), (-0.062, -0.038), (-0.074, -0.024)]),
                                            [0.002, 0.002, 0.006, 0.008, 0.008, 0.006]), -0.0045, 0.0045)
    cut(guard, [ext_xz("guard_hole", rounded(P([(-0.060, -0.004), (gf - 0.012, -0.004), (gf - 0.026, -0.030), (-0.054, -0.030)]), 0.005), -0.02, 0.02)])
    finish(guard, D, M["inner"], bevel=0.0014, segs=3)
    trig = ext_xz("trigger", rounded(P([(-0.016, 0.000), (-0.010, 0.000), (-0.012, -0.012), (-0.018, -0.024), (-0.023, -0.022), (-0.019, -0.011)]), 0.0015), -0.0024, 0.0024)
    finish(trig, T, M["steel"], bevel=0.0006)
    grip = ext_xz("grip", rounded(P([(-0.062, 0.000), (-0.106, 0.000), (-0.132, -0.092), (-0.124, -0.102), (-0.096, -0.102), (-0.082, -0.060), (-0.064, -0.020)]),
                                  [0.004, 0.006, 0.010, 0.006, 0.010, 0.012, 0.006]), -0.0130, 0.0130)
    if high():
        cut(grip, fine([ellipsoid("stipple", (-0.100 + dx + 0.006 * ((k * 7) % 5) - 0.006 * (k // 5), s * 0.0132, dz - 0.030 - 0.0110 * (k // 5)), (0.0011, 0.0011, 0.0011), u=8, v=4)
                        for k in range(30) for s in (1, -1)]))
    finish(grip, D, M["polymer"], bevel=0.0040, segs=4)
    for s in (1, -1):
        sp = ext_xz("grip_panel", rounded(P([(-0.080, -0.012), (-0.100, -0.012), (-0.120, -0.082), (-0.106, -0.090), (-0.090, -0.050)]), 0.004), *sorted((s * 0.0128, s * 0.0152)))
        finish(sp, B, M["ceramic"], bevel=0.0009, segs=2)
        finish(ext_xz("grip_neon", band(P([(-0.076, -0.016), (-0.086, -0.052), (-0.098, -0.086)]), 0.0026), *sorted((s * 0.0150, s * 0.0158))), G, M["glow"], bevel=0.0)
        if lever_side:
            lever(M, -0.068 + dx, s * 0.0160, 0.012 + dz, length=0.014, ang=-18)
