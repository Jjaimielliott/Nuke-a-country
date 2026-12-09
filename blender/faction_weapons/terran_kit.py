"""Terran Directorate parts kit: shared materials and components so the whole human
arsenal reads as one family - grey cerakote armour bolted over machined receivers,
steel hardware, black polymer furniture, orange hazard accents, amber optics.
Every function builds at its given position (muzzle +X, top +Z, left +Y, metres).
"""
from wlib import *

B, T, D, G = "Body", "Trim", "Dark", "Glow"


def materials():
    return {
        "cerakote": surface("TD_Cerakote", srgb(80, 86, 92), 0.52, 0.0, wear=srgb(168, 170, 172), wear_amt=0.85, grime=0.55, noise=0.05),
        "armour": surface("TD_Armour", srgb(66, 71, 76), 0.6, 0.0, wear=srgb(160, 162, 164), wear_amt=0.7, grime=0.5, noise=0.05, flecks=0.03, edge_dist=0.0012),
        "accent": surface("TD_Accent", srgb(196, 118, 38), 0.5, 0.0, wear=srgb(150, 150, 152), wear_amt=0.5, grime=0.35, edge_dist=0.0008),
        "blade": surface("TD_Blade", srgb(70, 73, 76), 0.55, 0.0, wear=srgb(196, 197, 199), wear_amt=0.9, wear_metal=1.0, grime=0.45, noise=0.07, flecks=0.05, edge_dist=0.0025),
        "steel": surface("TD_Steel", srgb(46, 48, 50), 0.36, 1.0, wear=srgb(170, 170, 172), wear_amt=0.55, grime=0.5, noise=0.08),
        "bright": surface("TD_BrightSteel", srgb(150, 152, 155), 0.22, 1.0, grime=0.3, noise=0.05),
        "polymer": surface("TD_Polymer", srgb(40, 43, 46), 0.72, 0.0, wear=srgb(74, 77, 80), wear_amt=0.45, wear_metal=0.0, grime=0.4, flecks=0.05),
        "rubber": surface("TD_Rubber", srgb(26, 26, 28), 0.88, 0.0, grime=0.3, flecks=0.04),
        "brass": surface("TD_Brass", srgb(196, 148, 72), 0.3, 1.0, grime=0.4, noise=0.08),
        "shell": surface("TD_ShellHull", srgb(150, 44, 32), 0.45, 0.0, grime=0.4, noise=0.06),
        "olive": surface("TD_Warhead", srgb(78, 84, 58), 0.55, 0.0, wear=srgb(150, 150, 150), wear_amt=0.7, grime=0.5),
        "glass": surface("TD_Glass", srgb(18, 34, 40), 0.04, 0.4, grime=0.0, noise=0.0),
        "glow": surface("TD_Glow", srgb(255, 160, 60), 0.4, 0.0, grime=0.0, noise=0.0, emit=srgb(255, 150, 50), emit_strength=12.0),
    }


# ------------------------------------------------------------------ rails, hardware, markings
def rail(M, x0, x1, z, group=B, mat="cerakote"):
    """Picatinny rail with its base at height z, from x0 to x1"""
    sec = [(-0.0106, z - 0.001), (0.0106, z - 0.001), (0.0106, z + 0.003), (0.0080, z + 0.0055), (0.0106, z + 0.008),
           (0.0106, z + 0.0095), (-0.0106, z + 0.0095), (-0.0106, z + 0.008), (-0.0080, z + 0.0055), (-0.0106, z + 0.003)]
    r = ext_yz("rail", sec, x0, x1)
    n = int((x1 - x0 - 0.008) / 0.010)
    cut(r, array(lambda i: box("slot", (x0 + 0.009, 0, z + 0.0095), (0.0053, 0.03, 0.0060)), n, (0.010, 0, 0)))
    return finish(r, group, M[mat], bevel=0.0005, angle=40)


def screws(M, pts, side, r=0.003):
    """hex screws on the left (+1) / right (-1) face at y = |y|"""
    for x, y, z in pts:
        hex_screw("screw", (x, side * abs(y), z), "Y", side, T, M["steel"], r=r)


