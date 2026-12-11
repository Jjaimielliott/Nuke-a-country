"""Axiom Collective - Beam SMG, v3 (2026-12-10 full redesign; v1 and v2 kept untouched).

A compact, aggressive high-rate beam SMG with recognisable gun anatomy and Axiom suspension tech:
  * RECEIVER: a curved white-ceramic upper over a dark lower; top vents glowing from inside, panel seams,
    an exposed PARTICLE CHAMBER behind a window on the right flank, charging handle on the left
  * SUSPENDED ARMOUR: two curved side plates float off the upper on glowing suspension pads
  * FIRE CONTROLS: trigger guard, steel trigger, stippled polymer grip with ceramic side panels, selector lever
  * ENERGY CELL: seated in a windowed magwell ahead of the guard; a ribbed conduit feeds the barrel
  * BARREL: finned inner barrel inside a split floating shroud (the upper half lifts), ported muzzle,
    a rotating hard-light ring in front of the emitter
  * hard-light reflex sight, titanium buffer tube, skeletal ceramic stock
Muzzle +X, top +Z, left +Y, metres.

Reload: armour plates swing out and the shroud lifts (venting) -> the spent cell drops -> a fresh cell rises
in -> plates and shroud close -> the muzzle ring spins up.
"""
from axiom3_kit import *
import vy_family
from vy_plasma_rifle_v3 import surf

GAME_ID = "AxiomBeamSMG"
ID = "AXBeamSMGV3"
TEXTURE_SETS = "per_group"
GLOW_PREVIEW = 2.2
BORE_Z = 0.046
UPPER = [(-0.140, 0.071, 0.023, 0.0195), (-0.130, 0.076, 0.022, 0.0212), (0.020, 0.078, 0.022, 0.0220), (0.096, 0.076, 0.023, 0.0212), (0.114, 0.071, 0.025, 0.0190)]
SHROUD = [(0.112, BORE_Z + 0.020, BORE_Z - 0.020, 0.019), (0.180, BORE_Z + 0.019, BORE_Z - 0.019, 0.018), (0.246, BORE_Z + 0.016, BORE_Z - 0.016, 0.0155)]
DETAILS = [((0.20, 0, 0.046), (0.45, -1.0, 0.30), 0.26), ((0.00, 0, 0.04), (0.25, -1.0, 0.30), 0.30)]
CLOSEUPS = [("barrel: split shroud, finned barrel, ported muzzle, hard-light ring", (0.230, 0, 0.046), (0.45, -1.0, 0.30), 0.20),
            ("receiver: particle chamber window, suspended armour, energy cell", (0.010, -0.020, 0.020), (0.20, -1.0, 0.15), 0.26)]


def materials():
    import axiom3_kit
    return axiom3_kit.materials()


