import bpy, bmesh, math, json, sys
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open("/tmp/nuke_lib.py").read())
MATS.update({
    "Main": ((0.4, 0.45, 0.3), 0.6, 0.4), "Visor": ((1.0, 0.6, 0.1), 0.0, 0.2),
    "Leaf": ((0.2, 0.5, 0.15), 0.0, 0.8), "Wood": ((0.4, 0.25, 0.12), 0.0, 0.8),
    "Water": ((0.2, 0.5, 0.9), 0.0, 0.1), "Flower": ((0.9, 0.3, 0.45), 0.0, 0.6),
    "Stone": ((0.55, 0.55, 0.5), 0.0, 0.9), "Gold": ((0.9, 0.7, 0.25), 1.0, 0.3),
})
def finish(c, bevel=0.02):
    for o in c.objects:
        if not o.modifiers.get("HiBevel"):
            m = o.modifiers.new("HiBevel", "BEVEL"); m.width = bevel; m.segments = 2
            m.limit_method = 'ANGLE'; m.angle_limit = 0.7
        if not o.modifiers.get("WN"):
            o.modifiers.new("WN", "WEIGHTED_NORMAL").keep_sharp = True
def pieces(*roles):
    return {r: Piece() for r in roles}
def build_all(c, prefix, P, smooth=()):
    out = []
    for role, p in P.items():
        ob = p.build(c, prefix + role, role.rstrip("0123456789") if role.rstrip("0123456789") in MATS else "Body", smooth=role in smooth)
        if ob: out.append(ob)
    return out
def half_ring(p, R, r, y, segs=24, minor=8, z0=0.0):
    """semicircular rib (arch) in the XZ plane... arch over the X axis at position y (along hut length)"""
    for i in range(segs):
        a0 = math.pi * i / segs; a1 = math.pi * (i + 1) / segs
        mid = (a0 + a1) / 2
        L = 2 * R * math.sin((a1 - a0) / 2) + 0.05
        p.box((r, L, r), (y, math.cos(mid) * R, z0 + math.sin(mid) * R), rot=[('X', math.degrees(mid))])

def arch_shell(p, R, length, x0, segs=40, thick=0.25):
    """half cylinder lying along X: semicircle in YZ, flat on the ground"""
    bm = p.bm
    rings = []
    for k, x in enumerate((x0 - length / 2, x0 + length / 2)):
        outer = [bm.verts.new((x, math.cos(math.pi * i / segs) * R, math.sin(math.pi * i / segs) * R)) for i in range(segs + 1)]
        inner = [bm.verts.new((x, math.cos(math.pi * i / segs) * (R - thick), math.sin(math.pi * i / segs) * (R - thick))) for i in range(segs + 1)]
        rings.append((outer, inner))
    (oa, ia), (ob, ib) = rings
    for i in range(segs):
        bm.faces.new((oa[i], oa[i + 1], ob[i + 1], ob[i]))
        bm.faces.new((ia[i], ib[i], ib[i + 1], ia[i + 1]))
        bm.faces.new((oa[i], ia[i], ia[i + 1], oa[i + 1]))
        bm.faces.new((ob[i], ob[i + 1], ib[i + 1], ib[i]))
    bm.faces.new((oa[0], ob[0], ib[0], ia[0]))
    bm.faces.new((oa[-1], ia[-1], ib[-1], ob[-1]))

def half_disc(p, R, x, segs=40, thick=0.3):
    """end wall: a flat semicircle at x"""
    bm = p.bm
    for side in (-thick / 2, thick / 2):
        pass
    front = [bm.verts.new((x - thick / 2, math.cos(math.pi * i / segs) * R, math.sin(math.pi * i / segs) * R)) for i in range(segs + 1)]
    back = [bm.verts.new((x + thick / 2, math.cos(math.pi * i / segs) * R, math.sin(math.pi * i / segs) * R)) for i in range(segs + 1)]
    bm.faces.new(front); bm.faces.new(list(reversed(back)))
    for i in range(segs):
        bm.faces.new((front[i], back[i], back[i + 1], front[i + 1]))
    bm.faces.new((front[-1], back[-1], back[0], front[0]))

# ---------------- Barracks: big low quonset hut (true semicircle) ----------------
cb = coll("Barracks2")
R, LEN = 7.0, 24.0
P = pieces("Body", "Trim", "Dark", "Glow")
arch_shell(P["Body"], R, LEN, 0)
for x in (-LEN / 2, LEN / 2):
    half_disc(P["Trim"], R - 0.15, x, thick=0.35)
