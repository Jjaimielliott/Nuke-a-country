import bpy, bmesh, math, random
from mathutils import Vector, Matrix

# ---------------------------------------------------------------- basics
def new_verts(p, fn):
    before = set(p.bm.verts)
    fn()
    return [v for v in p.bm.verts if v not in before]

def prism(p, pts, width, x=0.0):
    """extrude a (y, z) outline along X"""
    bm = p.bm
    a = [bm.verts.new((x - width / 2, y, z)) for y, z in pts]
    b = [bm.verts.new((x + width / 2, y, z)) for y, z in pts]
    n = len(pts)
    bm.faces.new(list(reversed(a))); bm.faces.new(b)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))

def loft(p, rings, cap=True):
    bm = p.bm
    vs = [[bm.verts.new(q) for q in r] for r in rings]
    n = len(rings[0])
    for ra, rb in zip(vs, vs[1:]):
        for k in range(n):
            j = (k + 1) % n
            try: bm.faces.new((ra[k], ra[j], rb[j], rb[k]))
            except ValueError: pass
    if cap:
        for r in (list(reversed(vs[0])), vs[-1]):
            try: bm.faces.new(r)
            except ValueError: pass

def tube(p, r, y0, y1, z, x=0.0, segs=20, r2=None):
    p.cyl(r, r2 or r, y1 - y0, (x, (y0 + y1) / 2, z), axis='Y', segs=segs)

def torus(p, R, r, loc, axis='Y', segs=28, minor=10):
    vs = new_verts(p, lambda: p.torus(R, r, (0, 0, 0), segs=segs, minor=minor))
    rot = [('X', 90)] if axis == 'Y' else ([('Y', 90)] if axis == 'X' else None)
    if rot:
        for ax, deg in rot:
            bmesh.ops.rotate(p.bm, cent=Vector(), matrix=Matrix.Rotation(math.radians(deg), 3, ax), verts=vs)
    bmesh.ops.translate(p.bm, vec=Vector(loc), verts=vs)

# ---------------------------------------------------------------- fasteners & texture
def screw(S, loc, r=0.028, axis='X', part="Trim", slot=True):
    S[part].cyl(r, r, 0.03, loc, axis=axis, segs=10)
    if slot:
        rot = [('Y', 90)] if axis == 'X' else ([('X', 90)] if axis == 'Y' else None)
        S[part].box((r * 1.5, 0.012, 0.012) if axis != 'X' else (0.014, r * 1.5, 0.012), loc, rot=None)

def screws(S, pts, r=0.028, axis='X', part="Trim"):
    for q in pts:
        screw(S, q, r, axis, part)

def pin(S, y, z, r=0.034, w=0.3, part="Dark"):
    S[part].cyl(r, r, w, (0, y, z), axis='X', segs=12)
    for sx in (-1, 1):
        S["Trim"].cyl(r * 1.25, r * 1.25, 0.018, (sx * w / 2, y, z), axis='X', segs=12)

def rail(S, y0, y1, z, w=0.17, part="Dark", slots=True, step=0.075):
    """a Picatinny rail: base, trapezoid top, and individual cross slots"""
    S[part].box((w, y1 - y0, 0.05), (0, (y0 + y1) / 2, z - 0.025), bevel=0.008)
    prism(S[part], [(y0, z), (y1, z), (y1, z + 0.05), (y0, z + 0.05)], w * 0.82)
    for i in range(int((y1 - y0) / step)):
        y = y0 + 0.035 + i * step
        if y < y1 - 0.02:
            S["Trim"].box((w * 0.9, 0.022, 0.034), (0, y, z + 0.026))

def mlok(S, y0, y1, z, x=0.13, sides=(-1, 1), n=5, w=0.03, part="Trim", h=0.055):
    """slotted handguard cut-outs down each side"""
    for sx in sides:
        for i in range(n):
            y = y0 + (y1 - y0) * (i + 0.5) / n
            S[part].box((w, (y1 - y0) / n * 0.55, h), (sx * x, y, z), bevel=0.006)

