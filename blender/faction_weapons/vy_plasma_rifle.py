"""Veydran Covenant - Plasma Rifle (primary, automatic). Original design after the Veydran concept sheet
(refs/veydran_plasma_rifle.png): long swept violet carapace over a gunmetal frame, a cyan plasma cell
seen through side windows under a hinged hood, slanted cooling vents in the barrel housing behind
pop-out vent covers, a thin upper fang, a chin lip at the emitter, an underslung fin and a thumbhole
stock that flows into an organic grip.

Reload (vent): Overheat (chamber flares) -> Vent (covers pop out, hood lifts, steam) -> Recharge
(spent cell lifts out, fresh cell drops in, everything seals).
"""
from veydran_kit import *

GAME_ID = "VeydranPlasmaRifle"
ID = "VYPlasmaRifle"
DETAILS = [((-0.01, 0, 0.05), (0.45, -1.0, 0.55), 0.42), ((0.28, 0, 0.0), (0.35, -1.0, 0.25), 0.40)]

# carapace side profile: (x, top z, bottom z, half width)
CAR = [(-0.405, 0.022, 0.004, 0.010), (-0.385, 0.062, -0.018, 0.030), (-0.33, 0.090, -0.026, 0.040),
       (-0.24, 0.104, -0.016, 0.043), (-0.14, 0.104, 0.004, 0.041), (-0.02, 0.096, 0.018, 0.038),
       (0.10, 0.084, 0.024, 0.034), (0.22, 0.068, 0.028, 0.027), (0.32, 0.052, 0.033, 0.017), (0.375, 0.043, 0.038, 0.004)]
CORE = [(-0.25, 0.030, -0.040, 0.020), (-0.15, 0.034, -0.048, 0.025), (0.05, 0.034, -0.050, 0.026),
        (0.16, 0.030, -0.036, 0.024), (0.22, 0.020, -0.020, 0.019)]
BARREL = [(0.10, 0.034, -0.040, 0.028), (0.20, 0.032, -0.034, 0.027), (0.32, 0.027, -0.028, 0.024),
          (0.45, 0.021, -0.021, 0.019), (0.53, 0.016, -0.016, 0.015), (0.548, 0.011, -0.011, 0.010)]
CELL_Z = 0.046
VENT_X = [0.215 + i * 0.026 for i in range(5)]


def vent_cutters(side):
    out = []
    for x in VENT_X:
        c = rbox("slot", (x, side * 0.030, -0.002), (0.0085, 0.030, 0.036), 0.004)
        rotate(c, 28, "Y", (x, 0, -0.002))
        out.append(c)
    return out


def cracks(x0, x1):
    """thin angled grooves across the carapace sides: panel seams of a grown shell"""
    out = []
    for i, x in enumerate([x0 + (x1 - x0) * k for k in (0.22, 0.48, 0.74)]):
        for s in (-1, 1):
            c = box("crack", (x, s * 0.045, 0.040), (0.0018, 0.030, 0.090), rot=[("Y", 24 if i % 2 else -18), ("X", s * 8)])
            out.append(c)
    return out


