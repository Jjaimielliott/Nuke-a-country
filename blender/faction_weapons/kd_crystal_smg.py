"""Kethar Dominion - Crystal SMG (primary, high rate). Original design: a stubby black machine pistol-SMG with a
side-mounted crystal drum (a ring of crimson shards in a spiked rim) on the right flank, a vented barrel
shroud with red plasma slits, a short skeletal stock and a spiked foregrip.

Reload (crystal): drum unclips and swings away -> fresh drum swings in and locks.
"""
from kethar_kit import *

GAME_ID = "KetharCrystalSMG"
ID = "KDCrystalSMG"
DETAILS = [((0.02, -0.03, 0.0), (0.3, -1.0, 0.3), 0.32)]


def build(M):
    rec = loft("receiver", -0.14, 0.14, section([(-0.14, 0.034, -0.030, 0.020), (-0.06, 0.040, -0.036, 0.022), (0.10, 0.040, -0.034, 0.022), (0.14, 0.032, -0.024, 0.018)], p=4.0), na=24 if high() else 12)
    finish(rec, B, M["gunmetal"], bevel=0.0014)
    plate_spikes(M, [(-0.12, 0.030), (0.12, 0.030), (0.14, 0.010), (0.08, -0.006), (0.02, 0.006), (-0.04, -0.010), (-0.12, 0.000)], 0.0222, thick=0.0035, mat="black")
    sh = loft("shroud", 0.13, 0.26, section([(0.13, 0.026, -0.020, 0.017), (0.26, 0.020, -0.014, 0.013)], p=3.6), na=20)
    cut(sh, [box("slit", (0.15 + i * 0.022, s * 0.016, 0.004), (0.006, 0.008, 0.024), rot=[("Y", -25)]) for s in (-1, 1) for i in range(5)])
    finish(sh, B, M["gunmetal"], bevel=0.0010)
    for s in (-1, 1):
        finish(rbox("slit_glow", (0.195, s * 0.0115, 0.004), (0.11, 0.002, 0.020), 0.003), G, M["glow"], bevel=0.0)
    spiked_brake(M, 0.255, 0.003, r=0.011, length=0.028, teeth=3)
    with rig("Drum"):
        rim = cyl("drum_rim", 0.046, -0.040, -0.026, "Y", -0.01, -0.010, segs=10)
        cut(rim, [cyl("drum_hole", 0.034, -0.05, -0.02, "Y", -0.01, -0.010, segs=24)])
        finish(rim, B, M["black"], bevel=0.0010)
        for k in range(10):
            a = 2 * math.pi * k / 10
            finish(spike("rim_spike", (-0.01 + 0.045 * math.cos(a), -0.033, -0.010 + 0.045 * math.sin(a)), (math.cos(a), 0, math.sin(a)), 0.014, 0.0035, sides=4), T, M["bone"], bevel=0.0)
        for k in range(8):
            a = 2 * math.pi * k / 8 + 0.2
            c = crystal("drum_shard", (-0.01 + 0.006 * math.cos(a), -0.033, -0.010 + 0.006 * math.sin(a)), (math.cos(a), -0.15, math.sin(a)), 0.030, 0.0060)
            finish(c, G, M["crystal"], bevel=0.0)
        finish(cyl("drum_hub", 0.009, -0.044, -0.022, "Y", -0.01, -0.010, segs=8), T, M["crimson"], bevel=0.0008)
    grip(M, -0.050, -0.030, h=0.100, w=0.030)
    trigger(M, -0.016, -0.032)
    fg = ext_xz("foregrip", rounded([(0.080, -0.030), (0.112, -0.030), (0.108, -0.092), (0.084, -0.094)], 0.006), -0.012, 0.012)
    finish(fg, D, M["rubber"], bevel=0.0024)
    finish(spike("fg_spike", (0.112, 0, -0.080), (1.0, 0, -0.3), 0.024, 0.006), T, M["bone"], bevel=0.0)
    for y in (-0.010, 0.010):
        finish(cyl("stock_rod", 0.0045, -0.30, -0.13, "X", y, 0.012, segs=8), D, M["black"], bevel=0.0)
    bp = ext_xz("stock_butt", rounded([(-0.31, 0.026), (-0.29, 0.026), (-0.29, -0.050), (-0.31, -0.056)], 0.004), -0.016, 0.016)
    finish(bp, B, M["crimson"], bevel=0.0012)
    finish(spike("butt_spike", (-0.30, 0, 0.026), (-0.4, 0, 1.0), 0.026, 0.005), T, M["bone"], bevel=0.0)


RELOAD = {
    "length": 1.7,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Drum": (-0.01, -0.033, -0.010)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, -0.01), (-28, 0, 0)), (1.25, (0, 0, -0.01), (-28, 0, 0)), (1.45, (0, 0, 0), (0, 0, 0)), (1.7, (0, 0, 0), (0, 0, 0))],
        "Drum": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, 0), (0, 0, 0)), (0.42, (0, -0.10, -0.06), (0, 60, 0)), (0.44, (0, -0.11, -0.06), (0, 60, 0), 0.0),
                 (0.70, (0, -0.10, -0.06), (0, -60, 0), 0.0), (0.72, (0, -0.10, -0.06), (0, -60, 0)), (1.00, (0, -0.004, 0), (0, 0, 0)), (1.08, (0, 0, 0), (0, 0, 0)), (1.7, (0, 0, 0), (0, 0, 0))],
    },
}
