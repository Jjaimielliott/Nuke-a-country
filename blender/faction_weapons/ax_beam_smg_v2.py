"""Axiom Collective - Beam SMG, v2 (precursor-machine redesign; v1 kept untouched). White + blue hard-light.

Unique to the SMG:
  * TRI-BLADE CROWN: three angular blades radiate around the bore (120 degrees apart) with a hex focus ring
  * a tall boxy housing with an angular CARRY ARCH (open frame) on top, neon inside the arch
  * a vertical angular FOREGRIP with a hard-light edge, floating flank plates, chevron tail
Muzzle +X, top +Z, left +Y, metres.

Reload (crown turn): the hood lifts -> the crown spins a third of a turn, re-indexing a cool blade set ->
hood drops, crown flares.
"""
from axiom2_kit import *
import vy_family

GAME_ID = "AxiomBeamSMG"
ID = "AXBeamSMGV2"
TEXTURE_SETS = "per_group"
GLOW_PREVIEW = 2.2
BORE_Z = 0.046
DETAILS = [((0.22, 0, 0.046), (0.5, -1.0, 0.3), 0.26), ((-0.05, 0, 0.09), (0.3, -1.0, 0.45), 0.30)]
CLOSEUPS = [("tri-blade crown (turns on reload)", (0.220, 0, 0.046), (0.55, -1.0, 0.3), 0.22),
            ("carry arch + hood", (-0.050, 0, 0.100), (0.25, -1.0, 0.45), 0.26)]


def materials():
    import axiom2_kit
    return axiom2_kit.materials()


def build(M):
    finish(prism("core", [(-0.205, 0.062, 0.026, 0.012, 0.004, 0.004), (-0.190, 0.066, 0.022, 0.015, 0.005, 0.005),
                          (0.150, 0.066, 0.022, 0.015, 0.005, 0.005), (0.170, 0.060, 0.030, 0.011, 0.004, 0.004)]), D, M["graphite"], bevel=0.0008)
    gap_glow(M, -0.180, 0.140, 0.0650, 0.0150, h=0.0040)
    for x in (-0.110, 0.000):
        finish(box("gap_glow_v", (x, 0.0, 0.046), (0.0046, 0.032, 0.034)), G, M["glow"], bevel=0.0)
    for sy in (1, -1):
        finish(box("core_band", (-0.020, sy * 0.0155, 0.0270), (0.300, 0.0012, 0.0034)), G, M["glow"], bevel=0.0)

    # tall housing (lower) + hood (moves) + carry arch on the hood
    low = prism("housing", [(-0.215, 0.026, 0.004, 0.018, 0.002, 0.007), (-0.195, 0.026, -0.006, 0.026, 0.002, 0.010),
                            (0.110, 0.026, -0.006, 0.026, 0.002, 0.010), (0.140, 0.026, 0.006, 0.018, 0.002, 0.006)])
    cut(low, [box("cell_win", (x, 0.0, 0.010), (0.030, 0.08, 0.010)) for x in (-0.070, -0.030)])
    finish(low, B, M["silver"], bevel=0.0010)
    finish(prism("cell", [(-0.090, 0.016, 0.004, 0.020, 0.002, 0.002), (-0.010, 0.016, 0.004, 0.020, 0.002, 0.002)]), G, M["plasma"], bevel=0.0)
    finish(box("keel_underlight", (-0.040, 0.0, -0.0068), (0.260, 0.0060, 0.0012)), G, M["glow"], bevel=0.0)
    with rig("Hood"):
        hood = prism("hood", [(-0.218, 0.084, 0.068, 0.016, 0.007, 0.002), (-0.196, 0.096, 0.067, 0.027, 0.012, 0.003),
                              (0.100, 0.096, 0.067, 0.027, 0.012, 0.003), (0.140, 0.082, 0.068, 0.018, 0.007, 0.002)])
        if high():
            cut(hood, [box("hood_line", (x, 0, 0.096), (0.0012, 0.07, 0.016)) for x in (-0.150, -0.060, 0.050)])
        finish(hood, B, M["silver"], bevel=0.0010)
        for sy in (1, -1):
            neon_top(M, -0.180, 0.090, 0.0960, w=0.0024, y=sy * 0.0140)
        neon(M, [(-0.190, 0.0712), (0.120, 0.0712)], 0.0272)
        arch = ext_xz("arch", [(-0.150, 0.094), (-0.130, 0.132), (0.020, 0.132), (0.050, 0.094), (0.032, 0.094), (0.012, 0.120), (-0.116, 0.120), (-0.132, 0.094)],
                      -0.0080, 0.0080)
        finish(arch, B, M["silver2"], bevel=0.0020, segs=1)
        finish(ext_xz("arch_neon", band([(-0.122, 0.1195), (0.008, 0.1195)], 0.0030), -0.0050, 0.0050), G, M["glow"], bevel=0.0)
        for x in (-0.170, 0.070):
            finish(box("hood_stud", (x, 0.0, 0.0975), (0.010, 0.012, 0.003)), T, M["steel"], bevel=0.0004)

    flank_plates(M, [(-0.190, -0.114, 0.062, 0.028), (-0.106, -0.004, 0.062, 0.028), (0.004, 0.106, 0.062, 0.028)], 0.0160, t=0.0050)

    # tri-blade crown (moves) around a hex focus ring
    with rig("Crown"):
        finish(frame_yz("crown_collar", 0.152, BORE_Z, 0.050, 0.050, 0.008, 0.014, sides=6, rot=30), B, M["silver2"], bevel=0.0008)
        finish(frame_yz("crown_collar_glow", 0.160, BORE_Z, 0.036, 0.036, 0.0024, 0.0024, sides=6, rot=30), G, M["glow"], bevel=0.0)
        for k in range(3):
            ang = 90 + 120 * k
            bl = prism("crown_blade", [(0.150, BORE_Z + 0.026, BORE_Z + 0.010, 0.0060, 0.003, 0.002), (0.220, BORE_Z + 0.024, BORE_Z + 0.009, 0.0050, 0.003, 0.002),
                                       (0.262, BORE_Z + 0.018, BORE_Z + 0.008, 0.0030, 0.0015, 0.001), (0.286, BORE_Z + 0.011, BORE_Z + 0.008, 0.0008, 0.0003, 0.0003)])
            if high():
                cut(bl, [box("cb_line", (x, 0, BORE_Z + 0.022), (0.0012, 0.03, 0.010)) for x in (0.190, 0.230)])
            rotate(bl, ang - 90, "X", (0, 0, BORE_Z))
            finish(bl, B, M["silver"], bevel=0.0007)
            g = box("crown_blade_glow", (0.215, 0.0, BORE_Z + 0.0085), (0.110, 0.0070, 0.0016))
            rotate(g, ang - 90, "X", (0, 0, BORE_Z))
            finish(g, G, M["glow"], bevel=0.0)
    finish(shard("focus", (0.250, 0.0, BORE_Z), 0.0058, stretch=1.7), G, M["glow"], bevel=0.0)
    finish(cyl("beam_core", 0.0030, 0.150, 0.240, "X", 0, BORE_Z, segs=8), G, M["plasma"], bevel=0.0)

    # vertical foregrip with a hard-light edge
    fg = ext_xz("foregrip", [(0.060, -0.004), (0.100, -0.004), (0.090, -0.080), (0.070, -0.088), (0.056, -0.080)], -0.0110, 0.0110)
    if high():
        cut(fg, [box("fg_groove", (0.078, 0, -0.020 - k * 0.012), (0.06, 0.04, 0.0014)) for k in range(5)])
    finish(fg, D, M["graphite"], bevel=0.0028, segs=1)
    for sy in (1, -1):
        finish(ext_xz("fg_plate", [(0.074, -0.008), (0.096, -0.008), (0.088, -0.070), (0.076, -0.076)], *sorted((sy * 0.0110, sy * 0.0130))), B, M["silver"], bevel=0.0007, segs=1)
        finish(ext_xz("fg_neon", band([(0.064, -0.010), (0.060, -0.078)], 0.0030), *sorted((sy * 0.0110, sy * 0.0118))), G, M["glow"], bevel=0.0)

    ax_grip(M, -0.108, -0.006, s=1.0)
    chevron_tail(M, -0.222, 0.046, n=3, w0=0.020, h0=0.030, step=0.018)