def armour_plate(M, outline, y, thick=0.003, corners=None, mat="armour", both=True, bevel=0.0012, panel_line=True):
    """a bolted armour plate (side outline x,z) standing proud of the face at |y|; screws in its corners"""
    for side in ((-1, 1) if both else (1,)):
        y0, y1 = side * (y - 0.0006), side * (y + thick)
        p = ext_xz("plate", rounded(outline, 0.004), min(y0, y1), max(y0, y1))
        if panel_line and high():
            xs = [q[0] for q in outline]; zs = [q[1] for q in outline]
            cx, cz = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2
            w, h = max(xs) - min(xs), max(zs) - min(zs)
            cut(p, [rbox("pline", (cx, side * (y + thick), cz), (w * 0.6, 0.0016, 0.0013), 0.0006)])
        finish(p, B, M[mat], bevel=bevel)
        for cx, cz in (corners or []):
            hex_screw("plate_screw", (cx, side * (y + thick), cz), "Y", side, T, M["steel"], r=0.0026)


def stripe(M, x, z, y, w=0.012, h=0.045, both=True):
    """orange hazard marking (a thin inset decal plate)"""
    for side in ((-1, 1) if both else (1,)):
        s = rbox("stripe", (x, side * (y - 0.0002), z), (w, 0.0016, h), 0.002)
        finish(s, B, M["accent"], bevel=0.0003)


def chevrons(M, x, z, y, n=3, size=0.010, both=True):
    """row of orange chevrons (Terran unit markings)"""
    for side in ((-1, 1) if both else (1,)):
        for i in range(n):
            cx = x + i * size * 1.2
            pts = [(cx, z), (cx + size * 0.5, z + size * 0.5), (cx + size * 0.8, z + size * 0.5), (cx + size * 0.3, z),
                   (cx + size * 0.8, z - size * 0.5), (cx + size * 0.5, z - size * 0.5)]
            c = ext_xz("chev", pts, side * (y - 0.0002) - 0.0008, side * (y - 0.0002) + 0.0008)
            finish(c, B, M["accent"], bevel=0.0)


def qd_socket(M, x, z, y, side=1):
    q = cyl("qd", 0.0068, side * y, side * (y + 0.0045), "Y", x, z, segs=24)
    cut(q, [cyl("qd_hole", 0.0036, side * (y - 0.003), side * (y + 0.01), "Y", x, z, segs=16)])
    return finish(q, T, M["steel"], bevel=0.0005)


# ------------------------------------------------------------------ grip, trigger, magazines
GRIP = [(-0.050, -0.012), (-0.012, -0.012), (-0.014, -0.030), (-0.022, -0.040), (-0.020, -0.052), (-0.029, -0.064),
        (-0.027, -0.076), (-0.036, -0.090), (-0.036, -0.104), (-0.045, -0.118), (-0.052, -0.128), (-0.084, -0.126),
        (-0.091, -0.119), (-0.083, -0.090), (-0.073, -0.052), (-0.068, -0.030), (-0.066, -0.016)]
GRIP_R = [0.002, 0.004, 0.006, 0.006, 0.006, 0.006, 0.006, 0.006, 0.006, 0.006, 0.006, 0.006, 0.008, 0.006, 0.006, 0.006, 0.004]


def pistol_grip(M, x, z, width=0.033, plug=True, s=1.0):
    """pistol grip whose top-front corner is at (x, z) (canonical -0.012, -0.012)"""
    pts = [(x + (px + 0.012) * s, z + (pz + 0.012) * s) for px, pz in GRIP]
    g = ext_xz("grip", rounded(pts, GRIP_R), -width / 2, width / 2)
    cuts = []
    for side in (-1, 1):
        for i in range(8):
            t = i / 7
            cuts.append(box("gr", (x + (-0.038 - 0.022 * t) * s, side * (width / 2 + 0.0003), z + (-0.032 - 0.066 * t) * s),
                            (0.030 * s, 0.0026, 0.0017), rot=[("Y", -16)]))
    cut(g, fine(cuts))
    finish(g, D, M["polymer"], bevel=0.0038, segs=4 if high() else 2, angle=35)
    if plug:
        p = rbox("grip_plug", (x - 0.056 * s, 0, z - 0.1165 * s), (0.030 * s, width * 0.8, 0.005), 0.002, axis="Z")
        finish(p, B, M["accent"], bevel=0.0006)


