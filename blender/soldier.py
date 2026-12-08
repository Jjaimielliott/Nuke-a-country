import bpy, bmesh, math, json
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open("/tmp/nuke_lib.py").read())
exec(open("/tmp/gen2/lib2.py").read())
for k, v in {"Body": ((0.22, 0.24, 0.26), 0.5, 0.5), "Trim": ((0.12, 0.13, 0.15), 0.6, 0.45),
             "Dark": ((0.07, 0.07, 0.08), 0.8, 0.35), "Skin": ((0.35, 0.75, 0.95), 0.1, 0.15)}.items():
    MATS[k] = v

# =====================================================================
#  TROOPS - four ranks, each split into limbs so the game can walk them.
#  Everything is modelled standing, feet at z = 0, facing +Y, world
#  coordinates kept (so all the groups assemble into one figure).
#    Civilian  - no armour, work clothes, cap
#    Militia   - vest, strap helmet, knee pads
#    Marine    - full plate, visor slit helmet, pauldrons
#    SpecOps   - sealed drop armour, wide visor, drop pack
#  Mesh names: Soldier_<Rank>_<Torso|ArmL|ArmR|LegL|LegR>_<Body|Trim|Dark|Skin>
#  Joints (model space, before the game scales it):
#    hip      z = 2.78
#    shoulder z = 4.26, x = +-0.78
# =====================================================================
HIP_Z, SHOULDER_Z, SHOULDER_X = 2.78, 4.26, 0.78
KEYS = ("Body", "Trim", "Dark", "Skin")


class Rig:
    def __init__(self):
        self.g = {}

    def grp(self, name):
        if name not in self.g:
            self.g[name] = {k: Piece() for k in KEYS}
        return self.g[name]


# --------------------------------------------------------------- legs
def legs(R, kind):
    for sx in (-1, 1):
        S = R.grp("Leg" + ("L" if sx < 0 else "R"))
        if kind == "Civilian":
            S["Body"].cyl(0.30, 0.27, 1.3, (sx * 0.4, 0, 2.1), axis='Z', segs=16)        # trouser thigh
            S["Body"].cyl(0.26, 0.24, 1.3, (sx * 0.4, 0, 0.95), axis='Z', segs=16)       # trouser shin
            S["Trim"].cyl(0.28, 0.28, 0.12, (sx * 0.4, 0, 1.58), axis='Z', segs=16)
            S["Dark"].box((0.5, 0.86, 0.26), (sx * 0.4, 0.1, 0.13), bevel=0.08)          # shoe
            S["Dark"].box((0.26, 0.24, 0.3), (sx * 0.4 + sx * 0.26, -0.05, 1.9), bevel=0.06)
            continue
        else:
            heavy = kind in ("Marine", "SpecOps")
            if not heavy:
                S["Body"].cyl(0.32, 0.29, 1.3, (sx * 0.42, 0, 2.1), axis='Z', segs=16)   # trouser thigh
                S["Dark"].box((0.34, 0.3, 0.42), (sx * 0.42 + sx * 0.32, -0.06, 2.0), bevel=0.07)
                S["Dark"].sphere(0.3, (sx * 0.42, 0.1, 1.5), scale=(1, 1, 0.8), segs=18, rings=9)  # knee pad
                S["Body"].cyl(0.28, 0.25, 1.2, (sx * 0.42, 0, 0.92), axis='Z', segs=16)  # shin
                S["Trim"].cyl(0.3, 0.3, 0.12, (sx * 0.42, 0, 0.42), axis='Z', segs=16)   # boot cuff
                S["Dark"].box((0.56, 0.98, 0.32), (sx * 0.42, 0.14, 0.16), bevel=0.1)    # boot
                S["Trim"].box((0.6, 0.4, 0.12), (sx * 0.42, 0.4, 0.1))
                continue
            w = 0.36
            S["Body"].cyl(w, w - 0.03, 1.25, (sx * 0.42, 0, 2.1), axis='Z', segs=18)     # thigh
            S["Body"].box((w * 1.7, 0.52, 1.0), (sx * 0.42, 0.03, 2.2), bevel=0.16)
            S["Dark"].box((0.34, 0.3, 0.46), (sx * 0.42 + sx * 0.36, -0.08, 2.0), bevel=0.08)
            S["Trim"].box((0.36, 0.32, 0.1), (sx * 0.42 + sx * 0.36, -0.08, 2.2))
            S["Dark"].sphere(0.32, (sx * 0.42, 0.06, 1.52), scale=(1, 1, 0.85), segs=20, rings=10)
            S["Trim"].box((0.5, 0.42, 0.14), (sx * 0.42, 0.1, 1.68))
            S["Body"].cyl(0.3, 0.26, 1.15, (sx * 0.42, 0, 0.92), axis='Z', segs=18)      # shin
            if heavy:
                S["Body"].box((0.56, 0.44, 1.0), (sx * 0.42, 0.08, 0.95), bevel=0.14)
                S["Trim"].box((0.26, 0.12, 0.85), (sx * 0.42 + sx * 0.3, 0.06, 0.95))
            else:
                S["Trim"].box((0.46, 0.36, 0.5), (sx * 0.42, 0.1, 0.75), bevel=0.1)
            S["Dark"].box((0.62, 1.05, 0.34), (sx * 0.42, 0.16, 0.17), bevel=0.1)        # boot
            S["Trim"].box((0.66, 0.42, 0.14), (sx * 0.42, 0.44, 0.1))
            S["Dark"].box((0.52, 0.5, 0.2), (sx * 0.42, -0.16, 0.12), bevel=0.08)
            if kind == "SpecOps":
                S["Skin"].box((0.1, 0.1, 0.3), (sx * 0.42 + sx * 0.3, 0.3, 1.2))


