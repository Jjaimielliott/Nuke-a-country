import bpy, bmesh, math, json, random
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open("/tmp/nuke_lib.py").read())
exec(open("/tmp/gen2/lib2.py").read())
for k, v in {"BaseTrim": ((0.6, 0.5, 0.3), 0.6, 0.4), "BaseGlow": ((0.9, 0.3, 1.0), 0.0, 0.3),
             "HeadTrim": ((0.6, 0.5, 0.3), 0.6, 0.4), "Coil": ((0.9, 0.3, 1.0), 0.0, 0.3),
             "Coil1": ((0.9, 0.3, 1.0), 0.0, 0.3), "Coil2": ((0.9, 0.3, 1.0), 0.0, 0.3),
             "Coil3": ((0.9, 0.3, 1.0), 0.0, 0.3), "Head": ((0.4, 0.25, 0.5), 0.5, 0.4),
             "Base": ((0.35, 0.4, 0.3), 0.6, 0.45), "Gun": ((0.12, 0.12, 0.14), 0.8, 0.35),
             "Body": ((0.8, 0.8, 0.82), 0.4, 0.4), "Accent": ((0.8, 0.4, 0.1), 0.5, 0.4),
             "Hull": ((0.3, 0.2, 0.4), 0.6, 0.4)}.items():
    MATS[k] = v

out = {}

# =====================================================================
#  THE NUKE - a detailed ICBM: ogive warhead, stage rings, hull panels,
#  cable runs, grid fins, four gimballed engine bells. Model is Z-up.
#  Parts: Rocket_Body / Rocket_Accent / Rocket_Dark / Rocket_Glow
# =====================================================================
def lathe_z(p, profile, segs=40, loc=(0, 0, 0)):
    """lathe (radius, z) around the Z axis"""
    vs = new_verts(p, lambda: p.lathe(profile, segs=segs))
    if loc != (0, 0, 0):
        bmesh.ops.translate(p.bm, vec=Vector(loc), verts=vs)
    return vs