def flutes(S, y0, y1, r, n=6, part="Dark", depth=0.018):
    """lengthwise barrel flutes"""
    for k in range(n):
        a = k * math.tau / n
        S[part].box((depth, y1 - y0, r * 0.55), (math.cos(a) * r, (y0 + y1) / 2, math.sin(a) * r), rot=[('Y', -math.degrees(a))])

def vent_slots(S, y0, y1, z, side, n=5, part="Dark", h=0.06, d=0.03):
    for i in range(n):
        y = y0 + (y1 - y0) * (i + 0.5) / n
        S[part].box((d, (y1 - y0) / n * 0.5, h), (side, y, z), bevel=0.005)

def knurl(S, y0, y1, r, rows=3, cols=16, part="Trim", axis='Y'):
    """a grippy knurled band around a cylinder"""
    for i in range(rows):
        y = y0 + (y1 - y0) * (i + 0.5) / rows
        for k in range(cols):
            a = k * math.tau / cols + (i % 2) * math.pi / cols
            S[part].box((0.018, (y1 - y0) / rows * 0.6, 0.018),
                        (math.cos(a) * r, y, math.sin(a) * r), rot=[('Y', -math.degrees(a))])

def checkering(S, y0, y1, z0, z1, side, nx=4, nz=5, part="Trim", depth=0.016):
    """diamond texture on a grip panel"""
    for i in range(nx):
        for k in range(nz):
            y = y0 + (y1 - y0) * (i + 0.5) / nx
            z = z0 + (z1 - z0) * (k + 0.5) / nz
            S[part].box((depth, (y1 - y0) / nx * 0.55, (z1 - z0) / nz * 0.55), (side, y, z), rot=[('X', 45)])

# ---------------------------------------------------------------- gun parts
def muzzle(S, y, r, kind="brake", ports=3):
    """flash hider / brake / suppressor at the end of the barrel"""
    if kind == "brake":
        S["Dark"].cyl(r * 1.45, r * 1.45, 0.3, (0, y + 0.15, 0), axis='Y', segs=20)
        for i in range(ports):
            yy = y + 0.06 + i * 0.09
            for sx in (-1, 1):
                S["Trim"].box((0.06, 0.05, r * 2.0), (sx * r * 1.1, yy, 0))
            S["Trim"].box((r * 2.0, 0.05, 0.05), (0, yy, r * 1.1))
        knurl(S, y + 0.02, y + 0.1, r * 1.47, rows=1, cols=14)
    elif kind == "hider":
        S["Dark"].cyl(r * 1.3, r * 1.2, 0.26, (0, y + 0.13, 0), axis='Y', segs=20)
        for k in range(4):
            a = k * math.tau / 4 + math.pi / 4
            S["Trim"].box((0.05, 0.22, r * 1.2), (math.cos(a) * r * 0.9, y + 0.15, math.sin(a) * r * 0.9), rot=[('Y', -math.degrees(a))])
    elif kind == "can":
        S["Dark"].cyl(r * 1.9, r * 1.9, 0.75, (0, y + 0.37, 0), axis='Y', segs=24)
        for i in range(6):
            S["Trim"].cyl(r * 1.95, r * 1.95, 0.02, (0, y + 0.1 + i * 0.12, 0), axis='Y', segs=24)
        S["Trim"].cyl(r * 1.6, r * 1.6, 0.04, (0, y + 0.74, 0), axis='Y', segs=24)
    S["Dark"].cyl(r * 0.62, r * 0.62, 0.08, (0, y + 0.02, 0), axis='Y', segs=16)

def gas_block(S, y, r, z=0.0, tube_to=None):
    S["Dark"].box((r * 2.0, 0.16, r * 2.3), (0, y, z + r * 0.3), bevel=0.012)
    S["Trim"].cyl(0.035, 0.035, r * 2.4, (0, y, z + r * 0.3), axis='Z', segs=10)
    if tube_to is not None:
        S["Trim"].cyl(0.032, 0.032, tube_to - y, (0, (y + tube_to) / 2, z + r * 1.0), axis='Y', segs=10)

