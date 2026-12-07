import bpy, bmesh, math, json
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open("/tmp/nuke_lib.py").read())
MATS.update({"Hull": ((0.38, 0.4, 0.43), 0.6, 0.4), "Deck": ((0.45, 0.35, 0.25), 0.0, 0.8), "Super": ((0.8, 0.81, 0.83), 0.4, 0.5), "Gun": ((0.12, 0.12, 0.14), 0.8, 0.4), "Glow": ((0.3, 0.75, 1.0), 0.0, 0.3)})

def B(p, size, loc, rot=None, bev=0.0):
    p.box(size, loc, rot=rot, bevel=bev)
def new_verts(p, fn):
    before = set(p.bm.verts); fn(); return [v for v in p.bm.verts if v not in before]

def halfwidth(t, B):
    # t: 0 = stern, 1 = bow
    if t < 0.08: return B / 2 * (0.86 + 0.14 * t / 0.08)
    if t < 0.55: return B / 2
    u = (t - 0.55) / 0.45
    return B / 2 * max(0.04, math.cos(u * math.pi / 2) ** 0.85)

def hull(p, deck, L, B, D, fb, sections=48, future=False):
    """lofted hull, bow at +Y; returns the deck outline"""
    bm = p.bm
    rings = []
    outline = []
    for i in range(sections + 1):
        t = i / sections
        y = -L / 2 + L * t
        w = halfwidth(t, B)
        depth = D * (1 - 0.65 * max(0, (t - 0.75) / 0.25) ** 1.5)   # bow rakes up
        z_top = fb + 0.35 * max(0, (t - 0.6) / 0.4) ** 2 * fb         # bow sheer
        if future:
            pts = [(-w, z_top), (-w * 1.05, z_top * 0.4), (-w * 0.95, -depth * 0.35), (-w * 0.6, -depth * 0.85), (0, -depth), (w * 0.6, -depth * 0.85), (w * 0.95, -depth * 0.35), (w * 1.05, z_top * 0.4), (w, z_top)]
        else:
            pts = [(-w, z_top), (-w * 0.97, -depth * 0.3), (-w * 0.82, -depth * 0.68), (-w * 0.45, -depth * 0.93), (0, -depth), (w * 0.45, -depth * 0.93), (w * 0.82, -depth * 0.68), (w * 0.97, -depth * 0.3), (w, z_top)]
        rings.append([bm.verts.new((x, y, z)) for x, z in pts])
        outline.append((y, w, z_top))
    n = len(rings[0])
    for ra, rb in zip(rings, rings[1:]):
        for k in range(n - 1):
            bm.faces.new((ra[k], ra[k + 1], rb[k + 1], rb[k]))
    bm.faces.new(list(reversed(rings[0])))   # transom
    bm.faces.new(rings[-1])
    # deck: a thin plate following the outline
    db = deck.bm
    top = [db.verts.new((-w + 0.05, y, z + 0.02)) for y, w, z in outline] + [db.verts.new((w - 0.05, y, z + 0.02)) for y, w, z in reversed(outline)]
    bot = [db.verts.new((v.co.x, v.co.y, v.co.z - 0.12)) for v in top]
    db.faces.new(top); db.faces.new(list(reversed(bot)))
    m = len(top)
    for k in range(m):
        db.faces.new((top[k], bot[k], bot[(k + 1) % m], top[(k + 1) % m]))
    return outline

def railing(p, outline, every=3, h=0.45):
    for idx in range(0, len(outline) - 1, every):
        y, w, z = outline[idx]
        for sx in (-1, 1):
            p.cyl(0.03, 0.03, h, (sx * (w - 0.08), y, z + h / 2), segs=6)
    for sx in (-1, 1):
        for a, b in zip(outline[:-1], outline[1:]):
            ya, wa, za = a; yb, wb, zb = b
            length = math.hypot(yb - ya, wb - wa)
            ang = math.degrees(math.atan2(wb - wa, yb - ya))
            p.box((0.04, length + 0.02, 0.04), (sx * ((wa + wb) / 2 - 0.08), (ya + yb) / 2, (za + zb) / 2 + h), rot=[('Z', sx * -ang)])

def gun_turret(base, gun, x, y, z, s=1.0, barrels=1, facing=1):
    base.cyl(0.9 * s, 1.0 * s, 0.35 * s, (x, y, z + 0.17 * s), segs=24)
    prism_pts = [(-0.8 * s, 0), (0.9 * s, 0), (1.2 * s, 0.45 * s), (0.6 * s, 0.85 * s), (-0.8 * s, 0.85 * s)]
    bm = base.bm
    a = [bm.verts.new((x - 0.75 * s, y + facing * py, z + 0.35 * s + pz)) for py, pz in prism_pts]
    b2 = [bm.verts.new((x + 0.75 * s, y + facing * py, z + 0.35 * s + pz)) for py, pz in prism_pts]
    if facing < 0: a, b2 = b2, a
    bm.faces.new(list(reversed(a))); bm.faces.new(b2)
    for i in range(len(a)):
        j = (i + 1) % len(a); bm.faces.new((a[i], a[j], b2[j], b2[i]))
    for k in range(barrels):
        bx = x + (k - (barrels - 1) / 2) * 0.32 * s
        gun.cyl(0.09 * s, 0.07 * s, 2.4 * s, (bx, y + facing * 2.1 * s, z + 0.65 * s), axis='Y', segs=12)
        gun.cyl(0.12 * s, 0.12 * s, 0.3 * s, (bx, y + facing * 1.1 * s, z + 0.65 * s), axis='Y', segs=12)

