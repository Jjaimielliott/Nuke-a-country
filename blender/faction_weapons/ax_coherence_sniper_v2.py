"""Axiom Collective - Coherence Sniper, v2 (precursor-machine redesign; v1 kept untouched). White + blue hard-light.

Unique to the sniper:
  * SPLIT RAIL BARREL: two long horizontal rails (left / right) with an exposed hard-light beam between them
  * FOCUSING FRAMES: five floating rectangular frames ring the rails, stepping down toward the muzzle
  * STACKED HARD-LIGHT SCOPE: three glowing frames hovering in a row above the body
  * an angular open SHOULDER FRAME (stock-like brace), floating flank plates, angular grip
Muzzle +X, top +Z, left +Y, metres.

Reload (re-focus): the rails part sideways -> the focusing frames slide back along them -> the beam
re-aligns and everything slides home.
"""
from axiom2_kit import *
import vy_family

GAME_ID = "AxiomCoherenceSniper"
ID = "AXCoherenceSniperV2"
TEXTURE_SETS = "per_group"
GLOW_PREVIEW = 2.2
BORE_Z = 0.040
FRAME_X = [0.180 + 0.115 * k for k in range(5)]
DETAILS = [((0.40, 0, 0.04), (0.45, -1.0, 0.3), 0.42), ((-0.15, 0, 0.09), (0.3, -1.0, 0.4), 0.40)]
CLOSEUPS = [("split rails + focusing frames", (0.420, 0, 0.040), (0.45, -1.0, 0.30), 0.34),
            ("hard-light scope + flank plates", (-0.140, -0.020, 0.080), (0.25, -1.0, 0.40), 0.36)]


def materials():
    import axiom2_kit
    return axiom2_kit.materials()


def build(M):
    # body: core spine, receiver block, upper deck, keel
    finish(prism("core", [(-0.455, 0.056, 0.024, 0.010, 0.004, 0.004), (-0.440, 0.060, 0.020, 0.014, 0.005, 0.005),
                          (0.090, 0.060, 0.020, 0.014, 0.005, 0.005), (0.110, 0.054, 0.026, 0.010, 0.004, 0.004)]), D, M["graphite"], bevel=0.0008)
    gap_glow(M, -0.420, 0.080, 0.0565, 0.0140, h=0.0040)
    for x in (-0.330, -0.170, -0.010):
        finish(box("gap_glow_v", (x, 0.0, 0.040), (0.0046, 0.030, 0.032)), G, M["glow"], bevel=0.0)
    rec = prism("receiver", [(-0.470, 0.084, 0.062, 0.014, 0.006, 0.003), (-0.440, 0.098, 0.059, 0.026, 0.012, 0.004),
                             (0.020, 0.098, 0.059, 0.026, 0.012, 0.004), (0.090, 0.082, 0.060, 0.018, 0.007, 0.003)])
    if high():
        cut(rec, [box("rec_line", (x, 0, 0.098), (0.0012, 0.07, 0.016)) for x in (-0.380, -0.250, -0.060)])
    finish(rec, B, M["silver"], bevel=0.0010)
    for sy in (1, -1):
        neon_top(M, -0.420, -0.010, 0.0980, w=0.0024, y=sy * 0.0130)
    neon(M, [(-0.430, 0.0640), (0.040, 0.0640)], 0.0262)
    keel = prism("keel", [(-0.440, 0.022, 0.006, 0.014, 0.002, 0.006), (-0.400, 0.022, -0.008, 0.018, 0.002, 0.009),
                          (0.060, 0.022, -0.008, 0.018, 0.002, 0.009), (0.100, 0.022, 0.010, 0.012, 0.002, 0.005)])
    cut(keel, [box("cell_win", (x, 0, 0.008), (0.040, 0.06, 0.010)) for x in (-0.060, -0.010, 0.040)])
    finish(keel, D, M["graphite"], bevel=0.0008)
    finish(prism("cell", [(-0.086, 0.015, 0.003, 0.012, 0.002, 0.002), (0.066, 0.015, 0.003, 0.012, 0.002, 0.002)]), G, M["plasma"], bevel=0.0)
    finish(box("keel_underlight", (-0.180, 0.0, -0.0088), (0.420, 0.0050, 0.0012)), G, M["glow"], bevel=0.0)
    flank_plates(M, [(-0.420, -0.336, 0.056, 0.022), (-0.326, -0.176, 0.058, 0.020), (-0.166, -0.016, 0.058, 0.020), (-0.006, 0.084, 0.054, 0.024)],
                 0.0150, t=0.0050)

    # stacked hard-light scope on two pylons
    for x in (-0.200, -0.080):
        finish(prism("pylon", [(x - 0.005, 0.112, 0.097, 0.006, 0.002, 0.0), (x + 0.005, 0.112, 0.097, 0.006, 0.002, 0.0)]), T, M["steel"], bevel=0.0004)
    finish(prism("scope_rail", [(-0.215, 0.116, 0.110, 0.008, 0.002, 0.001), (-0.065, 0.116, 0.110, 0.008, 0.002, 0.001)]), B, M["silver2"], bevel=0.0005)
    for k, x in enumerate((-0.190, -0.140, -0.090)):
        finish(frame_ring("scope_frame", (x, 0.0, 0.132), 0.036 - k * 0.004, 0.026 - k * 0.003, 0.0028, 0.0030), G, M["glow"], bevel=0.0)
        finish(frame_ring("scope_frame_in", (x, 0.0, 0.132), 0.022 - k * 0.003, 0.014 - k * 0.002, 0.0012, 0.0014), G, M["plasma"], bevel=0.0)

    # split rail barrel (each rail a moving part) + beam
    for tag, s in (("RailL", 1), ("RailR", -1)):
        with rig(tag):
            r = prism("rail", [(0.090, 0.054, 0.026, 0.0055, 0.003, 0.003), (0.600, 0.052, 0.028, 0.0050, 0.003, 0.003),
                               (0.740, 0.046, 0.034, 0.0030, 0.002, 0.002), (0.790, 0.041, 0.039, 0.0008, 0.0003, 0.0003)], yc=s * 0.0110)
            if high():
                cut(r, [box("rail_line", (x, s * 0.0165, 0.040), (0.0012, 0.004, 0.030)) for x in (0.150, 0.270, 0.390, 0.510, 0.630)])
            finish(r, B, M["silver"], bevel=0.0007)
            finish(box("rail_glow", (0.420, s * 0.0058, 0.040), (0.640, 0.0008, 0.014)), G, M["glow"], bevel=0.0)
            y0, y1 = sorted((s * 0.0161, s * 0.0174))
            finish(ext_xz("rail_neon", band([(0.110, 0.0300), (0.700, 0.0330)], 0.0026), y0, y1), G, M["glow"], bevel=0.0)
    finish(cyl("beam_core", 0.0030, 0.100, 0.760, "X", 0, BORE_Z, segs=8), G, M["plasma"], bevel=0.0)
    finish(shard("tip_shard", (0.800, 0.0, BORE_Z), 0.0050, stretch=2.0), G, M["glow"], bevel=0.0)

    # focusing frames (all one moving part)
    with rig("Frames"):
        for k, x in enumerate(FRAME_X):
            sy, sz = 0.054 - k * 0.0045, 0.050 - k * 0.0040
            finish(frame_yz("focus_frame", x, BORE_Z, sy, sz, 0.0050, 0.010), B, M["silver"] if k % 2 == 0 else M["silver2"], bevel=0.0008)
            finish(frame_yz("focus_frame_glow", x + 0.0058, BORE_Z, sy - 0.006, sz - 0.006, 0.0016, 0.0016), G, M["glow"], bevel=0.0)

    # grip + open angular shoulder frame
    ax_grip(M, -0.250, -0.004, s=1.0)
    sh = ext_xz("shoulder", [(-0.470, 0.072), (-0.470, 0.010), (-0.560, -0.020), (-0.590, -0.020), (-0.590, 0.090), (-0.560, 0.090)], -0.0120, 0.0120)
    cut(sh, [ext_xz("shoulder_hole", [(-0.490, 0.062), (-0.490, 0.020), (-0.556, -0.004), (-0.572, -0.004), (-0.572, 0.074), (-0.556, 0.074)], -0.03, 0.03)])
    finish(sh, B, M["silver"], bevel=0.0024, segs=1)
    finish(prism("butt_pad", [(-0.604, 0.088, -0.018, 0.014, 0.004, 0.004), (-0.590, 0.092, -0.022, 0.016, 0.005, 0.005)]), D, M["graphite"], bevel=0.0010)
    for sy in (1, -1):
        finish(ext_xz("shoulder_neon", band([(-0.484, 0.067), (-0.560, 0.0805), (-0.582, 0.0805)], 0.0030), *sorted((sy * 0.0120, sy * 0.0128))), G, M["glow"], bevel=0.0)


