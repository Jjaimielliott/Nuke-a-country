import bpy, bmesh, math, json
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open("/tmp/nuke_lib.py").read())
MATS.update({"Glow": ((1.0, 0.3, 0.2), 0.0, 0.3)})

def prism(p, pts, width, x=0.0):
    """side profile (y, z) extruded across X"""
    bm = p.bm
    a = [bm.verts.new((x - width / 2, y, z)) for y, z in pts]
    b = [bm.verts.new((x + width / 2, y, z)) for y, z in pts]
    n = len(pts)
    bm.faces.new(list(reversed(a)))
    bm.faces.new(b)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
def B(p, size, loc, rot=None, bev=0.0):
    p.box(size, loc, rot=rot, bevel=bev)
def tube(p, r, y0, y1, z, x=0.0, segs=14, r2=None):
    p.cyl(r, r2 if r2 is not None else r, y1 - y0, (x, (y0 + y1) / 2, z), axis='Y', segs=segs)
def rail(p, y0, y1, z, w=0.14):
    B(p, (w, y1 - y0, 0.05), (0, (y0 + y1) / 2, z))
    n = int((y1 - y0) / 0.09)
    for i in range(n):
        B(p, (w + 0.03, 0.045, 0.045), (0, y0 + 0.045 + i * 0.09, z + 0.045))
def screws(p, pts, side=0.2, r=0.028):
    for y, z in pts:
        for sx in (-1, 1):
            p.cyl(r, r, 0.03, (sx * side, y, z), axis='X', segs=8)
def vents(p, y0, y1, z, side, n, h=0.05, d=0.06):
    step = (y1 - y0) / n
    for i in range(n):
        for sx in (-1, 1):
            B(p, (0.02, step * 0.55, h), (sx * side, y0 + step * (i + 0.5), z))
def grip(p, y=-0.05, z=-0.05, length=0.62, w=0.16, rake=18):
    a = math.radians(rake)
    top = (y, z); 
    pts = [(y - 0.12, z), (y + 0.12, z), (y + 0.12 - math.sin(a) * length, z - math.cos(a) * length), (y - 0.14 - math.sin(a) * length, z - math.cos(a) * length + 0.04)]
    prism(p, pts, w)
    # finger grooves
    for i in range(3):
        t = 0.25 + i * 0.22
        B(p, (w + 0.01, 0.04, 0.03), (0, y + 0.12 - math.sin(a) * length * t + 0.005, z - math.cos(a) * length * t), rot=[('X', rake)])
def trigger(p, y=0.18, z=-0.08):
    B(p, (0.04, 0.03, 0.16), (0, y, z - 0.05), rot=[('X', -15)])
    B(p, (0.06, 0.32, 0.03), (0, y, z - 0.2))
    B(p, (0.06, 0.03, 0.2), (0, y + 0.15, z - 0.1))
def mag(p, y, z, length=0.55, w=0.14, depth=0.24, curve=12):
    a = math.radians(curve)
    pts = [(y - depth / 2, z), (y + depth / 2, z), (y + depth / 2 + math.sin(a) * length, z - length), (y - depth / 2 + math.sin(a) * length, z - length)]
    prism(p, pts, w)
def scope(pl, plens, y0, y1, z, r=0.09, mounts=True, pdark=None):
    L = y1 - y0
    before = set(pl.bm.verts)
    pl.lathe([(0, y0), (r * 1.25, y0), (r * 1.25, y0 + L * 0.18), (r * 0.85, y0 + L * 0.28), (r * 0.85, y0 + L * 0.7), (r * 1.4, y0 + L * 0.82), (r * 1.4, y1), (0, y1)], segs=18)
    # lathe builds along Z: rotate the new verts to lie along Y
    vs = [v for v in pl.bm.verts if v not in before]
    bmesh.ops.rotate(pl.bm, cent=Vector((0, 0, 0)), matrix=Matrix.Rotation(math.radians(-90), 3, 'X'), verts=vs)
    bmesh.ops.translate(pl.bm, vec=Vector((0, 0, z)), verts=vs)
    plens.cyl(r * 1.15, r * 1.15, 0.02, (0, y1 + 0.005, z), axis='Y', segs=16)
    plens.cyl(r * 1.0, r * 1.0, 0.02, (0, y0 - 0.005, z), axis='Y', segs=16)
    if mounts and pdark is not None:
        for t in (0.3, 0.68):
            B(pdark, (0.12, 0.08, 0.14), (0, y0 + L * t, z - r - 0.05))
    pl.cyl(0.035, 0.035, 0.08, (0, y0 + L * 0.5, z + r * 0.9 + 0.03), segs=10)
    pl.cyl(0.035, 0.035, 0.08, (r * 0.9 + 0.03, y0 + L * 0.5, z), axis='X', segs=10)

