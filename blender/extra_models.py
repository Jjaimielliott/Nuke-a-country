import bpy, bmesh, math, json
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open("/tmp/nuke_lib.py").read())
for k, v in {"BaseTrim": ((0.6, 0.5, 0.3), 0.6, 0.4), "BaseGlow": ((0.9, 0.3, 1.0), 0.0, 0.3), "HeadTrim": ((0.6, 0.5, 0.3), 0.6, 0.4),
             "Coil": ((0.9, 0.3, 1.0), 0.0, 0.3), "Head": ((0.4, 0.25, 0.5), 0.5, 0.4), "Hull": ((0.3, 0.2, 0.4), 0.6, 0.4)}.items():
    MATS[k] = v

def new_verts(p, fn):
    before = set(p.bm.verts)
    fn()
    return [v for v in p.bm.verts if v not in before]
def xform(p, verts, rot=None, loc=None, scale=None):
    if scale: bmesh.ops.scale(p.bm, vec=Vector(scale), verts=verts)
    if rot:
        for axis, deg in rot:
            bmesh.ops.rotate(p.bm, cent=Vector(), matrix=Matrix.Rotation(math.radians(deg), 3, axis), verts=verts)
    if loc: bmesh.ops.translate(p.bm, vec=Vector(loc), verts=verts)
def lathe_y(p, profile, segs, loc=(0, 0, 0), scale=None):
    """lathe around Y (profile = (radius, y))"""
    vs = new_verts(p, lambda: p.lathe([(r, y) for r, y in profile], segs=segs))
    xform(p, vs, rot=[('X', -90)], scale=None)
    # after rotating -90 about X, profile 'z' became +y; mirror sign so +y stays +y
    if scale: bmesh.ops.scale(p.bm, vec=Vector(scale), verts=vs)
    bmesh.ops.translate(p.bm, vec=Vector(loc), verts=vs)
    return vs
def prism(p, pts, width, x=0.0):
    bm = p.bm
    a = [bm.verts.new((x - width / 2, y, z)) for y, z in pts]
    b = [bm.verts.new((x + width / 2, y, z)) for y, z in pts]
    n = len(pts)
    bm.faces.new(list(reversed(a))); bm.faces.new(b)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
def B(p, size, loc, rot=None, bev=0.0):
    p.box(size, loc, rot=rot, bevel=bev)
def torus(p, R, r, loc, axis='Z', segs=40, minor=12):
    vs = new_verts(p, lambda: p.torus(R, r, (0, 0, 0), segs=segs, minor=minor))
    rot = [('X', 90)] if axis == 'Y' else ([('Y', 90)] if axis == 'X' else None)
    xform(p, vs, rot=rot, loc=loc)
def curved_blade(p, pts3, widths, thick):
    """a tapered blade following a polyline of 3D points (flat in XY-ish)"""
    bm = p.bm
    rings = []
    for i, (pt, w) in enumerate(zip(pts3, widths)):
        a = Vector(pt)
        nxt = Vector(pts3[min(i + 1, len(pts3) - 1)]); prv = Vector(pts3[max(i - 1, 0)])
        d = (nxt - prv).normalized()
        side = d.cross(Vector((0, 0, 1))).normalized()
        if side.length < 0.1: side = Vector((1, 0, 0))
        up = side.cross(d).normalized()
        rings.append([bm.verts.new(a + side * w), bm.verts.new(a + up * thick), bm.verts.new(a - side * w), bm.verts.new(a - up * thick)])
    for ra, rb in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new((ra[k], ra[(k + 1) % 4], rb[(k + 1) % 4], rb[k]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])

def finish(objs, width=0.02, segments=3):
    for o in objs:
        if o is None: continue
        m = o.modifiers.new("HiBevel", "BEVEL"); m.width = width; m.segments = segments; m.limit_method = 'ANGLE'; m.angle_limit = 0.6
        o.modifiers.new("WN", "WEIGHTED_NORMAL").keep_sharp = True

