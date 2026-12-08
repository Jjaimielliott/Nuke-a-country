import bpy, bmesh, math, json
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open("/tmp/nuke_lib.py").read())
exec(open("/tmp/gen3/gunlib.py").read())
for k, v in {"Body": ((0.75, 0.76, 0.78), 0.45, 0.42), "Trim": ((0.55, 0.45, 0.28), 0.6, 0.38),
             "Dark": ((0.1, 0.1, 0.12), 0.75, 0.33), "Glow": ((0.9, 0.35, 0.25), 0.0, 0.3)}.items():
    MATS[k] = v

W = {}
def weapon(name):
    W[name] = {r: Piece() for r in ("Body", "Trim", "Dark", "Glow")}
    return W[name]

# =====================================================================
# PRIMARY
# =====================================================================
# --- Ranger AR: service rifle. Monolithic upper, long slotted handguard.
S = weapon("Ranger")
prism(S["Body"], [(-0.5, -0.13), (1.0, -0.13), (1.06, 0.06), (1.0, 0.3), (-0.26, 0.34), (-0.5, 0.2)], 0.3)   # receiver
prism(S["Dark"], [(-0.48, 0.3), (1.0, 0.3), (1.0, 0.36), (-0.26, 0.36)], 0.22)                                # upper deck
rail(S, -0.42, 1.78, 0.36, w=0.19)
prism(S["Trim"], [(1.0, -0.1), (1.9, -0.08), (1.9, 0.3), (1.0, 0.3)], 0.26)                                   # handguard
mlok(S, 1.1, 1.82, 0.14, x=0.132, n=5)
mlok(S, 1.1, 1.82, 0.0, x=0.132, n=5)
mlok(S, 1.1, 1.82, -0.07, x=0.0, sides=(1,), n=5, w=0.24, h=0.03)
for sx in (-1, 1):
    S["Dark"].box((0.025, 0.72, 0.3), (sx * 0.131, 1.46, 0.09), bevel=0.01)
    vent_slots(S, 1.12, 1.78, 0.2, sx * 0.132, n=6, h=0.05, d=0.02)
tube(S["Dark"], 0.075, 1.6, 2.45, 0.1, segs=20)                                                               # barrel
flutes(S, 1.9, 2.3, 0.077, n=6)
gas_block(S, 1.82, 0.085, 0.1, tube_to=1.1)
muzzle(S, 2.45, 0.075, "brake")
ejection_port(S, 0.55, 0.12, 1)
charging_handle(S, 0.75, 0.26, -1)
selector(S, -0.05, 0.02, -1)
lower(S, -0.34, 0.5, -0.12, w=0.29, depth=0.16)
magwell(S, 0.3, -0.2, w=0.2, depth=0.28)
trigger_group(S, -0.02, -0.1)
grip(S, -0.14, -0.14, rake=16, length=0.6)
magazine(S, 0.3, -0.42, length=0.62, w=0.16, depth=0.26, curve=10)
side_panels(S, -0.3, 0.85, -0.06, 0.26, 0.151, rows=3)
stock(S, -0.5, 0.1, "tube", length=0.92)
optic(S, 0.46, 0.4, length=0.52, r=0.1, kind="scope")
iron_sights(S, 1.76, 0.1, 0.41, h=0.1)
sling_mount(S, -0.44, 0.0, 1)
sling_mount(S, 1.84, -0.06, -1)
S["Glow"].box((0.04, 0.16, 0.05), (0.155, 0.1, 0.0))                                                          # ammo counter
screws(S, [(0.151, 0.9, 0.22), (0.151, -0.3, 0.2), (-0.151, 0.9, 0.22), (-0.151, -0.3, 0.2)])

# --- Thornback: heavy revolver hand cannon
S = weapon("Thornback")
prism(S["Body"], [(-0.3, -0.06), (0.45, -0.1), (0.52, 0.12), (0.2, 0.2), (-0.3, 0.18)], 0.2)                  # frame
S["Dark"].cyl(0.17, 0.17, 0.34, (0, 0.28, 0.02), axis='Y', segs=26)                                           # cylinder
for k in range(6):
    a = k * math.tau / 6
    S["Trim"].cyl(0.038, 0.038, 0.36, (math.cos(a) * 0.105, 0.28, 0.02 + math.sin(a) * 0.105), axis='Y', segs=12)
    S["Glow"].cyl(0.026, 0.026, 0.05, (math.cos(a) * 0.105, 0.455, 0.02 + math.sin(a) * 0.105), axis='Y', segs=10)
