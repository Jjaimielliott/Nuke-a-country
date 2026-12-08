import bpy, bmesh, math, random
from mathutils import Vector, Matrix

# ---------------------------------------------------------------- primitives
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

def prism(p, pts, width, x=0.0):
    """extrude a (y, z) polygon along X"""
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
    vs = [[bm.verts.new(pt) for pt in r] for r in rings]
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

def sect(cx, cy, cz, w, h, corner=0.35, n=16, squash_top=1.0, squash_bot=1.0):
    """a cross-section ring in the XZ plane at y=cy. corner 0 = boxy, 1 = ellipse."""
    pts = []
    e = 2.0 / max(corner, 0.02)
    for i in range(n):
        a = i / n * math.tau
        c, s = math.cos(a), math.sin(a)
        x = math.copysign(abs(c) ** (2 / e), c)
        z = math.copysign(abs(s) ** (2 / e), s)
        pts.append((cx + x * w, cy, cz + z * h * (squash_top if z > 0 else squash_bot)))
    return pts

def body(p, sections, n=16, corner=0.35):
    """sections = [(y, halfwidth, halfheight, zoffset[, corner])] tail -> nose"""
    rings = []
    for s in sections:
        y, w, h, z = s[0], s[1], s[2], s[3]
        c = s[4] if len(s) > 4 else corner
        rings.append(sect(0, y, z, w, h, c, n))
    loft(p, rings)

def blade(p, pts3, widths, thick):
    """a tapered blade along a polyline"""
    bm = p.bm
    rings = []
    for i, (pt, w) in enumerate(zip(pts3, widths)):
        a = Vector(pt)
        nxt = Vector(pts3[min(i + 1, len(pts3) - 1)]); prv = Vector(pts3[max(i - 1, 0)])
        d = (nxt - prv).normalized()
        side = d.cross(Vector((0, 0, 1))).normalized()
        if side.length < 0.1: side = Vector((1, 0, 0))
        up = side.cross(d).normalized()
        rings.append([bm.verts.new(a + side * w), bm.verts.new(a + up * thick),
                      bm.verts.new(a - side * w), bm.verts.new(a - up * thick)])
    for ra, rb in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new((ra[k], ra[(k + 1) % 4], rb[(k + 1) % 4], rb[k]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])

def torus(p, R, r, loc, axis='Z', segs=40, minor=12):
    vs = new_verts(p, lambda: p.torus(R, r, (0, 0, 0), segs=segs, minor=minor))
    rot = [('X', 90)] if axis == 'Y' else ([('Y', 90)] if axis == 'X' else None)
    xform(p, vs, rot=rot, loc=loc)

# ---------------------------------------------------------------- components
def crystal(p, base, tip, r, facets=6, twist=0.0):
    """a faceted crystal shard: a prism that tapers to a point (alien ships)"""
    bm = p.bm
    a, b = Vector(base), Vector(tip)
    d = (b - a)
    L = d.length
    if L < 0.01: return
    d = d / L
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 0.1: side = d.cross(Vector((1, 0, 0)))
    side.normalize()
    up = side.cross(d).normalized()
    lower, mid = [], []
    for i in range(facets):
        ang = i / facets * math.tau
        v = side * math.cos(ang) + up * math.sin(ang)
        lower.append(bm.verts.new(a + v * r * 0.65))
        ang2 = ang + twist
        v2 = side * math.cos(ang2) + up * math.sin(ang2)
        mid.append(bm.verts.new(a + d * L * 0.3 + v2 * r))
    apex = bm.verts.new(b)
    for i in range(facets):
        j = (i + 1) % facets
        bm.faces.new((lower[i], lower[j], mid[j], mid[i]))
        bm.faces.new((mid[i], mid[j], apex))
    bm.faces.new(list(reversed(lower)))

def nozzle(S, loc, r, depth, glow=None, segs=26, bell=1.3, dark="Dark", trim="Trim"):
    """engine bell: shroud + rim + glowing disc + bracing"""
    x, y, z = loc
    S[dark].cyl(r * bell, r, depth, (x, y + depth / 2, z), axis='Y', segs=segs)
    S[trim].cyl(r * bell + 0.25, r * bell + 0.25, 0.45, (x, y + depth - 0.25, z), axis='Y', segs=segs)
    S[trim].cyl(r * 1.04, r * 1.04, 0.35, (x, y + 0.35, z), axis='Y', segs=segs)
    S["Glow"].cyl(glow or r * 0.84, (glow or r * 0.84) * 0.75, 0.6, (x, y + 0.2, z), axis='Y', segs=segs)
    for k in range(6):
        a = k * math.tau / 6
        S[trim].box((0.32, depth * 0.85, 0.32), (x + math.cos(a) * (r * bell + 0.22), y + depth / 2, z + math.sin(a) * (r * bell + 0.22)))

