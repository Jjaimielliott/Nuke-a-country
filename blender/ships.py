import bpy, bmesh, math, json, random
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open("/tmp/nuke_lib.py").read())
exec(open("/tmp/gen2/lib2.py").read())

out, SHIPS = {}, {}

def build(name, fn, bevel=0.05, smooth=("Hull", "Glow")):
    c = coll("Alien_" + name)
    S = {k: Piece() for k in ("Hull", "Trim", "Dark", "Glow")}
    fn(S)
    objs = [S[k].build(c, "Alien_%s_%s" % (name, k), k, smooth=k in smooth) for k in S]
    finish(objs, bevel, 2)
    SHIPS[name] = c

# =====================================================================
#  ALIEN FACTION - organic, curved, crystal spines, plasma lances
#  (Hull = shell, Trim = gold ribs, Dark = underplate, Glow = plasma)
# =====================================================================

def alien_shell(S, sections, n=24):
    """smooth organic body"""
    body(S["Hull"], sections, n=n)

def spine_row(S, pts, r0, r1, part="Glow"):
    """a row of crystal shards growing out along a path, shrinking"""
    for i, (x, y, z, dx, dy, dz, t) in enumerate(pts):
        r = r0 + (r1 - r0) * t
        crystal(S[part], (x, y, z), (x + dx, y + dy, z + dz), r, facets=6, twist=0.25)

def gold_rib(S, pts3, w0, w1, thick=0.3):
    """flat gold seam following the surface"""
    seam(S, pts3, w=(w0 + w1) / 2, thick=thick * 0.6)