knurl(S, 0.16, 0.4, 0.172, rows=3, cols=24)
S["Trim"].cyl(0.03, 0.03, 0.9, (0, 0.5, 0.02), axis='Y', segs=12)                                             # ejector rod
tube(S["Dark"], 0.062, 0.46, 1.3, 0.04, segs=22)                                                              # barrel
prism(S["Dark"], [(0.46, 0.1), (1.3, 0.09), (1.3, 0.15), (0.46, 0.17)], 0.12)                                 # top rib
for i in range(7):
    S["Trim"].box((0.125, 0.022, 0.03), (0, 0.56 + i * 0.1, 0.145))
prism(S["Trim"], [(0.5, -0.03), (1.26, -0.03), (1.26, 0.02), (0.5, 0.02)], 0.1)                                # underlug
muzzle(S, 1.3, 0.062, "hider")
iron_sights(S, 1.22, 0.5, 0.16, h=0.1)
trigger_group(S, -0.06, -0.1)
grip(S, -0.2, -0.12, rake=22, length=0.56, w=0.19)
S["Dark"].box((0.1, 0.16, 0.12), (0, -0.28, 0.16), bevel=0.02)                                                # hammer
S["Trim"].box((0.12, 0.05, 0.09), (0, -0.33, 0.21))
for k in range(4):
    S["Trim"].box((0.13, 0.02, 0.02), (0, -0.33, 0.18 + k * 0.022))
pin(S, 0.28, 0.02, 0.028, 0.22)

# --- Vespid SMG: compact, folding stock, suppressor-ready
S = weapon("Vespid")
prism(S["Body"], [(-0.3, -0.12), (0.72, -0.12), (0.78, 0.04), (0.72, 0.26), (-0.22, 0.3), (-0.3, 0.16)], 0.26)
rail(S, -0.26, 1.08, 0.31, w=0.17, step=0.07)
prism(S["Trim"], [(0.72, -0.1), (1.14, -0.08), (1.14, 0.26), (0.72, 0.26)], 0.23)
mlok(S, 0.8, 1.1, 0.1, x=0.117, n=3)
for sx in (-1, 1):
    vent_slots(S, 0.78, 1.1, 0.16, sx * 0.116, n=4, h=0.05, d=0.02)
tube(S["Dark"], 0.062, 1.0, 1.52, 0.08, segs=18)
muzzle(S, 1.52, 0.062, "can")
ejection_port(S, 0.4, 0.1, 1)
charging_handle(S, 0.58, 0.22, -1, length=0.24)
selector(S, 0.0, 0.0, -1)
lower(S, -0.2, 0.46, -0.11, w=0.25, depth=0.14)
magwell(S, 0.28, -0.18, w=0.17, depth=0.22)
trigger_group(S, 0.0, -0.1)
grip(S, -0.12, -0.13, rake=14, length=0.52, w=0.16)
magazine(S, 0.28, -0.38, length=0.74, w=0.13, depth=0.2, curve=14)
side_panels(S, -0.2, 0.62, -0.06, 0.22, 0.131, rows=3)
for sx in (-1, 1):                                                                                            # folding stock arms
    prism(S["Dark"], [(-0.3, 0.2), (-1.04, 0.2), (-1.08, 0.12), (-0.3, 0.1)], 0.05, x=sx * 0.1)
S["Trim"].box((0.24, 0.08, 0.3), (0, -1.06, 0.14), bevel=0.02)
S["Dark"].box((0.2, 0.26, 0.08), (0, -0.66, 0.24), bevel=0.015)
optic(S, 0.3, 0.35, kind="holo")
sling_mount(S, -0.26, -0.04, 1)
S["Glow"].box((0.03, 0.14, 0.04), (0.133, 0.0, 0.02))

# --- Halcyon Pulse: burst energy rifle, cooling fins and a coil barrel
S = weapon("Halcyon")
prism(S["Body"], [(-0.44, -0.14), (0.95, -0.14), (1.02, 0.04), (0.95, 0.32), (-0.2, 0.38), (-0.44, 0.22)], 0.3)
prism(S["Trim"], [(-0.2, 0.38), (0.95, 0.32), (0.95, 0.4), (-0.2, 0.46)], 0.2)
rail(S, -0.1, 0.9, 0.46, w=0.17)
for i in range(7):                                                                                            # cooling fins
    S["Trim"].box((0.36, 0.04, 0.22), (0, 1.06 + i * 0.1, 0.12), bevel=0.01)
    S["Glow"].box((0.3, 0.015, 0.03), (0, 1.06 + i * 0.1, 0.23))
prism(S["Dark"], [(0.95, -0.1), (1.74, -0.06), (1.74, 0.2), (0.95, 0.26)], 0.22)
tube(S["Dark"], 0.055, 1.6, 2.2, 0.06, segs=18)
for k in range(5):                                                                                            # accelerator coils
    torus(S["Trim"], 0.085, 0.022, (0, 1.68 + k * 0.11, 0.06), axis='Y', segs=22, minor=8)
    S["Glow"].cyl(0.064, 0.064, 0.02, (0, 1.735 + k * 0.11, 0.06), axis='Y', segs=16)
