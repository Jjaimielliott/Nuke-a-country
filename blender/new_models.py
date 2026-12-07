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

# ---------------- Armour: Minecraft-style blocky sets, modelled on reference R15 parts ----------------
# Head 1.2 cube; UpperTorso 2 x 1 x 1.6 (X, Y depth, Z up); arms/legs 1 x 1 x 1.2. +Y = front.
ca = coll("Armor")
REF = {"Helmet": (1.2, 1.2, 1.2), "Chest": (2.0, 1.0, 1.6), "ArmL": (1, 1, 1.2), "ArmR": (1, 1, 1.2),
       "LegL": (1, 1, 1.2), "LegR": (1, 1, 1.2), "BootL": (1, 1, 1.2), "BootR": (1, 1, 1.2)}
G = 0.14  # how far the armour stands off the body
def shell(p, size, loc=(0, 0, 0), open_front=None, bevel=0.03):
    """hollow-looking box shell made of plates around a part (no inside faces needed)"""
    sx, sy, sz = size; x0, y0, z0 = loc; t = 0.12
    p.box((sx, t, sz), (x0, y0 + sy / 2 - t / 2, z0), bevel=bevel) if open_front is None else None
    p.box((sx, t, sz), (x0, y0 - sy / 2 + t / 2, z0), bevel=bevel)
    p.box((t, sy, sz), (x0 - sx / 2 + t / 2, y0, z0), bevel=bevel)
    p.box((t, sy, sz), (x0 + sx / 2 - t / 2, y0, z0), bevel=bevel)
def armour_set(P, tier):
    k = ["Leather", "Chainmail", "Iron", "Gold", "Diamond", "Obsidian"].index(tier)
    # HELMET: box over the head, open face with a nose guard (higher tiers)
    hx, hy, hz = 1.2 + 2 * G, 1.2 + 2 * G, 1.2 + G
    H = P["HelmetMain"]; T = P["HelmetTrim"]; V = P["HelmetVisor"]
    H.box((hx, hy, 0.16), (0, 0, 0.6 + G - 0.08), bevel=0.03)              # top
    H.box((hx, 0.16, hz), (0, -hy / 2 + 0.08, G / 2), bevel=0.03)            # back
    for sx in (-1, 1):
        H.box((0.16, hy, hz * 0.8), (sx * (hx / 2 - 0.08), 0, G / 2 + hz * 0.1), bevel=0.03)   # sides
        H.box((0.32, 0.16, hz * 0.55), (sx * (hx / 2 - 0.16), hy / 2 - 0.08, G / 2 + hz * 0.22), bevel=0.03)  # cheeks
    H.box((hx, 0.16, 0.3), (0, hy / 2 - 0.08, 0.6 + G - 0.3), bevel=0.03)   # brow
    T.box((hx + 0.04, hy + 0.04, 0.08), (0, 0, 0.6 + G - 0.42))             # band
    if k >= 2:
        T.box((0.16, 0.12, 0.5), (0, hy / 2, 0.15))                       # nose guard
    if k >= 4:
        V.box((0.12, hy * 0.7, 0.18), (0, 0, 0.6 + G + 0.08))             # crest
    # CHESTPLATE
    cx, cy, cz = 2.0 + 2 * G, 1.0 + 2 * G, 1.6 + 0.04
    C = P["ChestMain"]; T = P["ChestTrim"]; V = P["ChestVisor"]
    shell(C, (cx, cy, cz))
    C.box((cx, cy, 0.14), (0, 0, cz / 2 - 0.07))                           # shoulders/top
    T.box((cx + 0.04, cy + 0.04, 0.16), (0, 0, -cz / 2 + 0.12))            # belt
    if k == 0:
        for sx in (-0.5, 0.5):
            T.box((0.1, 0.06, 1.2), (sx, cy / 2 + 0.02, 0.15))              # laces
    elif k == 1:
        for z in (-0.3, 0.0, 0.3, 0.6):
            T.box((cx + 0.02, cy + 0.02, 0.05), (0, 0, z))                  # chain rings
    else:
        T.box((0.7, 0.06, 0.6), (0, cy / 2 + 0.02, 0.3), bevel=0.02)       # chest plate
        if k >= 3:
            V.box((0.24, 0.06, 0.24), (0, cy / 2 + 0.06, 0.3), rot=[('Y', 45)])  # gem
    # SLEEVES (upper arms) and LEGGINGS / BOOTS
    for side, sx in (("L", -1), ("R", 1)):
        A = P["Arm" + side + "Main"]; AT = P["Arm" + side + "Trim"]
        ax, ay, az = 1 + 2 * G, 1 + 2 * G, 0.9
        shell(A, (ax, ay, az), (0, 0, 0.6 - az / 2 + 0.05))
        A.box((ax, ay, 0.14), (0, 0, 0.6 + 0.02))
        AT.box((ax + 0.04, ay + 0.04, 0.08), (0, 0, 0.6 - az + 0.1))
        if k >= 2:
            AT.box((ax + 0.06, ay * 0.7, 0.12), (sx * 0.02, 0, 0.66), bevel=0.02)
        Lg = P["Leg" + side + "Main"]; LT = P["Leg" + side + "Trim"]
        lx, ly, lz = 1 + 2 * G, 1 + 2 * G, 1.2
        shell(Lg, (lx, ly, lz), (0, 0, 0))
        LT.box((lx + 0.04, ly + 0.04, 0.1), (0, 0, 0.55))
        if k >= 2:
            LT.box((0.5, 0.06, 0.35), (0, ly / 2 + 0.02, -0.2), bevel=0.02)  # knee plate
        B = P["Boot" + side + "Main"]; BT = P["Boot" + side + "Trim"]
        bx, by, bz = 1 + 2 * G, 1 + 2 * G, 0.75
        shell(B, (bx, by, bz), (0, 0, -0.6 + bz / 2 - 0.02))
        B.box((bx, by + 0.25, 0.2), (0, 0.12, -0.6 - 0.02), bevel=0.03)      # sole / toe
        BT.box((bx + 0.04, by + 0.04, 0.08), (0, 0, -0.6 + bz - 0.05))
