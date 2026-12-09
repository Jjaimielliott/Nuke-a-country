"""Terran Directorate - TD Hammer combat shotgun.

Wide armoured receiver, under-barrel tube magazine with a ribbed pump, ventilated
heat shield, side-saddle carrying six red shells, breaching choke with teeth.
"""
from terran_kit import *

GAME_ID = "TerranHammer"  # id in Config.Weapons / mesh names in Roblox
ID = "TDHammerShotgun"
Z = 0.056
DETAILS = [((0.0, 0, 0.05), (0.5, -1.0, 0.45), 0.55), ((0.0, 0.03, 0.05), (0.4, 1.0, 0.4), 0.5)]


def build(M):
    rec = ext_xz("receiver", rounded([(-0.125, 0.010), (0.128, 0.010), (0.128, 0.088), (-0.110, 0.088), (-0.125, 0.074)],
                                     [0.004, 0.003, 0.004, 0.008, 0.004]), -0.029, 0.029)
    cut(rec, [box("chamf_l", (0.0, 0.029, 0.088), (0.30, 0.012, 0.012), rot=[("X", 45)]),
              box("chamf_r", (0.0, -0.029, 0.088), (0.30, 0.012, 0.012), rot=[("X", 45)]),
              rbox("eject", (0.040, -0.029, 0.060), (0.064, 0.016, 0.026), 0.004),
              rbox("load_port", (0.040, 0, 0.010), (0.070, 0.030, 0.014), 0.005, axis="Z")] +
        [rbox("rec_relief", (-0.030, s * 0.029, 0.030), (0.130, 0.003, 0.016), 0.004) for s in (-1, 1)])
    finish(rec, B, M["cerakote"], bevel=0.0022)
    finish(cyl("bolt", 0.010, 0.010, 0.070, "X", -0.014, 0.060, segs=28), T, M["steel"], bevel=0.0005)
    finish(rbox("elevator", (0.040, 0, 0.016), (0.064, 0.026, 0.004), 0.002, axis="Z"), T, M["steel"], bevel=0.0004)
    armour_plate(M, [(-0.110, 0.040), (-0.010, 0.040), (0.000, 0.050), (0.000, 0.080), (-0.098, 0.080), (-0.110, 0.070)], 0.029, thick=0.0032,
                 corners=[(-0.103, 0.046), (-0.007, 0.046), (-0.007, 0.074)], both=False)
    chevrons(M, -0.090, 0.060, 0.0322, n=3, both=False)
    for x in (-0.115, 0.118):
        pin("pin", x, 0.022, 0.058, T, M["steel"], r=0.0032)
    rail(M, -0.100, 0.060, 0.088)
    # ghost-ring rear sight + front blade
    gr = rbox("ghost_base", (-0.070, 0, 0.1005), (0.020, 0.024, 0.006), 0.002, axis="Y")
    ring = cyl("ghost", 0.0085, -0.072, -0.066, "X", 0, 0.112, segs=28)
    cut(ring, [cyl("ghost_hole", 0.0045, -0.08, -0.06, "X", 0, 0.112, segs=20)])
    unite(gr, [ring, box("ghost_post", (-0.069, 0, 0.104), (0.006, 0.006, 0.008))])
    finish(gr, T, M["steel"], bevel=0.0005)

    # barrel, heat shield, choke
    barrel(M, 0.10, 0.560, 0.0135, Z)
    hs = ext_yz("heatshield", rounded([(-0.0195, Z - 0.004), (-0.0155, Z - 0.004), (-0.0155, Z + 0.012), (-0.009, Z + 0.0175), (0.009, Z + 0.0175),
                                       (0.0155, Z + 0.012), (0.0155, Z - 0.004), (0.0195, Z - 0.004), (0.0195, Z + 0.014), (0.011, Z + 0.0215),
                                       (-0.011, Z + 0.0215), (-0.0195, Z + 0.014)], 0.002), 0.140, 0.520)
    hcut = []
    for k in range(-1, 2):
        hcut += array(lambda i: cyl("hs_hole", 0.0042, Z, Z + 0.04, "Z", 0.160, k * 0.0105, segs=16), 12, (0.030, 0, 0))
    cut(hs, hcut)
    finish(hs, B, M["armour"], bevel=0.0008)
    finish(rbox("front_blade", (0.505, 0, Z + 0.027), (0.012, 0.004, 0.012), 0.002, axis="Y"), T, M["steel"], bevel=0.0004)
    finish(cyl("blade_dot", 0.0013, 0.4985, 0.4992, "X", 0, Z + 0.029, segs=10), G, M["glow"], bevel=0.0)
    brake(M, 0.556, 0.052, 0.0175, Z, ports=2, comp=False)

    # tube mag, cap, pump
    TZ = 0.020
    finish(cyl("tube", 0.0150, 0.100, 0.505, "X", 0, TZ, segs=32), B, M["cerakote"], bevel=0.0005)
    cap = lathe("tube_cap", [(0.500, 0.016), (0.504, 0.0172), (0.522, 0.0172), (0.527, 0.0145)], "X", 0, TZ, segs=32)
    cut(cap, fine([box("cap_k", (0.513, 0, TZ), (0.012, 0.04, 0.0016), rot=[("X", a)]) for a in range(0, 180, 20)]))
    finish(cap, T, M["steel"], bevel=0.0005)
    clamp = rbox("barrel_clamp", (0.470, 0, (TZ + Z) / 2), (0.016, 0.030, Z - TZ + 0.034), 0.006, axis="X")
    cut(clamp, [cyl("cl_b", 0.0137, 0.45, 0.49, "X", 0, Z, segs=32), cyl("cl_t", 0.0152, 0.45, 0.49, "X", 0, TZ, segs=32)])
    finish(clamp, T, M["steel"], bevel=0.0007)
    hex_screw("clamp_screw", (0.470, -0.015, (TZ + Z) / 2), "Y", -1, T, M["steel"], r=0.003)
    with rig("Pump"):
        pump = ext_yz("pump", rounded([(-0.024, TZ - 0.022), (0.024, TZ - 0.022), (0.029, TZ - 0.012), (0.029, TZ + 0.018), (0.022, TZ + 0.026),
                                       (-0.022, TZ + 0.026), (-0.029, TZ + 0.018), (-0.029, TZ - 0.012)], 0.004), 0.210, 0.370)
        pc = [cyl("pump_bore", 0.0152, 0.2, 0.38, "X", 0, TZ, segs=32)]
        for k in range(9):
            x = 0.228 + k * 0.0155
            pc += [rbox("rib_l", (x, 0.029, TZ), (0.0055, 0.006, 0.030), 0.0025), rbox("rib_r", (x, -0.029, TZ), (0.0055, 0.006, 0.030), 0.0025),
                   rbox("rib_b", (x, 0, TZ - 0.022), (0.0055, 0.034, 0.006), 0.0025, axis="Z")]
        cut(pump, pc)
        finish(pump, D, M["polymer"], bevel=0.0018)
        stripe(M, 0.214, TZ, 0.0292, w=0.006, h=0.030)

    # side saddle (left) with six shells, base-down / base-up alternating
    saddle = rbox("saddle", (-0.012, 0.0335, 0.050), (0.150, 0.006, 0.046), 0.004)
    finish(saddle, B, M["armour"], bevel=0.0009)
    for i in range(6):
        x = -0.066 + i * 0.0215
        up = i % 2 == 0
        hz0, hz1 = (0.030, 0.078) if up else (0.022, 0.070)
        with rig("Shell" if i == 5 else None):  # the front shell is the one that gets loaded
            finish(cyl("hull", 0.0105, hz0, hz1, "Z", x, 0.0475, segs=28), D, M["shell"], bevel=0.0006)
            bz = (hz0 - 0.009, hz0 + 0.002) if up else (hz1 - 0.002, hz1 + 0.009)
            b = cyl("base", 0.0110, bz[0], bz[1], "Z", x, 0.0475, segs=28)
            finish(b, T, M["brass"], bevel=0.0006)
    for x in (-0.080, 0.056):
        hex_screw("saddle_screw", (x, 0.0365, 0.050), "Y", 1, T, M["steel"], r=0.0028)
    for x in (-0.077, -0.034, 0.010, 0.053):
        band = rbox("shell_band", (x + 0.0107, 0.0365, 0.050), (0.0035, 0.002, 0.040), 0.001)
        finish(band, T, M["steel"], bevel=0.0)

    # grip, trigger, stock
    pistol_grip(M, -0.012, 0.010, width=0.034)
    trigger_group(M, 0.036, 0.010)
    stock_adjustable(M, -0.125, 0.064)


