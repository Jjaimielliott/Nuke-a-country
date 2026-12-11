"""Build / bake / render / export a faction weapon headless.

blender -b --factory-startup --python run.py -- <module> <mode>
  mode "preview": build the high-poly + game mesh, render the high with its procedural materials
  mode "full":    also UV unwrap the game mesh, bake high -> low (normal, AO, colour, roughness,
                  metalness), render the GAME MESH with the baked maps, export FBX + GLB + PNGs
"""
import bpy, sys, os, math, time, traceback, importlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["td_breach", "preview"]
MODULE, MODE = args[0], args[1]
LOG = open(os.path.join(HERE, "renders", MODULE + "_log.txt"), "w")


def log(*a):
    LOG.write(" ".join(str(x) for x in a) + "\n")
    LOG.flush()


def tris(objs):
    n = 0
    for o in objs:
        o.data.calc_loop_triangles()
        n += len(o.data.loop_triangles)
    return n


def gpu():
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            devs = [d for d in prefs.devices if d.type == kind]
            if devs:
                for d in prefs.devices:
                    d.use = d.type == kind
                bpy.context.scene.cycles.device = "GPU"
                log("GPU", kind, [d.name for d in devs])
                return
        except Exception as e:
            log("gpu", kind, e)
    log("CPU rendering")


def build_level(W, level, mats):
    import wlib
    wlib.LEVEL["name"] = level
    wlib.PARTS.clear()
    t = time.time()
    W.build(mats)
    for ob, g in wlib.PARTS:  # anything sticking out of the weapon's envelope is broken geometry
        xs = [ (ob.matrix_world @ v.co) for v in ob.data.vertices ]
        lo_ = [min(v[i] for v in xs) for i in range(3)]; hi_ = [max(v[i] for v in xs) for i in range(3)]
        if max(abs(c) for c in lo_ + hi_) > 1.5:
            log("OUTLIER", level, ob.name, [round(x, 3) for x in lo_], [round(x, 3) for x in hi_])
    groups = {}
    for ob, g in wlib.PARTS:
        groups.setdefault(g, []).append(ob)
    out = {}
    for g, objs in groups.items():
        out[g] = wlib.join(objs, f"{level}_{g}")
    log(level, "built in %.1fs" % (time.time() - t), {g: tris([o]) for g, o in out.items()}, "total", tris(out.values()))
    return out


def stage(objs):
    """lights, world, camera rig for product shots"""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    gpu()
    sc.cycles.samples = 96
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 1800, 1000
    sc.render.film_transparent = False
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    w = bpy.data.worlds.new("studio")
    sc.world = w
    w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links
    bg = N["Background"]
    grad = N.new("ShaderNodeTexGradient")
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    ramp = N.new("ShaderNodeValToRGB")
    L.new(tc.outputs["Generated"], sep.inputs[0])
    L.new(sep.outputs["Z"], ramp.inputs["Fac"])
    ramp.color_ramp.elements[0].color = (0.010, 0.011, 0.013, 1)
    ramp.color_ramp.elements[1].color = (0.55, 0.57, 0.60, 1)
    ramp.color_ramp.elements[0].position = 0.40
    L.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.5
    # the camera sees a dark backdrop; reflections / lighting see the brighter studio gradient
    lp = N.new("ShaderNodeLightPath")
    dark = N.new("ShaderNodeBackground"); dark.inputs["Color"].default_value = (0.012, 0.013, 0.015, 1)
    mix = N.new("ShaderNodeMixShader")
    L.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
    L.new(bg.outputs[0], mix.inputs[1]); L.new(dark.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], N["World Output"].inputs["Surface"])

    def light(name, loc, energy, size, color=(1, 1, 1)):
        d = bpy.data.lights.new(name, "AREA")
        d.energy, d.size, d.color = energy, size, color
        o = bpy.data.objects.new(name, d)
        sc.collection.objects.link(o)
        o.location = loc
        tgt = bpy.data.objects.new(name + "_t", None)
        sc.collection.objects.link(tgt)
        tgt.location = (0.15, 0, 0)
        c = o.constraints.new("TRACK_TO")
        c.target = tgt
        return o
    light("key", (0.6, -1.1, 1.0), 40, 1.2, (1.0, 0.97, 0.93))
    light("fill", (-0.8, 0.9, 0.5), 14, 1.5, (0.85, 0.9, 1.0))
    light("rim", (-0.9, -0.4, 1.2), 28, 0.8)
    light("under", (0.2, -0.3, -0.9), 5, 1.5)