def trigger_group(M, x, z, width=0.011):
    """trigger guard + blade; (x, z) = where the guard meets the receiver at its front-top (canonical 0.036, -0.014)"""
    dx, dz = x - 0.036, z + 0.014
    guard = ext_xz("guard", rounded([(-0.046 + dx, -0.014 + dz), (0.036 + dx, -0.014 + dz), (0.036 + dx, -0.048 + dz), (-0.046 + dx, -0.048 + dz)],
                                    [0.0, 0.0, 0.010, 0.014]), -width / 2, width / 2)
    cut(guard, [ext_xz("guard_in", rounded([(-0.038 + dx, -0.010 + dz), (0.028 + dx, -0.010 + dz), (0.028 + dx, -0.041 + dz), (-0.038 + dx, -0.041 + dz)],
                                           [0.0, 0.0, 0.007, 0.010]), -0.02, 0.02)])
    finish(guard, B, M["cerakote"], bevel=0.0009)
    trig = ext_xz("trigger", rounded([(px + dx, pz + dz) for px, pz in [(-0.016, -0.014), (-0.008, -0.014), (-0.006, -0.024), (-0.009, -0.034),
                                                                          (-0.015, -0.038), (-0.018, -0.035), (-0.014, -0.027)]], 0.0018), -0.0032, 0.0032)
    finish(trig, T, M["steel"], bevel=0.0005)


def box_mag(M, x_rear, z_top, depth=0.071, length=0.195, curve=0.027, width=0.029, witness=4, base=True, mat="polymer", rounds_visible=False):
    """box magazine: rear edge starts at (x_rear, z_top), curving forward by `curve` over `length`"""
    ts = (0.0, 0.29, 0.54, 0.77, 1.0)
    rear = [(x_rear + curve * t * t, z_top - length * t) for t in ts]
    front = [(x + depth, z) for x, z in rear]
    out = [rear[0]] + front + list(reversed(rear[1:]))
    m = ext_xz("mag", rounded(out, [0.0, 0.0, 0.0, 0.0, 0.0, 0.004, 0.004, 0.0, 0.0, 0.0]), -width / 2, width / 2)
    cuts = []
    holes = []
    for i in range(witness):
        t = 0.30 + 0.45 * i / max(witness - 1, 1)
        hx, hz = x_rear + curve * t * t + 0.010, z_top - length * t
        holes.append((hx, hz))
        cuts.append(cyl("witness", 0.0029, width / 2 - 0.005, width / 2 + 0.01, "Y", hx, hz, segs=20))
    for side in (-1, 1):
        cuts.append(rbox("mag_spine", (x_rear + depth / 2 + 0.004, side * width / 2, z_top - length * 0.18), (depth * 0.7, 0.0024, length * 0.16), 0.004))
        for i in range(5):
            t = 0.62 + i * 0.065
            cuts += fine(rbox("mag_rib", (x_rear + curve * t * t + depth / 2 + 0.004, side * width / 2, z_top - length * t),
                              (depth * 0.62, 0.0022, 0.0028), 0.0013))
    cut(m, cuts)
    finish(m, D, M[mat], bevel=0.0012)
    for hx, hz in holes:
        b = cyl("round", 0.0027, width / 2 - 0.0055, width / 2 - 0.0044, "Y", hx, hz, segs=16)
        finish(b, T, M["brass"], bevel=0.0)
    if base:
        bx, bz = x_rear + curve + depth / 2, z_top - length - 0.0045
        bp = rbox("mag_base", (bx, 0, bz), (depth + 0.009, width + 0.004, 0.011), [0.003, 0.003, 0.002, 0.002], axis="Y")
        cut(bp, fine([box("base_grip", (bx + depth / 2 + 0.004, 0, bz), (0.004, 0.06, 0.004))]))
        finish(bp, B, M["accent"], bevel=0.0010)
    if rounds_visible:
        for k in range(2):
            rnd = cyl("top_round", 0.0045, x_rear + 0.006, x_rear + depth - 0.012, "X", (k - 0.5) * 0.009, z_top + 0.003 - k * 0.002, segs=20)
            finish(rnd, T, M["brass"], bevel=0.0004)