S["Glow"].cyl(0.04, 0.04, 0.12, (0, 2.22, 0.06), axis='Y', segs=16)
S["Dark"].cyl(0.1, 0.08, 0.16, (0, 2.2, 0.06), axis='Y', segs=20)
wire(S, [(0.14, 1.0, 0.1), (0.17, 1.3, 0.02), (0.14, 1.66, 0.04)], r=0.02)
wire(S, [(-0.14, 1.0, 0.1), (-0.17, 1.3, 0.02), (-0.14, 1.66, 0.04)], r=0.02)
ejection_port(S, 0.5, 0.1, 1)
selector(S, -0.04, 0.0, -1)
lower(S, -0.34, 0.52, -0.13, w=0.29, depth=0.16)
magwell(S, 0.3, -0.21, w=0.21, depth=0.26)
trigger_group(S, -0.02, -0.12)
grip(S, -0.16, -0.16, rake=18, length=0.6)
magazine(S, 0.3, -0.44, length=0.56, w=0.17, depth=0.24, curve=8)
side_panels(S, -0.14, 0.86, -0.06, 0.26, 0.151, rows=3)
S["Glow"].box((0.03, 0.4, 0.09), (0.153, 0.32, -0.3))
stock(S, -0.44, 0.1, "skeleton", length=0.88)
optic(S, 0.42, 0.5, length=0.5, r=0.095, kind="scope")

# =====================================================================
# SPECIAL
# =====================================================================
# --- Breaker: pump shotgun with a heat shield and shell carrier
S = weapon("Breaker")
prism(S["Body"], [(-0.34, -0.12), (0.58, -0.12), (0.64, 0.06), (0.58, 0.28), (-0.26, 0.3), (-0.34, 0.14)], 0.28)
tube(S["Dark"], 0.09, 0.5, 2.05, 0.1, segs=22)                                                                # barrel
heat_shroud(S, 0.7, 1.7, 0.125, holes=6, rows=3)
tube(S["Dark"], 0.075, 0.5, 1.75, -0.08, segs=20)                                                             # magazine tube
S["Trim"].cyl(0.085, 0.085, 0.07, (0, 1.74, -0.08), axis='Y', segs=20)
prism(S["Trim"], [(0.72, -0.2), (1.34, -0.2), (1.34, 0.02), (0.72, 0.02)], 0.24)                              # pump
for i in range(6):
    S["Dark"].box((0.25, 0.04, 0.23), (0, 0.8 + i * 0.09, -0.09), bevel=0.008)
for sx in (-1, 1):
    S["Dark"].box((0.02, 0.56, 0.2), (sx * 0.121, 1.03, -0.09))
ejection_port(S, 0.4, 0.08, 1)
S["Dark"].box((0.16, 0.34, 0.06), (0, 0.3, -0.14), bevel=0.012)                                               # loading gate
lower(S, -0.3, 0.14, -0.11, w=0.27, depth=0.14)
trigger_group(S, -0.02, -0.11)
grip(S, -0.16, -0.15, rake=20, length=0.5, w=0.18)
side_panels(S, -0.28, 0.5, -0.06, 0.24, 0.141, rows=2)
for sx in (-1, 1):                                                                                            # side shell carrier
    for i in range(4):
        S["Trim"].cyl(0.048, 0.048, 0.2, (sx * 0.15, -0.26 + i * 0.12, 0.1), axis='X', segs=12)
        S["Glow"].cyl(0.032, 0.032, 0.03, (sx * 0.25, -0.26 + i * 0.12, 0.1), axis='X', segs=10)
stock(S, -0.34, 0.08, "solid", length=0.86, w=0.21)
iron_sights(S, 1.96, 0.46, 0.2, h=0.1)
muzzle(S, 2.05, 0.09, "brake", ports=2)

# --- Longwatch: bolt-action sniper, long fluted barrel, big glass
S = weapon("Longwatch")
prism(S["Body"], [(-0.6, -0.14), (0.9, -0.14), (0.96, 0.06), (0.9, 0.3), (-0.4, 0.34), (-0.6, 0.18)], 0.28)
rail(S, -0.5, 0.86, 0.35, w=0.19)
prism(S["Trim"], [(0.9, -0.14), (1.9, -0.1), (1.9, 0.22), (0.9, 0.3)], 0.26)                                  # chassis forend
mlok(S, 1.0, 1.84, 0.1, x=0.132, n=6)
for sx in (-1, 1):
    S["Dark"].box((0.025, 0.86, 0.3), (sx * 0.131, 1.4, 0.06), bevel=0.01)
