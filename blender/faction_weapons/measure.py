"""Geometry audit of built weapons. Run headless:
  blender -b --factory-startup --python measure.py -- out.json td_breach vy_plasma_rifle ...
For each <module>.blend reports: triangles, mesh objects, loose parts (islands), surface area,
bounding box, triangle density, materials, and how much of the area is small 'detail' faces.
"""
import bpy, bmesh, sys, os, json
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index("--") + 1:]
out_path, mods = argv[0], argv[1:]
res = {}
for m in mods:
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, m + ".blend"))
    dg = bpy.context.evaluated_depsgraph_get()
    tris = area = 0.0
    islands = 0
    objs = 0
    groups = {}
    mats = set()
    small_area = 0.0
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    face_sizes = []
    for ob in bpy.context.scene.objects:
        if ob.type != "MESH" or ob.hide_render:
            continue
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        bm = bmesh.new(); bm.from_mesh(me); bm.transform(ob.matrix_world)
        objs += 1
        for s in ob.material_slots:
            if s.material: mats.add(s.material.name)
        t = sum(len(f.verts) - 2 for f in bm.faces)
        a = sum(f.calc_area() for f in bm.faces)
        tris += t; area += a
        for f in bm.faces:
            fa = f.calc_area()
            if fa < 2e-6:  # < ~1.4 mm square: bevel strips, bolts, fine detail
                small_area += fa
            face_sizes.append(fa)
        for v in bm.verts:
            for i in range(3):
                lo[i] = min(lo[i], v.co[i]); hi[i] = max(hi[i], v.co[i])
        # islands
        seen = set()
        for v in bm.verts:
            if v.index in seen: continue
            islands += 1
            stack = [v]
            while stack:
                x = stack.pop()
                if x.index in seen: continue
                seen.add(x.index)
                stack.extend(e.other_vert(x) for e in x.link_edges)
        key = ob.name.split("_")[-1] if "_" in ob.name else ob.name
        groups[key] = groups.get(key, 0) + t
        bm.free(); ev.to_mesh_clear()
    size = hi - lo
    face_sizes.sort()
    res[m] = {
        "tris": int(tris), "mesh_objects": objs, "loose_parts": islands, "materials": sorted(mats),
        "size_m": [round(x, 3) for x in size], "area_m2": round(area, 4),
        "tris_per_cm2": round(tris / (area * 1e4), 2),
        "detail_area_pct": round(100 * small_area / area, 1),
        "median_face_mm2": round(face_sizes[len(face_sizes) // 2] * 1e6, 2),
        "tris_by_group": groups,
    }
    print(m, res[m])
with open(out_path, "w") as f:
    json.dump(res, f, indent=1)
print("DONE")