# ribs
for k in range(7):
    x = -LEN / 2 + 0.6 + k * (LEN - 1.2) / 6
    bm_rib = Piece()
    P["Trim"].torus  # noqa
    segs = 28
    for i in range(segs):
        a0 = math.pi * i / segs; a1 = math.pi * (i + 1) / segs; mid = (a0 + a1) / 2
        Lr = 2 * (R + 0.12) * math.sin((a1 - a0) / 2) + 0.06
        P["Trim"].box((0.45, Lr, 0.3), (x, math.cos(mid) * (R + 0.12), math.sin(mid) * (R + 0.12)), rot=[('X', math.degrees(mid) + 90)])
# ground footing
P["Dark"].box((LEN + 1.2, 2 * R + 1.2, 0.3), (0, 0, 0.15))
# front door (+Y is front in Roblox... doors on the long side facing front)
P["Dark"].box((3.6, 0.6, 4.6), (0, R - 0.9, 2.3))
P["Trim"].box((4.4, 0.7, 0.4), (0, R - 0.6, 4.8))
P["Glow"].box((2.4, 0.15, 0.35), (0, R - 0.25, 5.3))
# end-wall doors
for sx in (-1, 1):
    P["Dark"].box((0.3, 3.4, 4.2), (sx * (LEN / 2 + 0.2), 0, 2.1))
    P["Glow"].box((0.15, 2.2, 0.3), (sx * (LEN / 2 + 0.38), 0, 4.6))
# windows along the front
for x in (-8, -4.5, 4.5, 8):
    P["Glow"].box((1.6, 0.2, 0.9), (x, math.cos(math.asin(3.2 / R)) * R + 0.05, 3.2), rot=[('X', -math.degrees(math.asin(3.2 / R)) + 0)])
# vents on top
for x in (-7, 0, 7):
    P["Dark"].cyl(0.45, 0.45, 1.6, (x, 0, R + 0.5), segs=12)
    P["Trim"].cyl(0.75, 0.75, 0.2, (x, 0, R + 1.35), segs=12)
# sandbags along the front
for x in range(-10, 11, 2):
    if abs(x) < 3: continue
    P["Trim"].sphere(0.6, (x, R + 1.8, 0.45), scale=(1.6, 0.9, 0.7), segs=10, rings=6)
    if abs(x) % 4 == 0:
        P["Trim"].sphere(0.6, (x + 1, R + 1.8, 1.15), scale=(1.6, 0.9, 0.7), segs=10, rings=6)
# flag pole + flag
P["Dark"].cyl(0.15, 0.15, 13, (LEN / 2 - 1, R + 2.5, 6.5), segs=10)
P["Glow"].box((0.1, 3.4, 2.0), (LEN / 2 - 1, R + 4.3, 12.0))
barracks = build_all(cb, "Building_Barracks_", P, smooth=("Body",))
finish(cb)

# ---------------- Decorations ----------------
cd = coll("Decor")
D = {}
def deco(id_, *roles):
    D[id_] = pieces(*roles); return D[id_]
p = deco("Bush", "Leaf", "Flower")
for (x, y, z, r) in [(0, 0, 1.1, 1.2), (0.8, 0.3, 0.9, 0.9), (-0.8, -0.2, 0.9, 0.95), (0.2, -0.8, 0.8, 0.8), (-0.3, 0.8, 1.0, 0.85)]:
    p["Leaf"].sphere(r, (x, y, z), segs=12, rings=8)
for a in range(6):
    p["Flower"].sphere(0.14, (math.cos(a) * 1.1, math.sin(a) * 1.1, 1.3 + 0.2 * math.sin(a * 3)), segs=6, rings=4)
p = deco("PineTree", "Wood", "Leaf")
p["Wood"].cyl(0.45, 0.3, 3, (0, 0, 1.5), segs=10)
for i, (r, z) in enumerate([(3.0, 2.4), (2.4, 4.4), (1.8, 6.3), (1.2, 8.0)]):
    p["Leaf"].lathe([(0.0, z), (r, z + 0.3), (r * 0.85, z + 0.6), (0.0, z + 2.6)], segs=14)
