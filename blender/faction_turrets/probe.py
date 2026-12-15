"""Probe the owner's Meshy faction turrets (read only): tris, size, loose-part count, textures, two renders each.

    blender -b --factory-startup --python probe.py
Writes renders/probe/<tag>_{y,x}.png and renders/probe.json.
"""
import json
import os
import sys

import bpy
import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

OUT = os.path.join(C.RENDERS, "probe")
os.makedirs(OUT, exist_ok=True)
report = {}
for fac, tag, path in C.sources():
    C.reset()
    try:
        o = C.import_any(path)
    except Exception as e:
        report[tag] = {"faction": fac, "path": path, "error": repr(e)}
        continue
    mn, mx = C.bounds([o])
    bm = bmesh.new()
    bm.from_mesh(o.data)
    seen, islands = set(), 0
    for v in bm.verts:
        if v.index in seen:
            continue
        islands += 1
        stack = [v]
        seen.add(v.index)
        while stack:
            x = stack.pop()
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen:
                    seen.add(y.index)
                    stack.append(y)
    bm.free()
    texs = []
    for m in o.data.materials:
        if m and m.use_nodes:
            texs += [(n.image.name, tuple(n.image.size)) for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]
    report[tag] = {"faction": fac, "path": path, "tris": C.tris(o), "islands": islands, "materials": len(o.data.materials),
                   "size": [round(mx[i] - mn[i], 3) for i in range(3)], "min": [round(v, 3) for v in mn], "textures": texs}
    C.setup_render(res=(700, 520))
    c = (mn + mx) / 2
    span = max(mx - mn) * 1.15
    C.shoot(os.path.join(OUT, tag + "_y.png"), (0, -1, 0), c, span)
    C.shoot(os.path.join(OUT, tag + "_x.png"), (1, 0, 0), c, span)
    json.dump(report, open(os.path.join(C.RENDERS, "probe.json"), "w"), indent=1)
open(os.path.join(C.RENDERS, "probe_DONE.txt"), "w").write("DONE %d\n" % len(report))