# ---- 1) REAVER: the exotic hive warship - bow hooks, crystal cluster,
#      belly spikes, swept anti-grav fins, rear plasma lance
def reaver(S):
    # flattened biomechanical body: wide, low, teardrop, nose at +Y
    alien_shell(S, [
        (-34, 1.6, 1.2, 0, 0.9), (-30, 4.6, 3.0, 0.2, 0.8), (-24, 7.2, 4.2, 0.4, 0.72),
        (-16, 9.2, 5.0, 0.6, 0.66), (-8, 10.0, 5.2, 0.6, 0.64), (0, 9.6, 4.9, 0.5, 0.64),
        (8, 8.4, 4.3, 0.3, 0.66), (16, 6.6, 3.3, 0, 0.68), (23, 4.4, 2.2, -0.6, 0.74),
        (29, 2.3, 1.2, -1.2, 0.84), (33, 0.5, 0.3, -1.6, 0.95),
    ], n=28)
    # ---- layered plate shells over the back, each overlapping the one behind
    for i in range(7):
        f = i / 6
        y = -22 + i * 7.0
        w = 9.8 - abs(y + 6) * 0.1
        S["Hull"].sphere(w, (0, y, 1.6), scale=(1.0, 0.46, 0.5), segs=30, rings=15)
        S["Dark"].sphere(w * 0.9, (0, y - 3.2, 1.4), scale=(1.0, 0.22, 0.5), segs=28, rings=13)
        # gold edge tracing the front lip of each plate + the plasma seam behind it
        arc(S, y + 2.9, w, w * 0.47, 1.6, 0.30, math.pi - 0.30, n=16, size=(0.5, 0.95, 0.5), corner=0.5, inset=0.99)
        arc(S, y - 3.1, w * 0.95, w * 0.45, 1.5, 0.45, math.pi - 0.45, n=14, part="Glow", size=(0.34, 0.7, 0.34), corner=0.5, inset=0.99)
    # ---- dorsal crystal cluster (the hive core): tall shards, varied, tilted
    cluster = [(0.0, 10, 13.5, 0.0, -3.5, 2.0), (-2.6, 7, 10.5, -1.6, -3.0, 1.6),
               (2.8, 7.5, 11.0, 1.7, -3.2, 1.5), (-1.4, 3.5, 8.0, -1.0, -2.6, 1.2),
               (1.6, 3.0, 8.5, 1.1, -2.4, 1.3), (0.0, 13.5, 8.5, 0.2, -2.0, 1.1),
               (-3.4, 12, 6.5, -1.9, -1.6, 0.9), (3.6, 11.5, 6.8, 2.0, -1.8, 0.95)]
    for (x, y, h, dx, dy, r) in cluster:
        crystal(S["Glow"], (x, y, 3.2), (x + dx, y + dy, 3.2 + h), r, facets=6, twist=0.3)
        crystal(S["Trim"], (x, y, 3.0), (x + dx * 0.35, y + dy * 0.35, 3.0 + h * 0.3), r * 1.25, facets=6)
    # ---- the four big bow hooks: crescents curving forward, glowing inner edge
    for sx in (-1, 1):
        for k, (z0, zdrop, out, reach, wid, th) in enumerate((
                (3.4, 3.0, 9.5, 48, 3.4, 1.5),     # upper hook, sweeping up and out
                (-3.0, -5.5, 7.0, 42, 2.8, 1.25),  # lower hook, sweeping down and out
        )):
            pts, widths = [], []
            for m in range(7):
                tt = m / 6
                # curve out then hook back in toward the centreline
                x = sx * (4.0 + out * math.sin(tt * 1.75) - out * 0.42 * tt * tt)
                y = 12 + (reach - 12) * (0.25 * tt + 0.75 * tt ** 0.8)
                z = z0 + zdrop * (tt ** 1.6)
                pts.append((x, y, z))
                widths.append(wid * (1 - 0.92 * tt ** 1.5) + 0.2)
            blade(S["Hull"], pts, widths, th)
            # gold spine + plasma conduit running the length of the hook
            for m in range(6):
                px, py, pz = pts[m]
                nx, ny, nz = pts[m + 1]
                L = math.dist((px, py, pz), (nx, ny, nz))
                yaw = math.degrees(math.atan2(nx - px, ny - py))
                pit = math.degrees(math.atan2(nz - pz, math.hypot(nx - px, ny - py)))
                S["Glow"].box((0.42, L, 0.42), ((px + nx) / 2, (py + ny) / 2, (pz + nz) / 2 + th * 0.72),
                              rot=[('X', -pit), ('Z', -yaw)])
                S["Trim"].box((widths[m] * 1.5, L, 0.3), ((px + nx) / 2, (py + ny) / 2, (pz + nz) / 2 - th * 0.75),
                              rot=[('X', -pit), ('Z', -yaw)])
            # a crystal tip on the end of each hook
            crystal(S["Glow"], pts[-2], (pts[-1][0] * 0.82, pts[-1][1] + 4.5, pts[-1][2] + zdrop * 0.2), 0.9 - k * 0.15, facets=6)
    # ---- belly spikes: a row of downward cones, biggest amidships
    for i in range(7):
        f = i / 6
        y = 18 - i * 5.5
        r = 0.9 + 0.8 * math.sin(f * math.pi)
        h = 3.5 + 4.0 * math.sin(f * math.pi)
        crystal(S["Glow"], (0, y, -3.4), (0, y - 1.0, -3.4 - h), r, facets=6, twist=0.2)
        crystal(S["Trim"], (0, y, -3.0), (0, y - 0.4, -3.0 - h * 0.34), r * 1.3, facets=6)
    for sx in (-1, 1):
        for i in range(4):
            y = 11 - i * 7
            crystal(S["Glow"], (sx * 4.2, y, -2.8), (sx * 5.2, y - 0.8, -2.8 - (2.6 + 2.0 * math.sin(i / 3 * math.pi))), 0.8, facets=5)
        # ---- swept anti-gravity fins along the flanks (crescents)
        for k, (y0, span, drop, zb) in enumerate(((-1, 19, -4.0, 0.5), (-13, 16, -2.5, -1.5), (-24, 12, -1.5, 0.5))):
            w = 9.6 - abs(y0 + 6) * 0.1
            pts = [(sx * (w * 0.75 + span * 0.46 * tt), y0 - span * 0.55 * tt, zb + drop * tt * tt) for tt in (0, 0.35, 0.7, 1.0)]
            blade(S["Hull"], pts, [2.8 - k * 0.4, 2.1 - k * 0.3, 1.2 - k * 0.2, 0.15], 0.7)
            for m in range(3):
                px, py, pz = pts[m]; nx, ny, nz = pts[m + 1]
                L = math.dist((px, py, pz), (nx, ny, nz))
                yaw = math.degrees(math.atan2(nx - px, ny - py))
                pit = math.degrees(math.atan2(nz - pz, math.hypot(nx - px, ny - py)))
                S["Glow"].box((0.34, L, 0.34), ((px + nx) / 2, (py + ny) / 2, (pz + nz) / 2 + 0.55), rot=[('X', -pit), ('Z', -yaw)])
        # flank plating ribs that wrap the section
        for i in range(5):
            y = -22 + i * 11.0
            w = 9.6 - abs(y + 6) * 0.1
            S["Glow"].box((0.3, 7.0, 0.5), (sx * w * 0.99, y, 0.6))
        # plasma vents in the flanks
        for k in range(4):
            y = -14 + k * 8
            w = 9.5 - abs(y + 6) * 0.1
            S["Dark"].cyl(1.5, 1.2, 2.2, (sx * (w - 0.8), y, -1.2), axis='X', segs=20)
            S["Glow"].cyl(1.0, 0.9, 0.5, (sx * (w + 0.6), y, -1.2), axis='X', segs=18)
    # ---- rear plasma lance: emitter rings and a long glowing beam spike
    S["Dark"].cyl(3.0, 2.0, 10, (0, -31, 0.4), axis='Y', segs=28)
    for k in range(5):
        torus(S["Trim"], 2.6 - k * 0.22, 0.3, (0, -28 - k * 2.2, 0.4), axis='Y', segs=34, minor=10)
    S["Glow"].cyl(1.7, 1.5, 3.0, (0, -37.5, 0.4), axis='Y', segs=26)
    S["Glow"].cyl(1.3, 0.12, 12.0, (0, -45, 0.4), axis='Y', segs=22)
    for sx in (-1, 1):
        # outboard plasma conduits feeding the lance
        S["Dark"].cyl(1.5, 1.1, 14, (sx * 5.0, -26, -0.6), axis='Y', segs=22)
        S["Glow"].cyl(1.0, 0.9, 0.6, (sx * 5.0, -33.4, -0.6), axis='Y', segs=18)
        crystal(S["Glow"], (sx * 5.2, -20, 1.4), (sx * 7.0, -30, 4.0), 0.8, facets=5)
    # ---- belly reactor eye
    S["Dark"].sphere(5.6, (0, -4, -3.0), scale=(1.0, 1.9, 0.5), segs=34, rings=17)
    S["Glow"].sphere(2.9, (0, -3, -5.8), segs=34, rings=18)
    torus(S["Trim"], 3.4, 0.36, (0, -3, -5.6), segs=44, minor=12)
    for k in range(10):
        a = k * math.tau / 10
        crystal(S["Trim"], (math.cos(a) * 3.7, -3 + math.sin(a) * 3.7, -4.6), (math.cos(a) * 4.5, -3 + math.sin(a) * 4.5, -7.2), 0.4, facets=5)
    # ---- forward sensor eye between the hooks
    S["Glow"].sphere(1.8, (0, 24, 0.9), scale=(1.8, 1.1, 0.7), segs=28, rings=14)
    arc(S, 23, 3.0, 2.0, 0.9, 0.35, math.pi - 0.35, n=9, size=(0.55, 1.1, 0.3))
    # a few inset panels only - the plates should read clean
    for sx in (-1, 1):
        for i in range(4):
            y = -16 + i * 10
            w = 9.5 - abs(y + 6) * 0.1
            S["Dark"].box((0.5, 5.5, 2.0), (sx * w * 0.96, y, -1.6), bevel=0.2)

