"""Axiom Collective - Laser Pistol, v2 (precursor-machine redesign; v1 kept untouched). White + blue hard-light.

Unique to the pistol:
  * SIDE VANES: the emitter is two horizontal vanes left and right of the bore (the rifle's fork is vertical)
  * HEX LENS: a floating hexagonal hard-light ring with a lens shard between the vanes
  * TOP CELL: a glowing energy cell lies in a groove along the top slab
  * floating flank plates with glyphs, a short chevron tail, angular grip
Muzzle +X, top +Z, left +Y, metres.

Reload (vent + swap): the vanes swing open sideways -> the top cell lifts out and flips -> drops back in
-> vanes close and the lens re-ignites.
"""
from axiom2_kit import *
import vy_family

GAME_ID = "AxiomLaserPistol"
ID = "AXLaserPistolV2"
TEXTURE_SETS = "per_group"
GLOW_PREVIEW = 2.2
BORE_Z = 0.026
DETAILS = [((0.13, 0, 0.026), (0.5, -1.0, 0.35), 0.20), ((0.0, 0, 0.05), (0.3, -1.0, 0.5), 0.22)]
CLOSEUPS = [("side vanes + hex lens", (0.150, 0, 0.026), (0.55, -1.0, 0.35), 0.18),
            ("top cell (lifts on reload)", (0.000, 0, 0.064), (0.25, -1.0, 0.6), 0.20)]


def materials():
    import axiom2_kit
    return axiom2_kit.materials()


def build(M):
    # core + keel (graphite), hard-light seams
    finish(prism("core", [(-0.070, 0.040, 0.012, 0.010, 0.004, 0.003), (-0.060, 0.042, 0.010, 0.012, 0.004, 0.004),
                          (0.090, 0.042, 0.010, 0.012, 0.004, 0.004), (0.100, 0.038, 0.014, 0.010, 0.003, 0.003)]), D, M["graphite"], bevel=0.0008)
    finish(prism("keel", [(-0.060, 0.012, 0.000, 0.012, 0.001, 0.005), (0.070, 0.012, -0.002, 0.012, 0.001, 0.005),
                          (0.090, 0.012, 0.004, 0.008, 0.001, 0.003)]), D, M["graphite"], bevel=0.0008)
    gap_glow(M, -0.055, 0.085, 0.0410, 0.0120, h=0.0036)
    for sy in (1, -1):
        finish(box("core_band", (0.010, sy * 0.0125, 0.0130), (0.140, 0.0012, 0.0030)), G, M["glow"], bevel=0.0)
    finish(box("keel_underlight", (0.005, 0.0, -0.0026), (0.110, 0.0040, 0.0012)), G, M["glow"], bevel=0.0)

    # top slab with a cell groove + the cell itself (moves)
    top = prism("top", [(-0.078, 0.054, 0.043, 0.012, 0.005, 0.002), (-0.066, 0.064, 0.042, 0.019, 0.008, 0.003),
                        (0.080, 0.064, 0.042, 0.019, 0.008, 0.003), (0.104, 0.054, 0.044, 0.012, 0.005, 0.002)])
    cut(top, [box("cell_groove", (0.004, 0.0, 0.066), (0.104, 0.012, 0.012))])
    if high():
        cut(top, [box("top_line", (x, 0, 0.064), (0.0012, 0.05, 0.010)) for x in (-0.056, 0.066)])
    finish(top, B, M["silver"], bevel=0.0009)
    for sy in (1, -1):
        neon_top(M, -0.060, 0.074, 0.0630, w=0.0024, y=sy * 0.0105)
        neon(M, [(-0.064, 0.0455), (0.078, 0.0455)], 0.0190)
    with rig("Cell"):
        finish(prism("cell", [(-0.046, 0.066, 0.056, 0.0045, 0.002, 0.002), (0.054, 0.066, 0.056, 0.0045, 0.002, 0.002)]), G, M["plasma"], bevel=0.0)
        for x in (-0.050, 0.058):
            finish(prism("cell_cap", [(x - 0.004, 0.068, 0.054, 0.006, 0.002, 0.002), (x + 0.004, 0.068, 0.054, 0.006, 0.002, 0.002)]), T, M["steel"], bevel=0.0004)
        for x in (-0.020, 0.010, 0.040):
            finish(prism("cell_band", [(x - 0.002, 0.0675, 0.0545, 0.0055, 0.002, 0.002), (x + 0.002, 0.0675, 0.0545, 0.0055, 0.002, 0.002)]), T, M["steel"], bevel=0.0)

    # floating flank plates
    flank_plates(M, [(-0.064, -0.004, 0.040, 0.012), (0.000, 0.070, 0.040, 0.012)], 0.0130, t=0.0040)

    # side vanes (each its own moving part) + hex lens
    for tag, s in (("VaneL", 1), ("VaneR", -1)):
        with rig(tag):
            vane = prism("vane", [(0.070, 0.038, 0.014, 0.004, 0.003, 0.003), (0.150, 0.036, 0.016, 0.0038, 0.003, 0.003),
                                  (0.190, 0.030, 0.022, 0.0026, 0.002, 0.002), (0.212, 0.027, 0.025, 0.0010, 0.0006, 0.0006)], yc=s * 0.0165)
            if high():
                cut(vane, [box("vane_line", (x, s * 0.0205, 0.026), (0.0012, 0.004, 0.030)) for x in (0.110, 0.140)])
            finish(vane, B, M["silver"], bevel=0.0007)
            finish(box("vane_glow", (0.140, s * 0.0124, 0.026), (0.120, 0.0008, 0.010)), G, M["glow"], bevel=0.0)   # inner face light
            y0, y1 = sorted((s * 0.0203, s * 0.0216))
            finish(ext_xz("vane_glyph", band([(0.082, 0.020), (0.110, 0.020), (0.118, 0.028), (0.170, 0.028)], 0.0026), y0, y1), G, M["glow"], bevel=0.0)
    finish(frame_yz("hex", 0.150, BORE_Z, 0.024, 0.024, 0.0030, 0.0040, sides=6, rot=30), G, M["glow"], bevel=0.0)
    finish(shard("lens", (0.168, 0.0, BORE_Z), 0.0050, stretch=1.6), G, M["glow"], bevel=0.0)
    finish(cyl("beam_core", 0.0024, 0.100, 0.150, "X", 0, BORE_Z, segs=8), G, M["plasma"], bevel=0.0)

    ax_grip(M, -0.024, 0.0, s=0.85, rake=1.0)
    chevron_tail(M, -0.082, 0.034, n=2, w0=0.015, h0=0.020, step=0.016)


