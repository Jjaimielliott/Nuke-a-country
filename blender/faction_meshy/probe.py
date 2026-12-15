"""Probe every source model: tris, mesh/material count, textures, raw bounding box, and three axis renders
(looking along -Y, -X and -Z of the raw import) so the muzzle direction can be decided per model.

    blender -b --factory-startup --python probe.py [-- <tag filter>]
Writes renders/probe/<tag>_{y,x,z}.png and renders/probe.json.
"""
import json
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

flt = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 1 else ""
OUT = os.path.join(C.RENDERS, "probe")
os.makedirs(OUT, exist_ok=True)
report = {}
jpath = os.path.join(C.RENDERS, "probe.json")
if os.path.exists(jpath):
    report = json.load(open(jpath))

for fac, tag, path in C.sources():
    if flt and flt not in tag:
        continue
    C.reset()
    try:
        o = C.import_any(path)
    except Exception as e:  # keep going; report it
        report[tag] = {"faction": fac, "path": path, "error": repr(e)}
        continue
    mn, mx = C.bounds([o])
    texs = []
    for m in o.data.materials:
        if m and m.use_nodes:
            texs += [(n.image.name, tuple(n.image.size)) for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]
    report[tag] = {"faction": fac, "path": path, "tris": C.tris(o), "materials": len(o.data.materials),
                   "size": [round(mx[i] - mn[i], 4) for i in range(3)], "min": [round(v, 4) for v in mn], "max": [round(v, 4) for v in mx],
                   "textures": texs}
    C.setup_render(res=(900, 520))
    c = (mn + mx) / 2
    span = max(mx - mn) * 1.15
    C.shoot(os.path.join(OUT, tag + "_y.png"), (0, -1, 0), c, span)   # looking along +Y: X right, Z up
    C.shoot(os.path.join(OUT, tag + "_z.png"), (0, 0, 1), c, span)    # from above: X right, Y up
    json.dump(report, open(jpath, "w"), indent=1)

json.dump(report, open(jpath, "w"), indent=1)
open(os.path.join(C.RENDERS, "probe_DONE.txt"), "w").write("DONE %d\n" % len(report))