tube(S["Dark"], 0.07, 1.7, 2.9, 0.08, segs=22)                                                                # heavy barrel
flutes(S, 1.95, 2.65, 0.072, n=8, depth=0.016)
muzzle(S, 2.9, 0.07, "brake", ports=4)
S["Dark"].box((0.1, 0.42, 0.14), (-0.14, 0.62, 0.26), rot=[('Y', 0)], bevel=0.02)                             # bolt body
S["Trim"].cyl(0.05, 0.05, 0.3, (-0.26, 0.5, 0.24), axis='X', segs=14)                                         # bolt handle
S["Trim"].sphere(0.07, (-0.42, 0.5, 0.24), segs=18, rings=9)
ejection_port(S, 0.6, 0.12, 1)
lower(S, -0.44, 0.44, -0.13, w=0.27, depth=0.15)
magwell(S, 0.2, -0.2, w=0.2, depth=0.3)
trigger_group(S, -0.1, -0.11)
grip(S, -0.24, -0.15, rake=12, length=0.62, w=0.17)
magazine(S, 0.2, -0.42, length=0.44, w=0.15, depth=0.3, curve=6)
side_panels(S, -0.36, 0.8, -0.06, 0.24, 0.141, rows=3)
stock(S, -0.6, 0.1, "skeleton", length=1.0, w=0.22)
optic(S, 0.3, 0.38, length=0.86, r=0.13, kind="scope")
for sx in (-1, 1):                                                                                            # folding bipod
    prism(S["Dark"], [(1.74, -0.14), (1.6, -0.74), (1.68, -0.76), (1.82, -0.16)], 0.05, x=sx * 0.11)
    S["Trim"].box((0.1, 0.12, 0.05), (sx * 0.12, 1.6, -0.76), bevel=0.012)
S["Dark"].box((0.22, 0.14, 0.12), (0, 1.76, -0.14), bevel=0.02)
sling_mount(S, -0.56, -0.02, 1)

# --- Sunburst: break-action grenade launcher
S = weapon("Sunburst")
prism(S["Body"], [(-0.34, -0.12), (0.5, -0.12), (0.56, 0.1), (0.5, 0.3), (-0.26, 0.32), (-0.34, 0.16)], 0.3)
tube(S["Dark"], 0.175, 0.5, 1.75, 0.08, segs=26)                                                              # fat tube
S["Trim"].cyl(0.19, 0.19, 0.08, (0, 0.56, 0.08), axis='Y', segs=26)
S["Trim"].cyl(0.19, 0.19, 0.08, (0, 1.68, 0.08), axis='Y', segs=26)
for i in range(5):
    S["Trim"].cyl(0.182, 0.182, 0.03, (0, 0.78 + i * 0.2, 0.08), axis='Y', segs=26)
S["Glow"].cyl(0.11, 0.11, 0.05, (0, 1.76, 0.08), axis='Y', segs=22)
prism(S["Trim"], [(0.78, -0.1), (1.3, -0.1), (1.3, 0.0), (0.78, 0.0)], 0.26)                                  # fore grip
checkering(S, 0.84, 1.24, -0.08, -0.02, 0.131, nx=5, nz=2)
checkering(S, 0.84, 1.24, -0.08, -0.02, -0.131, nx=5, nz=2)
S["Dark"].box((0.1, 0.2, 0.2), (-0.17, 0.42, 0.1), bevel=0.02)                                                # break latch
S["Trim"].box((0.14, 0.08, 0.1), (-0.21, 0.36, 0.16))
lower(S, -0.3, 0.12, -0.11, w=0.29, depth=0.14)
trigger_group(S, -0.02, -0.11)
grip(S, -0.16, -0.15, rake=18, length=0.54, w=0.18)
side_panels(S, -0.28, 0.46, -0.06, 0.26, 0.151, rows=2)
stock(S, -0.34, 0.1, "tube", length=0.78, w=0.2)
rail(S, -0.22, 0.46, 0.34, w=0.17)
optic(S, 0.14, 0.34, kind="holo")
iron_sights(S, 1.5, 0.3, 0.3, h=0.16)
sling_mount(S, 1.2, -0.12, -1)

# --- Ronin Edge: katana with a wrapped hilt and a hamon line
S = weapon("RoninEdge")
rings = []
for i in range(14):
    t = i / 13
    y = 0.42 + t * 2.1
    curve = -0.1 * t * t
    w = 0.072 * (1 - 0.55 * t * t)
    th = 0.028 * (1 - 0.35 * t)
    rings.append([(0, y, curve + w), (th, y, curve + w * 0.1), (0, y, curve - w), (-th, y, curve + w * 0.1)])
