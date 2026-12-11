"""Veydran Covenant - Plasma Rifle, v2 (quality rebuild; v1 stays in vy_plasma_rifle.py).

Gun first, alien second. A machined gunmetal frame (upper + lower receiver, magwell, handguard core)
carries every part a rifle needs - accelerator barrel, muzzle emitter, rail + holo sight, pistol grip,
trigger group, plasma-cell magazine, skeletal stock, charging lever. Veydran identity is layered on
top: individually bolted violet armour plates, a swept carapace crest and cheek, an upper fang over
the emitter, an underslung fin, a cyan plasma chamber seen through side windows, glowing accelerator
coils behind slanted cooling vents. Muzzle +X, top +Z, left +Y, metres.

Reload (vent + cell): vent covers pop out (steam), the spent plasma cell drops, a fresh cell seats,
the charging lever is pulled.
"""
from veydran_kit import *
import veydran_kit

GAME_ID = "VeydranPlasmaRifle"
ID = "VYPlasmaRifleV2"
BORE_Z = 0.052
CH_Z = 0.062                    # plasma chamber axis
VENT_X = [0.215 + i * 0.048 for i in range(5)]
MUZZLE_X = 0.612
DETAILS = [((0.00, 0, 0.04), (0.5, -1.0, 0.45), 0.62), ((0.53, 0, 0.055), (0.9, -0.8, 0.35), 0.42)]


def materials():
    M = veydran_kit.materials()
    M.update({
        "armour": surface("VY_Armour", srgb(108, 54, 192), 0.30, 0.85, wear=srgb(206, 188, 244), wear_amt=0.6, grime=0.45, noise=0.05, edge_dist=0.0016),
        "crest": surface("VY_Crest", srgb(66, 34, 120), 0.34, 0.8, wear=srgb(170, 140, 230), wear_amt=0.55, grime=0.5, noise=0.08, flecks=0.04, edge_dist=0.0018),
        "frame": surface("VY_Frame", srgb(36, 34, 46), 0.42, 1.0, wear=srgb(146, 142, 164), wear_amt=0.7, grime=0.55, noise=0.06, edge_dist=0.0013),
        "steel": surface("VY_Steel", srgb(70, 66, 84), 0.28, 1.0, wear=srgb(190, 186, 206), wear_amt=0.5, grime=0.4, noise=0.05),
        "grip": surface("VY_GripPolymer", srgb(28, 24, 36), 0.74, 0.0, wear=srgb(80, 70, 100), wear_amt=0.35, wear_metal=0.0, grime=0.45, flecks=0.05),
        "rubber": surface("VY_Rubber", srgb(22, 20, 28), 0.88, 0.0, grime=0.3, flecks=0.04),
        "glass": surface("VY_Glass", srgb(16, 30, 44), 0.04, 0.4, grime=0.0, noise=0.0),
        "plasma": surface("VY_PlasmaDeep", srgb(40, 170, 255), 0.3, 0.0, grime=0.0, noise=0.0, emit=srgb(30, 160, 255), emit_strength=4.5),
    })
    return M


# ------------------------------------------------------------------ hardware
def rivet(M, x, y, z, side, r=0.0026):
    """Veydran rivet: domed chrome head with a three-lobe socket"""
    s = cyl("rivet", r, y - side * 0.0006, y + side * 0.0014, "Y", x, z, segs=20 if high() else 6, r2=r * 0.8, exact=not high())
    if high():
        cut(s, [ngon_cyl("rivet_lobe", r * 0.42, y + side * 0.0006, y + side * 0.003, 3, "Y", x, z, spin=90)])
    finish(s, T, M["chrome"], bevel=0.0003 if high() else 0.0, angle=40)


def plate(M, name, outline, y, thick, side, radius=0.005, mat="armour", cutters=(), rivets=(), line=None, bevel=0.0016):
    """a violet armour plate (side outline x,z) standing proud of the face at |y|; rivets; an optional panel line"""
    y0, y1 = side * (y - 0.0005), side * (y + thick)
    p = ext_xz(name, rounded(outline, radius), min(y0, y1), max(y0, y1))
    cs = [c(side) for c in cutters]
    if line:
        (lx0, lz0), (lx1, lz1) = line
        cs += fine([box("pline", ((lx0 + lx1) / 2, side * (y + thick), (lz0 + lz1) / 2), (math.hypot(lx1 - lx0, lz1 - lz0), 0.0018, 0.0012),
                        rot=[("Y", -math.degrees(math.atan2(lz1 - lz0, lx1 - lx0)))])])
    if cs:
        cut(p, cs)
    finish(p, B, M[mat], bevel=bevel, angle=30)
    for rx, rz in rivets:
        rivet(M, rx, side * (y + thick), rz, side)
    return p


def lres(nx, na, na_hi=None):
    """loft resolution: kit defaults (or na_hi) on the bake source, lighter on the game mesh"""
    return {"na": na_hi} if high() and na_hi else ({} if high() else {"nx": nx, "na": na})