W = {}
def weapon(name):
    W[name] = {r: Piece() for r in ("Body", "Trim", "Dark", "Glow")}
    return W[name]

# ---------------- PRIMARY ----------------
# Ranger AR: chunky rounded auto rifle with a skeleton stock and livery panels
p = weapon("Ranger")
prism(p["Body"], [(-0.45, -0.12), (1.15, -0.12), (1.25, 0.05), (1.15, 0.3), (-0.2, 0.36), (-0.45, 0.2)], 0.32)
p["Body"].cyl(0.17, 0.17, 1.3, (0, 0.45, 0.32), axis='Y', segs=16)
prism(p["Body"], [(1.15, -0.08), (1.95, -0.04), (1.95, 0.2), (1.2, 0.26)], 0.28)
for sx in (-1, 1):
    B(p["Trim"], (0.02, 0.9, 0.16), (sx * 0.165, 0.45, 0.08), bev=0.01)
    B(p["Trim"], (0.02, 0.55, 0.08), (sx * 0.145, 1.55, 0.14))
    B(p["Glow"], (0.02, 0.18, 0.05), (sx * 0.17, 0.95, 0.2))
B(p["Trim"], (0.3, 0.12, 0.3), (0, 1.88, 0.08), bev=0.02)
tube(p["Dark"], 0.055, 1.9, 2.32, 0.1)
tube(p["Dark"], 0.085, 2.2, 2.4, 0.1, segs=12)
for i in range(3):
    B(p["Dark"], (0.18, 0.025, 0.04), (0, 2.25 + i * 0.05, 0.1))
rail(p["Dark"], -0.15, 1.05, 0.5)
B(p["Dark"], (0.06, 0.12, 0.12), (0, 0.95, 0.6))
B(p["Glow"], (0.03, 0.02, 0.05), (0, 0.9, 0.65))
grip(p["Dark"])
trigger(p["Dark"])
mag(p["Dark"], 0.55, -0.1, 0.62, 0.15, 0.26, 14)
B(p["Trim"], (0.16, 0.27, 0.05), (0, 0.7, -0.68))
prism(p["Body"], [(-0.45, 0.2), (-0.45, -0.12), (-1.45, -0.32), (-1.5, -0.18), (-1.5, 0.22), (-1.35, 0.28)], 0.12)
B(p["Dark"], (0.18, 0.08, 0.55), (0, -1.48, -0.04), bev=0.02)
B(p["Trim"], (0.13, 0.5, 0.06), (0, -1.0, 0.2))
screws(p["Dark"], [(0.0, 0.1), (0.8, 0.1), (1.7, 0.1)], 0.16)
vents(p["Dark"], 1.25, 1.85, 0.02, 0.145, 5)

# Thornback: long-barrel revolver hand cannon with an ornate grip
p = weapon("Thornback")
prism(p["Body"], [(-0.25, -0.05), (0.45, -0.05), (0.5, 0.25), (-0.15, 0.32), (-0.3, 0.2)], 0.26)
p["Dark"].cyl(0.19, 0.19, 0.42, (0, 0.2, 0.12), axis='Y', segs=12)
for i in range(6):
    a = i * math.pi / 3
    p["Body"].cyl(0.04, 0.04, 0.44, (math.cos(a) * 0.13, 0.2, 0.12 + math.sin(a) * 0.13), axis='Y', segs=8)