# ---- 2) BLADE: a fast alien dart, swept crystal wings
def blade_ship(S):
    alien_shell(S, [
        (-26, 3.4, 2.1, 0, 0.7), (-20, 4.8, 3.0, 0, 0.62), (-10, 5.6, 3.4, 0.1, 0.58),
        (0, 5.2, 3.1, -0.2, 0.55), (10, 4.2, 2.4, -0.6, 0.58), (20, 2.9, 1.6, -1.2, 0.62),
        (28, 1.6, 0.9, -1.8, 0.7), (34, 0.4, 0.25, -2.2, 0.9),
    ], n=22)
    # command blister
    S["Dark"].sphere(2.5, (0, 17, 1.9), scale=(0.8, 2.6, 0.6), segs=28, rings=14)
    S["Glow"].sphere(2.0, (0, 18, 2.2), scale=(0.75, 2.4, 0.5), segs=28, rings=14)
    arc(S, 20, 2.5, 2.3, 1.6, 0.3, math.pi - 0.3, n=9, size=(0.5, 1.0, 0.28))
    # swept crystal wings
    for sx in (-1, 1):
        rings = []
        for i in range(11):
            t = i / 10
            x = sx * (4.2 + 20 * t)
            y = -1 - 19 * t * t
            halfL = 14.5 * (1 - 0.74 * t)
            th = 1.5 * (1 - 0.72 * t)
            rings.append([(x, y + halfL, th * 0.4), (x, y - halfL, th * 0.6), (x, y - halfL, -th * 0.6), (x, y + halfL, -th * 0.4)])
        loft(S["Hull"], rings)
        for i in range(9):
            t = i / 9
            x = sx * (5.5 + 19 * t)
            yle = -1 - 19 * t * t + 14.5 * (1 - 0.74 * t)
            S["Glow"].box((2.1, 0.42, 0.36), (x, yle - 0.4, 0.2))
            S["Trim"].box((1.9, 6.0 + 3 * t, 0.22), (x, yle - 4 - 1.5 * t, 0.42))
            crystal(S["Glow"], (x, yle - 13 * (1 - 0.6 * t), -0.3), (x, yle - 17 * (1 - 0.6 * t), -1.2 - t), 0.55, facets=5)
        # wing pods
        for k, (ox, oy) in enumerate(((11, -3), (18, -11))):
            S["Dark"].cyl(1.35 - k * 0.3, 1.0 - k * 0.25, 7.5 - k * 2, (sx * ox, oy, -1.4), axis='Y', segs=22)
            torus(S["Trim"], 1.45 - k * 0.3, 0.2, (sx * ox, oy + 1.5, -1.4), axis='Y', segs=26, minor=9)
            S["Glow"].cyl(0.9 - k * 0.2, 0.7, 0.45, (sx * ox, oy - 3.6 + k, -1.4), axis='Y', segs=16)
        # canted tail crystals
        crystal(S["Glow"], (sx * 5.0, -22, 2.5), (sx * 8.5, -30, 11.5), 1.5, facets=6, twist=0.3)

        nozzle(S, (sx * 4.0, -26.5, 0.4), 2.1, 3.0, segs=24)
    nozzle(S, (0, -26.5, 0.4), 2.6, 3.4, segs=28)
    # lance
    S["Dark"].cyl(1.1, 0.6, 8, (0, 26, -1.6), axis='Y', segs=18)
    S["Glow"].cyl(0.6, 0.22, 3.2, (0, 31.5, -1.6), axis='Y', segs=18)
    glowline(S, [(-22, 1.8, 4.5), (0, 2.5, 5.0), (22, 1.4, 2.4)], thick=0.26)
    glowline(S, [(-20, -2.0, 4.8), (10, -2.0, 3.6)], thick=0.2)
    greeble(S, -20, 18, 5.2, 0.2, rows=9, cols=2, seed=22)

