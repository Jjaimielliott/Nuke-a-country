# Nuke a Country

An AFK nuke tycoon for Roblox: 10 islands in a ring, free 30-second nuke launches,
a uranium skill tree, airship events, raids, clans, daily quests, leaderboards and war mode.

## How the code is laid out

| File | Goes into | What it does |
|---|---|---|
| `src/shared/Config.lua` | ReplicatedStorage › Config | Every number in the game: prices, rewards, timers, skins, quests |
| `src/server/GameServer.server.lua` | ServerScriptService › GameServer | All the game logic, saving, islands, nukes, raids, war |
| `src/client/ClientUI.client.lua` | StarterPlayerScripts › ClientUI | HUD, shop, menus, daily/top/war windows, tutorial |
| `src/client/CombatController.client.lua` | StarterPlayerScripts › CombatController | First-person raids, guns, sprint/slide |
| `Models.rbxm` | ReplicatedStorage › Models | Imported Blender meshes: rocket, 7 turret types × 10 tiers, 10 reactor tiers, 10 boat tiers, rocket skins, alien ships, jet skins, 15 weapons |
| `blender/` | (not synced) | `NukeModels.blend` source file and the FBX exports |

## Working with Rojo (live sync into Studio)

1. Install the **Rojo** plugin in Roblox Studio (Creator Store → Plugins → "Rojo" by Rojo).
2. Install the Rojo tool: either the **Rojo** extension in VS Code, or `aftman install` in this folder.
3. In this folder run `rojo serve` (or VS Code: *Rojo: Open menu → Start server*).
4. In Studio, open a place (or a blank Baseplate), click **Rojo → Connect**. The scripts sync in live;
   every file change appears in Studio straight away.

Build a place file without Studio: `rojo build -o NukeACountry.rbxlx`

Or, without Rojo, copy the scripts into your one existing place file (keeps models and everything else):
`python tools/update_place.py ..\NukeACountry.rbxlx`

## Undoing a bad change

Every change is a git commit. To see history: `git log --oneline`.
To throw away uncommitted edits to a file: `git checkout -- path/to/file`.
To go back to an older version of everything: `git revert <commit>` (keeps history) — Rojo pushes the
restored files into Studio automatically.

## Before publishing

- Create the Developer Products on the Creator Dashboard and paste their IDs into `Config.Products`.
- Game Settings → Security → turn on **Enable Studio Access to API Services** (saving, leaderboards).
- Set Max Players to 10.

## Updating a 3D model

1. Edit `blender/NukeModels.blend` in Blender and export the changed object as FBX.
2. In Studio: Home › Import 3D, pick the FBX, then drag the result into ReplicatedStorage › Models
   (replace the old one, keep the same name and part names).
3. Right-click Models › Save / Export › Save to File… over `Models.rbxm`, then commit.

Tiered meshes are named `<Thing>_T<tier>_<Part>` (e.g. `Warden_T3_Head`, `Reactor_T7_Core`, `Boat_T5_Hull`).
Turret parts: `Base`, `BaseTrim`, `BaseGlow`, `Head`, `HeadTrim`, `Gun`, `Glow`, `Coil1-3`.

Other models are named `<Kind>_<Design>_<Part>`:

| Kind | Designs | Parts |
| --- | --- | --- |
| `RocketSkin` | Heatvent, Sawtooth, Voidspine, Clockwork, Swarm, Wyrm | Body, Accent, Dark, Glow |
| `Alien` | Cruiser, Blade, Twinprong, Pyramid, Reaver, Bloom | Hull, Trim, Dark, Glow |
| `Jet` | Striker, Dropship, Specter, Crystal, Modular, Aurum | Body, Trim, Dark, Glow |
| `Weapon` | every id in `Config.WeaponOrder` | Body, Trim, Dark, Glow |

Colours come from Config (e.g. `Config.Weapons.Thornback.Glow`), so a mesh can be repainted without re-exporting.
Weapons point along Blender +Y (Roblox forward) with the grip near the origin; 1 Blender unit = 1 stud.
The game colours each part by its suffix: Base/Head (armour), BaseTrim/HeadTrim (tier colour), Gun, Glow (neon),
Shell/Trim/Core/Base (reactor), Hull/Deck/Super/Gun/Glow (boat).

Part names matter: the game recolours `Body`/`Nose` and `Band`/`Band2`/`Fins`/`Badge` for rocket skins,
and looks up `Tower`, `Core`, `TurretBase`, `TurretHead`, `Hull` by name. If a model is missing the
game falls back to simple block shapes.