p = deco("PalmTree", "Wood", "Leaf")
for i in range(10):
    t = i / 9
    p["Wood"].cyl(0.45 - 0.12 * t, 0.42 - 0.12 * t, 1.25, (1.2 * t * t, 0, 0.6 + i * 1.2), segs=10, rot_extra=[('Y', 8 * t)])
for a in range(7):
    ang = 2 * math.pi * a / 7
    for s in range(5):
        d = 0.6 + s * 0.8
        p["Leaf"].box((0.9 - s * 0.12, 1.0, 0.1), (1.2 + math.cos(ang) * d, math.sin(ang) * d, 12.4 + 0.3 - 0.12 * s * s), rot=[('Z', math.degrees(ang) + 90), ('X', 0)])
for k in range(3):
    p["Wood"].sphere(0.32, (1.2 + math.cos(k * 2.1) * 0.4, math.sin(k * 2.1) * 0.4, 11.9), segs=8, rings=6)
p = deco("FlowerBed", "Stone", "Leaf", "Flower")
p["Stone"].box((5, 3, 0.6), (0, 0, 0.3), bevel=0.08)
p["Leaf"].box((4.4, 2.4, 0.3), (0, 0, 0.65))
for i in range(-2, 3):
    for j in (-0.6, 0, 0.6):
        p["Leaf"].cyl(0.05, 0.05, 0.6, (i * 0.85, j, 1.0), segs=5)
        p["Flower"].sphere(0.22, (i * 0.85, j, 1.35), segs=8, rings=5)
p = deco("Bench", "Wood", "Dark")
for k in range(3):
    p["Wood"].box((5, 0.35, 0.12), (0, -0.4 + k * 0.4, 1.2), bevel=0.03)
for k in range(2):
    p["Wood"].box((5, 0.12, 0.3), (0, 0.65, 1.7 + k * 0.45), bevel=0.03)
for x in (-2.1, 2.1):
    p["Dark"].box((0.2, 1.4, 1.2), (x, 0, 0.6))
    p["Dark"].box((0.2, 0.15, 1.2), (x, 0.7, 1.8))
p = deco("StreetLamp", "Dark", "Glow")
p["Dark"].cyl(0.6, 0.5, 0.6, (0, 0, 0.3), segs=12)
p["Dark"].cyl(0.18, 0.15, 9, (0, 0, 5), segs=10)
p["Dark"].box((0.2, 2.2, 0.2), (0, 1.0, 9.4))
p["Dark"].cyl(0.55, 0.3, 0.5, (0, 2.0, 9.2), segs=12)
p["Glow"].sphere(0.32, (0, 2.0, 8.85), segs=10, rings=6)
p = deco("Flag", "Dark", "Trim", "Glow")
p["Dark"].cyl(0.8, 0.8, 0.5, (0, 0, 0.25), segs=12)
p["Trim"].cyl(0.15, 0.12, 12, (0, 0, 6.2), segs=10)
p["Trim"].sphere(0.3, (0, 0, 12.3), segs=8, rings=6)
for k in range(8):
    p["Glow"].box((0.08, 0.6, 2.4), (0, 0.45 + k * 0.6, 10.6 + 0.12 * math.sin(k)), rot=[('Z', 4 * math.sin(k * 0.9))])