tube(p["Body"], 0.07, 0.45, 1.5, 0.18)
prism(p["Trim"], [(0.45, 0.24), (1.5, 0.24), (1.5, 0.32), (0.55, 0.34)], 0.1)
B(p["Trim"], (0.06, 0.08, 0.1), (0, 1.45, 0.36))
tube(p["Dark"], 0.09, 1.38, 1.52, 0.18, segs=10)
for sx in (-1, 1):
    B(p["Trim"], (0.02, 0.9, 0.05), (sx * 0.075, 1.0, 0.18))
prism(p["Dark"], [(-0.3, 0.2), (-0.1, 0.05), (-0.35, -0.55), (-0.6, -0.5), (-0.5, 0.05)], 0.2)
for i in range(4):
    B(p["Trim"], (0.21, 0.05, 0.05), (0, -0.3 - i * 0.05, -0.1 - i * 0.12), rot=[('X', 25)])
B(p["Trim"], (0.22, 0.12, 0.08), (0, -0.55, -0.5), bev=0.02)
trigger(p["Dark"], 0.0, -0.02)
B(p["Dark"], (0.06, 0.12, 0.12), (0, -0.28, 0.34), rot=[('X', -30)])
B(p["Glow"], (0.03, 0.03, 0.03), (0, 1.45, 0.42))
screws(p["Trim"], [(0.05, 0.22), (0.35, 0.22)], 0.135)

# Vespid SMG: compact SMG with a wrapped grip and long vertical mag
p = weapon("Vespid")
prism(p["Body"], [(-0.3, -0.1), (0.95, -0.1), (1.05, 0.1), (0.9, 0.3), (-0.2, 0.32), (-0.35, 0.15)], 0.3)
B(p["Trim"], (0.32, 0.5, 0.08), (0, 0.35, 0.28), bev=0.02)
for sx in (-1, 1):
    B(p["Trim"], (0.02, 0.35, 0.12), (sx * 0.155, 0.7, 0.08))
tube(p["Dark"], 0.06, 1.0, 1.45, 0.08)
tube(p["Dark"], 0.1, 1.25, 1.58, 0.08, segs=10)
for i in range(4):
    B(p["Body"], (0.21, 0.02, 0.21), (0, 1.3 + i * 0.07, 0.08))
mag(p["Dark"], 0.35, -0.1, 0.75, 0.14, 0.2, 4)
for i in range(4):
    B(p["Trim"], (0.15, 0.21, 0.025), (0, 0.38, -0.25 - i * 0.12))
grip(p["Dark"], -0.05, -0.05, 0.55, 0.15, 22)
trigger(p["Dark"], 0.12)
B(p["Dark"], (0.1, 0.1, 0.35), (0, 0.8, -0.25))
prism(p["Dark"], [(-0.35, 0.15), (-0.35, -0.05), (-1.1, -0.15), (-1.13, 0.2), (-0.9, 0.25)], 0.08)
B(p["Trim"], (0.16, 0.06, 0.38), (0, -1.12, 0.03))
rail(p["Dark"], -0.1, 0.85, 0.35, 0.12)
B(p["Glow"], (0.05, 0.05, 0.05), (0, 0.05, 0.42))
B(p["Dark"], (0.12, 0.08, 0.12), (0, 0.05, 0.4))

# Halcyon pulse rifle: sleek black-and-gold futuristic rifle
p = weapon("Halcyon")
prism(p["Body"], [(-0.5, -0.1), (1.3, -0.1), (1.6, 0.05), (1.6, 0.18), (1.1, 0.35), (-0.3, 0.38), (-0.6, 0.2)], 0.3)
for sx in (-1, 1):
    prism(p["Trim"], [(-0.2, 0.1), (1.2, 0.05), (1.5, 0.12), (1.1, 0.24), (-0.1, 0.26)], 0.02, sx * 0.16)
    B(p["Glow"], (0.02, 0.8, 0.025), (sx * 0.172, 0.5, 0.18))