loft(S["Body"], rings)
for i in range(13):                                                                                           # hamon / edge glow
    t = i / 12
    y = 0.46 + t * 2.0
    S["Glow"].box((0.012, 0.18, 0.018), (0, y, -0.1 * t * t - 0.062 * (1 - 0.55 * t * t)))
S["Trim"].box((0.26, 0.055, 0.26), (0, 0.4, 0.0), bevel=0.02)                                                 # tsuba
torus(S["Trim"], 0.12, 0.026, (0, 0.4, 0.0), axis='Y', segs=26, minor=9)
S["Dark"].cyl(0.05, 0.045, 0.78, (0, 0.0, 0.0), axis='Y', segs=18)                                            # tsuka
for i in range(9):                                                                                            # ito wrap
    y = -0.34 + i * 0.085
    for sx in (-1, 1):
        S["Trim"].box((0.11, 0.055, 0.04), (0, y, sx * 0.046), rot=[('X', 28 * sx)], bevel=0.012)
        S["Trim"].box((0.04, 0.055, 0.11), (sx * 0.046, y, 0), rot=[('Z', 28 * sx)], bevel=0.012)
S["Trim"].cyl(0.062, 0.05, 0.08, (0, -0.42, 0.0), axis='Y', segs=18)                                          # kashira
S["Glow"].cyl(0.03, 0.03, 0.02, (0, -0.46, 0.0), axis='Y', segs=14)
S["Trim"].box((0.1, 0.1, 0.03), (0, 0.12, 0.05), bevel=0.008)                                                 # menuki

# =====================================================================
# HEAVY
# =====================================================================
# --- Gravemaker: belt-fed machine gun with a carry handle and bipod
S = weapon("Gravemaker")
prism(S["Body"], [(-0.5, -0.16), (0.95, -0.16), (1.02, 0.04), (0.95, 0.34), (-0.34, 0.38), (-0.5, 0.2)], 0.38)
prism(S["Trim"], [(-0.3, 0.38), (0.9, 0.34), (0.9, 0.46), (-0.3, 0.5)], 0.14)                                 # carry handle
S["Dark"].box((0.16, 0.5, 0.06), (0, 0.3, 0.52), bevel=0.012)
rail(S, 0.9, 1.4, 0.36, w=0.18)
tube(S["Dark"], 0.095, 0.95, 2.6, 0.1, segs=24)                                                               # barrel
heat_shroud(S, 1.2, 2.1, 0.135, holes=8, rows=4)
gas_block(S, 2.16, 0.1, 0.1)
muzzle(S, 2.6, 0.095, "hider")
for sx in (-1, 1):                                                                                            # bipod legs
    prism(S["Dark"], [(1.42, -0.16), (1.2, -0.92), (1.3, -0.94), (1.52, -0.18)], 0.06, x=sx * 0.14)
    S["Trim"].box((0.12, 0.14, 0.06), (sx * 0.15, 1.2, -0.94), bevel=0.012)
    S["Trim"].cyl(0.04, 0.04, 0.1, (sx * 0.14, 1.44, -0.18), axis='X', segs=12)
S["Dark"].box((0.3, 0.2, 0.16), (0, 1.46, -0.18), bevel=0.025)
S["Dark"].box((0.34, 0.5, 0.42), (0.16, 0.28, -0.34), bevel=0.04)                                             # ammo box
S["Trim"].box((0.36, 0.52, 0.05), (0.16, 0.28, -0.11))
for k in range(5):
    S["Trim"].box((0.37, 0.04, 0.4), (0.16, 0.06 + k * 0.11, -0.34))
for k in range(7):                                                                                            # belt of rounds
    t = k / 6
    S["Trim"].cyl(0.035, 0.03, 0.12, (0.17 - t * 0.02, 0.1 + t * 0.26, -0.12 + t * 0.12), axis='X', segs=10)
    S["Glow"].cyl(0.022, 0.022, 0.03, (0.23 - t * 0.02, 0.1 + t * 0.26, -0.12 + t * 0.12), axis='X', segs=8)
ejection_port(S, 0.46, 0.08, -1)
charging_handle(S, 0.72, 0.2, 1, length=0.3)
lower(S, -0.42, 0.2, -0.15, w=0.36, depth=0.16)
trigger_group(S, -0.1, -0.13)
grip(S, -0.24, -0.17, rake=14, length=0.6, w=0.19)
side_panels(S, -0.4, 0.85, -0.1, 0.3, 0.191, rows=4)
stock(S, -0.5, 0.1, "solid", length=0.92, w=0.24)
optic(S, 0.5, 0.52, kind="holo")
S["Glow"].box((0.04, 0.3, 0.07), (0.192, 0.6, 0.2))

