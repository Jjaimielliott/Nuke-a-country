"""Terran Directorate - TD Raptor SMG (compact; built to be carried in pairs).

Boxy armoured receiver with bolted side plates, octagonal vented barrel shroud,
straight 40-round mag, reflex sight, extended skeleton wire stock.
"""
from terran_kit import *

GAME_ID = "TerranRaptor"  # id in Config.Weapons / mesh names in Roblox
ID = "TDRaptorSMG"
Z = 0.046  # bore line
DETAILS = [((0.03, 0, 0.05), (0.5, -1.0, 0.45), 0.45), ((0.22, 0, 0.045), (0.9, -0.8, 0.35), 0.35)]


def build(M):
    # receiver
    up = ext_xz("raptor_upper", rounded([(-0.118, 0.018), (0.150, 0.018), (0.150, 0.080), (-0.100, 0.080), (-0.118, 0.066)],
                                        [0.003, 0.002, 0.003, 0.006, 0.004]), -0.026, 0.026)
    cut(up, [box("chamf_l", (0.016, 0.026, 0.080), (0.32, 0.010, 0.010), rot=[("X", 45)]),
             box("chamf_r", (0.016, -0.026, 0.080), (0.32, 0.010, 0.010), rot=[("X", 45)]),
             rbox("eject", (0.060, -0.026, 0.054), (0.050, 0.014, 0.018), 0.003),
             rbox("ch_slot", (0.075, 0.026, 0.067), (0.090, 0.008, 0.0055), 0.0027)])
    finish(up, B, M["cerakote"], bevel=0.0020)
    bolt = cyl("bolt", 0.0075, 0.038, 0.084, "X", -0.0125, 0.054, segs=24)
    finish(bolt, T, M["steel"], bevel=0.0005)
    with rig("Charge"):
        knob = cyl("ch_knob", 0.0055, 0.022, 0.034, "Y", 0.112, 0.067, segs=20)
        unite(knob, [cyl("ch_stem", 0.0028, 0.018, 0.024, "Y", 0.112, 0.067, segs=12)])
        cut(knob, fine(array(lambda i: box("kk", (0.112, 0.034, 0.067), (0.0012, 0.004, 0.014), rot=[("Y", i * 30)]), 6, (0, 0, 0))))
        finish(knob, T, M["steel"], bevel=0.0005)

    lo = ext_xz("raptor_lower", rounded([(-0.110, 0.020), (0.120, 0.020), (0.120, -0.010), (0.100, -0.012), (-0.090, -0.012), (-0.110, 0.004)],
                                        [0.003, 0.003, 0.004, 0.0, 0.004, 0.004]), -0.0235, 0.0235)
    well = rbox("well", (0.072, 0, -0.022), (0.066, 0.034, 0.032), [0.006, 0.006, 0.002, 0.002], axis="Y")
    unite(lo, [well])
    cut(lo, [rbox("well_hole", (0.072, 0, -0.030), (0.0505, 0.0245, 0.05), 0.003, axis="Z")] +
        [rbox("lo_relief", (-0.030, s * 0.0235, 0.004), (0.090, 0.003, 0.012), 0.003) for s in (-1, 1)])
    finish(lo, B, M["cerakote"], bevel=0.0018)
    for x, z in ((-0.098, 0.010), (0.108, 0.010), (-0.012, 0.000)):
        pin("pin", x, z, 0.047, T, M["steel"])
    for s in (-1, 1):
        disc = cyl("sel", 0.0072, s * 0.0235, s * 0.027, "Y", -0.060, 0.006, segs=24)
        lev = rbox("sel_lever", (-0.050, s * 0.0255, 0.010), (0.018, 0.003, 0.005), 0.0022)
        rotate(lev, -25, "Y", (-0.060, 0, 0.006))
        unite(disc, [lev])
        finish(disc, T, M["steel"], bevel=0.0005)

    # armour plates bolted over the receiver sides
    armour_plate(M, [(-0.092, 0.026), (0.030, 0.026), (0.040, 0.036), (0.040, 0.072), (-0.092, 0.072)], 0.026, thick=0.003,
                 corners=[(-0.085, 0.032), (-0.085, 0.066), (0.033, 0.066)], both=False)
    armour_plate(M, [(-0.092, 0.024), (0.030, 0.024), (0.030, 0.042), (-0.092, 0.042)], 0.026, thick=0.003,
                 corners=[(-0.085, 0.033), (0.023, 0.033)], both=False, panel_line=False)
    # (right side: lower plate under the ejection port)
    for x0, x1, z0, z1 in ((-0.092, 0.030, 0.026, 0.072),):
        p = ext_xz("plate_r", rounded([(x0, z0), (x1, z0), (x1, 0.044), (0.000, 0.046), (-0.040, z1), (x0, z1)], 0.004), -0.029, -0.0254)
        finish(p, B, M["armour"], bevel=0.0012)
        for cx, cz in ((-0.085, 0.032), (-0.085, 0.066), (0.023, 0.032)):
            hex_screw("ps", (cx, -0.029, cz), "Y", -1, T, M["steel"], r=0.0026)
    chevrons(M, -0.070, 0.050, 0.0293, n=3, both=False)
    stripe(M, 0.130, 0.049, 0.0262, w=0.010, h=0.050)

    # shroud + barrel + short brake
    sh = ext_yz("shroud", rounded([(-0.016, Z - 0.022), (0.016, Z - 0.022), (0.022, Z - 0.014), (0.022, Z + 0.014), (0.016, Z + 0.022),
                                   (-0.016, Z + 0.022), (-0.022, Z + 0.014), (-0.022, Z - 0.014)], 0.002), 0.148, 0.262)
    cuts = [cyl("sh_bore", 0.0128, 0.14, 0.27, "X", 0, Z, segs=32)]
    for side in (-1, 1):
        cuts += array(lambda i: rbox("sh_vent", (0.165, side * 0.022, Z), (0.014, 0.012, 0.022), 0.003), 6, (0.017, 0, 0))
    cuts += array(lambda i: rbox("sh_top", (0.165, 0, Z + 0.022), (0.010, 0.020, 0.012), 0.003, axis="Z"), 6, (0.017, 0, 0))
    cut(sh, cuts)
    finish(sh, B, M["cerakote"], bevel=0.0012)
    finish(cyl("sh_cap", 0.0175, 0.258, 0.266, "X", 0, Z, segs=32), T, M["steel"], bevel=0.0006)
    barrel(M, 0.12, 0.282, 0.0085, Z)
    brake(M, 0.276, 0.034, 0.0118, Z, ports=2, comp=False)

    # rail + reflex
    rail(M, -0.096, 0.246, 0.080)
    reflex(M, -0.010, 0.0895)

    # grip, trigger, mag
    pistol_grip(M, -0.008, -0.011)
    trigger_group(M, 0.036, -0.011)
    with rig("Mag"):
        box_mag(M, 0.0475, -0.006, depth=0.048, length=0.150, curve=0.008, width=0.0235, witness=3)

    # extended skeleton wire stock: hinge block, twin top rods, angled lower struts, rubber buttplate, cheek pad
    hinge = rbox("st_hinge", (-0.124, 0, 0.045), (0.016, 0.040, 0.050), 0.004, axis="Y")
    finish(hinge, T, M["steel"], bevel=0.0008)
    finish(cyl("st_pivot", 0.0058, -0.023, 0.023, "Y", -0.124, 0.060, segs=20), T, M["steel"], bevel=0.0005)
    for y in (-0.013, 0.013):
        finish(cyl("st_rod", 0.0040, -0.330, -0.120, "X", y, 0.062, segs=18), T, M["steel"], bevel=0.0)
        low = cyl("st_strut", 0.0040, -0.336, -0.120, "X", y, 0.028, segs=18)
        rotate(low, -13.5, "Y", (-0.120, 0, 0.028))
        finish(low, T, M["steel"], bevel=0.0)
    yoke = rbox("st_yoke", (-0.318, 0, 0.040), (0.016, 0.034, 0.064), 0.004, axis="Y")
    finish(yoke, B, M["cerakote"], bevel=0.0010)
    buttpad(M, -0.326, 0.076, -0.026, width=0.040)
    cheek = rbox("st_cheek", (-0.250, 0, 0.069), (0.090, 0.034, 0.010), 0.004, axis="X")
    finish(cheek, D, M["rubber"], bevel=0.0012)
    stripe(M, -0.318, 0.040, 0.0172, w=0.006, h=0.030)
    rel = rbox("st_release", (-0.124, 0.021, 0.030), (0.010, 0.004, 0.010), 0.002)
    finish(rel, B, M["accent"], bevel=0.0004)
    qd_socket(M, -0.300, 0.020, 0.017)


