"""Normalise one weapon and write review aids: renders/<tag>_an_side.png / _an_top.png and <tag>_an.json
(ortho scale, the weapon's bounds and every separate piece's bounds, in studs). Read-only on source/.
    blender -b --factory-startup --python analyze.py -- <tag>
"""
import json
import os
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import axiom_common as C  # noqa: E402

tag = sys.argv[sys.argv.index("--") + 1]
C.reset()
o = C.load(tag)
bm = bmesh.new()
bm.from_mesh(o.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bm.faces.ensure_lookup_table()
seen, islands = set(), []
for f in bm.faces:
    if f.index in seen:
        continue
    stack, faces = [f], []
    seen.add(f.index)
    while stack:
        g = stack.pop()
        faces.append(g)
        for e in g.edges:
            for h in e.link_faces:
                if h.index not in seen:
                    seen.add(h.index)
                    stack.append(h)
    pts = [v.co for g in faces for v in g.verts]
    islands.append(dict(faces=len(faces), min=[round(min(p[i] for p in pts), 3) for i in range(3)],
                        max=[round(max(p[i] for p in pts), 3) for i in range(3)]))
islands.sort(key=lambda d: -d["faces"])
mn, mx = C.bounds([o])
ortho = (mx.x - mn.x) * 1.1
C.setup_render()
c = (mn + mx) / 2
C.shoot(os.path.join(C.RENDERS, tag + "_an_side.png"), (0, -1, 0), c, ortho)
C.shoot(os.path.join(C.RENDERS, tag + "_an_top.png"), (0, 0, 1), c, ortho)
with open(os.path.join(C.RENDERS, tag + "_an.json"), "w") as fh:
    json.dump(dict(tag=tag, ortho=ortho, centre=list(c), min=list(mn), max=list(mx), tris=len(o.data.polygons),
                   blender=bpy.app.version_string, islands=islands), fh, indent=1)