# ------------------------------------------------------------------ barrel end
def barrel(M, x0, x1, r, z, flutes=None, mat="steel"):
    b = cyl("barrel", r, x0, x1, "X", 0, z, segs=36)
    if flutes:
        fx0, fx1 = flutes
        fl = []
        for k in range(6):
            a = math.radians(k * 60 + 30)
            fl.append(rbox("flute", ((fx0 + fx1) / 2, (r + 0.002) * math.cos(a), z + (r + 0.002) * math.sin(a)), (fx1 - fx0, 0.0055, 0.0055), 0.0027, axis="X"))
        cut(b, fine(fl))
    return finish(b, T, M[mat], bevel=0.0005)


def brake(M, x0, length, r, z, ports=3, comp=True):
    x1 = x0 + length
    b = lathe("brake", [(x0, r * 0.77), (x0 + 0.004, r), (x1 - 0.006, r), (x1, r * 0.86), (x1, r * 0.38)], "X", 0, z, segs=40)
    pitch = (length - 0.03) / max(ports, 1)
    cuts = array(lambda i: rbox("port", (x0 + 0.018, 0, z), (pitch * 0.55, r * 3, r * 1.2), 0.003), ports, (pitch, 0, 0))
    if comp:
        cuts += [cyl("comp", r * 0.16, z, z + r * 2, "Z", x1 - 0.015 + k * 0.007, 0, segs=16) for k in range(2)]
    cuts.append(cyl("muzzle_bore", r * 0.37, x0 - 0.01, x1 + 0.01, "X", 0, z, segs=24))
    cuts += fine([box("tooth", (x1, 0, z), (0.006, r * 2.4, r * 0.24), rot=[("X", a)]) for a in (0, 45, 90, 135)])
    cuts += [box("flat", (x0 + 0.008, s * (r + 0.0019), z), (0.006, 0.006, r * 2.4)) for s in (-1, 1)]
    cut(b, cuts)
    return finish(b, T, M["steel"], bevel=0.0006)


def gas_block(M, x, z, r):
    g = rbox("gasblock", (x, 0, z + 0.004), (0.022, r * 2.26, r * 2.9), 0.005, axis="X")
    cut(g, [box("gas_groove", (x, 0, z + 0.004 + r * 1.45), (0.024, 0.006, 0.003))])
    finish(g, T, M["steel"], bevel=0.0008)
    for dx in (-0.006, 0.006):
        hex_screw("gasscrew", (x + dx, -r * 1.13, z + 0.004), "Y", -1, T, M["steel"], r=0.0026)