def gun_turret(S, loc, r=1.2, barrels=2, length=5.0, up=1.0, yaw=0.0):
    """an armoured ballistic turret: barbette, housing, barrels"""
    x, y, z = loc
    S["Dark"].cyl(r * 1.15, r * 1.05, 0.9, (x, y, z + 0.45 * up), axis='Z', segs=20)
    S["Hull"].box((r * 2.0, r * 2.8, r * 1.7), (x, y + 0.3, z + (1.1 + r * 0.6) * up), rot=[('Z', yaw)], bevel=0.25)
    S["Trim"].box((r * 2.2, 0.5, 0.45), (x, y - r * 1.0, z + (1.1 + r * 1.0) * up), rot=[('Z', yaw)])
    for k in range(barrels):
        off = (k - (barrels - 1) / 2) * r * 0.62
        S["Dark"].cyl(r * 0.2, r * 0.17, length, (x + off, y + r * 1.4 + length / 2, z + (1.1 + r * 0.5) * up), axis='Y', segs=12)
        S["Trim"].cyl(r * 0.26, r * 0.26, 0.5, (x + off, y + r * 1.4 + length * 0.75, z + (1.1 + r * 0.5) * up), axis='Y', segs=12)
    S["Glow"].box((r * 0.9, 0.2, 0.2), (x, y + 0.2, z + (1.1 + r * 1.35) * up))

def mast(S, loc, h=7.0, dishes=2, arms=2):
    x, y, z = loc
    S["Trim"].cyl(0.3, 0.17, h, (x, y, z + h / 2), axis='Z', segs=12)
    for k in range(arms):
        zz = z + h * (0.3 + 0.45 * k / max(arms, 1))
        S["Trim"].box((3.6 - k * 1.0, 0.3, 0.3), (x, y, zz))
        S["Glow"].box((0.3, 0.3, 0.3), (x + (1.8 - k * 0.5), y, zz))
        S["Glow"].box((0.3, 0.3, 0.3), (x - (1.8 - k * 0.5), y, zz))
    for k in range(dishes):
        zz = z + h * (0.55 + 0.33 * k / max(dishes, 1))
        S["Dark"].cyl(1.5 - k * 0.45, 0.22, 0.26, (x, y, zz), axis='Z', segs=20)
    S["Glow"].sphere(0.32, (x, y, z + h), segs=14, rings=8)

def radome(S, loc, r=1.6):
    S["Dark"].sphere(r, loc, scale=(1, 1.15, 0.8), segs=24, rings=12)
    S["Trim"].cyl(r * 0.75, r * 0.75, 0.4, (loc[0], loc[1], loc[2] - r * 0.7), axis='Z', segs=20)

def greeble(S, y0, y1, wfn, z, rows=10, cols=3, seed=1, h=0.45, spread=1.5):
    rng = random.Random(seed)
    for sx in (-1, 1):
        for i in range(rows):
            y = y0 + (y1 - y0) * (i + 0.5) / rows
            w = wfn(y) if callable(wfn) else wfn
            for k in range(cols):
                zz = z + (k - (cols - 1) / 2) * spread
                L = (y1 - y0) / rows * rng.uniform(0.35, 0.8)
                part = "Dark" if rng.random() < 0.65 else "Trim"
                S[part].box((h, L, rng.uniform(0.55, 1.15)), (sx * w, y, zz), bevel=0.06)

def glowline(S, pts, thick=0.22, mirror=True):
    """pts = [(y, z, halfwidth), ...]"""
    for sx in ((-1, 1) if mirror else (1,)):
        for (y0, z0, w0), (y1, z1, w1) in zip(pts, pts[1:]):
            my, mz, mw = (y0 + y1) / 2, (z0 + z1) / 2, (w0 + w1) / 2
            L = math.dist((y0, z0), (y1, z1))
            ang = math.degrees(math.atan2(z1 - z0, y1 - y0))
            S["Glow"].box((thick, L, thick * 1.6), (sx * mw, my, mz), rot=[('X', -ang)])

def hull_windows(S, y0, y1, w, z, count=12, mirror=True):
    for sx in ((-1, 1) if mirror else (1,)):
        for i in range(count):
            y = y0 + (y1 - y0) * i / max(count - 1, 1)
            S["Glow"].box((0.22, 0.55, 0.4), (sx * (w(y) if callable(w) else w), y, z))

def plating(S, y0, y1, wfn, zfn, rows=10, thick=1.2, depth=3.4, part="Dark"):
    """armour belt blocks down both flanks"""
    for sx in (-1, 1):
        for i in range(rows):
            t = (i + 0.5) / rows
            y = y0 + (y1 - y0) * t
            S[part].box((thick, (y1 - y0) / rows * 0.82, depth), (sx * wfn(y), y, zfn(y)), bevel=0.25)

def seam(S, pts3, w=0.35, thick=0.14, part="Trim"):
    """a FLAT panel seam hugging the surface (not a protruding blade)"""
    for (a, b) in zip(pts3, pts3[1:]):
        ax, ay, az = a; bx, by, bz = b
        mx, my, mz = (ax+bx)/2, (ay+by)/2, (az+bz)/2
        L = math.dist((ax,ay,az),(bx,by,bz))
        dy, dz, dx = by-ay, bz-az, bx-ax
        yaw = math.degrees(math.atan2(dx, dy)) if (abs(dx)+abs(dy)) > 1e-6 else 0.0
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy))) if L > 1e-6 else 0.0
        S[part].box((w*2, L, thick), (mx, my, mz), rot=[('X', -pitch), ('Z', -yaw)])