def vls(p, gun, x, y, z, nx, ny):
    B(p, (nx * 0.42 + 0.1, ny * 0.42 + 0.1, 0.2), (x, y, z + 0.1))
    for i in range(nx):
        for j in range(ny):
            B(gun, (0.34, 0.34, 0.04), (x + (i - (nx - 1) / 2) * 0.42, y + (j - (ny - 1) / 2) * 0.42, z + 0.21))

def radar_mast(sup, gun, glow, x, y, z, h, future):
    sup.cyl(0.18, 0.12, h, (x, y, z + h / 2), segs=10)
    for k in range(3):
        sup.box((1.4 - k * 0.3, 0.08, 0.08), (x, y, z + h * (0.45 + k * 0.18)))
    gun.box((1.6, 0.12, 0.6), (x, y + 0.2, z + h * 0.92), bevel=0.03)
    gun.sphere(0.35, (x, y, z + h + 0.3), segs=16, rings=10)
    if future:
        glow.sphere(0.15, (x, y, z + h + 0.75), segs=10, rings=6)

def lifeboat(p, x, y, z):
    p.sphere(0.35, (x, y, z), scale=(0.8, 2.6, 0.7), segs=14, rings=8)

def build_boat(t):
    future = t >= 6
    L = 20 + (t - 1) * 4.9
    Bw = 3.4 + L * 0.11
    D = 1.6 + L * 0.035
    fb = 0.8 + L * 0.012
    P = {k: Piece() for k in ("Hull", "Deck", "Super", "Gun", "Glow")}
    outline = hull(P["Hull"], P["Deck"], L, Bw, D, fb, future=future)
    zdeck = fb + 0.02
    # boot stripe / waterline + hull plating lines
    for sx in (-1, 1):
        for k in range(6):
            y = -L / 2 + L * (0.1 + k * 0.13)
            w = halfwidth((y + L / 2) / L, Bw)
            P["Super" if not future else "Glow"].box((0.04, L * 0.08, 0.06 if future else 0.08), (sx * (w * 0.99 + 0.02), y, fb * 0.25 if future else 0.05))
    railing(P["Super"], outline[2:-4], every=4)
    # superstructure: stepped blocks with a bridge and windows
    levels = 2 + t // 3
    sy = -L * 0.08
    for lv in range(levels):
        w = Bw * (0.62 - lv * 0.08)
        l = L * (0.26 - lv * 0.035)
        h = 0.9 + 0.05 * t
        z = zdeck + lv * h
        if future:
            bm = P["Super"].bm
            pts = [(-l / 2, 0), (l / 2, 0), (l / 2 + h * 0.6, h * 0.5), (l / 2, h), (-l / 2, h)]
            a = [bm.verts.new((-w / 2, sy + py, z + pz)) for py, pz in pts]; b2 = [bm.verts.new((w / 2, sy + py, z + pz)) for py, pz in pts]
            bm.faces.new(list(reversed(a))); bm.faces.new(b2)
            for i in range(len(a)):
                j = (i + 1) % len(a); bm.faces.new((a[i], a[j], b2[j], b2[i]))
        else:
            B(P["Super"], (w, l, h), (0, sy, z + h / 2), bev=0.05)
        # windows strip
        win = "Glow" if future else "Gun"
        P[win].box((w * 0.85, 0.05, h * 0.25), (0, sy + l / 2 + (h * 0.3 if future else 0.02), z + h * 0.62))
        for sx in (-1, 1):
            P[win].box((0.05, l * 0.7, h * 0.18), (sx * (w / 2 + 0.02), sy, z + h * 0.62))
    top_z = zdeck + levels * (0.9 + 0.05 * t)
    radar_mast(P["Super"], P["Gun"], P["Glow"], 0, sy - L * 0.03, top_z, 2.5 + t * 0.35, future)
    # funnel (classic) or engine block (future)
    if not future:
        P["Super"].cyl(0.55 + t * 0.06, 0.45 + t * 0.05, 1.6 + t * 0.15, (0, sy - L * 0.16, zdeck + 0.8 + t * 0.07), segs=20)
        P["Gun"].cyl(0.42 + t * 0.05, 0.42 + t * 0.05, 0.1, (0, sy - L * 0.16, zdeck + 1.62 + t * 0.15), segs=20)
    else:
        for sx in (-1, 1):
            P["Gun"].cyl(0.6 + t * 0.05, 0.75 + t * 0.06, 1.8, (sx * Bw * 0.25, -L / 2 - 0.6, fb * 0.4), axis='Y', segs=24)
            P["Glow"].cyl(0.55 + t * 0.05, 0.55 + t * 0.05, 0.08, (sx * Bw * 0.25, -L / 2 - 1.52, fb * 0.4), axis='Y', segs=24)
            # side fins
            P["Hull"].box((Bw * 0.5, L * 0.18, 0.25), (sx * Bw * 0.68, -L * 0.3, fb * 0.3), rot=[("Z", sx * -12)], bevel=0.05)
            P["Glow"].box((Bw * 0.45, 0.08, 0.12), (sx * Bw * 0.7, -L * 0.21, fb * 0.32), rot=[('Z', sx * -12)])
    # guns: forward turret(s), aft turret(s), CIWS, missile cells
    s = 0.7 + t * 0.09
    gun_turret(P["Super"], P["Gun"], 0, L * 0.22, zdeck, s, barrels=1 if t < 3 else (2 if t < 6 else 3))
    if t >= 3:
        gun_turret(P["Super"], P["Gun"], 0, L * 0.33, zdeck + 0.6, s * 0.85, barrels=2)
    if t >= 4:
        gun_turret(P["Super"], P["Gun"], 0, -L * 0.33, zdeck, s, barrels=2, facing=-1)
    if t >= 2:
        vls(P["Super"], P["Gun"], 0, L * 0.1, zdeck, 2 + t // 3, 2 + t // 4)
    for sx in (-1, 1):
        if t >= 2:
            P["Super"].sphere(0.35 + t * 0.03, (sx * Bw * 0.3, sy + L * 0.02, top_z - 0.3), segs=16, rings=10)
            P["Gun"].cyl(0.06, 0.06, 0.9, (sx * Bw * 0.3, sy + L * 0.02 + 0.5, top_z - 0.3), axis='Y', segs=8)
        if not future:
            for k in range(1 + t // 3):
                lifeboat(P["Super"], sx * (Bw / 2 - 0.4), sy - L * 0.05 + k * 1.4, zdeck + 1.0)
        if future and t >= 8:
            gun_turret(P["Super"], P["Gun"], sx * Bw * 0.28, -L * 0.12, top_z - 0.9, s * 0.6, barrels=2)
    # bow details: anchor, jackstaff, helipad at the stern
    for sx in (-1, 1):
        P["Gun"].box((0.3, 0.12, 0.4), (sx * halfwidth(0.86, Bw) * 0.95, L * 0.36, fb * 0.6))
    P["Super"].cyl(0.03, 0.03, 1.2, (0, L / 2 - 0.4, fb * 1.35 + 0.6), segs=6)
    if t >= 5:
        P["Deck"].box((Bw * 0.8, L * 0.14, 0.04), (0, -L * 0.4, zdeck + 0.04))
        P["Glow" if future else "Super"].box((Bw * 0.5, 0.08, 0.02), (0, -L * 0.4, zdeck + 0.07))
    if future:
        # glowing keel line and plasma lance on the bow
        P["Glow"].box((0.12, L * 0.7, 0.12), (0, 0, -D * 0.98))
        P["Gun"].cyl(0.25, 0.15, L * 0.22, (0, L * 0.42, zdeck + 0.6), axis='Y', segs=16)
        for k in range(4):
            P["Glow"].cyl(0.3, 0.3, 0.1, (0, L * 0.36 + k * 0.9, zdeck + 0.6), axis='Y', segs=16)
    return P

cb = coll("Boats2")
for t in range(1, 11):
    P = build_boat(t)
    objs = []
    for role, pc in P.items():
        ob = pc.build(cb, "Boat_T%d_%s" % (t, role), role, smooth=role in ("Hull",))
        if ob:
            objs.append(ob)
    for o in objs:
        m = o.modifiers.new("HiBevel", "BEVEL"); m.width = 0.02; m.segments = 2; m.limit_method = 'ANGLE'; m.angle_limit = 0.6
        o.modifiers.new("WN", "WEIGHTED_NORMAL").keep_sharp = True
bpy.ops.object.select_all(action='DESELECT')
for o in cb.objects: o.select_set(True)
bpy.context.view_layer.objects.active = cb.objects[0]
bpy.ops.export_scene.fbx(filepath="/tmp/gen/Boats.fbx", use_selection=True, axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_UNITS', bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type='FACE')
bpy.ops.wm.save_as_mainfile(filepath="/tmp/gen/Boats2.blend")
dg = bpy.context.evaluated_depsgraph_get()
print(json.dumps({t: sum(len(o.evaluated_get(dg).data.polygons) for o in cb.objects if o.name.startswith("Boat_T%d_" % t)) for t in range(1, 11)}))
print(max(len(o.evaluated_get(dg).data.polygons) for o in cb.objects))