# ---- 3) BLOOM: an alien crystal-bloom mothership (ring of petals + core)
def bloom(S):
    alien_shell(S, [
        (-30, 3.0, 2.6, 0, 0.8), (-24, 6.2, 5.4, 0, 0.72), (-14, 8.6, 7.4, 0.2, 0.68),
        (-4, 9.4, 8.0, 0.3, 0.68), (6, 8.4, 7.0, 0.2, 0.7), (16, 6.2, 5.0, -0.3, 0.72),
        (24, 3.8, 2.9, -1.0, 0.78), (30, 1.6, 1.2, -1.6, 0.88), (34, 0.4, 0.3, -2.0, 0.95),
    ], n=26)
    # the bloom: 7 curved petals opening at the bow
    for k in range(7):
        a = k * math.tau / 7 + math.pi / 14
        cx, cz = math.cos(a), math.sin(a)
        # a broad curved petal: loft rings that widen then taper, curling outward
        rings = []
        for m in range(7):
            tt = m / 6
            rad = 3.4 + 10.6 * tt
            yy = 14 + 22 * tt - 3.5 * tt * tt
            halfw = (3.2 + 2.6 * math.sin(tt * math.pi)) * (1 - 0.55 * tt * tt)
            th = 1.5 * (1 - 0.72 * tt) + 0.2
            px, pz = cx * rad, cz * rad + 0.5
            tx, tz = -cz, cx   # tangent around the ring
            rings.append([(px + tx * halfw, yy, pz + tz * halfw),
                          (px + tx * halfw * 0.75, yy - th * 0.6, pz + tz * halfw * 0.75),
                          (px - tx * halfw, yy, pz - tz * halfw),
                          (px + tx * halfw * 0.75, yy + th, pz + tz * halfw * 0.75)])
        loft(S["Hull"], rings)
        # glowing inner edge + gold spine of the petal, hugging the surface
        for m in range(6):
            tt = m / 5
            rad = 3.4 + 10.6 * tt
            yy = 14 + 22 * tt - 3.5 * tt * tt
            S["Glow"].box((0.5, 4.2 * (1 - 0.4 * tt), 0.32), (cx * rad * 0.97, yy, cz * rad * 0.97 + 0.5), rot=[('Z', math.degrees(a))])

        crystal(S["Glow"], (cx * 11.5, 31, cz * 11.5 + 0.5), (cx * 15.0, 38, cz * 15.0 + 0.5), 1.0, facets=6, twist=0.2)
    # the core the petals surround
    S["Glow"].sphere(3.6, (0, 20, 0.5), segs=36, rings=20)
    torus(S["Trim"], 4.4, 0.4, (0, 20, 0.5), axis='Y', segs=48, minor=13)
    torus(S["Trim"], 5.6, 0.3, (0, 17.5, 0.5), axis='Y', segs=48, minor=11)
    # body ribs and crystal clusters
    for i in range(9):
        y = -24 + i * 5.6
        w = 8.8 - abs(y + 6) * 0.1
        arc(S, y + 1.0, w + 0.3, (w + 0.3) * 0.88, 0.3, 0.0, math.pi, n=13, size=(0.6, 1.3, 0.32))
        if i % 2 == 0:
            crystal(S["Glow"], (0, y, w * 0.9), (0, y - 2, w * 0.9 + 5.5), 1.2, facets=6, twist=0.3)
    for sx in (-1, 1):
        for k in range(4):
            y = -18 + k * 8
            w = 8.6 - abs(y + 4) * 0.1
            crystal(S["Glow"], (sx * w, y, 0.4), (sx * (w + 5.0), y - 4.0, -1.2), 1.0, facets=6)
            S["Dark"].cyl(1.5, 1.2, 2.4, (sx * (w - 0.6), y + 3.5, -2.0), axis='X', segs=18)
            S["Glow"].cyl(1.0, 0.9, 0.5, (sx * (w + 0.8), y + 3.5, -2.0), axis='X', segs=16)
        # engine prong + gold fin
        S["Dark"].cyl(2.4, 1.5, 9, (sx * 5.2, -27, 0.2), axis='Y', segs=24)
        S["Glow"].cyl(1.6, 1.2, 0.7, (sx * 5.2, -31.6, 0.2), axis='Y', segs=20)
        blade(S["Hull"], [(sx * 7.5, -16, 1.0), (sx * 11.0, -24, 5.0), (sx * 12.0, -30, 9.0)], [4.5, 3.0, 0.5], 0.9)
    nozzle(S, (0, -31, 0.2), 3.0, 3.6, segs=30)
    # belly plating
    S["Dark"].sphere(7.0, (0, -4, -5.0), scale=(1.0, 2.1, 0.45), segs=32, rings=16)
    hug(S, -24, 14, lambda y: 8.9 - abs(y + 6) * 0.11, lambda y: 1.0, n=18, part="Glow", w=0.32, h=0.32)
    hug(S, -22, 10, lambda y: 8.4 - abs(y + 6) * 0.11, lambda y: -4.0, n=14, part="Trim", w=0.5, h=0.4)
    greeble(S, -24, 12, 7.8, 0.2, rows=11, cols=3, seed=66)