armor_offsets = {}
PIECES = ["Helmet", "Chest", "ArmL", "ArmR", "LegL", "LegR", "BootL", "BootR"]
def power_set(P, tier):
    """Mjolnir / Energy Shield: rounded, bulkier powered armour"""
    shield = tier == "EnergyShield"
    H = P["HelmetMain"]; T = P["HelmetTrim"]; V = P["HelmetVisor"]
    H.sphere(0.8, (0, -0.03, 0.08), scale=(0.98, 1.02, 1.0), segs=20, rings=12)
    V.sphere(0.62, (0, 0.34, 0.02), scale=(0.95, 0.72, 0.42), segs=18, rings=10)
    T.box((1.2, 0.5, 0.22), (0, 0.42, -0.45), bevel=0.05)       # jaw guard
    for sx in (-1, 1):
        T.box((0.16, 0.55, 0.42), (sx * 0.78, -0.05, 0.0), bevel=0.04)  # ear pieces
        if shield:
            V.cyl(0.08, 0.08, 0.06, (sx * 0.86, -0.05, 0.0), axis='X', segs=12)
    T.box((0.16, 0.9, 0.12), (0, -0.1, 0.86), bevel=0.03)
    C = P["ChestMain"]; CT = P["ChestTrim"]; CV = P["ChestVisor"]
    cx, cy, cz = 2.0 + 2 * G + 0.1, 1.0 + 2 * G + 0.12, 1.66
    shell(C, (cx, cy, cz))
    C.box((cx, cy, 0.16), (0, 0, cz / 2 - 0.08))
    C.box((1.6, 0.25, 0.9), (0, cy / 2 + 0.08, 0.25), bevel=0.08)   # chest plate
    C.box((1.2, 0.2, 0.5), (0, -cy / 2 - 0.08, 0.2), bevel=0.06)    # back pack
    CT.box((1.3, 0.3, 0.3), (0, 0.15, cz / 2 + 0.1), bevel=0.06)     # collar
    for k in range(3):
        CT.box((1.5 - k * 0.2, 0.14, 0.14), (0, cy / 2 + 0.1, -0.35 - k * 0.17), bevel=0.03)  # ab plates
    CT.box((cx + 0.04, cy + 0.04, 0.18), (0, 0, -cz / 2 + 0.1))
    CV.box((0.36, 0.06, 0.12), (0, cy / 2 + 0.22, 0.45))
    if shield:
        for sx in (-1, 1):
            CV.box((0.06, 0.06, 0.8), (sx * 0.55, cy / 2 + 0.22, 0.2))
        CV.cyl(0.18, 0.18, 0.06, (0, -cy / 2 - 0.22, 0.25), axis='Y', segs=16)
    for side, sx in (("L", -1), ("R", 1)):
        A = P["Arm" + side + "Main"]; AT = P["Arm" + side + "Trim"]; AV = P["Arm" + side + "Visor"]
        ax, ay, az = 1 + 2 * G, 1 + 2 * G, 0.85
        shell(A, (ax, ay, az), (0, 0, 0.6 - az / 2 + 0.05))
        A.sphere(0.72, (sx * 0.08, 0, 0.55), scale=(1.0, 1.0, 0.62), segs=16, rings=8)   # pauldron
        AT.cyl(0.74, 0.74, 0.08, (sx * 0.08, 0, 0.42), segs=18)
        AT.box((ax + 0.04, ay + 0.04, 0.1), (0, 0, 0.6 - az + 0.1))
        if shield:
            AV.box((0.05, 0.5, 0.05), (sx * 0.76, 0, 0.5))
        Lg = P["Leg" + side + "Main"]; LT = P["Leg" + side + "Trim"]; LV = P["Leg" + side + "Visor"]
        lx, ly, lz = 1 + 2 * G + 0.06, 1 + 2 * G + 0.06, 1.2
        shell(Lg, (lx, ly, lz), (0, 0, 0))
        LT.box((0.6, 0.12, 0.45), (0, ly / 2 + 0.04, -0.25), bevel=0.04)   # knee guard
        LT.box((0.16, 0.7, 0.6), (sx * (lx / 2 + 0.05), 0, 0.1), bevel=0.04)  # thigh plate
        if shield:
            LV.box((0.05, 0.05, 0.5), (0, ly / 2 + 0.11, -0.25))
        Bt = P["Boot" + side + "Main"]; BT = P["Boot" + side + "Trim"]
        bx, by, bz = 1 + 2 * G + 0.08, 1 + 2 * G + 0.08, 0.85
        shell(Bt, (bx, by, bz), (0, 0, -0.6 + bz / 2 - 0.02))
        Bt.box((bx + 0.04, by + 0.35, 0.24), (0, 0.15, -0.62), bevel=0.05)
        BT.box((bx + 0.06, 0.2, 0.3), (0, by / 2 + 0.12, -0.35), bevel=0.04)