RELOAD = {
    "length": 1.7,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Cell": (0.004, 0.0, 0.061), "VaneL": (0.072, 0.0165, 0.026), "VaneR": (0.072, -0.0165, 0.026)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.18, (0, 0, 0), (-14, 0, 0)), (1.30, (0, 0, 0), (-14, 0, 0)), (1.50, (0, 0, 0), (0, 0, 0)), (1.7, (0, 0, 0), (0, 0, 0))],
        "VaneL": [(0.0, (0, 0, 0), (0, 0, 0)), (0.18, (0, 0, 0), (0, 0, 0)), (0.40, (0, 0.004, 0), (0, 0, 22)), (1.20, (0, 0.004, 0), (0, 0, 22)),
                  (1.42, (0, 0, 0), (0, 0, 0)), (1.7, (0, 0, 0), (0, 0, 0))],
        "VaneR": [(0.0, (0, 0, 0), (0, 0, 0)), (0.18, (0, 0, 0), (0, 0, 0)), (0.40, (0, -0.004, 0), (0, 0, -22)), (1.20, (0, -0.004, 0), (0, 0, -22)),
                  (1.42, (0, 0, 0), (0, 0, 0)), (1.7, (0, 0, 0), (0, 0, 0))],
        "Cell": [(0.0, (0, 0, 0), (0, 0, 0)), (0.36, (0, 0, 0), (0, 0, 0)), (0.62, (0, 0, 0.030), (0, 0, 0)), (0.86, (0, 0, 0.030), (180, 0, 0)),
                 (1.08, (0, 0, 0.002), (360, 0, 0)), (1.16, (0, 0, 0), (360, 0, 0)), (1.7, (0, 0, 0), (360, 0, 0))],
    },
}


def reload_fx(sc, empties, fps):
    vy_family.glow_keys(sc, fps, ((0.0, 8.0), (0.18, 20.0), (0.45, 3.0), (1.10, 3.0), (1.32, 28.0), (1.60, 8.0)))


def fx_shots(shoot, bounds, renders, prefix):
    vy_family.shot_fx(shoot, bounds, renders, prefix, (0.215, 0.0, BORE_Z), BLUE, dist=1.6, bolt_x=0.55, beam=False)