# =====================================================================
#  MILITARY FACTION - angular grey battleships, big ballistic guns,
#  stacked superstructure, blue engine banks
# =====================================================================

def mil_hull(S, sections, n=14):
    body(S["Hull"], sections, n=n)

def deck_block(S, y, L, w, h, z, windows=True):
    S["Hull"].box((w * 2, L, h), (0, y, z), bevel=0.35)
    S["Trim"].box((w * 2 + 0.4, 0.6, 0.45), (0, y - L / 2 + 0.7, z + h / 2))
    S["Trim"].box((w * 2 + 0.4, 0.6, 0.45), (0, y + L / 2 - 0.7, z + h / 2))
    if windows:
        S["Glow"].box((w * 2 * 0.8, 0.35, 0.8), (0, y + L / 2 - 0.3, z + h * 0.1))

def armour_belt(S, y0, y1, wfn, z, rows, depth=4.0, thick=1.3):
    for sx in (-1, 1):
        for i in range(rows):
            t = (i + 0.5) / rows
            y = y0 + (y1 - y0) * t
            w = wfn(y)
            S["Dark"].box((thick, (y1 - y0) / rows * 0.84, depth), (sx * w, y, z), bevel=0.3)
            S["Trim"].box((0.55, (y1 - y0) / rows * 0.7, 0.8), (sx * (w + 0.75), y, z + depth * 0.35))

def mac_gun(S, x, y, z, length=34, r=1.5):
    """the long spinal cannon: barrel, bracing rings, muzzle"""
    S["Dark"].cyl(r, r * 0.86, length, (x, y, z), axis='Y', segs=22)
    for k in range(5):
        yy = y - length / 2 + 3 + k * (length - 7) / 4
        S["Trim"].cyl(r * 1.1, r * 1.1, 0.45, (x, yy, z), axis='Y', segs=22)
    S["Trim"].cyl(r * 1.35, r * 1.1, 1.6, (x, y + length / 2 - 0.6, z), axis='Y', segs=22)
    S["Glow"].cyl(r * 0.6, r * 0.5, 0.5, (x, y + length / 2 + 0.3, z), axis='Y', segs=20)