# ------------------------------------------------------------------ optics
def holo(M, x, zb):
    """holographic sight; x = rear of the electronics box, zb = rail top"""
    dz = zb - 0.1075
    dx = x - 0.034
    mount = rbox("hs_mount", (0.090 + dx, 0, 0.1118 + dz), (0.100, 0.032, 0.0090), 0.002, axis="Y")
    finish(mount, B, M["cerakote"], bevel=0.0006)
    knob = cyl("hs_knob", 0.0062, -0.016, -0.025, "Y", 0.090 + dx, 0.111 + dz, segs=24)
    cut(knob, fine([box("knob_k", (0.090 + dx, -0.025, 0.111 + dz), (0.0016, 0.004, 0.016), rot=[("Y", a)]) for a in range(0, 180, 30)]))
    finish(knob, T, M["steel"], bevel=0.0004)
    hood = ext_yz("hs_hood", rounded([(-0.022, 0.116 + dz), (0.022, 0.116 + dz), (0.022, 0.150 + dz), (0.010, 0.161 + dz), (-0.010, 0.161 + dz), (-0.022, 0.150 + dz)],
                                    [0.002, 0.002, 0.004, 0.006, 0.006, 0.004]), 0.085 + dx, 0.141 + dx)
    cut(hood, [ext_yz("hs_window", rounded([(-0.0165, 0.1215 + dz), (0.0165, 0.1215 + dz), (0.0165, 0.1475 + dz), (0.0075, 0.1555 + dz), (-0.0075, 0.1555 + dz),
                                            (-0.0165, 0.1475 + dz)], 0.004), 0.080 + dx, 0.150 + dx)])
    finish(hood, B, M["cerakote"], bevel=0.0008)
    body = rbox("hs_body", (0.060 + dx, 0, 0.1285 + dz), (0.052, 0.038, 0.024), 0.0045, axis="X")
    cut(body, [cyl("hs_btn_hole", 0.0040, 0.030 + dx, 0.036 + dx, "X", y, 0.1285 + dz, segs=16) for y in (-0.009, 0.009)])
    finish(body, B, M["cerakote"], bevel=0.0008)
    for y in (-0.009, 0.009):
        finish(cyl("hs_btn", 0.0034, 0.0315 + dx, 0.036 + dx, "X", y, 0.1285 + dz, segs=16), D, M["rubber"], bevel=0.0004)
    batt = cyl("hs_batt", 0.0092, 0.0185, 0.0245, "Y", 0.060 + dx, 0.1265 + dz, segs=28)
    cut(batt, fine([box("batt_k", (0.060 + dx, 0.0245, 0.1265 + dz), (0.0016, 0.004, 0.02), rot=[("Y", a + 7)]) for a in range(0, 180, 22)]))
    finish(batt, T, M["steel"], bevel=0.0004)
    finish(box("hs_glass", (0.1125 + dx, 0, 0.1385 + dz), (0.0016, 0.034, 0.035)), D, M["glass"], bevel=0.0)
    ret = cyl("reticle", 0.0058, 0.1108 + dx, 0.1112 + dx, "X", 0, 0.1385 + dz, segs=32)
    cut(ret, [cyl("ret_in", 0.0050, 0.1100 + dx, 0.1120 + dx, "X", 0, 0.1385 + dz, segs=32)])
    finish(ret, G, M["glow"], bevel=0.0)
    finish(cyl("ret_dot", 0.0009, 0.1108 + dx, 0.1112 + dx, "X", 0, 0.1385 + dz, segs=12), G, M["glow"], bevel=0.0)


def reflex(M, x, zb):
    """compact open reflex sight; x = rear, zb = rail top"""
    base = rbox("rx_base", (x + 0.022, 0, zb + 0.005), (0.044, 0.026, 0.010), 0.002, axis="Y")
    finish(base, B, M["cerakote"], bevel=0.0006)
    frame = ext_yz("rx_frame", rounded([(-0.0135, zb + 0.008), (0.0135, zb + 0.008), (0.0135, zb + 0.030), (0.007, zb + 0.036), (-0.007, zb + 0.036), (-0.0135, zb + 0.030)],
                                       [0.001, 0.001, 0.003, 0.004, 0.004, 0.003]), x + 0.026, x + 0.036)
    cut(frame, [ext_yz("rx_win", rounded([(-0.0105, zb + 0.011), (0.0105, zb + 0.011), (0.0105, zb + 0.028), (0.005, zb + 0.033), (-0.005, zb + 0.033), (-0.0105, zb + 0.028)], 0.003),
                       x + 0.02, x + 0.04)])
    finish(frame, B, M["cerakote"], bevel=0.0006)
    glass = box("rx_glass", (x + 0.031, 0, zb + 0.0215), (0.0012, 0.021, 0.021), rot=[("Y", 8)])
    finish(glass, D, M["glass"], bevel=0.0)
    finish(cyl("rx_dot", 0.0012, x + 0.0298, x + 0.0302, "X", 0, zb + 0.0215, segs=12), G, M["glow"], bevel=0.0)
    emitter = rbox("rx_emitter", (x + 0.008, 0, zb + 0.013), (0.012, 0.012, 0.008), 0.002, axis="X")
    finish(emitter, B, M["cerakote"], bevel=0.0005)


