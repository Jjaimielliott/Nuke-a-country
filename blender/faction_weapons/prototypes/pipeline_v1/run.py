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
    LOW = wlib.join([lo[g] for g in groups], "LOW")
    HIGH = wlib.join(list(hi.values()), "HIGH")
    select_only([LOW], LOW)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=0.004, area_weight=0.6)
    bpy.ops.uv.pack_islands(margin=0.004, rotate=True)
    bpy.ops.object.mode_set(mode="OBJECT")
    log("uv done")

    imgs = {}
    for ch, colour in (("color", True), ("rough", False), ("metal", False), ("normal", False), ("ao", False)):
        im = bpy.data.images.new(W.ID + "_" + ch, SIZE, SIZE, alpha=False, float_buffer=False)
        im.colorspace_settings.name = "sRGB" if colour else "Non-Color"
        imgs[ch] = im

    def target(ch):
        for m in gmats.values():
            N = m.node_tree.nodes
            t = N.get("TARGET") or N.new("ShaderNodeTexImage")
            t.name = "TARGET"
            t.image = imgs[ch]
            N.active = t

    sc.render.bake.margin = 12
    select_only([HIGH, LOW], LOW)
    common = dict(use_selected_to_active=True, cage_extrusion=0.0025, max_ray_distance=0.008, margin=12)
    t0 = time.time()
    sc.cycles.samples = 8
    target("normal"); bpy.ops.object.bake(type="NORMAL", **common); log("baked normal %.0fs" % (time.time() - t0))
    sc.cycles.samples = 128
    target("ao"); bpy.ops.object.bake(type="AO", **common); log("baked ao %.0fs" % (time.time() - t0))
    sc.cycles.samples = 64
    surf = list(mats.values())
    for ch, key in (("color", "CH_color"), ("rough", "CH_rough"), ("metal", "CH_metal")):
        wlib.set_bake_channel(surf, key)
        target(ch)
        bpy.ops.object.bake(type="EMIT", **common)
        log("baked", ch, "%.0fs" % (time.time() - t0))
    wlib.set_bake_channel(surf, None)

    # Roblox has no AO slot: multiply it into the colour map. Save everything at 1024.
    col = np.empty(SIZE * SIZE * 4, dtype=np.float32); imgs["color"].pixels.foreach_get(col)
    ao = np.empty(SIZE * SIZE * 4, dtype=np.float32); imgs["ao"].pixels.foreach_get(ao)
    out = bpy.data.images.new(W.ID + "_ColorMap", SIZE, SIZE, alpha=False)
    mixed = col.copy()
    for c in range(3):
        mixed[c::4] = col[c::4] * (0.35 + 0.65 * ao[c::4])
    out.pixels.foreach_set(mixed)
    final = {"ColorMap": out, "NormalMap": imgs["normal"], "RoughnessMap": imgs["rough"], "MetalnessMap": imgs["metal"], "AO": imgs["ao"]}
    for name, im in final.items():
        im.scale(1024, 1024)
        im.filepath_raw = os.path.join(EX, f"{W.ID}_{name}.png")
        im.file_format = "PNG"
        im.save()
    final["NormalMap"].colorspace_settings.name = "Non-Color"
    log("textures saved")

    # preview material = exactly what Roblox gets (colour+AO, normal, roughness, metalness)
    for g, m in gmats.items():
        nt = m.node_tree; N, L = nt.nodes, nt.links
        N.clear()
        outn = N.new("ShaderNodeOutputMaterial"); b = N.new("ShaderNodeBsdfPrincipled")
        L.new(b.outputs[0], outn.inputs["Surface"])
        def tex(key, sock, noncolor=True):
            t = N.new("ShaderNodeTexImage"); t.image = final[key]
            L.new(t.outputs["Color"], sock)
            return t
        tex("ColorMap", b.inputs["Base Color"])
        tex("RoughnessMap", b.inputs["Roughness"])
        tex("MetalnessMap", b.inputs["Metallic"])
        nm = N.new("ShaderNodeNormalMap"); tex("NormalMap", nm.inputs["Color"]); L.new(nm.outputs["Normal"], b.inputs["Normal"])
        if g == "Glow":
            t = N.new("ShaderNodeTexImage"); t.image = final["ColorMap"]
            L.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 6.0
    HIGH.hide_render = True
    LOW.hide_render = False
    log("game mesh tris", tris([LOW]))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, MODULE + ".blend"))
    views(MODULE + "_game", details=getattr(W, "DETAILS", ()))
    sheet(MODULE)

    # export: one MeshPart per group (Roblox limit ~20k tris each), named like the game expects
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
    select_only(parts, parts[0])
    bpy.ops.export_scene.fbx(filepath=os.path.join(EX, W.ID + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_UNITS",
                             object_types={"MESH"}, mesh_smooth_type="FACE", use_tspace=True, path_mode="STRIP")
    bpy.ops.export_scene.gltf(filepath=os.path.join(EX, W.ID + ".glb"), use_selection=True, export_format="GLB")
    log("exported", EX)


try:
    main()
except Exception:
    log(traceback.format_exc())
    log("FAILED")
LOG.close()