def shoot(path, direction, ortho=None, focus=(0.13, 0, -0.03), lens=60, dist=1.9):
    from mathutils import Vector
    sc = bpy.context.scene
    cam_d = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cam_d)
    sc.collection.objects.link(cam)
    f = Vector(focus)
    cam.location = f + Vector(direction).normalized() * dist
    cam.rotation_euler = (f - cam.location).to_track_quat("-Z", "Y").to_euler()
    if ortho:
        cam_d.type = "ORTHO"
        cam_d.ortho_scale = ortho
    else:
        cam_d.lens = lens
    cam_d.clip_start = 0.01
    sc.camera = cam
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)
    log("rendered", path)


BOUNDS = {}


def fx_shot(W, prefix):
    """optional still of the weapon's firing effects (module defines fx_shots)"""
    if hasattr(W, "fx_shots"):
        W.fx_shots(shoot, BOUNDS, os.path.join(HERE, "renders"), prefix)


def frame(objs):
    from mathutils import Vector
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo_ = Vector([min(p[i] for p in pts) for i in range(3)]); hi_ = Vector([max(p[i] for p in pts) for i in range(3)])
    BOUNDS["c"], BOUNDS["size"] = (lo_ + hi_) / 2, hi_ - lo_


def views(prefix, closeups=True, details=()):
    R = os.path.join(HERE, "renders")
    c, sz = tuple(BOUNDS["c"]), BOUNDS["size"]
    span = max(sz.x, sz.z * 1.8)
    shoot(os.path.join(R, prefix + "_34.png"), (0.55, -1.0, 0.32), focus=c, lens=60, dist=span * 2.15)
    shoot(os.path.join(R, prefix + "_right.png"), (0, -1, 0), focus=c, ortho=span * 1.12)
    shoot(os.path.join(R, prefix + "_left.png"), (0, 1, 0), focus=c, ortho=span * 1.12)
    shoot(os.path.join(R, prefix + "_top.png"), (0, -0.001, 1), focus=c, ortho=span * 1.12)
    if closeups:
        for i, (focus, direction, dist) in enumerate(details):
            shoot(os.path.join(R, prefix + "_detail%d.png" % (i + 1)), direction, focus=focus, lens=80, dist=dist)


def main():
    import wlib
    W = importlib.import_module(MODULE)
    if MODE == "anim":
        bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, MODULE + ".blend"))
        LOW = bpy.data.objects["LOW"]
        frame([LOW])
        parts = separate_parts(W, LOW)
        export_game(W, parts)
        reload_anim(W, parts)
        log("DONE")
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = W.materials()
    hi = build_level(W, "high", mats)
    lo = build_level(W, "low", mats)
    for o in lo.values():
        o.hide_render = True
    stage(list(hi.values()))
    frame(list(hi.values()))
    if MODE == "preview":
        views(MODULE + "_preview", details=getattr(W, "DETAILS", ()))
        fx_shot(W, MODULE + "_preview")
        log("DONE")
        return
    bake_and_export(W, mats, hi, lo)
    log("DONE")


def sheet(module):
    """all the game-mesh renders on one image (easy to look at on a phone)"""
    import numpy as np
    R = os.path.join(HERE, "renders")
    names = [n for n in sorted(os.listdir(R)) if n.startswith(module + "_game_") and n.endswith(".png")]
    order = ["_34", "_right", "_left", "_top"]
    names.sort(key=lambda n: next((i for i, k in enumerate(order) if k in n), 9))
    tiles = []
    for n in names:
        im = bpy.data.images.load(os.path.join(R, n))
        im.scale(900, 500)
        a = np.empty(900 * 500 * 4, dtype=np.float32); im.pixels.foreach_get(a)
        tiles.append(a.reshape(500, 900, 4))
    if not tiles:
        return
    while len(tiles) % 2:
        tiles.append(np.zeros((500, 900, 4), dtype=np.float32))
    rows = [np.concatenate([tiles[i], tiles[i + 1]], axis=1) for i in range(0, len(tiles), 2)]
    big = np.concatenate(list(reversed(rows)), axis=0)
    h, w = big.shape[:2]
    out = bpy.data.images.new(module + "_sheet", w, h, alpha=False)
    out.pixels.foreach_set(big.ravel())
    out.filepath_raw = os.path.join(R, module + "_SHEET.png"); out.file_format = "PNG"; out.save()
    log("sheet", out.filepath_raw)