out = {}
# =====================================================================
# 1) Ranger: bullpup assault rifle (mag behind the grip, ammo screen on top)
# =====================================================================
cw = coll("RangerNew")
P = {r: Piece() for r in ("Body", "Trim", "Dark", "Glow")}
body, trim, dark, glow = P["Body"], P["Trim"], P["Dark"], P["Glow"]
# main shell: long receiver with a sloped nose and a rounded top
prism(body, [(-1.55, -0.35), (-1.55, 0.2), (-1.3, 0.34), (0.55, 0.36), (0.95, 0.28), (1.45, 0.18), (1.6, 0.02), (1.5, -0.14), (0.4, -0.16), (0.2, -0.05), (-0.35, -0.05), (-0.45, -0.35)], 0.34)
body.cyl(0.19, 0.19, 1.6, (0, -0.35, 0.3), axis='Y', segs=32)          # rounded spine
# butt pad + cheek rest
B(dark, (0.36, 0.1, 0.62), (0, -1.58, -0.07), bev=0.03)
prism(trim, [(-1.45, 0.2), (-0.7, 0.3), (-0.7, 0.42), (-1.35, 0.36)], 0.24)
# carry handle / optic housing with the ammo counter screen
prism(trim, [(-0.65, 0.4), (0.45, 0.4), (0.55, 0.52), (0.35, 0.68), (-0.45, 0.68), (-0.7, 0.55)], 0.26)
B(dark, (0.2, 0.42, 0.04), (0, -0.1, 0.705))
B(glow, (0.16, 0.24, 0.012), (0, -0.25, 0.73))                         # ammo counter screen
for i in range(5):
    B(glow, (0.035, 0.02, 0.006), (-0.06 + i * 0.03, -0.12, 0.733))
dark.cyl(0.08, 0.08, 0.2, (0, 0.5, 0.58), axis='Y', segs=24)            # sight lens housing
glow.cyl(0.06, 0.06, 0.01, (0, 0.61, 0.58), axis='Y', segs=24)
# handguard + shroud with vents
prism(body, [(0.55, -0.12), (1.5, -0.1), (1.6, 0.02), (1.5, 0.2), (0.6, 0.3)], 0.38)
for i in range(6):
    for sx in (-1, 1):
        B(dark, (0.02, 0.08, 0.16), (sx * 0.19, 0.7 + i * 0.13, 0.08))
# barrel + muzzle device
dark.cyl(0.07, 0.07, 0.45, (0, 1.75, 0.06), axis='Y', segs=24)
dark.cyl(0.11, 0.1, 0.28, (0, 2.0, 0.06), axis='Y', segs=24)
for i in range(4):
    B(trim, (0.24, 0.03, 0.05), (0, 1.9 + i * 0.06, 0.06))
# pistol grip (front) + trigger guard
prism(dark, [(0.12, -0.14), (0.38, -0.14), (0.28, -0.72), (0.02, -0.72)], 0.18)
for i in range(4):
    B(trim, (0.19, 0.04, 0.035), (0, 0.32 - i * 0.025, -0.25 - i * 0.12), rot=[('X', 10)])
B(dark, (0.06, 0.6, 0.04), (0, 0.0, -0.32))
B(dark, (0.04, 0.03, 0.18), (0, 0.06, -0.22), rot=[('X', -12)])
# magazine behind the grip (bullpup)
prism(dark, [(-0.42, -0.05), (-0.12, -0.05), (-0.08, -0.7), (-0.38, -0.72)], 0.2)
for i in range(5):
    B(trim, (0.21, 0.24, 0.02), (0, -0.25, -0.15 - i * 0.11))
# side detailing: panel lines, bolts, ejection port, rail
for sx in (-1, 1):
    B(trim, (0.02, 1.0, 0.1), (sx * 0.175, -0.8, 0.05))
    B(dark, (0.02, 0.3, 0.14), (sx * 0.176, 0.15, 0.15))
    for y in (-1.3, -0.9, -0.5, 0.3, 1.1):
        dark.cyl(0.03, 0.03, 0.02, (sx * 0.178, y, 0.22), axis='X', segs=12)
    B(glow, (0.012, 0.4, 0.03), (sx * 0.19, 1.05, 0.22))
B(dark, (0.12, 0.8, 0.04), (0, 1.05, 0.32))
for i in range(9):
    B(dark, (0.15, 0.04, 0.03), (0, 0.7 + i * 0.09, 0.355))
# flashlight under the barrel
dark.cyl(0.07, 0.07, 0.3, (0, 1.35, -0.18), axis='Y', segs=24)
glow.cyl(0.055, 0.055, 0.01, (0, 1.505, -0.18), axis='Y', segs=24)
objs = [pc.build(cw, "Weapon_Ranger_" + r, r if r in MATS else "Body", smooth=False) for r, pc in P.items()]
finish(objs, 0.008, 2)

