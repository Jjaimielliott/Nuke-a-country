"""Kethar Dominion - Shatter Rifle (primary, ballistic-crystal). Original design after the four-faction sheet:
a heavy black gunmetal rifle with a saw-tooth spine, crimson crystals growing along the barrel shroud,
red plasma vents, a spiked muzzle brake, jagged side armour and a crystal magazine whose rounds show
through a window.

Reload (hybrid): eject the spent crystal mag -> insert a fresh one -> rack the crimson bolt to seal.
"""
from kethar_kit import *

GAME_ID = "KetharShatterRifle"
ID = "KDShatterRifle"
DETAILS = [((0.06, 0, -0.06), (0.4, -1.0, 0.1), 0.40), ((0.30, 0, 0.04), (0.45, -1.0, 0.55), 0.40)]
MAG = (0.060, -0.030)  # x centre, top z of the crystal magazine


def build(M):
    rec = loft("receiver", -0.20, 0.21, section([(-0.20, 0.040, -0.030, 0.024), (-0.10, 0.046, -0.036, 0.027), (0.10, 0.046, -0.036, 0.027),
                                                  (0.21, 0.040, -0.024, 0.024)], p=4.0), na=32 if high() else 16)
    cut(rec, [rbox("port", (0.05, 0.027, 0.020), (0.070, 0.010, 0.014), 0.002)] +
        [box("rib", (-0.06 + i * 0.03, s * 0.027, -0.012), (0.004, 0.006, 0.030), rot=[("Y", -25)]) for s in (-1, 1) for i in range(4)])
    finish(rec, B, M["gunmetal"], bevel=0.0016, angle=30)
    for i in range(4):
        for s in (-1, 1):
            g = box("rib_glow", (-0.06 + i * 0.03, s * 0.0255, -0.012), (0.0026, 0.002, 0.026), rot=[("Y", -25)])
            finish(g, G, M["glow"], bevel=0.0)

    # saw-tooth spine on top
    sp = saw(-0.19, 0.14, 0.043, 7, 0.018)
    spine = ext_xz("spine", sp + [(0.14, 0.036), (-0.19, 0.036)], -0.007, 0.007)
    finish(spine, B, M["black"], bevel=0.0010, angle=30)

    # jagged side armour (crimson undercoat, black top plate)
    plate_spikes(M, [(-0.17, 0.034), (0.16, 0.034), (0.19, 0.012), (0.15, -0.006), (0.12, 0.004), (0.08, -0.010), (0.04, 0.002), (-0.02, -0.012),
                     (-0.08, 0.000), (-0.17, -0.016)], 0.027, thick=0.004, mat="crimson")
    plate_spikes(M, [(-0.15, 0.040), (0.12, 0.040), (0.15, 0.026), (0.10, 0.018), (0.05, 0.026), (-0.02, 0.016), (-0.09, 0.026), (-0.15, 0.020)],
                 0.031, thick=0.003, mat="black")

    # barrel shroud with red vents, crystal growth on top
    sh = loft("shroud", 0.20, 0.47, section([(0.20, 0.034, -0.026, 0.022), (0.36, 0.030, -0.022, 0.020), (0.47, 0.022, -0.016, 0.016)], p=3.2), na=28 if high() else 14)
    cut(sh, [rbox("vent", (0.26 + i * 0.04, s * 0.022, 0.0), (0.020, 0.012, 0.008), 0.003) for s in (-1, 1) for i in range(4)])
    finish(sh, B, M["gunmetal"], bevel=0.0014, angle=30)
    for s in (-1, 1):
        finish(rbox("vent_glow", (0.32, s * 0.0145, 0.0), (0.18, 0.003, 0.010), 0.003), G, M["glow"], bevel=0.0)
    for i in range(6):
        x = 0.22 + i * 0.042
        crystal_cluster(M, x, 0.024 - i * 0.0015, n=2 if i % 2 else 3, length=0.066 - i * 0.004, r=0.0095, lean=-42)
    finish(cyl("barrel", 0.0095, 0.44, 0.565, "X", 0, 0.004, segs=28), D, M["black"], bevel=0.0008)
    brake = cyl("brake", 0.0150, 0.54, 0.575, "X", 0, 0.004, segs=8)
    cut(brake, [cyl("brake_bore", 0.0085, 0.53, 0.58, "X", 0, 0.004, segs=24)] + [box("brake_port", (0.557, s * 0.015, 0.004), (0.012, 0.012, 0.007)) for s in (-1, 1)])
    finish(brake, B, M["gunmetal"], bevel=0.0010)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        finish(spike("brake_spike", (0.565, 0.012 * math.cos(a), 0.004 + 0.012 * math.sin(a)), (1.0, 0.55 * math.cos(a), 0.55 * math.sin(a)), 0.030, 0.0045),
               T, M["bone"], bevel=0.0)

    # crystal magazine (reload part): gunmetal housing, crimson rounds through a window
    with rig("Mag"):
        x, z = MAG
        house = ext_xz("mag", rounded([(x - 0.026, z), (x + 0.026, z), (x + 0.036, z - 0.085), (x - 0.010, z - 0.092)], 0.004), -0.013, 0.013)
        cut(house, [rbox("mag_win", (x + 0.006, s * 0.013, z - 0.045), (0.022, 0.008, 0.060), 0.004) for s in (-1, 1)])
        finish(house, B, M["gunmetal"], bevel=0.0012)
        for k in range(3):
            c = crystal("mag_round", (x - 0.008 + k * 0.009, 0, z - 0.084 + k * 0.002), (0.18, 0, 1.0), 0.070, 0.0058)
            finish(c, G, M["crystal"], bevel=0.0)
        finish(rbox("mag_base", (x + 0.012, 0, z - 0.092), (0.052, 0.030, 0.010), 0.003), D, M["black"], bevel=0.0008)
    with rig("Bolt"):
        b = rbox("bolt", (0.105, -0.034, 0.024), (0.016, 0.012, 0.010), 0.003)
        unite(b, [cyl("bolt_stem", 0.003, -0.032, -0.026, "Y", 0.105, 0.024, segs=12)])
        finish(b, T, M["crimson"], bevel=0.0008)

    grip(M, -0.020, -0.034, h=0.110)
    trigger(M, 0.010, -0.036)

    # angular spiked stock
    st = ext_xz("stock", rounded([(-0.20, 0.038), (-0.20, -0.028), (-0.30, -0.056), (-0.39, -0.066), (-0.40, 0.040), (-0.36, 0.050), (-0.30, 0.044)],
                                 [0.004, 0.006, 0.008, 0.004, 0.004, 0.006, 0.004]), -0.017, 0.017)
    cut(st, [ext_xz("stock_hole", rounded([(-0.23, 0.022), (-0.23, -0.012), (-0.30, -0.036), (-0.35, -0.040), (-0.35, 0.026)], 0.006), -0.03, 0.03)])
    finish(st, B, M["black"], bevel=0.0018, angle=30)
    for k in range(3):
        finish(spike("stock_spike", (-0.30 - k * 0.035, 0, 0.046 - k * 0.002), (-0.6, 0, 1.0), 0.030 - k * 0.004, 0.006), T, M["bone"], bevel=0.0)
    finish(rbox("butt", (-0.402, 0, -0.012), (0.012, 0.032, 0.100), 0.004), D, M["rubber"], bevel=0.0012)
    for s in (-1, 1):
        finish(rbox("stock_glow", (-0.30, s * 0.0172, 0.031), (0.10, 0.0016, 0.0030), 0.0012), G, M["glow"], bevel=0.0)


# Reload (hybrid): crystal mag drops, a fresh one rises in, the bolt racks
RELOAD = {
    "length": 2.2,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Mag": (MAG[0], 0.0, MAG[1] - 0.05), "Bolt": (0.105, -0.034, 0.024)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.25, (0, 0, -0.01), (22, -8, 0)), (1.40, (0, 0, -0.01), (22, -8, 0)),
                (1.60, (0, 0, 0), (-6, -4, 0)), (1.90, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
        "Mag": [(0.0, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0, 0), (0, 0, 0)), (0.55, (0.01, 0, -0.20), (0, 14, 0)), (0.58, (0.01, 0, -0.22), (0, 14, 0), 0.0),
                (0.85, (0, 0, -0.16), (0, 0, 0), 0.0), (0.88, (0, 0, -0.16), (0, 0, 0)), (1.15, (0, 0, -0.012), (0, 0, 0)), (1.25, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
        "Bolt": [(0.0, (0, 0, 0), (0, 0, 0)), (1.35, (0, 0, 0), (0, 0, 0)), (1.47, (-0.060, 0, 0), (0, 0, 0)), (1.57, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
    },
}