def vibranium_lines(P):
    for key, pts in (("ChestVisor", [(-0.55, 0.62, 0.0, 1.2), (0.55, 0.62, 0.0, 1.2)]), ("LegLVisor", [(0.0, 0.6, 0.0, 0.9)]), ("LegRVisor", [(0.0, 0.6, 0.0, 0.9)]), ("ArmLVisor", [(0.0, 0.6, 0.15, 0.6)]), ("ArmRVisor", [(0.0, 0.6, 0.15, 0.6)])):
        for x, y, z, h in pts:
            P[key].box((0.05, 0.05, h), (x, y, z))
    P["HelmetVisor"].box((1.0, 0.08, 0.12), (0, 0.76, 0.15))
    for sx in (-1, 1):
        P["ChestVisor"].box((0.6, 0.05, 0.05), (sx * 0.35, 0.62, 0.6), rot=[('Y', sx * 30)])

for tier in ["Leather", "Chainmail", "Iron", "Gold", "Diamond", "Obsidian", "Vibranium", "Mjolnir", "EnergyShield"]:
    P = {}
    for piece in PIECES:
        for role in ("Main", "Trim", "Visor"):
            P[piece + role] = Piece()
    if tier in ("Mjolnir", "EnergyShield"):
        power_set(P, tier)
    else:
        armour_set(P, tier if tier != "Vibranium" else "Obsidian")
        if tier == "Vibranium":
            vibranium_lines(P)
    for key, pc in P.items():
        role = "Main" if key.endswith("Main") else ("Trim" if key.endswith("Trim") else "Visor")
        name = "Armor_" + tier + "_" + key
        ob = pc.build(ca, name, role, smooth=False)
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
