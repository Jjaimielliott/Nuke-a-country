"""Build one Axiom Meshy weapon for Roblox (reads source/<tag>.glb, writes export/<Id>/ and renders/ only).

    blender -b --factory-startup --python build.py -- <tag>

1. load + normalise (axiom_common.load: muzzle +X, studs, centred)
2. split into Roblox MeshParts: Weapon_<Id>_Body (static) + Weapon_<Id>_<Part>_Body (moving), using PARTS below
3. close the openings that a cut leaves (both sides), keeping Meshy's shading normals
4. textures: 1024 ColorMap / NormalMap / RoughnessMap / MetalnessMap PNGs (glTF packs roughness in G, metal in B)
5. export_game: FBX with the same axes and settings as blender/faction_weapons/run.py (+X -> Roblox forward)
6. review renders: textured side + 3/4, a parts-colour view and an exploded view
"""
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import axiom_common as C  # noqa: E402

N = 9.0  # "unbounded" in a box
# Each part: (name, kind, boxes, explode direction for the review render)
#   kind "islands": whole separate pieces whose centre is inside a box
#   kind "faces":   faces of the fused main piece whose centre is inside a box (a cut; the openings are closed)
# Boxes are (x0, x1, y0, y1, z0, z1) in model space (studs, muzzle +X, up +Z). Parts are claimed in order.
PARTS = {
    "A_22_Laser_Pistol": [
        ("PlateTop", "islands", [(-N, N, -N, N, 0.3, N)], (0, 0, 1)),
        ("PlateFront", "islands", [(0.5, N, -N, N, -N, -0.2)], (0.4, 0, -1)),
        ("PlateRear", "islands", [(0.1, 0.5, -N, N, -N, -0.2)], (-0.4, 0, -1)),
        ("Cell", "faces", [(0.10, 0.31, -N, N, -0.03, 0.155)], (0, -1, 0)),
    ],
    "A_71_Particle_Rifle": [
        ("Core", "faces", [(-0.32, 1.45, -0.06, 0.06, 0.07, 0.245)], (0, -1, 0)),
    ],
    "A_91_Convergence_SMG": [
        ("Mag", "faces", [(-1.18, -0.74, -N, N, -0.56, -0.19)], (0, 0, -1)),
    ],
    "A_63_Rupture_Shotgun": [
        ("Cell", "faces", [(-0.42, 0.30, -N, N, 0.33, 0.56)], (0, 0, 1)),
        ("Pump", "faces", [(0.0, 0.95, -N, N, -0.26, -0.005)], (-1, 0, -0.3)),
    ],
    "A_150_Coherence_Sniper": [
        ("CellTop", "faces", [(-1.0, -0.33, -N, N, 0.30, 0.63)], (0, 0, 1)),
        ("CellLow", "faces", [(-1.0, -0.33, -N, N, -0.26, 0.085)], (0, 0, -1)),
    ],
    "A_180_Annihilator": [
        ("FinsRear", "islands", [(-N, -1.5, -N, N, -N, N)], (-1, 0, 0)),
        ("FinsFront", "islands", [(1.7, N, -N, N, -N, N)], (1, 0, 0)),
    ],
    "A_54_Disruptor": [
        ("Orb", "islands", [(0.25, 0.75, -N, N, 0.08, 0.62)], (0, -1, 0.3)),
        ("RingRear", "islands", [(0.10, 0.25, -N, N, -N, N)], (-0.6, -1, 0)),
        ("RingFront", "islands", [(0.75, 0.85, -N, N, -N, N)], (0.6, -1, 0)),
        ("Emitter", "islands", [(0.85, N, -N, N, -N, N)], (1, 0, 0)),
    ],
    "A_80_Solstice_Blade": [
        ("Blade", "faces", [(-0.47, N, -N, N, -0.172, 0.172)], (1, 0, 0)),
    ],
}

tag = sys.argv[sys.argv.index("--") + 1]
W = C.WEAPONS[tag]
GID = W["id"]
EX = os.path.join(C.EXPORT, GID)
os.makedirs(EX, exist_ok=True)
LOG = os.path.join(C.RENDERS, tag + "_build_log.txt")
open(LOG, "w").close()


def log(*a):
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(" ".join(str(x) for x in a) + "\n")


C.reset()
src = C.load(tag)
me = src.data

# ---- textures --------------------------------------------------------------------------------
def find_tex(mat):
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def upstream_image(sock):
        for l in nt.links:
            if l.to_socket == sock:
                n = l.from_node
                if n.type == "TEX_IMAGE":
                    return n.image
                for s in n.inputs:
                    im = upstream_image(s)
                    if im:
                        return im
        return None
    return {k: upstream_image(bsdf.inputs[k]) for k in ("Base Color", "Normal", "Roughness", "Metallic")}


tex = find_tex(me.materials[0])
log("source textures", {k: (v.name, tuple(v.size)) if v else None for k, v in tex.items()})


