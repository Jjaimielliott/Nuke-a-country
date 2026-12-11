"""Veydran Covenant - Energy Blade (melee, assassin). Original design (deliberately NOT a twin-prong sword):
a single long sweeping plasma scimitar with a hooked back-spur, projected from a carapace hilt with a
chrome emitter collar and a curved knuckle guard. Muzzle axis = blade axis (+X), grip along X too.
"""
from veydran_kit import *

GAME_ID = "VeydranEnergyBlade"
ID = "VYEnergyBlade"
DETAILS = [((0.0, 0, 0.0), (0.4, -1.0, 0.4), 0.30)]


def build(M):
    # hilt: wrapped organic grip, carapace pommel, emitter collar
    grip = loft("hilt", -0.16, 0.0, section([(-0.16, 0.014, -0.014, 0.013), (-0.08, 0.016, -0.016, 0.015), (0.0, 0.018, -0.018, 0.017)], p=2.0), na=28 if high() else 12)
    cut(grip, [box("wrap", (-0.14 + i * 0.018, 0, 0), (0.004, 0.05, 0.05), rot=[("Z", 25)]) for i in range(8)])
    finish(grip, D, M["flesh"], bevel=0.0015)
    pom = loft("pommel", -0.21, -0.155, section([(-0.21, 0.004, -0.010, 0.006), (-0.19, 0.022, -0.020, 0.020), (-0.155, 0.018, -0.016, 0.016)], p=2.2, ridge=0.006))
    finish(pom, B, M["carapace"], bevel=0.0012)
    finish(spike_ := cyl("pommel_spur", 0.008, -0.23, -0.205, "X", 0, -0.004, segs=6, r2=0.0004), B, M["violet"], bevel=0.0)
    col = loft("collar", 0.0, 0.05, section([(0.0, 0.022, -0.022, 0.022), (0.025, 0.030, -0.028, 0.026), (0.05, 0.020, -0.020, 0.018)], p=2.2, ridge=0.006))
    finish(col, B, M["violet"], bevel=0.0012)
    for s in (-1, 1):
        finish(rbox("collar_glow", (0.025, s * 0.026, 0.0), (0.030, 0.003, 0.010), 0.003), G, M["glow"], bevel=0.0)
    ring = cyl("emitter", 0.016, 0.048, 0.060, "X", 0, 0, segs=36)
    cut(ring, [cyl("em_hole", 0.010, 0.04, 0.07, "X", 0, 0, segs=36)])
    finish(ring, T, M["chrome"], bevel=0.0005)
    guard = ext_xz("guard", rounded(band([(0.040, -0.024), (0.020, -0.050), (-0.040, -0.060), (-0.120, -0.052), (-0.160, -0.030)], [0.010, 0.010, 0.009, 0.008, 0.007]), 0.003), -0.006, 0.006)
    finish(guard, B, M["carapace"], bevel=0.0024, angle=25, segs=3)

    # the plasma scimitar: thin double-edged sweep with a hooked back spur
    blade_pts = [(0.055, -0.010), (0.20, -0.024), (0.38, -0.030), (0.56, -0.016), (0.70, 0.020), (0.66, 0.030), (0.50, 0.018), (0.34, 0.020),
                 (0.22, 0.030), (0.16, 0.052), (0.12, 0.034), (0.055, 0.012)]
    bl = ext_xz("blade", rounded(blade_pts, [0.004, 0.010, 0.020, 0.020, 0.001, 0.010, 0.020, 0.010, 0.004, 0.001, 0.006, 0.004]), -0.0035, 0.0035)
    finish(bl, G, M["glow"], bevel=0.0025, angle=20, segs=2)
    core = ext_xz("blade_core", rounded([(0.07, -0.002), (0.30, -0.010), (0.52, -0.002), (0.30, 0.006), (0.07, 0.004)], 0.004), -0.0045, 0.0045)
    finish(core, T, M["chrome"], bevel=0.0010)