tube(p["Dark"], 0.05, 1.55, 1.95, 0.1)
p["Trim"].cyl(0.1, 0.07, 0.15, (0, 1.95, 0.1), axis='Y', segs=12)
scope(p["Body"], p["Glow"], 0.0, 0.7, 0.55, 0.07, True, p["Dark"])
grip(p["Dark"], 0.0, -0.05, 0.58, 0.15, 20)
trigger(p["Dark"], 0.2)
mag(p["Dark"], 0.65, -0.1, 0.5, 0.15, 0.24, 18)
B(p["Trim"], (0.16, 0.25, 0.04), (0, 0.82, -0.6), rot=[('X', -18)])
prism(p["Body"], [(-0.6, 0.2), (-0.5, -0.1), (-1.5, -0.35), (-1.6, -0.2), (-1.55, 0.25), (-1.0, 0.3)], 0.2)
prism(p["Trim"], [(-1.1, 0.15), (-1.5, 0.0), (-1.5, 0.15)], 0.22)
B(p["Dark"], (0.22, 0.08, 0.6), (0, -1.58, -0.03), bev=0.02)
screws(p["Trim"], [(0.2, 0.0), (0.9, 0.0)], 0.16)

# ---------------- SPECIAL ----------------
# Breaker: long pump shotgun with a heat shield and a tube magazine
p = weapon("Breaker")
prism(p["Body"], [(-0.4, -0.08), (0.7, -0.08), (0.75, 0.25), (-0.3, 0.3), (-0.45, 0.15)], 0.28)
tube(p["Dark"], 0.08, 0.7, 2.15, 0.18)
tube(p["Dark"], 0.06, 0.7, 1.9, 0.02)
for i in range(8):
    B(p["Body"], (0.2, 0.08, 0.06), (0, 0.85 + i * 0.15, 0.29))
prism(p["Trim"], [(0.8, -0.06), (1.35, -0.06), (1.38, 0.08), (0.78, 0.08)], 0.22)
for i in range(5):
    B(p["Dark"], (0.23, 0.03, 0.12), (0, 0.85 + i * 0.11, 0.0))
p["Trim"].cyl(0.1, 0.1, 0.12, (0, 2.1, 0.18), axis='Y', segs=12)
B(p["Glow"], (0.03, 0.04, 0.04), (0, 2.08, 0.3))
grip(p["Dark"], -0.05, -0.05, 0.5, 0.15, 24)
trigger(p["Dark"], 0.12)
prism(p["Body"], [(-0.45, 0.15), (-0.4, -0.08), (-1.5, -0.4), (-1.56, -0.2), (-1.52, 0.2), (-1.0, 0.24)], 0.18)
B(p["Dark"], (0.2, 0.06, 0.55), (0, -1.55, -0.1), bev=0.02)
for sx in (-1, 1):
    B(p["Trim"], (0.02, 0.7, 0.1), (sx * 0.1, -0.9, 0.0), rot=[('X', -15)])
screws(p["Trim"], [(0.0, 0.1), (0.5, 0.1)], 0.145)
B(p["Dark"], (0.04, 0.06, 0.08), (0, -0.2, 0.34))

# Longwatch: long sniper with a big scope, bipod and thumbhole stock
p = weapon("Longwatch")
prism(p["Body"], [(-0.4, -0.1), (1.2, -0.1), (1.3, 0.12), (1.1, 0.28), (-0.3, 0.3), (-0.5, 0.15)], 0.3)
tube(p["Dark"], 0.06, 1.2, 3.1, 0.12)
prism(p["Body"], [(1.2, -0.05), (2.1, 0.0), (2.1, 0.2), (1.2, 0.25)], 0.22)
for i in range(6):
    B(p["Dark"], (0.23, 0.06, 0.03), (0, 1.35 + i * 0.12, 0.2))
p["Trim"].cyl(0.11, 0.09, 0.3, (0, 3.15, 0.12), axis='Y', segs=12)
for i in range(3):
    B(p["Dark"], (0.24, 0.03, 0.06), (0, 3.08 + i * 0.07, 0.12))