RELOAD = {
    "length": 1.8,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Hood": (-0.040, 0.0, 0.080), "Crown": (0.150, 0.0, BORE_Z)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.16, (0, 0, -0.004), (10, -4, 0)), (1.40, (0, 0, -0.004), (10, -4, 0)), (1.60, (0, 0, 0), (-2, 0, 0)), (1.8, (0, 0, 0), (0, 0, 0))],
        "Hood": [(0.0, (0, 0, 0), (0, 0, 0)), (0.16, (0, 0, 0), (0, 0, 0)), (0.36, (0, 0, 0.014), (0, 0, 0)), (1.30, (0, 0, 0.014), (0, 0, 0)),
                 (1.48, (0, 0, 0), (0, 0, 0)), (1.8, (0, 0, 0), (0, 0, 0))],
        "Crown": [(0.0, (0, 0, 0), (0, 0, 0)), (0.36, (0, 0, 0), (0, 0, 0)), (0.50, (0.010, 0, 0), (0, 0, 0)), (1.10, (0.010, 0, 0), (120, 0, 0)),
                  (1.26, (0, 0, 0), (120, 0, 0)), (1.8, (0, 0, 0), (120, 0, 0))],
    },
}


def reload_fx(sc, empties, fps):
    vy_family.glow_keys(sc, fps, ((0.0, 8.0), (0.16, 20.0), (0.50, 3.0), (1.10, 3.0), (1.30, 28.0), (1.70, 8.0)))


def fx_shots(shoot, bounds, renders, prefix):
    vy_family.shot_fx(shoot, bounds, renders, prefix, (0.290, 0.0, BORE_Z), BLUE, dist=1.9, bolt_x=0.75, beam=False)