# --------------------------------------------------------------- arms
def arms(R, kind):
    for sx in (-1, 1):
        S = R.grp("Arm" + ("L" if sx < 0 else "R"))
        x = sx * SHOULDER_X
        if kind == "Civilian":
            S["Body"].cyl(0.2, 0.19, 0.95, (x * 0.92, 0, 3.72), axis='Z', segs=14)       # sleeve
            S["Body"].cyl(0.18, 0.17, 0.9, (x * 0.92, 0, 2.85), axis='Z', segs=14)
            S["Trim"].cyl(0.2, 0.2, 0.1, (x * 0.92, 0, 3.26), axis='Z', segs=14)
            S["Dark"].sphere(0.19, (x * 0.92, 0.02, 2.3), scale=(1, 1.2, 1), segs=16, rings=8)
            return
        heavy = kind in ("Marine", "SpecOps")
        if kind == "Militia":
            S["Body"].sphere(0.26, (x * 0.95, 0, 4.2), scale=(1.0, 0.95, 0.7), segs=18, rings=9)   # shoulder cap
            S["Body"].cyl(0.21, 0.2, 0.8, (x * 0.95, 0, 3.75), axis='Z', segs=14)                  # sleeve
            S["Trim"].cyl(0.23, 0.23, 0.12, (x * 0.95, 0, 3.36), axis='Z', segs=14)                # cuff
            S["Skin"].cyl(0.175, 0.165, 0.95, (x * 0.95, 0, 2.86), axis='Z', segs=14)              # bare forearm
            S["Dark"].box((0.26, 0.3, 0.3), (x * 0.95, 0.04, 2.3), bevel=0.08)                     # glove
            S["Trim"].box((0.2, 0.2, 0.26), (x * 0.95, 0.14, 3.0))                                 # wrist band
            return
        if heavy:
            S["Body"].sphere(0.40, (x, 0, 4.26), scale=(1.05, 0.95, 0.62), segs=22, rings=11)
            S["Body"].box((0.5, 0.6, 0.42), (x + sx * 0.08, 0, 4.22), bevel=0.14)
            S["Trim"].box((0.42, 0.5, 0.12), (x + sx * 0.1, 0, 4.5))
            S["Dark"].box((0.3, 0.34, 0.14), (x + sx * 0.18, 0.18, 4.3))
        else:
            S["Body"].sphere(0.32, (x, 0, 4.22), scale=(1.0, 0.9, 0.6), segs=18, rings=9)
            S["Trim"].box((0.34, 0.42, 0.1), (x, 0, 4.42))
        S["Dark"].cyl(0.24, 0.22, 0.85, (x, 0, 3.68), axis='Z', segs=16)
        S["Body"].box((0.42, 0.42, 0.7), (x, 0, 3.7), bevel=0.12)
        S["Dark"].sphere(0.24, (x, 0, 3.22), segs=18, rings=9)
        S["Dark"].cyl(0.21, 0.19, 0.85, (x, 0, 2.82), axis='Z', segs=16)
        S["Body"].box((0.4, 0.4, 0.72), (x, 0, 2.82), bevel=0.12)
        S["Trim"].box((0.42, 0.14, 0.5), (x, 0.2, 2.82))
        if kind == "SpecOps":
            S["Skin"].box((0.18, 0.1, 0.22), (x + sx * 0.2, 0.12, 2.98))                 # wrist display
        S["Dark"].box((0.3, 0.36, 0.32), (x, 0.04, 2.3), bevel=0.1)                      # glove