# =====================================================================
# 2) Plasma turret, tiers 1-10 (organic alien turret with a shield plate)
# =====================================================================
ct = coll("PlasmaNew")
def plasma(tier):
    s = 1 + (tier - 1) * 0.09
    R = {k: Piece() for k in ("Base", "BaseTrim", "BaseGlow", "Head", "HeadTrim", "Gun", "Glow", "Coil1", "Coil2", "Coil3")}
    # base: swept organic pedestal on three claw feet
    R["Base"].lathe([(0, 0), (2.6 * s, 0), (2.7 * s, 0.25 * s), (2.2 * s, 0.6 * s), (1.5 * s, 1.4 * s), (1.2 * s, 2.4 * s), (1.5 * s, 2.9 * s), (1.3 * s, 3.1 * s), (0, 3.1 * s)], segs=48)
    for k in range(3):
        a = k * 2 * math.pi / 3
        pts = [((math.cos(a) * (1.2 + t * 2.6)) * s, (math.sin(a) * (1.2 + t * 2.6)) * s, (1.6 - 1.55 * t * t) * s) for t in [i / 7 for i in range(8)]]
        curved_blade(R["Base"], pts, [0.55 * s * (1 - 0.55 * i / 7) for i in range(8)], 0.22 * s)
        R["BaseGlow"].sphere(0.18 * s, (math.cos(a) * 3.2 * s, math.sin(a) * 3.2 * s, 0.35 * s), segs=16, rings=10)
    torus(R["BaseTrim"], 1.45 * s, 0.1 * s, (0, 0, 2.9 * s), segs=48, minor=12)
    torus(R["BaseTrim"], 2.3 * s, 0.08 * s, (0, 0, 0.6 * s), segs=48, minor=10)
    for k in range(6):
        a = k * math.pi / 3 + 0.5
        R["BaseGlow"].box((0.12 * s, 0.5 * s, 0.05 * s), (math.cos(a) * 1.5 * s, math.sin(a) * 1.5 * s, 1.6 * s), rot=[('Z', math.degrees(a) + 90), ('X', 55)])
    # head: rounded alien shell, sitting above the base (z from ~3.4s)
    hz = 4.4 * s
    R["Head"].sphere(1.6 * s, (0, -0.4 * s, hz), scale=(1.0, 1.35, 0.7), segs=40, rings=24)
    # curved shield plate in front (a slice of a cylinder)
    bm = R["HeadTrim"].bm
    arc = 22; ring = []
    for i in range(arc + 1):
        ang = math.radians(-52 + 104 * i / arc)
        top = (0.85 - 0.35 * abs(i / arc - 0.5) * 2) * s
        col = [bm.verts.new((math.sin(ang) * 2.2 * s * f, math.cos(ang) * 2.2 * s * f - 0.5 * s, hz + zz)) for f, zz in ((1.0, -0.75 * s), (1.0, top), (1.07, top), (1.07, -0.75 * s))]
        ring.append(col)
    for c0, c1 in zip(ring, ring[1:]):
        for k in range(4):
            bm.faces.new((c0[k], c0[(k + 1) % 4], c1[(k + 1) % 4], c1[k]))
    bm.faces.new(list(reversed(ring[0]))); bm.faces.new(ring[-1])
    # window slit in the shield shown with glow
    R["Glow"].box((1.4 * s, 0.05 * s, 0.1 * s), (0, 1.78 * s, hz + 0.55 * s))
    # twin curved emitter prongs reaching forward (the 'gun')
    for sx in (-1, 1):
        pts = [(sx * (0.7 - 0.15 * t + 0.35 * math.sin(t * math.pi)) * s, (1.0 + 3.6 * t) * s, hz + (0.1 + 0.25 * math.sin(t * math.pi)) * s) for t in [i / 12 for i in range(13)]]
        curved_blade(R["Gun"], pts, [0.4 * s * (1 - 0.55 * i / 12) for i in range(13)], 0.22 * s)
        R["HeadTrim"].sphere(0.32 * s, (sx * 0.62 * s, 0.4 * s, hz + 0.3 * s), segs=20, rings=12)
    # glowing plasma core between the prongs + charge coils
    R["Glow"].sphere(0.5 * s, (0, 2.6 * s, hz + 0.2 * s), segs=28, rings=16)
    for i, key in enumerate(("Coil1", "Coil2", "Coil3")):
        if tier >= 1 + i * 3:
            torus(R[key], (0.72 - i * 0.08) * s, 0.07 * s, (0, (2.0 + i * 0.8) * s, hz + 0.2 * s), axis='Y', segs=36, minor=10)
    # tier extras: fins on the shell, extra glow ridges
    if tier >= 4:
        for sx in (-1, 1):
            curved_blade(R["HeadTrim"], [(sx * 1.4 * s, -1.6 * s, hz + 0.2 * s), (sx * 2.0 * s, -2.4 * s, hz + 0.8 * s), (sx * 2.2 * s, -3.0 * s, hz + 1.5 * s)], [0.35 * s, 0.25 * s, 0.08 * s], 0.08 * s)
    if tier >= 7:
        for k in range(5):
            R["Glow"].box((0.06 * s, 1.6 * s, 0.05 * s), ((-0.8 + k * 0.4) * s, -0.6 * s, hz + 1.05 * s))
    if tier >= 9:
        R["BaseGlow"].sphere(0.4 * s, (0, 0, 3.25 * s), segs=24, rings=12)
    objs = []
    for key, pc in R.items():
        role = "Coil" if key.startswith("Coil") else key
        objs.append(pc.build(ct, "Plasma_T%d_%s" % (tier, key), role, smooth=key in ("Head", "Glow", "BaseGlow", "Coil1", "Coil2", "Coil3", "Base")))
    for o in objs:
        if o is not None:
            o.location.x = (tier - 1) * 22
            o["layout_offset"] = [(tier - 1) * 22, 0, 0]
    finish(objs, 0.03 * s, 3)
