# Nuke a Country — project plan and handover

Read this first if you're picking up the game, whether you're a person or a Claude session.
`README.md` covers the code layout, Rojo setup and model naming. This file covers the
**rules**, **what's done**, **what's in progress** and **what's next**.

_Last updated: 2026-12-08._

---

## 1. Ground rules (the owner's rules; don't break them)

1. **Never delete, replace or regenerate the map, islands, buildings, environment or models.**
2. **Never restart the project or create a new Roblox game.**
3. **Never overwrite existing scripts with simplified rewrites.** Make small, targeted edits.
4. **Never remove existing gameplay systems.**
5. **Never change the DataStore name or the save key**, and never reset, discard or overwrite
   player data. New save fields must be added so old saves still load (see §4).
6. **Don't change economy values, prices, weapon stats or progression** without the owner's approval.
7. **Explain and justify big changes to `GameServer.server.lua` before making them.**
8. **Never work on `main` directly.** Use a feature branch. Merge or push only when the owner asks.
9. Make small, reversible changes and test each stage in Studio.
10. **Faction bonus values and mappings:** ask before rebalancing. Faction *switching* is not
    implemented and needs approval.
11. Don't start unrelated features while doing a task.

## 2. Technical gotchas (these will bite you)

- **200-local limit:** `GameServer.server.lua` and `ClientUI.client.lua` are at Luau's limit of
  200 locals in the main chunk. **Never add a new top-level `local` to either file.** Put new
  state and functions on the existing `L.*` (logic) / `R.*` (remotes) tables, or in a new
  ModuleScript or LocalScript (as `FactionService`, `CountryNameService` and `FactionUI` do).
  An extra local breaks the whole script at load, and it only shows up in Studio.
  `CombatController.client.lua` has room (about 75 top-level locals).
- **How saves load** (`loadData` in GameServer):
  - A scalar field is copied only if the saved value has the same type as the default in `Config`.
  - Count tables (`mergeCounts`) keep only IDs that exist in the defaults.
  - The Weapons table keeps only IDs that exist in `Config.Weapons`.
  - Rebirth wipes Upgrades and Skills (except AutoLaunch).
  - To add a save field, add a default in `Config` and it loads safely for old players.
- **Weapon models** live in ReplicatedStorage › Models, named `Weapon_<Id>_<Body|Trim|Dark|Glow>`
  and found with a recursive search by name. The repo's `Models.rbxm` is an **old export without the
  weapon meshes**. The owner imported `Weapons3.fbx` into the place by hand. If guns are
  invisible, the meshes are missing from the place. Re-export Models to `Models.rbxm` when convenient.
- **Faction weapons** reuse other guns' meshes through `ModelFrom` (`Config.WeaponModelId`) until
  they have their own.
- **Faction modifiers:** `Config.FactionModifier(data, stat)`. Cooldowns and times are *divided* by it;
  damage and costs are *multiplied* by it.
- Rojo: run `StartRojo.bat` (or `rojo.exe serve`), then in Studio use Plugins › Rojo › Connect.
  Studio's command bar runs code with **Ctrl+Enter**, not Enter.

## 3. Branches and status

| Branch | State |
|---|---|
| `main` (pushed) | Faction system, save reliability fix, FactionUI fix, **country names** (`eee5e7e`) |
| `faction-gameplay` (pushed) | `1bcb963`: all 8 faction bonuses mapped to real systems and switched on. Tested in Studio. |
| `faction-weapons` (pushed, from `faction-gameplay`) | **Work in progress, the branch to work on.** `49d0fd8` faction weapons, `2549a58` aiming overhaul (below). Not merged; Studio tests still pending |

Merge order when the owner approves: `faction-gameplay` → `main`, then `faction-weapons` → `main`.

## 4. Finished features (for reference)