def charging_handle(S, y, z, side=1, length=0.3, part="Trim"):
    S["Dark"].box((0.07, length, 0.08), (side * 0.16, y, z), bevel=0.012)
    S[part].box((0.11, 0.1, 0.14), (side * 0.21, y + length * 0.35, z), bevel=0.02)
    for k in range(3):
        S["Trim"].box((0.12, 0.016, 0.016), (side * 0.21, y + length * 0.35, z - 0.04 + k * 0.04))

def ejection_port(S, y, z, side=1):
    S["Dark"].box((0.035, 0.3, 0.17), (side * 0.155, y, z), bevel=0.012)
    S["Trim"].box((0.028, 0.34, 0.03), (side * 0.168, y, z + 0.095))
    S["Trim"].box((0.05, 0.1, 0.12), (side * 0.175, y - 0.21, z), bevel=0.015)   # deflector
    screw(S, (side * 0.17, y + 0.2, z - 0.06), 0.022)

def selector(S, y, z, side=-1):
    S["Trim"].cyl(0.05, 0.05, 0.05, (side * 0.16, y, z), axis='X', segs=12)
    S["Trim"].box((0.035, 0.14, 0.04), (side * 0.185, y + 0.05, z + 0.02), rot=[('X', 25)], bevel=0.01)
    for k in range(3):
        S["Dark"].box((0.02, 0.025, 0.025), (side * 0.172, y + 0.09, z - 0.06 + k * 0.06))

def trigger_group(S, y, z, guard=True):
    S["Dark"].box((0.085, 0.09, 0.2), (0, y, z - 0.06), bevel=0.02)                # trigger blade
    S["Trim"].box((0.06, 0.05, 0.05), (0, y + 0.03, z + 0.03))
    if guard:
        pts = [(y - 0.24, z + 0.03), (y + 0.2, z + 0.03), (y + 0.24, z - 0.06),
               (y + 0.2, z - 0.2), (y - 0.2, z - 0.24), (y - 0.26, z - 0.14)]
        inner = [(y - 0.2, z - 0.01), (y + 0.16, z - 0.01), (y + 0.19, z - 0.07),
                 (y + 0.16, z - 0.17), (y - 0.16, z - 0.2), (y - 0.21, z - 0.12)]
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            quad = [pts[i], pts[j], inner[j], inner[i]]
            prism(S["Body"], quad, 0.12)
    pin(S, y + 0.02, z + 0.02, 0.03, 0.2)
    pin(S, y - 0.3, z - 0.02, 0.03, 0.2)

def grip(S, y, z, rake=16, length=0.62, w=0.17, panels=True):
    prism(S["Body"], [(y + 0.1, z), (y + 0.05, z - length), (y - 0.16, z - length),
                      (y - 0.14, z - length * 0.45), (y - 0.1, z)], w)
    if panels:
        for sx in (-1, 1):
            S["Dark"].box((0.03, 0.2, length * 0.62), (sx * w / 2, y - 0.03, z - length * 0.52), rot=[('X', rake)], bevel=0.012)
            checkering(S, y - 0.1, y + 0.03, z - length * 0.8, z - length * 0.26, sx * (w / 2 + 0.012), nx=3, nz=5)
    S["Trim"].box((w * 1.05, 0.26, 0.05), (0, y - 0.03, z - length), bevel=0.012)   # butt cap
    screw(S, (w / 2 + 0.01, y - 0.03, z - length * 0.5), 0.026)

def lower(S, y0, y1, z, w=0.3, depth=0.2, part="Body"):
    """the lower receiver: ties the grip, trigger group and magwell to the body"""
    prism(S[part], [(y0, z), (y1, z), (y1 + 0.02, z - depth * 0.55), (y1 - 0.06, z - depth),
                    (y0 + 0.05, z - depth), (y0 - 0.02, z - depth * 0.5)], w)
    S["Trim"].box((w * 1.03, y1 - y0, 0.035), (0, (y0 + y1) / 2, z - depth), bevel=0.008)
    for sx in (-1, 1):
        S["Dark"].box((0.025, (y1 - y0) * 0.55, depth * 0.5), (sx * w / 2, (y0 + y1) / 2, z - depth * 0.45), bevel=0.01)