# ---- 4) CRUISER: the main battleship (spinal guns, tall bridge tower)
def cruiser(S):
    mil_hull(S, [
        (-34, 5.4, 4.2, -0.4, 0.22), (-29, 8.0, 5.6, 0, 0.2), (-20, 9.0, 6.2, 0.3, 0.18),
        (-8, 9.4, 6.4, 0.4, 0.18), (4, 8.6, 5.8, 0.3, 0.2), (14, 7.0, 4.6, 0, 0.22),
        (22, 5.2, 3.4, -0.6, 0.25), (29, 3.2, 2.0, -1.4, 0.3), (34, 1.0, 0.7, -2.0, 0.45),
    ], n=14)
    # prow: three spinal gun barrels over an armoured bow
    S["Hull"].box((11, 16, 4.6), (0, 24, 1.4), bevel=0.5)
    S["Dark"].box((9, 8, 3.2), (0, 20, 4.6), bevel=0.4)
    for i, (dx, dz) in enumerate(((-2.6, 7.0), (2.6, 7.0), (0, 3.6))):
        mac_gun(S, dx, 26, dz, 30 - i * 2, 1.4 - i * 0.1)
    S["Trim"].box((10, 3.0, 1.0), (0, 14, 6.4), bevel=0.2)
    # superstructure: stacked decks, bridge, funnels, masts
    deck_block(S, -8, 22, 4.6, 3.0, 7.6)
    deck_block(S, -4, 15, 3.8, 2.6, 11.4)
    deck_block(S, -2, 9, 3.0, 2.2, 15.0)
    S["Dark"].box((5.0, 6.0, 2.0), (0, 0, 17.6), bevel=0.3)
    S["Glow"].box((5.1, 0.4, 1.1), (0, 2.6, 17.8))
    for sx in (-1, 1):
        S["Dark"].box((2.4, 5.0, 4.0), (sx * 3.4, -16, 10.4), bevel=0.3)   # funnels
        S["Glow"].box((1.6, 2.6, 0.3), (sx * 3.4, -16, 12.5))
        mast(S, (sx * 2.6, -22, 9.2), 5.5, 1, 2)
        for k in range(4):
            S["Trim"].box((0.4, 2.6, 2.6), (sx * 5.2, -6 + k * 7, 9.6), rot=[('Y', 28)])
    mast(S, (0, -5, 18.8), 6.0, 2, 2)
    radome(S, (0, -11, 13.0), 1.9)
    # broadside gun turrets + point defence
    for sx in (-1, 1):
        gun_turret(S, (sx * 6.4, 8, 5.0), 1.6, 3, 9.0)
        gun_turret(S, (sx * 7.0, -12, 4.6), 1.5, 3, 8.0, yaw=180)
        gun_turret(S, (sx * 7.6, -24, 4.0), 1.1, 2, 4.5, yaw=180)
        for k in range(5):
            gun_turret(S, (sx * 8.6, -20 + k * 10, 1.0), 0.6, 2, 2.4)
    # missile cells in the deck
    for r in range(3):
        for c in range(6):
            S["Dark"].box((1.4, 1.4, 0.5), (-7.5 + c * 3.0, 8 + r * 3.0, 6.3), bevel=0.1)
            S["Glow"].box((0.95, 0.95, 0.25), (-7.5 + c * 3.0, 8 + r * 3.0, 6.55))
    # hangar bays + armour
    armour_belt(S, -30, 24, lambda y: 8.8 - abs(y + 4) * 0.06, 0.4, 12)
    for sx in (-1, 1):
        for k in range(3):
            S["Glow"].box((0.3, 7.0, 2.0), (sx * 9.4, -18 + k * 14, -2.0))
    hull_windows(S, -26, 16, lambda y: 9.0 - abs(y + 4) * 0.06, 2.8, 16)
    glowline(S, [(-30, 0.4, 9.4), (0, 0.4, 9.9), (22, -0.8, 6.2)], thick=0.26)
    # engine bank: stepped square blocks with big blue faces
    S["Dark"].box((17, 5.0, 10.0), (0, -31.5, 1.6), bevel=0.5)
    for i, (dx, dz, sz) in enumerate(((-5.4, 0.4, 4.2), (0, 0.4, 4.6), (5.4, 0.4, 4.2), (-2.8, 5.0, 3.4), (2.8, 5.0, 3.4))):
        S["Dark"].box((sz, 5.5, sz), (dx, -35.0, dz), bevel=0.35)
        S["Trim"].box((sz + 0.4, 0.6, sz + 0.4), (dx, -33.0, dz))
        S["Glow"].box((sz * 0.78, 0.7, sz * 0.78), (dx, -37.6, dz))
        S["Trim"].box((sz + 0.3, 0.5, sz + 0.3), (dx, -37.2, dz))
    greeble(S, -28, 20, lambda y: 8.9 - abs(y + 4) * 0.06, 0.4, rows=14, cols=3, seed=77)