- **Factions** (`src/shared/Factions.lua`, `src/server/FactionService.lua`, `src/client/FactionUI.client.lua`):
  - 4 playable factions: Veydran, Terran, Kethar, Axiom. The player picks one, saved as `FactionId`.
  - **Kethar Dominion replaced Zha'Kari (2026-12-09, branch `kethar-dominion`, not merged).**
    - `Factions.Renames = { ZhaKari = "Kethar" }` migrates old saves on load, through `Normalize`
      in `FactionService.SanitizeData`. It keeps `FactionJoinedAt`. Never delete a rename entry.
    - Kethar keeps Zha'Kari's exact bonuses, reworded.
    - Publish note: shut down old servers when releasing this, because old code would read "Kethar"
      as no faction.
  - **Zha'Kari Swarm is now the hostile NPC faction** (`Factions.Enemies.ZhaKari`, not selectable).
    - It has 6 planned unit classes and is data only so far.
    - Proposed invasions reuse the airship event, raid defenders, gun hit code and payout-by-share
      rewards. Not built yet; needs approval.
  - 8 stats, all active:
    - ConventionalManufacturing → weapon damage.
    - ResearchTime → skill cost.
    - BiologicalProduction → defender damage and repair speed.
    - AutomatedProduction → Air Wing and Auto-Launcher recharge.
    - The other four were wired from the start. See `Factions.lua` for the `Effect` text of each.
  - Don't change the bonus `Text` strings; they're the owner's wording.
- **Country names** (`src/server/CountryNameService.lua`, `src/client/CountryNameUI.client.lua`):
  - 3–20 characters.
  - Server-side TextService filtering (also checks case and space variants), plus a rate limit.
  - Name once only. A rename is designed in (`Config.CountryRenameEnabled = false`) but not sold.
  - Shown on the island sign, leaderboards and raid notifications.
  - Tests: `tools/CountryNameTests.lua` (server) and `tools/CountryNameRemoteTests.lua` (client).

## 5. In progress on `faction-weapons`

### 5a. Faction weapons: one per faction, buyable only by members
Defined in `Config.Weapons` with `Faction = "<id>"` and `ModelFrom = "<existing gun>"`, recoloured:

| Weapon | Faction | Slot | Mesh from |
|---|---|---|---|
| Helios Particle Lance | Axiom | Primary | Halcyon |
| Aegis Railgun | Terran | Special | Longwatch |
| Bio-Corrosive Cannon | Zha'Kari | Special | Sunburst |
| Vortex Plasma Cannon | Veydran | Heavy | Redline |

- The restriction is enforced on the **server** (`Config.WeaponAllowed`, checked in the WeaponRemote
  and in `equippedWeapon`). The shop shows a lock and "<FACTION> ONLY" for other factions' weapons.
- **Still to do:**
  - Run `tools/FactionWeaponTests.lua` in the Server command bar.
  - Run `tools/FactionWeaponRemoteTests.lua` in the Client command bar.
  - Manual test as Axiom: buy the Helios Particle Lance, equip, fire, reload, upgrade, rejoin to check
    it's still owned, and check the other three are locked.
  - If anything fails, fix it on `faction-weapons`.

### 5b. Aiming overhaul (Halo-style); its own commit, separate from 5a
- Arms up and the gun shown whenever armed (Q), at home as well as in raids. The tracer starts at the muzzle.
- Third person:
  - Mouse locked to the centre, body faces the camera direction, arm pitch follows where you look
    (clamped ±50°).
  - Over-the-shoulder camera offset (`Config.AimShoulder`).
- Aim down sights:
  - Right mouse button, L2, or the AIM button on touch.
  - Zoom per weapon class (`Config.AimZoom`).
  - Red dot, or a full scope for snipers in first person (`Config.AimScope`).
- First-person crosshair. First-person tracers are drawn by the client from the visible barrel;
  the server's copy of your own tracers is removed locally.
- **Bug fixed:** the joint rest pose is stored as a `PoseBase` attribute on the joint. The old
  weak-table cache let poses stack up, so arms ended up pointing at the sky.
- Poses are applied in the torso frame (`L.posed`). The gun's grip in the hand is worked out from the
  arm joint chain (`L.gunInHand`) so unusual avatars hold it correctly.