def scope(M, x0, x1, z, r=0.0165, obj_r=0.027, eye_r=0.022, rail_z=None):
    """variable-power rifle scope from x0 (eyepiece) to x1 (objective) on two rings"""
    L = x1 - x0
    prof = [(x0, eye_r * 0.82), (x0 + 0.004, eye_r), (x0 + 0.050, eye_r), (x0 + 0.066, r * 1.25), (x0 + 0.072, r),
            (x1 - 0.095, r), (x1 - 0.060, obj_r * 0.92), (x1 - 0.006, obj_r), (x1, obj_r * 0.9)]
    tube = lathe("scope_tube", prof, "X", 0, z, segs=48)
    cut(tube, [cyl("eye_lens_pocket", eye_r * 0.78, x0 - 0.01, x0 + 0.006, "X", 0, z, segs=32),
               cyl("obj_lens_pocket", obj_r * 0.82, x1 - 0.008, x1 + 0.01, "X", 0, z, segs=32)] +
        fine([box("eye_knurl", (x0 + 0.030, 0, z), (0.0016, eye_r * 2.4, eye_r * 2.4), rot=[("X", a)]) for a in range(0, 90, 15)]))
    finish(tube, B, M["cerakote"], bevel=0.0006)
    for xl, rl in ((x0 + 0.002, eye_r * 0.78), (x1 - 0.004, obj_r * 0.82)):
        finish(cyl("lens", rl, xl, xl + 0.0015, "X", 0, z, segs=32), D, M["glass"], bevel=0.0)
    mid = x0 + L * 0.48
    saddle = rbox("saddle", (mid, 0, z), (0.040, r * 2.6, r * 2.6), 0.006, axis="X")
    finish(saddle, B, M["cerakote"], bevel=0.0008)
    for axis, sgn in (("Z", 1), ("Y", -1)):
        if axis == "Z":
            t = cyl("turret", 0.0105, z + r * 1.25, z + r * 1.25 + 0.016, "Z", mid, 0, segs=32)
        else:
            t = cyl("turret", 0.0105, -(r * 1.25), -(r * 1.25 + 0.016), "Y", mid, z, segs=32)
        cut(t, fine([box("t_knurl", (mid, 0, z + r * 1.25 + 0.012) if axis == "Z" else (mid, -(r * 1.25 + 0.012), z),
                         (0.0014, 0.03, 0.006) if axis == "Z" else (0.0014, 0.006, 0.03), rot=[(axis, a)]) for a in range(0, 180, 15)]))
        finish(t, T, M["steel"], bevel=0.0006)
    finish(cyl("parallax", 0.009, r * 1.25, r * 1.25 + 0.012, "Y", mid, z, segs=28), T, M["steel"], bevel=0.0005)
    finish(cyl("turret_cap", 0.0042, z + r * 1.25 + 0.016, z + r * 1.25 + 0.019, "Z", mid, 0, segs=20), B, M["accent"], bevel=0.0004)
    # rings down to the rail
    rz = rail_z if rail_z is not None else z - r - 0.012
    for xr in (x0 + 0.085, x1 - 0.115):
        ring = cyl("ring", r + 0.0045, xr - 0.008, xr + 0.008, "X", 0, z, segs=40)
        foot = rbox("ring_foot", (xr, 0, (rz + z - r) / 2), (0.016, 0.022, (z - r) - rz + 0.004), 0.002, axis="Y")
        unite(ring, [foot])
        cut(ring, [cyl("ring_bore", r + 0.0002, xr - 0.02, xr + 0.02, "X", 0, z, segs=40), box("ring_split", (xr, 0, z), (0.02, r * 3, 0.0015))])
        finish(ring, B, M["cerakote"], bevel=0.0006)
        for s in (-1, 1):
            hex_screw("ring_screw", (xr, s * (r + 0.0045), z + 0.0055), "Y", s, T, M["steel"], r=0.0022)