# ---- 5) TWINPRONG: twin-hull assault frigate (catamaran, drop bay)
def twinprong(S):
    # bridging deck
    S["Hull"].box((19, 27, 2.8), (0, -2, 0), bevel=0.8)
    S["Trim"].box((20, 3.0, 0.6), (0, 9, 1.6), bevel=0.2)
    S["Dark"].box((14, 17, 1.4), (0, -4, -1.8), bevel=0.3)
    S["Glow"].box((11, 0.5, 0.5), (0, 6.0, -2.1))
    for sx in (-1, 1):
        rings = [sect(sx * 10.5, y, z, w, h, 0.22, 14) for (y, w, h, z) in
                 [(-28, 2.2, 2.0, 0), (-24, 3.6, 3.2, 0), (-14, 4.2, 3.6, 0.2),
                  (-2, 4.2, 3.5, 0.3), (10, 3.6, 2.9, 0.2), (20, 2.5, 2.0, -0.2),
                  (28, 1.4, 1.1, -0.7), (33, 0.4, 0.3, -1.0)]]
        loft(S["Hull"], rings)
        # armoured cockpit
        S["Dark"].box((3.6, 7.0, 2.6), (sx * 10.5, 22, 1.0), bevel=0.5)
        S["Glow"].box((3.0, 0.4, 1.1), (sx * 10.5, 25.4, 1.2))
        # spinal gun on each hull
        mac_gun(S, sx * 10.5, 22, 3.6, 24, 1.1)
        # dorsal plating, intakes, hardpoints
        for i in range(8):
            y = -22 + i * 6
            S["Trim"].box((2.4, 3.2, 0.6), (sx * 10.5, y, 3.6), bevel=0.2)
            S["Dark"].box((1.1, 4.2, 2.4), (sx * (10.5 + 3.8), y, 0.2), bevel=0.25)
            S["Glow"].box((0.3, 2.8, 0.3), (sx * (10.5 + 4.4), y, 0.2))
        gun_turret(S, (sx * 10.5, 4, 4.2), 1.1, 2, 4.6)
        gun_turret(S, (sx * 10.5, -14, 4.2), 1.1, 2, 4.6, yaw=180)
        gun_turret(S, (sx * 10.5, 14, -2.8), 0.9, 2, 3.8, up=-1)
        # skids
        S["Dark"].box((1.0, 17, 1.0), (sx * 10.5, -4, -4.2), bevel=0.3)
        for y in (-10, 2):
            S["Trim"].box((0.7, 0.9, 2.6), (sx * 10.5, y, -2.8))
        nozzle(S, (sx * 10.5, -29.5, 0.2), 2.6, 3.4, segs=26)
        nozzle(S, (sx * 10.5, -27.5, 4.2), 1.2, 2.0, segs=20)
        greeble(S, -22, 18, 4.2, 0.2, rows=9, cols=2, seed=33 + sx)
    # command module + drop bay
    deck_block(S, -6, 9, 4.5, 3.4, 2.8)
    S["Dark"].box((6.5, 5.5, 2.2), (0, -8, 5.4), bevel=0.4)
    mast(S, (0, -10, 6.6), 6.0, 2, 2)
    radome(S, (0, -1, 5.0), 1.5)
    for sx in (-1, 1):
        S["Dark"].cyl(1.9, 1.7, 11, (sx * 4.5, -4, -3.8), axis='Y', segs=20)
        S["Trim"].box((1.1, 1.3, 4.0), (sx * 4.5, 0.5, -3.8), bevel=0.2)
        S["Glow"].box((0.42, 6.5, 0.3), (sx * 6.2, -4, -3.8))

