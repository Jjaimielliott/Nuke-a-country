"""Axiom Collective - Disruptor, v3 (2026-12-10 full rethink; v1 and v2 kept untouched).

A compact energy carbine built around an integrated CIRCULAR ACCELERATOR:
  * the bore runs straight through the centre of a drum-shaped accelerator housing; the white-hot core sits
    on the bore axis inside a containment cage, visible through round windows in both side discs
  * a glowing accelerator channel rings the drum; six ceramic ARC SEGMENTS float just outside it on
    magnetic suspension (they rotate as one assembly during reload)
  * rear receiver: curved ceramic shell, floating flank armour on suspension nodes, panel seams, vents,
    titanium charging lever, hard-light ring sight; dark lower with full fire-control group
  * front: containment barrel with three counter-rotating hard-light rings, ported ceramic shroud,
    a six-petal IRIS aperture that opens to fire / vent
Muzzle +X, top +Z, left +Y, metres.

Reload: flank armour lifts, the arc segments spin half a turn around the drum, the core dims and re-ignites,
the iris opens to vent, the containment rings spin up.
"""
from axiom3_kit import *
import vy_family
from vy_plasma_rifle_v3 import surf

GAME_ID = "AxiomDisruptor"
ID = "AXDisruptorV3"
TEXTURE_SETS = "per_group"
GLOW_PREVIEW = 2.2
BORE_Z = 0.040
DC = (0.072, BORE_Z)          # drum centre (x, z)
DR = 0.046                    # drum radius
REAR = [(-0.168, 0.060, 0.024, 0.014), (-0.150, 0.068, 0.018, 0.019), (-0.020, 0.071, 0.014, 0.020), (0.040, 0.070, 0.012, 0.019)]
FRONT = [(0.104, BORE_Z + 0.020, BORE_Z - 0.020, 0.017), (0.170, BORE_Z + 0.017, BORE_Z - 0.017, 0.0150), (0.212, BORE_Z + 0.014, BORE_Z - 0.014, 0.0130)]
DETAILS = [((0.072, 0, 0.040), (0.30, -1.0, 0.20), 0.24), ((0.20, 0, 0.040), (0.55, -1.0, 0.25), 0.18)]
CLOSEUPS = [("integrated accelerator: core on the bore axis, floating arc segments", (0.072, 0, 0.040), (0.30, -1.0, 0.20), 0.22),
            ("aperture: containment rings, ported shroud, iris", (0.215, 0, 0.040), (0.55, -1.0, 0.25), 0.16)]


def materials():
    import axiom3_kit
    return axiom3_kit.materials()