scope(p["Dark"], p["Glow"], -0.15, 1.05, 0.55, 0.11, True, p["Body"])
for sx in (-1, 1):
    B(p["Dark"], (0.04, 0.04, 0.5), (sx * 0.08, 2.0, -0.22), rot=[('X', 25), ('Y', sx * 10)])
grip(p["Dark"], -0.05, -0.05, 0.55, 0.16, 15)
trigger(p["Dark"], 0.12)
mag(p["Trim"], 0.5, -0.1, 0.3, 0.14, 0.32, 5)
prism(p["Body"], [(-0.5, 0.15), (-0.45, -0.1), (-0.75, -0.15), (-0.8, -0.45), (-1.75, -0.5), (-1.75, 0.25), (-1.2, 0.3)], 0.2)
B(p["Dark"], (0.22, 0.25, 0.22), (0, -1.1, -0.22), bev=0.03)
B(p["Trim"], (0.22, 0.08, 0.75), (0, -1.73, -0.12), bev=0.02)
prism(p["Trim"], [(-1.0, 0.28), (-1.6, 0.25), (-1.6, 0.36), (-1.1, 0.38)], 0.16)
screws(p["Trim"], [(0.1, 0.1), (0.8, 0.1)], 0.16)

# Sunburst: bulky grenade launcher with a revolving drum
p = weapon("Sunburst")
prism(p["Body"], [(-0.45, -0.12), (0.4, -0.12), (0.45, 0.32), (-0.3, 0.36), (-0.5, 0.15)], 0.34)
p["Trim"].cyl(0.27, 0.27, 0.42, (0, 0.62, 0.1), axis='Y', segs=10)
for i in range(6):
    a = i * math.pi / 3
    p["Dark"].cyl(0.06, 0.06, 0.44, (math.cos(a) * 0.17, 0.62, 0.1 + math.sin(a) * 0.17), axis='Y', segs=8)
tube(p["Body"], 0.13, 0.83, 1.15, 0.12)
p["Dark"].cyl(0.15, 0.15, 0.08, (0, 1.17, 0.12), axis='Y', segs=14)
B(p["Glow"], (0.04, 0.04, 0.04), (0, 1.1, 0.27))
prism(p["Body"], [(0.4, 0.3), (1.15, 0.28), (1.15, 0.36), (0.45, 0.4)], 0.12)
grip(p["Dark"], -0.05, -0.08, 0.5, 0.17, 18)
trigger(p["Dark"], 0.12, -0.05)
B(p["Dark"], (0.12, 0.1, 0.32), (0, 0.9, -0.2))
prism(p["Dark"], [(-0.5, 0.15), (-0.45, -0.12), (-1.15, -0.25), (-1.2, 0.2), (-0.9, 0.24)], 0.16)
B(p["Trim"], (0.2, 0.08, 0.5), (0, -1.2, -0.02), bev=0.02)
screws(p["Trim"], [(-0.1, 0.1), (0.25, 0.1)], 0.175)

# Ronin Edge: long curved katana with a wrapped handle and square guard
p = weapon("RoninEdge")
bm = p["Body"].bm
# blade: curved strip (thin) from the guard forward
segs = 16
prev = None
for i in range(segs + 1):
    t = i / segs
    y = 0.12 + t * 3.1
    z = 0.05 + 0.25 * t * t
    w = 0.13 * (1 - 0.35 * t)
    vs = [bm.verts.new((0.0, y, z + w)), bm.verts.new((0.025, y, z)), bm.verts.new((0.0, y, z - 0.04)), bm.verts.new((-0.025, y, z))]
    if prev:
        for k in range(4):
            bm.faces.new((prev[k], prev[(k + 1) % 4], vs[(k + 1) % 4], vs[k]))
    prev = vs
tip = bm.verts.new((0.0, 3.35, 0.32))
for k in range(4):
    bm.faces.new((prev[k], prev[(k + 1) % 4], tip))
