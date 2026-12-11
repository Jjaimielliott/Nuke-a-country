"""Axiom Collective - Gauss Cannon, v2 (precursor-machine redesign; v1 kept untouched). White + blue hard-light.

Unique to the gauss cannon (heavy, shoulder-fired):
  * OPEN ACCELERATOR: an upper and a lower rail (vertical pair, much bigger than the rifle's fork) with the
    slug's hard-light track between them, ringed by big rectangular COIL FRAMES
  * a massive layered BREECH with a stepped deck, a SLUG seen glowing through the breech window
  * a heavy SLUG BLOCK under the breech that drops out and is replaced on reload
  * angular carry fin, rear grip + triangular front brace, chevron tail
Muzzle +X, top +Z, left +Y, metres.

Reload: the rails part vertically -> the spent slug block drops away -> a fresh one rises in ->
the rails clamp shut and the coils light from back to front.
"""
from axiom2_kit import *
import vy_family

GAME_ID = "AxiomGaussCannon"
ID = "AXGaussCannonV2"
TEXTURE_SETS = "per_group"
GLOW_PREVIEW = 2.2
BORE_Z = 0.048
COIL_X = [0.090 + 0.105 * k for k in range(6)]
DETAILS = [((0.35, 0, 0.05), (0.45, -1.0, 0.3), 0.50), ((-0.22, 0, 0.02), (0.3, -1.0, 0.3), 0.50)]
CLOSEUPS = [("open accelerator + coil frames", (0.330, 0, 0.048), (0.45, -1.0, 0.30), 0.40),
            ("breech + slug block (drops on reload)", (-0.230, -0.030, 0.010), (0.25, -1.0, 0.25), 0.44)]


def materials():
    import axiom2_kit
    return axiom2_kit.materials()


def build(M):
    # breech: graphite core, big layered white block, deck, window onto the slug
    finish(prism("core", [(-0.500, 0.080, 0.016, 0.018, 0.006, 0.006), (0.030, 0.080, 0.016, 0.018, 0.006, 0.006),
                          (0.050, 0.074, 0.022, 0.014, 0.005, 0.005)]), D, M["graphite"], bevel=0.0010)
    br = prism("breech", [(-0.520, 0.100, 0.000, 0.026, 0.010, 0.008), (-0.490, 0.120, -0.020, 0.044, 0.018, 0.012),
                          (-0.040, 0.124, -0.020, 0.046, 0.018, 0.012), (0.040, 0.108, -0.006, 0.036, 0.014, 0.010)])
    cut(br, [box("slug_win", (-0.150, s * 0.046, 0.050), (0.200, 0.016, 0.036)) for s in (1, -1)])
    if high():
        cut(br, [box("br_line", (x, 0, 0.124), (0.0014, 0.10, 0.024)) for x in (-0.420, -0.300, -0.060)])
    finish(br, B, M["silver"], bevel=0.0014)
    finish(prism("slug", [(-0.236, 0.062, 0.038, 0.012, 0.005, 0.005), (-0.080, 0.062, 0.038, 0.012, 0.005, 0.005), (-0.060, 0.054, 0.046, 0.004, 0.002, 0.002)]),
           G, M["plasma"], bevel=0.0)
    for x in (-0.200, -0.150, -0.100):
        finish(box("slug_bar", (x, 0.0, 0.050), (0.006, 0.096, 0.036)), T, M["steel"], bevel=0.0005)
    deck = prism("deck", [(-0.450, 0.132, 0.126, 0.020, 0.005, 0.001), (-0.420, 0.140, 0.126, 0.030, 0.008, 0.002),
                          (-0.160, 0.140, 0.126, 0.030, 0.008, 0.002), (-0.130, 0.132, 0.126, 0.022, 0.005, 0.001)])
    finish(deck, B, M["silver2"], bevel=0.0009)
    finish(box("deck_glow", (-0.290, 0.0, 0.1252), (0.270, 0.040, 0.0020)), G, M["plasma"], bevel=0.0)
    for sy in (1, -1):
        neon_top(M, -0.460, -0.060, 0.1240, w=0.0028, y=sy * 0.0250)
        neon(M, [(-0.480, 0.0020), (0.020, 0.0020)], 0.0460)
    flank_plates(M, [(-0.490, -0.380, 0.110, 0.074), (-0.370, -0.270, 0.110, 0.074), (-0.040, 0.030, 0.100, 0.070)], 0.0460, t=0.0055)
    # carry fin
    fin = ext_xz("carry_fin", [(-0.400, 0.140), (-0.370, 0.176), (-0.180, 0.176), (-0.150, 0.140), (-0.172, 0.140), (-0.190, 0.162), (-0.356, 0.162), (-0.374, 0.140)],
                 -0.0095, 0.0095)
    finish(fin, B, M["silver"], bevel=0.0024, segs=1)
    finish(ext_xz("fin_neon", band([(-0.352, 0.1615), (-0.194, 0.1615)], 0.0032), -0.0065, 0.0065), G, M["glow"], bevel=0.0)

    # slug block under the breech (moves)
    with rig("Block"):
        blk = prism("block", [(-0.330, -0.020, -0.070, 0.026, 0.004, 0.010), (-0.150, -0.020, -0.070, 0.026, 0.004, 0.010)])
        cut(blk, [box("block_win", (x, s * 0.026, -0.044), (0.036, 0.010, 0.022)) for x in (-0.290, -0.240, -0.190) for s in (1, -1)])
        finish(blk, B, M["silver2"], bevel=0.0012)
        finish(prism("block_cells", [(-0.316, -0.032, -0.056, 0.0232, 0.002, 0.002), (-0.164, -0.032, -0.056, 0.0232, 0.002, 0.002)]), G, M["plasma"], bevel=0.0)
        finish(box("block_neon", (-0.240, 0.0, -0.0712), (0.150, 0.0080, 0.0014)), G, M["glow"], bevel=0.0)

    # open accelerator: upper + lower rails (each a moving part)
    for tag, sz in (("RailU", 1), ("RailD", -1)):
        with rig(tag):
            def zz(a):
                return BORE_Z + sz * a
            keys = [(0.030, zz(0.042), zz(0.014), 0.024, 0.010, 0.004), (0.600, zz(0.038), zz(0.014), 0.020, 0.008, 0.004),
                    (0.700, zz(0.028), zz(0.014), 0.012, 0.005, 0.003), (0.740, zz(0.018), zz(0.014), 0.004, 0.0015, 0.0015)]
            if sz < 0:
                keys = [(x, b, t, w, cb, ct) for (x, t, b, w, ct, cb) in keys]
            r = prism("rail", keys)
            if high():
                cut(r, [box("rail_line", (x, 0, zz(0.040)), (0.0014, 0.06, 0.016)) for x in COIL_X])
            finish(r, B, M["silver"], bevel=0.0010)
            finish(box("rail_glow", (0.380, 0.0, zz(0.0135)), (0.680, 0.0140, 0.0016)), G, M["glow"], bevel=0.0)
            for sy in (1, -1):
                y0, y1 = sorted((sy * 0.0196, sy * 0.0206))
                finish(ext_xz("rail_neon", band([(0.060, zz(0.022)), (0.640, zz(0.022))], 0.0030), y0, y1), G, M["glow"], bevel=0.0)
    finish(cyl("track", 0.0040, 0.040, 0.700, "X", 0, BORE_Z, segs=8), G, M["plasma"], bevel=0.0)
    for k, x in enumerate(COIL_X):
        finish(frame_yz("coil", x, BORE_Z, 0.072, 0.116, 0.0070, 0.016), B, M["silver2"] if k % 2 else M["silver"], bevel=0.0010)
        finish(frame_yz("coil_glow", x + 0.0085, BORE_Z, 0.064, 0.108, 0.0022, 0.0020), G, M["glow"], bevel=0.0)
    finish(shard("muzzle_shard", (0.760, 0.0, BORE_Z), 0.0080, stretch=1.8), G, M["glow"], bevel=0.0)

    # grips: rear grip + triangular front brace under the breech front
    ax_grip(M, -0.400, -0.020, s=1.05)
    tri = ext_xz("brace", [(-0.090, -0.020), (0.010, -0.020), (-0.064, -0.112), (-0.090, -0.112)], -0.0110, 0.0110)
    cut(tri, [ext_xz("brace_hole", [(-0.074, -0.030), (-0.016, -0.030), (-0.068, -0.094), (-0.074, -0.094)], -0.03, 0.03)])
    finish(tri, B, M["silver"], bevel=0.0028, segs=1)
    for sy in (1, -1):
        finish(ext_xz("brace_neon", band([(0.000, -0.024), (-0.064, -0.104)], 0.0032), *sorted((sy * 0.0110, sy * 0.0118))), G, M["glow"], bevel=0.0)
    chevron_tail(M, -0.530, 0.050, n=3, w0=0.034, h0=0.050, step=0.022)