def nuke(S):
    # --- body: pointed ogive nose, long cylinder, flared skirt
    prof = []
    for i in range(13):            # ogive nose
        t = i / 12
        z = 19.0 - 6.2 * t
        r = 2.05 * math.sin(t * math.pi / 2) ** 0.75
        prof.append((r, z))
    prof += [(2.05, 12.2), (2.05, 11.4), (2.2, 11.0), (2.2, 4.2), (2.05, 3.8),
             (2.05, 2.0), (2.5, 1.2), (2.6, 0.55), (2.35, 0.3), (0.0, 0.3)]
    lathe_z(S["Body"], prof, segs=44)
    # --- stage bands and panel rings
    for z, r, h in ((12.6, 2.14, 0.55), (11.1, 2.3, 0.45), (7.6, 2.28, 0.4), (4.0, 2.3, 0.5), (1.9, 2.4, 0.45)):
        S["Accent"].cyl(r, r, h, (0, 0, z), axis='Z', segs=44)
    # --- hull plating: long panels with recessed seams
    for k in range(10):
        a = k * math.tau / 10
        x, y = math.cos(a) * 2.12, math.sin(a) * 2.12
        S["Dark"].box((0.16, 0.5, 7.0), (x, y, 8.0), rot=[('Z', math.degrees(a))])
        S["Dark"].box((0.16, 0.5, 2.6), (x, y, 13.4), rot=[('Z', math.degrees(a))])
    # --- cable conduits down two sides
    for a in (0.5, math.pi - 0.5):
        x, y = math.cos(a) * 2.28, math.sin(a) * 2.28
        S["Dark"].box((0.62, 0.62, 9.0), (x, y, 7.6), rot=[('Z', math.degrees(a))], bevel=0.15)
        for k in range(7):
            S["Accent"].box((0.78, 0.78, 0.3), (x, y, 3.6 + k * 1.3), rot=[('Z', math.degrees(a))])
    # --- warhead markings: glowing bands + nose sensor
    for z in (15.2, 16.1):
        S["Glow"].cyl(1.42 if z > 15.6 else 1.72, 1.42 if z > 15.6 else 1.72, 0.22, (0, 0, z), axis='Z', segs=40)
    S["Glow"].sphere(0.42, (0, 0, 19.1), segs=20, rings=12)
    S["Accent"].cyl(1.9, 1.55, 0.5, (0, 0, 13.0), axis='Z', segs=44)
    # --- grid fins near the nose
    for k in range(4):
        a = k * math.tau / 4 + math.pi / 4
        cx, cy = math.cos(a), math.sin(a)
        S["Dark"].box((0.35, 2.4, 2.0), (cx * 3.0, cy * 3.0, 10.4), rot=[('Z', math.degrees(a))], bevel=0.08)
        for g in range(3):
            S["Dark"].box((0.5, 2.3, 0.14), (cx * 3.0, cy * 3.0, 9.6 + g * 0.8), rot=[('Z', math.degrees(a))])
        for g in range(3):
            S["Dark"].box((0.5, 0.14, 1.9), (cx * (2.3 + g * 0.7), cy * (2.3 + g * 0.7), 10.4), rot=[('Z', math.degrees(a))])
        S["Accent"].box((0.42, 0.42, 2.2), (cx * 4.1, cy * 4.1, 10.4), rot=[('Z', math.degrees(a))], bevel=0.08)
    # --- big tail fins
    for k in range(4):
        a = k * math.tau / 4
        cx, cy = math.cos(a), math.sin(a)
        rings = []
        for m in range(5):
            t = m / 4
            rad = 2.3 + 3.0 * t
            hz = 4.4 - 2.0 * t
            th = 0.42 * (1 - 0.6 * t)
            tx, ty = -cy, cx
            px, py = cx * rad, cy * rad
            rings.append([(px + tx * th, py + ty * th, 0.5),
                          (px + tx * th, py + ty * th, 0.5 + hz),
                          (px - tx * th, py - ty * th, 0.5 + hz),
                          (px - tx * th, py - ty * th, 0.5)])
        loft(S["Body"], rings)
        S["Accent"].box((0.6, 0.6, 0.35), (cx * 5.0, cy * 5.0, 0.7), rot=[('Z', math.degrees(a))])
        S["Glow"].box((0.3, 0.3, 2.6), (cx * 5.18, cy * 5.18, 2.0), rot=[('Z', math.degrees(a))])
    # --- engine section: four gimballed bells in a shrouded skirt
    S["Dark"].cyl(2.5, 2.35, 0.9, (0, 0, -0.1), axis='Z', segs=44)
    for k in range(4):
        a = k * math.tau / 4 + math.pi / 4
        x, y = math.cos(a) * 1.12, math.sin(a) * 1.12
        lathe_z(S["Dark"], [(0.0, 0.1), (0.5, 0.1), (0.62, -0.5), (0.86, -1.4), (1.02, -2.3), (0.96, -2.4), (0.76, -1.5), (0.5, -0.6), (0.38, -0.1), (0.0, -0.1)], segs=24, loc=(x, y, -0.2))
        S["Glow"].cyl(0.78, 0.6, 0.35, (x, y, -2.05), axis='Z', segs=22)
        S["Accent"].cyl(0.56, 0.56, 0.22, (x, y, -0.5), axis='Z', segs=22)
        for m in range(4):
            b = m * math.tau / 4
            S["Dark"].box((0.14, 0.14, 1.4), (x + math.cos(b) * 0.8, y + math.sin(b) * 0.8, -1.1))
    # --- plumbing around the engine bay
    for k in range(8):
        a = k * math.tau / 8
        S["Dark"].cyl(0.17, 0.17, 2.4, (math.cos(a) * 2.1, math.sin(a) * 2.1, 1.4), axis='Z', segs=10)
    S["Accent"].cyl(2.62, 2.62, 0.35, (0, 0, 0.42), axis='Z', segs=44)