def window_cutter(side, grow=0.0):
    return rbox("ch_window", (-0.030, side * 0.026, CH_Z), (0.150 + grow, 0.034, 0.022 + grow), 0.009 + grow / 2)


def vent_cutter(side, x, y, depth):
    c = rbox("vent_slot", (x, side * y, BORE_Z), (0.024, depth, 0.034), 0.006)
    rotate(c, 25, "Y", (x, 0, BORE_Z))
    return c


def build(M):
    # ================================================================ upper receiver (machined frame)
    up = ext_xz("upper", rounded([(-0.170, 0.030), (0.176, 0.030), (0.176, 0.094), (-0.105, 0.094), (-0.148, 0.102), (-0.170, 0.096)],
                                 [0.003, 0.002, 0.002, 0.008, 0.006, 0.004]), -0.026, 0.026)
    cuts = [box("chamf", (0.03, s * 0.026, 0.094), (0.40, 0.010, 0.010), rot=[("X", 45)]) for s in (-1, 1)]
    cuts += [window_cutter(s) for s in (-1, 1)]
    cuts += fine([rbox("flute", (0.110, s * 0.026, 0.084), (0.090, 0.004, 0.005), 0.002) for s in (-1, 1)])
    cuts.append(cyl("ch_bore", 0.0125, -0.115, 0.065, "X", 0, CH_Z, segs=36))
    cut(up, cuts)
    finish(up, D, M["frame"], bevel=0.0020)

    # plasma chamber: glowing core inside chrome cage rings, end caps
    finish(cyl("ch_core", 0.0088, -0.110, 0.060, "X", 0, CH_Z, segs=32), G, M["plasma"], bevel=0.0)
    for i in range(7):
        x = -0.098 + i * 0.024
        r = cyl("ch_ring", 0.0118, x - 0.0018, x + 0.0018, "X", 0, CH_Z, segs=24)
        if high():  # the game mesh keeps a solid ring (the core passes through it anyway)
            cut(r, [cyl("ch_ring_in", 0.0094, x - 0.01, x + 0.01, "X", 0, CH_Z, segs=24)])
        finish(r, T, M["chrome"], bevel=0.0003 if high() else 0.0)
    for x0, x1 in ((-0.114, -0.104), (0.054, 0.064)):
        cap = cyl("ch_cap", 0.0124, x0, x1, "X", 0, CH_Z, segs=32)
        cut(cap, fine([box("cap_slot", ((x0 + x1) / 2, 0, CH_Z), (0.02, 0.0016, 0.03), rot=[("X", a)]) for a in (0, 60, 120)]))
        finish(cap, T, M["steel"], bevel=0.0005)
    for s in (-1, 1):  # chrome window bezels
        fr = rbox("ch_bezel", (-0.030, s * 0.0300, CH_Z), (0.166, 0.004, 0.036), 0.012)
        cut(fr, [window_cutter(s, grow=0.004)])
        finish(fr, T, M["chrome"], bevel=0.0006)

    # ================================================================ lower receiver + magwell
    lo = ext_xz("lower", rounded([(-0.150, 0.032), (0.170, 0.032), (0.170, 0.012), (0.132, -0.004), (0.132, -0.014),
                                  (-0.096, -0.014), (-0.132, -0.002), (-0.150, 0.014)], [0.003, 0.003, 0.006, 0.006, 0.0, 0.004, 0.008, 0.004]), -0.023, 0.023)
    well = rbox("magwell", (0.087, 0, -0.030), (0.094, 0.050, 0.050), [0.008, 0.008, 0.002, 0.002], axis="Y")
    unite(lo, [well])
    cut(lo, [rbox("well_hole", (0.087, 0, -0.045), (0.072, 0.0325, 0.080), 0.004, axis="Z"),
             box("well_flare", (0.087, 0, -0.058), (0.110, 0.070, 0.008))] +
        fine([rbox("lo_relief", (-0.075, s * 0.023, 0.014), (0.080, 0.003, 0.012), 0.003) for s in (-1, 1)]))
    finish(lo, D, M["frame"], bevel=0.0020)
    lip = ext_xz("well_lip", rounded([(0.034, -0.052), (0.140, -0.052), (0.144, -0.060), (0.030, -0.060)], 0.002), -0.0285, 0.0285)
    cut(lip, [rbox("lip_hole", (0.087, 0, -0.056), (0.072, 0.0325, 0.03), 0.004, axis="Z")])
    finish(lip, T, M["steel"], bevel=0.0008)
    for x, z in ((-0.138, 0.020), (0.160, 0.020), (-0.020, 0.004)):
        pin("pin", x, z, 0.046, T, M["steel"])
    for s in (-1, 1):  # glowing seam between the receivers
        finish(rbox("seam_glow", (0.010, s * 0.0233, 0.0315), (0.300, 0.0016, 0.0022), 0.001), G, M["glow"], bevel=0.0)

    # selector: chrome disc + lever with a glowing index dot (both sides)
    for s in (-1, 1):
        disc = cyl("sel", 0.0082, s * 0.023, s * 0.0265, "Y", -0.056, 0.014, segs=28)
        lever = rbox("sel_lever", (-0.044, s * 0.0250, 0.019), (0.022, 0.003, 0.0055), 0.0025)
        rotate(lever, -25, "Y", (-0.056, 0, 0.014))
        unite(disc, [lever])
        cut(disc, fine([cyl("sel_dimple", 0.0022, s * 0.0255, s * 0.03, "Y", -0.056, 0.014, segs=12)]))
        finish(disc, T, M["chrome"], bevel=0.0005)
        finish(cyl("sel_dot", 0.0016, s * 0.0262, s * 0.0272, "Y", -0.056, 0.014, segs=12), G, M["glow"], bevel=0.0)
    mr = cyl("mag_release", 0.0055, -0.023, -0.0285, "Y", 0.030, -0.004, segs=24)
    cut(mr, fine(array(lambda i: box("mr_grip", (0.0265, -0.0285, -0.004), (0.0012, 0.002, 0.012)), 4, (0.0024, 0, 0))))
    finish(mr, T, M["steel"], bevel=0.0004)

    # ================================================================ violet armour: receiver, magwell, carapace crest
    up_plate = [(-0.160, 0.088), (0.040, 0.091), (0.120, 0.088), (0.168, 0.080), (0.168, 0.046), (0.120, 0.040), (0.040, 0.044),
                (-0.030, 0.036), (-0.150, 0.040)]
    for s in (-1, 1):
        plate(M, "rec_plate", up_plate, 0.0262, 0.0036, s, cutters=[lambda sd: window_cutter(sd, grow=0.004)],
              rivets=[(-0.148, 0.082), (0.158, 0.074), (0.158, 0.052), (-0.140, 0.046)], line=((0.070, 0.046), (0.100, 0.086)))
        plate(M, "well_plate", [(0.044, 0.026), (0.132, 0.026), (0.136, -0.006), (0.126, -0.050), (0.050, -0.050), (0.040, -0.012)],
              0.0245, 0.0030, s, rivets=[(0.122, 0.018), (0.056, -0.040)], line=((0.060, 0.016), (0.118, -0.040)))
    for s in (-1, 1):
        plate(M, "rec_plate2", [(0.072, 0.088), (0.166, 0.080), (0.166, 0.050), (0.112, 0.045), (0.082, 0.062)], 0.0298, 0.0030, s,
              radius=0.004, mat="crest", rivets=[(0.156, 0.058)])
        inl = ext_xz("rec_inlay", rounded(band([(-0.140, 0.047), (-0.030, 0.043), (0.040, 0.050), (0.100, 0.047)], 0.0022), 0.001),
                     min(s * 0.0296, s * 0.0306), max(s * 0.0296, s * 0.0306))
        finish(inl, G, M["glow"], bevel=0.0)
    crest = loft("crest", -0.168, -0.040, section([(-0.168, 0.100, 0.086, 0.020), (-0.130, 0.110, 0.088, 0.024), (-0.080, 0.104, 0.090, 0.020),
                                                   (-0.040, 0.096, 0.090, 0.010)], p=2.3, ridge=0.004), **lres(16, 16))
    cut(crest, fine([box("crest_groove", (-0.110 + i * 0.022, 0, 0.11), (0.0018, 0.06, 0.02), rot=[("Y", -20)]) for i in range(3)]))
    finish(crest, B, M["crest"], bevel=0.0012)

    # charging lever (left side, rear)
    with rig("Charge"):
        lv = ext_xz("charge", rounded([(-0.152, 0.068), (-0.112, 0.071), (-0.106, 0.080), (-0.150, 0.083), (-0.166, 0.077)], 0.003), 0.0296, 0.0340)
        finish(lv, T, M["steel"], bevel=0.0006)
        kb = cyl("charge_knob", 0.0060, 0.032, 0.046, "Y", -0.160, 0.076, segs=24)
        cut(kb, fine([box("knob_k", (-0.160, 0.046, 0.076), (0.0014, 0.004, 0.016), rot=[("Y", a)]) for a in range(0, 180, 30)]))
        finish(kb, T, M["steel"], bevel=0.0005)
        finish(cyl("knob_cap", 0.0042, 0.046, 0.0485, "Y", -0.160, 0.076, segs=24), B, M["armour"], bevel=0.0004)

    # ================================================================ rail + holo sight
    rail_sec = [(-0.0095, 0.093), (0.0095, 0.093), (0.0095, 0.0995), (0.0062, 0.1035), (-0.0062, 0.1035), (-0.0095, 0.0995)]
    rl = ext_yz("rail", rail_sec, -0.035, 0.400)
    slot = (lambda i: rbox("rail_slot", (-0.026, 0, 0.1035), (0.0075, 0.03, 0.0050), 0.0025)) if high() else         (lambda i: box("rail_slot", (-0.026, 0, 0.1035), (0.0075, 0.03, 0.0050)))
    cut(rl, array(slot, 27, (0.016, 0, 0)))
    finish(rl, D, M["frame"], bevel=0.0005, angle=40)

    sb = rbox("sight_base", (0.050, 0, 0.1075), (0.086, 0.030, 0.008), 0.002, axis="Y")
    finish(sb, D, M["frame"], bevel=0.0006)
    knob = cyl("sight_knob", 0.0060, -0.015, -0.024, "Y", 0.050, 0.107, segs=24)
    cut(knob, fine([box("sk_k", (0.050, -0.024, 0.107), (0.0014, 0.004, 0.016), rot=[("Y", a)]) for a in range(0, 180, 30)]))
    finish(knob, T, M["steel"], bevel=0.0004)
    hood_pts = rounded([(-0.021, 0.111), (0.021, 0.111), (0.022, 0.134), (0.012, 0.148), (0.0, 0.152), (-0.012, 0.148), (-0.022, 0.134)],
                       [0.002, 0.002, 0.006, 0.006, 0.004, 0.006, 0.006])
    hood = ext_yz("sight_hood", hood_pts, 0.060, 0.098)
    cut(hood, [ext_yz("sight_win", rounded([(-0.016, 0.116), (0.016, 0.116), (0.017, 0.132), (0.009, 0.143), (-0.009, 0.143), (-0.017, 0.132)], 0.004), 0.055, 0.105)])
    finish(hood, B, M["armour"], bevel=0.0008)
    body = loft("sight_body", 0.010, 0.064, section([(0.010, 0.128, 0.112, 0.012), (0.030, 0.134, 0.111, 0.017), (0.064, 0.136, 0.111, 0.019)], p=3.0, ridge=0.003), **lres(8, 14))
    cut(body, fine([rbox("sb_line", (0.036, s * 0.018, 0.124), (0.030, 0.003, 0.0016), 0.0006) for s in (-1, 1)]))
    finish(body, D, M["frame"], bevel=0.0008)
    finish(box("sight_glass", (0.095, 0, 0.130), (0.0016, 0.032, 0.030)), D, M["glass"], bevel=0.0)
    ret = cyl("reticle", 0.0058, 0.0935, 0.0940, "X", 0, 0.130, segs=32)
    cut(ret, [cyl("ret_in", 0.0050, 0.093, 0.095, "X", 0, 0.130, segs=32)])
    finish(ret, G, M["glow"], bevel=0.0)
    for a in (0, 120, 240):  # three-point Veydran reticle
        t = math.radians(a + 90)
        finish(cyl("ret_pt", 0.0011, 0.0935, 0.0940, "X", 0.0034 * math.cos(t), 0.130 + 0.0034 * math.sin(t), segs=10), G, M["glow"], bevel=0.0)

    # ================================================================ handguard core, accelerator barrel + coils
    hg = ext_yz("handguard", rounded([(-0.022, 0.014), (0.022, 0.014), (0.027, 0.024), (0.027, 0.084), (0.022, 0.094), (-0.022, 0.094),
                                      (-0.027, 0.084), (-0.027, 0.024)], 0.003), 0.170, 0.470)
    hgc = [cyl("hg_bore", 0.0178, 0.165, 0.480, "X", 0, BORE_Z, segs=28)]
    hgc += [vent_cutter(s, x, 0.027, 0.030) for s in (-1, 1) for x in VENT_X]
    hgc += fine(array(lambda i: rbox("hg_under", (0.200, 0, 0.014), (0.030, 0.0076, 0.03), 0.0035, axis="Z"), 4, (0.070, 0, 0)))
    hgc.append(box("hg_chamf", (0.468, 0, 0.014), (0.02, 0.08, 0.02), rot=[("Y", 45)]))
    cut(hg, hgc)
    finish(hg, D, M["frame"], bevel=0.0018)
    finish(cyl("barrel", 0.0105, 0.160, 0.505, "X", 0, BORE_Z, segs=28), T, M["chrome"], bevel=0.0)
    for i in range(11):
        x = 0.196 + i * 0.0245
        finish(cyl("coil", 0.0148, x - 0.0032, x + 0.0032, "X", 0, BORE_Z, segs=24), G, M["glow"], bevel=0.0)
        if i < 10:
            sp = cyl("coil_spacer", 0.0128, x + 0.0040, x + 0.0205, "X", 0, BORE_Z, segs=24)
            cut(sp, fine([box("sp_groove", (x + 0.0122, 0, BORE_Z), (0.0016, 0.04, 0.04))]))
            finish(sp, T, M["steel"], bevel=0.0004 if high() else 0.0)
    cap = cyl("hg_cap", 0.0230, 0.468, 0.477, "X", 0, BORE_Z, segs=40)
    cut(cap, [cyl("cap_hole", 0.0125, 0.46, 0.49, "X", 0, BORE_Z, segs=32)])
    finish(cap, T, M["chrome"], bevel=0.0006)

    # vent covers (moving): violet plates with the same slanted slots, rivets, chrome lip
    cover = [(0.182, 0.088), (0.300, 0.090), (0.430, 0.084), (0.462, 0.070), (0.460, 0.030), (0.420, 0.018), (0.300, 0.016), (0.188, 0.020), (0.178, 0.050)]
    for tag, s in (("VentL", 1), ("VentR", -1)):
        with rig(tag):
            plate(M, "vent_cover", cover, 0.0272, 0.0040, s, radius=0.007,
                  cutters=[lambda sd, x=x: vent_cutter(sd, x, 0.030, 0.012) for x in VENT_X],
                  rivets=[(0.192, 0.080), (0.192, 0.028), (0.446, 0.072), (0.446, 0.034)])
            finish(rbox("vent_lip", (0.320, s * 0.0318, 0.0905), (0.240, 0.0030, 0.0030), 0.0012), T, M["chrome"], bevel=0.0)
            rib = ext_xz("cover_rib", rounded(band([(0.196, 0.083), (0.320, 0.084), (0.436, 0.078)], 0.007), 0.003),
                         min(s * 0.0306, s * 0.0334), max(s * 0.0306, s * 0.0334))
            finish(rib, B, M["crest"], bevel=0.0010)
            gl = ext_xz("cover_inlay", rounded(band([(0.204, 0.025), (0.300, 0.0215), (0.416, 0.0245)], 0.0022), 0.001),
                        min(s * 0.0306, s * 0.0318), max(s * 0.0306, s * 0.0318))
            finish(gl, G, M["glow"], bevel=0.0)

    # ================================================================ fang, emitter, claws
    fang = loft("fang", 0.395, 0.640, section([(0.395, 0.101, 0.090, 0.015), (0.470, 0.099, 0.082, 0.014), (0.560, 0.090, 0.075, 0.009),
                                               (0.640, 0.077, 0.072, 0.0015)], p=2.2, ridge=0.003), **lres(20, 14))
    cut(fang, fine([box("fang_groove", (0.45 + i * 0.04, 0, 0.10), (0.0016, 0.05, 0.03), rot=[("Y", -25)]) for i in range(3)]))
    finish(fang, B, M["armour"], bevel=0.0012)
    neck = loft("fang_neck", 0.470, 0.545, section([(0.470, 0.088, 0.064, 0.008), (0.545, 0.080, 0.066, 0.005)], p=3.0), **lres(6, 12))
    finish(neck, D, M["frame"], bevel=0.0008)
    finish(loft("fang_glow", 0.480, 0.625, section([(0.480, 0.0778, 0.0748, 0.0050), (0.625, 0.0742, 0.0722, 0.0012)], p=2.0), **lres(12, 8, na_hi=12)), G, M["glow"], bevel=0.0)

    em = lathe("emitter", [(0.476, 0.0150), (0.481, 0.0182), (0.553, 0.0182), (0.560, 0.0162), (0.560, 0.0084)], "X", 0, BORE_Z, segs=32)
    emc = [rbox("em_port", (0.494 + i * 0.019, 0, BORE_Z), (0.009, 0.05, 0.020), 0.003) for i in range(3)]
    emc.append(cyl("em_bore", 0.0084, 0.470, 0.57, "X", 0, BORE_Z, segs=28))
    emc += fine([cyl("em_comp", 0.0022, BORE_Z, BORE_Z + 0.03, "Z", x, 0, segs=12) for x in (0.540, 0.548)])
    cut(em, emc)
    finish(em, T, M["steel"], bevel=0.0006)
    finish(cyl("em_core", 0.0083, 0.538, 0.556, "X", 0, BORE_Z, segs=28), G, M["glow"], bevel=0.0)
    for a in (210, 330, 90):  # three swept claws (the top one tucks under the fang)
        t = math.radians(a)
        cl = loft("claw", 0.550, MUZZLE_X, section([(0.550, 0.006, -0.006, 0.0052), (0.582, 0.0042, -0.0042, 0.0036), (MUZZLE_X, 0.0008, -0.0008, 0.0008)], p=1.7), **lres(8, 8, na_hi=10))
        rotate(cl, -8, "Y", (0.55, 0, 0))
        rotate(cl, a - 90, "X", (0, 0, 0))
        move(cl, (0, 0.0158 * math.cos(t), BORE_Z + 0.0158 * math.sin(t)))
        finish(cl, T, M["chrome"], bevel=0.0004)

    # underslung fin (foregrip) with a glowing edge
    fin_pts = [(0.200, 0.016), (0.440, 0.018), (0.468, 0.012), (0.410, -0.008), (0.300, -0.020), (0.236, -0.016), (0.190, 0.004)]
    fn = ext_xz("fin", rounded(fin_pts, [0.006, 0.004, 0.003, 0.010, 0.012, 0.008, 0.006]), -0.0068, 0.0068)
    cut(fn, fine([box("fin_rib", (0.26 + i * 0.03, 0, -0.004), (0.0018, 0.02, 0.02), rot=[("Y", 30)]) for i in range(5)]))
    finish(fn, B, M["armour"], bevel=0.0024, angle=25, segs=3)
    fe = ext_xz("fin_glow", rounded(band([(0.236, -0.0185), (0.300, -0.0225), (0.410, -0.0105), (0.460, 0.0105)], 0.0028), 0.001), -0.0040, 0.0040)
    finish(fe, G, M["glow"], bevel=0.0)

    # ================================================================ trigger group, grip
    guard = ext_xz("guard", rounded(band([(0.040, -0.012), (0.038, -0.036), (0.020, -0.050), (-0.010, -0.052), (-0.024, -0.044)], 0.007), 0.002), -0.0055, 0.0055)
    finish(guard, D, M["frame"], bevel=0.0010)
    trig = ext_xz("trigger", rounded([(-0.002, -0.014), (0.007, -0.014), (0.008, -0.026), (0.004, -0.037), (-0.004, -0.042), (-0.007, -0.038),
                                      (-0.002, -0.030)], 0.0018), -0.0032, 0.0032)
    finish(trig, T, M["chrome"], bevel=0.0005)
    gp = rounded([(-0.052, -0.010), (-0.014, -0.010), (-0.017, -0.032), (-0.026, -0.044), (-0.024, -0.058), (-0.033, -0.070), (-0.031, -0.084),
                  (-0.040, -0.098), (-0.046, -0.118), (-0.058, -0.130), (-0.090, -0.128), (-0.097, -0.118), (-0.086, -0.084), (-0.076, -0.046),
                  (-0.070, -0.020)], [0.002, 0.004, 0.006, 0.006, 0.006, 0.006, 0.006, 0.006, 0.008, 0.008, 0.008, 0.008, 0.008, 0.006, 0.004])
    grip = ext_xz("grip", gp, -0.0165, 0.0165)
    gc = []
    for s in (-1, 1):  # scale-pattern texture (bake only)
        for i in range(7):
            for k in range(2):
                gc.append(box("scale", (-0.064 + k * 0.014 + 0.004 * i / 6 - 0.012 * i / 6, s * 0.0168, -0.050 - 0.010 * i), (0.010, 0.0024, 0.0016), rot=[("Y", -16 + 30 * k)]))
    cut(grip, fine(gc))
    finish(grip, D, M["grip"], bevel=0.0038, segs=4 if high() else 2, angle=35)
    for s in (-1, 1):
        plate(M, "grip_plate", [(-0.066, -0.020), (-0.030, -0.024), (-0.036, -0.060), (-0.046, -0.096), (-0.074, -0.104), (-0.078, -0.070), (-0.072, -0.040)],
              0.0160, 0.0030, s, radius=0.006, rivets=[(-0.060, -0.030)])
    gplug = rbox("grip_plug", (-0.074, 0, -0.1300), (0.032, 0.028, 0.005), 0.002, axis="Z")
    finish(gplug, B, M["armour"], bevel=0.0006)

    # ================================================================ plasma cell (magazine) - moving part
    with rig("Cell"):
        outline = [(0.053, 0.004), (0.121, 0.004), (0.124, -0.060), (0.132, -0.110), (0.142, -0.146), (0.068, -0.152), (0.060, -0.110), (0.055, -0.060)]
        cf = ext_xz("cell_frame", rounded(outline, [0.0, 0.0, 0.010, 0.010, 0.004, 0.004, 0.010, 0.010]), -0.0150, 0.0150)
        win = ext_xz("cell_win", rounded([(0.066, -0.060), (0.113, -0.060), (0.120, -0.104), (0.128, -0.134), (0.076, -0.138), (0.070, -0.104)], 0.005), -0.03, 0.03)
        cut(cf, [win] + fine([rbox("cell_rib", (0.088, s * 0.015, -0.020 - i * 0.010), (0.044, 0.0024, 0.0028), 0.0012) for s in (-1, 1) for i in range(3)]))
        finish(cf, D, M["frame"], bevel=0.0012)
        core = ext_xz("cell_core", rounded([(0.062, -0.040), (0.118, -0.040), (0.124, -0.104), (0.132, -0.140), (0.072, -0.144), (0.066, -0.104)], 0.006), -0.0105, 0.0105)
        finish(core, G, M["plasma"], bevel=0.0)
        for z in (-0.070, -0.090, -0.110, -0.128):
            bar = rbox("cell_bar", (0.098 + (z + 0.082) * -0.25, 0, z), (0.066, 0.0315, 0.0040), 0.0015, axis="Y")
            finish(bar, T, M["chrome"], bevel=0.0003)
        base = rbox("cell_base", (0.106, 0, -0.156), (0.088, 0.036, 0.012), 0.003, axis="Y")
        rotate(base, -4.6, "Y", (0.106, 0, -0.156))
        cut(base, fine([box("base_grip", (0.144, 0, -0.156), (0.004, 0.05, 0.004))]))
        finish(base, B, M["armour"], bevel=0.0010)
        for x in (0.068, 0.106):
            finish(rbox("cell_contact", (x, 0, 0.006), (0.014, 0.016, 0.004), 0.001, axis="Y"), T, M["chrome"], bevel=0.0002)

    # ================================================================ skeletal stock, cheek carapace, buttpad
    sk = rounded([(-0.160, 0.096), (-0.370, 0.092), (-0.400, 0.086), (-0.408, -0.050), (-0.394, -0.062), (-0.362, -0.060), (-0.230, -0.010), (-0.160, 0.024)],
                 [0.004, 0.010, 0.006, 0.006, 0.010, 0.010, 0.012, 0.004])
    stock = ext_xz("stock", sk, -0.019, 0.019)
    stc = [ext_xz("win_a", rounded([(-0.360, 0.070), (-0.252, 0.070), (-0.360, -0.033)], 0.008), -0.03, 0.03),
           ext_xz("win_b", rounded([(-0.236, 0.070), (-0.182, 0.070), (-0.182, 0.036), (-0.236, 0.010)], 0.007), -0.03, 0.03)]
    stc += fine([rbox("st_relief", (-0.300, s * 0.019, 0.081), (0.090, 0.003, 0.010), 0.004) for s in (-1, 1)])
    cut(stock, stc)
    finish(stock, D, M["frame"], bevel=0.0022)
    cheek = loft("cheek", -0.372, -0.158, section([(-0.372, 0.100, 0.086, 0.012), (-0.310, 0.110, 0.088, 0.022), (-0.220, 0.112, 0.090, 0.024),
                                                   (-0.158, 0.104, 0.090, 0.020)], p=2.3, ridge=0.004), **lres(18, 16))
    cut(cheek, fine([box("cheek_groove", (-0.330 + i * 0.05, 0, 0.11), (0.0018, 0.06, 0.02), rot=[("Y", 20)]) for i in range(3)]))
    finish(cheek, B, M["crest"], bevel=0.0012)
    for s in (-1, 1):
        y0 = s * 0.0185
        sp = ext_xz("stock_plate", rounded(band([(-0.390, -0.032), (-0.330, -0.036), (-0.250, -0.008), (-0.180, 0.024)], 0.014), 0.004), min(y0, s * 0.0215), max(y0, s * 0.0215))
        finish(sp, B, M["armour"], bevel=0.0010)
        sg = ext_xz("stock_glow", rounded(band([(-0.380, -0.022), (-0.330, -0.026), (-0.255, 0.0), (-0.200, 0.026)], 0.0026), 0.001), min(y0, s * 0.0200), max(y0, s * 0.0200))
        finish(sg, G, M["glow"], bevel=0.0)
        rivet(M, -0.372, s * 0.0215, -0.034, s)
        rivet(M, -0.212, s * 0.0215, 0.012, s)
    for s in (-1, 1):
        plate(M, "stock_rear", [(-0.402, 0.080), (-0.374, 0.084), (-0.372, 0.024), (-0.392, -0.040), (-0.403, -0.036)], 0.0185, 0.0030, s,
              radius=0.004, rivets=[(-0.388, 0.070), (-0.388, -0.024)], line=((-0.395, 0.040), (-0.380, 0.004)))
    pad = ext_xz("buttpad", rounded([(-0.406, 0.089), (-0.423, 0.088), (-0.425, -0.058), (-0.406, -0.064)], 0.004), -0.0215, 0.0215)
    cut(pad, fine(array(lambda i: box("pad_rib", (-0.4255, 0, 0.078), (0.005, 0.06, 0.0024)), 13, (0, 0, -0.0110))))
    finish(pad, D, M["rubber"], bevel=0.0012)
    qd = cyl("qd_stock", 0.0068, 0.019, 0.0235, "Y", -0.386, 0.074, segs=24)
    cut(qd, [cyl("qd_hole", 0.0036, 0.017, 0.03, "Y", -0.386, 0.074, segs=16)])
    finish(qd, T, M["steel"], bevel=0.0005)