B(p["Trim"], (0.24, 0.06, 0.24), (0, 0.1, 0.05), bev=0.02)
tube(p["Trim"], 0.045, 0.05, 0.14, 0.05)
tube(p["Dark"], 0.05, -0.85, 0.05, 0.03)
for i in range(9):
    B(p["Trim"], (0.11, 0.035, 0.11), (0, -0.78 + i * 0.1, 0.03), rot=[('Y', 45)])
p["Trim"].cyl(0.06, 0.06, 0.06, (0, -0.88, 0.03), axis='Y', segs=10)
B(p["Glow"], (0.01, 2.6, 0.02), (0, 1.6, 0.22))

# ---------------- HEAVY ----------------
# Gravemaker: belt-fed machine gun with a spiked cooling barrel
p = weapon("Gravemaker")
prism(p["Body"], [(-0.55, -0.15), (0.95, -0.15), (1.05, 0.1), (0.9, 0.38), (-0.35, 0.42), (-0.6, 0.2)], 0.4)
tube(p["Dark"], 0.11, 0.95, 2.45, 0.12, segs=14)
for i in range(6):
    y = 1.1 + i * 0.22
    p["Trim"].cyl(0.17, 0.17, 0.08, (0, y, 0.12), axis='Y', segs=10)
    for k in range(6):
        a = k * math.pi / 3 + (i % 2) * 0.5
        p["Glow"].cyl(0.035, 0.0, 0.12, (math.cos(a) * 0.2, y, 0.12 + math.sin(a) * 0.2), segs=6, rot_extra=[('Y', -math.degrees(a) + 90)])
p["Dark"].cyl(0.15, 0.13, 0.15, (0, 2.48, 0.12), axis='Y', segs=12)
B(p["Dark"], (0.42, 0.5, 0.36), (0.36, 0.25, -0.05), bev=0.03)
for i in range(6):
    B(p["Trim"], (0.08, 0.06, 0.05), (0.2 - i * 0.07, 0.25, -0.26 - i * 0.03))
grip(p["Dark"], -0.1, -0.1, 0.55, 0.18, 15)
trigger(p["Dark"], 0.08, -0.1)
B(p["Dark"], (0.12, 0.12, 0.4), (0, 0.85, -0.3))
B(p["Trim"], (0.08, 0.3, 0.08), (0, 0.4, 0.5), bev=0.02)
prism(p["Body"], [(-0.6, 0.2), (-0.55, -0.15), (-1.45, -0.3), (-1.5, 0.25), (-1.0, 0.32)], 0.24)
B(p["Dark"], (0.26, 0.08, 0.6), (0, -1.5, -0.03), bev=0.02)
for sx in (-1, 1):
    B(p["Trim"], (0.02, 0.6, 0.18), (sx * 0.205, 0.3, 0.12))
    B(p["Glow"], (0.02, 0.3, 0.04), (sx * 0.21, 0.3, 0.28))
screws(p["Dark"], [(-0.3, 0.2), (0.7, 0.2)], 0.205)

# Hailbringer: drum-fed grenade launcher
p = weapon("Hailbringer")
prism(p["Body"], [(-0.55, -0.12), (0.9, -0.12), (1.0, 0.25), (-0.4, 0.34), (-0.6, 0.15)], 0.36)
tube(p["Dark"], 0.12, 0.9, 1.55, 0.1)
p["Trim"].cyl(0.16, 0.16, 0.12, (0, 1.5, 0.1), axis='Y', segs=12)
p["Trim"].cyl(0.32, 0.32, 0.26, (0, 0.35, -0.38), axis='X', segs=16)
p["Dark"].cyl(0.12, 0.12, 0.28, (0, 0.35, -0.38), axis='X', segs=12)
for k in range(8):
    a = k * math.pi / 4
    B(p["Body"], (0.27, 0.05, 0.05), (0, 0.35 + math.cos(a) * 0.32, -0.38 + math.sin(a) * 0.32))