# -------------------------------------------------------------- torso
def torso(R, kind):
    S = R.grp("Torso")
    if kind == "Civilian":
        S["Body"].cyl(0.5, 0.46, 1.5, (0, 0, 3.65), axis='Z', segs=22)                   # shirt
        S["Body"].box((1.0, 0.6, 1.4), (0, 0, 3.7), bevel=0.3)
        S["Trim"].box((0.18, 0.62, 1.4), (0, 0.02, 3.7))                                 # button strip
        S["Dark"].box((0.9, 0.56, 0.22), (0, 0, 2.9), bevel=0.08)                        # waistband
        S["Trim"].box((0.26, 0.6, 0.12), (0, 0, 2.9))
        S["Dark"].box((0.52, 0.3, 0.42), (0.42, -0.3, 3.3), bevel=0.08)                  # satchel
        S["Dark"].cyl(0.26, 0.3, 0.42, (0, 0, 4.55), axis='Z', segs=16)                  # neck
        S["Skin"].sphere(0.42, (0, 0, 5.05), scale=(1, 1.08, 1.12), segs=26, rings=13)   # head
        S["Dark"].sphere(0.44, (0, -0.02, 5.2), scale=(1.02, 1.05, 0.72), segs=24, rings=12)  # cap
        S["Dark"].box((0.56, 0.42, 0.08), (0, 0.42, 5.1), bevel=0.04)                    # peak
        S["Trim"].box((0.3, 0.1, 0.1), (0, 0.3, 5.36))
        return
    heavy = kind in ("Marine", "SpecOps")
    if kind == "Militia":
        # light infantry: webbing vest over a shirt, no hard plate, open face
        S["Body"].cyl(0.46, 0.44, 1.55, (0, 0, 3.62), axis='Z', segs=20)                 # shirt
        S["Body"].box((0.92, 0.56, 1.45), (0, 0, 3.68), bevel=0.26)
        S["Dark"].box((0.98, 0.64, 1.0), (0, 0.02, 3.62), bevel=0.2)                     # vest
        S["Trim"].box((1.02, 0.14, 0.14), (0, 0.34, 4.06))
        S["Trim"].box((1.02, 0.14, 0.14), (0, 0.34, 3.2))
        for k in range(4):
            S["Dark"].box((0.26, 0.26, 0.38), (-0.42 + k * 0.28, 0.38, 3.46), bevel=0.06)
        for sx in (-1, 1):                                                               # shoulder straps
            S["Trim"].box((0.18, 0.48, 0.1), (sx * 0.34, 0.04, 4.3), rot=[('X', 8)])
        S["Dark"].box((0.9, 0.52, 0.44), (0, 0, 2.82), bevel=0.12)                       # hips
        S["Trim"].box((0.96, 0.58, 0.15), (0, 0, 3.02))                                  # belt
        S["Dark"].box((0.3, 0.26, 0.34), (0.44, 0.1, 2.86), bevel=0.06)                  # holster
        S["Dark"].box((0.66, 0.3, 0.7), (0, -0.44, 3.7), bevel=0.12)                     # small pack
        S["Trim"].box((0.7, 0.1, 0.14), (0, -0.58, 3.95))
        # head: open-face helmet, strap, visible face
        S["Dark"].cyl(0.26, 0.3, 0.4, (0, 0, 4.58), axis='Z', segs=16)                   # neck
        S["Skin"].sphere(0.4, (0, 0.03, 5.0), scale=(1, 1.06, 1.12), segs=26, rings=13)  # head
        S["Body"].sphere(0.46, (0, -0.03, 5.18), scale=(1.02, 1.04, 0.78), segs=26, rings=13)
        S["Trim"].box((0.9, 0.78, 0.1), (0, -0.03, 5.02))                                # helmet rim
        S["Dark"].box((0.5, 0.2, 0.16), (0, 0.36, 5.3), bevel=0.04)                      # goggles
        S["Skin"].box((0.42, 0.1, 0.1), (0, 0.44, 5.3))
        for sx in (-1, 1):
            S["Trim"].box((0.08, 0.44, 0.08), (sx * 0.34, 0.08, 4.76), rot=[('X', 14)])  # chin strap
        return
    S["Dark"].box((0.95, 0.56, 0.5), (0, 0, 2.78), bevel=0.14)                           # hips
    S["Trim"].box((1.0, 0.6, 0.16), (0, 0, 3.0))                                         # belt
    for k in range(3):
        S["Dark"].box((0.22, 0.2, 0.26), ((k - 1) * 0.3, 0.32, 2.92), bevel=0.05)
    S["Dark"].cyl(0.52, 0.56, 1.1, (0, 0, 3.55), axis='Z', segs=20)                      # under-suit
    S["Body"].box((1.18 if heavy else 1.05, 0.74 if heavy else 0.64, 1.3), (0, 0.02, 3.72), bevel=0.2)
    S["Body"].box((1.0, 0.66, 0.5), (0, 0, 4.42), bevel=0.18)
    S["Trim"].box((1.22, 0.2, 0.5), (0, 0.4, 3.95))
    S["Trim"].box((0.55, 0.22, 0.9), (0, 0.42, 3.72))
    S["Dark"].box((0.28, 0.16, 0.5), (0, 0.5, 3.75), bevel=0.05)
    S["Trim"].box((1.22, 0.66, 0.16), (0, 0, 3.12))
    for k in range(3):
        S["Dark"].box((0.86, 0.62, 0.13), (0, 0, 3.22 + k * 0.17), bevel=0.04)
    if kind == "Militia":
        for k in range(4):                                                               # webbing pouches
            S["Dark"].box((0.3, 0.26, 0.34), (-0.45 + k * 0.3, 0.42, 3.3), bevel=0.06)
        S["Trim"].box((1.1, 0.12, 0.14), (0, 0.46, 3.55))
    else:
        S["Skin"].box((0.2, 0.12, 0.12), (0.34, 0.46, 4.2))                              # chest light
        for k in range(3):
            S["Dark"].box((0.26, 0.22, 0.4), (-0.4 + k * 0.4, 0.46, 3.3), bevel=0.06)
    # back pack
    if kind == "SpecOps":
        S["Dark"].box((0.92, 0.42, 1.0), (0, -0.52, 3.85), bevel=0.16)
        S["Trim"].box((0.96, 0.12, 0.2), (0, -0.72, 4.2))
        for sx in (-1, 1):
            S["Dark"].cyl(0.17, 0.14, 0.4, (sx * 0.3, -0.7, 3.42), axis='Z', segs=14)
            S["Skin"].cyl(0.12, 0.1, 0.12, (sx * 0.3, -0.7, 3.2), axis='Z', segs=12)
            S["Trim"].box((0.14, 0.3, 0.7), (sx * 0.42, -0.5, 3.95))
    else:
        S["Dark"].box((0.8, 0.3, 0.8), (0, -0.48, 3.75), bevel=0.14)
        S["Trim"].box((0.84, 0.1, 0.16), (0, -0.62, 4.05))
    # ---- head
    S["Dark"].cyl(0.32, 0.36, 0.52, (0, 0, 4.66), axis='Z', segs=18)
    S["Body"].box((0.86, 0.62, 0.3), (0, 0, 4.62), bevel=0.14)                           # collar
    if kind == "SpecOps":
        S["Body"].sphere(0.50, (0, -0.04, 5.18), scale=(1.0, 1.08, 0.94), segs=28, rings=14)
        S["Body"].box((0.9, 0.9, 0.62), (0, -0.04, 5.02), bevel=0.24)
        S["Trim"].box((0.2, 0.86, 0.2), (0, -0.04, 5.6))
        rings = []
        for i in range(13):                                                              # wide curved visor
            a = -1.0 + 2.0 * i / 12
            cx, cy = math.sin(a) * 0.46, math.cos(a) * 0.46
            rings.append([(cx, cy + 0.02, 5.26), (cx * 1.06, cy * 1.06 + 0.02, 5.26),
                          (cx * 1.06, cy * 1.06 + 0.02, 4.93), (cx, cy + 0.02, 4.93)])
        loft(S["Skin"], rings, cap=False)
        for i in range(13):
            a = -1.08 + 2.16 * i / 12
            cx, cy = math.sin(a) * 0.49, math.cos(a) * 0.49
            S["Trim"].box((0.12, 0.12, 0.1), (cx, cy + 0.02, 5.34), rot=[('Z', -math.degrees(a))])
            S["Trim"].box((0.12, 0.12, 0.1), (cx, cy + 0.02, 4.86), rot=[('Z', -math.degrees(a))])
        S["Dark"].box((0.42, 0.3, 0.26), (0, 0.42, 4.86), bevel=0.07)                    # breather
        for k in range(3):
            S["Trim"].box((0.3, 0.1, 0.05), (0, 0.56, 4.80 + k * 0.09))
        S["Dark"].box((0.16, 0.2, 0.3), (0.46, 0.1, 5.1), bevel=0.05)
        S["Skin"].box((0.07, 0.1, 0.1), (0.54, 0.1, 5.2))
        S["Dark"].cyl(0.04, 0.03, 0.55, (-0.42, -0.2, 5.55), axis='Z', segs=8)
        S["Skin"].sphere(0.05, (-0.42, -0.2, 5.83), segs=10, rings=6)
    else:
        S["Skin"].sphere(0.38, (0, 0.04, 5.0), scale=(1, 1.05, 1.08), segs=24, rings=12)  # face
        S["Body"].sphere(0.48, (0, -0.02, 5.12), scale=(1.0, 1.06, 0.92), segs=26, rings=13)
        S["Body"].box((0.84, 0.8, 0.5), (0, -0.02, 5.0), bevel=0.22)
        S["Dark"].box((0.74, 0.16, 0.22), (0, 0.38, 5.02), bevel=0.05)                   # visor slit shade
        S["Trim"].box((0.88, 0.76, 0.1), (0, -0.02, 5.36))                               # crown band
        if kind == "Marine":
            S["Dark"].box((0.2, 0.22, 0.26), (0.42, 0.06, 5.12), bevel=0.05)             # side light
            S["Skin"].box((0.08, 0.1, 0.12), (0.52, 0.06, 5.16))
        for sx in (-1, 1):                                                               # chin strap
            S["Trim"].box((0.1, 0.5, 0.1), (sx * 0.36, 0.1, 4.78), rot=[('X', 12)])


