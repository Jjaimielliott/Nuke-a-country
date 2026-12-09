"""Terran Directorate - TD Breach Ballistic Rifle.

Conventional military engineering: machined aluminium receiver set (grey cerakote),
steel barrel / brake / hardware, polymer furniture, curved box magazine with brass
showing through the witness holes, holographic sight with an amber reticle.
Muzzle +X, top +Z, left side +Y (ejection port on the right, -Y). Metres.
"""
from wlib import *

GAME_ID = "TerranBreach"  # id in Config.Weapons / mesh names in Roblox
ID = "TDBreachRifle"
BORE_Z = 0.054


DETAILS = [((0.06, 0, 0.05), (0.5, -1.0, 0.45), 0.75), ((0.60, 0, 0.055), (0.9, -0.8, 0.35), 0.42)]


def materials():
    import terran_kit
    return terran_kit.materials()  # shared Terran materials (same look as the rest of the arsenal)


def build(M):
    B, T, D, G = "Body", "Trim", "Dark", "Glow"

    # ---------------------------------------------------------- upper receiver
    up = ext_xz("upper", rounded([(-0.158, 0.032), (0.190, 0.032), (0.190, 0.098), (-0.140, 0.098), (-0.158, 0.084)],
                                 [0.003, 0.002, 0.002, 0.006, 0.004]), -0.027, 0.027)
    fa_housing = cyl("fa_house", 0.0078, -0.068, -0.030, "X", -0.0225, 0.077, segs=28)
    deflector = rbox("deflector", (0.012, -0.0272, 0.068), (0.014, 0.006, 0.020), 0.003)
    unite(up, [fa_housing, deflector])
    up_cuts = [
        box("chamf_l", (0.016, 0.027, 0.098), (0.40, 0.011, 0.011), rot=[("X", 45)]),
        box("chamf_r", (0.016, -0.027, 0.098), (0.40, 0.011, 0.011), rot=[("X", 45)]),
        rbox("eject", (0.056, -0.027, 0.062), (0.070, 0.016, 0.022), 0.003),
        rbox("flute1", (0.060, 0.027, 0.080), (0.170, 0.004, 0.006), 0.0025),
        rbox("side_panel", (0.030, 0.027, 0.0505), (0.250, 0.0026, 0.0175), 0.004),
        rbox("flute3", (0.118, -0.027, 0.086), (0.090, 0.004, 0.005), 0.0022),
        rbox("led_pocket", (-0.035, 0.027, 0.075), (0.012, 0.003, 0.005), 0.0015),
    ]
    cut(up, up_cuts)
    finish(up, B, M["cerakote"], bevel=0.0022)

    bolt = cyl("bolt", 0.0085, 0.024, 0.089, "X", -0.0135, 0.062, segs=28)
    cut(bolt, [box("lug", (0.080, -0.022, 0.062), (0.012, 0.004, 0.022)), box("lug2", (0.040, -0.022, 0.0655), (0.020, 0.003, 0.002))])
    finish(bolt, T, M["steel"], bevel=0.0006)
    dust = rbox("dust", (0.056, -0.0298, 0.044), (0.070, 0.0014, 0.015), 0.002)
    rotate(dust, -18, "X", (0.056, -0.028, 0.051))
    cut(dust, fine(array(lambda i: box("rib", (0.030, -0.031, 0.044), (0.0025, 0.002, 0.02)), 6, (0.010, 0, 0))))
    finish(dust, T, M["steel"], bevel=0.0004)
    fa_btn = cyl("fa_btn", 0.0058, -0.080, -0.066, "X", -0.0225, 0.077, segs=24)
    cut(fa_btn, fine(array(lambda i: box("knurl", (-0.0795, -0.0225, 0.077), (0.0012, 0.004, 0.02), rot=[("X", i * 30)]), 6, (0, 0, 0))))
    finish(fa_btn, T, M["steel"], bevel=0.0005)
    led = rbox("led", (-0.035, 0.0262, 0.075), (0.010, 0.0025, 0.0036), 0.0012)
    finish(led, G, M["glow"], bevel=0.0003)
    for z in (0.045, 0.086):
        hex_screw("upscrew", (0.176, 0.027, z), "Y", 1, T, M["steel"])
        hex_screw("upscrew", (0.176, -0.027, z), "Y", -1, T, M["steel"])

    # charging handle
    with rig("Charge"):
        ch = rbox("charge", (-0.166, 0.0, 0.092), (0.012, 0.062, 0.008), 0.003, axis="Z")
        stem = box("charge_stem", (-0.156, 0, 0.092), (0.012, 0.014, 0.007))
        unite(ch, [stem])
        cut(ch, fine(array(lambda i: box("grip", (-0.172, 0.022, 0.092), (0.003, 0.0016, 0.012)), 5, (0, 0.0032, 0)) +
            array(lambda i: box("grip", (-0.172, -0.035, 0.092), (0.003, 0.0016, 0.012)), 5, (0, 0.0032, 0))))
        finish(ch, T, M["steel"], bevel=0.0007)

    # ---------------------------------------------------------- picatinny rail (receiver + handguard)
    rail_sec = [(-0.0106, 0.097), (0.0106, 0.097), (0.0106, 0.101), (0.0080, 0.1035), (0.0106, 0.1060), (0.0106, 0.1075),
                (-0.0106, 0.1075), (-0.0106, 0.1060), (-0.0080, 0.1035), (-0.0106, 0.101)]
    rail = ext_yz("rail", rail_sec, -0.150, 0.500)
    cut(rail, array(lambda i: box("slot", (-0.140, 0, 0.1075), (0.0053, 0.03, 0.0060)), 64, (0.010, 0, 0)))
    finish(rail, B, M["cerakote"], bevel=0.0005, angle=40)

    # ---------------------------------------------------------- handguard
    hg = ext_yz("handguard", rounded([(-0.022, 0.004), (0.022, 0.004), (0.031, 0.016), (0.031, 0.086), (0.024, 0.098),
                                      (-0.024, 0.098), (-0.031, 0.086), (-0.031, 0.016)], 0.003), 0.190, 0.500)
    hg_cuts = [cyl("bore", 0.0205, 0.185, 0.520, "X", 0, BORE_Z, segs=40)]
    for side in (-1, 1):
        hg_cuts += array(lambda i: rbox("mlok", (0.240, side * 0.031, 0.044), (0.032, 0.030, 0.0078), 0.0037), 5, (0.058, 0, 0))
        hg_cuts += array(lambda i: rbox("vent", (0.255, side * 0.028, 0.082), (0.020, 0.012, 0.0045), 0.002), 4, (0.064, 0, 0))
    hg_cuts += array(lambda i: rbox("mlok_b", (0.262, 0, 0.004), (0.032, 0.0078, 0.03), 0.0037, axis="Z"), 3, (0.080, 0, 0))
    hg_cuts.append(box("hg_chamfer", (0.505, 0, 0.004), (0.02, 0.08, 0.02), rot=[("Y", 45)]))
    cut(hg, hg_cuts)
    finish(hg, B, M["cerakote"], bevel=0.0020)
    cap = cyl("hg_cap", 0.0235, 0.494, 0.503, "X", 0, BORE_Z, segs=40)
    cut(cap, [cyl("cap_hole", 0.0150, 0.49, 0.51, "X", 0, BORE_Z, segs=32)] +
        array(lambda i: box("cap_notch", (0.503, 0, BORE_Z + 0.0235), (0.004, 0.005, 0.006)), 1, (0, 0, 0)))
    finish(cap, T, M["steel"], bevel=0.0006)
    for side in (-1, 1):
        for x in (0.205, 0.475):
            hex_screw("hgscrew", (x, side * 0.031, 0.020), "Y", side, T, M["steel"], r=0.0030)
    qd = cyl("qd_front", 0.0068, 0.031, 0.0355, "Y", 0.478, 0.030, segs=24)
    cut(qd, [cyl("qd_hole", 0.0036, 0.028, 0.040, "Y", 0.478, 0.030, segs=16)])
    finish(qd, T, M["steel"], bevel=0.0005)

    # ---------------------------------------------------------- barrel, gas block, muzzle brake
    barrel = cyl("barrel", 0.0115, 0.160, 0.632, "X", 0, BORE_Z, segs=36)
    flutes = []
    for k in range(6):
        a = math.radians(k * 60 + 30)
        flutes.append(rbox("flute", (0.548, 0.0135 * math.cos(a), BORE_Z + 0.0135 * math.sin(a)), (0.070, 0.0055, 0.0055), 0.0027, axis="X"))
    cut(barrel, fine(flutes))
    finish(barrel, T, M["steel"], bevel=0.0005)
    gas = rbox("gasblock", (0.598, 0, BORE_Z + 0.004), (0.022, 0.026, 0.034), 0.005, axis="X")
    cut(gas, [box("gas_groove", (0.598, 0, BORE_Z + 0.004 + 0.017), (0.024, 0.006, 0.003))])
    finish(gas, T, M["steel"], bevel=0.0008)
    for x in (0.592, 0.604):
        hex_screw("gasscrew", (x, -0.013, BORE_Z + 0.004), "Y", -1, T, M["steel"], r=0.0026)
    brake = lathe("brake", [(0.6265, 0.0128), (0.6305, 0.0166), (0.6950, 0.0166), (0.7010, 0.0142), (0.7010, 0.0062)], "X", 0, BORE_Z, segs=40)
    br_cuts = array(lambda i: rbox("port", (0.645, 0, BORE_Z), (0.0085, 0.05, 0.020), 0.003), 3, (0.0165, 0, 0))
    br_cuts += [cyl("comp", 0.0026, BORE_Z, BORE_Z + 0.03, "Z", x, 0, segs=16) for x in (0.6855, 0.6925)]
    br_cuts.append(cyl("muzzle_bore", 0.0062, 0.62, 0.71, "X", 0, BORE_Z, segs=24))
    br_cuts += fine([box("tooth", (0.7012, 0, BORE_Z), (0.006, 0.040, 0.0040), rot=[("X", a)]) for a in (0, 45, 90, 135)])
    br_cuts += [box("flat", (0.6335, s * 0.0185, BORE_Z), (0.006, 0.006, 0.04)) for s in (-1, 1)]
    cut(brake, br_cuts)
    finish(brake, T, M["steel"], bevel=0.0006)

    # ---------------------------------------------------------- lower receiver + magwell
    lo = ext_xz("lower", rounded([(-0.150, 0.032), (0.182, 0.032), (0.182, 0.012), (0.128, -0.002), (0.128, -0.016),
                                  (0.034, -0.016), (-0.040, -0.016), (-0.096, -0.016), (-0.132, -0.004), (-0.150, 0.012)],
                                 [0.003, 0.003, 0.006, 0.006, 0.0, 0.0, 0.0, 0.004, 0.008, 0.004]), -0.024, 0.024)
    well = rbox("magwell", (0.083, 0, -0.033), (0.098, 0.052, 0.050), [0.008, 0.008, 0.002, 0.002], axis="Y")
    unite(lo, [well])
    lo_cuts = [
        rbox("well_hole", (0.083, 0, -0.045), (0.0745, 0.0305, 0.070), 0.004, axis="Z"),
        box("well_flare", (0.083, 0, -0.058), (0.110, 0.070, 0.008), rot=None),
    ]
    for s in (-1, 1):
        lo_cuts.append(rbox("well_relief", (0.083, s * 0.026, -0.031), (0.062, 0.004, 0.026), 0.004))
        lo_cuts.append(rbox("lower_relief", (-0.075, s * 0.024, 0.012), (0.080, 0.003, 0.012), 0.003))
    cut(lo, lo_cuts)
    finish(lo, B, M["cerakote"], bevel=0.0020)
    # flared magwell lip (separate, polymer-capped)
    lip = ext_xz("well_lip", rounded([(0.030, -0.052), (0.136, -0.052), (0.140, -0.060), (0.026, -0.060)], 0.002), -0.0285, 0.0285)
    cut(lip, [rbox("lip_hole", (0.083, 0, -0.056), (0.0745, 0.0305, 0.03), 0.004, axis="Z")])
    finish(lip, D, M["polymer"], bevel=0.0009)

    for x, z in ((-0.137, 0.022), (0.168, 0.022), (-0.012, 0.004), (-0.036, 0.004)):
        pin("pin", x, z, 0.048, T, M["steel"])
    # selector (both sides)
    for s in (-1, 1):
        disc = cyl("sel", 0.0085, s * 0.024, s * 0.0275, "Y", -0.058, 0.012, segs=28)
        lever = rbox("sel_lever", (-0.046, s * 0.0262, 0.017), (0.022, 0.003, 0.0055), 0.0025)
        rotate(lever, -25, "Y", (-0.058, 0, 0.012))
        unite(disc, [lever])
        finish(disc, T, M["steel"], bevel=0.0005)
    mag_rel = cyl("mag_release", 0.0055, -0.024, -0.0285, "Y", 0.028, -0.004, segs=24)
    cut(mag_rel, fine(array(lambda i: box("mr_grip", (0.0245, -0.0285, -0.004), (0.0012, 0.002, 0.012)), 4, (0.0024, 0, 0))))
    finish(mag_rel, T, M["steel"], bevel=0.0004)
    catch = rbox("bolt_catch", (0.137, 0.0255, 0.004), (0.020, 0.004, 0.010), 0.003)
    cut(catch, fine(array(lambda i: box("bc_grip", (0.130, 0.0275, 0.004), (0.0012, 0.002, 0.012)), 5, (0.0032, 0, 0))))
    finish(catch, T, M["steel"], bevel=0.0004)

    # trigger guard + trigger
    guard = ext_xz("guard", rounded([(-0.046, -0.014), (0.036, -0.014), (0.036, -0.048), (-0.046, -0.048)], [0.0, 0.0, 0.010, 0.014]), -0.0055, 0.0055)
    cut(guard, [ext_xz("guard_in", rounded([(-0.038, -0.010), (0.028, -0.010), (0.028, -0.041), (-0.038, -0.041)], [0.0, 0.0, 0.007, 0.010]), -0.01, 0.01)])
    finish(guard, B, M["cerakote"], bevel=0.0009)
    trig = ext_xz("trigger", rounded([(-0.016, -0.014), (-0.008, -0.014), (-0.006, -0.024), (-0.009, -0.034), (-0.015, -0.038),
                                      (-0.018, -0.035), (-0.014, -0.027)], 0.0018), -0.0032, 0.0032)
    finish(trig, T, M["steel"], bevel=0.0005)

    # ---------------------------------------------------------- pistol grip
    gp = rounded([(-0.050, -0.012), (-0.012, -0.012), (-0.014, -0.030), (-0.022, -0.040), (-0.020, -0.052), (-0.029, -0.064),
                  (-0.027, -0.076), (-0.036, -0.090), (-0.036, -0.104), (-0.045, -0.118), (-0.052, -0.128), (-0.084, -0.126),
                  (-0.091, -0.119), (-0.083, -0.090), (-0.073, -0.052), (-0.068, -0.030), (-0.066, -0.016)],
                 [0.002, 0.004, 0.006, 0.006, 0.006, 0.006, 0.006, 0.006, 0.006, 0.006, 0.006, 0.006, 0.008, 0.006, 0.006, 0.006, 0.004])
    grip = ext_xz("grip", gp, -0.0165, 0.0165)
    gcuts = []
    for s in (-1, 1):
        for i in range(8):
            t = i / 7
            gcuts.append(box("gr", (-0.050 - 0.022 * t, s * 0.0168, -0.044 - 0.066 * t), (0.030, 0.0026, 0.0017), rot=[("Y", -16)]))
    cut(grip, fine(gcuts))
    finish(grip, D, M["polymer"], bevel=0.0038, segs=4 if high() else 2, angle=35)
    plug = rbox("grip_plug", (-0.068, 0, -0.1285), (0.030, 0.026, 0.005), 0.002, axis="Z")
    finish(plug, B, M["accent"], bevel=0.0006)

    # ---------------------------------------------------------- curved magazine
    with rig("Mag"):
        front = [(0.1175, -0.004), (0.1185, -0.060), (0.1235, -0.110), (0.1335, -0.155), (0.1450, -0.196)]
        rear = [(0.0465, -0.004), (0.0475, -0.060), (0.0525, -0.110), (0.0625, -0.155), (0.0735, -0.199)]
        mag = ext_xz("mag", rounded(rear[:1] + front + list(reversed(rear[1:])), [0.0] + [0.0, 0.0, 0.0, 0.0, 0.004] + [0.004, 0.0, 0.0, 0.0]), -0.0145, 0.0145)
        holes = []
        for x, z in ((0.0565, -0.072), (0.0600, -0.095), (0.0645, -0.118), (0.0705, -0.141)):
            holes.append(cyl("witness", 0.0029, 0.0095, 0.02, "Y", x, z, segs=20))
        for i, z in enumerate((-0.124, -0.136, -0.148, -0.160, -0.172)):
            cx = 0.100 + (z + 0.124) * -0.30
            for s in (-1, 1):
                holes += fine(rbox("mag_rib", (cx + 0.004, s * 0.0148, z), (0.044, 0.0022, 0.0028), 0.0013))
        for s in (-1, 1):
            holes.append(rbox("mag_spine", (0.0895, s * 0.0148, -0.040), (0.050, 0.0024, 0.030), 0.004))
        cut(mag, holes)
        finish(mag, D, M["polymer"], bevel=0.0012)
        for x, z in ((0.0565, -0.072), (0.0600, -0.095), (0.0645, -0.118), (0.0705, -0.141)):
            brass = cyl("round", 0.0027, 0.0090, 0.0101, "Y", x, z, segs=16)
            finish(brass, T, M["brass"], bevel=0.0)
        base = rbox("mag_base", (0.1095, 0, -0.2025), (0.0800, 0.0330, 0.0110), [0.003, 0.003, 0.002, 0.002], axis="Y")
        rotate(base, 3, "Y", (0.1095, 0, -0.2025))
        cut(base, fine([box("base_grip", (0.150, 0, -0.2025), (0.004, 0.05, 0.004))]))
        finish(base, B, M["accent"], bevel=0.0010)

    # ---------------------------------------------------------- buffer tube + adjustable stock
    tube = cyl("tube", 0.0155, -0.345, -0.150, "X", 0, 0.062, segs=36)
    cut(tube, fine(array(lambda i: box("notch", (-0.222, 0, 0.0465), (0.0055, 0.012, 0.004)), 6, (-0.017, 0, 0))))
    finish(tube, B, M["cerakote"], bevel=0.0006)
    nut = cyl("castle_nut", 0.0195, -0.166, -0.157, "X", 0, 0.062, segs=36)
    cut(nut, [box("nut_notch", (-0.1615, 0, 0.062), (0.012, 0.006, 0.05), rot=[("X", a)]) for a in (0, 60, 120)])
    finish(nut, T, M["steel"], bevel=0.0005)
    plate = rbox("end_plate", (-0.153, 0, 0.060), (0.006, 0.050, 0.036), 0.004, axis="X")
    finish(plate, T, M["steel"], bevel=0.0005)

    sk = rounded([(-0.235, 0.044), (-0.236, 0.086), (-0.392, 0.094), (-0.412, 0.092), (-0.414, -0.060), (-0.398, -0.068),
                  (-0.372, -0.066), (-0.262, 0.032)], [0.004, 0.008, 0.012, 0.004, 0.004, 0.010, 0.010, 0.010])
    stock = ext_xz("stock", sk, -0.021, 0.021)
    st_cuts = [cyl("tube_channel", 0.0160, -0.240, -0.360, "X", 0, 0.062, segs=36),
               ext_xz("win_a", rounded([(-0.376, 0.036), (-0.332, 0.036), (-0.376, -0.040)], 0.006), -0.03, 0.03),
               ext_xz("win_b", rounded([(-0.318, 0.036), (-0.284, 0.036), (-0.318, -0.002)], 0.005), -0.03, 0.03)]
    for s in (-1, 1):
        st_cuts.append(rbox("st_relief", (-0.30, s * 0.021, 0.064), (0.10, 0.003, 0.020), 0.006))
    cut(stock, st_cuts)
    finish(stock, D, M["polymer"], bevel=0.0026)
    cheek = rbox("cheek", (-0.335, 0, 0.0955), (0.11, 0.034, 0.008), 0.003, axis="X")
    finish(cheek, D, M["rubber"], bevel=0.0012)
    pad = ext_xz("buttpad", rounded([(-0.4135, 0.0955), (-0.4275, 0.0945), (-0.4295, -0.0665), (-0.4135, -0.0705)], 0.004), -0.0225, 0.0225)
    cut(pad, fine(array(lambda i: box("pad_rib", (-0.4300, 0, 0.080), (0.005, 0.06, 0.0024)), 13, (0, 0, -0.0115))))
    finish(pad, D, M["rubber"], bevel=0.0012)
    lever = rbox("stock_lever", (-0.252, 0, 0.034), (0.030, 0.010, 0.006), 0.0025)
    rotate(lever, -18, "Y", (-0.252, 0, 0.034))
    finish(lever, T, M["steel"], bevel=0.0005)
    qd2 = cyl("qd_stock", 0.0068, 0.020, 0.0245, "Y", -0.392, 0.074, segs=24)
    cut(qd2, [cyl("qd2_hole", 0.0036, 0.018, 0.03, "Y", -0.392, 0.074, segs=16)])
    finish(qd2, T, M["steel"], bevel=0.0005)
    for s in (-1, 1):
        stripe = rbox("stripe", (-0.392, s * 0.0207, 0.010), (0.012, 0.002, 0.050), 0.002)
        finish(stripe, B, M["accent"], bevel=0.0004)

    # ---------------------------------------------------------- holographic sight
    mount = rbox("hs_mount", (0.090, 0, 0.1118), (0.100, 0.032, 0.0090), 0.002, axis="Y")
    finish(mount, B, M["cerakote"], bevel=0.0006)
    knob = cyl("hs_knob", 0.0062, -0.016, -0.025, "Y", 0.090, 0.111, segs=24)
    cut(knob, fine([box("knob_k", (0.090, -0.025, 0.111), (0.0016, 0.004, 0.016), rot=[("Y", a)]) for a in range(0, 180, 30)]))
    finish(knob, T, M["steel"], bevel=0.0004)
    hood = ext_yz("hs_hood", rounded([(-0.022, 0.116), (0.022, 0.116), (0.022, 0.150), (0.010, 0.161), (-0.010, 0.161), (-0.022, 0.150)],
                                    [0.002, 0.002, 0.004, 0.006, 0.006, 0.004]), 0.085, 0.141)
    cut(hood, [ext_yz("hs_window", rounded([(-0.0165, 0.1215), (0.0165, 0.1215), (0.0165, 0.1475), (0.0075, 0.1555), (-0.0075, 0.1555),
                                            (-0.0165, 0.1475)], 0.004), 0.080, 0.150)])
    finish(hood, B, M["cerakote"], bevel=0.0008)
    hs_body = rbox("hs_body", (0.060, 0, 0.1285), (0.052, 0.038, 0.024), 0.0045, axis="X")
    cut(hs_body, [cyl("hs_btn_hole", 0.0040, 0.030, 0.036, "X", y, 0.1285, segs=16) for y in (-0.009, 0.009)])
    finish(hs_body, B, M["cerakote"], bevel=0.0008)
    for y in (-0.009, 0.009):
        btn = cyl("hs_btn", 0.0034, 0.0315, 0.036, "X", y, 0.1285, segs=16)
        finish(btn, D, M["rubber"], bevel=0.0004)
    batt = cyl("hs_batt", 0.0092, 0.0185, 0.0245, "Y", 0.060, 0.1265, segs=28)
    cut(batt, fine([box("batt_k", (0.060, 0.0245, 0.1265), (0.0016, 0.004, 0.02), rot=[("Y", a + 7)]) for a in range(0, 180, 22)]))
    finish(batt, T, M["steel"], bevel=0.0004)
    glass = box("hs_glass", (0.1125, 0, 0.1385), (0.0016, 0.034, 0.035))
    finish(glass, D, M["glass"], bevel=0.0)
    ret = cyl("reticle", 0.0058, 0.1108, 0.1112, "X", 0, 0.1385, segs=32)
    cut(ret, [cyl("ret_in", 0.0050, 0.1100, 0.1120, "X", 0, 0.1385, segs=32)])
    finish(ret, G, M["glow"], bevel=0.0)
    dot = cyl("ret_dot", 0.0009, 0.1108, 0.1112, "X", 0, 0.1385, segs=12)
    finish(dot, G, M["glow"], bevel=0.0)

    # folded backup sights
    for x in (-0.128, 0.462):
        buis = rbox("buis", (x, 0, 0.1118), (0.030, 0.024, 0.0090), [0.002, 0.002, 0.004, 0.004], axis="Y")
        cut(buis, [rbox("buis_win", (x, 0, 0.1145), (0.012, 0.010, 0.02), 0.002, axis="Z")])
        finish(buis, T, M["steel"], bevel=0.0006)


# Reload: tilt, drop the curved mag, seat a fresh one, pull the charging handle. (seconds / metres / degrees)
RELOAD = {
    "length": 2.2,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Mag": (0.095, 0.0, -0.100), "Charge": (-0.166, 0.0, 0.092)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.25, (0, 0, -0.01), (20, -6, 0)), (1.45, (0, 0, -0.01), (20, -6, 0)),
                (1.60, (0, 0, 0), (-4, -3, 0)), (1.90, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
        "Mag": [(0.0, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0, 0), (0, 0, 0)), (0.58, (0.01, 0, -0.26), (0, 14, 0)),
                (0.63, (0.01, 0, -0.28), (0, 14, 0), 0.0), (0.85, (0, 0, -0.20), (0, 0, 0), 0.0), (0.90, (0, 0, -0.20), (0, 0, 0)),
                (1.18, (0, 0, -0.02), (0, 0, 0)), (1.28, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
        "Charge": [(0.0, (0, 0, 0), (0, 0, 0)), (1.38, (0, 0, 0), (0, 0, 0)), (1.50, (-0.055, 0, 0), (0, 0, 0)),
                   (1.60, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
    },
}
