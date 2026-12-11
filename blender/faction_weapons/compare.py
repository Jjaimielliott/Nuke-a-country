"""Matched beauty + wireframe renders of built game meshes, for side-by-side quality reviews.
  blender -b --factory-startup --python compare.py -- td_breach vy_plasma_rifle vy_plasma_rifle_v2
Writes renders/compare/<module>_{beauty,detail1,detail2,wire,wiredetail}.png (the LOW game mesh with its
baked maps, same camera framing rules for every weapon). compose_compare.py builds the sheet.
"""
import bpy, sys, os, importlib

HERE = os.path.dirname(os.path.abspath(__file__))
mods = sys.argv[sys.argv.index("--") + 1:]
# reuse run.py's camera / render helpers without running its build
src = open(os.path.join(HERE, "run.py"), encoding="utf-8").read()
src = src[:src.rindex("try:\n    main()")]
sys.argv = [sys.argv[0], "--", "compare", "none"]
exec(compile(src, "run.py", "exec"), globals())

OUT = os.path.join(HERE, "renders", "compare")
os.makedirs(OUT, exist_ok=True)


def emit(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    o = N.new("ShaderNodeOutputMaterial"); e = N.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = color; e.inputs["Strength"].default_value = strength
    L.new(e.outputs[0], o.inputs["Surface"])
    return m


def clay():
    m = bpy.data.materials.new("CLAY")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.05, 0.055, 0.065, 1)
    b.inputs["Roughness"].default_value = 0.6
    return m


for mod in mods:
    W = importlib.import_module(mod)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, mod + ".blend"))
    sc = bpy.context.scene
    gpu()
    sc.cycles.samples = 96
    sc.render.resolution_x, sc.render.resolution_y = 1800, 1000
    LOW = bpy.data.objects["LOW"]
    for o in sc.objects:
        if o.type == "MESH":
            o.hide_render = o is not LOW
    frame([LOW])
    c, sz = tuple(BOUNDS["c"]), BOUNDS["size"]
    span = max(sz.x, sz.z * 1.8)
    bz = getattr(W, "BORE_Z", c[2])
    hx = c[0] + sz.x / 2
    # identical framing for every weapon: receiver at the origin, muzzle at the front end
    d = [((0.0, 0, 0.045), (0.5, -1.0, 0.45), 0.62), ((hx - 0.085, 0, bz), (0.9, -0.8, 0.35), 0.42)]
    P = lambda n: os.path.join(OUT, f"{mod}_{n}.png")
    shoot(P("beauty"), (0.55, -1.0, 0.32), focus=c, lens=60, dist=span * 2.15)
    for i, (f, direction, dist) in enumerate(d[:2]):
        shoot(P("detail%d" % (i + 1)), direction, focus=f, lens=80, dist=dist)
    # wireframe over dark clay: shows how the triangles are spent
    wire = LOW.copy(); wire.data = LOW.data.copy(); sc.collection.objects.link(wire)
    wm = wire.modifiers.new("wire", "WIREFRAME"); wm.thickness = 0.00022; wm.use_replace = True; wm.use_even_offset = False
    wire.data.materials.clear(); wire.data.materials.append(emit("WIRE", (0.55, 0.85, 1.0, 1), 2.2))
    cm = clay()
    for i in range(len(LOW.data.materials)):
        LOW.data.materials[i] = cm
    wire.hide_render = False
    shoot(P("wire"), (0.55, -1.0, 0.32), focus=c, lens=60, dist=span * 2.15)
    if d:
        f, direction, dist = d[0]
        shoot(P("wiredetail"), direction, focus=f, lens=80, dist=dist)
    log("done", mod)
log("DONE")