- **Status:**
  - First person: confirmed good.
  - Third-person pose: confirmed good.
  - Last thing being checked: in first person there were two tracers, one from the barrel and one not.
    A fix is in, so confirm in Studio that only one tracer shows.
  - Also check that the red dot and sight line up (`Config.AimSightHeight`) and that the sniper scope
    blackout covers the screen.

### 5c. Faction weapon 3D models in Blender (branch `faction-weapon-models`, not in the game yet)

- Everything is in `blender/faction_weapons/`. One Python module per weapon (`td_*.py` = Terran
  Directorate), with shared parts in `terran_kit.py` and modelling helpers in `wlib.py`.
  Build with `.\blend.ps1 <module> full 1800` (PowerShell). Outputs go to `renders/` (sheets, reload
  videos) and `export/<ID>/` (FBX/GLB, texture PNGs, `<ID>_reload.json`).
- Terran set done, awaiting the owner's approval: Breach (rifle), Raptor (SMG, extended stock),
  Longshot (sniper), Hammer (shotgun), Bastion (rocket launcher), Vanguard (hand cannon) and
  Breacher (hatchet).
  - The Bastion and Vanguard follow the owner's reference *layouts* (a Destiny-style rocket launcher
    and hand cannon) but are original designs. Don't copy real Destiny weapons.
- Reloads: parts built inside `with rig("Mag"):` are exported as separate MeshParts
  (`Weapon_<ID>_<Tag>_<Group>`). Each module's `RELOAD` dict holds the keyframes. `blend.ps1 <module>
  anim` re-renders just the reload video from the saved `.blend`.
- **Integrated (2026-12-09, owner approved; not yet tested in Studio):** 7 new Terran-only weapons in
  `Config.Weapons` (`TerranBreach`, `TerranRaptor`, `TerranVanguard`, `TerranHammer`, `TerranLongshot`,
  `TerranBastion`, `TerranBreacher`). Stats and prices are copied 1:1 from their `ModelFrom` gun, and
  the owner chose this.
  - `Textured = true` keeps the baked SurfaceAppearance. That covers the viewmodel, the held gun
    and the shop preview.
  - `src/shared/WeaponRigs.lua` is GENERATED by `blender/faction_weapons/make_rigs.py`, so don't
    hand-edit it.
  - `Config.WeaponMeshNames` / `WeaponRig` / `WeaponRigPose` feed the viewmodel reload in
    `CombatController.placeViewmodel`.
  - The meshes must be imported by hand: see `blender/faction_weapons/game_import/HOW_TO_IMPORT.md`.
- **Tested in Studio 2026-12-09:** the meshes are imported into ReplicatedStorage › Models with
  SurfaceAppearance textures, and the new models show in game.
- **Old guns removed (2026-12-09, owner's decision):** all 20 older weapons, including the four faction
  signature guns, are gone from `Config.Weapons`. The 7 TD guns are now the whole armoury and are
  open to every faction (no `Faction` lock).
  - Saves: `Config.WeaponRenames` carries Ranger, Vespid, Thornback, Breaker, Longwatch, Redline and
    CombatKnife (and their upgrade levels) over to the TD gun that copied their stats. Every other old
    gun is dropped on load.
  - The defaults are now TerranBreach and TerranBreacher.
  - The faction cards show the signature weapons as "Planned".
  - The old `Weapon_*` meshes stay in Models as the ModelFrom fallback.
- Next: new signature weapons, then the Veydran, Zha'Kari and Axiom sets. Dual-wield SMG code comes later.

## 6. Ideas and next steps (need the owner's approval before starting)

- Proper meshes for the 4 faction weapons (they currently borrow meshes).
- Faction switching (with a cooldown or cost).
- Paid country rename (the architecture is ready, but it isn't sold yet).
- Re-export `Models.rbxm` so the repo includes the weapon meshes.

## 7. How to test

- Studio › Play. Watch the Output window.
- Test scripts live in `tools/`. Paste them into the command bar (Server or Client context, as the
  file header says) and run with Ctrl+Enter.
- There's no Luau compiler locally, so a check for balanced blocks plus `rojo build -o test.rbxlx`
  is the offline check. Real verification happens in Studio.