def pixels(im, size=1024):
    im = im.copy()
    im.scale(size, size)
    a = np.empty(size * size * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(size, size, 4)


def save(name, rgb, noncolor):
    h, w = rgb.shape[:2]
    im = bpy.data.images.new(f"{GID}_{name}", w, h, alpha=False, float_buffer=False)
    if noncolor:
        im.colorspace_settings.name = "Non-Color"
    out = np.ones((h, w, 4), dtype=np.float32)
    out[..., :3] = rgb
    im.pixels.foreach_set(out.ravel())
    im.filepath_raw = os.path.join(EX, f"{GID}_{name}.png")
    im.file_format = "PNG"
    im.save()
    return im


col = pixels(tex["Base Color"])
log("colour alpha min", float(col[..., 3].min()))
nrm = pixels(tex["Normal"])
mr = pixels(tex["Roughness"])
IMG = {
    "ColorMap": save("ColorMap", col[..., :3], False),
    "NormalMap": save("NormalMap", nrm[..., :3], True),
    "RoughnessMap": save("RoughnessMap", np.repeat(mr[..., 1:2], 3, axis=2), True),
    "MetalnessMap": save("MetalnessMap", np.repeat(mr[..., 2:3], 3, axis=2), True),
}


def game_material():
    m = bpy.data.materials.new("WeaponTex_" + GID)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def node(im, sock):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = im
        nt.links.new(t.outputs["Color"], sock)
    node(IMG["ColorMap"], b.inputs["Base Color"])
    node(IMG["RoughnessMap"], b.inputs["Roughness"])
    node(IMG["MetalnessMap"], b.inputs["Metallic"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    node(IMG["NormalMap"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m


GAME_MAT = game_material()

# ---- keep Meshy's shading normals through the welding below ------------------------------------
cn = np.empty(len(me.loops) * 3, dtype=np.float32)
me.corner_normals.foreach_get("vector", cn)
attr = me.attributes.new("keepN", "FLOAT_VECTOR", "CORNER")
attr.data.foreach_set("vector", cn)

# ---- assign every face to a part ----------------------------------------------------------------
bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)  # welds UV seams so pieces are real pieces
specs = PARTS.get(tag, [])
# clean cuts: slice along each finite face of every "faces" box, but only through faces that reach into
# the box region, so the rest of the weapon keeps its topology. UVs and kept normals are interpolated.
M = 0.03
for _, kind, boxes, _ in specs:
    if kind != "faces":
        continue
    for b in boxes:
        for axis in range(3):
            for side in (0, 1):
                v = b[axis * 2 + side]
                if abs(v) >= N:
                    continue
                lo = [b[a * 2] - M for a in range(3)]
                hi = [b[a * 2 + 1] + M for a in range(3)]
                faces = [f for f in bm.faces
                         if all(min(x.co[a] for x in f.verts) <= hi[a] and max(x.co[a] for x in f.verts) >= lo[a]
                                for a in range(3))]
                if not faces:
                    continue
                geom = list({e for f in faces for e in f.edges}) + faces + list({x for f in faces for x in f.verts})
                no = Vector((0, 0, 0))
                no[axis] = 1
                co = Vector((0, 0, 0))
                co[axis] = v
                bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, dist=1e-5)
tri = [f for f in bm.faces if len(f.verts) > 3]
if tri:
    bmesh.ops.triangulate(bm, faces=tri)
bm.faces.ensure_lookup_table()
island_of = [-1] * len(bm.faces)
islands = []
for f in bm.faces:
    if island_of[f.index] >= 0:
        continue
    stack, members = [f], []
    island_of[f.index] = len(islands)
    while stack:
        g = stack.pop()
        members.append(g.index)
        for e in g.edges:
            for h in e.link_faces:
                if island_of[h.index] < 0:
                    island_of[h.index] = len(islands)
                    stack.append(h)
    islands.append(members)
main = max(range(len(islands)), key=lambda i: len(islands[i]))
centres = [f.calc_center_median() for f in bm.faces]


def inside(p, boxes):
    return any(b[0] <= p.x <= b[1] and b[2] <= p.y <= b[3] and b[4] <= p.z <= b[5] for b in boxes)


part_of = [0] * len(bm.faces)  # 0 = Body
for pi, (name, kind, boxes, _) in enumerate(specs, start=1):
    n = 0
    if kind == "islands":
        for ii, members in enumerate(islands):
            if ii == main:
                continue
            c = sum((centres[i] for i in members), Vector()) / len(members)
            if inside(c, boxes) and all(part_of[i] == 0 for i in members):
                for i in members:
                    part_of[i] = pi
                n += len(members)
    else:
        for i in islands[main]:
            if part_of[i] == 0 and inside(centres[i], boxes):
                part_of[i] = pi
                n += 1
    log("part", name, kind, "faces", n)
    assert n > 0, f"part {name} selected nothing"
lay = bm.faces.layers.int.new("part")
for f in bm.faces:
    f[lay] = part_of[f.index]
bm.to_mesh(me)
bm.free()

# ---- one object per part; close the openings a cut leaves --------------------------------------
names = ["Body"] + [s[0] + "_Body" for s in specs]
cut_parts = {0} | {i + 1 for i, s in enumerate(specs) if s[1] == "faces"}
objs = []
for pi, key in enumerate(names):
    o = src.copy()
    o.data = src.data.copy()
    bpy.context.scene.collection.objects.link(o)
    b2 = bmesh.new()
    b2.from_mesh(o.data)
    pl = b2.faces.layers.int["part"]
    bmesh.ops.delete(b2, geom=[f for f in b2.faces if f[pl] != pi], context="FACES")
    capped = 0
    if pi in cut_parts and any(s[1] == "faces" for s in specs):
        edges = [e for e in b2.edges if e.is_boundary]
        if edges:
            res = bmesh.ops.holes_fill(b2, edges=edges, sides=0)
            new = res["faces"]
            capped = len(new)
            uvl = b2.loops.layers.uv.active
            if uvl and new:
                newset = set(new)
                for f in new:
                    for loop in f.loops:
                        other = next((l for l in loop.vert.link_loops if l.face not in newset), None)
                        if other:
                            loop[uvl].uv = other[uvl].uv
            if new:
                bmesh.ops.triangulate(b2, faces=new)
    b2.to_mesh(o.data)
    b2.free()
    m = o.data
    # restore shading: kept corner normals, cap faces get their own flat normal
    kn = np.empty(len(m.loops) * 3, dtype=np.float32)
    m.attributes["keepN"].data.foreach_get("vector", kn)
    kn = kn.reshape(-1, 3)
    for poly in m.polygons:
        for li in poly.loop_indices:
            if not kn[li].any():
                kn[li] = poly.normal
    m.normals_split_custom_set([tuple(v) for v in kn])
    m.attributes.remove(m.attributes["keepN"])
    if "part" in m.attributes:
        m.attributes.remove(m.attributes["part"])
    m.materials.clear()
    m.materials.append(GAME_MAT)
    o.name = f"Weapon_{GID}_{key}"
    o.data.name = o.name
    objs.append(o)
    log("mesh", o.name, "tris", sum(len(p.vertices) - 2 for p in m.polygons), "cap faces", capped)
bpy.data.objects.remove(src)
total = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs)
log("total tris", total)

# ---- export (same axes / settings as faction_weapons/run.py export_game) -------------------------
body = objs[0]
mn, mx = C.bounds([body])
body_centre = [(mn[i] + mx[i]) / 2 for i in range(3)]
pivots = {}
for o, key in zip(objs, names):
    a, b = C.bounds([o])
    pivots[key] = [round((a[i] + b[i]) / 2, 4) for i in range(3)]
G = Matrix.Rotation(math.radians(90), 4, "Z")  # model +X (muzzle) -> +Y
for o in objs:
    o.data.transform(G)
bpy.ops.object.select_all(action="DESELECT")
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
path = os.path.join(EX, GID + "_GAME.fbx")
bpy.ops.export_scene.fbx(filepath=path, use_selection=True, axis_forward="-Z", axis_up="Y",
                         apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=True, use_mesh_modifiers=True,
                         mesh_smooth_type="FACE", use_tspace=True, object_types={"MESH"}, path_mode="COPY",
                         embed_textures=True)
for o in objs:
    o.data.transform(G.inverted())
with open(os.path.join(EX, GID + "_game.json"), "w") as fh:
    json.dump({"game_id": GID, "source": tag + ".glb", "studs_per_metre": 1.0, "body_centre": body_centre,
               "parts": sorted(names), "pivots_model_space": pivots, "reload": None, "total_tris": total}, fh, indent=1)
log("exported", path)

# ---- review renders ------------------------------------------------------------------------------
C.setup_render(res=(1600, 900), bg=(0.42, 0.44, 0.48))
mn, mx = C.bounds(objs)
c = (mn + mx) / 2
ortho = max(mx.x - mn.x, (mx.z - mn.z) * 16 / 9) * 1.12
R = lambda s: os.path.join(C.RENDERS, f"{tag}_{s}.png")  # noqa: E731
C.shoot(R("tex_side"), (0, -1, 0), c, ortho)
C.shoot(R("tex_34"), (0.55, -1, 0.35), c, ortho * 1.15)
palette = [(0.55, 0.57, 0.6), (1.0, 0.35, 0.2), (0.2, 0.8, 0.3), (0.25, 0.5, 1.0), (1.0, 0.85, 0.15), (0.85, 0.3, 0.9)]
flat = []
for i in range(len(objs)):
    m = bpy.data.materials.new(f"flat{i}")
    m.use_nodes = True
    bb = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bb.inputs["Base Color"].default_value = (*palette[i % len(palette)], 1)
    bb.inputs["Roughness"].default_value = 0.5
    flat.append(m)
for o, m in zip(objs, flat):
    o.data.materials[0] = m
C.shoot(R("parts_side"), (0, -1, 0), c, ortho)
for o, spec in zip(objs[1:], specs):
    o.location = Vector(spec[3]).normalized() * (mx.x - mn.x) * 0.12
C.shoot(R("parts_exploded"), (0.55, -1, 0.35), c, ortho * 1.4)
log("DONE")
