"""Terran Directorate - TD Longshot precision rifle.

Bolt-action chassis rifle: armoured receiver, long octagonal free-float handguard,
heavy fluted barrel, big three-port brake, 5-25x scope on rings, folded bipod,
precision stock with adjustable cheek riser and rear monopod.
"""
from terran_kit import *

GAME_ID = "TerranLongshot"  # id in Config.Weapons / mesh names in Roblox
ID = "TDLongshotRifle"
Z = 0.056
DETAILS = [((-0.03, 0, 0.09), (0.5, -1.0, 0.45), 0.6), ((0.93, 0, 0.056), (0.9, -0.8, 0.35), 0.4)]


def build(M):
    rec = ext_xz("receiver", rounded([(-0.165, 0.024), (0.205, 0.024), (0.205, 0.094), (-0.150, 0.094), (-0.165, 0.080)],
                                     [0.003, 0.002, 0.003, 0.006, 0.004]), -0.026, 0.026)
    cut(rec, [box("chamf_l", (0.02, 0.026, 0.094), (0.40, 0.011, 0.011), rot=[("X", 45)]),
              box("chamf_r", (0.02, -0.026, 0.094), (0.40, 0.011, 0.011), rot=[("X", 45)]),
              rbox("eject", (0.040, -0.026, 0.066), (0.070, 0.014, 0.020), 0.003),
              rbox("bolt_track", (-0.070, -0.026, 0.074), (0.110, 0.012, 0.010), 0.004),
              rbox("bolt_notch", (-0.105, -0.026, 0.060), (0.012, 0.012, 0.024), 0.004),
              rbox("well_hole", (0.075, 0, 0.020), (0.0605, 0.0265, 0.04), 0.003, axis="Z")])
    finish(rec, B, M["cerakote"], bevel=0.0022)
    with rig("Bolt"):
        finish(cyl("bolt_body", 0.0095, -0.150, 0.070, "X", -0.0145, 0.068, segs=28), T, M["bright"], bevel=0.0005)
        # bolt handle: stem out to the right, angled down, ball knob
        stem = cyl("bolt_stem", 0.0042, -0.020, -0.070, "Y", -0.105, 0.070, segs=16)
        rotate(stem, 30, "X", (-0.105, -0.020, 0.070))
        finish(stem, T, M["steel"], bevel=0.0004)
        import math as _m
        kx, ky, kz = -0.105, -0.020 - 0.050 * _m.cos(_m.radians(30)), 0.070 - 0.050 * _m.sin(_m.radians(30))
        knob = lathe("bolt_knob", [(ky - 0.012, 0.002), (ky - 0.010, 0.008), (ky - 0.004, 0.0115), (ky + 0.004, 0.0115), (ky + 0.010, 0.008), (ky + 0.012, 0.004)], "Y", kx, kz, segs=28)
        cut(knob, fine([box("kn", (kx, ky, kz), (0.0016, 0.03, 0.03), rot=[("Y", a)]) for a in range(0, 180, 20)]))
        finish(knob, D, M["polymer"], bevel=0.0006)
    armour_plate(M, [(-0.140, 0.030), (-0.020, 0.030), (-0.010, 0.040), (-0.010, 0.084), (-0.130, 0.084), (-0.140, 0.074)], 0.026,
                 corners=[(-0.133, 0.036), (-0.017, 0.036), (-0.017, 0.078), (-0.133, 0.078)], both=False)
    chevrons(M, -0.115, 0.058, 0.0292, n=4, both=False)
    rail(M, -0.150, 0.600, 0.094)
    for x in (-0.150, 0.190):
        pin("pin", x, 0.034, 0.054, T, M["steel"])

    # lower: magwell, trigger, grip
    lo = ext_xz("lower", rounded([(-0.150, 0.026), (0.180, 0.026), (0.180, 0.010), (0.110, -0.010), (0.040, -0.010), (-0.090, -0.010), (-0.130, 0.004)],
                                 [0.003, 0.003, 0.006, 0.004, 0.0, 0.004, 0.006]), -0.0235, 0.0235)
    cut(lo, [rbox("well_hole2", (0.075, 0, 0.010), (0.0605, 0.0265, 0.05), 0.003, axis="Z")] +
        [rbox("lo_relief", (-0.045, s * 0.0235, 0.010), (0.080, 0.003, 0.010), 0.003) for s in (-1, 1)])
    finish(lo, B, M["cerakote"], bevel=0.0018)
    with rig("Mag"):
        box_mag(M, 0.046, 0.022, depth=0.058, length=0.072, curve=0.0, width=0.025, witness=2)
    pistol_grip(M, -0.008, -0.009)
    trigger_group(M, 0.034, -0.009)

    # handguard
    hg = ext_yz("handguard", rounded([(-0.022, 0.006), (0.022, 0.006), (0.031, 0.018), (0.031, 0.082), (0.024, 0.094),
                                      (-0.024, 0.094), (-0.031, 0.082), (-0.031, 0.018)], 0.003), 0.205, 0.640)
    hc = [cyl("hg_bore", 0.0215, 0.2, 0.65, "X", 0, Z, segs=40)]
    for side in (-1, 1):
        hc += array(lambda i: rbox("mlok", (0.245, side * 0.031, 0.050), (0.040, 0.030, 0.0078), 0.0037), 6, (0.064, 0, 0))
        hc += array(lambda i: ext_xz("tri", rounded([(0.258, 0.072), (0.290, 0.072), (0.274, 0.084)], 0.002), side * 0.020, side * 0.040), 6, (0.064, 0, 0))
    hc += array(lambda i: rbox("mlok_b", (0.262, 0, 0.006), (0.040, 0.0078, 0.03), 0.0037, axis="Z"), 5, (0.080, 0, 0))
    hc.append(box("hg_ch", (0.645, 0, 0.006), (0.02, 0.08, 0.02), rot=[("Y", 45)]))
    cut(hg, hc)
    finish(hg, B, M["cerakote"], bevel=0.0020)
    for side in (-1, 1):
        for x in (0.220, 0.620):
            hex_screw("hg_screw", (x, side * 0.031, 0.024), "Y", side, T, M["steel"], r=0.003)
    stripe(M, 0.630, 0.050, 0.0312, w=0.008, h=0.050)
    qd_socket(M, 0.600, 0.032, 0.031, side=1)

    barrel(M, 0.18, 0.925, 0.0138, Z, flutes=(0.660, 0.880))
    brake(M, 0.920, 0.080, 0.0205, Z, ports=3)

    # folded bipod under the handguard front
    hinge = rbox("bp_hinge", (0.585, 0, -0.004), (0.030, 0.030, 0.014), 0.004, axis="Y")
    finish(hinge, T, M["steel"], bevel=0.0008)
    for s in (-1, 1):
        leg = cyl("bp_leg", 0.0055, 0.575, 0.395, "X", s * 0.011, -0.010, segs=20)
        finish(leg, T, M["steel"], bevel=0.0004)
        inner = cyl("bp_leg_in", 0.0042, 0.400, 0.360, "X", s * 0.011, -0.010, segs=16)
        finish(inner, T, M["bright"], bevel=0.0)
        foot = rbox("bp_foot", (0.352, s * 0.011, -0.010), (0.016, 0.012, 0.012), 0.004, axis="Y")
        finish(foot, D, M["rubber"], bevel=0.0008)
        clamp = cyl("bp_clamp", 0.0068, 0.470, 0.482, "X", s * 0.011, -0.010, segs=20)
        finish(clamp, B, M["accent"], bevel=0.0004)

    scope(M, -0.120, 0.250, 0.150, rail_z=0.1035)

    # precision stock: skeleton chassis with cheek riser + monopod
    sk = rounded([(-0.160, 0.090), (-0.480, 0.098), (-0.498, 0.094), (-0.500, -0.066), (-0.484, -0.074), (-0.400, -0.070),
                  (-0.330, -0.040), (-0.240, -0.030), (-0.175, -0.012), (-0.160, 0.010)],
                 [0.004, 0.006, 0.004, 0.004, 0.006, 0.020, 0.020, 0.020, 0.010, 0.004])
    st = ext_xz("stock", sk, -0.0215, 0.0215)
    sc = [ext_xz("win1", rounded([(-0.200, 0.060), (-0.300, 0.064), (-0.300, -0.010), (-0.240, -0.014), (-0.200, 0.000)], 0.008), -0.04, 0.04),
          ext_xz("win2", rounded([(-0.320, 0.064), (-0.440, 0.068), (-0.440, -0.044), (-0.380, -0.050), (-0.320, -0.025)], 0.008), -0.04, 0.04)]
    for s in (-1, 1):
        sc.append(rbox("st_rel", (-0.330, s * 0.0215, 0.082), (0.300, 0.003, 0.008), 0.003))
    cut(st, sc)
    finish(st, B, M["cerakote"], bevel=0.0022)
    riser = rbox("cheek_riser", (-0.390, 0, 0.112), (0.150, 0.034, 0.016), [0.004, 0.004, 0.008, 0.008], axis="Y")
    finish(riser, D, M["polymer"], bevel=0.0024)
    for x in (-0.350, -0.430):
        finish(cyl("riser_post", 0.0045, 0.098, 0.106, "Z", x, 0, segs=16), T, M["bright"], bevel=0.0)
    knob = cyl("riser_knob", 0.0075, 0.0215, 0.032, "Y", -0.390, 0.090, segs=24)
    cut(knob, fine([box("rk", (-0.390, 0.032, 0.090), (0.0016, 0.004, 0.02), rot=[("Y", a)]) for a in range(0, 180, 30)]))
    finish(knob, T, M["steel"], bevel=0.0005)
    buttpad(M, -0.498, 0.096, -0.072, width=0.044)
    mono = cyl("monopod", 0.0075, -0.074, -0.110, "Z", -0.440, 0, segs=20)
    finish(mono, T, M["steel"], bevel=0.0004)
    finish(cyl("mono_foot", 0.011, -0.110, -0.118, "Z", -0.440, 0, segs=24), D, M["rubber"], bevel=0.0008)
    finish(cyl("mono_wheel", 0.012, -0.086, -0.094, "Z", -0.440, 0, segs=28), B, M["accent"], bevel=0.0006)
    stripe(M, -0.470, 0.010, 0.0217, w=0.010, h=0.060)
    qd_socket(M, -0.470, 0.070, 0.0215)


