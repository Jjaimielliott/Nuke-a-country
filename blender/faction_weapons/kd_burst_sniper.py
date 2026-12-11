"""Kethar Dominion - Burst Sniper (special, crystal-lased). Original design: a long black rifle whose barrel is a
crystal-lasing column: crimson crystal lenses held in spiked clamps along an open barrel frame, a
red plasma charging tube underneath, a heavy scope with a red eye, jagged armour and a long brutal stock.

Reload: the bolt lever throws back, a crystal lens cartridge drops in from the top, bolt closes.
"""
from kethar_kit import *

GAME_ID = "KetharBurstSniper"
ID = "KDBurstSniper"
DETAILS = [((0.40, 0, 0.0), (0.35, -1.0, 0.35), 0.45)]


def build(M):
    rec = loft("receiver", -0.20, 0.20, section([(-0.20, 0.036, -0.030, 0.022), (-0.10, 0.042, -0.036, 0.026), (0.14, 0.040, -0.034, 0.025), (0.20, 0.030, -0.024, 0.020)], p=4.0), na=24 if high() else 12)
    cut(rec, [rbox("load_port", (0.06, 0, 0.040), (0.06, 0.020, 0.020), 0.003, axis="Z")])
    finish(rec, B, M["gunmetal"], bevel=0.0014)
    plate_spikes(M, [(-0.18, 0.032), (0.18, 0.032), (0.20, 0.010), (0.14, -0.004), (0.06, 0.008), (-0.02, -0.010), (-0.10, 0.004), (-0.18, -0.008)], 0.0252, thick=0.004, mat="black")
    # open barrel frame with crystal lenses
    for z in (0.020, -0.016):
        finish(rbox("barrel_bar", (0.48, 0, z), (0.56, 0.012, 0.008), 0.003, axis="X"), B, M["gunmetal"], bevel=0.0006)
    for i in range(5):
        x = 0.26 + i * 0.11
        cl = rbox("clamp", (x, 0, 0.002), (0.016, 0.034, 0.056), 0.004, axis="X")
        cut(cl, [rbox("clamp_hole", (x, 0, 0.002), (0.03, 0.020, 0.024), 0.004, axis="X")])
        finish(cl, B, M["black"], bevel=0.0008)
        for s in (-1, 1):
            finish(spike("clamp_spike", (x, 0.0, 0.002 + s * 0.028), (-0.4, 0, s * 1.0), 0.018, 0.004, sides=4), T, M["bone"], bevel=0.0)
        c = crystal("lens", (x - 0.022, 0, 0.002), (1, 0, 0), 0.045, 0.0085, tip=0.3)
        finish(c, G, M["crystal"], bevel=0.0)
    spiked_brake(M, 0.76, 0.002, r=0.014)
    finish(cyl("plasma_tube", 0.0080, 0.22, 0.70, "X", 0, -0.034, segs=12), G, M["glow"], bevel=0.0)
    for x in (0.25, 0.45, 0.65):
        finish(cyl("tube_band", 0.0105, x - 0.006, x + 0.006, "X", 0, -0.034, segs=8), B, M["crimson"], bevel=0.0006)
    sc = loft("scope", -0.12, 0.14, section([(-0.12, 0.092, 0.062, 0.016), (-0.08, 0.086, 0.068, 0.012), (0.08, 0.086, 0.068, 0.012), (0.14, 0.096, 0.058, 0.020)], p=3.0), na=20)
    finish(sc, B, M["black"], bevel=0.0010)
    finish(cyl("scope_eye", 0.0150, 0.138, 0.144, "X", 0, 0.077, segs=24), G, M["glow"], bevel=0.0)
    finish(rbox("scope_mount", (0.01, 0, 0.054), (0.10, 0.014, 0.016), 0.003), B, M["crimson"], bevel=0.0008)
    with rig("Bolt"):
        bl = ext_xz("bolt_lever", rounded([(0.0, 0.030), (0.010, 0.030), (0.016, 0.060), (0.004, 0.064)], 0.002), -0.034, -0.026)
        finish(bl, T, M["crimson"], bevel=0.0006)
        finish(spike("bolt_knob", (0.010, -0.030, 0.064), (0, -0.4, 1.0), 0.014, 0.005), T, M["bone"], bevel=0.0)
    with rig("Lens"):
        finish(rbox("cartridge", (0.06, 0, 0.044), (0.054, 0.016, 0.010), 0.003, axis="Z"), D, M["black"], bevel=0.0006)
        for k in range(3):
            c = crystal("cart_crystal", (0.040 + k * 0.018, 0, 0.048), (0.2, 0, 1.0), 0.028, 0.0060)
            finish(c, G, M["crystal"], bevel=0.0)
    grip(M, -0.050, -0.030, h=0.110, w=0.032)
    trigger(M, -0.016, -0.032)
    brutal_stock(M, -0.20, length=0.24, w=0.018)


RELOAD = {
    "length": 2.6,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Bolt": (0.004, -0.030, 0.030), "Lens": (0.06, 0.0, 0.044)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.25, (0, 0, -0.01), (20, -6, 0)), (2.10, (0, 0, -0.01), (20, -6, 0)), (2.35, (0, 0, 0), (0, 0, 0)), (2.6, (0, 0, 0), (0, 0, 0))],
        "Bolt": [(0.0, (0, 0, 0), (0, 0, 0)), (0.25, (0, 0, 0), (0, 0, 0)), (0.40, (0, 0, 0), (-60, 0, 0)), (0.55, (-0.06, 0, 0), (-60, 0, 0)), (1.60, (-0.06, 0, 0), (-60, 0, 0)),
                 (1.75, (0, 0, 0), (-60, 0, 0)), (1.90, (0, 0, 0), (0, 0, 0)), (2.6, (0, 0, 0), (0, 0, 0))],
        "Lens": [(0.0, (0, 0, 0), (0, 0, 0)), (0.55, (0, 0, 0), (0, 0, 0)), (0.75, (0, 0, 0.12), (0, -20, 0)), (0.77, (0, 0, 0.13), (0, -20, 0), 0.0),
                 (1.05, (0, 0, 0.12), (0, 0, 0), 0.0), (1.07, (0, 0, 0.12), (0, 0, 0)), (1.45, (0, 0, 0.003), (0, 0, 0)), (1.55, (0, 0, 0), (0, 0, 0)), (2.6, (0, 0, 0), (0, 0, 0))],
    },
}
