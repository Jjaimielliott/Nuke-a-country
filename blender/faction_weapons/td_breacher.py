"""Terran Directorate - TD Breacher hatchet (melee).

Full-tang breaching axe: crescent blade with a ground edge and beard, rear spike,
skeletonised head, steel tang showing along the polymer scales, hex-bolted grip,
glass-breaker pommel. Handle along X (head at +X), blade edge up (+Z).
"""
from terran_kit import *

GAME_ID = "TerranBreacher"  # id in Config.Weapons / mesh names in Roblox
ID = "TDBreacherHatchet"
DETAILS = [((0.03, 0, 0.03), (0.5, -1.0, 0.45), 0.4), ((-0.28, 0, 0.0), (-0.5, -1.0, 0.45), 0.3)]


def build(M):
    CX, CZ, ER = 0.030, 0.040, 0.092  # blade edge arc
    edge = arc(CX, CZ, ER, 150, 32, n=16 if high() else 8)
    head_pts = [(0.000, -0.018), (0.000, 0.022), (-0.012, 0.052)] + edge + [(0.072, 0.052), (0.056, 0.022), (0.056, -0.018),
                                                                            (0.040, -0.072), (0.030, -0.098), (0.020, -0.072)]
    head = ext_xz("head", rounded(head_pts, [0.002, 0.004, 0.010] + [0.0] * len(edge) + [0.010, 0.004, 0.002, 0.006, 0.0015, 0.006]), -0.0055, 0.0055)
    cuts = [ext_xz("lighten1", rounded([(0.008, 0.050), (0.050, 0.050), (0.040, 0.078), (0.018, 0.078)], 0.006), -0.02, 0.02),
            cyl("lighten2", 0.0065, -0.02, 0.02, "Y", 0.028, -0.050, segs=24)]
    cut(head, cuts)
    finish(head, T, M["blade"], bevel=0.0008, angle=40)
    # honed cutting edge: a bright steel strip wrapping the crescent, slightly proud of both faces
    nn = 16 if high() else 8
    band = ext_xz("edge_band", arc(CX, CZ, ER + 0.0008, 151, 31, n=nn) + list(reversed(arc(CX, CZ, ER - 0.009, 151, 31, n=nn))), -0.0060, 0.0060)
    finish(band, T, M["bright"], bevel=0.0012, segs=3 if high() else 1)
    for x, z in ((0.012, 0.002), (0.044, 0.002)):
        for side in (-1, 1):
            hex_screw("head_bolt", (x, side * 0.0055, z), "Y", side, T, M["steel"], r=0.0035)

    # tang + scales
    tang = ext_xz("tang", rounded([(-0.330, -0.013), (0.030, -0.013), (0.030, 0.013), (-0.330, 0.013), (-0.345, 0.000)], 0.003), -0.0028, 0.0028)
    cut(tang, [cyl("lanyard", 0.0045, -0.02, 0.02, "Y", -0.318, 0.0, segs=20)])
    finish(tang, T, M["steel"], bevel=0.0006)
    for side in (-1, 1):
        sc = ext_xz("scale", rounded([(-0.305, -0.0115), (-0.010, -0.0115), (0.000, -0.009), (0.000, 0.009), (-0.010, 0.0115), (-0.305, 0.0125),
                                      (-0.318, 0.004), (-0.318, -0.004)], [0.003, 0.006, 0.003, 0.003, 0.006, 0.003, 0.004, 0.004]),
                    side * 0.0026, side * 0.0115)
        sc_cuts = fine([box("wrap", (-0.250 + i * 0.016, side * 0.0115, 0.0), (0.004, 0.004, 0.03), rot=[("Y", 25)]) for i in range(12)])
        cut(sc, sc_cuts)
        finish(sc, D, M["polymer"], bevel=0.0026, segs=4 if high() else 2)
        for x in (-0.270, -0.150, -0.040):
            hex_screw("scale_bolt", (x, side * 0.0115, 0.0), "Y", side, T, M["steel"], r=0.0032)
        chev = rbox("scale_mark", (-0.090, side * 0.0114, 0.0), (0.040, 0.0016, 0.006), 0.002)
        finish(chev, B, M["accent"], bevel=0.0003)
    guard = rbox("guard", (-0.004, 0, 0.0), (0.010, 0.030, 0.034), 0.004, axis="X")
    finish(guard, B, M["armour"], bevel=0.0012)
    pommel = lathe("pommel", [(-0.330, 0.014), (-0.345, 0.0145), (-0.356, 0.010), (-0.366, 0.003), (-0.368, 0.0)], "X", 0, 0, segs=28)
    finish(pommel, B, M["armour"], bevel=0.0008)
    finish(lathe("breaker", [(-0.366, 0.0035), (-0.376, 0.0010), (-0.378, 0.0)], "X", 0, 0, segs=16), T, M["bright"], bevel=0.0)