c = coll("NukeRocket")
S = {k: Piece() for k in ("Body", "Accent", "Dark", "Glow")}
nuke(S)
objs = [S[k].build(c, "Rocket_" + k, k, smooth=k in ("Body", "Glow")) for k in S]
finish(objs, 0.035, 2)
out["Rocket"] = None

# =====================================================================
#  AA TURRETS - 5 types x 10 tiers, high poly.
#  Parts: <Type>_T<n>_<Base|BaseTrim|BaseGlow|Head|HeadTrim|Gun|Glow|Coil1..3>
#  Z-up; the head's centre must sit near the origin of its own parts.
# =====================================================================
def mount(S, tier, legs=0, ring=True):
    """shared turret base: plinth, armour ring, cable drum, optional legs"""
    t = tier / 10
    S["Base"].cyl(2.5 + 0.5 * t, 2.9 + 0.5 * t, 0.55, (0, 0, 0.28), axis='Z', segs=36)
    S["BaseTrim"].cyl(3.05 + 0.5 * t, 3.05 + 0.5 * t, 0.2, (0, 0, 0.6), axis='Z', segs=36)
    S["Base"].cyl(1.9 + 0.35 * t, 2.1 + 0.35 * t, 2.2 + 0.7 * t, (0, 0, 1.75 + 0.35 * t), axis='Z', segs=32)
    if ring:
        torus(S["BaseTrim"], 2.0 + 0.35 * t, 0.2, (0, 0, 2.85 + 0.7 * t), axis='Z', segs=40, minor=10)
    # hydraulic rams and cable bundles
    for k in range(4 + (2 if tier > 5 else 0)):
        a = k * math.tau / (4 + (2 if tier > 5 else 0)) + 0.4
        x, y = math.cos(a) * (2.3 + 0.35 * t), math.sin(a) * (2.3 + 0.35 * t)
        S["Base"].cyl(0.26, 0.2, 2.0 + 0.5 * t, (x, y, 1.5 + 0.25 * t), axis='Z', segs=12)
        S["BaseTrim"].box((0.5, 0.5, 0.28), (x, y, 0.75), rot=[('Z', math.degrees(a))])
    for k in range(3):
        a = k * math.tau / 3 + 0.9
        S["BaseGlow"].box((0.42, 0.42, 0.9 + 0.3 * t), (math.cos(a) * (2.12 + 0.35 * t), math.sin(a) * (2.12 + 0.35 * t), 1.9))
    for k in range(legs):
        a = k * math.tau / legs + math.pi / legs
        cx, cy = math.cos(a), math.sin(a)
        S["Base"].cyl(0.4, 0.26, 4.2 + 0.6 * t, (cx * 2.4, cy * 2.4, 1.6), axis='Z', segs=14, rot_extra=None)
        S["Base"].box((1.3, 1.3, 0.35), (cx * 3.5, cy * 3.5, 0.2), rot=[('Z', math.degrees(a))], bevel=0.1)
        S["BaseTrim"].box((0.9, 0.5, 0.4), (cx * 3.0, cy * 3.0, 1.1), rot=[('Z', math.degrees(a))])
    # tier plating stack: taller mounts at higher tiers
    for k in range(min(tier, 6)):
        S["Base"].box((4.4 - k * 0.3, 4.4 - k * 0.3, 0.3), (0, 0, 0.9 + k * 0.32), bevel=0.12)

def head_shell(S, w, l, h, z=0.0, glow_face=True):
    S["Head"].box((w, l, h), (0, 0, z), bevel=0.3)
    S["HeadTrim"].box((w + 0.25, 0.4, h * 0.5), (0, l / 2 - 0.3, z + h * 0.1))
    S["HeadTrim"].box((w * 0.5, 0.5, 0.35), (0, -l / 2 + 0.4, z + h / 2))
    if glow_face:
        S["Glow"].box((w * 0.62, 0.3, h * 0.3), (0, -l / 2 + 0.1, z + h * 0.15))

