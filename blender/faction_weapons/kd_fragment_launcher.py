"""Kethar Dominion - Fragment Launcher (special, shrapnel). Original design: a squat black launcher with a big
six-chamber revolving drum ringed with spikes (each chamber tipped by a crimson frag shell), a short
fat barrel with a fanged mouth, a crimson top rail with a red sight and a heavy two-grip frame.

Reload: the drum swings out on its yoke, a fresh drum swings in and locks.
"""
from kethar_kit import *

GAME_ID = "KetharFragmentLauncher"
ID = "KDFragmentLauncher"
DETAILS = [((0.02, 0, 0.0), (0.4, -1.0, 0.3), 0.40)]


def build(M):
    fr = ext_xz("frame", rounded([(-0.16, 0.050), (0.30, 0.050), (0.30, 0.030), (0.10, 0.030), (0.10, -0.050), (-0.10, -0.050), (-0.16, -0.020)], 0.006), -0.022, 0.022)
    finish(fr, B, M["gunmetal"], bevel=0.0016)
    plate_spikes(M, [(-0.14, 0.046), (0.26, 0.046), (0.28, 0.034), (0.20, 0.030), (0.14, 0.040), (0.08, 0.030), (-0.14, 0.030)], 0.022, thick=0.004, mat="crimson")
    finish(cyl("barrel", 0.030, 0.10, 0.36, "X", 0, 0.0, segs=8), B, M["gunmetal"], bevel=0.0012)
    mouth = cyl("mouth", 0.040, 0.34, 0.38, "X", 0, 0.0, segs=8)
    cut(mouth, [cyl("mouth_bore", 0.024, 0.33, 0.39, "X", 0, 0.0, segs=24)])
    finish(mouth, B, M["black"], bevel=0.0012)
    for k in range(6):
        a = math.radians(30 + 60 * k)
        finish(spike("mouth_fang", (0.375, 0.032 * math.cos(a), 0.032 * math.sin(a)), (1.0, 0.5 * math.cos(a), 0.5 * math.sin(a)), 0.030, 0.0050), T, M["bone"], bevel=0.0)
    finish(cyl("mouth_glow", 0.024, 0.335, 0.345, "X", 0, 0.0, segs=24), G, M["glow"], bevel=0.0)
    finish(rbox("top_rail", (0.08, 0, 0.056), (0.26, 0.016, 0.010), 0.003), B, M["crimson"], bevel=0.0008)
    finish(rbox("sight", (0.02, 0, 0.070), (0.020, 0.010, 0.020), 0.003), D, M["black"], bevel=0.0006)
    finish(cyl("sight_glow", 0.0035, 0.030, 0.034, "X", 0, 0.074, segs=12), G, M["glow"], bevel=0.0)
    with rig("Drum"):
        dr = cyl("drum", 0.058, -0.06, 0.08, "X", 0, -0.008, segs=6)
        cut(dr, [cyl("chamber", 0.016, -0.07, 0.09, "X", 0.036 * math.cos(math.radians(60 * k)), -0.008 + 0.036 * math.sin(math.radians(60 * k)), segs=16) for k in range(6)])
        finish(dr, B, M["black"], bevel=0.0016)
        for k in range(6):
            a = math.radians(60 * k)
            y, z = 0.036 * math.cos(a), -0.008 + 0.036 * math.sin(a)
            finish(cyl("frag_shell", 0.014, -0.064, 0.074, "X", y, z, segs=12), B, M["crimson"], bevel=0.0006)
            finish(cyl("shell_glow", 0.009, 0.074, 0.080, "X", y, z, segs=12), G, M["glow"], bevel=0.0)
            b = math.radians(30 + 60 * k)
            finish(spike("drum_spike", (0.01, 0.056 * math.cos(b), -0.008 + 0.056 * math.sin(b)), (0, math.cos(b), math.sin(b)), 0.022, 0.0055), T, M["bone"], bevel=0.0)
    grip(M, -0.060, -0.040, h=0.110, w=0.034)
    trigger(M, -0.026, -0.042)
    fg = ext_xz("foregrip", rounded([(0.18, -0.026), (0.22, -0.026), (0.216, -0.104), (0.186, -0.108)], 0.008), -0.015, 0.015)
    finish(fg, D, M["rubber"], bevel=0.0026)
    finish(cyl("fg_mount", 0.034, 0.16, 0.24, "X", 0, -0.002, segs=8), B, M["gunmetal"], bevel=0.0010)
    brutal_stock(M, -0.16, length=0.16, w=0.019)


RELOAD = {
    "length": 2.6,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Drum": (0.01, -0.040, -0.040)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.25, (0, 0, -0.01), (28, -6, 0)), (2.05, (0, 0, -0.01), (28, -6, 0)), (2.35, (0, 0, 0), (0, 0, 0)), (2.6, (0, 0, 0), (0, 0, 0))],
        "Drum": [(0.0, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0, 0), (0, 0, 0)), (0.60, (0, -0.06, -0.03), (-70, 0, 0)), (0.62, (0, -0.07, -0.03), (-70, 0, 0), 0.0),
                 (1.00, (0, -0.06, -0.03), (-70, 0, 0), 0.0), (1.02, (0, -0.06, -0.03), (-70, 0, 0)), (1.50, (0, 0, 0), (0, 0, 0)), (1.60, (0, 0, 0), (-8, 0, 0)), (1.70, (0, 0, 0), (0, 0, 0)), (2.6, (0, 0, 0), (0, 0, 0))],
    },
}