p = deco("Fountain", "Stone", "Water", "Body")
p["Stone"].lathe([(5, 0), (5, 1.0), (4.4, 1.0), (4.4, 0.3), (0, 0.3)], segs=32)
p["Water"].cyl(4.4, 4.4, 0.4, (0, 0, 0.6), segs=32)
p["Stone"].cyl(0.7, 0.9, 3, (0, 0, 1.8), segs=14)
p["Stone"].lathe([(2.2, 3.2), (2.2, 3.6), (1.9, 3.6), (1.9, 3.35), (0, 3.35)], segs=24)
p["Water"].cyl(1.9, 1.9, 0.2, (0, 0, 3.45), segs=24)
p["Body"].cyl(0.3, 0.2, 1.4, (0, 0, 4.2), segs=10)
p["Water"].sphere(0.5, (0, 0, 5.0), scale=(1, 1, 1.4), segs=10, rings=6)
p = deco("Statue", "Stone", "Body", "Gold")
p["Stone"].box((4, 4, 1.4), (0, 0, 0.7), bevel=0.1)
p["Gold"].box((4.2, 0.15, 0.5), (0, 2.05, 1.0))
s = 1.1
p["Body"].box((0.6 * s, 0.6 * s, 2.2 * s), (-0.4 * s, 0, 1.4 + 1.1 * s))
p["Body"].box((0.6 * s, 0.6 * s, 2.2 * s), (0.4 * s, 0, 1.4 + 1.1 * s))
p["Body"].box((1.8 * s, 0.9 * s, 2.0 * s), (0, 0, 1.4 + 3.2 * s), bevel=0.08)
p["Body"].sphere(0.55 * s, (0, 0, 1.4 + 4.75 * s), segs=12, rings=8)
p["Body"].sphere(0.62 * s, (0, 0, 1.4 + 4.95 * s), scale=(1, 1, 0.6), segs=12, rings=6)
p["Body"].box((0.5 * s, 0.5 * s, 1.8 * s), (-1.15 * s, 0.2, 1.4 + 3.6 * s), rot=[('X', -40)])
p["Body"].box((0.5 * s, 0.5 * s, 1.8 * s), (1.15 * s, 0.2, 1.4 + 3.6 * s), rot=[('X', -40)])
p["Body"].box((0.3 * s, 2.6 * s, 0.4 * s), (0.6 * s, 1.0 * s, 1.4 + 3.9 * s))
p = deco("NeonSign", "Dark", "Glow", "Trim")
for x in (-2.6, 2.6):
    p["Dark"].cyl(0.15, 0.15, 7, (x, 0, 3.5), segs=8)
p["Dark"].box((6, 0.4, 3), (0, 0, 5.5), bevel=0.05)
p["Trim"].box((6.3, 0.3, 0.2), (0, 0, 7.1)); p["Trim"].box((6.3, 0.3, 0.2), (0, 0, 3.9))
# radiation symbol in neon
p["Glow"].cyl(0.28, 0.28, 0.12, (0, 0.24, 5.5), axis='Y', segs=12)
for k in range(3):
    a = math.radians(90 + 120 * k)
    for t in range(4):
        aa = a + math.radians(-25 + t * 16)
        p["Glow"].box((0.42, 0.1, 0.35), (math.cos(aa) * 0.85, 0.24, 5.5 + math.sin(aa) * 0.85), rot=[('Y', -math.degrees(aa))])
p = deco("Dish", "Body", "Dark", "Glow")
p["Dark"].cyl(1.6, 1.8, 0.6, (0, 0, 0.3), segs=16)
p["Dark"].cyl(0.4, 0.4, 4, (0, 0, 2.6), segs=12)
p["Dark"].box((1.2, 1.2, 0.8), (0, 0, 4.6), bevel=0.1)
dish = Piece()
p["Body"].lathe([(0, 0), (1.2, 0.08), (2.4, 0.35), (3.4, 0.85), (3.6, 1.0), (3.5, 1.05), (0, 0.15)], segs=28)
# tilt dish: rotate the Body verts
bmesh.ops.rotate(p["Body"].bm, cent=Vector(), matrix=Matrix.Rotation(math.radians(-35), 3, 'X'), verts=p["Body"].bm.verts[:])
bmesh.ops.translate(p["Body"].bm, vec=Vector((0, 0.3, 5.2)), verts=p["Body"].bm.verts[:])
p["Dark"].cyl(0.08, 0.08, 2.6, (0, 0.9, 6.3), segs=6, rot_extra=[('X', -35)])
p["Glow"].sphere(0.25, (0, 1.6, 7.3), segs=8, rings=6)
p = deco("Crystal", "Stone", "Glow", "Dark")
p["Stone"].cyl(2.0, 2.4, 0.8, (0, 0, 0.4), segs=8)
p["Dark"].cyl(1.5, 1.7, 0.4, (0, 0, 1.0), segs=8)
for (x, y, h, r, tilt) in [(0, 0, 5.0, 0.8, 0), (0.9, 0.3, 3.0, 0.5, 18), (-0.8, 0.4, 3.4, 0.55, -15), (0.1, -0.9, 2.6, 0.45, 12)]:
    p["Glow"].lathe([(0, 0), (r, h * 0.15), (r, h * 0.75), (0, h)], segs=6, loc=(0, 0, 0))
    vs = p["Glow"].bm.verts[-(6 * 2 + 2):]
    bmesh.ops.rotate(p["Glow"].bm, cent=Vector(), matrix=Matrix.Rotation(math.radians(tilt), 3, 'X'), verts=vs)
    bmesh.ops.translate(p["Glow"].bm, vec=Vector((x, y, 1.1)), verts=vs)