for t in range(1, 11):
    plasma(t)

# =====================================================================
# 3) Railgun turret, tiers 1-10 (heavy hex mount, twin coiled rails)
# =====================================================================
cr = coll("RailNew")
def railgun(tier):
    s = 1 + (tier - 1) * 0.09
    R = {k: Piece() for k in ("Base", "BaseTrim", "BaseGlow", "Head", "HeadTrim", "Gun", "Glow", "Coil1", "Coil2", "Coil3")}
    # stepped hexagonal mount
    R["Base"].cyl(3.4 * s, 3.6 * s, 0.8 * s, (0, 0, 0.4 * s), segs=6)
    R["Base"].cyl(2.8 * s, 3.1 * s, 1.0 * s, (0, 0, 1.3 * s), segs=6)
    R["Base"].cyl(1.6 * s, 1.9 * s, 1.4 * s, (0, 0, 2.5 * s), segs=24)
    R["BaseTrim"].cyl(2.0 * s, 2.0 * s, 0.25 * s, (0, 0, 3.3 * s), segs=48)
    for k in range(6):
        a = k * math.pi / 3 + math.pi / 6
        R["BaseTrim"].box((1.4 * s, 0.3 * s, 0.9 * s), (math.cos(a) * 3.0 * s, math.sin(a) * 3.0 * s, 0.75 * s), rot=[('Z', math.degrees(a) + 90)], bevel=0.05 * s)
        # hydraulic pistons
        R["Base"].cyl(0.14 * s, 0.14 * s, 1.6 * s, (math.cos(a) * 2.2 * s, math.sin(a) * 2.2 * s, 2.2 * s), segs=16)
        R["BaseGlow"].box((0.3 * s, 0.06 * s, 0.12 * s), (math.cos(a) * 3.45 * s, math.sin(a) * 3.45 * s, 0.5 * s), rot=[('Z', math.degrees(a) + 90)])
    # head: armoured housing
    hz = 4.6 * s
    prism(R["Head"], [(-2.4 * s, hz - 1.0 * s), (1.8 * s, hz - 1.0 * s), (2.4 * s, hz - 0.3 * s), (2.2 * s, hz + 0.9 * s), (-1.6 * s, hz + 1.2 * s), (-2.6 * s, hz + 0.4 * s)], 3.0 * s)
    for sx in (-1, 1):
        prism(R["HeadTrim"], [(-2.0 * s, hz - 0.8 * s), (1.6 * s, hz - 0.8 * s), (2.0 * s, hz - 0.2 * s), (1.6 * s, hz + 0.8 * s), (-1.6 * s, hz + 0.9 * s)], 0.3 * s, sx * 1.65 * s)
        # capacitor banks on the sides
        for i in range(3):
            R["HeadTrim"].cyl(0.28 * s, 0.28 * s, 1.0 * s, (sx * 2.05 * s, (-1.4 + i * 0.75) * s, hz + 0.1 * s), axis='Y', segs=24)
            R["Glow"].cyl(0.2 * s, 0.2 * s, 0.05 * s, (sx * 2.05 * s, (-0.88 + i * 0.75) * s, hz + 0.1 * s), axis='Y', segs=24)
    # twin rails (the gun) with a glowing channel between them
    L = (6.0 + tier * 0.6) * s
    for sx in (-1, 1):
        prism(R["Gun"], [(1.5 * s, -0.35 * s), (1.5 * s + L, -0.25 * s), (1.5 * s + L + 0.4 * s, 0.0), (1.5 * s + L, 0.3 * s), (1.5 * s, 0.4 * s)], 0.42 * s, sx * 0.42 * s)
    for k in range(3):
        pass
    R["Glow"].box((0.2 * s, L, 0.12 * s), (0, 1.5 * s + L / 2, 0.0))
    R["Gun"].box((0.62 * s, L * 0.9, 0.12 * s), (0, 1.5 * s + L * 0.45, -0.32 * s))
    # move rails up to the head height
    for v in R["Gun"].bm.verts: v.co.z += hz
    for v in [v for v in R["Glow"].bm.verts if v.co.z < 1.0 * s]: v.co.z += hz
    # charge coils: rings around the rails, spread along the barrel
    for i, key in enumerate(("Coil1", "Coil2", "Coil3")):
        n = 2 + tier // 3
        for j in range(n):
            y = 1.8 * s + L * (0.12 + 0.8 * (j + i / 3) / n)
            R[key].box((1.6 * s, 0.14 * s, 0.14 * s), (0, y, hz + 0.55 * s))
            R[key].box((1.6 * s, 0.14 * s, 0.14 * s), (0, y, hz - 0.55 * s))
            for sx in (-1, 1):
                R[key].box((0.14 * s, 0.14 * s, 1.24 * s), (sx * 0.8 * s, y, hz))
    # sensor head + vents
    R["HeadTrim"].box((1.0 * s, 0.9 * s, 0.4 * s), (0, -0.3 * s, hz + 1.35 * s), bevel=0.05 * s)
    R["Glow"].box((0.6 * s, 0.05 * s, 0.12 * s), (0, 0.16 * s, hz + 1.35 * s))
    for i in range(5):
        R["Head"].box((2.0 * s, 0.1 * s, 0.08 * s), (0, (-2.2 + i * 0.2) * s, hz + 0.95 * s))
    if tier >= 5:
        for sx in (-1, 1):
            R["HeadTrim"].box((0.25 * s, 2.5 * s, 0.25 * s), (sx * 1.0 * s, -0.5 * s, hz + 1.3 * s), bevel=0.04 * s)
    objs = []
    for key, pc in R.items():
        role = "Coil" if key.startswith("Coil") else key
        objs.append(pc.build(cr, "Railgun_T%d_%s" % (tier, key), role, smooth=key in ("Base",)))
    for o in objs:
        if o is not None:
            o.location.x = (tier - 1) * 22
            o["layout_offset"] = [(tier - 1) * 22, 0, 0]
    finish(objs, 0.03 * s, 3)
