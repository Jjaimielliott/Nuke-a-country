import bpy, bmesh, math, json
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open("/tmp/nuke_lib.py").read())
exec(open("/tmp/gen2/lib2.py").read())
for k, v in {"Body": ((0.22, 0.24, 0.26), 0.5, 0.5), "Trim": ((0.12, 0.13, 0.15), 0.6, 0.45),
             "Dark": ((0.07, 0.07, 0.08), 0.8, 0.35), "Skin": ((0.35, 0.75, 0.95), 0.1, 0.15)}.items():
    MATS[k] = v

# =====================================================================
#  DROP TROOPER - an original sealed-armour soldier: domed helmet with a
#  wide curved visor, hard chest plate, shoulder pauldrons, forearm and
#  shin guards, thigh pouches, drop pack. Stands ~5.6 units tall, Z-up,
#  facing +Y. Parts: Soldier_<Body|Trim|Dark|Skin>  (Skin = the visor)
# =====================================================================
S = {k: Piece() for k in ("Body", "Trim", "Dark", "Skin")}

def plate(part, size, loc, rot=None, bev=0.08):
    S[part].box(size, loc, rot=rot, bevel=bev)

# ---------------- legs: boots, shin guards, knee caps, thigh armour
for sx in (-1, 1):
    x = sx * 0.42
    S["Dark"].box((0.62, 1.05, 0.34), (x, 0.16, 0.17), bevel=0.1)           # boot
    S["Trim"].box((0.66, 0.42, 0.14), (x, 0.44, 0.1))                        # toe cap
    S["Dark"].box((0.52, 0.5, 0.2), (x, -0.16, 0.12), bevel=0.08)            # heel
    S["Body"].cyl(0.3, 0.26, 1.15, (x, 0, 0.92), axis='Z', segs=18)          # shin
    S["Body"].box((0.56, 0.44, 1.0), (x, 0.08, 0.95), bevel=0.14)            # shin guard
    S["Trim"].box((0.26, 0.12, 0.85), (x + sx * 0.3, 0.06, 0.95))
    S["Dark"].sphere(0.33, (x, 0.06, 1.52), scale=(1, 1, 0.85), segs=20, rings=10)   # knee
    S["Trim"].box((0.5, 0.42, 0.14), (x, 0.1, 1.68))
    S["Body"].cyl(0.36, 0.33, 1.25, (x, 0, 2.1), axis='Z', segs=18)          # thigh
    S["Body"].box((0.62, 0.52, 1.0), (x, 0.03, 2.2), bevel=0.16)             # thigh plate
    S["Dark"].box((0.34, 0.3, 0.46), (x + sx * 0.36, -0.08, 2.0), bevel=0.08)  # pouch
    S["Trim"].box((0.36, 0.32, 0.1), (x + sx * 0.36, -0.08, 2.2))
S["Dark"].box((0.95, 0.56, 0.5), (0, 0, 2.78), bevel=0.14)                   # hips
S["Trim"].box((1.0, 0.6, 0.16), (0, 0, 3.0))                                 # belt
for k in range(3):
    S["Dark"].box((0.22, 0.2, 0.26), ((k - 1) * 0.3, 0.32, 2.92), bevel=0.05)

# ---------------- torso: hard chest plate over a sealed under-suit
S["Dark"].cyl(0.52, 0.56, 1.1, (0, 0, 3.55), axis='Z', segs=20)              # under-suit
S["Body"].box((1.18, 0.74, 1.3), (0, 0.02, 3.72), bevel=0.2)                 # chest plate
S["Body"].box((1.0, 0.66, 0.5), (0, 0, 4.42), bevel=0.18)                    # upper chest
S["Trim"].box((1.22, 0.2, 0.5), (0, 0.4, 3.95))                              # chest ridge
S["Trim"].box((0.55, 0.22, 0.9), (0, 0.42, 3.72))                            # sternum plate
S["Dark"].box((0.28, 0.16, 0.5), (0, 0.5, 3.75), bevel=0.05)
S["Skin"].box((0.2, 0.12, 0.12), (0.34, 0.46, 4.2))                          # chest light
S["Trim"].box((1.22, 0.66, 0.16), (0, 0, 3.12))                              # waist seal
for k in range(3):                                                            # ab segments
    S["Dark"].box((0.86, 0.62, 0.13), (0, 0, 3.22 + k * 0.17), bevel=0.04)
# back: drop pack with thrusters
S["Dark"].box((0.92, 0.42, 1.0), (0, -0.52, 3.85), bevel=0.16)
S["Trim"].box((0.96, 0.12, 0.2), (0, -0.72, 4.2))
for sx in (-1, 1):
    S["Dark"].cyl(0.17, 0.14, 0.4, (sx * 0.3, -0.7, 3.42), axis='Z', segs=14)
    S["Skin"].cyl(0.12, 0.1, 0.12, (sx * 0.3, -0.7, 3.2), axis='Z', segs=12)
    S["Trim"].box((0.14, 0.3, 0.7), (sx * 0.42, -0.5, 3.95))