# --- Hailbringer: drum-fed automatic grenade launcher
S = weapon("Hailbringer")
prism(S["Body"], [(-0.4, -0.14), (0.8, -0.14), (0.88, 0.08), (0.8, 0.36), (-0.3, 0.4), (-0.4, 0.22)], 0.34)
magazine(S, 0.3, -0.1, kind="drum")
tube(S["Dark"], 0.14, 0.82, 2.0, 0.1, segs=24)
for i in range(6):
    S["Trim"].cyl(0.152, 0.152, 0.035, (0, 0.96 + i * 0.17, 0.1), axis='Y', segs=24)
for sx in (-1, 1):
    vent_slots(S, 1.0, 1.9, 0.1, sx * 0.142, n=6, h=0.1, d=0.03)
S["Glow"].cyl(0.085, 0.085, 0.04, (0, 2.0, 0.1), axis='Y', segs=20)
prism(S["Trim"], [(1.0, -0.06), (1.46, -0.06), (1.46, 0.04), (1.0, 0.04)], 0.3)                               # fore grip
checkering(S, 1.05, 1.42, -0.04, 0.02, 0.151, nx=5, nz=2)
checkering(S, 1.05, 1.42, -0.04, 0.02, -0.151, nx=5, nz=2)
rail(S, -0.2, 0.74, 0.42, w=0.18)
optic(S, 0.24, 0.42, length=0.5, r=0.1, kind="scope")
ejection_port(S, 0.55, 0.14, 1)
charging_handle(S, 0.66, 0.3, -1)
lower(S, -0.34, 0.1, -0.13, w=0.33, depth=0.15)
trigger_group(S, -0.06, -0.12)
grip(S, -0.2, -0.16, rake=16, length=0.58, w=0.19)
side_panels(S, -0.3, 0.72, -0.06, 0.3, 0.171, rows=3)
stock(S, -0.4, 0.12, "tube", length=0.82, w=0.21)
wire(S, [(0.16, 0.5, -0.1), (0.2, 0.75, 0.0), (0.16, 0.9, 0.06)], r=0.022)

# --- Redline: shoulder rocket launcher, twin tubes, sighting pod
S = weapon("Redline")
for sx in (-1, 1):
    tube(S["Body"], 0.2, -0.8, 1.9, 0.0, x=sx * 0.21, segs=26)
    S["Trim"].cyl(0.215, 0.215, 0.07, (sx * 0.21, 1.84, 0), axis='Y', segs=26)
    S["Trim"].cyl(0.215, 0.215, 0.07, (sx * 0.21, -0.74, 0), axis='Y', segs=26)
    for i in range(4):
        S["Trim"].cyl(0.207, 0.207, 0.035, (sx * 0.21, -0.3 + i * 0.52, 0), axis='Y', segs=26)
    S["Glow"].cyl(0.15, 0.15, 0.04, (sx * 0.21, -0.78, 0), axis='Y', segs=22)                                 # exhaust
    S["Glow"].cyl(0.13, 0.13, 0.03, (sx * 0.21, 1.88, 0), axis='Y', segs=22)
S["Dark"].box((0.5, 1.6, 0.2), (0, 0.5, 0.14), bevel=0.03)                                                    # spine between tubes
S["Trim"].box((0.1, 1.5, 0.06), (0, 0.5, 0.25))
rail(S, 0.0, 1.0, 0.26, w=0.17)
S["Dark"].box((0.3, 0.42, 0.3), (-0.3, 0.9, 0.3), bevel=0.04)                                                 # sighting pod
S["Glow"].box((0.04, 0.3, 0.2), (-0.46, 0.9, 0.3))
S["Trim"].box((0.34, 0.08, 0.34), (-0.3, 0.68, 0.3))
wire(S, [(-0.28, 0.7, 0.2), (-0.1, 0.45, 0.1), (0.0, 0.2, 0.0)], r=0.024)
S["Dark"].box((0.34, 0.5, 0.26), (0, 0.0, -0.2), bevel=0.03)                                                  # receiver block
trigger_group(S, -0.08, -0.3)
grip(S, -0.22, -0.32, rake=16, length=0.56, w=0.19)
prism(S["Trim"], [(0.75, -0.2), (1.2, -0.2), (1.2, -0.1), (0.75, -0.1)], 0.26)                                # fore grip
checkering(S, 0.8, 1.16, -0.18, -0.12, 0.131, nx=5, nz=2)
S["Dark"].box((0.42, 0.44, 0.14), (0, -0.5, 0.26), bevel=0.03)                                                # shoulder rest
S["Trim"].box((0.46, 0.1, 0.4), (0, -0.7, 0.2), bevel=0.02)
for sx in (-1, 1):
    sling_mount(S, 1.3, 0.22, sx)