def magwell(S, y, z, w=0.22, depth=0.3, flare=0.05, part="Dark"):
    """a flared magazine well so the magazine joins the gun instead of floating"""
    rings = [
        [(-w / 2 - flare, y + 0.26 + flare, z + 0.02), (w / 2 + flare, y + 0.26 + flare, z + 0.02),
         (w / 2 + flare, y - depth - flare, z + 0.02), (-w / 2 - flare, y - depth - flare, z + 0.02)],
        [(-w / 2, y + 0.24, z - 0.1), (w / 2, y + 0.24, z - 0.1),
         (w / 2, y - depth, z - 0.1), (-w / 2, y - depth, z - 0.1)],
        [(-w / 2, y + 0.22, z - 0.3), (w / 2, y + 0.22, z - 0.3),
         (w / 2, y - depth + 0.02, z - 0.3), (-w / 2, y - depth + 0.02, z - 0.3)],
    ]
    loft(S[part], rings, cap=False)
    S["Trim"].box((w * 1.2, 0.05, 0.05), (0, y + 0.25, z - 0.02), bevel=0.01)
    S["Trim"].box((w * 1.2, 0.05, 0.05), (0, y - depth - 0.01, z - 0.02), bevel=0.01)
    S["Trim"].box((0.07, 0.12, 0.12), (w / 2 + 0.03, y + 0.1, z - 0.22), bevel=0.015)   # mag release
    screw(S, (w / 2 + 0.01, y - depth * 0.6, z - 0.2), 0.022)

def side_panels(S, y0, y1, z0, z1, x, rows=3, part="Dark"):
    """milled recesses down the flat of a receiver so it is not a blank slab"""
    for sx in (-1, 1):
        for i in range(rows):
            y = y0 + (y1 - y0) * (i + 0.5) / rows
            S[part].box((0.022, (y1 - y0) / rows * 0.7, (z1 - z0) * 0.6), (sx * x, y, (z0 + z1) / 2), bevel=0.01)
        S["Trim"].box((0.016, y1 - y0, 0.022), (sx * x, (y0 + y1) / 2, z1))
        S["Trim"].box((0.016, y1 - y0, 0.022), (sx * x, (y0 + y1) / 2, z0))

def magazine(S, y, z, length=0.62, w=0.15, depth=0.26, curve=12, kind="stick"):
    if kind == "drum":
        S["Dark"].cyl(0.42, 0.42, w * 1.5, (0, y, z - 0.42), axis='X', segs=30)
        S["Trim"].cyl(0.44, 0.44, 0.03, (w * 0.75, y, z - 0.42), axis='X', segs=30)
        for k in range(8):
            a = k * math.tau / 8
            S["Trim"].box((w * 1.56, 0.07, 0.2), (0, y + math.cos(a) * 0.28, z - 0.42 + math.sin(a) * 0.28), rot=[('X', -math.degrees(a))])
        S["Glow"].cyl(0.1, 0.1, w * 1.55, (0, y, z - 0.42), axis='X', segs=16)
        S["Dark"].box((w, 0.2, 0.26), (0, y, z - 0.08), bevel=0.02)
        return
    prism(S["Dark"], [(y + 0.1, z), (y + 0.04, z - length), (y - depth, z - length - 0.04),
                      (y - depth - 0.02, z - length * 0.5), (y - depth + 0.03, z)], w)
    for i in range(4):                                                              # body ribs
        S["Trim"].box((w * 1.04, 0.03, 0.05), (0, y - depth * 0.45 + i * 0.02, z - 0.12 - i * 0.14), rot=[('X', curve)])
    S["Trim"].box((w * 1.1, depth * 1.1, 0.05), (0, y - depth * 0.42, z - length - 0.03), bevel=0.012)  # floor plate
    S["Glow"].box((0.02, 0.05, length * 0.6), (w / 2, y - depth * 0.1, z - length * 0.55))              # witness window
    screw(S, (w / 2, y - depth * 0.42, z - length * 0.95), 0.022)

