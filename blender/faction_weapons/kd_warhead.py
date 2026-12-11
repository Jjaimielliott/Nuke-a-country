"""Kethar Dominion - Warhead (heavy, multi-role hybrid launcher). Original design: a massive boxy black launcher
with a 2x2 pod of crimson-tipped warheads visible in the front tubes, a red plasma targeting core on the
side, saw-tooth armour, a spiked shoulder frame, carry handle and two grips.

Reload: the rear breech block swings down, the 2x2 warhead pack slides in from behind, breech locks.
"""
from kethar_kit import *

GAME_ID = "KetharWarhead"
ID = "KDWarhead"
DETAILS = [((0.42, 0, 0.0), (0.6, -1.0, 0.3), 0.45)]


def build(M):
    box_ = rbox("launcher_box", (0.10, 0, 0.0), (0.66, 0.110, 0.110), 0.010, axis="X")
    cut(box_, [cyl("tube", 0.022, 0.20, 0.50, "X", y, z, segs=24) for y in (-0.026, 0.026) for z in (-0.026, 0.026)])
    finish(box_, B, M["gunmetal"], bevel=0.0020)
    for y in (-0.026, 0.026):
        for z in (-0.026, 0.026):
            rim = cyl("tube_rim", 0.026, 0.42, 0.44, "X", y, z, segs=8)
            cut(rim, [cyl("rim_hole", 0.021, 0.41, 0.45, "X", y, z, segs=24)])
            finish(rim, B, M["black"], bevel=0.0008)
            finish(cyl("warhead_tip", 0.018, 0.36, 0.42, "X", y, z, segs=12, r2=0.004), B, M["crimson"], bevel=0.0006)
            finish(cyl("tip_glow", 0.006, 0.418, 0.424, "X", y, z, segs=12), G, M["glow"], bevel=0.0)
    for s in (-1, 1):
        sp = ext_xz("saw_armour", saw(-0.20, 0.40, 0.040, 8, 0.024, back=0.55) + [(0.40, -0.040), (-0.20, -0.040)], min(s * 0.055, s * 0.060), max(s * 0.055, s * 0.060))
        finish(sp, B, M["black"], bevel=0.0010)
    core = cyl("target_core", 0.022, 0.06, 0.07, "Y", 0.10, 0.012, segs=8)
    move(core, (0, 0.058, 0))
    finish(core, B, M["crimson"], bevel=0.0008)
    finish(cyl("core_glow", 0.016, 0.068, 0.072, "Y", 0.10, 0.012, segs=16), G, M["glow"], bevel=0.0)
    handle = ext_xz("handle", rounded(band([(-0.10, 0.055), (-0.08, 0.090), (0.18, 0.094), (0.22, 0.055)], 0.014), 0.004), -0.008, 0.008)
    finish(handle, B, M["crimson"], bevel=0.0012)
    for i in range(4):
        finish(spike("handle_spike", (-0.04 + i * 0.07, 0, 0.100), (-0.5, 0, 1.0), 0.024, 0.005), T, M["bone"], bevel=0.0)
    grip(M, -0.020, -0.055, h=0.110, w=0.034)
    trigger(M, 0.014, -0.057)
    fg = ext_xz("foregrip", rounded([(0.22, -0.055), (0.26, -0.055), (0.256, -0.135), (0.226, -0.139)], 0.008), -0.015, 0.015)
    finish(fg, D, M["rubber"], bevel=0.0026)
    sh = ext_xz("shoulder", rounded(band([(-0.22, -0.040), (-0.30, -0.070), (-0.40, -0.072), (-0.44, -0.040)], 0.030), 0.006), -0.040, 0.040)
    finish(sh, B, M["black"], bevel=0.0040)
    for k in range(3):
        finish(spike("sh_spike", (-0.30 - k * 0.05, 0, -0.090), (-0.3, 0, -1.0), 0.024, 0.006), T, M["bone"], bevel=0.0)
    with rig("Breech"):
        bb = rbox("breech", (-0.235, 0, 0.0), (0.020, 0.100, 0.100), 0.008, axis="X")
        finish(bb, B, M["crimson"], bevel=0.0012)
    with rig("Pack"):
        for y in (-0.026, 0.026):
            for z in (-0.026, 0.026):
                finish(cyl("pack_round", 0.019, -0.22, -0.12, "X", y, z, segs=12), D, M["black"], bevel=0.0006)
                finish(cyl("pack_glow", 0.010, -0.224, -0.220, "X", y, z, segs=12), G, M["glow"], bevel=0.0)


RELOAD = {
    "length": 3.2,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Breech": (-0.235, 0.0, -0.050), "Pack": (-0.17, 0.0, 0.0)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.30, (0.05, 0, -0.02), (0, 15, -18)), (2.60, (0.05, 0, -0.02), (0, 15, -18)), (2.90, (0, 0, 0), (0, 0, 0)), (3.2, (0, 0, 0), (0, 0, 0))],
        "Breech": [(0.0, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0, 0), (0, 0, 0)), (0.60, (0, 0, 0), (0, 85, 0)), (2.20, (0, 0, 0), (0, 85, 0)), (2.45, (0, 0, 0), (0, 0, 0)), (3.2, (0, 0, 0), (0, 0, 0))],
        "Pack": [(0.0, (0, 0, 0), (0, 0, 0)), (0.65, (0, 0, 0), (0, 0, 0)), (0.95, (-0.20, 0, 0), (0, 0, 0)), (0.97, (-0.21, 0, 0), (0, 0, 0), 0.0),
                 (1.35, (-0.20, 0, -0.02), (0, 0, 0), 0.0), (1.37, (-0.20, 0, -0.02), (0, 0, 0)), (1.95, (-0.004, 0, 0), (0, 0, 0)), (2.10, (0, 0, 0), (0, 0, 0)), (3.2, (0, 0, 0), (0, 0, 0))],
    },
}