def build(M):
    car = section(CAR, p=2.3, ridge=0.006)

    # ---- carapace: tail, hinged hood (over the plasma cell), front
    tail = loft("car_tail", -0.405, -0.122, car)
    slits = []
    for side in (-1, 1):
        for i in range(2):
            c = rbox("slit", (-0.285 + i * 0.040, side * 0.047, 0.050), (0.024, 0.020, 0.0065), 0.003)
            rotate(c, -18, "Y", (-0.285 + i * 0.040, 0, 0.050))
            slits.append(c)
    cut(tail, slits + cracks(-0.39, -0.13))
    finish(tail, B, M["carapace"], bevel=0.0016, angle=30)
    for side in (-1, 1):
        for i in range(2):
            g = rbox("slit_glow", (-0.285 + i * 0.040, side * 0.0355, 0.050), (0.021, 0.004, 0.0045), 0.002)
            rotate(g, -18, "Y", (-0.285 + i * 0.040, 0, 0.050))
            finish(g, G, M["glow"], bevel=0.0)
    for x0, x1, a0, a1 in ((-0.370, -0.250, -30, 30), (-0.300, -0.150, 8, 58), (-0.360, -0.230, 26, 66)):
        mirror_plate("tail_scale", x0, x1, car, a0, a1, B, M["violet"], thick=0.0055, taper=0.15)
    crest = loft_plate("tail_crest", -0.375, -0.135, car, 70, 110, thick=0.0060, taper=0.15)
    finish(crest, B, M["violet"], bevel=0.0008, angle=35)

    with rig("Hood"):
        hood = loft("car_hood", -0.118, 0.082, car)
        cut(hood, [cyl("tunnel", 0.0175, -0.13, 0.095, "X", 0, CELL_Z, segs=40)] +
            [rbox("window", (-0.018, s * 0.040, CELL_Z + 0.001), (0.100, 0.050, 0.011), 0.005) for s in (-1, 1)])
        finish(hood, B, M["carapace"], bevel=0.0016, angle=30)
        top = loft_plate("hood_crest", -0.108, 0.072, car, 62, 118, thick=0.0055, taper=0.15)
        finish(top, B, M["violet"], bevel=0.0008, angle=35)
        for s in (-1, 1):  # chrome window frames
            fr = rbox("win_frame", (-0.018, s * 0.0405, CELL_Z + 0.001), (0.108, 0.006, 0.017), 0.007)
            cut(fr, [rbox("win_hole", (-0.018, s * 0.0405, CELL_Z + 0.001), (0.100, 0.02, 0.011), 0.005)])
            finish(fr, T, M["chrome"], bevel=0.0006)

    front = loft("car_front", 0.086, 0.375, car)
    cut(front, cracks(0.09, 0.37))
    finish(front, B, M["carapace"], bevel=0.0016, angle=30)
    for x0, x1, a0, a1 in ((0.100, 0.230, -16, 36), (0.180, 0.330, 18, 56)):
        mirror_plate("front_scale", x0, x1, car, a0, a1, B, M["violet"], thick=0.0050, taper=0.15)

    # ---- the plasma cell (reload part)
    with rig("Cell"):
        finish(cyl("cell_core", 0.0125, -0.088, 0.058, "X", 0, CELL_Z, segs=36), G, M["glow"], bevel=0.0)
        for x0, x1 in ((-0.098, -0.086), (0.056, 0.068)):
            finish(cyl("cell_cap", 0.0145, x0, x1, "X", 0, CELL_Z, segs=36), T, M["chrome"], bevel=0.0008)
        for x in (-0.052, -0.015, 0.022):
            finish(cyl("cell_band", 0.0134, x, x + 0.0035, "X", 0, CELL_Z, segs=36), T, M["chrome"], bevel=0.0004)

    # ---- gunmetal frame
    core = loft("core", -0.25, 0.22, section(CORE, p=3.4), na=40 if high() else 16)
    grooves = []
    for s in (-1, 1):
        for z in (-0.010, -0.022, -0.034):
            grooves.append(rbox("rib", (-0.040, s * 0.027, z), (0.26, 0.006, 0.0035), 0.0017))
    cut(core, grooves)
    finish(core, D, M["gunmetal"], bevel=0.0012, angle=30)
    for s in (-1, 1):  # charge indicator: chrome ring + glowing lens
        ring = cyl("ind_ring", 0.0092, s * 0.0235, s * 0.0285, "Y", 0.020, -0.012, segs=32)
        cut(ring, [cyl("ind_hole", 0.0064, s * 0.020, s * 0.032, "Y", 0.020, -0.012, segs=32)])
        finish(ring, T, M["chrome"], bevel=0.0005)
        finish(cyl("ind_lens", 0.0066, s * 0.022, s * 0.0272, "Y", 0.020, -0.012, segs=32), G, M["glow"], bevel=0.0)

    # ---- barrel housing with slanted cooling vents, glowing heat sinks behind them
    bar_sec = section(BARREL, p=2.5, ridge=0.004)
    housing = loft("housing", 0.10, 0.548, bar_sec)
    cut(housing, vent_cutters(1) + vent_cutters(-1))
    finish(housing, B, M["violet"], bevel=0.0014, angle=30)
    for s in (-1, 1):
        finish(rbox("heat_sink", (0.268, s * 0.0168, -0.002), (0.150, 0.003, 0.040), 0.004), G, M["glow"], bevel=0.0)
    for tag, s in (("VentL", 1), ("VentR", -1)):
        with rig(tag):
            a0, a1 = (-50, 50) if s > 0 else (130, 230)
            cover = loft_plate("vent_cover", 0.195, 0.345, bar_sec, a0, a1, off=0.0004, thick=0.0036, taper=0.6)
            cut(cover, vent_cutters(s))
            finish(cover, B, M["violet"], bevel=0.0008, angle=35)
            finish(rbox("vent_lip", (0.270, s * 0.0300, 0.020), (0.150, 0.0035, 0.0035), 0.0015), T, M["chrome"], bevel=0.0)

    # ---- emitter: chrome ring, glowing core, chin lip
    em = cyl("emitter", 0.0128, 0.536, 0.556, "X", 0, 0, segs=40, r2=0.0112)
    cut(em, [cyl("em_bore", 0.0080, 0.53, 0.56, "X", 0, 0, segs=40)])
    finish(em, T, M["chrome"], bevel=0.0006)
    finish(cyl("em_core", 0.0082, 0.538, 0.551, "X", 0, 0, segs=36), G, M["glow"], bevel=0.0)
    lip = loft("chin", 0.47, 0.566, section([(0.47, -0.014, -0.030, 0.010), (0.53, -0.012, -0.026, 0.007), (0.566, -0.017, -0.019, 0.0015)], p=2.2))
    finish(lip, B, M["carapace"], bevel=0.001, angle=30)

    # ---- upper fang on a gunmetal neck, glow strip underneath
    neck = loft("fang_neck", 0.27, 0.37, section([(0.27, 0.050, 0.012, 0.008), (0.32, 0.048, 0.016, 0.008), (0.37, 0.042, 0.022, 0.004)], p=3.0))
    finish(neck, D, M["gunmetal"], bevel=0.001)
    fang = loft("fang", 0.30, 0.505, section([(0.30, 0.060, 0.034, 0.013), (0.38, 0.056, 0.036, 0.011), (0.46, 0.046, 0.034, 0.006), (0.505, 0.040, 0.035, 0.0015)], p=2.2, ridge=0.003))
    finish(fang, B, M["violet"], bevel=0.0012, angle=30)
    gs = loft("fang_glow", 0.33, 0.47, section([(0.33, 0.0352, 0.0318, 0.0045), (0.47, 0.0350, 0.0330, 0.0018)], p=2.0), na=12)
    finish(gs, G, M["glow"], bevel=0.0)

    # ---- underslung fin
    fin = ext_xz("fin", rounded([(0.10, -0.030), (0.40, -0.019), (0.445, -0.026), (0.36, -0.044), (0.18, -0.060), (0.085, -0.054)],
                                [0.006, 0.004, 0.003, 0.008, 0.010, 0.006]), -0.0065, 0.0065)
    finish(fin, B, M["carapace"], bevel=0.0028, angle=25, segs=3)

    # ---- organic grip with finger grooves
    grip = ext_xz("grip", rounded([(-0.100, -0.038), (-0.026, -0.038), (-0.034, -0.068), (-0.050, -0.126), (-0.062, -0.160),
                                   (-0.082, -0.176), (-0.118, -0.166), (-0.110, -0.118), (-0.104, -0.070)], 0.010), -0.0185, 0.0185)
    cut(grip, [cyl("finger", 0.0068, -0.02, 0.02, "Y", x + 0.0045, z, segs=24) for x, z in ((-0.034, -0.080), (-0.041, -0.104), (-0.049, -0.128))])
    finish(grip, D, M["flesh"], bevel=0.0070, angle=25, segs=4)
    for s in (-1, 1):  # violet grip scale over each side
        gp = ext_xz("grip_scale", rounded([(-0.098, -0.050), (-0.062, -0.050), (-0.070, -0.110), (-0.084, -0.150), (-0.106, -0.140), (-0.102, -0.090)], 0.008),
                    min(s * 0.0175, s * 0.0215), max(s * 0.0175, s * 0.0215))
        finish(gp, B, M["violet"], bevel=0.0016, angle=30)

    # ---- trigger guard + trigger
    guard = ext_xz("guard", rounded(band([(0.036, -0.045), (0.038, -0.064), (0.022, -0.080), (-0.010, -0.085), (-0.040, -0.080)], 0.008), 0.002), -0.006, 0.006)
    finish(guard, D, M["gunmetal"], bevel=0.0018, angle=30)
    trig = ext_xz("trigger", [(0.004, -0.046), (0.012, -0.046), (0.010, -0.060), (0.000, -0.072), (-0.004, -0.070), (0.004, -0.058)], -0.003, 0.003)
    finish(trig, T, M["chrome"], bevel=0.0008)

    # ---- thumbhole stock sweeping from the grip up into the carapace tail
    pts = [(-0.095, -0.142), (-0.17, -0.124), (-0.25, -0.100), (-0.32, -0.070), (-0.37, -0.040), (-0.392, -0.010), (-0.392, 0.012)]
    stock = ext_xz("stock", rounded(band(pts, [0.030, 0.034, 0.036, 0.036, 0.034, 0.030, 0.026]), 0.006), -0.020, 0.020)
    finish(stock, B, M["carapace"], bevel=0.0080, angle=25, segs=4)
    for s in (-1, 1):
        sp = ext_xz("stock_scale", rounded(band(pts[1:5], 0.020), 0.004), s * 0.020 - (0.0035 if s < 0 else 0), s * 0.020 + (0.0035 if s > 0 else 0))
        finish(sp, B, M["violet"], bevel=0.0014, angle=30)
    for s in (-1, 1):  # glowing seam along the stock
        g = ext_xz("stock_glow", rounded(band([(x, z - 0.012) for x, z in pts[1:5]], 0.0030), 0.0012), s * 0.0200 - 0.0010, s * 0.0200 + 0.0010)
        finish(g, G, M["glow"], bevel=0.0)