# --- Executioner: giant energy greatsword
S = weapon("Executioner")
rings = []
for i in range(16):
    t = i / 15
    y = 0.6 + t * 2.7
    w = 0.3 * (1 - 0.1 * t) * (1 - 0.82 * max(0, t - 0.7) / 0.3)
    th = 0.075 * (1 - 0.4 * t)
    rings.append([(0, y, w), (th, y, w * 0.1), (0, y, -w), (-th, y, w * 0.1)])
loft(S["Body"], rings)
for i in range(15):                                                                                           # fuller + edge glow
    t = i / 14
    y = 0.65 + t * 2.6
    w = 0.3 * (1 - 0.1 * t) * (1 - 0.82 * max(0, t - 0.7) / 0.3)
    S["Dark"].box((0.09, 0.19, w * 0.5), (0, y, 0), bevel=0.01)
    S["Glow"].box((0.03, 0.19, 0.035), (0, y, w * 0.98))
    S["Glow"].box((0.03, 0.19, 0.035), (0, y, -w * 0.98))
    if i % 3 == 0:
        S["Trim"].box((0.1, 0.05, w * 1.6), (0, y, 0), bevel=0.01)
S["Dark"].box((0.74, 0.16, 0.2), (0, 0.56, 0), bevel=0.03)                                                    # crossguard
for sx in (-1, 1):
    prism(S["Trim"], [(0.5, sx * 0.1), (0.62, sx * 0.4), (0.76, sx * 0.36), (0.62, sx * 0.08)], 0.16)
    S["Glow"].box((0.06, 0.1, 0.1), (0, 0.66, sx * 0.34))
S["Dark"].cyl(0.075, 0.07, 0.92, (0, 0.06, 0), axis='Y', segs=20)                                             # grip
for i in range(10):
    S["Trim"].cyl(0.082, 0.082, 0.035, (0, -0.34 + i * 0.09, 0), axis='Y', segs=20)
S["Trim"].sphere(0.1, (0, -0.46, 0), scale=(1, 1.3, 1), segs=22, rings=11)                                    # pommel
S["Glow"].sphere(0.05, (0, -0.56, 0), segs=16, rings=8)
S["Glow"].box((0.07, 0.3, 0.07), (0, 0.3, 0.0))

# =====================================================================
# MELEE
# =====================================================================
# --- Combat Knife
S = weapon("CombatKnife")
rings = []
for i in range(10):
    t = i / 9
    y = 0.2 + t * 0.78
    w = 0.072 * (1 - 0.86 * t * t)
    th = 0.022 * (1 - 0.5 * t)
    rings.append([(0, y, w), (th, y, w * 0.1), (0, y, -w * 0.5), (-th, y, w * 0.1)])
loft(S["Body"], rings)
for i in range(9):
    t = i / 8
    S["Glow"].box((0.01, 0.1, 0.014), (0, 0.24 + t * 0.72, 0.071 * (1 - 0.86 * t * t)))
for i in range(5):                                                                                            # serrations on the spine
    S["Dark"].box((0.05, 0.05, 0.04), (0, 0.3 + i * 0.07, -0.035), rot=[('X', 45)])
S["Dark"].box((0.13, 0.07, 0.16), (0, 0.17, -0.01), bevel=0.012)                                              # guard
S["Dark"].cyl(0.04, 0.038, 0.42, (0, -0.06, -0.01), axis='Y', segs=16)                                        # handle
for i in range(7):
    S["Trim"].cyl(0.045, 0.045, 0.028, (0, -0.22 + i * 0.055, -0.01), axis='Y', segs=16)
S["Trim"].box((0.08, 0.06, 0.07), (0, -0.29, -0.01), bevel=0.012)                                             # pommel
S["Trim"].cyl(0.012, 0.012, 0.05, (0, -0.31, -0.01), axis='Z', segs=8)

# --- Photon Blade: beam saber
S = weapon("PhotonBlade")
S["Dark"].cyl(0.075, 0.075, 0.78, (0, 0.0, 0), axis='Y', segs=22)                                             # hilt
for i in range(5):
    S["Trim"].cyl(0.085, 0.085, 0.045, (0, -0.3 + i * 0.15, 0), axis='Y', segs=22)
knurl(S, -0.24, 0.1, 0.078, rows=4, cols=20)
S["Trim"].cyl(0.098, 0.088, 0.1, (0, 0.42, 0), axis='Y', segs=24)                                             # emitter shroud
for k in range(6):
    a = k * math.tau / 6
    S["Trim"].box((0.035, 0.13, 0.06), (math.cos(a) * 0.088, 0.46, math.sin(a) * 0.088), rot=[('Y', -math.degrees(a))])