def hug(S, y0, y1, wfn, zfn, n=18, part="Trim", w=0.5, h=0.35, mirror=True, step=0.9):
    """a strip of short boxes laid on a curved hull surface, so it follows the curve"""
    for sx in ((-1, 1) if mirror else (1,)):
        for i in range(n):
            t = (i + 0.5) / n
            y = y0 + (y1 - y0) * t
            L = abs(y1 - y0) / n * step
            S[part].box((w, L, h), (sx * wfn(y) * 0.96, y, zfn(y)), bevel=0.05)

def arc(S, cy, w, h, z0, a0, a1, n=10, part="Trim", size=(0.5, 0.9, 0.3), corner=0.6, inset=0.94):
    """a rib wrapping one cross-section of the hull, from angle a0 to a1 (radians)"""
    e = 2.0 / max(corner, 0.02)
    for i in range(n):
        a = a0 + (a1 - a0) * i / (n - 1)
        c, s_ = math.cos(a), math.sin(a)
        x = math.copysign(abs(c) ** (2 / e), c) * w * inset
        z = math.copysign(abs(s_) ** (2 / e), s_) * h * inset
        S[part].box(size, (x, cy, z0 + z), rot=[('Y', -math.degrees(a))], bevel=0.05)

def shell_plate(p, y0, y1, wfn, hfn, zfn, a0, a1, thick=0.5, out=0.0, n=14, m=5, corner=0.6, taper=0.0):
    """A curved armour plate: an arc of the hull section (a0..a1) swept from y0 to y1,
    given real thickness and lifted `out` above the surface. Reads as overlapping scales."""
    e = 2.0 / max(corner, 0.02)
    def surf(y, a, extra):
        c, s_ = math.cos(a), math.sin(a)
        x = math.copysign(abs(c) ** (2 / e), c) * (wfn(y) + extra)
        z = math.copysign(abs(s_) ** (2 / e), s_) * (hfn(y) + extra)
        return (x, y, zfn(y) + z)
    outer, inner = [], []
    for j in range(m):
        ty = j / (m - 1)
        y = y0 + (y1 - y0) * ty
        shrink = taper * ty
        aa0 = a0 + (a1 - a0) * 0.5 * shrink
        aa1 = a1 - (a1 - a0) * 0.5 * shrink
        outer.append([surf(y, aa0 + (aa1 - aa0) * i / (n - 1), out + thick) for i in range(n)])
        inner.append([surf(y, aa0 + (aa1 - aa0) * i / (n - 1), out) for i in range(n)])
    bm = p.bm
    vo = [[bm.verts.new(q) for q in r] for r in outer]
    vi = [[bm.verts.new(q) for q in r] for r in inner]
    def quad(a, b, c, d):
        try: bm.faces.new((a, b, c, d))
        except ValueError: pass
    for j in range(m - 1):
        for i in range(n - 1):
            quad(vo[j][i], vo[j][i + 1], vo[j + 1][i + 1], vo[j + 1][i])
            quad(vi[j][i + 1], vi[j][i], vi[j + 1][i], vi[j + 1][i + 1])
        quad(vo[j][0], vi[j][0], vi[j + 1][0], vo[j + 1][0])
        quad(vi[j][n - 1], vo[j][n - 1], vo[j + 1][n - 1], vi[j + 1][n - 1])
    for i in range(n - 1):
        quad(vi[0][i], vi[0][i + 1], vo[0][i + 1], vo[0][i])
        quad(vo[m - 1][i], vo[m - 1][i + 1], vi[m - 1][i + 1], vi[m - 1][i])

def plate_edge(S, y, wfn, hfn, zfn, a0, a1, out, n=14, corner=0.6, part="Trim", size=(0.42, 0.9, 0.42)):
    """a crisp rim following the lip of a plate"""
    e = 2.0 / max(corner, 0.02)
    for i in range(n):
        a = a0 + (a1 - a0) * i / (n - 1)
        c, s_ = math.cos(a), math.sin(a)
        x = math.copysign(abs(c) ** (2 / e), c) * (wfn(y) + out)
        z = math.copysign(abs(s_) ** (2 / e), s_) * (hfn(y) + out)
        S[part].box(size, (x, y, zfn(y) + z), rot=[('Y', -math.degrees(a))], bevel=0.04)

def finish(objs, width=0.05, segments=2, angle=38):
    for o in objs:
        bpy.context.view_layer.objects.active = o
        m = o.modifiers.new("Bevel", 'BEVEL')
        m.width, m.segments, m.limit_method, m.angle_limit = width, segments, 'ANGLE', math.radians(angle)
        m.harden_normals = False