# Reload: lift and draw the bolt, swap the mag, run the bolt home. (seconds / metres / degrees)
RELOAD = {
    "length": 2.6,
    "pivots": {"Gun": (0.0, 0.0, 0.02), "Bolt": (-0.105, -0.0145, 0.068), "Mag": (0.075, 0.0, -0.020)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.25, (0, 0, -0.01), (14, -4, 0)), (2.10, (0, 0, -0.01), (14, -4, 0)),
                (2.35, (0, 0, 0), (0, 0, 0)), (2.6, (0, 0, 0), (0, 0, 0))],
        "Bolt": [(0.0, (0, 0, 0), (0, 0, 0)), (0.15, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0, 0), (-60, 0, 0)),
                 (0.48, (-0.075, 0, 0), (-60, 0, 0)), (1.75, (-0.075, 0, 0), (-60, 0, 0)), (1.92, (0, 0, 0), (-60, 0, 0)),
                 (2.05, (0, 0, 0), (0, 0, 0)), (2.6, (0, 0, 0), (0, 0, 0))],
        "Mag": [(0.0, (0, 0, 0), (0, 0, 0)), (0.55, (0, 0, 0), (0, 0, 0)), (0.80, (0.005, 0, -0.18), (0, 10, 0)),
                (0.85, (0.005, 0, -0.20), (0, 10, 0), 0.0), (1.05, (0, 0, -0.14), (0, 0, 0), 0.0), (1.10, (0, 0, -0.14), (0, 0, 0)),
                (1.40, (0, 0, -0.01), (0, 0, 0)), (1.50, (0, 0, 0), (0, 0, 0)), (2.6, (0, 0, 0), (0, 0, 0))],
    },
}
