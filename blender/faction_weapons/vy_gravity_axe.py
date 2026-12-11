"""Veydran Covenant - Gravity Axe (melee, area shockwave). Original design after the Veydran sheet: a long
gunmetal haft with chrome bands and glow rings, a violet crescent axe head with a glowing plasma edge,
a hooked back blade, a caged gravity-core orb at the head and a spiked counterweight.
Head toward +X (the "muzzle" axis), hands around the origin.
"""
from veydran_kit import *

GAME_ID = "VeydranGravityAxe"
ID = "VYGravityAxe"
DETAILS = [((0.52, 0, 0.0), (0.3, -1.0, 0.3), 0.40)]


def build(M):
    finish(cyl("haft", 0.0120, -0.38, 0.56, "X", 0, 0, segs=24), D, M["gunmetal"], bevel=0.0)
    for x in (-0.30, -0.10, 0.12, 0.34):
        finish(cyl("band", 0.0150, x - 0.008, x + 0.008, "X", 0, 0, segs=24), T, M["chrome"], bevel=0.0006)
        finish(cyl("band_glow", 0.0140, x + 0.010, x + 0.014, "X", 0, 0, segs=24), G, M["glow"], bevel=0.0)
    gr = loft("grip", -0.22, -0.02, section([(-0.22, 0.015, -0.015, 0.015), (-0.12, 0.016, -0.016, 0.016), (-0.02, 0.015, -0.015, 0.015)], p=2.0), na=20)
    cut(gr, [box("wrap", (-0.21 + i * 0.022, 0, 0), (0.005, 0.05, 0.05), rot=[("Z", 30)]) for i in range(9)])
    finish(gr, D, M["flesh"], bevel=0.0012)
    cw = loft("counterweight", -0.44, -0.37, section([(-0.44, 0.004, -0.004, 0.004), (-0.41, 0.026, -0.026, 0.020), (-0.37, 0.018, -0.018, 0.016)], p=1.6))
    finish(cw, B, M["violet"], bevel=0.0012)
    finish(cyl("cw_spike", 0.012, -0.50, -0.435, "X", 0, 0, segs=5, r2=0.0005), T, M["chrome"], bevel=0.0)

    # head: socket, crescent blade with plasma edge, hooked back blade, caged gravity core
    sock = loft("socket", 0.44, 0.60, section([(0.44, 0.030, -0.030, 0.020), (0.52, 0.044, -0.044, 0.026), (0.60, 0.030, -0.030, 0.018)], p=2.4, ridge=0.006))
    finish(sock, B, M["carapace"], bevel=0.0015)
    crescent = [(0.46, 0.030), (0.50, 0.090), (0.48, 0.160), (0.42, 0.220), (0.52, 0.190), (0.60, 0.130), (0.64, 0.060), (0.66, 0.000),
                (0.64, -0.060), (0.60, -0.130), (0.52, -0.190), (0.42, -0.220), (0.48, -0.160), (0.50, -0.090), (0.46, -0.030)]
    head = ext_xz("crescent", rounded(crescent, [0.004, 0.012, 0.012, 0.001, 0.016, 0.020, 0.020, 0.010, 0.020, 0.020, 0.016, 0.001, 0.012, 0.012, 0.004]), -0.009, 0.009)
    cut(head, [rbox("head_win", (0.56, 0, 0.0), (0.030, 0.03, 0.120), 0.012)])
    finish(head, B, M["violet"], bevel=0.0030, angle=25, segs=3)
    edge = ext_xz("plasma_edge", rounded(band([(0.43, 0.215), (0.53, 0.180), (0.62, 0.110), (0.665, 0.0), (0.62, -0.110), (0.53, -0.180), (0.43, -0.215)], 0.012), 0.004), -0.0045, 0.0045)
    finish(edge, G, M["glow"], bevel=0.0012)
    back = ext_xz("back_blade", rounded([(0.44, 0.020), (0.38, 0.050), (0.32, 0.090), (0.36, 0.040), (0.40, -0.010)], 0.004), -0.006, 0.006)
    finish(back, B, M["carapace"], bevel=0.0018)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=0.022)
    core = mesh_object("gravity_core", bm)
    core.data.transform(Matrix.Translation((0.56, 0, 0)))
    finish(core, G, M["glow"], bevel=0.0)
    for a in (0, 60, 120):
        cage = cyl("cage", 0.030, -0.003, 0.003, "Y", 0, 0, segs=36)
        cut(cage, [cyl("cage_hole", 0.026, -0.01, 0.01, "Y", 0, 0, segs=36)])
        rotate(cage, a, "X", (0, 0, 0))
        move(cage, (0.56, 0, 0))
        finish(cage, T, M["chrome"], bevel=0.0004)
    finish(cyl("top_spike", 0.010, 0.60, 0.70, "X", 0, 0, segs=5, r2=0.0005), B, M["violet"], bevel=0.0)