def barrel(S, x, z, length, r, rings=3, muzzle=True):
    S["Gun"].cyl(r, r * 0.88, length, (x, length / 2, z), axis='Y', segs=16)
    for k in range(rings):
        S["Gun"].cyl(r * 1.3, r * 1.3, 0.3, (x, 0.9 + k * (length - 1.6) / max(rings, 1), z), axis='Y', segs=16)
    if muzzle:
        S["Gun"].cyl(r * 1.35, r * 1.1, 0.8, (x, length - 0.3, z), axis='Y', segs=16)
        S["Glow"].cyl(r * 0.55, r * 0.45, 0.25, (x, length + 0.2, z), axis='Y', segs=14)

def TURRET(name, tier, S):
    t = tier / 10
    if name == "Bulwark":            # armoured dome, twin cannons
        mount(S, tier)
        head_shell(S, 3.4 + 0.5 * t, 3.0 + 0.4 * t, 1.9 + 0.3 * t)
        S["Head"].sphere(1.9 + 0.3 * t, (0, -0.3, 0.6), scale=(1.0, 1.05, 0.72), segs=28, rings=14)
        S["HeadTrim"].box((3.7 + 0.5 * t, 0.45, 0.4), (0, 0.6, 1.25))
        for sx in (-1, 1):
            barrel(S, sx * 0.85, 0.15, 5.0 + 1.8 * t, 0.26 + 0.04 * t, 3)
        S["Glow"].box((2.0, 0.35, 0.3), (0, -1.5, 0.95))
        for k in range(min(tier, 5)):
            S["HeadTrim"].box((3.5 - k * 0.2, 0.3, 0.3), (0, -0.4 + k * 0.35, 1.2 + k * 0.12))
    elif name == "Ripper":           # tripod with a long fast gun
        mount(S, tier, legs=3)
        head_shell(S, 2.6 + 0.4 * t, 3.6 + 0.5 * t, 1.7 + 0.25 * t)
        barrel(S, 0, 0.2, 7.0 + 2.5 * t, 0.3 + 0.05 * t, 4)
        S["Gun"].box((1.2, 2.2, 1.2), (0, 1.0, 0.2), bevel=0.2)   # receiver
        S["Head"].box((1.0, 1.6, 1.0), (0, -2.0, 0.3), bevel=0.25)  # ammo box
        for sx in (-1, 1):
            S["Head"].cyl(0.7, 0.6, 1.4, (sx * 1.7, -0.8, 0.3), axis='X', segs=18)
            S["Glow"].cyl(0.45, 0.4, 0.3, (sx * 2.45, -0.8, 0.3), axis='X', segs=14)
        S["Coil1"].box((0.3, 3.0, 0.3), (0, 1.4, 1.1))
    elif name == "Hailstorm":        # boxy missile pod
        mount(S, tier)
        head_shell(S, 4.2 + 0.6 * t, 3.0 + 0.4 * t, 2.6 + 0.4 * t, glow_face=False)
        rows, cols = 3, 4 + (1 if tier > 4 else 0) + (1 if tier > 8 else 0)
        for r in range(rows):
            for cc in range(cols):
                x = (cc - (cols - 1) / 2) * 0.82
                z = (r - 1) * 0.82
                S["Gun"].cyl(0.34, 0.34, 2.8, (x, 0.2, z), axis='Y', segs=12)
                S["Glow"].cyl(0.24, 0.2, 0.3, (x, 1.5, z), axis='Y', segs=10)
        S["HeadTrim"].box((4.5 + 0.6 * t, 0.4, 0.4), (0, -0.2, 1.45 + 0.2 * t))
        for sx in (-1, 1):
            S["Head"].box((0.5, 2.8, 2.4), (sx * (2.3 + 0.3 * t), 0, 0), bevel=0.2)
            S["Glow"].box((0.25, 1.8, 0.3), (sx * (2.6 + 0.3 * t), 0, 0.8))
        S["Head"].sphere(0.9, (0, -1.8, 1.6), scale=(1, 1.15, 0.8), segs=22, rings=11)
        S["HeadTrim"].cyl(0.68, 0.68, 0.35, (0, -1.8, 1.0), axis='Z', segs=18)
    elif name == "Warden":           # four-legged walker gatling
        mount(S, tier, legs=4)
        head_shell(S, 3.0 + 0.4 * t, 3.4 + 0.5 * t, 2.0 + 0.3 * t)
        n = 6 + (2 if tier > 5 else 0)
        for k in range(n):           # gatling cluster
            a = k * math.tau / n
            barrel(S, math.cos(a) * 0.62, 0.2 + math.sin(a) * 0.62, 5.4 + 1.8 * t, 0.17, 0, muzzle=False)
        S["Gun"].cyl(1.0, 1.0, 1.2, (0, 1.3, 0.2), axis='Y', segs=22)
        S["Gun"].cyl(1.05, 0.9, 0.6, (0, 6.6 + 1.8 * t, 0.2), axis='Y', segs=22)
        S["Glow"].cyl(0.75, 0.6, 0.3, (0, 7.1 + 1.8 * t, 0.2), axis='Y', segs=20)
        for sx in (-1, 1):           # burning vent stacks
            S["Head"].cyl(0.55, 0.45, 2.4, (sx * 1.7, -1.2, 0.9), axis='Z', segs=16)
            S["Glow"].cyl(0.42, 0.35, 0.3, (sx * 1.7, -1.2, 2.2), axis='Z', segs=14)
        S["Coil1"].box((2.4, 0.3, 0.3), (0, -0.6, 1.3))
    elif name == "Flak":             # huge multi-barrel battery
        mount(S, tier)
        head_shell(S, 4.6 + 0.6 * t, 3.4 + 0.5 * t, 2.2 + 0.35 * t)
        for sx in (-1, 1):
            for k in range(2 + (1 if tier > 6 else 0)):
                barrel(S, sx * (0.9 + k * 0.85), 0.3 + (k % 2) * 0.7, 6.2 + 2.2 * t, 0.25 + 0.04 * t, 4)
            S["Head"].box((1.0, 2.0, 2.0), (sx * (2.4 + 0.3 * t), -0.6, 0.2), bevel=0.25)
            S["Glow"].box((0.3, 1.4, 1.2), (sx * (2.95 + 0.3 * t), -0.6, 0.2))
        S["HeadTrim"].box((4.9 + 0.6 * t, 0.45, 0.45), (0, 0.5, 1.3 + 0.2 * t))
        S["Head"].sphere(1.0, (0, -2.0, 1.5), scale=(1, 1.15, 0.8), segs=22, rings=11)
        S["HeadTrim"].cyl(0.75, 0.75, 0.35, (0, -2.0, 0.9), axis='Z', segs=18)
        S["Coil1"].box((3.0, 0.3, 0.3), (0, -1.2, 1.5))
    for k in range(2, 4):            # tier glow pips so upgrades read at a glance
        if tier >= k * 3:
            S["Coil%d" % k].box((0.4, 0.4, 0.4), ((k - 2.5) * 1.6, -1.9, 1.7))

