"""Terran Directorate - TD Vanguard hand cannon (v2).

Heavy six-shot revolver: long flat-sided slab barrel with a vented top rib and a
bolted armour cheek, oversized fluted cylinder, tall top strap with amber sights,
spur hammer, and a deep curved rubber grip with an orange butt cap.
(v1 slide-pistol is preserved in prototypes/td_vanguard_v1.py.bak)
"""
from terran_kit import *

GAME_ID = "TerranVanguard"  # id in Config.Weapons / mesh names in Roblox
ID = "TDVanguardPistol"
Z = 0.040   # bore line
CR = 0.026  # cylinder radius
DETAILS = [((0.00, 0, 0.04), (0.5, -1.0, 0.45), 0.24), ((0.16, 0, 0.05), (0.9, -0.7, 0.4), 0.20)]


def build(M):
    # ---- frame: standing breech, top strap, bottom strap, cylinder window
    fr = ext_xz("frame", rounded([(-0.068, 0.074), (0.052, 0.074), (0.052, 0.006), (0.030, 0.000), (-0.040, 0.000), (-0.060, 0.012), (-0.074, 0.050)],
                                 [0.004, 0.003, 0.003, 0.004, 0.006, 0.006, 0.008]), -0.0135, 0.0135)
    cut(fr, [ext_xz("cyl_window", rounded([(-0.030, 0.068), (0.038, 0.068), (0.038, 0.010), (-0.030, 0.010)], 0.003), -0.03, 0.03),
             rbox("strap_groove", (0.000, 0, 0.074), (0.060, 0.004, 0.004), 0.0015, axis="Z")] +
        [rbox("fr_relief", (-0.054, s * 0.0135, 0.030), (0.016, 0.003, 0.030), 0.004) for s in (-1, 1)])
    finish(fr, B, M["cerakote"], bevel=0.0012)

    # ---- cylinder: six flutes, chamber mouths, ratchet face
    with rig("Cylinder"):
        cy = cyl("cylinder", CR, -0.0285, 0.0365, "X", 0, Z, segs=48)
        cc = []
        for k in range(6):
            a = math.radians(30 + k * 60)
            cc.append(rbox("flute", (0.006, (CR + 0.002) * math.cos(a), Z + (CR + 0.002) * math.sin(a)), (0.040, 0.010, 0.010), 0.005, axis="X"))
            b = math.radians(k * 60)
            cc.append(cyl("chamber", 0.0062, 0.030, 0.040, "X", 0.0155 * math.cos(b), Z + 0.0155 * math.sin(b), segs=20))
        cc.append(box("cyl_front_ch", (0.0365, 0, Z), (0.006, 0.08, 0.08), rot=None))
        cut(cy, cc)
        finish(cy, T, M["steel"], bevel=0.0012)
        for k in range(6):
            b = math.radians(k * 60)
            finish(cyl("case_head", 0.0056, 0.0345, 0.0350, "X", 0.0155 * math.cos(b), Z + 0.0155 * math.sin(b), segs=16), T, M["brass"], bevel=0.0)
        finish(cyl("cyl_pin", 0.0045, 0.036, 0.046, "X", 0, Z, segs=16), T, M["bright"], bevel=0.0003)

    # ---- slab barrel: tall flat sides, vented top rib, ported nose
    sec = rounded([(-0.0130, 0.010), (0.0130, 0.010), (0.0130, 0.060), (0.0080, 0.072), (-0.0080, 0.072), (-0.0130, 0.060)],
                  [0.002, 0.002, 0.003, 0.003, 0.003, 0.003])
    bar = ext_yz("barrel_slab", sec, 0.046, 0.215)
    bc = [cyl("bore", 0.0068, 0.04, 0.23, "X", 0, Z, segs=24),
          box("nose_ch", (0.215, 0, 0.010), (0.024, 0.04, 0.024), rot=[("Y", 40)]),
          box("nose_top", (0.215, 0, 0.072), (0.012, 0.04, 0.012), rot=[("Y", 45)])]
    bc += array(lambda i: rbox("rib_vent", (0.072, 0, 0.072), (0.034, 0.0055, 0.012), 0.0027, axis="Z"), 4, (0.038, 0, 0))
    for s in (-1, 1):
        bc.append(rbox("bar_line", (0.130, s * 0.013, 0.024), (0.150, 0.003, 0.0022), 0.001))
        bc.append(rbox("bar_port", (0.200, s * 0.013, 0.054), (0.010, 0.010, 0.005), 0.002))
    cut(bar, bc)
    finish(bar, B, M["cerakote"], bevel=0.0012)
    crown = cyl("crown", 0.0098, 0.209, 0.2165, "X", 0, Z, segs=28)
    cut(crown, [cyl("crown_in", 0.0068, 0.20, 0.23, "X", 0, Z, segs=24)])
    finish(crown, T, M["steel"], bevel=0.0005)
    armour_plate(M, [(0.060, 0.030), (0.180, 0.030), (0.192, 0.042), (0.180, 0.054), (0.060, 0.054)], 0.013, thick=0.0018,
                 corners=[(0.066, 0.036), (0.066, 0.048), (0.174, 0.036)], both=True, bevel=0.0006, panel_line=False)
    stripe(M, 0.120, 0.042, 0.0152, w=0.040, h=0.005)
    chevrons(M, 0.138, 0.042, 0.0152, n=3, size=0.008)
    finish(rbox("glow_strip", (0.130, 0, 0.0725), (0.140, 0.0016, 0.0012), 0.0006, axis="Z"), G, M["glow"], bevel=0.0)
    # ejector shroud lug under the barrel
    lug = ext_xz("lug", rounded([(0.046, 0.012), (0.150, 0.012), (0.140, 0.000), (0.052, 0.000)], 0.003), -0.010, 0.010)
    finish(lug, B, M["cerakote"], bevel=0.0010)

    # ---- sights
    rs = rbox("rear_sight", (-0.060, 0, 0.0785), (0.014, 0.022, 0.009), 0.002, axis="X")
    cut(rs, [box("rs_notch", (-0.060, 0, 0.083), (0.02, 0.0045, 0.008))])
    finish(rs, T, M["steel"], bevel=0.0004)
    finish(rbox("front_sight", (0.200, 0, 0.0775), (0.012, 0.0045, 0.010), 0.0015, axis="Y"), T, M["steel"], bevel=0.0003)
    for y in (-0.0068, 0.0068):
        finish(cyl("dot", 0.0013, -0.0675, -0.0668, "X", y, 0.080, segs=10), G, M["glow"], bevel=0.0)
    finish(cyl("dot", 0.0013, 0.1938, 0.1944, "X", 0, 0.080, segs=10), G, M["glow"], bevel=0.0)

    # ---- hammer, latch, crane screws
    hm = ext_xz("hammer", rounded([(-0.066, 0.060), (-0.060, 0.074), (-0.070, 0.090), (-0.086, 0.094), (-0.090, 0.088), (-0.076, 0.080), (-0.074, 0.056)],
                                  [0.002, 0.003, 0.004, 0.003, 0.003, 0.004, 0.002]), -0.0045, 0.0045)
    cut(hm, fine(array(lambda i: box("hm_knurl", (-0.084, 0, 0.094), (0.0012, 0.02, 0.004), rot=[("Y", 30)]), 4, (0.003, 0, -0.0012))))
    finish(hm, T, M["steel"], bevel=0.0005)
    latch = rbox("cyl_latch", (-0.040, 0.0140, 0.052), (0.016, 0.003, 0.008), 0.002)
    cut(latch, fine(array(lambda i: box("lt_k", (-0.046, 0.0155, 0.052), (0.0012, 0.003, 0.01)), 5, (0.003, 0, 0))))
    finish(latch, T, M["steel"], bevel=0.0004)
    for x, z in ((-0.050, 0.064), (0.044, 0.064), (-0.050, 0.014)):
        hex_screw("frame_screw", (x, 0.0135, z), "Y", 1, T, M["steel"], r=0.0022)
    pin("pin", 0.044, 0.005, 0.027, T, M["steel"], r=0.0022)

    # ---- trigger guard + trigger
    tg = ext_xz("guard", rounded([(-0.040, 0.002), (0.030, 0.002), (0.030, -0.006), (0.010, -0.034), (-0.034, -0.034), (-0.044, -0.020)],
                                 [0.0, 0.0, 0.006, 0.012, 0.010, 0.006]), -0.0050, 0.0050)
    cut(tg, [ext_xz("guard_in", rounded([(-0.032, 0.002), (0.020, 0.002), (0.004, -0.027), (-0.028, -0.027), (-0.036, -0.018)],
                                        [0.0, 0.004, 0.008, 0.008, 0.004]), -0.02, 0.02)])
    finish(tg, B, M["cerakote"], bevel=0.0008)
    trig = ext_xz("trigger", rounded([(-0.010, 0.002), (-0.002, 0.002), (-0.002, -0.010), (-0.006, -0.020), (-0.012, -0.022), (-0.012, -0.016), (-0.008, -0.008)], 0.0016),
                  -0.0030, 0.0030)
    finish(trig, T, M["steel"], bevel=0.0004)

    # ---- deep curved grip with butt cap
    gp = [(-0.040, 0.004), (-0.062, 0.012), (-0.076, 0.032), (-0.084, 0.020), (-0.096, -0.020), (-0.110, -0.064), (-0.118, -0.098), (-0.112, -0.108),
          (-0.074, -0.110), (-0.066, -0.098), (-0.062, -0.064), (-0.052, -0.030), (-0.040, -0.016)]
    grip = ext_xz("grip", rounded(gp, [0.002, 0.008, 0.006, 0.008, 0.014, 0.014, 0.008, 0.006, 0.006, 0.008, 0.012, 0.010, 0.004]), -0.0175, 0.0175)
    ribs, pockets = [], []
    for s in (-1, 1):
        for i in range(9):
            t = i / 8
            if abs(-0.012 - 0.080 * t + 0.044) > 0.010:  # keep ribs clear of the medallion
                ribs.append(box("gr_rib", (-0.074 - 0.022 * t, s * 0.0178, -0.012 - 0.080 * t), (0.026, 0.0024, 0.0018), rot=[("Y", -20)]))
        pockets.append(cyl("medallion_pocket", 0.0068, s * 0.0150, s * 0.0200, "Y", -0.078, -0.044, segs=24))
    cut(grip, fine(ribs) + pockets)
    finish(grip, D, M["rubber"], bevel=0.0045, segs=4 if high() else 2, angle=35)
    for s in (-1, 1):
        md = cyl("medallion", 0.0060, s * 0.0160, s * 0.0185, "Y", -0.078, -0.044, segs=24)
        finish(md, B, M["accent"], bevel=0.0004)
        hex_screw("grip_screw", (-0.078, s * 0.0185, -0.044), "Y", s, T, M["steel"], r=0.0020)
    cap = ext_xz("butt_cap", rounded([(-0.119, -0.098), (-0.112, -0.112), (-0.072, -0.114), (-0.066, -0.100), (-0.074, -0.106), (-0.110, -0.104)], 0.003),
                 -0.0180, 0.0180)
    finish(cap, B, M["accent"], bevel=0.0008)


# Reload: flick the cylinder out to the left, tip the muzzle up to dump the brass, reload, snap it shut.
RELOAD = {
    "length": 2.2,
    "pivots": {"Gun": (-0.03, 0.0, 0.02), "Cylinder": (0.0, 0.0135, 0.012)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.25, (0, 0, 0.01), (50, -12, 0)), (0.50, (0, 0, 0.0), (55, -20, 0)),
                (0.80, (0, 0, 0.0), (55, -20, 0)), (1.05, (0, 0, 0.0), (55, 8, 0)), (1.50, (0, 0, 0.0), (55, 8, 0)),
                (1.70, (0, 0, 0), (-8, 0, 0)), (1.90, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
        "Cylinder": [(0.0, (0, 0, 0), (0, 0, 0)), (0.15, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0, 0), (-95, 0, 0)),
                     (1.55, (0, 0, 0), (-95, 0, 0)), (1.68, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
    },
}