# ------------------------------------------------------------------ stocks
def stock_adjustable(M, x_front, z_tube):
    """collapsible stock on a buffer tube; x_front = where the tube meets the receiver"""
    dx, dz = x_front + 0.150, z_tube - 0.062
    tube = cyl("tube", 0.0155, -0.345 + dx, -0.150 + dx, "X", 0, z_tube, segs=36)
    cut(tube, fine(array(lambda i: box("notch", (-0.222 + dx, 0, 0.0465 + dz), (0.0055, 0.012, 0.004)), 6, (-0.017, 0, 0))))
    finish(tube, B, M["cerakote"], bevel=0.0006)
    nut = cyl("castle_nut", 0.0195, -0.166 + dx, -0.157 + dx, "X", 0, z_tube, segs=36)
    cut(nut, [box("nut_notch", (-0.1615 + dx, 0, z_tube), (0.012, 0.006, 0.05), rot=[("X", a)]) for a in (0, 60, 120)])
    finish(nut, T, M["steel"], bevel=0.0005)
    sk = rounded([(px + dx, pz + dz) for px, pz in [(-0.235, 0.044), (-0.236, 0.086), (-0.392, 0.094), (-0.412, 0.092), (-0.414, -0.060), (-0.398, -0.068),
                                                     (-0.372, -0.066), (-0.262, 0.032)]], [0.004, 0.008, 0.012, 0.004, 0.004, 0.010, 0.010, 0.010])
    st = ext_xz("stock", sk, -0.021, 0.021)
    cuts = [cyl("tube_channel", 0.0160, -0.240 + dx, -0.360 + dx, "X", 0, z_tube, segs=36),
            ext_xz("win_a", rounded([(-0.376 + dx, 0.036 + dz), (-0.332 + dx, 0.036 + dz), (-0.376 + dx, -0.040 + dz)], 0.006), -0.03, 0.03),
            ext_xz("win_b", rounded([(-0.318 + dx, 0.036 + dz), (-0.284 + dx, 0.036 + dz), (-0.318 + dx, -0.002 + dz)], 0.005), -0.03, 0.03)]
    for s in (-1, 1):
        cuts.append(rbox("st_relief", (-0.30 + dx, s * 0.021, 0.064 + dz), (0.10, 0.003, 0.020), 0.006))
    cut(st, cuts)
    finish(st, D, M["polymer"], bevel=0.0026)
    finish(rbox("cheek", (-0.335 + dx, 0, 0.0955 + dz), (0.11, 0.034, 0.008), 0.003, axis="X"), D, M["rubber"], bevel=0.0012)
    buttpad(M, -0.4135 + dx, 0.0955 + dz, -0.0705 + dz)
    lev = rbox("stock_lever", (-0.252 + dx, 0, 0.034 + dz), (0.030, 0.010, 0.006), 0.0025)
    rotate(lev, -18, "Y", (-0.252 + dx, 0, 0.034 + dz))
    finish(lev, T, M["steel"], bevel=0.0005)
    qd_socket(M, -0.392 + dx, 0.074 + dz, 0.020)
    stripe(M, -0.392 + dx, 0.010 + dz, 0.0209, h=0.050)


def buttpad(M, x, ztop, zbot, width=0.045):
    pad = ext_xz("buttpad", rounded([(x, ztop), (x - 0.014, ztop - 0.001), (x - 0.016, zbot + 0.004), (x, zbot)], 0.004), -width / 2, width / 2)
    n = int((ztop - zbot - 0.01) / 0.0115)
    cut(pad, fine(array(lambda i: box("pad_rib", (x - 0.0165, 0, ztop - 0.0155), (0.005, width + 0.02, 0.0024)), n, (0, 0, -0.0115))))
    finish(pad, D, M["rubber"], bevel=0.0012)
