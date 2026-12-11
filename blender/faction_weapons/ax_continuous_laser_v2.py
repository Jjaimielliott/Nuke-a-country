"""Axiom Collective - Continuous Laser, v2 (precursor-machine redesign; v1 kept untouched). White + blue hard-light.

Unique to the continuous laser (a bullpup):
  * ZIGGURAT LENS TOWER: the front is a stepped stack of faceted collars getting smaller toward the muzzle,
    with a ring of hard-light glowing in each step
  * HEAT VANES: four angular vanes stand off each flank of the rear body and tilt open to shed heat
  * bullpup layout: the grip sits forward, a big rear body holds a windowed hard-light core; angular carry rail
Muzzle +X, top +Z, left +Y, metres.

Reload (shed heat): the vanes tilt open on both flanks -> the core vents and dims -> the vanes close and the
lens tower re-lights from the back step to the front.
"""
from axiom2_kit import *
import vy_family

GAME_ID = "AxiomContinuousLaser"
ID = "AXContinuousLaserV2"
TEXTURE_SETS = "per_group"
GLOW_PREVIEW = 2.2
BORE_Z = 0.046
STEPS = [(0.110, 0.168, 0.032, 0.034), (0.172, 0.226, 0.028, 0.030), (0.230, 0.280, 0.024, 0.026), (0.284, 0.330, 0.020, 0.022), (0.334, 0.372, 0.016, 0.018)]
VANE_X = [-0.300 + 0.052 * k for k in range(4)]
DETAILS = [((0.25, 0, 0.046), (0.45, -1.0, 0.3), 0.34), ((-0.20, 0, 0.05), (0.25, -1.0, 0.35), 0.36)]
CLOSEUPS = [("ziggurat lens tower", (0.260, 0, 0.046), (0.45, -1.0, 0.30), 0.28),
            ("heat vanes (tilt open on reload)", (-0.220, -0.030, 0.050), (0.20, -1.0, 0.25), 0.32)]


def materials():
    import axiom2_kit
    return axiom2_kit.materials()