decor_objs = []
for id_, P2 in D.items():
    decor_objs += build_all(cd, "Decor_" + id_ + "_", P2, smooth=("Leaf", "Water", "Body", "Flower"))
finish(cd, 0.015)

# ---------------- Armour (modelled on reference R15 parts, centred on the part) ----------------
# Head 1.2 cube; UpperTorso 2 x 1.6 x 1 (X, Z-up, Y depth); UpperArm 1 x 1.2 x 1
ca = coll("Armor")
def helmet(P, style):
    H = P["HelmetMain"]; T = P["HelmetTrim"]; V = P["HelmetVisor"]
    if style == "Trooper":
        H.sphere(0.8, (0, 0, 0.1), scale=(1, 1.05, 0.85), segs=18, rings=10)
        T.cyl(0.98, 0.98, 0.08, (0, 0.05, 0.08), segs=20)
        V.box((0.9, 0.08, 0.18), (0, 0.78, 0.38))
    elif style == "Vanguard":
        H.sphere(0.82, (0, -0.02, 0.05), scale=(0.95, 1.05, 1.05), segs=20, rings=12)
        V.sphere(0.66, (0, 0.36, 0.02), scale=(0.95, 0.75, 0.55), segs=18, rings=10)
        T.box((0.18, 1.3, 0.18), (0, -0.05, 0.88), bevel=0.04)
        for sx in (-1, 1):
            T.box((0.12, 0.5, 0.5), (sx * 0.8, -0.05, -0.05), bevel=0.04)
    elif style == "Specter":
        H.sphere(0.8, (0, -0.05, 0.02), scale=(0.85, 1.15, 1.0), segs=20, rings=12)
        V.box((0.95, 0.12, 0.12), (0, 0.9, 0.1), rot=[('X', 8)])
        for sx in (-1, 1):
            T.box((0.06, 1.0, 0.1), (sx * 0.4, 0.0, 0.66), rot=[('X', -10)])
            V.box((0.05, 0.5, 0.05), (sx * 0.62, -0.2, 0.2))
    elif style == "Juggernaut":
        H.box((1.45, 1.45, 1.45), (0, 0, 0.05), bevel=0.12)
        V.box((1.0, 0.1, 0.22), (0, 0.76, 0.12))
        T.box((1.55, 0.25, 0.35), (0, 0.66, -0.45), bevel=0.05)
        for sx in (-1, 1):
            T.cyl(0.12, 0.02, 0.6, (sx * 0.6, 0, 0.95), segs=8)
    elif style == "Titan":
        H.sphere(0.82, (0, 0, 0.05), scale=(1, 1.08, 1.05), segs=20, rings=12)
        V.sphere(0.66, (0, 0.38, 0.0), scale=(0.92, 0.72, 0.5), segs=18, rings=10)
        for k in range(5):
            a = math.radians(-50 + 25 * k)
            T.box((0.1, 0.25, 0.55 - abs(k - 2) * 0.1), (math.sin(a) * 0.55, -0.05, 0.85 + math.cos(a) * 0.05), rot=[('Y', math.degrees(a))])
        T.torus(0.74, 0.05, (0, 0, 0.0), segs=24, minor=6) if False else T.cyl(0.86, 0.86, 0.1, (0, 0, 0.18), segs=24)
