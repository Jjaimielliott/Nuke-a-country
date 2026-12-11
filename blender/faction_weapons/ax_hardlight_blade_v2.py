"""Axiom Collective - Hard-Light Blade, v2 (precursor-machine redesign; v1 kept untouched). White + blue hard-light.

Unique to the blade (melee):
  * a faceted diamond-section blade of solid blue hard-light
  * a white SPINE that floats above the blade's back edge, held off by glowing gaps
  * a split GUARD of two floating angular shards (above and below) around a hex emitter ring
  * an angular graphite hilt wrapped in white plates and neon, a chevron pommel
Blade axis +X (hilt at x < 0), top +Z, metres. No reload.
"""
from axiom2_kit import *

GAME_ID = "AxiomHardlightBlade"
ID = "AXHardlightBladeV2"
TEXTURE_SETS = "per_group"
GLOW_PREVIEW = 2.2
DETAILS = [((0.05, 0, 0.0), (0.4, -1.0, 0.4), 0.30), ((0.40, 0, 0.0), (0.3, -1.0, 0.3), 0.40)]
CLOSEUPS = [("guard shards + hex emitter", (0.020, 0, 0.0), (0.45, -1.0, 0.35), 0.24),
            ("hard-light blade + floating spine", (0.380, 0, 0.012), (0.30, -1.0, 0.35), 0.34)]


def materials():
    import axiom2_kit
    return axiom2_kit.materials()


def build(M):
    # hilt
    finish(prism("hilt", [(-0.175, 0.013, -0.013, 0.011, 0.005, 0.005), (-0.160, 0.016, -0.016, 0.014, 0.006, 0.006),
                          (-0.010, 0.016, -0.016, 0.014, 0.006, 0.006), (0.004, 0.013, -0.013, 0.011, 0.005, 0.005)]), D, M["graphite"], bevel=0.0010)
    for k, x in enumerate((-0.150, -0.104, -0.058)):
        for sy in (1, -1):
            finish(side_plate("hilt_plate", x, x + 0.040, 0.012, -0.012, sy * 0.0150, t=0.0022, rake=0.006, ch=0.0014), B, M["silver"], bevel=0.0006)
            y0, y1 = sorted((sy * 0.0168, sy * 0.0178))
            finish(ext_xz("hilt_neon", band([(x + 0.008, -0.006), (x + 0.020, -0.006), (x + 0.026, 0.004), (x + 0.034, 0.004)], 0.0026), y0, y1), G, M["glow"], bevel=0.0)
        finish(box("hilt_ring", (x - 0.003, 0.0, 0.0), (0.0030, 0.032, 0.034)), G, M["glow"], bevel=0.0)
    # chevron pommel
    for k in range(2):
        x = -0.182 - k * 0.014
        w, h = 0.014 - k * 0.003, 0.022 - k * 0.004
        ch = ext_xz("pommel", [(x + 0.008, h), (x - 0.008, h * 0.3), (x - 0.008, -h * 0.3), (x + 0.008, -h), (x + 0.002, -h * 0.3), (x + 0.002, h * 0.3)], -w, w)
        finish(ch, B, M["silver"] if k == 0 else M["silver2"], bevel=0.0008, segs=1)
    finish(box("pommel_glow", (-0.188, 0.0, 0.0), (0.0020, 0.018, 0.024)), G, M["glow"], bevel=0.0)

    # emitter: hex ring + guard shards (above and below, floating)
    finish(prism("emitter", [(0.000, 0.016, -0.016, 0.014, 0.006, 0.006), (0.030, 0.012, -0.012, 0.010, 0.005, 0.005)]), B, M["silver2"], bevel=0.0008)
    finish(frame_yz("emitter_hex", 0.034, 0.0, 0.036, 0.036, 0.0035, 0.0040, sides=6, rot=30), G, M["glow"], bevel=0.0)
    for sz in (1, -1):
        g = ext_xz("guard", [(0.004, sz * 0.022), (0.040, sz * 0.024), (0.066, sz * 0.078), (0.048, sz * 0.082), (0.012, sz * 0.044)], -0.0070, 0.0070)
        if high():
            cut(g, [box("guard_line", (0.040, 0, sz * 0.050), (0.0012, 0.03, 0.030), rot=[("Y", -sz * 25)])])
        finish(g, B, M["silver"], bevel=0.0016, segs=1)
        for sy in (1, -1):
            finish(ext_xz("guard_neon", band([(0.014, sz * 0.030), (0.050, sz * 0.074)], 0.0028), *sorted((sy * 0.0070, sy * 0.0078))), G, M["glow"], bevel=0.0)

    # hard-light blade (diamond section: big chamfers on a thin prism)
    blade = prism("blade", [(0.030, 0.014, -0.016, 0.0050, 0.012, 0.012), (0.120, 0.020, -0.020, 0.0055, 0.016, 0.016),
                            (0.540, 0.018, -0.018, 0.0050, 0.014, 0.014), (0.660, 0.010, -0.010, 0.0035, 0.008, 0.008),
                            (0.720, 0.001, -0.001, 0.0008, 0.0005, 0.0005)])
    finish(blade, G, M["glow"], bevel=0.0)
    finish(prism("blade_core", [(0.040, 0.004, -0.004, 0.0062, 0.002, 0.002), (0.600, 0.003, -0.003, 0.0062, 0.0015, 0.0015)]), G, M["plasma"], bevel=0.0)
    # floating spine above the back edge
    sp = prism("spine", [(0.040, 0.034, 0.024, 0.0050, 0.003, 0.001), (0.080, 0.038, 0.024, 0.0070, 0.004, 0.001),
                         (0.420, 0.034, 0.023, 0.0060, 0.003, 0.001), (0.520, 0.026, 0.021, 0.0030, 0.0015, 0.0008), (0.560, 0.022, 0.021, 0.0008, 0.0003, 0.0003)])
    if high():
        cut(sp, [box("spine_line", (x, 0, 0.036), (0.0012, 0.02, 0.010)) for x in (0.140, 0.240, 0.340)])
    finish(sp, B, M["silver"], bevel=0.0006)
    for x in (0.100, 0.260, 0.400):
        finish(box("spine_post", (x, 0.0, 0.0215), (0.006, 0.0050, 0.004)), T, M["steel"], bevel=0.0003)