def build(M):
    # rear body (heavy, bullpup) over a graphite core
    finish(prism("core", [(-0.395, 0.070, 0.024, 0.012, 0.004, 0.004), (-0.380, 0.074, 0.018, 0.016, 0.005, 0.005),
                          (0.100, 0.070, 0.022, 0.016, 0.005, 0.005), (0.115, 0.064, 0.028, 0.012, 0.004, 0.004)]), D, M["graphite"], bevel=0.0008)
    body = prism("body", [(-0.410, 0.074, 0.004, 0.018, 0.008, 0.006), (-0.385, 0.090, -0.004, 0.028, 0.012, 0.010),
                          (-0.070, 0.092, -0.004, 0.028, 0.012, 0.010), (0.000, 0.086, 0.004, 0.024, 0.010, 0.008), (0.110, 0.076, 0.016, 0.020, 0.008, 0.006)])
    cut(body, [box("core_win", (-0.230, s * 0.028, 0.044), (0.170, 0.010, 0.030)) for s in (1, -1)])
    if high():
        cut(body, [box("body_line", (x, 0, 0.090), (0.0012, 0.08, 0.020)) for x in (-0.330, -0.130, 0.040)])
    finish(body, B, M["silver"], bevel=0.0012)
    finish(prism("core_glow", [(-0.312, 0.056, 0.032, 0.0255, 0.004, 0.004), (-0.148, 0.056, 0.032, 0.0255, 0.004, 0.004)]), G, M["plasma"], bevel=0.0)
    for x in (-0.270, -0.230, -0.190):
        finish(box("core_bar", (x, 0.0, 0.044), (0.005, 0.0580, 0.030)), T, M["steel"], bevel=0.0004)
    for sy in (1, -1):
        neon_top(M, -0.360, -0.090, 0.0920, w=0.0026, y=sy * 0.0150)
    neon(M, [(-0.020, 0.010), (0.090, 0.022)], 0.0232)
    finish(box("underlight", (-0.190, 0.0, -0.0048), (0.360, 0.0060, 0.0012)), G, M["glow"], bevel=0.0)
    flank_plates(M, [(-0.080, -0.006, 0.076, 0.012)], 0.0285, t=0.0045)
    flank_plates(M, [(0.004, 0.094, 0.070, 0.022)], 0.0240, t=0.0040, mats=("silver2",))
    for sy in (1, -1):
        y0, y1 = sorted((sy * 0.0279, sy * 0.0290))
        finish(ext_xz("body_neon", band([(-0.390, 0.006), (-0.090, 0.006)], 0.0030), y0, y1), G, M["glow"], bevel=0.0)
        finish(ext_xz("body_neon_top", band([(-0.380, 0.0800), (-0.320, 0.0800), (-0.310, 0.0720), (-0.100, 0.0720)], 0.0030), y0, y1), G, M["glow"], bevel=0.0)
    # carry rail on top
    rail = ext_xz("carry", [(-0.300, 0.092), (-0.280, 0.112), (-0.060, 0.112), (-0.040, 0.092), (-0.064, 0.092), (-0.076, 0.104), (-0.264, 0.104), (-0.276, 0.092)],
                  -0.0075, 0.0075)
    finish(rail, D, M["graphite"], bevel=0.0018, segs=1)
    finish(box("carry_neon", (-0.170, 0.0, 0.1125), (0.200, 0.0040, 0.0012)), G, M["glow"], bevel=0.0)

    # heat vanes: each flank one moving part
    for tag, s in (("VanesL", 1), ("VanesR", -1)):
        with rig(tag):
            for k, x in enumerate(VANE_X):
                v = ext_xz("vane", [(x, 0.020), (x + 0.040, 0.020), (x + 0.046, 0.080), (x + 0.008, 0.086)], *sorted((s * 0.0300, s * 0.0340)))
                finish(v, B, M["silver"] if k % 2 == 0 else M["silver2"], bevel=0.0008, segs=1)
                finish(ext_xz("vane_neon", band([(x + 0.006, 0.026), (x + 0.012, 0.078)], 0.0026), *sorted((s * 0.0338, s * 0.0348))), G, M["glow"], bevel=0.0)

    # ziggurat lens tower
    for k, (x0, x1, h, w) in enumerate(STEPS):
        col = prism("step", [(x0, BORE_Z + h, BORE_Z - h, w, h * 0.45, h * 0.45), (x1, BORE_Z + h * 0.94, BORE_Z - h * 0.94, w * 0.94, h * 0.42, h * 0.42)])
        if high():
            cut(col, [box("step_line", ((x0 + x1) / 2, 0, BORE_Z + h), (0.0012, w * 3, 0.010))])
        finish(col, B, M["silver"] if k % 2 == 0 else M["silver2"], bevel=0.0010)
        finish(frame_yz("step_glow", x1 + 0.0020, BORE_Z, w * 1.9, h * 1.9, 0.0030, 0.0030, sides=8, rot=22.5), G, M["glow"], bevel=0.0)
    finish(cyl("lens", 0.0110, 0.372, 0.378, "X", 0, BORE_Z, segs=8), G, M["glow"], bevel=0.0)
    finish(shard("tip", (0.392, 0.0, BORE_Z), 0.0050, stretch=1.8), G, M["glow"], bevel=0.0)

    ax_grip(M, 0.040, 0.004, s=1.0)
    trig_guard = ext_xz("guard_blade", [(0.050, -0.006), (0.100, -0.006), (0.090, -0.020), (0.058, -0.020)], -0.0040, 0.0040)
    finish(trig_guard, T, M["steel"], bevel=0.0008, segs=1)
    finish(prism("butt", [(-0.430, 0.076, -0.006, 0.020, 0.006, 0.006), (-0.410, 0.082, -0.010, 0.024, 0.008, 0.008)]), D, M["graphite"], bevel=0.0010)


def _vane_track(s):
    a = 26 * s
    return [(0.0, (0, 0, 0), (0, 0, 0)), (0.22, (0, 0, 0), (0, 0, 0)), (0.46, (0, s * 0.006, 0), (a, 0, 0)), (1.50, (0, s * 0.006, 0), (a, 0, 0)),
            (1.74, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))]


RELOAD = {
    "length": 2.2,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "VanesL": (-0.220, 0.032, 0.020), "VanesR": (-0.220, -0.032, 0.020)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, -0.005), (12, -4, 0)), (1.80, (0, 0, -0.005), (12, -4, 0)), (2.00, (0, 0, 0), (-2, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
        "VanesL": _vane_track(1),
        "VanesR": _vane_track(-1),
    },
}


def reload_fx(sc, empties, fps):
    vy_family.glow_keys(sc, fps, ((0.0, 10.0), (0.22, 24.0), (0.70, 3.0), (1.50, 2.0), (1.80, 18.0), (2.05, 30.0), (2.2, 10.0)))


def fx_shots(shoot, bounds, renders, prefix):
    vy_family.shot_fx(shoot, bounds, renders, prefix, (0.400, 0.0, BORE_Z), BLUE, dist=2.4, bolt_x=1.00, beam=True)