# Reload: roll the gun to show the loading port, feed two shells from the side-saddle, rack the pump.
RELOAD = {
    "length": 2.4,
    "pivots": {"Gun": (0.0, 0.0, 0.02), "Shell": (0.0415, 0.0475, 0.046), "Pump": (0.290, 0.0, 0.020)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.25, (0, 0, -0.01), (-30, -6, 0)), (1.50, (0, 0, -0.01), (-30, -6, 0)),
                (1.70, (0, 0, 0), (0, 0, 0)), (1.95, (0.008, 0, 0.004), (0, -3, 0)), (2.15, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
        "Shell": [(0.0, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0, 0), (0, 0, 0)), (0.50, (0, -0.050, -0.060), (0, 90, 0)),
                  (0.65, (0.040, -0.0475, -0.045), (0, 90, 0)), (0.70, (0.060, -0.0475, -0.045), (0, 90, 0), 0.0),
                  (0.75, (0, 0, 0), (0, 0, 0), 0.0), (0.85, (0, 0, 0), (0, 0, 0)),
                  (1.05, (0, -0.050, -0.060), (0, 90, 0)), (1.20, (0.040, -0.0475, -0.045), (0, 90, 0)),
                  (1.25, (0.060, -0.0475, -0.045), (0, 90, 0), 0.0), (1.30, (0, 0, 0), (0, 0, 0), 0.0),
                  (1.45, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
        "Pump": [(0.0, (0, 0, 0), (0, 0, 0)), (1.70, (0, 0, 0), (0, 0, 0)), (1.85, (-0.075, 0, 0), (0, 0, 0)),
                 (2.00, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
    },
}
