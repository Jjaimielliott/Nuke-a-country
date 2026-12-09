"""Terran Directorate - TD Bastion heavy rocket launcher (v2).

Top-heavy layout: fat ribbed launch tube with a flared, bladed muzzle up front, a long
slim exhaust barrel running back over the shoulder, a big armoured hood over the
breech, a side-mounted twin-lens targeting box, and a thumbhole stock body underneath.
(v1 is preserved in prototypes/td_bastion_v1.py.bak)
"""
from terran_kit import *

GAME_ID = "TerranBastion"  # id in Config.Weapons / mesh names in Roblox
ID = "TDBastionLauncher"
Z = 0.120   # tube axis
R = 0.060   # front tube radius
DETAILS = [((0.45, 0, 0.12), (0.9, -0.7, 0.35), 0.40), ((0.02, 0.06, 0.17), (-0.4, 1.0, 0.5), 0.45)]


def build(M):
    # ---- front launch tube: ribbed, with hazard bands
    tube = cyl("tube", R, 0.080, 0.450, "X", 0, Z, segs=56)
    tc = [cyl("tube_bore", R - 0.008, 0.07, 0.46, "X", 0, Z, segs=48)]
    for k in range(10):
        a = math.radians(k * 36 + 18)
        tc.append(rbox("rib_groove", (0.285, R * math.cos(a), Z + R * math.sin(a)), (0.250, 0.006, 0.006), 0.0025, axis="X"))
    cut(tube, tc)
    finish(tube, B, M["cerakote"], bevel=0.0012)
    for x in (0.130, 0.420):
        ring = cyl("tube_ring", R + 0.0045, x - 0.010, x + 0.010, "X", 0, Z, segs=56)
        cut(ring, [cyl("tr_in", R - 0.004, x - 0.02, x + 0.02, "X", 0, Z, segs=48)])
        finish(ring, T, M["steel"], bevel=0.0010)
    band = cyl("hazard", R + 0.0016, 0.370, 0.400, "X", 0, Z, segs=56)
    cut(band, [cyl("hz_in", R - 0.004, 0.36, 0.41, "X", 0, Z, segs=48)])
    finish(band, B, M["accent"], bevel=0.0005)

    # ---- flared muzzle with four swept blades
    muz = lathe("muzzle", [(0.432, R + 0.002), (0.446, R + 0.010), (0.500, R + 0.016), (0.528, R + 0.022), (0.534, R + 0.018)], "X", 0, Z, segs=56)
    cut(muz, [lathe("muz_in", [(0.42, R - 0.006), (0.500, R - 0.002), (0.545, R + 0.010)], "X", 0, Z, segs=48)])
    finish(muz, T, M["steel"], bevel=0.0012)
    for k in range(4):
        blade = ext_xz("muz_blade", rounded([(0.440, R + 0.006), (0.500, R + 0.012), (0.536, R + 0.034), (0.520, R + 0.038), (0.470, R + 0.020), (0.440, R + 0.014)],
                                            [0.002, 0.004, 0.003, 0.003, 0.006, 0.002]), -0.0035, 0.0035)
        move(blade, (0, 0, Z))
        rotate(blade, 45 + k * 90, "X", (0, 0, Z))
        finish(blade, B, M["armour"], bevel=0.0010)
    with rig("Rocket"):
        war = lathe("warhead", [(0.330, R - 0.012), (0.420, R - 0.012), (0.470, 0.030), (0.496, 0.012), (0.504, 0.0)], "X", 0, Z, segs=48)
        finish(war, D, M["olive"], bevel=0.0010)
        finish(cyl("war_band", R - 0.0115, 0.418, 0.426, "X", 0, Z, segs=48), B, M["accent"], bevel=0.0003)

    # ---- breech housing joining tube, hood and body
    hous = rbox("housing", (-0.040, 0, Z - 0.008), (0.250, 0.128, 0.118), [0.010, 0.010, 0.016, 0.016], axis="X")
    hc = [cyl("hous_bore", R - 0.004, -0.20, 0.12, "X", 0, Z, segs=48)]
    for s in (-1, 1):
        hc += fine(array(lambda i: rbox("hous_vent", (-0.130, s * 0.064, Z - 0.035), (0.010, 0.010, 0.040), 0.003), 5, (0.016, 0, 0)))
        hc.append(rbox("hous_panel", (0.020, s * 0.064, Z - 0.030), (0.110, 0.004, 0.0025), 0.001))
    cut(hous, hc)
    finish(hous, B, M["cerakote"], bevel=0.0020)

    # ---- armoured hood over the breech
    with rig("Hood"):
        hood_pts = [(-0.210, 0.160), (0.190, 0.160), (0.236, 0.176), (0.214, 0.210), (0.120, 0.228), (-0.120, 0.230), (-0.196, 0.214), (-0.226, 0.186)]
        hood = ext_xz("hood", rounded(hood_pts, [0.006, 0.010, 0.014, 0.020, 0.020, 0.020, 0.014, 0.010]), -0.060, 0.060)
        hdc = [rbox("hood_channel", (-0.010, 0, 0.230), (0.250, 0.030, 0.012), 0.004, axis="Z")]
        for s in (-1, 1):
            hdc.append(box("hood_chamf", (0.0, s * 0.060, 0.226), (0.50, 0.016, 0.016), rot=[("X", 45)]))
            hdc += fine(array(lambda i: rbox("hood_slot", (-0.150, s * 0.060, 0.192), (0.040, 0.006, 0.0045), 0.002), 3, (0, 0, -0.010)))
        cut(hood, hdc)
        finish(hood, B, M["armour"], bevel=0.0024)
        spine = rbox("hood_spine", (-0.010, 0, 0.226), (0.230, 0.020, 0.010), 0.003, axis="X")
        finish(spine, T, M["steel"], bevel=0.0008)
        finish(rbox("hood_glow", (-0.010, 0, 0.2315), (0.180, 0.004, 0.002), 0.001, axis="Z"), G, M["glow"], bevel=0.0)
        armour_plate(M, [(-0.080, 0.170), (0.150, 0.170), (0.180, 0.186), (0.150, 0.204), (-0.080, 0.204)], 0.060, thick=0.0025,
                     corners=[(-0.072, 0.178), (-0.072, 0.196), (0.142, 0.178)], both=True, bevel=0.0008)
        chevrons(M, -0.050, 0.187, 0.0628, n=4, size=0.012)
        for x in (-0.180, 0.170):
            for s in (-1, 1):
                hex_screw("hood_bolt", (x, s * 0.060, 0.174), "Y", s, T, M["steel"], r=0.0032)
        stripe(M, 0.205, 0.186, 0.0602, w=0.010, h=0.024)

    # ---- slim exhaust barrel out the back
    rear = cyl("rear_barrel", 0.032, -0.640, -0.150, "X", 0, Z, segs=40)
    cut(rear, [cyl("rb_bore", 0.025, -0.66, -0.14, "X", 0, Z, segs=36)] +
        fine([box("rb_flute", (-0.420, 0.032 * math.cos(math.radians(a)), Z + 0.032 * math.sin(math.radians(a))), (0.30, 0.004, 0.004), rot=[("X", a)])
              for a in range(0, 360, 45)]))
    finish(rear, D, M["polymer"], bevel=0.0008)
    for x in (-0.230, -0.560):
        finish(cyl("rb_band", 0.036, x - 0.010, x + 0.010, "X", 0, Z, segs=40), T, M["steel"], bevel=0.0008)
    finish(cyl("rb_hazard", 0.0335, -0.300, -0.285, "X", 0, Z, segs=40), B, M["accent"], bevel=0.0003)
    cap = lathe("exhaust_cap", [(-0.620, 0.034), (-0.650, 0.038), (-0.676, 0.046), (-0.682, 0.043)], "X", 0, Z, segs=40)
    cut(cap, [lathe("cap_in", [(-0.61, 0.026), (-0.650, 0.030), (-0.690, 0.040)], "X", 0, Z, segs=36)])
    finish(cap, T, M["steel"], bevel=0.0008)

    # ---- body underneath: forward rail, trigger, grip, thumbhole stock
    body = ext_xz("body", rounded([(0.300, 0.082), (0.300, 0.058), (0.262, 0.030), (0.030, 0.030), (-0.020, 0.030), (-0.060, 0.082)],
                                  [0.006, 0.010, 0.008, 0.0, 0.0, 0.004]), -0.034, 0.034)
    cut(body, fine(array(lambda i: box("body_groove", (0.120, 0, 0.030), (0.004, 0.08, 0.006)), 8, (0.018, 0, 0))) +
        [rbox("body_line", (0.150, s * 0.034, 0.050), (0.200, 0.003, 0.0025), 0.001) for s in (-1, 1)])
    finish(body, B, M["cerakote"], bevel=0.0020)
    trigger_group(M, 0.030, 0.030, width=0.012)
    pistol_grip(M, -0.026, 0.030, width=0.034)
    st = ext_xz("stock", rounded([(-0.050, 0.086), (-0.380, 0.086), (-0.392, 0.070), (-0.392, -0.010), (-0.330, -0.088), (-0.118, -0.098),
                                  (-0.100, -0.080), (-0.080, 0.030), (-0.050, 0.040)],
                                 [0.004, 0.008, 0.006, 0.010, 0.020, 0.010, 0.008, 0.006, 0.004]), -0.030, 0.030)
    cut(st, [ext_xz("thumbhole", rounded([(-0.125, 0.038), (-0.300, 0.038), (-0.300, 0.000), (-0.262, -0.056), (-0.140, -0.064), (-0.118, -0.040)],
                                         [0.010, 0.014, 0.014, 0.020, 0.014, 0.010]), -0.05, 0.05),
             cyl("st_barrel_channel", 0.034, -0.40, -0.04, "X", 0, Z, segs=40)] +
        [rbox("st_relief", (-0.340, s * 0.030, 0.030), (0.060, 0.004, 0.060), 0.008) for s in (-1, 1)])
    finish(st, B, M["cerakote"], bevel=0.0024)
    buttpad(M, -0.392, 0.084, -0.006, width=0.054)
    stripe(M, -0.200, 0.064, 0.0302, w=0.050, h=0.008)
    qd_socket(M, -0.360, 0.040, 0.030)
    for x, z in ((-0.080, 0.070), (-0.300, 0.070), (-0.230, -0.074)):
        for s in (-1, 1):
            hex_screw("st_bolt", (x, s * 0.030, z), "Y", s, T, M["steel"], r=0.0028)

    # ---- side targeting box (left), twin forward lenses, rear screen
    arm = rbox("tu_arm", (0.040, 0.072, Z + 0.024), (0.050, 0.024, 0.020), 0.004, axis="X")
    finish(arm, B, M["cerakote"], bevel=0.0010)
    tu = rbox("tu_body", (0.035, 0.096, Z + 0.020), (0.120, 0.040, 0.076), 0.008, axis="X")
    cut(tu, [cyl("lens_pocket_a", 0.013, 0.088, 0.100, "X", 0.096, Z + 0.038, segs=28),
             cyl("lens_pocket_b", 0.010, 0.088, 0.100, "X", 0.096, Z + 0.004, segs=24),
             rbox("tu_screen_pocket", (-0.0255, 0.096, Z + 0.022), (0.006, 0.030, 0.044), 0.003, axis="X")] +
        fine(array(lambda i: box("tu_rib", (-0.005, 0.1165, Z + 0.020), (0.004, 0.004, 0.050)), 6, (0.010, 0, 0))))
    finish(tu, B, M["cerakote"], bevel=0.0016)
    for (zz, rr) in ((Z + 0.038, 0.0115), (Z + 0.004, 0.0088)):
        finish(cyl("tu_lens", rr, 0.090, 0.093, "X", 0.096, zz, segs=28), D, M["glass"], bevel=0.0)
        ring = cyl("tu_lens_ring", rr + 0.0035, 0.093, 0.098, "X", 0.096, zz, segs=28)
        cut(ring, [cyl("lr_in", rr, 0.09, 0.10, "X", 0.096, zz, segs=28)])
        finish(ring, T, M["steel"], bevel=0.0004)
    finish(rbox("tu_screen", (-0.0225, 0.096, Z + 0.022), (0.002, 0.026, 0.040), 0.002, axis="X"), G, M["glow"], bevel=0.0)
    visor = rbox("tu_visor", (-0.034, 0.096, Z + 0.024), (0.014, 0.046, 0.056), 0.005, axis="X")
    cut(visor, [rbox("visor_in", (-0.036, 0.096, Z + 0.022), (0.03, 0.034, 0.046), 0.004, axis="X")])
    finish(visor, D, M["rubber"], bevel=0.0010)
    for xs in (-0.010, 0.080):
        hex_screw("tu_screw", (xs, 0.116, Z + 0.050), "Y", 1, T, M["steel"], r=0.0026)
    stripe(M, 0.060, Z - 0.008, 0.1162, w=0.040, h=0.006, both=False)

    # ---- flip sights on the hood
    with rig("Hood"):
        rs = rbox("rear_sight", (-0.190, 0, 0.226), (0.010, 0.026, 0.020), 0.002, axis="X")
        cut(rs, [box("rs_notch", (-0.190, 0, 0.236), (0.02, 0.006, 0.012))])
        finish(rs, T, M["steel"], bevel=0.0005)
        finish(rbox("front_sight", (0.200, 0, 0.214), (0.008, 0.006, 0.024), 0.002, axis="Y"), T, M["steel"], bevel=0.0005)
        finish(cyl("fs_dot", 0.0018, 0.1955, 0.1962, "X", 0, 0.222, segs=10), G, M["glow"], bevel=0.0)