# Reload: tilt the gun, drop the mag, seat a fresh one, rack the charging knob. (seconds / metres / degrees)
RELOAD = {
    "length": 2.0,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Mag": (0.072, 0.0, -0.080), "Charge": (0.112, 0.028, 0.067)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.25, (0, 0, -0.01), (22, -8, 0)), (1.40, (0, 0, -0.01), (22, -8, 0)),
                (1.55, (0, 0, 0), (-6, -4, 0)), (1.80, (0, 0, 0), (0, 0, 0)), (2.0, (0, 0, 0), (0, 0, 0))],
        "Mag": [(0.0, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0, 0), (0, 0, 0)), (0.55, (0.004, 0, -0.20), (0, 12, 0)),
                (0.60, (0.004, 0, -0.22), (0, 12, 0), 0.0), (0.85, (0, 0, -0.16), (0, 0, 0), 0.0), (0.90, (0, 0, -0.16), (0, 0, 0)),
                (1.15, (0, 0, -0.015), (0, 0, 0)), (1.25, (0, 0, 0), (0, 0, 0)), (2.0, (0, 0, 0), (0, 0, 0))],
        "Charge": [(0.0, (0, 0, 0), (0, 0, 0)), (1.30, (0, 0, 0), (0, 0, 0)), (1.42, (-0.066, 0, 0), (0, 0, 0)),
                   (1.52, (0, 0, 0), (0, 0, 0)), (2.0, (0, 0, 0), (0, 0, 0))],
    },
}
