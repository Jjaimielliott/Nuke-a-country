"""Axiom Collective - Particle Rifle, v2 (precursor-machine redesign; v1 kept untouched). Silver + blue hard-light.

Original design in the axiom2 language:
  * a dark graphite CORE SPINE carries every other part; nothing is welded on, it all floats
  * DORSAL BLOCK + FRONT BLADE: stepped silver slabs over the spine, a glowing slit between them
  * three FLOATING SIDE PLATES per flank, hard-light glowing in the gaps, glyph lines across them
  * EMITTER FORK: two faceted prongs with a floating hard-light shard between them
  * KEEL with a windowed hard-light cell, an open triangular BRACE handle, angular grip, blade trigger
  * a floating HARD-LIGHT SIGHT frame and a stepped CHEVRON tail (no stock)
Muzzle +X, top +Z, left +Y, metres.

Reload (expand): overheat -> the whole weapon unfolds (plates part outward, blade lifts, prongs spread)
-> hard-light core flares and re-forms -> everything snaps back together.
"""
from axiom2_kit import *
import vy_family

GAME_ID = "AxiomParticleRifle"
ID = "AXParticleRifleV2"
TEXTURE_SETS = "per_group"
GLOW_PREVIEW = 2.2  # game-mesh render: show the neon saturated, as Roblox Neon reads
BORE_Z = 0.040
DETAILS = [((0.40, 0, 0.04), (0.45, -1.0, 0.30), 0.34), ((-0.10, 0, 0.05), (0.30, -1.0, 0.35), 0.36)]
CLOSEUPS = [("emitter fork + hard-light shard", (0.440, 0, 0.040), (0.45, -1.0, 0.30), 0.30),
            ("floating plates + glyphs (part on reload)", (-0.060, -0.024, 0.045), (0.25, -1.0, 0.25), 0.34)]


def materials():
    return materials_v2()


def materials_v2():
    import axiom2_kit
    return axiom2_kit.materials()