def stock(S, y0, z, kind="solid", length=0.9, w=0.2):
    if kind == "tube":
        S["Dark"].cyl(0.11, 0.11, length, (0, y0 - length / 2, z), axis='Y', segs=18)   # buffer tube
        for i in range(6):
            S["Trim"].cyl(0.118, 0.118, 0.02, (0, y0 - 0.1 - i * 0.12, z), axis='Y', segs=18)
        prism(S["Body"], [(y0 - 0.15, z + 0.17), (y0 - length, z + 0.2), (y0 - length - 0.1, z - 0.02),
                          (y0 - length, z - 0.22), (y0 - 0.3, z - 0.18)], w)
        S["Trim"].box((w * 1.05, 0.08, 0.42), (0, y0 - length - 0.08, z - 0.02), bevel=0.02)  # butt pad
        for k in range(3):
            S["Dark"].box((w * 1.07, 0.03, 0.06), (0, y0 - length - 0.1, z - 0.14 + k * 0.1))
        S["Dark"].box((w * 0.5, 0.3, 0.1), (0, y0 - length * 0.45, z + 0.2), bevel=0.015)     # cheek riser
    elif kind == "skeleton":
        for sx in (-1, 1):
            prism(S["Body"], [(y0, z + 0.2), (y0 - length, z + 0.22), (y0 - length - 0.06, z - 0.18),
                              (y0 - length * 0.55, z - 0.12), (y0 - 0.1, z - 0.1)], 0.07, x=sx * (w / 2 - 0.04))
        S["Trim"].box((w, 0.1, 0.08), (0, y0 - length * 0.5, z + 0.21))
        S["Trim"].box((w * 1.02, 0.09, 0.4), (0, y0 - length - 0.06, z + 0.02), bevel=0.02)
        S["Dark"].box((w * 0.6, 0.26, 0.09), (0, y0 - length * 0.5, z + 0.25), bevel=0.015)
    elif kind == "solid":
        prism(S["Body"], [(y0, z + 0.22), (y0 - length, z + 0.24), (y0 - length - 0.08, z - 0.2),
                          (y0 - length * 0.4, z - 0.26), (y0 - 0.05, z - 0.16)], w)
        S["Trim"].box((w * 1.04, 0.09, 0.46), (0, y0 - length - 0.06, z + 0.0), bevel=0.02)
        S["Dark"].box((0.06, length * 0.5, 0.2), (0, y0 - length * 0.55, z - 0.02))   # sling cut
        screws(S, [(w / 2, y0 - length * 0.3, z + 0.1), (w / 2, y0 - length * 0.75, z - 0.05)])

def iron_sights(S, y_front, y_rear, z, h=0.14):
    S["Dark"].box((0.1, 0.05, h), (0, y_front, z + h / 2), bevel=0.01)
    S["Trim"].box((0.03, 0.03, h * 0.9), (0, y_front, z + h / 2))
    S["Dark"].box((0.14, 0.06, h * 0.8), (0, y_rear, z + h * 0.4), bevel=0.01)
    for sx in (-1, 1):
        S["Trim"].box((0.035, 0.05, h * 0.75), (sx * 0.05, y_rear, z + h * 0.42))

