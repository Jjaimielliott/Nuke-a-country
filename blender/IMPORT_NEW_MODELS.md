# Importing the new models into Studio

Everything below lives in `blender/`. Import each FBX with **Import 3D**, then move the
resulting MeshParts into `ReplicatedStorage.Models` (in a folder, any name — the game
finds meshes by name anywhere under `Models`).

**Delete the old meshes with the same names first**, or the game will keep finding the old ones.

| File | What it holds | Old meshes to delete first |
|---|---|---|
| `Aliens2.fbx` | 7 enemy ships incl. the boss, 4 parts each (`Alien_<Ship>_<Hull\|Trim\|Dark\|Glow>`) | all `Alien_Cruiser_*`, `Alien_Blade_*`, `Alien_Twinprong_*`, `Alien_Pyramid_*`, `Alien_Reaver_*`, `Alien_Bloom_*`, **and `Alien_Harbinger_*`** |
| `NukeRocket.fbx` | the nuke (`Rocket_<Body\|Accent\|Dark\|Glow>`) | the old `Rocket` mesh |
| `TurretsNew.fbx` | 50 AA turret sets: 5 types × 10 tiers | all `Bulwark_T*`, `Ripper_T*`, `Hailstorm_T*`, `Warden_T*`, `Flak_T*` |
| `TroopTurretNew.fbx` | anti-personnel sentry (`TroopTurret_Base_*`, `TroopTurret_Head_*`) | the old `TroopTurret_*` |
| `SoldiersNew.fbx` | 4 troop ranks, split into limbs (see below) | the old `Soldier_Body/Trim/Dark/Skin` |
| `Weapons3.fbx` | all 15 weapons (`Weapon_<id>_<Body\|Trim\|Dark\|Glow>`) | every `Weapon_*` mesh, **including the ones from `RangerNew.fbx`** |
| `Boats.fbx` | 10 warship tiers (still not imported) | all `Boat_T*` |

`PlasmaTurret.fbx` and `RailgunTurret.fbx` are already in. `RangerNew.fbx` and the old
`Weapons.fbx` are superseded by `Weapons3.fbx` — delete their `Weapon_*` meshes first. `BossShip.fbx`
is superseded — the Harbinger now comes from `Aliens2.fbx`, so delete the old
`Alien_Harbinger_*` meshes before importing or you'll have two of each.

## Troops

`SoldiersNew.fbx` holds four ranks — Civilian, Militia, Marine, SpecOps — and each one is
split into five limb groups so the game can walk it:

    Soldier_<Rank>_<Torso|ArmL|ArmR|LegL|LegR>_<Body|Trim|Dark|Skin>

The server assembles all twenty meshes of a rank as one figure, welds the torso group to
the hit box, and joins each limb with a Motor6D at the hip or shoulder, then swings them
in time with how fast the troop is actually moving. The joint heights are baked into
`L.TROOP_JOINTS` in GameServer and must match the Blender script (hip 2.78, shoulder 4.26,
shoulder offset 0.78, overall height 5.9) — change one and change the other.

Which rank spawns depends on the Barracks level: civilians and militia at first, marines
from level 6, drop troopers from level 9. Each one gets a small random colour shift so a
squad doesn't look like a row of clones.

If the meshes aren't imported the game quietly falls back to the old block soldiers, so
nothing breaks while you wait.

## The nuke

`Rocket_Body` etc. assemble into one model named `Rocket`. The game scales it to 19 studs
tall, so the Blender size doesn't matter — only the proportions. Nose points +Z in Blender
(= up in Roblox).

## Turrets

Names must be exact: `<Type>_T<tier>_<Part>`, e.g. `Flak_T7_Head`.
Parts are `Base`, `BaseTrim`, `BaseGlow`, `Head`, `HeadTrim`, `Gun`, `Glow`, `Coil1..3`.
The base sits on the ground; the head's parts are centred on their own pivot so the game can
aim them. In the FBX each tier is laid out along X and each type along Y, but the exporter
zeroes the offsets, so every set imports on top of the others — that's expected, just move
them all into `Models` together.

## Facing

Blender +Y becomes Roblox +Z. Ships are modelled nose-at-+Y, so they fly nose-first. If
anything comes in backwards, rotate the pieces by π about Y in the assemble step (the armour
pieces already do this).

## Colours

Nothing is textured. The game paints every part by the suffix of its name
(`paintBySuffix`), so a part must end in one of the suffixes above or it stays grey.

- Ships: `Config.AlienHull / AlienTrim / AlienDark / AlienGlow`, keyed by ship id.
  Hive ships (Reaver, Blade, Bloom, Harbinger) are purple with gold trim and glass hulls;
  Navy ships (Cruiser, Twinprong, Pyramid) are grey steel with blue drive light.
- Turrets: `Config.TurretTypes[<type>].Armor / .Glow` and `Config.TierTrim[tier]`.

## Ship lights

Handled in code, not in the model: `L.animateGlow` picks up every Neon part on an imported
ship and runs it on a shared loop — a slow breathing pulse, plus every 7th part as a strobe
chasing nose to tail. Nothing to set up at import time.

## Weapons

`Weapons3.fbx` holds all fifteen, each as four meshes named
`Weapon_<id>_<Body|Trim|Dark|Glow>`. They are modelled barrel-forward along +Y with the
bore roughly on the Z centreline, which is what the hand pose expects.

Built from a shared parts library (`gunlib.py`) so they look like one armoury: Picatinny
rails with individual cross slots, M-LOK handguards, fluted barrels, muzzle brakes with
ports, charging handles, ejection ports with deflectors, selector switches, trigger groups
with real guards, checkered grip panels, flared magwells, magazines with witness windows
and floor plates, buffer tubes with adjustment notches, scopes with turrets and knurling,
bipods, sling loops and screws throughout.

Counts run 1.8k (combat knife) to 18k (Ranger), against a few hundred to ~3k before.