# Reload: the armoured hood swings open, a fresh rocket drops into the breech and is rammed forward, hood slams shut.
RELOAD = {
    "length": 2.8,
    "pivots": {"Gun": (-0.03, 0.0, 0.03), "Hood": (-0.210, 0.0, 0.160), "Rocket": (0.420, 0.0, 0.120)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.25, (0, 0, -0.01), (12, -5, 0)), (1.65, (0, 0, -0.01), (12, -5, 0)),
                (1.78, (0, 0, -0.018), (8, -1, 0)), (1.95, (0, 0, 0), (0, 0, 0)), (2.8, (0, 0, 0), (0, 0, 0))],
        "Hood": [(0.0, (0, 0, 0), (0, 0, 0)), (0.15, (0, 0, 0), (0, 0, 0)), (0.45, (0, 0, 0), (0, -38, 0)),
                 (1.55, (0, 0, 0), (0, -38, 0)), (1.72, (0, 0, 0), (0, 2, 0)), (1.82, (0, 0, 0), (0, 0, 0)), (2.8, (0, 0, 0), (0, 0, 0))],
        "Rocket": [(0.0, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0, 0), (0, 0, 0)), (0.34, (0, 0, 0), (0, 0, 0), 0.0),
                   (0.60, (-0.40, 0, 0.075), (0, 0, 0), 0.0), (0.70, (-0.40, 0, 0.075), (0, 0, 0)),
                   (1.00, (-0.40, 0, 0.0), (0, 0, 0)), (1.50, (0, 0, 0), (0, 0, 0)), (2.8, (0, 0, 0), (0, 0, 0))],
    },
}
