"""Axiom Collective - Disruptor, v2 (precursor-machine redesign; v1 kept untouched). White + blue hard-light.

Unique to the disruptor (shield / EMP projector):
  * HEX GATE: a big floating hexagonal frame at the front, double-ringed with hard-light
  * SHARD CORE: a cluster of hard-light shards hovering inside the gate (one big, six small around it)
  * CAPACITOR PODS: two faceted pods held off the flanks on graphite struts, windowed with hard-light
  * a stubby stepped body, angular top handle, grip
Muzzle +X, top +Z, left +Y, metres.

Reload (recharge): the pods slide out and their windows flare -> the hex gate turns a sixth of a turn ->
pods slam home and the shard core pulses.
"""
from axiom2_kit import *
import vy_family

GAME_ID = "AxiomDisruptor"
ID = "AXDisruptorV2"
TEXTURE_SETS = "per_group"
GLOW_PREVIEW = 2.2
BORE_Z = 0.046
GATE_X = 0.150
DETAILS = [((0.15, 0, 0.046), (0.5, -1.0, 0.3), 0.30), ((-0.03, -0.05, 0.05), (0.2, -1.0, 0.3), 0.30)]
CLOSEUPS = [("hex gate + shard core", (0.150, 0, 0.046), (0.60, -1.0, 0.30), 0.26),
            ("capacitor pod (slides out on reload)", (-0.020, -0.050, 0.044), (0.15, -1.0, 0.25), 0.24)]


def materials():
    import axiom2_kit
    return axiom2_kit.materials()


def build(M):
    finish(prism("core", [(-0.150, 0.066, 0.022, 0.014, 0.005, 0.005), (0.100, 0.066, 0.022, 0.014, 0.005, 0.005),
                          (0.118, 0.060, 0.030, 0.010, 0.004, 0.004)]), D, M["graphite"], bevel=0.0008)
    body = prism("body", [(-0.160, 0.070, 0.012, 0.018, 0.008, 0.006), (-0.140, 0.086, 0.002, 0.030, 0.014, 0.010),
                          (0.040, 0.088, 0.002, 0.032, 0.014, 0.010), (0.090, 0.078, 0.012, 0.024, 0.010, 0.007)])
    if high():
        cut(body, [box("body_line", (x, 0, 0.088), (0.0012, 0.08, 0.020)) for x in (-0.100, -0.020)])
    finish(body, B, M["silver"], bevel=0.0012)
    for sy in (1, -1):
        neon_top(M, -0.120, 0.030, 0.0880, w=0.0026, y=sy * 0.0160)
        neon(M, [(-0.140, 0.0110), (0.060, 0.0110)], 0.0320)
    neck = prism("neck", [(0.086, 0.070, 0.022, 0.020, 0.008, 0.008), (0.124, 0.064, 0.028, 0.016, 0.006, 0.006)])
    finish(neck, B, M["silver2"], bevel=0.0009)
    finish(frame_yz("neck_glow", 0.126, BORE_Z, 0.034, 0.038, 0.0028, 0.0030, sides=6, rot=30), G, M["glow"], bevel=0.0)
    finish(box("underlight", (-0.040, 0.0, 0.0012), (0.180, 0.0080, 0.0012)), G, M["glow"], bevel=0.0)

    # top handle (angular arch)
    arch = ext_xz("handle", [(-0.110, 0.084), (-0.090, 0.130), (0.010, 0.130), (0.030, 0.084), (0.014, 0.084), (-0.002, 0.118), (-0.080, 0.118), (-0.094, 0.084)],
                  -0.0085, 0.0085)
    finish(arch, B, M["silver2"], bevel=0.0020, segs=1)
    finish(ext_xz("handle_neon", band([(-0.078, 0.1175), (-0.004, 0.1175)], 0.0030), -0.0055, 0.0055), G, M["glow"], bevel=0.0)

    # capacitor pods on struts (each a moving part)
    for tag, s in (("PodL", 1), ("PodR", -1)):
        with rig(tag):
            pod = prism("pod", [(-0.120, 0.060, 0.030, 0.008, 0.004, 0.004), (-0.100, 0.066, 0.024, 0.013, 0.006, 0.006),
                                (0.040, 0.066, 0.024, 0.013, 0.006, 0.006), (0.064, 0.058, 0.032, 0.008, 0.004, 0.004)], yc=s * 0.056)
            cut(pod, [box("pod_win", (x, s * 0.069, 0.045), (0.028, 0.010, 0.022)) for x in (-0.070, -0.030, 0.010)])
            finish(pod, B, M["silver"], bevel=0.0009)
            finish(prism("pod_cell", [(-0.090, 0.054, 0.036, 0.0090, 0.003, 0.003), (0.030, 0.054, 0.036, 0.0090, 0.003, 0.003)], yc=s * 0.056), G, M["plasma"], bevel=0.0)
            y0, y1 = sorted((s * 0.0685, s * 0.0695))
            finish(ext_xz("pod_neon", band([(-0.100, 0.0280), (0.040, 0.0280)], 0.0026), y0, y1), G, M["glow"], bevel=0.0)
            for x in (-0.080, 0.020):
                finish(box("strut", (x, s * 0.038, 0.045), (0.012, 0.016, 0.010)), D, M["graphite"], bevel=0.0006)

    # hex gate (moves) + shard core (moves)
    with rig("Gate"):
        finish(frame_yz("gate", GATE_X, BORE_Z, 0.124, 0.124, 0.011, 0.018, sides=6, rot=30), B, M["silver"], bevel=0.0012)
        finish(frame_yz("gate_inner", GATE_X + 0.006, BORE_Z, 0.098, 0.098, 0.0030, 0.0040, sides=6, rot=30), G, M["glow"], bevel=0.0)
        finish(frame_yz("gate_outer_glow", GATE_X - 0.010, BORE_Z, 0.132, 0.132, 0.0024, 0.0030, sides=6, rot=30), G, M["glow"], bevel=0.0)
        for k in range(6):
            a = math.radians(30 + 60 * k)
            c = (GATE_X + 0.012, 0.056 * math.cos(a), BORE_Z + 0.056 * math.sin(a))
            finish(box("gate_node", c, (0.010, 0.008, 0.008), rot=[("X", 30 + 60 * k)]), T, M["steel"], bevel=0.0005)
    with rig("Core"):
        finish(shard("core_shard", (GATE_X, 0.0, BORE_Z), 0.012, stretch=1.3), G, M["glow"], bevel=0.0)
        for k in range(6):
            a = math.radians(60 * k)
            finish(shard("orbit_shard", (GATE_X, 0.026 * math.cos(a), BORE_Z + 0.026 * math.sin(a)), 0.0045, stretch=1.5), G, M["plasma"], bevel=0.0)

    ax_grip(M, -0.040, 0.004, s=1.0)
    chevron_tail(M, -0.166, 0.046, n=2, w0=0.022, h0=0.032, step=0.018)