for t in range(1, 11):
    railgun(t)

# =====================================================================
# 4) Boss alien ship: "Harbinger" (swept wing blades, belly core, pods)
# =====================================================================
cb = coll("BossNew")
S = {k: Piece() for k in ("Hull", "Trim", "Dark", "Glow")}
# long bulbous hull (lathed along Y, flattened)
lathe_y(S["Hull"], [(0, -38), (3, -37), (7, -30), (10, -18), (11, -6), (10, 6), (8, 16), (5, 26), (2.5, 34), (0, 38)], 48, scale=(1.0, 1.0, 0.55))
# dorsal ridge + spine fins
prism(S["Trim"], [(-30, 4.5), (-10, 7.5), (14, 6.5), (28, 3.5), (28, 4.5), (14, 8.5), (-10, 9.5), (-30, 5.5)], 1.2)
for i in range(6):
    y = -22 + i * 8
    curved_blade(S["Trim"], [(0, y, 5.5), (0, y - 3, 9.5 - i * 0.4), (0, y - 6, 12 - i * 0.6)], [1.2, 0.8, 0.15], 0.35)
# swept-back wing blades (left/right), layered
for sx in (-1, 1):
    for layer, (z, span, back) in enumerate(((0.5, 30, 22), (-1.5, 24, 16))):
        pts = [(sx * (8 + span * t), 10 - back * t * t - 6 * t, z - 2 * t) for t in [i / 12 for i in range(13)]]
        curved_blade(S["Hull"] if layer == 0 else S["Dark"], pts, [6 * (1 - 0.75 * i / 12) for i in range(13)], 0.6)
        for i in range(0, 12, 2):
            t = i / 12
            S["Glow"].box((0.4, 3.0 * (1 - t), 0.15), (sx * (8 + span * t), 10 - back * t * t - 6 * t, z + 0.65 - 2 * t))
    # wingtip spikes
    curved_blade(S["Trim"], [(sx * 37, -18, -1.5), (sx * 41, -28, -3), (sx * 42, -36, -4)], [1.5, 0.8, 0.1], 0.4)
    # hanging pods under the wings
    for k, (x, y) in enumerate(((14, 2), (22, -6))):
        S["Dark"].sphere(2.4 - k * 0.5, (sx * x, y, -4), scale=(0.7, 1.9, 0.7), segs=32, rings=16)
        S["Glow"].sphere(0.9 - k * 0.2, (sx * x, y - 4.3 + k, -4), segs=20, rings=12)
        S["Trim"].box((0.5, 3, 3), (sx * x, y + 1, -2), bevel=0.1)
    # engine pods at the back
    S["Dark"].cyl(2.2, 1.6, 6, (sx * 6, -36, 0), axis='Y', segs=32)
    S["Glow"].cyl(1.4, 1.4, 0.3, (sx * 6, -39.2, 0), axis='Y', segs=32)