# ---- 6) PYRAMID: black stealth wedge destroyer
def pyramid(S):
    mil_hull(S, [
        (-30, 12.5, 4.6, 0, 0.1), (-24, 12.0, 5.0, 0.2, 0.1), (-14, 10.6, 5.0, 0.4, 0.09),
        (-2, 9.0, 4.6, 0.4, 0.09), (10, 6.8, 3.8, 0.2, 0.09), (20, 4.5, 2.6, -0.2, 0.1),
        (28, 2.5, 1.5, -0.8, 0.13), (34, 0.7, 0.45, -1.4, 0.22),
    ], n=12)
    for i, (y, w, h, z) in enumerate([(-22, 7.8, 2.4, 5.6), (-12, 6.2, 2.2, 7.4), (-3, 4.5, 2.0, 9.0), (4, 2.7, 1.6, 10.3)]):
        prism(S["Hull"], [(y - 7, z - h), (y + 7, z - h), (y + 5, z + h), (y - 5, z + h)], w * 2)
        S["Trim"].box((w * 2 + 0.4, 0.6, 0.4), (0, y + 5, z + h))
        S["Glow"].box((w * 1.2, 0.35, 0.3), (0, y - 5.5, z + h - 0.2))
    glowline(S, [(-29, 1.0, 12.3), (-14, 1.4, 10.5), (2, 1.2, 8.7), (18, 0.4, 4.9), (30, -0.6, 2.0)], thick=0.3)
    glowline(S, [(-29, -3.6, 11.5), (-6, -3.6, 8.5), (16, -2.8, 4.3)], thick=0.24)
    for sx in (-1, 1):
        for i in range(10):
            t = i / 9
            y = -27 + t * 52
            w = 12.2 - t * 10.0
            S["Dark"].box((1.1, 4.6 - t * 1.5, 3.2 - t * 1.6), (sx * w, y, 0.6), rot=[('Y', -20 * sx)], bevel=0.3)
            S["Trim"].box((0.5, 3.0, 0.7), (sx * (w + 0.7), y, 2.0 - t))
        for k in range(3):
            S["Glow"].box((0.3, 5.0, 0.5), (sx * (11.4 - k * 1.6), -18 + k * 9, -1.2))
        gun_turret(S, (sx * 5.5, 8, 6.2), 1.3, 2, 6.0)
        gun_turret(S, (sx * 8.0, -16, 6.0), 1.5, 3, 7.0, yaw=180)
        for k in range(4):
            gun_turret(S, (sx * 10.0, -22 + k * 11, 1.4), 0.6, 2, 2.4)
    mac_gun(S, 0, 26, -0.6, 32, 1.5)
    S["Dark"].box((5.4, 15, 3.2), (0, 22, -1.6), bevel=0.8)
    mast(S, (0, -26, 7.4), 7.5, 3, 2)
    # stern thruster bank
    S["Dark"].box((23, 5.0, 8.0), (0, -31, 0.8), bevel=0.6)
    for i in range(5):
        x = (i - 2) * 4.5
        S["Dark"].box((3.5, 2.0, 4.0), (x, -33.6, 0.8), bevel=0.3)
        S["Glow"].box((2.7, 0.5, 3.0), (x, -34.6, 0.8))
        S["Trim"].box((4.1, 0.5, 4.5), (x, -32.4, 0.8))
    hull_windows(S, -24, 12, lambda y: 11.2 - abs(y) * 0.1, 2.6, 12)
    greeble(S, -26, 22, 9.8, 0.4, rows=12, cols=3, seed=44, h=0.4)

for name, fn in (("Reaver", reaver), ("Blade", blade_ship), ("Bloom", bloom),
                 ("Cruiser", cruiser), ("Twinprong", twinprong), ("Pyramid", pyramid)):
    build(name, fn)

dg = bpy.context.evaluated_depsgraph_get()
for name, c in SHIPS.items():
    out[name] = sum(len(o.evaluated_get(dg).data.polygons) for o in c.objects)
    out[name + "_size"] = [round(max(abs(v.co[i]) for o in c.objects for v in o.data.vertices) * 2, 1) for i in range(3)]

bpy.ops.object.select_all(action='SELECT')
bpy.context.view_layer.objects.active = SHIPS["Reaver"].objects[0]
bpy.ops.export_scene.fbx(filepath="/tmp/gen2/Aliens2.fbx", use_selection=True, axis_forward='-Z', axis_up='Y',
                         apply_scale_options='FBX_SCALE_UNITS', bake_space_transform=True,
                         use_mesh_modifiers=True, mesh_smooth_type='FACE')
bpy.ops.wm.save_as_mainfile(filepath="/tmp/gen2/Aliens2.blend")
print(json.dumps(out))