def chest(P, style):
    M = P["ChestMain"]; T = P["ChestTrim"]; V = P["ChestVisor"]
    w = {"Trooper": 1.0, "Vanguard": 1.08, "Specter": 0.98, "Juggernaut": 1.2, "Titan": 1.12}[style]
    M.box((2.1 * w, 0.32, 1.5), (0, 0.6, 0.05), bevel=0.1)
    M.box((2.1 * w, 0.3, 1.4), (0, -0.6, 0.05), bevel=0.1)
    M.box((0.3, 1.25, 1.45), (-1.04 * w, 0, 0.05), bevel=0.08)
    M.box((0.3, 1.25, 1.45), (1.04 * w, 0, 0.05), bevel=0.08)
    T.box((1.0 * w, 0.2, 0.35), (0, 0.6, 0.85), bevel=0.05)  # collar
    if style == "Trooper":
        for k in range(3):
            T.box((0.45, 0.14, 0.4), (-0.6 + k * 0.6, 0.8, -0.35), bevel=0.04)
    elif style == "Vanguard":
        T.box((1.6, 0.14, 0.5), (0, 0.8, 0.25), bevel=0.06)
        V.box((0.4, 0.06, 0.12), (0, 0.88, 0.3))
    elif style == "Specter":
        for sx in (-1, 1):
            V.box((0.06, 0.06, 1.2), (sx * 0.35, 0.78, 0.0))
        T.box((1.4, 0.12, 0.25), (0, 0.78, -0.55))
    elif style == "Juggernaut":
        for k in range(3):
            T.box((2.0 - k * 0.3, 0.16, 0.36), (0, 0.84 + k * 0.03, 0.4 - k * 0.42), bevel=0.05)
        V.cyl(0.18, 0.18, 0.06, (0, 0.95, 0.5), axis='Y', segs=12)
    elif style == "Titan":
        T.box((0.2, 0.14, 1.3), (0, 0.82, 0.0), bevel=0.04)
        for sx in (-1, 1):
            T.box((0.7, 0.12, 0.2), (sx * 0.45, 0.82, 0.45), rot=[('Y', sx * 25)], bevel=0.03)
        V.sphere(0.16, (0, 0.92, 0.25), segs=12, rings=8)
def shoulder(P, side, style):
    key = "Shoulder" + side
    M = P[key + "Main"]; T = P[key + "Trim"]; V = P[key + "Visor"]
    sx = -1 if side == "L" else 1
    big = {"Trooper": 0.8, "Vanguard": 1.0, "Specter": 0.85, "Juggernaut": 1.3, "Titan": 1.15}[style]
    # pauldron dome over the top of the upper arm
    M.sphere(0.62 * big, (0.05 * sx, 0, 0.35), scale=(1.0, 1.05, 0.7), segs=16, rings=8)
    if style in ("Vanguard", "Titan", "Juggernaut"):
        M.sphere(0.6 * big, (0.12 * sx, 0, 0.0), scale=(0.9, 1.0, 0.55), segs=16, rings=8)
    T.cyl(0.66 * big, 0.66 * big, 0.07, (0.05 * sx, 0, 0.18), segs=18)
    if style == "Juggernaut":
        for k in range(2):
            T.cyl(0.12, 0.01, 0.55, (0.15 * sx, -0.25 + k * 0.5, 0.85), segs=8)
    if style == "Titan":
        T.box((0.1, 0.9, 0.35), (0.45 * sx, 0, 0.55), rot=[('Y', sx * 30)])
    if style in ("Specter", "Vanguard", "Titan"):
        V.box((0.05, 0.5, 0.06), (0.62 * big * sx, 0, 0.25))
armor_offsets = {}
for style in ["Trooper", "Vanguard", "Specter", "Juggernaut", "Titan"]:
    P = {}
    for piece in ("Helmet", "Chest", "ShoulderL", "ShoulderR"):
        for role in ("Main", "Trim", "Visor"):
            P[piece + role] = Piece()
    helmet(P, style); chest(P, style); shoulder(P, "L", style); shoulder(P, "R", style)
    for key, pc in P.items():
        role = key[-4:] if key.endswith("Main") or key.endswith("Trim") else "Visor"
        rmat = "Main" if role == "Main" else ("Trim" if role == "Trim" else "Visor")
        name = "Armor_" + style + "_" + key
        ob = pc.build(ca, name, rmat, smooth=True)
        if ob:
            bpy.context.view_layer.update()
            vs = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
            mn = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
            mx = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
            c = (mn + mx) / 2
            armor_offsets[name] = (round(c.x, 4), round(c.z, 4), round(-c.y, 4))  # Roblox (X, Y, Z)
finish(ca, 0.012)
json.dump(armor_offsets, open("/tmp/gen/armor_offsets.json", "w"))

def export(c, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in c.objects: o.select_set(True)
    bpy.context.view_layer.objects.active = c.objects[0]
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_UNITS', bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type='FACE')
export(cb, "/tmp/gen/Barracks.fbx"); export(cd, "/tmp/gen/Decor.fbx"); export(ca, "/tmp/gen/Armor.fbx")
bpy.ops.wm.save_as_mainfile(filepath="/tmp/gen/NewModels.blend")
print("TRIS", tris(cb), tris(cd), tris(ca), len(cd.objects), len(ca.objects))