TYPES = ("Bulwark", "Ripper", "Hailstorm", "Warden", "Flak")
KEYS = ("Base", "BaseTrim", "BaseGlow", "Head", "HeadTrim", "Gun", "Glow", "Coil1", "Coil2", "Coil3")
cturrets = coll("TurretsNew")
total = 0
for name in TYPES:
    for tier in range(1, 11):
        S = {k: Piece() for k in KEYS}
        TURRET(name, tier, S)
        prefix = "%s_T%d_" % (name, tier)
        objs = []
        for k in KEYS:
            if len(S[k].bm.verts) == 0:
                continue
            o = S[k].build(cturrets, prefix + k, k, smooth=k in ("Head", "Glow", "Base"))
            o.location.x = (tier - 1) * 26
            o.location.y = TYPES.index(name) * 26
            o["layout_offset"] = [(tier - 1) * 26, TYPES.index(name) * 26, 0]
            objs.append(o)
        finish(objs, 0.03, 2)
        total += 1
out["turret_sets"] = total

# =====================================================================
#  ANTI-PERSONNEL SENTRY (the Barracks turret) - tripod, armoured head,
#  twin autocannons, ammo drum, sensor eye.
#  Parts: TroopTurret_Base_<Body|Trim|Dark>, TroopTurret_Head_<Body|Trim|Dark|Glow>
# =====================================================================
cap = coll("TroopTurretNew")
B = {k: Piece() for k in ("Body", "Trim", "Dark")}
H = {k: Piece() for k in ("Body", "Trim", "Dark", "Glow")}

