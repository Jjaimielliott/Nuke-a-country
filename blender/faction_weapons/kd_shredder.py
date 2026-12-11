"""Kethar Dominion - Shredder (primary, shrapnel shotgun). Original design: a top-heavy black pump shotgun with a
stacked twin barrel under a saw-blade top rib, a crimson shrapnel tube magazine with glowing shell
windows, a spiked pump and a hooked skeletal stock.

Reload: the pump racks back, two shrapnel shells drop in through the loading gate, pump slams forward.
"""
from kethar_kit import *

GAME_ID = "KetharShredder"
ID = "KDShredder"
DETAILS = [((0.18, 0, 0.0), (0.45, -1.0, 0.35), 0.38)]


def build(M):
    rec = loft("receiver", -0.16, 0.12, section([(-0.16, 0.034, -0.032, 0.022), (-0.08, 0.042, -0.040, 0.026), (0.12, 0.040, -0.036, 0.026)], p=4.0), na=24 if high() else 12)
    cut(rec, [rbox("gate", (0.02, 0, -0.040), (0.06, 0.016, 0.014), 0.003, axis="Z")])
    finish(rec, B, M["gunmetal"], bevel=0.0014)
    plate_spikes(M, [(-0.14, 0.030), (0.10, 0.030), (0.12, 0.010), (0.06, -0.004), (0.00, 0.008), (-0.06, -0.010), (-0.14, -0.002)], 0.0262, thick=0.0035, mat="crimson")
    for z in (0.016, -0.010):
        finish(cyl("barrel", 0.0130, 0.10, 0.46, "X", 0, z, segs=8), B, M["gunmetal"], bevel=0.0008)
        mz = cyl("muzzle", 0.0160, 0.45, 0.47, "X", 0, z, segs=8)
        cut(mz, [cyl("mz_bore", 0.0095, 0.44, 0.48, "X", 0, z, segs=16)])
        finish(mz, B, M["black"], bevel=0.0006)
    rib = ext_xz("saw_rib", saw(0.10, 0.44, 0.030, 9, 0.016, back=0.55) + [(0.44, 0.026), (0.10, 0.026)], -0.004, 0.004)
    finish(rib, B, M["black"], bevel=0.0006)
    tube = cyl("shrapnel_tube", 0.0130, 0.10, 0.42, "X", 0, -0.036, segs=8)
    cut(tube, [rbox("shell_win", (0.16 + i * 0.06, s * 0.013, -0.036), (0.026, 0.008, 0.010), 0.003) for s in (-1, 1) for i in range(4)])
    finish(tube, B, M["crimson"], bevel=0.0008)
    finish(cyl("shell_glow", 0.0100, 0.12, 0.40, "X", 0, -0.036, segs=12), G, M["glow"], bevel=0.0)
    with rig("Pump"):
        pump = rbox("pump", (0.25, 0, -0.040), (0.10, 0.040, 0.030), 0.008, axis="X")
        cut(pump, [box("pump_rib", (0.21 + i * 0.016, 0, -0.056), (0.005, 0.06, 0.008)) for i in range(6)])
        finish(pump, D, M["rubber"], bevel=0.0024)
        for s in (-1, 1):
            finish(spike("pump_spike", (0.25, s * 0.020, -0.050), (0.2, s * 1.0, -0.5), 0.020, 0.005), T, M["bone"], bevel=0.0)
    with rig("Shells"):
        for k in range(2):
            finish(cyl("shell", 0.0090, -0.004 + k * 0.034, 0.024 + k * 0.034, "X", 0, -0.052, segs=12), B, M["crimson"], bevel=0.0005)
            finish(cyl("shell_base", 0.0094, -0.008 + k * 0.034, -0.002 + k * 0.034, "X", 0, -0.052, segs=12), T, M["bone"], bevel=0.0)
    grip(M, -0.050, -0.032, h=0.105, w=0.032)
    trigger(M, -0.016, -0.034)
    brutal_stock(M, -0.16, length=0.20, w=0.018)


RELOAD = {
    "length": 2.2,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Pump": (0.25, 0.0, -0.040), "Shells": (0.02, 0.0, -0.052)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, -0.01), (-24, -6, 0)), (1.70, (0, 0, -0.01), (-24, -6, 0)), (1.95, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
        "Shells": [(0.0, (0, 0, 0), (0, 0, 0), 0.0), (0.30, (0, 0, -0.10), (0, 0, 0), 0.0), (0.32, (0, 0, -0.10), (0, 0, 0)), (0.60, (0, 0, 0), (0, 0, 0)), (0.62, (0, 0, 0), (0, 0, 0), 0.0),
                   (0.80, (0, 0, -0.10), (0, 0, 0), 0.0), (0.82, (0, 0, -0.10), (0, 0, 0)), (1.10, (0, 0, 0), (0, 0, 0)), (1.12, (0, 0, 0), (0, 0, 0), 0.0), (2.2, (0, 0, 0), (0, 0, 0), 0.0)],
        "Pump": [(0.0, (0, 0, 0), (0, 0, 0)), (1.30, (0, 0, 0), (0, 0, 0)), (1.42, (-0.070, 0, 0), (0, 0, 0)), (1.55, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
    },
}
