"""Kethar Dominion - Spike Pistol (sidearm; free faction starter). Original design: a heavy black slab-sided
pistol with a jagged crimson frame, twin blade fins along the barrel, red plasma heating coils and a
top-loading rack of bone-steel spikes (the ammunition) that you can see.

Reload (spike ammunition): rack lifts out of the top -> a fresh rack drops in -> the crimson lever slams shut.
"""
from kethar_kit import *

GAME_ID = "KetharSpikePistol"
ID = "KDSpikePistol"
DETAILS = [((0.06, 0, 0.03), (0.55, -1.0, 0.45), 0.30)]


def build(M):
    sl = loft("slide", -0.065, 0.135, section([(-0.065, 0.040, -0.004, 0.015), (0.0, 0.046, -0.010, 0.017), (0.10, 0.044, -0.010, 0.017), (0.135, 0.034, -0.004, 0.013)], p=4.5),
              na=28 if high() else 14)
    cut(sl, [rbox("rack_well", (0.030, 0, 0.044), (0.100, 0.014, 0.020), 0.003, axis="Z")] +
        [box("coil_slot", (0.000 + i * 0.022, s * 0.017, 0.012), (0.006, 0.006, 0.020), rot=[("Y", -20)]) for s in (-1, 1) for i in range(5)])
    finish(sl, B, M["gunmetal"], bevel=0.0012, angle=30)
    for s in (-1, 1):
        for i in range(5):
            finish(box("coil_glow", (0.000 + i * 0.022, s * 0.0152, 0.012), (0.004, 0.002, 0.016), rot=[("Y", -20)]), G, M["glow"], bevel=0.0)
    plate_spikes(M, [(-0.060, 0.000), (0.110, 0.000), (0.130, -0.012), (0.090, -0.018), (0.070, -0.008), (0.040, -0.020), (0.010, -0.010), (-0.030, -0.020), (-0.060, -0.012)],
                 0.0165, thick=0.003, mat="crimson")
    # twin blade fins along the barrel + muzzle teeth
    for s in (-1, 1):
        fin = ext_xz("fin", saw(0.04, 0.17, 0.004, 4, 0.010, back=0.6) + [(0.17, -0.002), (0.04, -0.002)], s * 0.020 - 0.002, s * 0.020 + 0.002)
        finish(fin, B, M["black"], bevel=0.0006)
    finish(cyl("barrel", 0.0080, 0.12, 0.165, "X", 0, 0.018, segs=8), D, M["black"], bevel=0.0006)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        finish(spike("muzzle_tooth", (0.160, 0.010 * math.cos(a), 0.018 + 0.010 * math.sin(a)), (1.0, 0.4 * math.cos(a), 0.4 * math.sin(a)), 0.020, 0.0035), T, M["bone"], bevel=0.0)

    # spike rack (ammunition), visible on top
    with rig("Rack"):
        rk = rbox("rack", (0.030, 0, 0.040), (0.096, 0.012, 0.010), 0.002, axis="Z")
        finish(rk, D, M["black"], bevel=0.0006)
        for i in range(6):
            finish(spike("ammo_spike", (-0.012 + i * 0.016, 0, 0.044), (0.55, 0, 1.0), 0.026, 0.0042, sides=4), T, M["bone"], bevel=0.0)
            finish(cyl("spike_seat", 0.0030, 0.041, 0.046, "Z", -0.012 + i * 0.016, 0, segs=12), G, M["glow"], bevel=0.0)
    with rig("Lever"):
        lv = ext_xz("lever", rounded([(-0.070, 0.030), (-0.058, 0.030), (-0.050, 0.056), (-0.062, 0.058)], 0.002), -0.007, 0.007)
        finish(lv, T, M["crimson"], bevel=0.0006)

    frame = ext_xz("frame", rounded([(-0.060, -0.004), (0.110, -0.004), (0.110, -0.018), (-0.055, -0.020)], 0.003), -0.014, 0.014)
    finish(frame, D, M["black"], bevel=0.0012)
    grip(M, -0.004, -0.016, h=0.092, w=0.030)
    trigger(M, 0.024, -0.018)


RELOAD = {
    "length": 1.8,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Rack": (0.030, 0.0, 0.040), "Lever": (-0.064, 0.0, 0.030)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, -0.005), (0, 22, 0)), (1.30, (0, 0, -0.005), (0, 22, 0)), (1.50, (0, 0, 0), (0, -4, 0)), (1.8, (0, 0, 0), (0, 0, 0))],
        "Lever": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, 0), (0, 0, 0)), (0.35, (0, 0, 0), (0, -50, 0)), (1.20, (0, 0, 0), (0, -50, 0)), (1.30, (0, 0, 0), (0, 0, 0)), (1.8, (0, 0, 0), (0, 0, 0))],
        "Rack": [(0.0, (0, 0, 0), (0, 0, 0)), (0.35, (0, 0, 0), (0, 0, 0)), (0.55, (0, 0, 0.10), (0, 0, 0)), (0.57, (0, 0, 0.11), (0, 0, 0), 0.0),
                 (0.75, (0, 0, 0.11), (0, 0, 0), 0.0), (0.77, (0, 0, 0.10), (0, 0, 0)), (1.05, (0, 0, 0.002), (0, 0, 0)), (1.12, (0, 0, 0), (0, 0, 0)), (1.8, (0, 0, 0), (0, 0, 0))],
    },
}
