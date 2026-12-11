"""Kethar Dominion - Crystal Carbine (primary, crystal burst). Original design: a compact black carbine whose
ammunition is a large crimson crystal cluster seated in a cradle on top of the receiver, framed by
jagged clamp jaws; red plasma lines, a short spiked barrel and an angular stock.

Reload (crystal): jaws open -> spent cluster ejects upward -> fresh cluster drops in -> jaws clamp (charge).
"""
from kethar_kit import *

GAME_ID = "KetharCrystalCarbine"
ID = "KDCrystalCarbine"
DETAILS = [((0.02, 0, 0.07), (0.45, -1.0, 0.55), 0.36)]


def build(M):
    rec = loft("receiver", -0.18, 0.20, section([(-0.18, 0.036, -0.030, 0.024), (-0.08, 0.042, -0.036, 0.026), (0.12, 0.040, -0.034, 0.026), (0.20, 0.030, -0.022, 0.020)], p=4.0), na=28 if high() else 14)
    cut(rec, [rbox("cradle", (0.0, 0, 0.044), (0.13, 0.026, 0.020), 0.004, axis="Z")])
    finish(rec, B, M["gunmetal"], bevel=0.0015)
    plate_spikes(M, [(-0.16, 0.028), (0.16, 0.028), (0.18, 0.006), (0.12, -0.008), (0.08, 0.004), (0.02, -0.012), (-0.04, 0.000), (-0.10, -0.014), (-0.16, -0.004)], 0.0262, thick=0.004, mat="crimson")
    for s in (-1, 1):
        finish(rbox("plasma_line", (0.0, s * 0.0305, 0.018), (0.24, 0.0016, 0.0030), 0.0012), G, M["glow"], bevel=0.0)
    with rig("Crystals"):
        finish(rbox("cluster_base", (0.0, 0, 0.040), (0.11, 0.020, 0.010), 0.003, axis="Z"), D, M["black"], bevel=0.0006)
        for i, (x, l, lean) in enumerate(((-0.04, 0.050, -30), (-0.015, 0.072, -20), (0.010, 0.085, -12), (0.035, 0.062, -4), (0.055, 0.040, 6))):
            for y in (-0.006, 0.006):
                a = math.radians(lean + y * 900)
                c = crystal("crystal", (x, y, 0.044), (math.sin(a) * 0.7, y * 4, 1.0), l * (0.9 if y > 0 else 1.0), 0.0085)
                finish(c, G, M["crystal"], bevel=0.0)
    for tag, s in (("JawL", 1), ("JawR", -1)):
        with rig(tag):
            jaw = ext_xz("jaw", saw(-0.07, 0.08, 0.052, 5, 0.016, back=0.5) + [(0.08, 0.036), (-0.07, 0.036)], min(s * 0.016, s * 0.022), max(s * 0.016, s * 0.022))
            finish(jaw, B, M["black"], bevel=0.0008)
    finish(cyl("barrel", 0.0085, 0.19, 0.32, "X", 0, 0.002, segs=8), D, M["black"], bevel=0.0006)
    spiked_brake(M, 0.30, 0.002, r=0.013)
    grip(M, -0.030, -0.030, h=0.105)
    trigger(M, 0.004, -0.032)
    brutal_stock(M, -0.18, length=0.18)


RELOAD = {
    "length": 2.0,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Crystals": (0.0, 0.0, 0.044), "JawL": (0.0, 0.019, 0.036), "JawR": (0.0, -0.019, 0.036)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, -0.01), (22, -6, 0)), (1.50, (0, 0, -0.01), (22, -6, 0)), (1.75, (0, 0, 0), (0, 0, 0)), (2.0, (0, 0, 0), (0, 0, 0))],
        "JawL": [(0.0, (0, 0, 0), (0, 0, 0)), (0.15, (0, 0, 0), (0, 0, 0)), (0.32, (0, 0, 0), (-40, 0, 0)), (1.25, (0, 0, 0), (-40, 0, 0)), (1.38, (0, 0, 0), (0, 0, 0)), (2.0, (0, 0, 0), (0, 0, 0))],
        "JawR": [(0.0, (0, 0, 0), (0, 0, 0)), (0.15, (0, 0, 0), (0, 0, 0)), (0.32, (0, 0, 0), (40, 0, 0)), (1.25, (0, 0, 0), (40, 0, 0)), (1.38, (0, 0, 0), (0, 0, 0)), (2.0, (0, 0, 0), (0, 0, 0))],
        "Crystals": [(0.0, (0, 0, 0), (0, 0, 0)), (0.35, (0, 0, 0), (0, 0, 0)), (0.55, (-0.02, 0, 0.14), (0, -30, 0)), (0.57, (-0.02, 0, 0.15), (0, -30, 0), 0.0),
                     (0.80, (0, 0, 0.14), (0, 0, 0), 0.0), (0.82, (0, 0, 0.14), (0, 0, 0)), (1.12, (0, 0, 0.004), (0, 0, 0)), (1.20, (0, 0, 0), (0, 0, 0)), (2.0, (0, 0, 0), (0, 0, 0))],
    },
}