grip(p["Dark"], -0.15, -0.08, 0.5, 0.17, 18)
trigger(p["Dark"], 0.0, -0.08)
scope(p["Dark"], p["Glow"], 0.1, 0.6, 0.48, 0.065, True, p["Body"])
prism(p["Dark"], [(-0.6, 0.15), (-0.55, -0.12), (-1.45, -0.3), (-1.5, 0.22), (-1.0, 0.28)], 0.18)
B(p["Trim"], (0.22, 0.08, 0.55), (0, -1.5, -0.04), bev=0.02)
for sx in (-1, 1):
    B(p["Glow"], (0.02, 0.4, 0.04), (sx * 0.185, 0.3, 0.22))

# Redline: ornate shoulder rocket launcher with a big tube and gold bands
p = weapon("Redline")
p["Body"].lathe([(0, -1.15), (0.27, -1.15), (0.3, -1.05), (0.25, -0.9), (0.25, 1.75), (0.31, 1.85), (0.31, 2.05), (0, 2.05)], segs=20)
vs = p["Body"].bm.verts[:]
bmesh.ops.rotate(p["Body"].bm, cent=Vector(), matrix=Matrix.Rotation(math.radians(-90), 3, 'X'), verts=vs)
bmesh.ops.translate(p["Body"].bm, vec=Vector((0, 0, 0.32)), verts=vs)
p["Dark"].cyl(0.24, 0.24, 0.02, (0, 2.06, 0.32), axis='Y', segs=20)
p["Dark"].cyl(0.24, 0.24, 0.02, (0, -1.16, 0.32), axis='Y', segs=20)
for y in (-0.95, -0.2, 0.6, 1.4, 1.9):
    p["Trim"].cyl(0.285, 0.285, 0.1, (0, y, 0.32), axis='Y', segs=20)
for i in range(10):
    a = math.radians(-60 + i * 12)
    B(p["Trim"], (0.03, 0.5, 0.05), (math.sin(a) * 0.265, 1.0, 0.32 + math.cos(a) * 0.265), rot=[('Y', -math.degrees(a))])
scope(p["Dark"], p["Glow"], 0.0, 0.65, 0.72, 0.08, True, p["Trim"])
prism(p["Dark"], [(-0.25, 0.1), (0.25, 0.1), (0.2, -0.05), (-0.25, -0.05)], 0.2)
grip(p["Dark"], 0.0, -0.05, 0.5, 0.16, 15)
trigger(p["Dark"], 0.15, -0.05)
B(p["Dark"], (0.12, 0.12, 0.38), (0, 0.95, -0.12), rot=[('X', -10)])
B(p["Trim"], (0.24, 0.12, 0.08), (0, 0.95, 0.06))
for sx in (-1, 1):
    B(p["Body"], (0.05, 0.55, 0.12), (sx * 0.29, 0.55, 0.38), bev=0.02)
    B(p["Glow"], (0.02, 0.4, 0.03), (sx * 0.32, 0.55, 0.38))
prism(p["Trim"], [(-1.1, 0.52), (-0.5, 0.56), (-0.6, 0.66), (-1.0, 0.64)], 0.06)
B(p["Dark"], (0.32, 0.2, 0.18), (0, -0.85, 0.06), bev=0.02)

# Executioner: giant energy greatsword
p = weapon("Executioner")
bm = p["Glow"].bm
prism(p["Glow"], [(0.35, -0.42), (3.6, -0.3), (4.25, 0.0), (3.6, 0.3), (0.35, 0.42)], 0.06)
prism(p["Body"], [(0.4, -0.5), (3.5, -0.38), (3.55, -0.3), (0.45, -0.42)], 0.1)
prism(p["Body"], [(0.4, 0.5), (3.5, 0.38), (3.55, 0.3), (0.45, 0.42)], 0.1)
prism(p["Trim"], [(0.15, -0.62), (0.45, -0.55), (0.45, 0.55), (0.15, 0.62), (0.05, 0.0)], 0.2)
B(p["Dark"], (0.14, 0.12, 0.3), (0, 0.6, 0), bev=0.02)
tube(p["Dark"], 0.06, -1.0, 0.1, 0.0)
for i in range(8):
    B(p["Trim"], (0.13, 0.04, 0.13), (0, -0.9 + i * 0.12, 0.0), rot=[('Y', 45)])