def arc_pts(r0, r1, a0, a1, n=10):
    """annular sector in the XZ plane around the drum centre (angles in degrees)"""
    cx, cz = DC
    outer = [(cx + r1 * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r1 * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    inner = [(cx + r0 * math.cos(math.radians(a1 - (a1 - a0) * i / n)), cz + r0 * math.sin(math.radians(a1 - (a1 - a0) * i / n))) for i in range(n + 1)]
    return outer + inner


def build(M):
    cx, cz = DC
    RS = section(REAR, p=3.6)

    # ================================================================ rear receiver
    up = shell("receiver", REAR, p=3.6, nx=56, na=44)
    cuts = slots(-0.120, -0.040, 5, 0.0, 0.0720, sx=0.0040, sy=0.022, sz=0.012)
    cuts += [rbox("lever_slot", (-0.060, s * 0.0200, 0.032), (0.060, 0.008, 0.0050), 0.0022) for s in (1, -1)]
    cuts += seams([-0.132, -0.020], 0.0, 0.050, 0.05, depth=0.06)
    if high():
        cuts += [box("seam_h", (-0.060, s * 0.0195, 0.024), (0.190, 0.004, 0.0011)) for s in (1, -1)]
    cut(up, cuts)
    finish(up, B, M["ceramic"], bevel=0.0010)
    finish(box("vent_glow", (-0.080, 0.0, 0.0650), (0.092, 0.018, 0.0024)), G, M["plasma"], bevel=0.0)
    for s in (1, -1):
        finish(box("lever_track", (-0.060, s * 0.0170, 0.032), (0.058, 0.004, 0.0030)), G, M["plasma"], bevel=0.0)
    finish(prism("charge_rod", [(-0.050, 0.035, 0.029, 0.0215, 0.0, 0.0), (-0.040, 0.035, 0.029, 0.0215, 0.0, 0.0)]), T, M["titanium"], bevel=0.0004)
    for s in (1, -1):
        finish(cyl("charge_knob", 0.0036, s * 0.0215, s * 0.0280, "Y", -0.045, 0.032, segs=16), T, M["steel"], bevel=0.0005)
    # end cap with chevron fins
    finish(lathe("end_cap", [(-0.168, 0.0140), (-0.176, 0.0150), (-0.182, 0.0120), (-0.184, 0.0060)], "X", 0.0, 0.042, segs=32), T, M["titanium"], bevel=0.0)
    finish(cyl("end_glow", 0.0060, -0.1860, -0.1840, "X", 0.0, 0.042, segs=16), G, M["glow"], bevel=0.0)
    for s in (1, -1):
        fin = ext_xz("tail_fin", rounded([(-0.146, 0.062), (-0.184, 0.066), (-0.190, 0.060), (-0.174, 0.046), (-0.146, 0.042)], 0.002), *sorted((s * 0.0185, s * 0.0215)))
        finish(fin, B, M["ceramic"], bevel=0.0006)
        finish(ext_xz("fin_neon", band([(-0.150, 0.058), (-0.182, 0.0625)], 0.0018), *sorted((s * 0.0212, s * 0.0222))), G, M["glow"], bevel=0.0)

    # floating flank armour (each side its own part, held on suspension nodes)
    for tag, s, (a0, a1) in (("PlateL", 1, (12, 70)), ("PlateR", -1, (110, 168))):
        with rig(tag):
            pl = loft_plate("armor", -0.140, 0.030, RS, a0, a1, off=0.0036, thick=0.0032, taper=0.35, dome=0.5, lip=0.5,
                            nx=None if high() else 12, na=None if high() else 6)
            cut(pl, seams([-0.070], 0.0, 0.060, 0.04, depth=0.08) +
                [rbox("armor_slot", (-0.030 + 0.012 * k, s * 0.020, 0.060), (0.0045, 0.020, 0.010), 0.0018) for k in range(4)])
            finish(pl, B, M["titanium"] if s > 0 else M["ceramic"], bevel=0.0007)
            e = a0 + 3 if s > 0 else a1 - 7
            finish(loft_plate("armor_neon", -0.130, 0.020, RS, e, e + 4, off=0.0070, thick=0.0010, taper=1.0, nx=None if high() else 6, na=2), G, M["glow"], bevel=0.0)
        for x in (-0.118, -0.040, 0.012):
            finish(loft_plate("susp_pad", x - 0.007, x + 0.007, RS, (a0 + a1) / 2 - 8, (a0 + a1) / 2 + 8, off=0.0004, thick=0.0016, taper=1.0, nx=2, na=3),
                   G, M["glow"], bevel=0.0)

    # hard-light ring sight on a titanium post
    finish(prism("sight_post", [(-0.050, 0.082, 0.068, 0.0060, 0.0015, 0.0), (-0.020, 0.082, 0.068, 0.0060, 0.0015, 0.0)]), T, M["titanium"], bevel=0.0004)
    finish(frame_yz("sight_hood", -0.026, 0.094, 0.026, 0.022, 0.0030, 0.010, sides=8, rot=22.5), B, M["ceramic"], bevel=0.0006)
    finish(frame_yz("reticle", -0.026, 0.094, 0.012, 0.012, 0.0010, 0.0008, sides=8, rot=22.5), G, M["glow"], bevel=0.0)
    finish(shard("reticle_dot", (-0.026, 0.0, 0.094), 0.0011, stretch=1.0), G, M["core"], bevel=0.0)

    # ================================================================ lower + fire controls
    lo = shell("lower", [(-0.150, 0.020, 0.000, 0.014), (-0.130, 0.020, -0.002, 0.015), (0.030, 0.020, -0.002, 0.015), (0.044, 0.020, 0.006, 0.011)], p=3.4, nx=32, na=28)
    cut(lo, seams([-0.060], 0.0, 0.010, 0.024, depth=0.05))
    finish(lo, D, M["inner"], bevel=0.0008)
    for x in (-0.138, -0.040, 0.020):
        for s in (1, -1):
            screw(M, (x, s * 0.0148, 0.009), "Y", s, r=0.0017)
    for s in (1, -1):
        neon(M, [(-0.140, 0.0185), (0.028, 0.0185)], 0.0148)
    fire_group(M, dx=-0.026, dz=0.0, guard_front=0.040)

    # ================================================================ circular accelerator (integrated drum)
    hub = lathe("drum", [(-0.0260, 0.0300), (-0.0280, DR - 0.004), (-0.0240, DR), (0.0240, DR), (0.0280, DR - 0.004), (0.0260, 0.0300)], "Y", cx, cz, segs=64)
    cut(hub, [cyl("core_win", 0.0200, -0.040, 0.040, "Y", cx, cz, segs=48)] +
        [rbox("drum_vent", (cx + 0.036 * math.cos(math.radians(a)), 0.0, cz + 0.036 * math.sin(math.radians(a))), (0.010, 0.070, 0.0042), 0.0018, axis="Y")
         for a in (30, 75, 105, 150, 210, 330)] if high() else [cyl("core_win", 0.0200, -0.040, 0.040, "Y", cx, cz, segs=48)])
    finish(hub, B, M["ceramic"], bevel=0.0010, segs=3)
    for s in (1, -1):                                  # titanium bezel round each core window + screws
        finish(ellipse_ring("win_bezel", (cx, s * 0.0262, cz), 0.0215, 0.0215, 0.0022, plane="XZ", nu=48, nv=10), T, M["titanium"], bevel=0.0)
        for k in range(6):
            a = math.radians(30 + 60 * k)
            screw(M, (cx + 0.0300 * math.cos(a), s * 0.0262, cz + 0.0300 * math.sin(a)), "Y", s, r=0.0014)
        finish(ellipse_ring("drum_channel", (cx, s * 0.0186, cz), DR + 0.0012, DR + 0.0012, 0.0026, plane="XZ", nu=64, nv=10), G, M["glow"], bevel=0.0)
    sleeve = cyl("drum_sleeve", 0.0206, -0.0250, 0.0250, "Y", cx, cz, segs=48)   # dark hollow sleeve lining the through-window
    cut(sleeve, [cyl("sleeve_bore", 0.0192, -0.030, 0.030, "Y", cx, cz, segs=48)])
    finish(sleeve, D, M["inner"], bevel=0.0)
    for s in (1, -1):                                 # glowing containment lattice inside the window (struts to the core)
        for k in range(4):
            a = math.radians(45 + 90 * k)
            p0 = (cx + 0.0190 * math.cos(a), s * 0.0060, cz + 0.0190 * math.sin(a))
            p1 = (cx + 0.0120 * math.cos(a), s * 0.0020, cz + 0.0120 * math.sin(a))
            finish(tube("strut", [p0, p1], 0.0009, segs=6, per=1), T, M["steel"], bevel=0.0)
    with rig("Core"):
        finish(ellipsoid("core", (cx, 0.0, cz), (0.0090, 0.0090, 0.0090), u=24, v=12), G, M["core"], bevel=0.0)
        finish(ellipsoid("core_halo", (cx, 0.0, cz), (0.0140, 0.0140, 0.0140), u=24, v=12), G, M["aura"], bevel=0.0)
    for k, (plane, ra, rb) in enumerate((("YZ", 0.0150, 0.0150), ("XZ", 0.0150, 0.0150), ("YZ", 0.0150, 0.0090))):  # containment cage
        r = ellipse_ring("cage", (cx, 0.0, cz), ra, rb, 0.0011, plane=plane, nu=36, nv=6)
        if k == 2:
            rotate(r, 90, "X", (cx, 0.0, cz))
        finish(r, T, M["steel"], bevel=0.0)
    # bore through the drum: glowing feed from the receiver, out to the barrel
    finish(cyl("feed_in", 0.0036, 0.030, cx - 0.010, "X", 0.0, cz, segs=16), G, M["plasma"], bevel=0.0)
    finish(cyl("feed_out", 0.0036, cx + 0.010, 0.120, "X", 0.0, cz, segs=16), G, M["plasma"], bevel=0.0)

    # floating arc segments around the drum (one rotating assembly)
    with rig("Arcs"):
        for k in range(6):
            a0 = 60 * k + 8
            ap = ext_xz("arc", arc_pts(DR + 0.0060, DR + 0.0140, a0, a0 + 44), -0.0170, 0.0170)
            cut(ap, [rbox("arc_slot", (cx + (DR + 0.010) * math.cos(math.radians(a0 + 22)), 0.0, cz + (DR + 0.010) * math.sin(math.radians(a0 + 22))),
                          (0.0060, 0.012, 0.0060), 0.0016, axis="Y")] if high() else [])
            finish(ap, B, M["ceramic"] if k % 2 == 0 else M["titanium"], bevel=0.0010, segs=2)
            for s in (1, -1):
                finish(ext_xz("arc_neon", arc_pts(DR + 0.0128, DR + 0.0142, a0 + 4, a0 + 40, n=8), *sorted((s * 0.0168, s * 0.0176))), G, M["glow"], bevel=0.0)
            am = math.radians(a0 + 22)
            finish(cyl("arc_node", 0.0024, -0.0080, 0.0080, "Y", cx + (DR + 0.0040) * math.cos(am), cz + (DR + 0.0040) * math.sin(am), segs=12),
                   G, M["glow"], bevel=0.0)

    # ================================================================ containment barrel + aperture
    FS = section(FRONT, p=2.4)
    sh = shell("shroud", FRONT, p=2.4, nx=40, na=36)
    cut(sh, slots(0.130, 0.196, 5, 0.0, BORE_Z + 0.017, sx=0.0060, sy=0.022, sz=0.012) +
        [rbox("shroud_win", (0.160, s * 0.016, BORE_Z), (0.064, 0.012, 0.012), 0.004) for s in (1, -1)] +
        [cyl("shroud_bore", 0.0080, 0.090, 0.230, "X", 0.0, BORE_Z, segs=24)] + seams([0.124], 0.0, BORE_Z, 0.05, depth=0.05))
    finish(sh, B, M["ceramic"], bevel=0.0008)
    finned_barrel(M, 0.100, 0.214, BORE_Z, 0.0058, 7, 0.0098, mat="inner", fin_mat="titanium")
    for s in (1, -1):
        finish(box("barrel_glow", (0.160, s * 0.0060, BORE_Z), (0.090, 0.0008, 0.0026)), G, M["glow"], bevel=0.0)
        finish(loft_plate("shroud_neon", 0.110, 0.204, FS, 90 - s * 62 - 2, 90 - s * 62 + 2, off=0.0004, thick=0.0010, taper=1.0, nx=6, na=1), G, M["glow"], bevel=0.0)
    # under-barrel: dark spine with a vertical foregrip stub
    finish(prism("under_spine", [(0.100, BORE_Z - 0.016, BORE_Z - 0.028, 0.0090, 0.002, 0.003), (0.196, BORE_Z - 0.014, BORE_Z - 0.022, 0.0080, 0.002, 0.003)]),
           D, M["inner"], bevel=0.0006)
    for x in (0.116, 0.140, 0.164, 0.188):
        finish(cyl("spine_cell", 0.0024, -0.0092, 0.0092, "Y", x, BORE_Z - 0.022, segs=12), G, M["plasma"], bevel=0.0)
    # three counter-rotating containment rings (one part, spins on reload)
    with rig("Rings"):
        for k, x in enumerate((0.228, 0.244, 0.258)):
            R = 0.0200 - 0.0026 * k
            finish(ring_x("cont_ring", x, BORE_Z, R, 0.0018), G, M["glow"], bevel=0.0)
            for j in range(4):
                a = math.radians(45 + 90 * j + 30 * k)
                finish(box("ring_clip", (x, R * math.cos(a), BORE_Z + R * math.sin(a)), (0.0040, 0.0030, 0.0030), rot=[("X", math.degrees(a))]), T, M["steel"], bevel=0.0003)
    # iris aperture: titanium collar + six petals
    finish(lathe("aperture", [(0.224, 0.0070), (0.220, 0.0124), (0.214, 0.0128), (0.212, 0.0110)], "X", 0.0, BORE_Z, segs=32), T, M["titanium"], bevel=0.0)
    finish(cyl("emitter", 0.0050, 0.2230, 0.2245, "X", 0.0, BORE_Z, segs=20), G, M["core"], bevel=0.0)
    with rig("Iris"):
        for j in range(6):
            a = 60 * j
            pt = ext_yz("petal", rounded([(0.0, BORE_Z + 0.0060), (0.0050, BORE_Z + 0.0120), (0.0, BORE_Z + 0.0150), (-0.0050, BORE_Z + 0.0120)], 0.0008), 0.2245, 0.2270)
            rotate(pt, a, "X", (0.0, 0.0, BORE_Z))
            finish(pt, T, M["steel"], bevel=0.0003)


RELOAD = {
    "length": 2.0,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Arcs": (DC[0], 0.0, DC[1]), "Core": (DC[0], 0.0, DC[1]), "PlateL": (-0.055, 0.019, 0.066),
               "PlateR": (-0.055, -0.019, 0.066), "Rings": (0.244, 0.0, BORE_Z), "Iris": (0.226, 0.0, BORE_Z)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.16, (0, 0, -0.004), (16, -4, 0)), (1.60, (0, 0, -0.004), (16, -4, 0)), (1.80, (0, 0, 0), (-2, 0, 0)), (2.0, (0, 0, 0), (0, 0, 0))],
        "PlateL": [(0.0, (0, 0, 0), (0, 0, 0)), (0.16, (0, 0, 0), (0, 0, 0)), (0.34, (0, 0.006, 0.003), (-14, 0, 0)), (1.40, (0, 0.006, 0.003), (-14, 0, 0)),
                   (1.56, (0, 0, 0), (0, 0, 0)), (2.0, (0, 0, 0), (0, 0, 0))],
        "PlateR": [(0.0, (0, 0, 0), (0, 0, 0)), (0.16, (0, 0, 0), (0, 0, 0)), (0.34, (0, -0.006, 0.003), (14, 0, 0)), (1.40, (0, -0.006, 0.003), (14, 0, 0)),
                   (1.56, (0, 0, 0), (0, 0, 0)), (2.0, (0, 0, 0), (0, 0, 0))],
        "Arcs": [(0.0, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0, 0), (0, 0, 0)), (1.30, (0, 0, 0), (0, 180, 0)), (2.0, (0, 0, 0), (0, 180, 0))],
        "Core": [(0.0, (0, 0, 0), (0, 0, 0), 1.0), (0.30, (0, 0, 0), (0, 0, 0), 1.0), (0.60, (0, 0, 0), (0, 0, 0), 0.6), (1.10, (0, 0, 0), (0, 0, 0), 0.6),
                 (1.30, (0, 0, 0), (0, 0, 0), 1.25), (1.45, (0, 0, 0), (0, 0, 0), 1.0), (2.0, (0, 0, 0), (0, 0, 0), 1.0)],
        "Iris": [(0.0, (0, 0, 0), (0, 0, 0), 1.0), (0.20, (0, 0, 0), (0, 0, 0), 1.0), (0.40, (0, 0, 0), (30, 0, 0), 1.35), (1.40, (0, 0, 0), (30, 0, 0), 1.35),
                 (1.60, (0, 0, 0), (0, 0, 0), 1.0), (2.0, (0, 0, 0), (0, 0, 0), 1.0)],
        "Rings": [(0.0, (0, 0, 0), (0, 0, 0)), (1.30, (0, 0, 0), (0, 0, 0)), (1.90, (0, 0, 0), (-540, 0, 0)), (2.0, (0, 0, 0), (-540, 0, 0))],
    },
}


def reload_fx(sc, empties, fps):
    vy_family.glow_keys(sc, fps, ((0.0, 10.0), (0.30, 22.0), (0.60, 2.5), (1.10, 2.5), (1.30, 34.0), (1.90, 10.0)))


def fx_shots(shoot, bounds, renders, prefix):
    vy_family.shot_fx(shoot, bounds, renders, prefix, (0.228, 0.0, BORE_Z), BLUE, dist=1.9, bolt_x=0.70, beam=False)
