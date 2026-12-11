"""Kethar Dominion - Crystal Shotgun (primary, close range, OVERLOAD). Original design: a wide brutal shotgun with
a split-open top breech showing a magazine of crimson crystal shards, rows of crystals erupting along both
flanks, a broad flared muzzle with fangs, crimson armour and an overload capacitor that glows on the side.
Overload (game mechanic): firing with the capacitor full bursts the crystals in an explosion.

Reload (crystal): breech opens -> crystal shard pack loads -> breech seals.
"""
from kethar_kit import *

GAME_ID = "KetharCrystalShotgun"
ID = "KDCrystalShotgun"
DETAILS = [((0.06, 0, 0.06), (0.45, -1.0, 0.55), 0.40), ((0.36, 0, 0.0), (0.6, -1.0, 0.2), 0.36)]


def build(M):
    sec = section([(-0.18, 0.044, -0.036, 0.030), (-0.08, 0.052, -0.044, 0.034), (0.20, 0.050, -0.040, 0.034), (0.36, 0.040, -0.032, 0.030)], p=4.2)
    body = loft("body", -0.18, 0.36, sec, na=28 if high() else 14)
    cut(body, [rbox("breech", (0.02, 0, 0.050), (0.18, 0.040, 0.030), 0.005, axis="Z")] +
        [box("flank_cut", (0.10 + i * 0.05, s * 0.034, 0.010), (0.022, 0.010, 0.040), rot=[("Y", -30)]) for s in (-1, 1) for i in range(4)])
    finish(body, B, M["gunmetal"], bevel=0.0016)
    plate_spikes(M, [(-0.16, 0.038), (0.30, 0.038), (0.34, 0.010), (0.28, -0.010), (0.22, 0.002), (0.16, -0.016), (0.08, -0.004), (0.0, -0.020), (-0.08, -0.006), (-0.16, -0.020)],
                 0.0342, thick=0.004, mat="crimson")
    # flank crystals erupting from the cuts (static)
    for s in (-1, 1):
        for i in range(4):
            a = math.radians(-30)
            c = crystal("flank_crystal", (0.10 + i * 0.05, s * 0.030, 0.010), (math.sin(a) * 0.6, s * 0.9, 0.5), 0.040 - i * 0.004, 0.0075)
            finish(c, G, M["crystal"], bevel=0.0)
    # overload capacitor on the right flank
    cap = cyl("overload_cap", 0.016, -0.12, -0.02, "X", -0.040, 0.010, segs=8)
    finish(cap, B, M["black"], bevel=0.0010)
    finish(cyl("overload_core", 0.012, -0.11, -0.03, "X", -0.044, 0.010, segs=8), G, M["glow"], bevel=0.0)
    # crystal shard pack in the breech (reload part) + breech covers
    with rig("Pack"):
        finish(rbox("pack_base", (0.02, 0, 0.040), (0.16, 0.034, 0.010), 0.003, axis="Z"), D, M["black"], bevel=0.0006)
        for i in range(6):
            for y in (-0.010, 0.010):
                c = crystal("shard", (-0.045 + i * 0.026, y, 0.044), (-0.35, y * 3, 1.0), 0.050 + (i % 2) * 0.012, 0.0080)
                finish(c, G, M["crystal"], bevel=0.0)
    for tag, s in (("CoverL", 1), ("CoverR", -1)):
        with rig(tag):
            cv = ext_xz("breech_cover", saw(-0.07, 0.11, 0.064, 6, 0.012, back=0.5) + [(0.11, 0.044), (-0.07, 0.044)], min(s * 0.020, s * 0.032), max(s * 0.020, s * 0.032))
            finish(cv, B, M["black"], bevel=0.0010)
    # broad fanged muzzle
    mz = loft("muzzle", 0.34, 0.45, section([(0.34, 0.030, -0.026, 0.028), (0.42, 0.036, -0.032, 0.034), (0.45, 0.040, -0.036, 0.038)], p=3.0), na=24)
    cut(mz, [loft("muzzle_bore", 0.33, 0.47, section([(0.33, 0.018, -0.014, 0.020), (0.47, 0.028, -0.024, 0.030)], p=3.0), na=24)])
    finish(mz, B, M["gunmetal"], bevel=0.0012)
    for k, (y, z) in enumerate(((0.030, 0.034), (-0.030, 0.034), (0.030, -0.030), (-0.030, -0.030), (0.0, 0.040))):
        finish(spike("fang", (0.445, y, z), (1.0, y * 3, z * 3), 0.030, 0.0050), T, M["bone"], bevel=0.0)
    finish(rbox("muzzle_glow", (0.36, 0, 0.002), (0.02, 0.040, 0.030), 0.006, axis="X"), G, M["glow"], bevel=0.0)
    grip(M, -0.040, -0.036, h=0.110, w=0.034)
    trigger(M, -0.004, -0.038)
    fg = ext_xz("pump", rounded([(0.10, -0.036), (0.26, -0.036), (0.25, -0.060), (0.11, -0.062)], 0.008), -0.026, 0.026)
    cut(fg, [box("pump_rib", (0.12 + i * 0.022, 0, -0.062), (0.006, 0.06, 0.008)) for i in range(6)])
    finish(fg, D, M["rubber"], bevel=0.0030)
    brutal_stock(M, -0.18, length=0.20, w=0.019)


RELOAD = {
    "length": 2.4,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Pack": (0.02, 0.0, 0.044), "CoverL": (0.02, 0.026, 0.044), "CoverR": (0.02, -0.026, 0.044)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.25, (0, 0, -0.01), (24, -6, 0)), (1.85, (0, 0, -0.01), (24, -6, 0)), (2.10, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
        "CoverL": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, 0), (0, 0, 0)), (0.40, (0, 0, 0), (-70, 0, 0)), (1.55, (0, 0, 0), (-70, 0, 0)), (1.70, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
        "CoverR": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, 0), (0, 0, 0)), (0.40, (0, 0, 0), (70, 0, 0)), (1.55, (0, 0, 0), (70, 0, 0)), (1.70, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
        "Pack": [(0.0, (0, 0, 0), (0, 0, 0)), (0.42, (0, 0, 0), (0, 0, 0)), (0.65, (0, 0, 0.16), (0, -20, 0)), (0.67, (0, 0, 0.17), (0, -20, 0), 0.0),
                 (0.95, (0, 0, 0.16), (0, 0, 0), 0.0), (0.97, (0, 0, 0.16), (0, 0, 0)), (1.35, (0, 0, 0.004), (0, 0, 0)), (1.45, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
    },
}