RANKS = ("Civilian", "Militia", "Marine", "SpecOps")
c = coll("SoldiersNew")
objs, info = [], {}
for ri, kind in enumerate(RANKS):
    R = Rig()
    torso(R, kind)
    arms(R, kind)
    legs(R, kind)
    for group, S in R.g.items():
        for k in KEYS:
            if len(S[k].bm.verts) == 0:
                continue
            o = S[k].build(c, "Soldier_%s_%s_%s" % (kind, group, k), k, smooth=k in ("Body", "Skin"))
            o.location.x = ri * 6
            o["layout_offset"] = [ri * 6, 0, 0]
            objs.append(o)
finish(objs, 0.012, 2)

bpy.ops.object.select_all(action='DESELECT')
saved = {}
for o in c.objects:
    o.select_set(True)
    saved[o.name] = o.location.copy()
    o.location = Vector((0, 0, 0))
bpy.context.view_layer.objects.active = c.objects[0]
bpy.ops.export_scene.fbx(filepath="/tmp/gen2/SoldiersNew.fbx", use_selection=True, axis_forward='-Z', axis_up='Y',
                         apply_scale_options='FBX_SCALE_UNITS', bake_space_transform=True,
                         use_mesh_modifiers=True, mesh_smooth_type='FACE')
for o in c.objects:
    o.location = saved[o.name]
bpy.ops.wm.save_as_mainfile(filepath="/tmp/gen2/Soldiers.blend")
dg = bpy.context.evaluated_depsgraph_get()
for kind in RANKS:
    info[kind] = sum(len(o.evaluated_get(dg).data.polygons) for o in c.objects if o.name.startswith("Soldier_" + kind + "_"))
info["parts"] = len(c.objects)
print(json.dumps(info))