p["Trim"].sphere(0.1, (0, -1.1, 0), segs=10, rings=6)

# ---------------- MELEE ----------------
p = weapon("CombatKnife")
prism(p["Body"], [(0.1, -0.06), (0.85, -0.05), (0.99, 0.03), (0.8, 0.1), (0.1, 0.1)], 0.03)
B(p["Glow"], (0.034, 0.5, 0.012), (0, 0.5, 0.08))
B(p["Trim"], (0.08, 0.06, 0.28), (0, 0.08, 0.02), bev=0.01)
prism(p["Dark"], [(-0.42, -0.06), (0.05, -0.06), (0.05, 0.1), (-0.42, 0.08)], 0.07)
for i in range(4):
    B(p["Trim"], (0.075, 0.03, 0.17), (0, -0.33 + i * 0.1, 0.02))

p = weapon("PhotonBlade")
tube(p["Dark"], 0.06, -0.75, 0.15, 0.0, segs=14)
for i in range(5):
    p["Trim"].cyl(0.068, 0.068, 0.04, (0, -0.65 + i * 0.16, 0.0), axis='Y', segs=14)
B(p["Trim"], (0.05, 0.12, 0.05), (0, -0.2, 0.08))
B(p["Glow"], (0.02, 0.04, 0.02), (0, -0.2, 0.11))
p["Trim"].cyl(0.09, 0.07, 0.08, (0, 0.18, 0.0), axis='Y', segs=14)
tube(p["Glow"], 0.045, 0.2, 3.6, 0.0, segs=12)
p["Glow"].sphere(0.045, (0, 3.6, 0), segs=12, rings=6)

p = weapon("PlasmaEdge")
tube(p["Dark"], 0.06, -0.7, 0.25, 0.0, segs=12)
for i in range(4):
    B(p["Trim"], (0.14, 0.06, 0.14), (0, -0.55 + i * 0.2, 0), rot=[('Y', 45)])
prism(p["Body"], [(0.2, -0.12), (0.5, -0.4), (0.62, -0.38), (0.45, -0.05), (0.45, 0.05), (0.62, 0.38), (0.5, 0.4), (0.2, 0.12)], 0.12)
for sz in (-1, 1):
    prism(p["Glow"], [(0.55, sz * 0.3), (1.6, sz * 0.42), (2.6, sz * 0.12), (1.5, sz * 0.22), (0.55, sz * 0.18)], 0.05)

W.pop("Ranger")  # the Ranger is now the bullpup in extra.py (RangerNew.fbx)
# ---------------- build + export ----------------
cw = coll("Weapons2")
for name, P in W.items():
    for role, pc in P.items():
        pc.build(cw, "Weapon_" + name + "_" + role, role, smooth=False)
for o in cw.objects:
    m = o.modifiers.new("HiBevel", "BEVEL"); m.width = 0.008; m.segments = 2; m.limit_method = 'ANGLE'; m.angle_limit = 0.7
    o.modifiers.new("WN", "WEIGHTED_NORMAL").keep_sharp = True
bpy.ops.object.select_all(action='DESELECT')
for o in cw.objects: o.select_set(True)
bpy.context.view_layer.objects.active = cw.objects[0]
bpy.ops.export_scene.fbx(filepath="/tmp/gen/Weapons.fbx", use_selection=True, axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_UNITS', bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type='FACE')
bpy.ops.wm.save_as_mainfile(filepath="/tmp/gen/Weapons2.blend")
dims = {}
for name in W:
    objs = [o for o in cw.objects if o.name.split("_")[1] == name]
    dg = bpy.context.evaluated_depsgraph_get()
    tri = sum(len(o.evaluated_get(dg).data.polygons) for o in objs)
    vs = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    dims[name] = (tuple(round(max(v[i] for v in vs) - min(v[i] for v in vs), 2) for i in range(3)), tri)
print(json.dumps(dims))