RELOAD = {
    "length": 2.0,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "PodL": (-0.030, 0.056, 0.045), "PodR": (-0.030, -0.056, 0.045), "Gate": (GATE_X, 0.0, BORE_Z), "Core": (GATE_X, 0.0, BORE_Z)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.18, (0, 0, -0.004), (10, -3, 0)), (1.60, (0, 0, -0.004), (10, -3, 0)), (1.80, (0, 0, 0), (-2, 0, 0)), (2.0, (0, 0, 0), (0, 0, 0))],
        "PodL": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, 0), (0, 0, 0)), (0.42, (0, 0.016, 0), (0, 0, 0)), (1.40, (0, 0.016, 0), (0, 0, 0)),
                 (1.56, (0, 0, 0), (0, 0, 0)), (2.0, (0, 0, 0), (0, 0, 0))],
        "PodR": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, 0), (0, 0, 0)), (0.42, (0, -0.016, 0), (0, 0, 0)), (1.40, (0, -0.016, 0), (0, 0, 0)),
                 (1.56, (0, 0, 0), (0, 0, 0)), (2.0, (0, 0, 0), (0, 0, 0))],
        "Gate": [(0.0, (0, 0, 0), (0, 0, 0)), (0.42, (0, 0, 0), (0, 0, 0)), (1.20, (0, 0, 0), (60, 0, 0)), (2.0, (0, 0, 0), (60, 0, 0))],
        "Core": [(0.0, (0, 0, 0), (0, 0, 0), 1.0), (0.42, (0, 0, 0), (0, 0, 0), 1.0), (0.80, (0, 0, 0), (-90, 0, 0), 0.7), (1.40, (0, 0, 0), (-180, 0, 0), 0.7),
                 (1.62, (0, 0, 0), (-200, 0, 0), 1.25), (1.80, (0, 0, 0), (-210, 0, 0), 1.0), (2.0, (0, 0, 0), (-210, 0, 0), 1.0)],
    },
}


def reload_fx(sc, empties, fps):
    vy_family.glow_keys(sc, fps, ((0.0, 8.0), (0.42, 26.0), (0.80, 3.0), (1.40, 3.0), (1.62, 32.0), (1.95, 8.0)))


def fx_shots(shoot, bounds, renders, prefix):
    vy_family.shot_fx(shoot, bounds, renders, prefix, (GATE_X + 0.02, 0.0, BORE_Z), BLUE, dist=1.9, bolt_x=0.60, beam=False)