RELOAD = {
    "length": 2.6,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "RailU": (0.350, 0.0, BORE_Z + 0.03), "RailD": (0.350, 0.0, BORE_Z - 0.03), "Block": (-0.240, 0.0, -0.045)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, -0.008), (12, -5, 0)), (2.20, (0, 0, -0.008), (12, -5, 0)), (2.42, (0, 0, 0), (-3, 0, 0)), (2.6, (0, 0, 0), (0, 0, 0))],
        "RailU": [(0.0, (0, 0, 0), (0, 0, 0)), (0.22, (0, 0, 0), (0, 0, 0)), (0.46, (0, 0, 0.010), (0, 0, 0)), (1.94, (0, 0, 0.010), (0, 0, 0)),
                  (2.14, (0, 0, 0), (0, 0, 0)), (2.6, (0, 0, 0), (0, 0, 0))],
        "RailD": [(0.0, (0, 0, 0), (0, 0, 0)), (0.22, (0, 0, 0), (0, 0, 0)), (0.46, (0, 0, -0.010), (0, 0, 0)), (1.94, (0, 0, -0.010), (0, 0, 0)),
                  (2.14, (0, 0, 0), (0, 0, 0)), (2.6, (0, 0, 0), (0, 0, 0))],
        "Block": [(0.0, (0, 0, 0), (0, 0, 0), 1.0), (0.50, (0, 0, 0), (0, 0, 0), 1.0), (0.90, (0, 0, -0.160), (-20, 0, 0), 1.0),
                  (0.92, (0, 0, -0.160), (0, 0, 0), 0.0), (1.10, (0, 0, -0.090), (0, 0, 0), 0.0), (1.12, (0, 0, -0.090), (0, 0, 0), 1.0),
                  (1.70, (0, 0, 0), (0, 0, 0), 1.0), (2.6, (0, 0, 0), (0, 0, 0), 1.0)],
    },
}


def reload_fx(sc, empties, fps):
    vy_family.glow_keys(sc, fps, ((0.0, 8.0), (0.22, 20.0), (0.60, 3.0), (1.70, 3.0), (1.94, 18.0), (2.20, 32.0), (2.5, 8.0)))


def fx_shots(shoot, bounds, renders, prefix):
    vy_family.shot_fx(shoot, bounds, renders, prefix, (0.770, 0.0, BORE_Z), BLUE, dist=3.2, bolt_x=1.30, beam=False)