# ---------------- shoulders and arms
for sx in (-1, 1):
    x = sx * 0.78
    S["Body"].sphere(0.40, (x, 0, 4.26), scale=(1.05, 0.95, 0.62), segs=22, rings=11)   # pauldron
    S["Body"].box((0.5, 0.6, 0.42), (x + sx * 0.08, 0, 4.22), bevel=0.14)
    S["Trim"].box((0.42, 0.5, 0.12), (x + sx * 0.1, 0, 4.5))
    S["Dark"].box((0.3, 0.34, 0.14), (x + sx * 0.18, 0.18, 4.3))
    S["Dark"].cyl(0.24, 0.22, 0.85, (x, 0, 3.68), axis='Z', segs=16)                  # upper arm
    S["Body"].box((0.42, 0.42, 0.7), (x, 0, 3.7), bevel=0.12)
    S["Dark"].sphere(0.24, (x, 0, 3.22), segs=18, rings=9)                            # elbow
    S["Dark"].cyl(0.21, 0.19, 0.85, (x, 0, 2.82), axis='Z', segs=16)                  # forearm
    S["Body"].box((0.4, 0.4, 0.72), (x, 0, 2.82), bevel=0.12)                         # bracer
    S["Trim"].box((0.42, 0.14, 0.5), (x, 0.2, 2.82))
    S["Skin"].box((0.18, 0.1, 0.22), (x + sx * 0.2, 0.12, 2.98))                      # wrist display
    S["Dark"].box((0.3, 0.36, 0.32), (x, 0.04, 2.3), bevel=0.1)                       # glove

# ---------------- helmet: domed shell, wide curved visor, breather, antenna
S["Dark"].cyl(0.32, 0.36, 0.52, (0, 0, 4.66), axis='Z', segs=18)             # neck seal
S["Body"].box((0.86, 0.62, 0.3), (0, 0, 4.62), bevel=0.14)                   # collar
S["Trim"].cyl(0.42, 0.42, 0.1, (0, 0, 4.86), axis='Z', segs=22)
S["Body"].sphere(0.50, (0, -0.04, 5.18), scale=(1.0, 1.08, 0.94), segs=28, rings=14)   # shell
S["Body"].box((0.9, 0.9, 0.62), (0, -0.04, 5.02), bevel=0.24)
S["Trim"].box((0.2, 0.86, 0.2), (0, -0.04, 5.6))                            # crown ridge
# visor: a wide curved band of glass across the front
rings = []
for i in range(13):
    a = -1.0 + 2.0 * i / 12
    cx, cy = math.sin(a) * 0.46, math.cos(a) * 0.46
    rings.append([(cx, cy + 0.02, 5.26), (cx * 1.06, cy * 1.06 + 0.02, 5.26),
                  (cx * 1.06, cy * 1.06 + 0.02, 4.93), (cx, cy + 0.02, 4.93)])
loft(S["Skin"], rings, cap=False)
for i in range(13):                                                           # visor frame
    a = -1.08 + 2.16 * i / 12
    cx, cy = math.sin(a) * 0.49, math.cos(a) * 0.49
    S["Trim"].box((0.12, 0.12, 0.1), (cx, cy + 0.02, 5.34), rot=[('Z', -math.degrees(a))])
    S["Trim"].box((0.12, 0.12, 0.1), (cx, cy + 0.02, 4.86), rot=[('Z', -math.degrees(a))])
S["Dark"].box((0.42, 0.3, 0.26), (0, 0.42, 4.86), bevel=0.07)                # breather
for k in range(3):
    S["Trim"].box((0.3, 0.1, 0.05), (0, 0.56, 4.80 + k * 0.09))
S["Dark"].box((0.16, 0.2, 0.3), (0.46, 0.1, 5.1), bevel=0.05)                # side module
S["Skin"].box((0.07, 0.1, 0.1), (0.54, 0.1, 5.2))
S["Dark"].cyl(0.04, 0.03, 0.55, (-0.42, -0.2, 5.55), axis='Z', segs=8)       # antenna
S["Skin"].sphere(0.05, (-0.42, -0.2, 5.83), segs=10, rings=6)

c = coll("SoldierNew")
objs = [S[k].build(c, "Soldier_" + k, k, smooth=k in ("Body", "Skin")) for k in S]
finish(objs, 0.012, 2)

bpy.ops.object.select_all(action='DESELECT')
for o in c.objects:
    o.select_set(True)
bpy.context.view_layer.objects.active = c.objects[0]
bpy.ops.export_scene.fbx(filepath="/tmp/gen2/SoldierNew.fbx", use_selection=True, axis_forward='-Z', axis_up='Y',
                         apply_scale_options='FBX_SCALE_UNITS', bake_space_transform=True,
                         use_mesh_modifiers=True, mesh_smooth_type='FACE')
bpy.ops.wm.save_as_mainfile(filepath="/tmp/gen2/Soldier.blend")
dg = bpy.context.evaluated_depsgraph_get()
print(json.dumps({"tris": sum(len(o.evaluated_get(dg).data.polygons) for o in c.objects),
                  "height": round(max(v.co.z for o in c.objects for v in o.data.vertices), 2)}))
