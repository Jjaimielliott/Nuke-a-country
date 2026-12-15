"""Prepare the owner's Meshy faction weapons for Roblox (static meshes; moving-part rigs are optional and not made here).

    blender -b --factory-startup --python build.py -- [<faction or tag filter>]

Per weapon (catalogue in common.CATALOG), reading the source file without changing it:
  * import, join, orient (muzzle +X, up +Z), scale to its length in studs, centre on the bounding box
  * textures -> 1024 PNGs for a SurfaceAppearance: ColorMap, NormalMap, RoughnessMap, MetalnessMap
    (glTF packed metal/rough is split; models with colour only get small flat roughness/metal maps, no normal map)
  * export/<Id>/<Id>_GAME.fbx (mesh Weapon_<Id>_Body, +X -> +Y, same settings as blender/axiom_meshy/build.py)
  * export/<Id>/<Id>_game.json, renders/<tag>_tex_side.png and _tex_34.png
Skips sources above common.MAX_TRIS (high-poly; waiting for a low-poly export).
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

flt = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 1 else ""
LOG = os.path.join(C.RENDERS, "build_log%s.txt" % ("_" + flt if flt else ""))
open(LOG, "w").close()


def log(*a):
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(" ".join(str(x) for x in a) + "\n")


def upstream(nt, sock, want_channel=False):
    """first image feeding a socket (through any nodes); with want_channel also which Separate output it came from"""
    for l in nt.links:
        if l.to_socket == sock:
            n = l.from_node
            if n.type == "TEX_IMAGE":
                return (n.image, None) if want_channel else n.image
            if n.type in ("SEPARATE_COLOR", "SEPRGB", "SEPARATE_RGB"):
                ch = {"Red": 0, "R": 0, "Green": 1, "G": 1, "Blue": 2, "B": 2}.get(l.from_socket.name, 0)
                for s in n.inputs:
                    im = upstream(nt, s)
                    if im:
                        return (im, ch) if want_channel else im
            for s in n.inputs:
                r = upstream(nt, s, want_channel)
                if r and (r[0] if want_channel else r):
                    return r
    return (None, None) if want_channel else None


def pixels(im, size=1024):
    im = im.copy()
    im.scale(size, size)
    a = np.empty(size * size * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(size, size, 4)


def save(ex, gid, name, rgb, noncolor):
    h, w = rgb.shape[:2]
    im = bpy.data.images.new(f"{gid}_{name}", w, h, alpha=False, float_buffer=False)
    if noncolor:
        im.colorspace_settings.name = "Non-Color"
    out = np.ones((h, w, 4), dtype=np.float32)
    out[..., :3] = rgb
    im.pixels.foreach_set(out.ravel())
    im.filepath_raw = os.path.join(ex, f"{gid}_{name}.png")
    im.file_format = "PNG"
    im.save()
    return im


def build(tag, path, W):
    gid = W["id"]
    C.reset()
    o = C.import_any(path)
    n = C.tris(o)
    if n > C.MAX_TRIS:
        log("SKIP", tag, "high-poly source", n, "tris")
        return None
    # ---- orient + size
    me = o.data
    if W["tip"] == "-X":
        me.transform(Matrix.Rotation(math.pi, 4, "Z"))
    elif W["tip"] == "+Z":
        me.transform(Matrix.Rotation(math.radians(90), 4, "Y"))
    mn, mx = C.bounds([o])
    s = W["length"] / (mx.x - mn.x)
    me.transform(Matrix.Scale(s, 4) @ Matrix.Translation(-(mn + mx) / 2))
    me.update()
    # ---- textures
    mat = me.materials[0]
    nt = mat.node_tree
    bsdf = next(nd for nd in nt.nodes if nd.type == "BSDF_PRINCIPLED")
    col_im = upstream(nt, bsdf.inputs["Base Color"])
    nrm_im = upstream(nt, bsdf.inputs["Normal"])
    r_im, r_ch = upstream(nt, bsdf.inputs["Roughness"], True)
    m_im, m_ch = upstream(nt, bsdf.inputs["Metallic"], True)
    ex = os.path.join(C.EXPORT, gid)
    os.makedirs(ex, exist_ok=True)
    img = {"ColorMap": save(ex, gid, "ColorMap", pixels(col_im)[..., :3], False)}
    if nrm_im:
        img["NormalMap"] = save(ex, gid, "NormalMap", pixels(nrm_im)[..., :3], True)
    if r_im:
        a = pixels(r_im)
        img["RoughnessMap"] = save(ex, gid, "RoughnessMap", np.repeat(a[..., (r_ch or 0):(r_ch or 0) + 1], 3, axis=2), True)
    else:
        img["RoughnessMap"] = save(ex, gid, "RoughnessMap", np.full((64, 64, 3), float(bsdf.inputs["Roughness"].default_value if not r_im else 0.6), np.float32), True)
    if m_im:
        a = pixels(m_im)
        img["MetalnessMap"] = save(ex, gid, "MetalnessMap", np.repeat(a[..., (m_ch or 0):(m_ch or 0) + 1], 3, axis=2), True)
    else:
        img["MetalnessMap"] = save(ex, gid, "MetalnessMap", np.full((64, 64, 3), float(bsdf.inputs["Metallic"].default_value), np.float32), True)
    log(tag, "tex", {k: (v.name, tuple(v.size)) if v else None for k, v in
                     (("col", col_im), ("nrm", nrm_im), ("rough", r_im), ("metal", m_im))}, "rough ch", r_ch, "metal ch", m_ch)
    # game material (what Roblox gets)
    gm = bpy.data.materials.new("WeaponTex_" + gid)
    gm.use_nodes = True
    g = gm.node_tree
    b = next(nd for nd in g.nodes if nd.type == "BSDF_PRINCIPLED")

    def node(im, sock):
        t = g.nodes.new("ShaderNodeTexImage")
        t.image = im
        g.links.new(t.outputs["Color"], sock)
    node(img["ColorMap"], b.inputs["Base Color"])
    node(img["RoughnessMap"], b.inputs["Roughness"])
    node(img["MetalnessMap"], b.inputs["Metallic"])
    if "NormalMap" in img:
        nm = g.nodes.new("ShaderNodeNormalMap")
        node(img["NormalMap"], nm.inputs["Color"])
        g.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    me.materials.clear()
    me.materials.append(gm)
    o.name = me.name = f"Weapon_{gid}_Body"
    # ---- export (+X -> +Y)
    mn, mx = C.bounds([o])
    G = Matrix.Rotation(math.radians(90), 4, "Z")
    me.transform(G)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    fbx = os.path.join(ex, gid + "_GAME.fbx")
    bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, axis_forward="-Z", axis_up="Y",
                             apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=True, use_mesh_modifiers=True,
                             mesh_smooth_type="FACE", use_tspace=True, object_types={"MESH"}, path_mode="COPY", embed_textures=True)
    me.transform(G.inverted())
    size = [round(mx[i] - mn[i], 3) for i in range(3)]
    json.dump({"game_id": gid, "source": os.path.relpath(path, C.ROOT), "studs_per_metre": 1.0, "body_centre": [0, 0, 0],
               "size_studs_model_space": size, "parts": ["Body"], "reload": None, "tris": n,
               "maps": sorted(img)}, open(os.path.join(ex, gid + "_game.json"), "w"), indent=1)
    # ---- review renders
    C.setup_render(res=(1600, 900))
    c = (mn + mx) / 2
    ortho = max(mx.x - mn.x, (mx.z - mn.z) * 16 / 9) * 1.12
    C.shoot(os.path.join(C.RENDERS, tag + "_tex_side.png"), (0, -1, 0), c, ortho)
    C.shoot(os.path.join(C.RENDERS, tag + "_tex_34.png"), (0.55, -1, 0.35), c, ortho * 1.15)
    log(tag, "OK", gid, "tris", n, "size", size)
    return n


for fac, tag, path in C.sources():
    if flt and flt not in (fac, tag):
        continue
    W = C.CATALOG.get(tag)
    if not W:
        log("NOT IN CATALOG", fac, tag, path)
        continue
    try:
        build(tag, path, W)
    except Exception:
        import traceback
        log("FAILED", tag, traceback.format_exc())
log("DONE")
