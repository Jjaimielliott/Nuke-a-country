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

### 5d. Full faction arsenals (branch `faction-arsenal`, from `kethar-dominion`; uncommitted, awaiting approval)

- **Plasma Rifle V3 (2026-12-09), awaiting design approval.** The user rejected v1 and v2 as "too human". The new `vy_plasma_rifle_v3.py` (ID `VYPlasmaRifleV3`) has no stock, magazine, pistol grip, trigger guard, rail, barrel or brake. In their place:
  - a carapace of armour scales and a reactor on the right flank;
  - jaws with plasma rails and a lens-shaped aperture;
  - a sinew grip and support loop.

  Reload: the crest hood and gill covers open to vent, then close. Game mesh 30,258 tris.
  - Review sheet: `renders/review/REVIEW_plasma_rifle_v3.jpg`, built with `review_views.py` + `compose_review.py`.
  - Shares GAME_ID `VeydranPlasmaRifle` with v1/v2, so don't run make_rigs until one version is chosen.
  - **V3 approved 2026-12-09.** Polish pass done:
    - finer bake detail (scale grooves and pitting, jaw ribbing);
    - reactor filaments now sit inside the slits;
    - soft steam material.

    Roblox caps textures at 1024, so the textures stay 1024.
  - The remaining Veydran weapons are being rebuilt in the V3 language one at a time, each shown next to V3 for approval.
    - **Plasma Pistol:** `vy_plasma_pistol_v2.py`, 18,724 tris. Sheet: `renders/review/REVIEW_plasma_pistol_v2.jpg`. Awaiting approval.
      - The user asked for each design to have its own features, and for green energy instead of blue.
      - Unique pistol anatomy: claws around a caged charge orb, a segmented charge collar, glowing capsules on the left flank, a twin V dorsal fin and an open grip with a hooked spur.
      - Reload: three tail petals bloom open to vent.
    - **Pistol approved 2026-12-09.** The user asked for every gun to be unique, so each now has its own anatomy and energy colour. The shared helper is `vy_family.py`.

      | Gun | Module | Energy | Tris | Anatomy | Reload |
      |---|---|---|---|---|---|
      | SMG | `vy_plasma_smg_v2.py` | magenta | 17,196 | rotary emitter drum, caged flank pods, antler fore-handle, tail fan | quills rise to vent |
      | Beam Sniper | `vy_beam_sniper_v2.py` | amber | 20,416 | tuning-fork tines through focusing halos, eye stalk, strapped belly core, crescent brace | elytra wings open, halos slide |
      | Trace Rifle | `vy_trace_rifle_v2.py` | crimson | 19,576 | **redesign 2** (the user said the centipede version "sucks"): long rifle with an exposed channel in a ribcage under a top blade, arrowhead nozzle, dorsal sail, flank vials, bladed fin fore-grip | ribcage flares open |
      | Plasma Launcher | `vy_plasma_launcher_v2.py` | orange | 18,316 | toothed maw with a plasma egg, rhino-horn carry handle, vent chimneys, pore-cell tail, shoulder saddle | jaw drops, caps lift, new egg grows |

      - Sheets: `renders/review/REVIEW_veydran_guns.jpg` (shows the old trace rifle), `REVIEW_trace_rifle_v2.jpg` and `LINEUP_veydran.jpg`.
      - Awaiting approval.
      - **AAA detail pass (trial on the Trace Rifle, 2026-12-09):**
        - `wlib.surface()` has new opt-in `relief=` options ("chitin" Voronoi cells with recessed cracks, or "fiber" striations), plus `tint2=` hue drift.
        - `vy_family.aaa_materials()` uses them.
        - In `run.py`, a module with `TEXTURE_SETS = "per_group"` bakes Body, Dark, Trim (+ Glow) and Rig into separate 1024 sets, one SurfaceAppearance each. Part names are unchanged.
        - Weapons without the flag bake exactly as before.
        - Comparison sheet: `renders/review/BEFORE_AFTER_trace_rifle_detail.jpg`.
        - Rolled out to all six Veydran guns on 2026-12-09. Sculpted plates (`vy_plasma_rifle_v3.FORM`, `loft_plate(dome, flare, lip)`), chitin/fibre relief and per-group texture sets. Sheet: `BEFORE_AFTER_veydran_1.jpg`.
    - **Axiom Collective redesign (started 2026-12-09).** The user asked for every faction to be unique to its species, Halo-style; Axiom should feel like a precursor machine race (reference: Halo 4 Promethean sheet, broad inspiration only).
      - Owner chose silver + blue hard-light, matching the faction's in-game colours.
      - New kit: `axiom2_kit.py`. Linear faceted `prism()` slabs, floating `side_plate()`s with hard-light `gap_glow`, `glyph()` circuit lines, `shard()`, `frame_ring()`, and brushed silver / graphite / steel / blue materials.
      - Template: `ax_particle_rifle_v2.py` (6,320 tris). Dorsal block with upper deck and floating sight, front blade, three floating plates per flank, emitter fork with a hard-light shard, windowed keel cell, triangular brace, chevron tail.
      - Reload: the whole gun unfolds, then snaps shut.
      - Sheet: `renders/review/REVIEW_axiom_particle_rifle_v2.jpg`.
      - 2026-12-10: the template was approved with the grey plates made white and more neon. The kit has `neon()`, `neon_top()`, `flank_plates()`, `frame_yz()`, `ax_grip()` and `chevron_tail()`. `run.py` has a new per-module `GLOW_PREVIEW` setting; it only changes the game-mesh render.
      - Built all 8 Axiom weapons as `ax_*_v2.py` (2.3k–6.8k tris each), each with its own anatomy and reload. Sheet: `renders/review/LINEUP_axiom.jpg`.
      - Reload visibility in game = scale >= 0.5, so use the scale value, not a flag, to hide a part.
      - Awaiting approval. Kethar (11 weapons) comes next. Terran models stay untouched. make_rigs has not been run.
      - 2026-12-10, user brief: redesign Axiom to exotic-weapon quality (premium sci-fi, real gun anatomy, floating parts). Round 1 is the Beam SMG, Disruptor and Hard-Light Blade as new `ax_*_v3.py` files (v1 and v2 untouched), using the new `axiom3_kit.py`.
        - The blade is energy only: a core, edge filaments, a translucent `Aura` part and `Motes`. Materialise on equip needs a client script and is not done; it needs approval.
        - New tools: `wire_render.py` makes wireframe renders of the exported GLB. `run.py` has a new `TRANSLUCENT` setting per group; it only affects the preview render.
        - 2026-12-10 evening: all 3 v3 builds are done (SMG 28.1k tris, Disruptor 32.7k, Blade 13.0k; largest single part 13.4k, under Roblox's 20k-per-mesh limit), and the wireframes are rendered. Approval sheet: `renders/review/REVIEW_axiom_v3_smg_disruptor_blade.jpg`. Awaiting approval. Do not start the other 5 weapons until approved.
      - The melee weapons (energy blade, gravity axe) are not redone yet.
      - 2026-12-11: the owner chose Meshy models instead of the Blender v2/v3 Axiom models. Audit: the OBJ exports were 0.5-2.8M tris (colour only), and the first FBX low-poly had only a normal map. The owner then supplied textured "Roblox 6k/8k" GLBs (colour + normal + metal/rough), which are now the only files in `Axiom Collective weapons/`.
        - Phase 2 (prep) is done in `blender/axiom_meshy/` (see its README): 8 catalogue weapons are split into static body + moving parts, sized against the Terran set and exported as `export/<Id>/<Id>_GAME.fbx` + 1024 PBR maps. Totals are 6.9k-10.3k tris; the largest single mesh is 8.6k. Review sheet: `blender/axiom_meshy/renders/REVIEW_axiom_meshy.jpg`. Awaiting approval.
        - New game ids: AxiomLaserPistol, AxiomParticleRifle, AxiomConvergenceSMG, AxiomRuptureShotgun, AxiomCoherenceSniper, AxiomAnnihilator, AxiomDisruptor, AxiomSolsticeBlade. The Axiom* entries in `WeaponRigs.lua` from the v2 Blender models are stale and must be replaced when rigs are made.
        - Not built: A-38 Cataclysm and A-97 Singularity (not in the catalogue; waiting on the owner).
        - Phase 3 plan: `AXIOM_PHASE3_PLAN.md`. Direction approved 2026-12-11 (8 weapons and prices, 8 Game Passes + R$ 1,799 bundle, Disruption, per-weapon headshot/recoil, non-damage stat upgrades). Revision 2 (cost formula fixed to match `Config.WeaponUpgradeCost`, DPS rechecked, sniper Coherence Limit, server-side ammo validation, git checkpoint plan) is waiting for the owner's review. Nothing implemented yet.
      - All v2/v3 modules share GAME_IDs with the old v1 files, so don't run make_rigs until the user approves swapping them in.

- **Modelled 2026-12-09 overnight:** 27 original weapons, all built in full with 0 failures.
  - Veydran (`vy_*.py`, violet with cyan glow): 8 weapons, kit in `veydran_kit.py`.
  - Axiom (`ax_*.py`, white and gold with amber glow): 8 weapons, kit in `axiom_kit.py`.
  - Kethar (`kd_*.py`, black and crimson, red glow and crystals): 11 weapons, kit in `kethar_kit.py`.
  - Each faction has a starter pistol: `VeydranPlasmaPistol`, `AxiomLaserPistol` and `KetharSpikePistol`.
  - Every gun has rigged moving parts and a `RELOAD`. The 4 melee weapons have no reload.
  - Build helpers: `build_all.ps1 a,b,c` (sequential, logs to `renders/build_all_log.txt`) and
    `contact.ps1 out.png a,b,c` (thumbnail grid).
  - Gallery: `renders/arsenal/index.html`, also published as the artifact "Faction Arsenal Models".
- `src/shared/WeaponRigs.lua` was regenerated by `make_rigs.py` and now covers 34 weapons. The
  change only adds entries; the Terran ones are unchanged. It has no effect until the weapons are
  in `Config.Weapons`.
- **Not done (needs the owner):**
  - Config entries: stats, prices, faction locks, free starter pistols, and new ClassAmmo classes.
  - Studio import of `export/<ID>/*_GAME.fbx`.
  - Per-faction firing effects and the crystal-shotgun overload.
  - Sound IDs.
  - Steam puffs in the reload videos render as opaque spheres (affects the preview only).
- Human additions (DMR, LMG, railgun, grenade launcher) and the Zha'Kari NPC weapons are not modelled yet.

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