# --- base: a braced tripod on a bolted deck plate with a cable drum
B["Dark"].cyl(2.3, 2.6, 0.4, (0, 0, 0.2), axis='Z', segs=32)
B["Trim"].cyl(2.75, 2.75, 0.16, (0, 0, 0.45), axis='Z', segs=32)
for k in range(8):
    a = k * math.tau / 8
    B["Trim"].cyl(0.16, 0.16, 0.22, (math.cos(a) * 2.3, math.sin(a) * 2.3, 0.5), axis='Z', segs=8)
for k in range(3):
    a = k * math.tau / 3 + math.pi / 3
    cx, cy = math.cos(a), math.sin(a)
    # splayed leg + foot pad + hydraulic brace
    rings = []
    for m in range(4):
        tt = m / 3
        rad = 0.55 + 2.2 * tt
        zz = 2.55 - 2.25 * tt
        half = 0.42 - 0.12 * tt
        tx, ty = -cy, cx
        rings.append([(cx * rad + tx * half, cy * rad + ty * half, zz + half),
                      (cx * rad + tx * half, cy * rad + ty * half, zz - half),
                      (cx * rad - tx * half, cy * rad - ty * half, zz - half),
                      (cx * rad - tx * half, cy * rad - ty * half, zz + half)])
    loft(B["Body"], rings)
    B["Dark"].cyl(0.75, 0.9, 0.3, (cx * 2.75, cy * 2.75, 0.25), axis='Z', segs=16)
    B["Trim"].cyl(0.18, 0.18, 1.9, (cx * 1.5, cy * 1.5, 1.5), axis='Z', segs=10, rot_extra=None)
# column + traverse ring
B["Body"].cyl(0.85, 0.95, 2.6, (0, 0, 1.6), axis='Z', segs=24)
B["Dark"].cyl(1.15, 1.15, 0.5, (0, 0, 2.95), axis='Z', segs=28)
torus(B["Trim"], 1.1, 0.14, (0, 0, 3.15), axis='Z', segs=34, minor=9)
B["Dark"].cyl(0.62, 0.62, 0.9, (0, 1.05, 1.5), axis='Z', segs=18)        # ammo feed
for k in range(5):
    B["Trim"].box((0.42, 0.42, 0.14), (0, 1.05, 0.9 + k * 0.3))