S["Glow"].cyl(0.052, 0.052, 0.04, (0, 0.47, 0), axis='Y', segs=20)
S["Body"].cyl(0.046, 0.02, 1.6, (0, 1.28, 0), axis='Y', segs=20)                                              # blade core
S["Glow"].cyl(0.062, 0.03, 1.62, (0, 1.28, 0), axis='Y', segs=20)
for i in range(8):
    S["Glow"].cyl(0.072 - i * 0.004, 0.072 - i * 0.004, 0.02, (0, 0.6 + i * 0.19, 0), axis='Y', segs=18)
S["Trim"].box((0.1, 0.09, 0.1), (0, -0.3, 0), bevel=0.015)                                                    # pommel
S["Glow"].box((0.03, 0.2, 0.03), (0.076, 0.1, 0))
wire(S, [(0.07, -0.12, 0.05), (0.09, 0.1, 0.07), (0.07, 0.34, 0.05)], r=0.014, part="Trim")

# --- Plasma Edge: twin-prong energy sword
S = weapon("PlasmaEdge")
S["Dark"].box((0.19, 0.46, 0.22), (0, 0.0, 0), bevel=0.035)                                                   # handle block
for k in range(5):
    S["Trim"].box((0.205, 0.035, 0.235), (0, -0.18 + k * 0.09, 0))
S["Glow"].box((0.045, 0.3, 0.05), (0.098, 0.0, 0.0))
S["Glow"].box((0.045, 0.3, 0.05), (-0.098, 0.0, 0.0))
S["Body"].box((0.3, 0.3, 0.3), (0, 0.34, 0), bevel=0.05)                                                      # emitter head
for k in range(6):
    a = k * math.tau / 6
    S["Trim"].box((0.05, 0.2, 0.07), (math.cos(a) * 0.14, 0.36, math.sin(a) * 0.14), rot=[('Y', -math.degrees(a))])
S["Glow"].sphere(0.09, (0, 0.44, 0), segs=20, rings=10)
for sx in (-1, 1):                                                                                            # the two curved prongs
    rings = []
    for i in range(13):
        t = i / 12
        y = 0.5 + t * 1.5
        spread = sx * (0.1 + 0.42 * math.sin(t * 2.1))
        w = 0.12 * (1 - 0.88 * t * t)
        th = 0.035 * (1 - 0.6 * t)
        rings.append([(spread, y, w), (spread + th, y, 0), (spread, y, -w), (spread - th, y, 0)])
    loft(S["Body"], rings)
    for i in range(12):
        t = i / 11
        y = 0.52 + t * 1.46
        spread = sx * (0.1 + 0.42 * math.sin(t * 2.1))
        w = 0.12 * (1 - 0.88 * t * t)
        S["Glow"].box((0.02, 0.14, 0.024), (spread, y, w * 0.95))
        S["Glow"].box((0.02, 0.14, 0.024), (spread, y, -w * 0.95))
        if i % 3 == 0:
            S["Trim"].box((0.055, 0.05, w * 1.8), (spread, y, 0), bevel=0.008)
S["Glow"].box((0.04, 0.9, 0.04), (0, 1.0, 0))

# ---------------- build + export ----------------
cw = coll("Weapons3")
objs = []
for name, P in W.items():
    for role, pc in P.items():
        if len(pc.bm.verts) == 0:
            continue
        objs.append(pc.build(cw, "Weapon_" + name + "_" + role, role, smooth=role == "Glow"))
finish(objs, 0.0065, 2)
bpy.ops.object.select_all(action='DESELECT')
for o in cw.objects:
    o.select_set(True)
bpy.context.view_layer.objects.active = cw.objects[0]
bpy.ops.export_scene.fbx(filepath="/tmp/gen3/Weapons3.fbx", use_selection=True, axis_forward='-Z', axis_up='Y',
                         apply_scale_options='FBX_SCALE_UNITS', bake_space_transform=True,
                         use_mesh_modifiers=True, mesh_smooth_type='FACE')
bpy.ops.wm.save_as_mainfile(filepath="/tmp/gen3/Weapons3.blend")
dg = bpy.context.evaluated_depsgraph_get()
out = {}
for name in W:
    os_ = [o for o in cw.objects if o.name.split("_")[1] == name]
    tri = sum(len(o.evaluated_get(dg).data.polygons) for o in os_)
    vs = [o.matrix_world @ Vector(c) for o in os_ for c in o.bound_box]
    out[name] = [tri, [round(max(v[i] for v in vs) - min(v[i] for v in vs), 2) for i in range(3)]]
print(json.dumps(out))