def build(M):
    # ================================================================ core spine (graphite) + its hard-light seams
    spine = prism("spine", [(-0.305, 0.054, 0.026, 0.010, 0.004, 0.004), (-0.290, 0.060, 0.020, 0.014, 0.005, 0.005),
                            (0.270, 0.060, 0.020, 0.014, 0.005, 0.005), (0.300, 0.056, 0.024, 0.011, 0.004, 0.004)])
    finish(spine, D, M["graphite"], bevel=0.0008)
    gap_glow(M, -0.270, 0.250, 0.0565, 0.0140, h=0.0040)          # seam under the dorsal block
    for x in (-0.250, -0.072, 0.108, 0.288):                       # vertical seams in the side-plate gaps
        if x < 0.27:
            finish(box("gap_glow_v", (x, 0.0, 0.040), (0.0046, 0.0300, 0.032)), G, M["glow"], bevel=0.0)
    for sy in (1, -1):
        finish(box("core_band", (-0.010, sy * 0.0145, 0.0235), (0.540, 0.0012, 0.0034)), G, M["glow"], bevel=0.0)
    finish(cyl("core_lens", 0.0085, 0.299, 0.303, "X", 0, BORE_Z, segs=8), G, M["glow"], bevel=0.0)

    # ================================================================ dorsal block (moves) + floating sight
    with rig("Dorsal"):
        db = prism("dorsal", [(-0.336, 0.086, 0.062, 0.014, 0.007, 0.003), (-0.300, 0.104, 0.059, 0.029, 0.013, 0.004),
                              (-0.060, 0.106, 0.059, 0.031, 0.013, 0.004), (0.030, 0.098, 0.059, 0.026, 0.011, 0.004),
                              (0.052, 0.088, 0.061, 0.021, 0.008, 0.003)])
        if high():  # bake-only engraved panel lines on the dorsal facets
            cut(db, [box("db_line", (x, 0, 0.100), (0.0012, 0.08, 0.020)) for x in (-0.250, -0.180, -0.040)] +
                [box("db_line_l", (-0.110, s * 0.019, 0.096), (0.12, 0.0012, 0.020), rot=[("X", s * 45)]) for s in (1, -1)])
        finish(db, B, M["silver"], bevel=0.0010)
        # upper deck: a second, narrower stepped layer floating on the block, hard-light in the gap
        deck = prism("deck", [(-0.300, 0.112, 0.108, 0.012, 0.004, 0.001), (-0.280, 0.120, 0.108, 0.019, 0.006, 0.002),
                              (-0.150, 0.120, 0.108, 0.019, 0.006, 0.002), (-0.130, 0.114, 0.108, 0.014, 0.004, 0.001)])
        finish(deck, B, M["silver2"], bevel=0.0008)
        finish(box("deck_glow", (-0.215, 0.0, 0.1070), (0.150, 0.026, 0.0020)), G, M["plasma"], bevel=0.0)
        neon_top(M, -0.272, -0.158, 0.120, w=0.0034)
        for sy in (1, -1):
            neon_top(M, -0.280, -0.070, 0.1060, w=0.0026, y=sy * 0.0172)   # light lines along the block's top chamfers
        neon(M, [(-0.290, 0.0640), (-0.060, 0.0640)], 0.0302)                 # under-edge light line
        for x in (-0.290, -0.140):
            finish(box("deck_post", (x, 0.0, 0.1065), (0.006, 0.016, 0.004)), T, M["steel"], bevel=0.0004)
        # shoulder plates: thick overlays on the block's flanks
        for sy in (1, -1):
            finish(side_plate("shoulder", -0.300, -0.140, 0.100, 0.068, sy * 0.0322, t=0.0030, rake=0.014, ch=0.0024), B, M["silver2"], bevel=0.0007)
        glyph(M, [(-0.280, 0.074), (-0.240, 0.074), (-0.230, 0.082), (-0.160, 0.082)], 0.0350)
        glyph(M, [(-0.120, 0.074), (-0.080, 0.074), (-0.070, 0.084), (-0.040, 0.084)], 0.0312)
        # floating sight: two steel pylons and a hard-light frame hovering between them
        for x in (-0.098, -0.042):
            finish(prism("pylon", [(x - 0.004, 0.116, 0.104, 0.005, 0.002, 0.0), (x + 0.004, 0.116, 0.104, 0.005, 0.002, 0.0)]), T, M["steel"], bevel=0.0004)
        finish(frame_ring("sight_frame", (-0.070, 0.0, 0.127), 0.034, 0.020, 0.0026, 0.0024), G, M["glow"], bevel=0.0)
        finish(frame_ring("sight_frame2", (-0.070, 0.0, 0.127), 0.022, 0.011, 0.0012, 0.0012), G, M["plasma"], bevel=0.0)

    # ================================================================ front blade (moves)
    with rig("Blade"):
        bl = prism("blade", [(0.062, 0.086, 0.061, 0.020, 0.008, 0.003), (0.200, 0.084, 0.061, 0.018, 0.008, 0.003),
                             (0.380, 0.072, 0.061, 0.012, 0.005, 0.002), (0.470, 0.066, 0.062, 0.003, 0.001, 0.001)])
        if high():
            cut(bl, [box("bl_line", (x, 0, 0.084), (0.0012, 0.06, 0.016)) for x in (0.130, 0.250, 0.340)])
        finish(bl, B, M["silver"], bevel=0.0010)
        glyph(M, [(0.090, 0.068), (0.200, 0.068), (0.210, 0.076), (0.300, 0.076)], 0.0182)
        neon(M, [(0.070, 0.0640), (0.200, 0.0640)], 0.0186)
        neon_top(M, 0.090, 0.230, 0.0845, w=0.0026)
        finish(prism("blade_crest", [(0.100, 0.090, 0.085, 0.006, 0.002, 0.0), (0.260, 0.088, 0.083, 0.005, 0.002, 0.0)]), B, M["silver2"], bevel=0.0005)

    # ================================================================ floating side plates (each flank its own rig)
    PL = [(-0.290, -0.252, 0.056, 0.022), (-0.248, -0.074, 0.058, 0.020), (-0.070, 0.106, 0.058, 0.020), (0.110, 0.286, 0.054, 0.024)]
    for tag, s in (("SideL", 1), ("SideR", -1)):
        with rig(tag):
            for k, (x0, x1, zt, zb) in enumerate(PL[1:]):
                p = side_plate("side_plate", x0, x1, zt, zb, s * 0.0205, t=0.0055, rake=0.014, ch=0.0036)
                if high():
                    cut(p, [box("sp_line", ((x0 + x1) / 2, s * 0.0260, zb + 0.008), (x1 - x0 - 0.03, 0.0012, 0.0012))])
                finish(p, B, M["silver"] if k != 1 else M["silver2"], bevel=0.0008)
                zc = (zt + zb) / 2
                pts = [(x0 + 0.018, zc - 0.007), (x0 + 0.050, zc - 0.007), (x0 + 0.060, zc + 0.003), (x1 - 0.022, zc + 0.003)]
                y0, y1 = sorted((s * 0.0255, s * 0.0270))
                finish(ext_xz("glyph", band(pts, 0.0028), y0, y1), G, M["glow"], bevel=0.0)
            # small steel standoff studs holding nothing: the plates float
            for k, (x0, x1, zt, zb) in enumerate(PL[1:]):
                for x in (x0 + 0.010, x1 - 0.010):
                    finish(cyl("stud", 0.0024, s * 0.0258, s * 0.0272, "Y", x, zb + 0.004, segs=12), T, M["steel"], bevel=0.0)
                y0n, y1n = sorted((s * 0.0256, s * 0.0272))
                finish(box("plate_neon", ((x0 + x1) / 2, (y0n + y1n) / 2, zb + 0.0042), (x1 - x0 - 0.032, y1n - y0n, 0.0026)), G, M["glow"], bevel=0.0)
                if k == 1:  # raised overlay on the middle plate
                    finish(side_plate("overlay", x0 + 0.030, x1 - 0.050, zt - 0.010, zb + 0.012, s * 0.0272, t=0.0018, rake=0.008, ch=0.0012), B, M["silver2"], bevel=0.0005)
    # the rear-most small plate stays fixed (both flanks)
    for s in (1, -1):
        finish(side_plate("rear_plate", PL[0][0], PL[0][1], PL[0][2], PL[0][3], s * 0.0185, t=0.0035, rake=0.008), B, M["silver2"], bevel=0.0006)

    # ================================================================ emitter fork (two prongs, each a rig) + hard-light shard
    for tag, sz in (("ForkU", 1), ("ForkD", -1)):
        with rig(tag):
            def zz(a):
                return BORE_Z + sz * a
            keys = [(0.282, zz(0.024), zz(0.008), 0.013, 0.006, 0.002), (0.420, zz(0.022), zz(0.008), 0.011, 0.005, 0.002),
                    (0.500, zz(0.016), zz(0.008), 0.006, 0.003, 0.001), (0.548, zz(0.010), zz(0.007), 0.0015, 0.0005, 0.0005)]
            if sz < 0:
                keys = [(x, b, t, w, cb, ct) for (x, t, b, w, ct, cb) in keys]
            fk = prism("fork", keys)
            if high():
                cut(fk, [box("fk_line", (x, 0, zz(0.020)), (0.0012, 0.04, 0.012)) for x in (0.330, 0.380, 0.440)])
            finish(fk, B, M["silver"], bevel=0.0008)
            finish(box("fork_glow", (0.400, 0.0, zz(0.0075)), (0.220, 0.0090, 0.0020)), G, M["glow"], bevel=0.0)
            for x in (0.330, 0.460):
                finish(box("fork_tooth", (x, 0.0, zz(0.0062)), (0.008, 0.0090, 0.0026)), T, M["steel"], bevel=0.0004)
    finish(cyl("beam_core", 0.0030, 0.300, 0.420, "X", 0, BORE_Z, segs=8), G, M["plasma"], bevel=0.0)
    finish(shard("shard", (0.478, 0.0, BORE_Z), 0.0065, stretch=1.9), G, M["glow"], bevel=0.0)
    for k, x in enumerate((0.440, 0.512)):
        finish(shard("shard_small", (x, 0.0, BORE_Z), 0.0028, stretch=1.4), G, M["plasma"], bevel=0.0)

    # ================================================================ keel + windowed hard-light cell
    keel = prism("keel", [(-0.230, 0.022, 0.006, 0.014, 0.002, 0.006), (-0.200, 0.022, -0.010, 0.019, 0.002, 0.010),
                          (0.220, 0.022, -0.010, 0.019, 0.002, 0.010), (0.262, 0.022, 0.010, 0.012, 0.002, 0.005)])
    cut(keel, [box("cell_win", (x, 0, 0.010), (0.034, 0.06, 0.012)) for x in (0.000, 0.045, 0.090)])
    if high():
        cut(keel, [box("keel_line", (x, 0, -0.002), (0.0012, 0.06, 0.006)) for x in (-0.160, -0.100, 0.160)])
    finish(keel, D, M["graphite"], bevel=0.0008)
    finish(prism("cell", [(-0.026, 0.016, 0.004, 0.012, 0.002, 0.002), (0.116, 0.016, 0.004, 0.012, 0.002, 0.002)]), G, M["plasma"], bevel=0.0)
    for s in (1, -1):
        finish(side_plate("keel_plate", -0.200, -0.040, 0.018, -0.004, s * 0.0215, t=0.0032, rake=0.010), B, M["silver2"], bevel=0.0006)
        finish(side_plate("keel_plate", 0.130, 0.240, 0.018, -0.002, s * 0.0215, t=0.0032, rake=0.010), B, M["silver2"], bevel=0.0006)

    neon(M, [(-0.190, 0.004), (-0.120, 0.004), (-0.110, -0.002), (-0.050, -0.002)], 0.0248)
    neon(M, [(0.140, -0.000), (0.180, -0.000), (0.190, 0.008), (0.230, 0.008)], 0.0248)
    finish(box("keel_underlight", (0.010, 0.0, -0.0108), (0.320, 0.0050, 0.0012)), G, M["glow"], bevel=0.0)
    # ================================================================ open triangular brace handle (front) + grip + trigger
    tri = ext_xz("brace", [(0.150, -0.008), (0.236, -0.008), (0.172, -0.090), (0.150, -0.090)], -0.0095, 0.0095)
    cut(tri, [ext_xz("brace_hole", [(0.166, -0.012), (0.214, -0.012), (0.170, -0.070), (0.166, -0.070)], -0.02, 0.02)])
    finish(tri, B, M["silver"], bevel=0.0026, segs=1)
    for s in (1, -1):
        finish(box("brace_glow", (0.158, s * 0.0098, -0.048), (0.0036, 0.0008, 0.064)), G, M["glow"], bevel=0.0)
    gp = ext_xz("grip", [(-0.112, -0.002), (-0.150, -0.002), (-0.190, -0.094), (-0.176, -0.104), (-0.150, -0.104), (-0.128, -0.060), (-0.110, -0.018)], -0.0125, 0.0125)
    if high():
        cut(gp, [box("grip_groove", (-0.150, 0, -0.020 - k * 0.012), (0.08, 0.04, 0.0014), rot=[("Y", -24)]) for k in range(6)])
    finish(gp, D, M["graphite"], bevel=0.0030, segs=1)
    for s in (1, -1):
        sp = ext_xz("grip_plate", [(-0.122, -0.010), (-0.146, -0.010), (-0.178, -0.084), (-0.164, -0.092), (-0.150, -0.060)], *sorted((s * 0.0125, s * 0.0150)))
        finish(sp, B, M["silver"], bevel=0.0008, segs=1)
        finish(ext_xz("grip_glyph", band([(-0.140, -0.020), (-0.152, -0.048), (-0.160, -0.060)], 0.0016), *sorted((s * 0.0150, s * 0.0158))), G, M["glow"], bevel=0.0)
    for s in (1, -1):
        finish(ext_xz("brace_neon", band([(0.226, -0.012), (0.172, -0.082)], 0.0030), *sorted((s * 0.0095, s * 0.0103))), G, M["glow"], bevel=0.0)
        finish(ext_xz("grip_neon", band([(-0.116, -0.012), (-0.132, -0.060), (-0.150, -0.098)], 0.0030), *sorted((s * 0.0125, s * 0.0133))), G, M["glow"], bevel=0.0)
    trig = ext_xz("trigger", [(-0.098, -0.002), (-0.090, -0.002), (-0.094, -0.022), (-0.102, -0.030), (-0.104, -0.024)], -0.0030, 0.0030)
    finish(trig, T, M["steel"], bevel=0.0005)

    # ================================================================ chevron tail (stepped, floating)
    for k in range(3):
        x = -0.338 - k * 0.020
        w = 0.022 - k * 0.005
        h = 0.030 - k * 0.006
        ch = ext_xz("chevron", [(x + 0.012, 0.042 + h), (x - 0.010, 0.042 + h * 0.35), (x - 0.010, 0.042 - h * 0.35), (x + 0.012, 0.042 - h),
                                (x + 0.004, 0.042 - h * 0.35), (x + 0.004, 0.042 + h * 0.35)], -w, w)
        finish(ch, B, M["silver"] if k % 2 == 0 else M["silver2"], bevel=0.0010, segs=1)
        neon(M, [(x + 0.010, 0.042 + h * 0.92), (x - 0.008, 0.042 + h * 0.35)], w + 0.0004, h=0.0014)
        if k < 2:
            finish(box("tail_glow", (x - 0.012, 0.0, 0.042), (0.0020, w * 1.4, h * 0.9)), G, M["plasma"], bevel=0.0)