# belly plating + the big glowing core (boss weapon)
S["Dark"].sphere(8.5, (0, -2, -3.5), scale=(1.0, 2.2, 0.45), segs=40, rings=20)
S["Glow"].sphere(3.2, (0, 4, -7.2), segs=40, rings=24)
torus(S["Trim"], 3.7, 0.4, (0, 4, -7.0), segs=48, minor=14)
for k in range(8):
    a = k * math.pi / 4
    S["Trim"].box((0.6, 2.5, 0.6), (math.cos(a) * 4.6, 4 + math.sin(a) * 4.6, -6.6), rot=[('Z', math.degrees(a))])
# nose prongs (mandibles) + front glow eye
for sx in (-1, 1):
    curved_blade(S["Trim"], [(sx * 2.5, 30, -0.5), (sx * 4.5, 38, -1), (sx * 4.0, 46, -0.5), (sx * 2.0, 52, 0.5)], [1.8, 1.3, 0.8, 0.1], 0.6)
S["Glow"].sphere(1.4, (0, 36.5, 1.5), scale=(1.4, 1, 0.6), segs=28, rings=16)
# glow seams along the hull
for i in range(10):
    y = -30 + i * 6.5
    r = 10.5 - abs(y) * 0.2
    S["Glow"].box((r * 1.9, 0.25, 0.2), (0, y, 4.2 - abs(y) * 0.05))
objs = [S[k].build(cb, "Alien_Harbinger_" + k, k, smooth=k in ("Hull", "Glow", "Dark")) for k in S]
finish(objs, 0.08, 3)

def export(c, path):
    bpy.ops.object.select_all(action='DESELECT')
    saved = {}
    for o in c.objects:
        o.select_set(True)
        off = o.get("layout_offset")
        if off:
            saved[o.name] = o.location.copy(); o.location = Vector((0, 0, 0))
    bpy.context.view_layer.objects.active = c.objects[0]
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_UNITS', bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type='FACE')
    for o in c.objects:
        if o.name in saved: o.location = saved[o.name]
dg = bpy.context.evaluated_depsgraph_get()
for c, path in ((cw, "/tmp/gen/RangerNew.fbx"), (ct, "/tmp/gen/PlasmaTurret.fbx"), (cr, "/tmp/gen/RailgunTurret.fbx"), (cb, "/tmp/gen/BossShip.fbx")):
    export(c, path)
    out[c.name] = sum(len(o.evaluated_get(dg).data.polygons) for o in c.objects)
bpy.ops.wm.save_as_mainfile(filepath="/tmp/gen/Extras.blend")
print(json.dumps(out))
