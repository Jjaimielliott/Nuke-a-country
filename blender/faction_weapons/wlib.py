"""Hard-surface weapon toolkit for the NukeACountry faction weapons (Blender 5.x, headless).

Every weapon is built twice from the same design code:
  LEVEL "high" - many fillet / cylinder segments and 3-segment bevels (bake source)
  LEVEL "low"  - fewer segments, single chamfers + weighted normals (the game mesh)
Coordinates are metres. Muzzle +X, top +Z, the weapon's left side is +Y.
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

LEVEL = {"name": "high"}
PARTS = []  # (object, group) built at the current level
RIG = {"tag": None}  # moving-part tag for parts being built (None = static body)


class rig:
    """with rig("Mag"): ... -> parts built inside are exported as Weapon_<ID>_Mag_<Group> so the game can move them"""
    def __init__(self, tag):
        self.tag = tag

    def __enter__(self):
        self.prev, RIG["tag"] = RIG["tag"], self.tag

    def __exit__(self, *a):
        RIG["tag"] = self.prev


def high():
    return LEVEL["name"] == "high"


def nseg(s):
    """cylinder segment count for this level"""
    return s if high() else max(8, int(s * 0.45) // 2 * 2)


def fine(objs):
    """small surface detail: modelled on the high-poly only (baked into the normal map for the game mesh)"""
    objs = objs if isinstance(objs, list) else [objs]
    if high():
        return objs
    delete(objs)
    return []


def nfil():
    return 8 if high() else 3


# ------------------------------------------------------------------ colour / scene helpers
def srgb(r, g, b):
    def lin(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (lin(r), lin(g), lin(b), 1.0)


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def mesh_object(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return link(bpy.data.objects.new(name, me))


# ------------------------------------------------------------------ 2D outlines
def rounded(pts, r, n=None):
    """Fillet every corner of a closed 2D outline. r: one radius or one per point (0 = sharp)."""
    n = n or nfil()
    out = []
    m = len(pts)
    for i in range(m):
        p = Vector(pts[i]); a = Vector(pts[i - 1]); b = Vector(pts[(i + 1) % m])
        rad = r[i] if isinstance(r, (list, tuple)) else r
        if rad <= 0:
            out.append(p); continue
        d1 = (a - p); d2 = (b - p)
        l1, l2 = d1.length, d2.length
        if l1 < 1e-9 or l2 < 1e-9:
            out.append(p); continue
        d1.normalize(); d2.normalize()
        cosang = max(-1.0, min(1.0, d1.dot(d2)))
        theta = math.acos(cosang)
        if theta < 1e-3 or theta > math.pi - 1e-3:
            out.append(p); continue
        t = rad / math.tan(theta / 2)
        t = min(t, 0.45 * l1, 0.45 * l2)
        rad = t * math.tan(theta / 2)
        bis = (d1 + d2).normalized()
        c = p + bis * (rad / math.sin(theta / 2))
        s = p + d1 * t - c; e = p + d2 * t - c
        a0 = math.atan2(s.y, s.x); a1 = math.atan2(e.y, e.x)
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        for k in range(n + 1):
            ang = a0 + da * k / n
            out.append(c + Vector((math.cos(ang), math.sin(ang))) * rad)
    return [(v.x, v.y) for v in out]


def arc(cx, cy, r, a0, a1, n=None):
    n = n or nfil() * 2
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


# ------------------------------------------------------------------ primitives (each returns an object)
def _extrude(name, pts, a0, a1, plane):
    bm = bmesh.new()
    def v3(u, w, a):
        if plane == "XZ":
            return (u, a, w)
        if plane == "YZ":
            return (a, u, w)
        return (u, w, a)  # XY, extruded along Z
    # drop duplicate consecutive points (fillets can touch)
    clean = []
    for q in pts:
        if not clean or (Vector(q) - Vector(clean[-1])).length > 1e-7:
            clean.append(q)
    if (Vector(clean[0]) - Vector(clean[-1])).length < 1e-7:
        clean.pop()
    A = [bm.verts.new(v3(u, w, a0)) for u, w in clean]
    B = [bm.verts.new(v3(u, w, a1)) for u, w in clean]
    bm.faces.new(A); bm.faces.new(list(reversed(B)))
    n = len(clean)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((A[i], B[i], B[j], A[j]))
    return mesh_object(name, bm)


def ext_xz(name, pts, y0, y1):
    """side outline (x, z) extruded across the width (y0..y1)"""
    return _extrude(name, pts, y0, y1, "XZ")


def ext_yz(name, pts, x0, x1):
    """cross-section (y, z) extruded along the length (x0..x1)"""
    return _extrude(name, pts, x0, x1, "YZ")


def ext_xy(name, pts, z0, z1):
    """top outline (x, y) extruded up (z0..z1)"""
    return _extrude(name, pts, z0, z1, "XY")


def box(name, c, s, rot=None):
    bm = bmesh.new()
    m = Matrix.Translation(Vector(c))
    if rot:
        for ax, deg in rot:
            m = m @ Matrix.Rotation(math.radians(deg), 4, ax)
    m = m @ Matrix.Diagonal((s[0], s[1], s[2], 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    return mesh_object(name, bm)


def rbox(name, c, s, r, axis="Y"):
    """box with rounded edges along one axis (a filleted outline extruded)"""
    cx, cy, cz = c; sx, sy, sz = s
    if axis == "Y":
        pts = rounded([(cx - sx / 2, cz - sz / 2), (cx + sx / 2, cz - sz / 2), (cx + sx / 2, cz + sz / 2), (cx - sx / 2, cz + sz / 2)], r)
        return ext_xz(name, pts, cy - sy / 2, cy + sy / 2)
    if axis == "X":
        pts = rounded([(cy - sy / 2, cz - sz / 2), (cy + sy / 2, cz - sz / 2), (cy + sy / 2, cz + sz / 2), (cy - sy / 2, cz + sz / 2)], r)
        return ext_yz(name, pts, cx - sx / 2, cx + sx / 2)
    pts = rounded([(cx - sx / 2, cy - sy / 2), (cx + sx / 2, cy - sy / 2), (cx + sx / 2, cy + sy / 2), (cx - sx / 2, cy + sy / 2)], r)
    return ext_xy(name, pts, cz - sz / 2, cz + sz / 2)


def cyl(name, r, a0, a1, axis="X", u=0.0, w=0.0, segs=32, r2=None, exact=False):
    """cylinder / cone along an axis from a0 to a1; (u, w) = the other two coordinates"""
    bm = bmesh.new()
    s = segs if exact else nseg(segs)
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=s, radius1=r, radius2=r if r2 is None else r2, depth=abs(a1 - a0))
    mid = (a0 + a1) / 2
    if axis == "X":
        rot = Matrix.Rotation(math.radians(90 if a1 > a0 else -90), 4, "Y"); loc = (mid, u, w)
    elif axis == "Y":
        rot = Matrix.Rotation(math.radians(-90 if a1 > a0 else 90), 4, "X"); loc = (u, mid, w)
    else:
        rot = Matrix.Identity(4) if a1 > a0 else Matrix.Rotation(math.pi, 4, "X"); loc = (u, w, mid)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(loc) @ rot, verts=bm.verts)
    return mesh_object(name, bm)


def lathe(name, prof, axis="X", u=0.0, w=0.0, segs=32):
    """revolve a profile [(along, radius), ...] (open, from front to back) around an axis"""
    bm = bmesh.new()
    s = nseg(segs)
    rings = []
    for a, r in prof:
        ring = []
        for k in range(s):
            t = 2 * math.pi * k / s
            c, d = r * math.cos(t), r * math.sin(t)
            if axis == "X":
                ring.append(bm.verts.new((a, u + c, w + d)))
            elif axis == "Y":
                ring.append(bm.verts.new((u + c, a, w + d)))
            else:
                ring.append(bm.verts.new((u + c, w + d, a)))
        rings.append(ring)
    for ra, rb in zip(rings, rings[1:]):
        for k in range(s):
            j = (k + 1) % s
            bm.faces.new((ra[k], ra[j], rb[j], rb[k]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    return mesh_object(name, bm)


def ngon_cyl(name, r, a0, a1, sides, axis="Y", u=0.0, w=0.0, spin=0.0):
    """hex socket / bolt cutter (fixed side count, same at both levels)"""
    ob = cyl(name, r, a0, a1, axis, u, w, segs=sides, exact=True)
    if spin:
        ax = axis
        piv = Vector(((a0 + a1) / 2, u, w)) if axis == "X" else (Vector((u, (a0 + a1) / 2, w)) if axis == "Y" else Vector((u, w, (a0 + a1) / 2)))
        ob.data.transform(Matrix.Translation(piv) @ Matrix.Rotation(math.radians(spin), 4, ax) @ Matrix.Translation(-piv))
    return ob


def array(fn, count, step):
    """call fn(i, offset Vector) count times -> list of objects"""
    out = []
    for i in range(count):
        o = fn(i)
        o.data.transform(Matrix.Translation(Vector(step) * i))
        out.append(o)
    return out


def mirror_y(ob):
    """a copy mirrored across the centre plane (left <-> right)"""
    me = ob.data.copy()
    me.transform(Matrix.Diagonal((1, -1, 1, 1)))
    me.flip_normals()
    return link(bpy.data.objects.new(ob.name + "_m", me))


def rotate(ob, deg, axis, pivot):
    piv = Vector(pivot)
    ob.data.transform(Matrix.Translation(piv) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-piv))
    return ob


def move(ob, d):
    ob.data.transform(Matrix.Translation(Vector(d)))
    return ob


# ------------------------------------------------------------------ modifiers
def apply_mods(ob):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)


def delete(objs):
    for o in objs:
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)


def join(objs, name):
    objs = [o for o in objs if o]
    if len(objs) == 1:
        objs[0].name = name
        return objs[0]
    with bpy.context.temp_override(active_object=objs[0], object=objs[0], selected_objects=objs, selected_editable_objects=objs):
        bpy.ops.object.join()
    objs[0].name = name
    return objs[0]


def cut(ob, cutters):
    """Boolean-subtract cutters (objects or lists of objects) from ob, then delete them"""
    flat = []
    for c in cutters:
        flat += c if isinstance(c, list) else [c]
    if not flat:
        return ob
    coll = bpy.data.collections.new("cutters_" + ob.name)
    bpy.context.scene.collection.children.link(coll)
    for c in flat:
        for uc in list(c.users_collection):
            uc.objects.unlink(c)
        coll.objects.link(c)
        c.hide_render = True
    vs = [v.co.copy() for v in ob.data.vertices]
    lo_b = Vector([min(v[i] for v in vs) for i in range(3)])
    hi_b = Vector([max(v[i] for v in vs) for i in range(3)])
    backup = ob.data.copy()
    for solver in ("EXACT", "FLOAT", None):
        if solver is None:  # both solvers misbehaved: keep the part uncut rather than broken
            bad = ob.data; ob.data = backup; bpy.data.meshes.remove(bad)
            break
        mod = ob.modifiers.new("cut", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.operand_type = "COLLECTION"
        mod.collection = coll
        mod.solver = solver
        apply_mods(ob)
        # subtracting can never make a part bigger: a vertex outside the old bounds is a Boolean glitch
        if not any(v.co[i] < lo_b[i] - 1e-4 or v.co[i] > hi_b[i] + 1e-4 for v in ob.data.vertices for i in range(3)):
            bpy.data.meshes.remove(backup)
            break
        bad = ob.data; ob.data = backup.copy(); bpy.data.meshes.remove(bad)
    delete(flat)
    bpy.data.collections.remove(coll)
    return ob


def unite(ob, others):
    """Boolean-union others into ob (one clean shell, so bevels run over the seams)"""
    flat = []
    for c in others:
        flat += c if isinstance(c, list) else [c]
    if not flat:
        return ob
    coll = bpy.data.collections.new("unite_" + ob.name)
    bpy.context.scene.collection.children.link(coll)
    for c in flat:
        for uc in list(c.users_collection):
            uc.objects.unlink(c)
        coll.objects.link(c)
    mod = ob.modifiers.new("unite", "BOOLEAN")
    mod.operation = "UNION"
    mod.operand_type = "COLLECTION"
    mod.collection = coll
    mod.solver = "EXACT"
    apply_mods(ob)
    delete(flat)
    bpy.data.collections.remove(coll)
    return ob


def finish(ob, group, mat, bevel=0.0015, angle=30, segs=None):
    """bevel the hard edges, weight the normals, tag the part"""
    for p in ob.data.polygons:
        p.use_smooth = True
    vs = [v.co.copy() for v in ob.data.vertices]
    lo_b = Vector([min(v[i] for v in vs) for i in range(3)]) if vs else Vector()
    hi_b = Vector([max(v[i] for v in vs) for i in range(3)]) if vs else Vector()
    backup = ob.data.copy()
    if bevel > 0:
        b = ob.modifiers.new("bevel", "BEVEL")
        b.width = bevel
        b.segments = segs if segs else (3 if high() else 1)
        b.limit_method = "ANGLE"
        b.angle_limit = math.radians(angle)
        b.harden_normals = True
        b.use_clamp_overlap = True
        b.miter_outer = "MITER_ARC"
    wn = ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    wn.keep_sharp = True
    wn.weight = 50
    apply_mods(ob)
    # a bevel on awkward Boolean geometry can fire a vertex off into space: redo without it
    tol = 0.002
    if any(v.co[i] < lo_b[i] - tol or v.co[i] > hi_b[i] + tol for v in ob.data.vertices for i in range(3)):
        bad = ob.data
        ob.data = backup
        bpy.data.meshes.remove(bad)
        if bevel > 0:
            b = ob.modifiers.new("bevel", "BEVEL")
            b.width = bevel * 0.5
            b.segments = 1
            b.limit_method = "ANGLE"
            b.angle_limit = math.radians(angle)
            b.harden_normals = True
            b.use_clamp_overlap = True
        wn = ob.modifiers.new("wn", "WEIGHTED_NORMAL")
        wn.keep_sharp = True
        apply_mods(ob)
        if any(v.co[i] < lo_b[i] - tol or v.co[i] > hi_b[i] + tol for v in ob.data.vertices for i in range(3)):
            bad = ob.data
            ob.data = backup.copy()
            bpy.data.meshes.remove(bad)
            wn = ob.modifiers.new("wn", "WEIGHTED_NORMAL")
            apply_mods(ob)
    else:
        bpy.data.meshes.remove(backup)
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    key = f"{RIG['tag']}_{group}" if RIG["tag"] else group
    ob["group"] = key
    PARTS.append((ob, key))
    return ob


# ------------------------------------------------------------------ small hardware
def hex_screw(name, loc, axis, outward, group, mat, r=0.0032, head=0.0016):
    """socket-head cap screw sitting on a surface; outward = +1 / -1 along the axis"""
    x, y, z = loc
    if axis == "Y":
        a0, a1, u, w = y, y + outward * head, x, z
    elif axis == "X":
        a0, a1, u, w = x, x + outward * head, y, z
    else:
        a0, a1, u, w = z, z + outward * head, x, y
    s = cyl(name, r, a0 - outward * 0.0006, a1, axis, u, w, segs=20)
    if high():
        sock = ngon_cyl(name + "_hex", r * 0.48, a1 - outward * 0.0011, a1 + outward * 0.001, 6, axis, u, w)
        cut(s, [sock])
    return finish(s, group, mat, bevel=0.0004, angle=40)


def pin(name, x, z, w, group, mat, r=0.0028, cap=0.0004):
    """cross pin through the receiver, slightly proud each side"""
    p = cyl(name, r, -w / 2 - cap, w / 2 + cap, "Y", x, z, segs=16)
    return finish(p, group, mat, bevel=0.0004)


# ------------------------------------------------------------------ materials (procedural, bake source)
def surface(name, base, rough, metal, wear=None, wear_amt=0.0, wear_metal=1.0, grime=0.45,
            noise=0.06, emit=None, emit_strength=0.0, edge_dist=0.0035, flecks=0.0,
            relief=None, relief_scale=60.0, relief_amt=0.0006, crack_dark=0.35, tint2=None, tint_scale=9.0):
    """relief: None | "chitin" (voronoi cell plates with recessed cracks + pitting) | "fiber" (muscle striations
    along X) -- a bump on the bake-source material, so it bakes into the game normal map and darkens the colour map.
    tint2: second base colour blended in by a low-frequency noise (gives plates a hue drift)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    N.clear()

    def node(t, **kw):
        n = N.new(t)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def math_(op, a, b=None, clamp=False):
        n = node("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[0]

    def vmath(op, a, b=None, scale=None):
        n = node("ShaderNodeVectorMath", operation=op)
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (tuple, list)):
                n.inputs[i].default_value = v[:3]
            else:
                L.new(v, n.inputs[i])
        if scale is not None:
            if isinstance(scale, (int, float)):
                n.inputs["Scale"].default_value = scale
            else:
                L.new(scale, n.inputs["Scale"])
        return n.outputs["Vector"]

    out = node("ShaderNodeOutputMaterial", name="OUT")
    bsdf = node("ShaderNodeBsdfPrincipled", name="BSDF")
    tc = node("ShaderNodeTexCoord")
    nz = node("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 55; nz.inputs["Detail"].default_value = 6
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    fine = node("ShaderNodeTexNoise"); fine.inputs["Scale"].default_value = 900; fine.inputs["Detail"].default_value = 2
    L.new(tc.outputs["Object"], fine.inputs["Vector"])
    edge_ao = node("ShaderNodeAmbientOcclusion", inside=True, only_local=True, samples=16)
    edge_ao.inputs["Distance"].default_value = edge_dist
    cav_ao = node("ShaderNodeAmbientOcclusion", only_local=False, samples=16)
    cav_ao.inputs["Distance"].default_value = 0.02

    # edge mask: 1 on worn convex edges, broken up by noise
    e = math_("SUBTRACT", 0.93, edge_ao.outputs["AO"], clamp=True)
    e = math_("MULTIPLY", e, 7.0, clamp=True)
    brk = math_("SUBTRACT", nz.outputs["Fac"], 0.38)
    brk = math_("MULTIPLY", brk, 4.0, clamp=True)
    edge = math_("MULTIPLY", e, brk, clamp=True)
    edge = math_("MULTIPLY", edge, wear_amt, clamp=True)
    # grime in cavities
    g = math_("SUBTRACT", 1.0, cav_ao.outputs["AO"], clamp=True)
    g = math_("MULTIPLY", g, grime, clamp=True)
    # sculpted relief: h = 1 on raised surface, 0 in cracks / between fibres
    h = None
    if relief:
        mp = node("ShaderNodeMapping")
        L.new(tc.outputs["Object"], mp.inputs["Vector"])
        if relief == "fiber":
            mp.inputs["Scale"].default_value = (0.07, 1.0, 1.0)
            fb = node("ShaderNodeTexNoise"); fb.inputs["Scale"].default_value = relief_scale; fb.inputs["Detail"].default_value = 6
            fb.inputs["Roughness"].default_value = 0.62
            L.new(mp.outputs[0], fb.inputs["Vector"])
            h = math_("MULTIPLY", math_("SUBTRACT", fb.outputs["Fac"], 0.30), 2.4, clamp=True)
        else:
            warp = node("ShaderNodeTexNoise"); warp.inputs["Scale"].default_value = relief_scale * 0.35; warp.inputs["Detail"].default_value = 2
            L.new(tc.outputs["Object"], warp.inputs["Vector"])
            wv = vmath("ADD", mp.outputs[0], vmath("SCALE", warp.outputs["Color"], None, 0.6 / relief_scale))
            vo = node("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE"); vo.inputs["Scale"].default_value = relief_scale
            L.new(wv, vo.inputs["Vector"])
            crack = math_("MULTIPLY", vo.outputs["Distance"], 9.0, clamp=True)          # 0 in the crack, 1 inside a cell
            dome = node("ShaderNodeTexVoronoi"); dome.inputs["Scale"].default_value = relief_scale
            L.new(wv, dome.inputs["Vector"])
            cell = math_("SUBTRACT", 1.0, math_("MULTIPLY", dome.outputs["Distance"], 1.1), clamp=True)  # each cell swells
            pit = math_("MULTIPLY", math_("SUBTRACT", fine.outputs["Fac"], 0.5), 0.35)
            h = math_("ADD", math_("MULTIPLY", crack, math_("ADD", 0.55, math_("MULTIPLY", cell, 0.45))), pit, clamp=True)
        bump = node("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 1.0
        bump.inputs["Distance"].default_value = relief_amt
        L.new(h, bump.inputs["Height"])
        L.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    # base colour with a little noise variation, darkened by grime, edges revealed
    var = math_("SUBTRACT", nz.outputs["Fac"], 0.5)
    var = math_("MULTIPLY", var, noise * 2)
    shade = math_("ADD", 1.0, var)
    shade = math_("SUBTRACT", shade, g)
    if flecks:
        fl = math_("SUBTRACT", fine.outputs["Fac"], 0.5)
        fl = math_("MULTIPLY", fl, flecks)
        shade = math_("ADD", shade, fl)
    if h is not None:
        shade = math_("SUBTRACT", shade, math_("MULTIPLY", math_("SUBTRACT", 1.0, h), crack_dark))
    if tint2 is not None:
        tn = node("ShaderNodeTexNoise"); tn.inputs["Scale"].default_value = tint_scale; tn.inputs["Detail"].default_value = 1
        L.new(tc.outputs["Object"], tn.inputs["Vector"])
        tf = math_("MULTIPLY", math_("SUBTRACT", tn.outputs["Fac"], 0.35), 3.3, clamp=True)
        mx = node("ShaderNodeMix", data_type="RGBA")
        L.new(tf, mx.inputs["Factor"]); mx.inputs[6].default_value = (*tuple(base)[:3], 1); mx.inputs[7].default_value = (*tuple(tint2)[:3], 1)
        col = vmath("MULTIPLY", mx.outputs[2], vmath("SCALE", (1, 1, 1), None, shade))
    else:
        col = vmath("SCALE", tuple(base), None, shade)
    if wear is not None:
        wc = vmath("SUBTRACT", tuple(wear), col)
        wc = vmath("SCALE", wc, None, edge)
        col = vmath("ADD", col, wc)
    # roughness
    r = math_("ADD", rough, math_("MULTIPLY", math_("SUBTRACT", fine.outputs["Fac"], 0.5), 0.12))
    r = math_("ADD", r, math_("MULTIPLY", g, 0.4))
    if h is not None:
        r = math_("ADD", r, math_("MULTIPLY", math_("SUBTRACT", 1.0, h), 0.25))
    r = math_("SUBTRACT", r, math_("MULTIPLY", edge, 0.3), clamp=True)
    # metalness: paint wears through to bare metal
    mt = math_("ADD", metal, math_("MULTIPLY", edge, wear_metal - metal), clamp=True)

    ch_col = node("NodeReroute", name="CH_color"); L.new(col, ch_col.inputs[0])
    ch_r = node("NodeReroute", name="CH_rough"); L.new(r, ch_r.inputs[0])
    ch_m = node("NodeReroute", name="CH_metal"); L.new(mt, ch_m.inputs[0])
    L.new(ch_col.outputs[0], bsdf.inputs["Base Color"])
    L.new(ch_r.outputs[0], bsdf.inputs["Roughness"])
    L.new(ch_m.outputs[0], bsdf.inputs["Metallic"])
    if emit:
        bsdf.inputs["Emission Color"].default_value = emit
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    em = node("ShaderNodeEmission", name="BAKE_EMIT")
    L.new(bsdf.outputs[0], out.inputs["Surface"])
    m["emit"] = list(emit) if emit else [0, 0, 0, 1]
    return m


def set_bake_channel(mats, ch):
    """route a channel (CH_color / CH_rough / CH_metal) to emission for an EMIT bake; None restores"""
    for m in mats:
        N, L = m.node_tree.nodes, m.node_tree.links
        out, em, bsdf = N["OUT"], N["BAKE_EMIT"], N["BSDF"]
        for l in list(out.inputs["Surface"].links):
            L.remove(l)
        for l in list(em.inputs["Color"].links):
            L.remove(l)
        if ch is None:
            L.new(bsdf.outputs[0], out.inputs["Surface"])
        else:
            if ch == "CH_color" and m.get("emit") and sum(m["emit"][:3]) > 0:
                em.inputs["Color"].default_value = m["emit"]  # glowing parts bake as their glow colour
            else:
                L.new(N[ch].outputs[0], em.inputs["Color"])
            em.inputs["Strength"].default_value = 1.0
            L.new(em.outputs[0], out.inputs["Surface"])