RELOAD = {
    "length": 2.2,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Dorsal": (-0.130, 0.0, 0.080), "Blade": (0.260, 0.0, 0.070), "SideL": (0.0, 0.02, 0.04),
               "SideR": (0.0, -0.02, 0.04), "ForkU": (0.300, 0.0, 0.055), "ForkD": (0.300, 0.0, 0.025)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.08, (0, 0, 0), (0, 0, 1.4)), (0.16, (0, 0, 0), (0, 0, -1.4)), (0.30, (0, 0, -0.006), (10, -4, 0)),
                (1.70, (0, 0, -0.006), (10, -4, 0)), (1.95, (0, 0, 0), (-2, -1, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
        "Dorsal": [(0.0, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0, 0), (0, 0, 0)), (0.55, (0, 0, 0.014), (0, 0, 0)), (1.55, (0, 0, 0.014), (0, 0, 0)),
                   (1.80, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
        "Blade": [(0.0, (0, 0, 0), (0, 0, 0)), (0.36, (0, 0, 0), (0, 0, 0)), (0.62, (0.008, 0, 0.012), (0, -4, 0)), (1.50, (0.008, 0, 0.012), (0, -4, 0)),
                  (1.78, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
        "SideL": [(0.0, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0, 0), (0, 0, 0)), (0.52, (0, 0.014, 0), (0, 0, 0)), (1.58, (0, 0.014, 0), (0, 0, 0)),
                  (1.82, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
        "SideR": [(0.0, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0, 0), (0, 0, 0)), (0.52, (0, -0.014, 0), (0, 0, 0)), (1.58, (0, -0.014, 0), (0, 0, 0)),
                  (1.82, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
        "ForkU": [(0.0, (0, 0, 0), (0, 0, 0)), (0.40, (0, 0, 0), (0, 0, 0)), (0.64, (0, 0, 0.010), (0, -5, 0)), (1.46, (0, 0, 0.010), (0, -5, 0)),
                  (1.74, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
        "ForkD": [(0.0, (0, 0, 0), (0, 0, 0)), (0.40, (0, 0, 0), (0, 0, 0)), (0.64, (0, 0, -0.010), (0, 5, 0)), (1.46, (0, 0, -0.010), (0, 5, 0)),
                  (1.74, (0, 0, 0), (0, 0, 0)), (2.2, (0, 0, 0), (0, 0, 0))],
    },
}


def reload_fx(sc, empties, fps):
    vy_family.glow_keys(sc, fps, ((0.0, 8.0), (0.20, 22.0), (0.55, 4.0), (1.10, 2.0), (1.45, 30.0), (1.80, 10.0), (2.15, 8.0)))


def fx_shots(shoot, bounds, renders, prefix):
    vy_family.shot_fx(shoot, bounds, renders, prefix, (0.556, 0.0, BORE_Z), BLUE, dist=2.6, bolt_x=1.05, beam=False)