# --- head: armoured mantlet, twin cannons, drum, optics
H["Body"].box((2.1, 2.0, 1.3), (0, 0, 0), bevel=0.25)
H["Body"].sphere(1.05, (0, -0.35, 0.18), scale=(1.0, 1.0, 0.72), segs=24, rings=12)
H["Trim"].box((2.3, 0.35, 0.9), (0, 0.78, 0.05))                         # mantlet face
H["Trim"].box((1.1, 0.35, 0.3), (0, -1.0, 0.62))
H["Dark"].box((1.0, 1.1, 0.95), (0, -0.95, -0.1), bevel=0.18)            # rear housing
for sx in (-1, 1):
    H["Dark"].cyl(0.17, 0.15, 3.4, (sx * 0.46, 2.3, -0.05), axis='Y', segs=14)
    for k in range(3):
        H["Dark"].cyl(0.24, 0.24, 0.22, (sx * 0.46, 1.1 + k * 1.1, -0.05), axis='Y', segs=14)
    H["Dark"].cyl(0.26, 0.21, 0.5, (sx * 0.46, 3.85, -0.05), axis='Y', segs=14)
    H["Glow"].cyl(0.11, 0.09, 0.2, (sx * 0.46, 4.16, -0.05), axis='Y', segs=12)
    H["Dark"].cyl(0.5, 0.5, 0.75, (sx * 1.3, -0.3, 0.05), axis='X', segs=18)   # ammo drums
    H["Trim"].cyl(0.54, 0.54, 0.14, (sx * 1.68, -0.3, 0.05), axis='X', segs=18)
    H["Glow"].box((0.14, 0.9, 0.22), (sx * 1.1, 0.5, 0.52))
H["Glow"].sphere(0.3, (0, 0.72, 0.62), scale=(1.5, 0.7, 0.8), segs=20, rings=10)   # sensor eye
H["Trim"].box((0.9, 0.3, 0.26), (0, 0.6, 0.78))
H["Dark"].box((0.22, 0.22, 0.9), (0, -0.9, 0.85))                        # aerial
H["Glow"].sphere(0.14, (0, -0.9, 1.34), segs=12, rings=8)

bobjs = [B[k].build(cap, "TroopTurret_Base_" + k, {"Body": "Base", "Trim": "BaseTrim", "Dark": "Gun"}[k], smooth=k == "Body") for k in B]
hobjs = [H[k].build(cap, "TroopTurret_Head_" + k, {"Body": "Head", "Trim": "HeadTrim", "Dark": "Gun", "Glow": "Glow"}[k], smooth=k in ("Body", "Glow")) for k in H]
for o in hobjs:
    o.location.x = 14
    o["layout_offset"] = [14, 0, 0]
finish(bobjs + hobjs, 0.025, 2)

def export(c, path):
    bpy.ops.object.select_all(action='DESELECT')
    saved = {}
    for o in c.objects:
        o.select_set(True)
        if o.get("layout_offset"):
            saved[o.name] = o.location.copy(); o.location = Vector((0, 0, 0))
    bpy.context.view_layer.objects.active = c.objects[0]
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, axis_forward='-Z', axis_up='Y',
                             apply_scale_options='FBX_SCALE_UNITS', bake_space_transform=True,
                             use_mesh_modifiers=True, mesh_smooth_type='FACE')
    for o in c.objects:
        if o.name in saved: o.location = saved[o.name]

dg = bpy.context.evaluated_depsgraph_get()
export(c, "/tmp/gen2/NukeRocket.fbx")
export(cturrets, "/tmp/gen2/TurretsNew.fbx")
export(cap, "/tmp/gen2/TroopTurretNew.fbx")
out["TroopTurret"] = sum(len(o.evaluated_get(dg).data.polygons) for o in cap.objects)
out["Rocket"] = sum(len(o.evaluated_get(dg).data.polygons) for o in c.objects)
out["turret_tris_total"] = sum(len(o.evaluated_get(dg).data.polygons) for o in cturrets.objects)
out["turret_each"] = round(out["turret_tris_total"] / max(total, 1))
bpy.ops.wm.save_as_mainfile(filepath="/tmp/gen2/Ordnance.blend")
print(json.dumps(out))
