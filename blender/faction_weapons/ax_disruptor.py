"""Axiom Collective - Disruptor (special, shield / EMP). Original design: a stubby white projector with a large
gold torus ring at the front holding a floating amber core orb on three struts, two capacitor pods on the
flanks, black underbody, top-mounted gold grip handle and a pistol grip.

Reload (energy cell): both capacitor pods spring out, re-seat, the core flares.
"""
from axiom_kit import *
import bmesh

GAME_ID = "AxiomDisruptor"
ID = "AXDisruptor"
DETAILS = [((0.16, 0, 0.01), (0.5, -1.0, 0.3), 0.34)]


def build(M):
    sec = section([(-0.16, 0.040, -0.034, 0.028), (-0.10, 0.054, -0.044, 0.036), (0.06, 0.054, -0.044, 0.036), (0.12, 0.046, -0.036, 0.030)], p=1.8)
    body = loft("body", -0.16, 0.12, sec, na=32 if high() else 16)
    finish(body, B, M["ceramic"], bevel=0.0016)
    inlay(M, -0.14, 0.10, 0.030, 0.0362)
    glow_line(M, -0.12, 0.08, -0.020, 0.0362)
    # torus ring + struts + core orb
    bm = bmesh.new()
    R, r = 0.058, 0.0100
    nu, nv = (48, 16) if high() else (24, 8)
    vs = [[bm.verts.new((0.0 + r * math.sin(2 * math.pi * j / nv), (R + r * math.cos(2 * math.pi * j / nv)) * math.cos(2 * math.pi * i / nu),
                         (R + r * math.cos(2 * math.pi * j / nv)) * math.sin(2 * math.pi * i / nu))) for j in range(nv)] for i in range(nu)]
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((vs[i][j], vs[(i + 1) % nu][j], vs[(i + 1) % nu][(j + 1) % nv], vs[i][(j + 1) % nv]))
    ring = mesh_object("torus", bm)
    ring.data.transform(Matrix.Translation((0.20, 0, 0.004)))
    finish(ring, T, M["gold"], bevel=0.0)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        st = cyl("strut", 0.0035, 0.0, R, "Y", 0.20, 0.004, segs=10)
        rotate(st, -90 + 120 * k, "X", (0.20, 0, 0.004))
        finish(st, B, M["pearl"], bevel=0.0)
    for x in (0.12, 0.16):
        finish(cyl("neck", 0.020 - (x - 0.12) * 0.1, x, x + 0.04, "X", 0, 0.004, segs=32), B, M["ceramic"], bevel=0.0008)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3 if high() else 2, radius=0.022)
    orb = mesh_object("core", bm)
    orb.data.transform(Matrix.Translation((0.20, 0, 0.004)))
    finish(orb, G, M["glow"], bevel=0.0)
    # capacitor pods
    for tag, s in (("PodL", 1), ("PodR", -1)):
        with rig(tag):
            pod = loft("pod", -0.10, 0.06, section([(-0.10, 0.012, -0.012, 0.010), (-0.08, 0.016, -0.016, 0.014), (0.04, 0.016, -0.016, 0.014), (0.06, 0.010, -0.010, 0.008)], p=1.8), na=20)
            move(pod, (0, s * 0.048, 0.0))
            finish(pod, B, M["pearl"], bevel=0.0010)
            finish(cyl("pod_glow", 0.0100, -0.05, 0.03, "X", s * 0.048, 0.0, segs=24), G, M["glow"], bevel=0.0)
            for x in (-0.06, 0.0):
                finish(cyl("pod_ring", 0.0172, x - 0.003, x + 0.003, "X", s * 0.048, 0.0, segs=24), T, M["gold"], bevel=0.0003)
    under = ext_xz("under", rounded([(-0.15, -0.030), (0.11, -0.030), (0.10, -0.050), (-0.14, -0.050)], 0.004), -0.024, 0.024)
    finish(under, D, M["black"], bevel=0.0014)
    handle = ext_xz("handle", rounded(band([(-0.10, 0.050), (-0.08, 0.090), (0.04, 0.094), (0.07, 0.052)], 0.012), 0.003), -0.007, 0.007)
    finish(handle, T, M["gold"], bevel=0.0012)
    black_grip(M, -0.030, -0.046, rake=1.0, h=0.100, w=0.030)
    guard_trigger(M, 0.020, -0.050, length=0.055)


RELOAD = {
    "length": 1.8,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "PodL": (-0.02, 0.048, 0.0), "PodR": (-0.02, -0.048, 0.0)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, -0.01), (0, 10, 0)), (1.40, (0, 0, -0.01), (0, 10, 0)), (1.60, (0, 0, 0), (0, 0, 0)), (1.8, (0, 0, 0), (0, 0, 0))],
        "PodL": [(0.0, (0, 0, 0), (0, 0, 0)), (0.20, (0, 0, 0), (0, 0, 0)), (0.40, (-0.02, 0.040, 0.02), (0, 0, 25)), (0.42, (-0.02, 0.045, 0.02), (0, 0, 25), 0.0),
                 (0.70, (-0.02, 0.045, 0.02), (0, 0, 25), 0.0), (0.72, (-0.02, 0.040, 0.02), (0, 0, 25)), (1.05, (0, 0, 0), (0, 0, 0)), (1.8, (0, 0, 0), (0, 0, 0))],
        "PodR": [(0.0, (0, 0, 0), (0, 0, 0)), (0.25, (0, 0, 0), (0, 0, 0)), (0.45, (-0.02, -0.040, 0.02), (0, 0, -25)), (0.47, (-0.02, -0.045, 0.02), (0, 0, -25), 0.0),
                 (0.75, (-0.02, -0.045, 0.02), (0, 0, -25), 0.0), (0.77, (-0.02, -0.040, 0.02), (0, 0, -25)), (1.10, (0, 0, 0), (0, 0, 0)), (1.8, (0, 0, 0), (0, 0, 0))],
    },
}