def build(M):
    US = section(UPPER, p=3.8, ridge=0.0)

    # ================================================================ upper receiver (ceramic) + what shows through it
    up = shell("upper", UPPER, p=3.8, ridge=0.0, nx=64, na=48)
    cuts = slots(-0.060, 0.050, 7, 0.0, 0.0790, sx=0.0042, sy=0.024, sz=0.012)                        # top vents
    cuts += [rbox("chamber_win", (0.006, -0.0230, 0.048), (0.074, 0.018, 0.020), 0.006)]               # right-flank particle chamber window
    cuts += [rbox("charge_slot", (-0.078, 0.0225, 0.060), (0.050, 0.010, 0.0055), 0.0025)]            # charging-handle slot (left)
    cuts += seams([-0.096, 0.064], 0.0, 0.050, 0.050, depth=0.06)
    if high():
        cuts += [box("seam_h", (-0.020, s * 0.0215, 0.032), (0.150, 0.004, 0.0011)) for s in (1, -1)]
    cut(up, cuts)
    finish(up, B, M["ceramic"], bevel=0.0010)
    rail = prism("top_rail", [(-0.128, 0.0815, 0.0770, 0.0060, 0.0018, 0.0), (0.104, 0.0815, 0.0770, 0.0060, 0.0018, 0.0)])
    cut(rail, [box("rail_notch", (x, 0.0, 0.0815), (0.0030, 0.02, 0.0030)) for x in [-0.120 + 0.0125 * k for k in range(18)] if not (-0.066 < x < 0.056)])
    finish(rail, T, M["titanium"], bevel=0.0003)
    finish(box("vent_glow", (-0.005, 0.0, 0.0722), (0.122, 0.020, 0.0026)), G, M["plasma"], bevel=0.0)
    # particle chamber: a glowing accelerator tube with titanium clamp rings, seen through the window
    finish(cyl("chamber", 0.0060, -0.026, 0.038, "X", -0.0150, 0.048, segs=20), G, M["core"], bevel=0.0)
    for x in (-0.020, -0.004, 0.012, 0.028):
        finish(cyl("chamber_ring", 0.0074, x, x + 0.0028, "X", -0.0150, 0.048, segs=20), T, M["titanium"], bevel=0.0002)
    finish(box("chamber_back", (0.006, -0.0120, 0.048), (0.074, 0.004, 0.018)), D, M["inner"], bevel=0.0)
    # charging handle
    finish(prism("charge_rod", [(-0.098, 0.062, 0.058, 0.0016, 0.0006, 0.0006), (-0.058, 0.062, 0.058, 0.0016, 0.0006, 0.0006)], yc=0.0215), T, M["titanium"], bevel=0.0)
    ch = ext_xz("charge_knob", rounded([(-0.066, 0.064), (-0.056, 0.064), (-0.056, 0.056), (-0.066, 0.056)], 0.002), 0.0215, 0.0300)
    finish(ch, T, M["steel"], bevel=0.0006)

    # ================================================================ lower receiver (dark) + fire controls
    lo = shell("lower", [(-0.130, 0.028, 0.000, 0.015), (-0.100, 0.028, -0.002, 0.016), (0.100, 0.028, -0.002, 0.016), (0.114, 0.028, 0.006, 0.012)], p=3.4, nx=40, na=32)
    cut(lo, seams([-0.040, 0.030], 0.0, 0.012, 0.026, depth=0.05))
    finish(lo, D, M["inner"], bevel=0.0008)
    for x in (-0.112, -0.020, 0.088):
        for s in (1, -1):
            screw(M, (x, s * 0.0158, 0.013), "Y", s, r=0.0018)
    for s in (1, -1):
        neon(M, [(-0.120, 0.0262), (0.100, 0.0262)], 0.0158)
    guard = ext_xz("trigger_guard", rounded([(-0.074, 0.000), (0.030, 0.000), (0.030, -0.008), (0.012, -0.038), (-0.062, -0.038), (-0.074, -0.024)],
                                            [0.002, 0.002, 0.006, 0.008, 0.008, 0.006]), -0.0045, 0.0045)
    cut(guard, [ext_xz("guard_hole", rounded([(-0.060, -0.004), (0.018, -0.004), (0.004, -0.030), (-0.054, -0.030)], 0.005), -0.02, 0.02)])
    finish(guard, D, M["inner"], bevel=0.0014, segs=3)
    trig = ext_xz("trigger", rounded([(-0.016, 0.000), (-0.010, 0.000), (-0.012, -0.012), (-0.018, -0.024), (-0.023, -0.022), (-0.019, -0.011)], 0.0015), -0.0024, 0.0024)
    finish(trig, T, M["steel"], bevel=0.0006)
    grip = ext_xz("grip", rounded([(-0.062, 0.000), (-0.106, 0.000), (-0.132, -0.092), (-0.124, -0.102), (-0.096, -0.102), (-0.082, -0.060), (-0.064, -0.020)],
                                  [0.004, 0.006, 0.010, 0.006, 0.010, 0.012, 0.006]), -0.0130, 0.0130)
    if high():
        cut(grip, fine([ellipsoid("stipple", (-0.100 + 0.006 * ((k * 7) % 5) - 0.020 * (k // 5) * 0.3, s * 0.0132, -0.030 - 0.0110 * (k // 5)), (0.0011, 0.0011, 0.0011), u=8, v=4)
                        for k in range(30) for s in (1, -1)]))
    finish(grip, D, M["polymer"], bevel=0.0040, segs=4)
    for s in (1, -1):
        sp = ext_xz("grip_panel", rounded([(-0.080, -0.012), (-0.100, -0.012), (-0.120, -0.082), (-0.106, -0.090), (-0.090, -0.050)], 0.004), *sorted((s * 0.0128, s * 0.0152)))
        finish(sp, B, M["ceramic"], bevel=0.0009, segs=2)
        finish(ext_xz("grip_neon", band([(-0.076, -0.016), (-0.086, -0.052), (-0.098, -0.086)], 0.0026), *sorted((s * 0.0150, s * 0.0158))), G, M["glow"], bevel=0.0)
        lever(M, -0.068, s * 0.0160, 0.012, length=0.014, ang=-18)
        finish(cyl("mag_release", 0.0028, s * 0.0120, s * 0.0138, "Y", 0.031, -0.012, segs=16), T, M["steel"], bevel=0.0003)

    # ================================================================ magwell + energy cell (moves) + conduit
    well = ext_xz("magwell", rounded([(0.032, 0.002), (0.082, 0.002), (0.078, -0.088), (0.036, -0.088)], [0.002, 0.002, 0.004, 0.004]), -0.0125, 0.0125)
    cut(well, [rbox("well_win", (0.057, s * 0.0125, -0.046), (0.022, 0.010, 0.060), 0.004) for s in (1, -1)] +
        [cyl("well_bore", 0.0098, -0.095, 0.0, "Z", 0.057, 0.0, segs=24)])
    finish(well, D, M["inner"], bevel=0.0012, segs=2)
    for s in (1, -1):
        neon(M, [(0.034, -0.084), (0.040, -0.010)], 0.0125)
    with rig("Cell"):
        finish(cyl("cell", 0.0080, -0.084, -0.006, "Z", 0.057, 0.0, segs=20), G, M["plasma"], bevel=0.0)
        finish(cyl("cell_core", 0.0036, -0.082, -0.008, "Z", 0.057, 0.0, segs=12), G, M["core"], bevel=0.0)
        for z in (-0.072, -0.050, -0.028):
            finish(cyl("cell_band", 0.0090, z, z + 0.0030, "Z", 0.057, 0.0, segs=20), T, M["steel"], bevel=0.0002)
        finish(lathe("cell_cap", [(-0.084, 0.0094), (-0.090, 0.0110), (-0.098, 0.0108), (-0.100, 0.0080)], "Z", 0.057, 0.0, segs=24), T, M["titanium"], bevel=0.0)
        finish(cyl("cell_top", 0.0084, -0.006, -0.001, "Z", 0.057, 0.0, segs=20), T, M["titanium"], bevel=0.0002)
    conduit(M, [(0.081, -0.0120, -0.014), (0.094, -0.0190, 0.004), (0.112, -0.0185, 0.024), (0.126, -0.0150, 0.036)], r=0.0024, ribs=4)

    # ================================================================ suspended armour plates (each flank moves)
    for tag, s, (a0, a1) in (("ArmorL", 1, (18, 74)), ("ArmorR", -1, (106, 162))):
        with rig(tag):
            pl = loft_plate("armor", -0.112, 0.084, US, a0, a1, off=0.0034, thick=0.0034, taper=0.35, dome=0.5, lip=0.5,
                            nx=None if high() else 14, na=None if high() else 6)
            cut(pl, seams([-0.040], 0.0, 0.070, 0.04, depth=0.08) + [rbox("armor_cut", (0.040, s * 0.024, 0.066), (0.030, 0.020, 0.0045), 0.002)])
            finish(pl, B, M["titanium"] if s > 0 else M["ceramic"], bevel=0.0007)
            edge = a0 + 3 if s > 0 else a1 - 7
            finish(loft_plate("armor_neon", -0.100, 0.072, US, edge, edge + 4, off=0.0070, thick=0.0010, taper=1.0, nx=None if high() else 6, na=2),
                   G, M["glow"], bevel=0.0)
            for x in (-0.090, 0.060):
                p = surf(US, x, (a0 + a1) / 2, 0.0070)
                finish(ellipsoid("armor_bolt", p, (0.0020, 0.0020, 0.0020), u=12, v=6), T, M["steel"], bevel=0.0)
    for s, (a0, a1) in ((1, (18, 74)), (-1, (106, 162))):  # suspension pads glowing in the gap under each plate
        for x in (-0.088, -0.010, 0.064):
            finish(loft_plate("susp_pad", x - 0.008, x + 0.008, US, (a0 + a1) / 2 - 8, (a0 + a1) / 2 + 8, off=0.0004, thick=0.0016, taper=1.0, nx=2, na=3),
                   G, M["glow"], bevel=0.0)

    # ================================================================ barrel assembly
    finish(lathe("barrel_collar", [(0.126, 0.0120), (0.122, 0.0170), (0.110, 0.0172), (0.106, 0.0130)], "X", 0.0, BORE_Z, segs=32), T, M["titanium"], bevel=0.0)
    finned_barrel(M, 0.112, 0.252, BORE_Z, 0.0074, 9, 0.0114)
    for s in (1, -1):
        finish(box("barrel_glow", (0.185, s * 0.0076, BORE_Z), (0.124, 0.0008, 0.0030)), G, M["glow"], bevel=0.0)
    SS = section(SHROUD, p=2.3)
    with rig("ShroudU"):
        su = loft_plate("shroud_upper", 0.116, 0.246, SS, 24, 156, off=0.0, thick=0.0036, taper=0.6, nx=None if high() else 10, na=None if high() else 8)
        cut(su, slots(0.140, 0.226, 6, 0.0, BORE_Z + 0.020, sx=0.0060, sy=0.018, sz=0.010) + seams([0.183], 0.0, BORE_Z + 0.015, 0.012, depth=0.05))
        finish(su, B, M["ceramic"], bevel=0.0008)
        for s in (1, -1):
            finish(loft_plate("shroud_neon", 0.124, 0.236, SS, 90 - s * 58 - 2, 90 - s * 58 + 2, off=0.0036, thick=0.0010, taper=1.0, nx=6, na=1),
                   G, M["glow"], bevel=0.0)
    sd = loft_plate("shroud_lower", 0.116, 0.246, SS, 204, 336, off=0.0, thick=0.0036, taper=0.6, nx=None if high() else 10, na=None if high() else 8)
    cut(sd, seams([0.150, 0.214], 0.0, BORE_Z - 0.018, 0.012, depth=0.05))
    finish(sd, B, M["titanium"], bevel=0.0008)
    mz = lathe("muzzle", [(0.302, 0.0060), (0.298, 0.0110), (0.286, 0.0122), (0.282, 0.0102), (0.272, 0.0102), (0.268, 0.0130), (0.254, 0.0130), (0.250, 0.0094)],
               "X", 0.0, BORE_Z, segs=32)
    cut(mz, [rbox("port", (0.277, s * 0.010, BORE_Z), (0.0070, 0.010, 0.0042), 0.0018) for s in (1, -1)] +
        [rbox("port_top", (0.261, 0.0, BORE_Z + 0.012), (0.0110, 0.0050, 0.008), 0.0018)])
    finish(mz, T, M["titanium"], bevel=0.0004)
    finish(cyl("emitter", 0.0050, 0.300, 0.3035, "X", 0.0, BORE_Z, segs=20), G, M["core"], bevel=0.0)
    with rig("Ring"):
        finish(ring_x("hl_ring", 0.318, BORE_Z, 0.0160, 0.0022), G, M["glow"], bevel=0.0)
        finish(ring_x("hl_ring_out", 0.318, BORE_Z, 0.0196, 0.0010), G, M["plasma"], bevel=0.0)
        for k in range(3):
            a = math.radians(90 + 120 * k)
            finish(box("ring_node", (0.318, 0.0178 * math.cos(a), BORE_Z + 0.0178 * math.sin(a)), (0.0050, 0.0032, 0.0032), rot=[("X", 120 * k)]),
                   T, M["steel"], bevel=0.0003)
    # foregrip on a barrel mount
    finish(prism("fg_mount", [(0.124, 0.028, 0.020, 0.010, 0.002, 0.002), (0.176, 0.028, 0.020, 0.010, 0.002, 0.002)]), D, M["inner"], bevel=0.0006)
    fg = ext_xz("foregrip", rounded([(0.132, 0.022), (0.172, 0.022), (0.166, 0.000), (0.152, -0.044), (0.138, -0.044), (0.140, 0.000)],
                                    [0.003, 0.003, 0.006, 0.006, 0.006, 0.006]), -0.0105, 0.0105)
    if high():
        cut(fg, fine([box("fg_groove", (0.150, 0, -0.004 - k * 0.008), (0.05, 0.03, 0.0012), rot=[("Y", -14)]) for k in range(5)]))
    finish(fg, D, M["polymer"], bevel=0.0032, segs=3)
    for s in (1, -1):
        finish(ext_xz("fg_neon", band([(0.164, 0.016), (0.150, -0.036)], 0.0024), *sorted((s * 0.0104, s * 0.0112))), G, M["glow"], bevel=0.0)

    # ================================================================ reflex sight
    finish(prism("sight_base", [(-0.044, 0.086, 0.081, 0.010, 0.003, 0.0), (0.022, 0.086, 0.081, 0.010, 0.003, 0.0)]), T, M["titanium"], bevel=0.0005)
    for x in (-0.034, 0.012):
        finish(frame_yz("sight_hood", x, 0.097, 0.030, 0.026, 0.0034, 0.008, sides=8, rot=22.5), B, M["ceramic"], bevel=0.0006)
    finish(prism("sight_bridge", [(-0.034, 0.1115, 0.1080, 0.006, 0.0015, 0.0), (0.012, 0.1115, 0.1080, 0.006, 0.0015, 0.0)]), B, M["ceramic"], bevel=0.0004)
    finish(frame_yz("reticle", -0.011, 0.097, 0.014, 0.014, 0.0011, 0.0008, sides=8, rot=22.5), G, M["glow"], bevel=0.0)
    finish(shard("reticle_dot", (-0.011, 0.0, 0.097), 0.0012, stretch=1.0), G, M["core"], bevel=0.0)

    # ================================================================ buffer tube + skeletal stock
    finish(cyl("buffer", 0.0100, -0.205, -0.128, "X", 0.0, 0.040, segs=24), T, M["titanium"], bevel=0.0004)
    for x in (-0.190, -0.170, -0.150):
        finish(cyl("buffer_ring", 0.0110, x, x + 0.003, "X", 0.0, 0.040, segs=24), D, M["inner"], bevel=0.0002)
    st = ext_xz("stock", rounded([(-0.140, 0.062), (-0.250, 0.064), (-0.262, 0.050), (-0.262, -0.030), (-0.250, -0.042), (-0.222, -0.042), (-0.150, 0.020), (-0.140, 0.032)],
                                 [0.004, 0.008, 0.006, 0.006, 0.008, 0.010, 0.010, 0.004]), -0.0085, 0.0085)
    cut(st, [ext_xz("stock_hole", rounded([(-0.164, 0.052), (-0.240, 0.054), (-0.244, -0.018), (-0.228, -0.026), (-0.166, 0.026)], 0.006), -0.02, 0.02)])
    finish(st, B, M["ceramic"], bevel=0.0024, segs=3)
    finish(prism("butt_pad", [(-0.272, 0.062, -0.040, 0.012, 0.004, 0.004), (-0.260, 0.066, -0.044, 0.0135, 0.005, 0.005)]), D, M["polymer"], bevel=0.0012)
    for s in (1, -1):
        finish(ext_xz("stock_neon", band([(-0.170, 0.055), (-0.238, 0.057), (-0.240, -0.010)], 0.0026), *sorted((s * 0.0084, s * 0.0092))), G, M["glow"], bevel=0.0)


RELOAD = {
    "length": 2.0,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Cell": (0.057, 0.0, -0.045), "ArmorL": (-0.014, 0.020, 0.074), "ArmorR": (-0.014, -0.020, 0.074),
               "ShroudU": (0.180, 0.0, BORE_Z + 0.018), "Ring": (0.318, 0.0, BORE_Z)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.16, (0, 0, -0.004), (14, -5, 0)), (1.60, (0, 0, -0.004), (14, -5, 0)), (1.80, (0, 0, 0), (-2, 0, 0)), (2.0, (0, 0, 0), (0, 0, 0))],
        "ArmorL": [(0.0, (0, 0, 0), (0, 0, 0)), (0.16, (0, 0, 0), (0, 0, 0)), (0.36, (0, 0.006, 0.002), (-16, 0, 0)), (1.40, (0, 0.006, 0.002), (-16, 0, 0)),
                   (1.58, (0, 0, 0), (0, 0, 0)), (2.0, (0, 0, 0), (0, 0, 0))],
        "ArmorR": [(0.0, (0, 0, 0), (0, 0, 0)), (0.16, (0, 0, 0), (0, 0, 0)), (0.36, (0, -0.006, 0.002), (16, 0, 0)), (1.40, (0, -0.006, 0.002), (16, 0, 0)),
                   (1.58, (0, 0, 0), (0, 0, 0)), (2.0, (0, 0, 0), (0, 0, 0))],
        "ShroudU": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, 0), (0, 0, 0)), (0.40, (0, 0, 0.007), (0, 0, 0)), (1.40, (0, 0, 0.007), (0, 0, 0)),
                    (1.56, (0, 0, 0), (0, 0, 0)), (2.0, (0, 0, 0), (0, 0, 0))],
        "Cell": [(0.0, (0, 0, 0), (0, 0, 0), 1.0), (0.40, (0, 0, 0), (0, 0, 0), 1.0), (0.66, (0, 0, -0.140), (0, 8, 0), 1.0), (0.68, (0, 0, -0.140), (0, 0, 0), 0.0),
                 (0.86, (0, 0, -0.090), (0, 0, 0), 0.0), (0.88, (0, 0, -0.090), (0, 0, 0), 1.0), (1.22, (0, 0, 0), (0, 0, 0), 1.0), (2.0, (0, 0, 0), (0, 0, 0), 1.0)],
        "Ring": [(0.0, (0, 0, 0), (0, 0, 0)), (1.30, (0, 0, 0), (0, 0, 0)), (1.90, (0, 0, 0), (540, 0, 0)), (2.0, (0, 0, 0), (540, 0, 0))],
    },
}


def reload_fx(sc, empties, fps):
    vy_family.glow_keys(sc, fps, ((0.0, 10.0), (0.16, 24.0), (0.50, 3.0), (1.20, 3.0), (1.50, 30.0), (1.90, 10.0)))


def fx_shots(shoot, bounds, renders, prefix):
    vy_family.shot_fx(shoot, bounds, renders, prefix, (0.322, 0.0, BORE_Z), BLUE, dist=1.9, bolt_x=0.78, beam=False)