RELOAD = {
    "length": 2.4,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "RailL": (0.40, 0.011, BORE_Z), "RailR": (0.40, -0.011, BORE_Z), "Frames": (0.41, 0.0, BORE_Z)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, -0.005), (8, -3, 0)), (1.95, (0, 0, -0.005), (8, -3, 0)), (2.20, (0, 0, 0), (-2, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
        "RailL": [(0.0, (0, 0, 0), (0, 0, 0)), (0.24, (0, 0, 0), (0, 0, 0)), (0.48, (0, 0.010, 0), (0, 0, 0)), (1.70, (0, 0.010, 0), (0, 0, 0)),
                  (1.92, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
        "RailR": [(0.0, (0, 0, 0), (0, 0, 0)), (0.24, (0, 0, 0), (0, 0, 0)), (0.48, (0, -0.010, 0), (0, 0, 0)), (1.70, (0, -0.010, 0), (0, 0, 0)),
                  (1.92, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
        "Frames": [(0.0, (0, 0, 0), (0, 0, 0)), (0.48, (0, 0, 0), (0, 0, 0)), (0.90, (-0.070, 0, 0), (0, 0, 0)), (1.30, (-0.070, 0, 0), (0, 0, 0)),
                   (1.66, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
    },
}


def reload_fx(sc, empties, fps):
    vy_family.glow_keys(sc, fps, ((0.0, 8.0), (0.20, 18.0), (0.60, 3.0), (1.50, 3.0), (1.95, 30.0), (2.30, 8.0)))


def fx_shots(shoot, bounds, renders, prefix):
    vy_family.shot_fx(shoot, bounds, renders, prefix, (0.810, 0.0, BORE_Z), BLUE, dist=3.2, bolt_x=1.30, beam=True)
