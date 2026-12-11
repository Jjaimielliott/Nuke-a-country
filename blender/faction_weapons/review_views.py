"""Design-review renders: side, front 3/4, rear, two close-ups, wireframe and a material breakdown.
  blender -b --factory-startup --python review_views.py -- td_breach vy_plasma_rifle_v3
Writes renders/review/<module>_{side,front34,rear,close1,close2,wire,wireclose,materials}.png and
<module>_materials.json (material name -> breakdown colour). compose_review.py builds the sheet.
A module may define CLOSEUPS = [(label, focus_xyz, direction_xyz, distance), ...] (two entries);
otherwise the receiver / muzzle framing from compare.py is used.
"""
import bpy, sys, os, json, importlib

HERE = os.path.dirname(os.path.abspath(__file__))
mods = sys.argv[sys.argv.index("--") + 1:]
src = open(os.path.join(HERE, "run.py"), encoding="utf-8").read()
src = src[:src.rindex("try:\n    main()")]
sys.argv = [sys.argv[0], "--", "review", "none"]
exec(compile(src, "run.py", "exec"), globals())

OUT = os.path.join(HERE, "renders", "review")
os.makedirs(OUT, exist_ok=True)
PALETTE = [(0.62, 0.36, 0.95), (0.95, 0.55, 0.20), (0.30, 0.80, 0.45), (0.95, 0.85, 0.25), (0.25, 0.65, 0.95), (0.90, 0.30, 0.45),
           (0.70, 0.70, 0.75), (0.45, 0.30, 0.20), (0.20, 0.90, 0.85), (0.85, 0.45, 0.85), (0.55, 0.85, 0.20), (0.35, 0.40, 0.90),
           (0.95, 0.70, 0.60), (0.40, 0.55, 0.55)]


def emit(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    o = N.new("ShaderNodeOutputMaterial"); e = N.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = color; e.inputs["Strength"].default_value = strength
    L.new(e.outputs[0], o.inputs["Surface"])
    return m


def flat(name, rgb, rough=0.55):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = 0.0
    return m


for mod in mods:
    W = importlib.import_module(mod)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, mod + ".blend"))
    sc = bpy.context.scene
    gpu()
    sc.cycles.samples = 96
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    LOW, HIGH = bpy.data.objects["LOW"], bpy.data.objects.get("HIGH")
    for o in sc.objects:
        if o.type == "MESH":
            o.hide_render = o is not LOW
    frame([LOW])
    c, sz = tuple(BOUNDS["c"]), BOUNDS["size"]
    span = max(sz.x, sz.z * 2.05)  # 16:9 frame: tall weapons (pistols) must not crop vertically
    bz = getattr(W, "BORE_Z", c[2])
    hx = c[0] + sz.x / 2
    closeups = getattr(W, "CLOSEUPS", None) or [("receiver", (0.0, 0, 0.045), (0.5, -1.0, 0.45), 0.62),
                                                 ("muzzle", (hx - 0.085, 0, bz), (0.9, -0.8, 0.35), 0.42)]
    P = lambda n: os.path.join(OUT, f"{mod}_{n}.png")
    shoot(P("side"), (0, -1, 0), focus=c, ortho=span * 1.12)
    shoot(P("front34"), (1.0, -0.85, 0.35), focus=c, lens=60, dist=span * 2.15)
    shoot(P("rear"), (-1.0, -0.30, 0.22), focus=c, lens=60, dist=span * 2.0)
    for i, (label, f, direction, dist) in enumerate(closeups[:2]):
        shoot(P("close%d" % (i + 1)), direction, focus=f, lens=80, dist=dist)

    # material breakdown: the HIGH source mesh with every surface material flat-coloured
    legend = {}
    if HIGH:
        LOW.hide_render, HIGH.hide_render = True, False
        for i, slot in enumerate(HIGH.material_slots):
            if not slot.material:
                continue
            name = slot.material.name
            if name not in legend:
                legend[name] = PALETTE[len(legend) % len(PALETTE)]
            slot.material = flat("BRK_" + name, legend[name])
        shoot(P("materials"), (0.55, -1.0, 0.32), focus=c, lens=60, dist=span * 2.15)
        HIGH.hide_render, LOW.hide_render = True, False
    json.dump({"closeups": [cu[0] for cu in closeups[:2]], "materials": legend}, open(os.path.join(OUT, mod + "_review.json"), "w"), indent=1)

    # wireframe of the game mesh over dark clay
    wire = LOW.copy(); wire.data = LOW.data.copy(); sc.collection.objects.link(wire)
    wm = wire.modifiers.new("wire", "WIREFRAME"); wm.thickness = 0.00022; wm.use_replace = True; wm.use_even_offset = False
    wire.data.materials.clear(); wire.data.materials.append(emit("WIRE", (0.55, 0.85, 1.0, 1), 2.2))
    cm = flat("CLAY", (0.05, 0.055, 0.065), 0.6)
    for i in range(len(LOW.data.materials)):
        LOW.data.materials[i] = cm
    wire.hide_render = False
    shoot(P("wire"), (0, -1, 0), focus=c, ortho=span * 1.12)
    label, f, direction, dist = closeups[0]
    shoot(P("wireclose"), direction, focus=f, lens=80, dist=dist)
    log("done", mod)
log("DONE")