RELOAD = {
    "length": 2.4,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Cell": (0.097, 0.0, -0.075), "VentL": (0.32, 0.03, BORE_Z), "VentR": (0.32, -0.03, BORE_Z),
               "Charge": (-0.135, 0.032, 0.076)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.25, (0, 0, -0.01), (18, -6, 0)), (1.70, (0, 0, -0.01), (18, -6, 0)),
                (1.85, (0, 0, 0), (-4, -3, 0)), (2.15, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
        "VentL": [(0.0, (0, 0, 0), (0, 0, 0)), (0.12, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0.014, 0.003), (0, 0, 0)),
                  (1.45, (0, 0.014, 0.003), (0, 0, 0)), (1.62, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
        "VentR": [(0.0, (0, 0, 0), (0, 0, 0)), (0.12, (0, 0, 0), (0, 0, 0)), (0.30, (0, -0.014, 0.003), (0, 0, 0)),
                  (1.45, (0, -0.014, 0.003), (0, 0, 0)), (1.62, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
        "Cell": [(0.0, (0, 0, 0), (0, 0, 0)), (0.38, (0, 0, 0), (0, 0, 0)), (0.62, (0.006, 0, -0.25), (0, 10, 0)),
                 (0.66, (0.006, 0, -0.27), (0, 10, 0), 0.0), (0.88, (0, 0, -0.19), (0, 0, 0), 0.0), (0.92, (0, 0, -0.19), (0, 0, 0)),
                 (1.18, (0, 0, -0.012), (0, 0, 0)), (1.26, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
        "Charge": [(0.0, (0, 0, 0), (0, 0, 0)), (1.66, (0, 0, 0), (0, 0, 0)), (1.78, (-0.050, 0, 0), (0, 0, 0)),
                   (1.88, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
    },
}


def reload_fx(sc, empties, fps):
    """reload video only: chamber + coils flare, dim while venting (steam from the vents), recharge with the new cell"""
    from vy_plasma_rifle import _emit_mat, _sphere
    sc.frame_set(1)
    glow_mats = {m for o in sc.objects if o.type == "MESH" and o.name.endswith("Glow") for m in o.data.materials if m and m.use_nodes}
    for m in glow_mats:
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not b:
            continue
        s = b.inputs["Emission Strength"]
        for t, v in ((0.0, 6.0), (0.25, 18.0), (0.45, 1.2), (1.15, 1.2), (1.35, 10.0), (1.8, 6.0)):
            s.default_value = v
            s.keyframe_insert("default_value", frame=1 + t * fps)
    steam = _emit_mat("FX_Steam", (0.78, 0.92, 1.0, 1), 1.6, alpha=0.35)
    gun = empties["Gun"]
    puffs = []
    for side in (-1, 1):
        for i, x in enumerate(VENT_X):
            puffs.append(((x, side * 0.040, BORE_Z), (side * 0.05, 0.06), 0.32 + i * 0.04))
    for n, (loc, (dy, dz), t0) in enumerate(puffs):
        p = _sphere("steam%d" % n, loc, 0.008, steam)
        p.parent = gun
        p.matrix_parent_inverse = gun.matrix_world.inverted()
        for t, l, s in ((t0 - 0.01, loc, 0.0), (t0, loc, 0.3), (t0 + 0.35, (loc[0], loc[1] + dy * 0.6, loc[2] + dz * 0.6), 1.4),
                        (t0 + 0.75, (loc[0] + 0.01, loc[1] + dy, loc[2] + dz), 0.0)):
            p.location = l
            p.scale = (s, s, s)
            p.keyframe_insert("location", frame=1 + t * fps)
            p.keyframe_insert("scale", frame=1 + t * fps)


def fx_shots(shoot, bounds, renders, prefix):
    """still: cyan muzzle flash between the claws and a plasma bolt in flight"""
    import os
    from vy_plasma_rifle import _emit_mat, _sphere
    core = _emit_mat("FX_Core", (0.85, 0.97, 1.0, 1), 40.0)
    hot = _emit_mat("FX_Plasma", (0.25, 0.80, 1.0, 1), 18.0)
    halo = _emit_mat("FX_Halo", (0.20, 0.70, 1.0, 1), 4.0, alpha=0.35)
    made = [_sphere("flash", (MUZZLE_X, 0, BORE_Z), 0.015, core), _sphere("flash_halo", (MUZZLE_X + 0.004, 0, BORE_Z), 0.032, halo)]
    for ang in (30, 150, 270):
        a = math.radians(ang)
        made.append(_sphere("petal", (MUZZLE_X + 0.018, 0.020 * math.cos(a), BORE_Z + 0.020 * math.sin(a)), 0.011, hot, scale=(1.8, 0.5, 0.5)))
    made.append(_sphere("bolt", (0.92, 0, BORE_Z + 0.008), 0.016, core, scale=(2.6, 1, 1)))
    made.append(_sphere("bolt_halo", (0.91, 0, BORE_Z + 0.008), 0.030, halo, scale=(2.4, 1, 1)))
    trail = cyl("trail", 0.0015, 0.68, 0.90, "X", 0, BORE_Z + 0.006, segs=24, r2=0.010)
    trail.data.materials.append(hot)
    made.append(trail)
    c = bounds["c"]
    shoot(os.path.join(renders, prefix + "_fx.png"), (0.40, -1.0, 0.22), focus=(c[0] + 0.2, 0, c[2]), lens=60, dist=2.8)
    for o in made:
        bpy.data.objects.remove(o)