# Reload (vent): overheat, covers pop out + hood lifts (steam), spent cell out, fresh cell in, seal.
RELOAD = {
    "length": 2.4,
    "pivots": {"Gun": (0.0, 0.0, 0.0), "Hood": (-0.118, 0.0, 0.090), "Cell": (-0.015, 0.0, CELL_Z),
               "VentL": (0.27, 0.03, 0.0), "VentR": (0.27, -0.03, 0.0)},
    "tracks": {
        "Gun": [(0.0, (0, 0, 0), (0, 0, 0)), (0.25, (0, 0, -0.01), (18, -6, 0)), (1.85, (0, 0, -0.01), (18, -6, 0)),
                (2.05, (0, 0, 0), (-4, -3, 0)), (2.25, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
        "VentL": [(0.0, (0, 0, 0), (0, 0, 0)), (0.15, (0, 0, 0), (0, 0, 0)), (0.35, (0, 0.016, 0.004), (0, 0, 0)),
                  (1.60, (0, 0.016, 0.004), (0, 0, 0)), (1.80, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
        "VentR": [(0.0, (0, 0, 0), (0, 0, 0)), (0.15, (0, 0, 0), (0, 0, 0)), (0.35, (0, -0.016, 0.004), (0, 0, 0)),
                  (1.60, (0, -0.016, 0.004), (0, 0, 0)), (1.80, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
        "Hood": [(0.0, (0, 0, 0), (0, 0, 0)), (0.30, (0, 0, 0), (0, 0, 0)), (0.55, (0, 0, 0), (0, -42, 0)),
                 (1.55, (0, 0, 0), (0, -42, 0)), (1.80, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
        "Cell": [(0.0, (0, 0, 0), (0, 0, 0)), (0.60, (0, 0, 0), (0, 0, 0)), (0.85, (0.01, 0, 0.10), (0, -20, 0)),
                 (0.88, (0.01, 0, 0.10), (0, -20, 0), 0.0), (1.05, (0, 0, 0.12), (0, 0, 0), 0.0), (1.08, (0, 0, 0.12), (0, 0, 0)),
                 (1.35, (0, 0, 0), (0, 0, 0)), (1.40, (0, 0, 0.003), (0, 0, 0)), (1.45, (0, 0, 0), (0, 0, 0)), (2.4, (0, 0, 0), (0, 0, 0))],
    },
}


# ------------------------------------------------------------------ preview-only effects
def _emit_mat(name, color, strength, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    out = N.new("ShaderNodeOutputMaterial")
    em = N.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = strength
    if alpha < 1.0:
        tr = N.new("ShaderNodeBsdfTransparent")
        mix = N.new("ShaderNodeMixShader")
        mix.inputs["Fac"].default_value = alpha
        L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
        L.new(mix.outputs[0], out.inputs["Surface"])
        for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
            try:
                setattr(m, attr, val)
            except Exception:
                pass
    else:
        L.new(em.outputs[0], out.inputs["Surface"])
    return m


def _sphere(name, loc, r, mat, scale=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=r)
    ob = mesh_object(name, bm)
    ob.location, ob.scale = loc, scale
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.data.materials.append(mat)
    return ob


def reload_fx(sc, empties, fps):
    """reload video only: the chamber flares (overheat), then dims while venting, then recharges; steam from the vents"""
    sc.frame_set(1)
    glow_mats = {m for o in sc.objects if o.type == "MESH" and o.name.endswith("Glow") for m in o.data.materials if m and m.use_nodes}
    for m in glow_mats:
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not b:
            continue
        s = b.inputs["Emission Strength"]
        for t, v in ((0.0, 6.0), (0.30, 20.0), (0.55, 1.2), (1.30, 1.2), (1.60, 9.0), (2.0, 6.0)):
            s.default_value = v
            s.keyframe_insert("default_value", frame=1 + t * fps)
    steam = _emit_mat("FX_Steam", (0.78, 0.92, 1.0, 1), 1.6, alpha=0.45)
    gun = empties["Gun"]
    puffs = []
    for side in (-1, 1):
        for i, x in enumerate(VENT_X):
            puffs.append(((x, side * 0.040, 0.0), (side * 0.05, 0.07), 0.38 + i * 0.05))
            puffs.append(((x, side * 0.040, 0.0), (side * 0.06, 0.09), 0.85 + i * 0.06))
    for k in range(4):
        puffs.append(((-0.03 + k * 0.03, 0.0, 0.075), (0.0, 0.10), 0.58 + k * 0.05))
    for n, (loc, (dy, dz), t0) in enumerate(puffs):
        p = _sphere("steam%d" % n, loc, 0.011, steam)
        p.parent = gun
        p.matrix_parent_inverse = gun.matrix_world.inverted()
        keys = ((t0 - 0.01, loc, 0.0), (t0, loc, 0.3), (t0 + 0.35, (loc[0], loc[1] + dy * 0.6, loc[2] + dz * 0.6), 1.5),
                (t0 + 0.75, (loc[0] + 0.01, loc[1] + dy, loc[2] + dz), 0.0))
        for t, l, s in keys:
            p.location = l
            p.scale = (s, s, s)
            p.keyframe_insert("location", frame=1 + t * fps)
            p.keyframe_insert("scale", frame=1 + t * fps)


def fx_shots(shoot, bounds, renders, prefix):
    """still render: cyan muzzle flash at the emitter and a plasma bolt in flight"""
    import os
    core = _emit_mat("FX_Core", (0.85, 0.97, 1.0, 1), 40.0)
    hot = _emit_mat("FX_Plasma", (0.25, 0.80, 1.0, 1), 18.0)
    halo = _emit_mat("FX_Halo", (0.20, 0.70, 1.0, 1), 4.0, alpha=0.35)
    made = [_sphere("flash", (0.566, 0, 0), 0.016, core), _sphere("flash_halo", (0.57, 0, 0), 0.034, halo)]
    for ang in (0, 72, 144, 216, 288):  # five plasma petals
        a = math.radians(ang)
        made.append(_sphere("petal", (0.585, 0.022 * math.cos(a), 0.022 * math.sin(a)), 0.012, hot, scale=(1.8, 0.5, 0.5)))
    made.append(_sphere("bolt", (0.88, 0, 0.012), 0.016, core, scale=(2.6, 1, 1)))
    made.append(_sphere("bolt_halo", (0.87, 0, 0.012), 0.030, halo, scale=(2.4, 1, 1)))
    trail = cyl("trail", 0.0015, 0.64, 0.86, "X", 0, 0.008, segs=24, r2=0.010)
    trail.data.materials.append(hot)
    made.append(trail)
    c = bounds["c"]
    shoot(os.path.join(renders, prefix + "_fx.png"), (0.40, -1.0, 0.22), focus=(c[0] + 0.18, 0, c[2]), lens=60, dist=2.6)
    for o in made:
        bpy.data.objects.remove(o)
