# Importing the new models into Studio

Everything below lives in `blender/`. Import each FBX with **Import 3D**, then move the
resulting MeshParts into `ReplicatedStorage.Models` (in a folder, any name — the game
finds meshes by name anywhere under `Models`).

**Delete the old meshes with the same names first**, or the game will keep finding the old ones.

| File | What it holds | Old meshes to delete first |
|---|---|---|
| `Aliens2.fbx` | 6 enemy ships, 4 parts each (`Alien_<Ship>_<Hull\|Trim\|Dark\|Glow>`) | all `Alien_Cruiser_*`, `Alien_Blade_*`, `Alien_Twinprong_*`, `Alien_Pyramid_*`, `Alien_Reaver_*`, `Alien_Bloom_*` |
| `NukeRocket.fbx` | the nuke (`Rocket_<Body\|Accent\|Dark\|Glow>`) | the old `Rocket` mesh |
| `TurretsNew.fbx` | 50 AA turret sets: 5 types × 10 tiers | all `Bulwark_T*`, `Ripper_T*`, `Hailstorm_T*`, `Warden_T*`, `Flak_T*` |
| `TroopTurretNew.fbx` | anti-personnel sentry (`TroopTurret_Base_*`, `TroopTurret_Head_*`) | the old `TroopTurret_*` |
| `SoldierNew.fbx` | barracks trooper (`Soldier_<Body\|Trim\|Dark\|Skin>`) | the old `Soldier_*` |
| `Boats.fbx` | 10 warship tiers (still not imported) | all `Boat_T*` |

`PlasmaTurret.fbx`, `RailgunTurret.fbx`, `BossShip.fbx`, `RangerNew.fbx` are already in.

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