def optic(S, y, z, length=0.55, r=0.1, kind="scope", mount=True):
    if kind == "scope":
        S["Dark"].cyl(r, r, length, (0, y, z + r + 0.07), axis='Y', segs=22)
        S["Dark"].cyl(r * 1.4, r * 1.15, 0.16, (0, y + length / 2, z + r + 0.07), axis='Y', segs=22)
        S["Dark"].cyl(r * 1.2, r * 1.3, 0.14, (0, y - length / 2, z + r + 0.07), axis='Y', segs=22)
        S["Glow"].cyl(r * 1.18, r * 1.18, 0.02, (0, y + length / 2 + 0.07, z + r + 0.07), axis='Y', segs=22)
        S["Glow"].cyl(r * 1.02, r * 1.02, 0.02, (0, y - length / 2 - 0.06, z + r + 0.07), axis='Y', segs=22)
        S["Trim"].cyl(r * 1.25, r * 1.25, 0.1, (0, y, z + r + 0.07), axis='Y', segs=22)     # turret saddle
        S["Trim"].cyl(0.05, 0.05, 0.08, (0, y, z + r * 2 + 0.11), axis='Z', segs=12)        # elevation turret
        S["Trim"].cyl(0.05, 0.05, 0.08, (0.11, y, z + r + 0.07), axis='X', segs=12)         # windage turret
        knurl(S, y - 0.12, y + 0.12, r * 1.02, rows=2, cols=18)
    elif kind == "holo":
        S["Dark"].box((0.2, 0.26, 0.2), (0, y, z + 0.14), bevel=0.02)
        S["Glow"].box((0.16, 0.02, 0.15), (0, y + 0.12, z + 0.16))
        S["Trim"].box((0.22, 0.05, 0.05), (0, y - 0.1, z + 0.23))
        S["Trim"].cyl(0.03, 0.03, 0.05, (0.1, y - 0.05, z + 0.12), axis='X', segs=10)
    if mount:
        for dy in (-1, 1):
            S["Trim"].box((0.24, 0.07, 0.1), (0, y + dy * length * 0.33, z + 0.05), bevel=0.012)
            screw(S, (0.12, y + dy * length * 0.33, z + 0.05), 0.024)

def sling_mount(S, y, z, side=1):
    torus(S["Trim"], 0.045, 0.014, (side * 0.14, y, z), axis='X', segs=14, minor=7)
    S["Trim"].box((0.05, 0.07, 0.07), (side * 0.14, y, z + 0.05), bevel=0.012)

def wire(S, pts, r=0.022, part="Dark"):
    for a, b in zip(pts, pts[1:]):
        mid = [(a[i] + b[i]) / 2 for i in range(3)]
        L = math.dist(a, b)
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        yaw = math.degrees(math.atan2(dx, dy))
        pit = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        S[part].cyl(r, r, L, mid, axis='Y', segs=8, rot_extra=None)
        S[part].box((r * 1.7, L, r * 1.7), mid, rot=[('X', -pit), ('Z', -yaw)])

def heat_shroud(S, y0, y1, r, holes=6, rows=2, part="Trim"):
    S[part].cyl(r, r, y1 - y0, (0, (y0 + y1) / 2, 0), axis='Y', segs=24)
    for i in range(rows):
        for k in range(holes):
            a = k * math.tau / holes + (i % 2) * math.pi / holes
            y = y0 + (y1 - y0) * (i + 0.5) / rows
            S["Dark"].cyl(r * 0.26, r * 0.26, r * 2.3, (0, y, 0), axis='Z', segs=10,
                          rot_extra=None) if False else None
            S["Dark"].box((0.05, (y1 - y0) / rows * 0.5, r * 0.5), (math.cos(a) * r, y, math.sin(a) * r), rot=[('Y', -math.degrees(a))])
    for y in (y0, y1):
        S[part].cyl(r * 1.08, r * 1.08, 0.04, (0, y, 0), axis='Y', segs=24)

def finish(objs, width=0.007, segments=2, angle=40):
    for o in objs:
        bpy.context.view_layer.objects.active = o
        m = o.modifiers.new("Bevel", 'BEVEL')
        m.width, m.segments, m.limit_method, m.angle_limit = width, segments, 'ANGLE', math.radians(angle)
        m.harden_normals = False
        o.modifiers.new("WN", "WEIGHTED_NORMAL").keep_sharp = True