def select_only(objs, active):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active


def bake_and_export(W, mats, hi, lo):
    import numpy as np
    import wlib
    sc = bpy.context.scene
    R = os.path.join(HERE, "renders")
    EX = os.path.join(HERE, "export", W.ID)
    os.makedirs(EX, exist_ok=True)
    SIZE = 2048

    # game mesh: one material per Roblox part, one shared UV atlas
    groups = sorted(lo.keys())
    gmats = {}
    for g in groups:
        m = bpy.data.materials.new("LOW_" + g)
        m.use_nodes = True
        gmats[g] = m
        lo[g].data.materials.clear()
        lo[g].data.materials.append(m)
        lo[g].hide_render = False
    HIGH = wlib.join(list(hi.values()), "HIGH")
    # texture sets: by default one atlas for the whole gun. TEXTURE_SETS = "per_group" gives every mesh group its own
    # 1024 set (Roblox caps a texture at 1024 but each MeshPart has its own SurfaceAppearance -> far more texels).
    sets = getattr(W, "TEXTURE_SETS", None)
    if sets == "per_group":
        sets = {g: [g] for g in groups if "_" not in g and g != "Glow"}  # static Body / Dark / Trim: one set each
        for g in groups:
            if g.endswith("Glow"):  # glow renders as plain neon in game: rides along in the Trim set
                (sets.get("Trim") or next(iter(sets.values()))).append(g)
            elif "_" in g:  # moving parts share one "Rig" set
                sets.setdefault("Rig", []).append(g)
    if not sets:
        sets = {"": list(groups)}
    W._texset = {g: sn for sn, ms in sets.items() for g in ms}
    sc.render.bake.margin = 12
    common = dict(use_selected_to_active=True, cage_extrusion=0.0025, max_ray_distance=0.008, margin=12)
    t0 = time.time()
    surf = list(mats.values())
    set_objs = []
    for sn, members in sets.items():
        SO = wlib.join([lo[g] for g in members], "LOWSET_" + (sn or "all"))
        set_objs.append(SO)
        select_only([SO], SO)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=0.004, area_weight=0.6)
        bpy.ops.uv.pack_islands(margin=0.004, rotate=True)
        bpy.ops.object.mode_set(mode="OBJECT")
        tag = W.ID + ("_" + sn if sn else "")
        imgs = {}
        for ch, colour in (("color", True), ("rough", False), ("metal", False), ("normal", False), ("ao", False)):
            im = bpy.data.images.new(tag + "_" + ch, SIZE, SIZE, alpha=False, float_buffer=False)
            im.colorspace_settings.name = "sRGB" if colour else "Non-Color"
            imgs[ch] = im

        def target(ch):
            for g in members:
                N = gmats[g].node_tree.nodes
                t = N.get("TARGET") or N.new("ShaderNodeTexImage")
                t.name = "TARGET"
                t.image = imgs[ch]
                N.active = t

        select_only([HIGH, SO], SO)
        sc.cycles.samples = 8
        target("normal"); bpy.ops.object.bake(type="NORMAL", **common)
        sc.cycles.samples = 128
        target("ao"); bpy.ops.object.bake(type="AO", **common)
        sc.cycles.samples = 64
        for ch, key in (("color", "CH_color"), ("rough", "CH_rough"), ("metal", "CH_metal")):
            wlib.set_bake_channel(surf, key)
            target(ch)
            bpy.ops.object.bake(type="EMIT", **common)
        wlib.set_bake_channel(surf, None)
        log("baked set", sn or "all", members, "%.0fs" % (time.time() - t0))

        # Roblox has no AO slot: multiply it into the colour map. Save everything at 1024.
        col = np.empty(SIZE * SIZE * 4, dtype=np.float32); imgs["color"].pixels.foreach_get(col)
        ao = np.empty(SIZE * SIZE * 4, dtype=np.float32); imgs["ao"].pixels.foreach_get(ao)
        out = bpy.data.images.new(tag + "_ColorMap", SIZE, SIZE, alpha=False)
        mixed = col.copy()
        for c in range(3):
            mixed[c::4] = col[c::4] * (0.35 + 0.65 * ao[c::4])
        out.pixels.foreach_set(mixed)
        final = {"ColorMap": out, "NormalMap": imgs["normal"], "RoughnessMap": imgs["rough"], "MetalnessMap": imgs["metal"], "AO": imgs["ao"]}
        for name, im in final.items():
            im.scale(1024, 1024)
            im.filepath_raw = os.path.join(EX, f"{tag}_{name}.png")
            im.file_format = "PNG"
            im.save()
        final["NormalMap"].colorspace_settings.name = "Non-Color"

        # preview material = exactly what Roblox gets (colour+AO, normal, roughness, metalness)
        for g in members:
            m = gmats[g]
            nt = m.node_tree; N, L = nt.nodes, nt.links
            N.clear()
            outn = N.new("ShaderNodeOutputMaterial"); b = N.new("ShaderNodeBsdfPrincipled")
            L.new(b.outputs[0], outn.inputs["Surface"])
            def tex(key, sock):
                t = N.new("ShaderNodeTexImage"); t.image = final[key]
                L.new(t.outputs["Color"], sock)
                return t
            tex("ColorMap", b.inputs["Base Color"])
            tex("RoughnessMap", b.inputs["Roughness"])
            tex("MetalnessMap", b.inputs["Metallic"])
            nm = N.new("ShaderNodeNormalMap"); tex("NormalMap", nm.inputs["Color"]); L.new(nm.outputs["Normal"], b.inputs["Normal"])
            if g in getattr(W, "TRANSLUCENT", {}):  # energy that should read see-through (e.g. a hard-light blade aura)
                b.inputs["Alpha"].default_value = float(W.TRANSLUCENT[g])
                for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
                    try:
                        setattr(m, attr, val)
                    except Exception:
                        pass
            if g.endswith("Glow"):
                t = N.new("ShaderNodeTexImage"); t.image = final["ColorMap"]
                L.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = float(getattr(W, "GLOW_PREVIEW", 6.0))
    log("textures saved")
    LOW = wlib.join(set_objs, "LOW")
    HIGH.hide_render = True
    LOW.hide_render = False
    log("game mesh tris", tris([LOW]))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, MODULE + ".blend"))
    views(MODULE + "_game", details=getattr(W, "DETAILS", ()))
    sheet(MODULE)
    fx_shot(W, MODULE + "_game")

    # export: one MeshPart per group (Roblox limit ~20k tris each), named like the game expects
    parts = separate_parts(W, LOW)
    select_only(parts, parts[0])
    bpy.ops.export_scene.fbx(filepath=os.path.join(EX, W.ID + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_UNITS",
                             object_types={"MESH"}, mesh_smooth_type="FACE", use_tspace=True, path_mode="STRIP")
    bpy.ops.export_scene.gltf(filepath=os.path.join(EX, W.ID + ".glb"), use_selection=True, export_format="GLB")
    log("exported", EX)
    export_game(W, parts)
    reload_anim(W, parts)


STUDS_PER_METRE = 4.0  # matches the size of the existing game weapons (the Ranger is ~4 studs long)


def export_game(W, parts):
    """FBX in the game's convention (same settings as blender/weapons2.py): barrel along +Y, grip near
    the origin, 1 unit = 1 stud, parts named Weapon_<GAME_ID>_<[Tag_]Group>, textures embedded.
    Also writes <ID>_game.json, which make_rigs.py turns into src/shared/WeaponRigs.lua."""
    import json
    from mathutils import Matrix, Vector
    gid = getattr(W, "GAME_ID", None)
    if not gid:
        log("no GAME_ID, skipping game export")
        return
    EX = os.path.join(HERE, "export", W.ID)
    s = STUDS_PER_METRE
    G = Matrix.Rotation(math.radians(90), 4, "Z") @ Matrix.Scale(s, 4)  # model +X (muzzle) -> +Y
    body = next((o for o in parts if o.name == f"Weapon_{W.ID}_Body"), parts[0])
    pts = [body.matrix_world @ v.co for v in body.data.vertices]
    centre = [(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in range(3)]

    texmats = {}
    def texmat(sn):
        if sn in texmats:
            return texmats[sn]
        tag = W.ID + ("_" + sn if sn else "")
        tex = bpy.data.materials.new("WeaponTex_" + gid + ("_" + sn if sn else ""))
        tex.use_nodes = True
        N, L = tex.node_tree.nodes, tex.node_tree.links
        bsdf = N["Principled BSDF"]
        def img(name, sock, noncolor):
            t = N.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(os.path.join(EX, f"{tag}_{name}.png"), check_existing=True)
            if noncolor:
                t.image.colorspace_settings.name = "Non-Color"
            L.new(t.outputs["Color"], sock)
        img("ColorMap", bsdf.inputs["Base Color"], False)
        img("RoughnessMap", bsdf.inputs["Roughness"], True)
        img("MetalnessMap", bsdf.inputs["Metallic"], True)
        nm = N.new("ShaderNodeNormalMap")
        img("NormalMap", nm.inputs["Color"], True)
        L.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
        texmats[sn] = tex
        return tex
    texset = getattr(W, "_texset", {})
    glow = bpy.data.materials.new("WeaponGlow_" + gid)

    saved = []
    for o in parts:
        saved.append((o, o.name, o.matrix_world.copy(), list(o.data.materials)))
        o.data.transform(G @ o.matrix_world)
        o.matrix_world = Matrix.Identity(4)
        key = o.name[len(f"Weapon_{W.ID}_"):]
        o.name = f"Weapon_{gid}_{key}"
        o.data.materials.clear()
        o.data.materials.append(glow if key.endswith("Glow") else texmat(texset.get(key, "")))
    select_only(parts, parts[0])
    path = os.path.join(EX, gid + "_GAME.fbx")
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, axis_forward="-Z", axis_up="Y", apply_scale_options="FBX_SCALE_UNITS",
                             bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE", use_tspace=True,
                             object_types={"MESH"}, path_mode="COPY", embed_textures=True)
    keys = []
    for o, name, mw, mats_ in saved:
        o.data.transform(G.inverted())
        o.matrix_world = mw
        o.data.transform(mw.inverted())
        o.name = name
        o.data.materials.clear()
        for m in mats_:
            o.data.materials.append(m)
        keys.append(name[len(f"Weapon_{W.ID}_"):])
    with open(os.path.join(EX, W.ID + "_game.json"), "w") as fh:
        json.dump({"game_id": gid, "studs_per_metre": s, "body_centre": centre, "parts": sorted(keys),
                   "reload": getattr(W, "RELOAD", None)}, fh, indent=1)
    log("game export", path)


def separate_parts(W, LOW):
    """split the game mesh into one object per material = per Roblox MeshPart (static groups + moving parts)"""
    sc = bpy.context.scene
    select_only([LOW], LOW)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.separate(type="MATERIAL")
    bpy.ops.object.mode_set(mode="OBJECT")
    parts = [o for o in sc.objects if o.type == "MESH" and o.name.startswith("LOW")]
    for o in parts:
        g = o.data.materials[0].name.replace("LOW_", "")
        o.name = f"Weapon_{W.ID}_{g}"
        o.data.name = o.name
        log("part", o.name, tris([o]))
    return parts


def reload_anim(W, parts):
    """keyframe the weapon's RELOAD spec on its moving parts, render a preview video, write the keyframes as JSON.

    RELOAD = {"length": seconds, "pivots": {tag: (x, y, z)}, "tracks": {tag: [(t, (dx, dy, dz), (rx, ry, rz)[, scale]), ...]}}
    tag "Gun" moves the whole weapon (around pivots["Gun"]); other tags move the parts built inside rig(tag).
    Offsets are metres, rotations degrees (XYZ euler about the pivot), all relative to the rest pose.
    """
    import json
    spec = getattr(W, "RELOAD", None)
    if not spec:
        log("no RELOAD spec")
        return
    from mathutils import Vector
    sc = bpy.context.scene
    fps = 30
    sc.render.fps = fps
    sc.frame_start, sc.frame_end = 1, int(round(spec["length"] * fps)) + 1
    empties = {}

    def empty(tag, piv, parent=None):
        e = bpy.data.objects.new("RIG_" + tag, None)
        sc.collection.objects.link(e)
        e.location = piv
        e.rotation_mode = "XYZ"
        if parent:
            e.parent = parent
            e.matrix_parent_inverse = parent.matrix_world.inverted()
        bpy.context.view_layer.update()
        empties[tag] = e
        return e
    gun = empty("Gun", spec["pivots"].get("Gun", (0, 0, 0)))
    for tag, piv in spec["pivots"].items():
        if tag != "Gun":
            empty(tag, piv, gun)
    for o in parts:
        tag = next((t for t in empties if t != "Gun" and o.name.startswith(f"Weapon_{W.ID}_{t}_")), "Gun")
        e = empties[tag]
        o.parent = e
        o.matrix_parent_inverse = e.matrix_world.inverted()
    for tag, keys in spec["tracks"].items():
        e = empties[tag]
        base = Vector(spec["pivots"].get(tag, (0, 0, 0)))  # parent inverses were taken at rest, so locals stay in world space
        for k in keys:
            t, d, r = k[0], k[1], k[2]
            sc_ = k[3] if len(k) > 3 else 1.0
            f = 1 + t * fps
            e.location = base + Vector(d)
            e.rotation_euler = [math.radians(a) for a in r]
            e.scale = (sc_, sc_, sc_)
            for path in ("location", "rotation_euler", "scale"):
                e.keyframe_insert(path, frame=f)
    EX = os.path.join(HERE, "export", W.ID)
    with open(os.path.join(EX, W.ID + "_reload.json"), "w") as fh:
        json.dump({"id": W.ID, "units": "metres/degrees, Blender axes (X muzzle, Y left, Z up)", **spec}, fh, indent=1)
    log("reload keys written")
    if hasattr(W, "reload_fx"):  # weapon-specific preview effects (steam, glow), video only
        W.reload_fx(sc, empties, fps)

    # preview video: same 3/4 camera as the product shots, pulled back so dropped parts stay in frame
    try:
        sc.render.engine = "BLENDER_EEVEE_NEXT"
    except Exception:
        sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    vid = os.path.join(HERE, "renders", MODULE + "_reload.mp4")
    ok = False
    try:
        try:
            sc.render.image_settings.media_type = "VIDEO"
        except Exception:
            pass
        sc.render.image_settings.file_format = "FFMPEG"
        sc.render.ffmpeg.format = "MPEG4"
        sc.render.ffmpeg.codec = "H264"
        sc.render.ffmpeg.constant_rate_factor = "HIGH"
        ok = True
    except Exception as ex:
        log("ffmpeg unavailable", ex)
    c, sz = tuple(BOUNDS["c"]), BOUNDS["size"]
    span = max(sz.x, sz.z * 1.8)
    cam_d = bpy.data.cameras.new("animcam")
    cam = bpy.data.objects.new("animcam", cam_d)
    sc.collection.objects.link(cam)
    f = Vector(c) + Vector((0, 0, -0.06 * span))
    cam.location = f + Vector((0.55, -1.0, 0.32)).normalized() * span * 2.5
    cam.rotation_euler = (f - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_d.lens = 60
    cam_d.clip_start = 0.01
    sc.camera = cam
    sc.render.filepath = vid if ok else os.path.join(HERE, "renders", MODULE + "_reload_")
    bpy.ops.render.render(animation=True)
    log("reload video", sc.render.filepath)
    filmstrip(spec["length"])


def filmstrip(length, n=8):
    """n evenly spaced stills of the reload on one 4x2 image, for quick checking"""
    import numpy as np
    sc = bpy.context.scene
    R = os.path.join(HERE, "renders")
    try:
        sc.render.image_settings.media_type = "IMAGE"
    except Exception:
        pass
    sc.render.image_settings.file_format = "PNG"
    sc.render.resolution_x, sc.render.resolution_y = 640, 360
    tiles = []
    for i in range(n):
        f = 1 + int(round(i / (n - 1) * length * sc.render.fps))
        sc.frame_set(f)
        p = os.path.join(R, "_strip_tmp.png")
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(p, check_existing=False)
        a = np.empty(640 * 360 * 4, dtype=np.float32); im.pixels.foreach_get(a)
        tiles.append(a.reshape(360, 640, 4))
        bpy.data.images.remove(im)
    rows = [np.concatenate(tiles[r * 4:(r + 1) * 4], axis=1) for r in range(n // 4)]
    big = np.concatenate(list(reversed(rows)), axis=0)
    h, w = big.shape[:2]
    out = bpy.data.images.new(MODULE + "_strip", w, h, alpha=False)
    out.pixels.foreach_set(big.ravel())
    out.filepath_raw = os.path.join(R, MODULE + "_RELOAD_STRIP.png"); out.file_format = "PNG"; out.save()
    os.remove(os.path.join(R, "_strip_tmp.png"))
    log("strip", out.filepath_raw)


try:
    main()
except Exception:
    log(traceback.format_exc())
    log("FAILED")
LOG.close()
