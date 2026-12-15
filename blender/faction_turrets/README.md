# Owner's Meshy faction turrets (TEST)

Static textured game meshes prepared from `NukeACountry/Faction Turrets/` (read only, never modified).

    blender -b --factory-startup --python probe.py       # tris / islands / renders of every source
    blender -b --factory-startup --python build.py       # export/<Id>_GAME.fbx + game_import/ALL/

- `common.py`: source discovery and the `CATALOG` (Meshy tag -> turret id, faction). The same export sits in
  several faction folders; each model is built once. The `SciFi_*` hand guns in "human turrets" are skipped.
- `build.py`: `FACING` = which way each raw model's gun points; output gun along Roblox forward, base at y = 0,
  largest dimension 14 studs, one mesh `Turret_<Id>_Body` with the Meshy textures embedded.
- In game: `Config.TurretTypes` entries with `Mesh = "Turret_<Id>_Body"` (`Config.FactionTurretOrder`),
  placed by `L.placeMeshTurret`, turning left/right only (`L.aimTurret`). Free, +0% shoot-down, all factions.

Import: Studio > File > Import 3D, all 12 files in `game_import/ALL/`. On Play the server moves them into
ReplicatedStorage > Models > Turrets (`L.gatherWeaponModels`) and warns about any that are missing.

Built 2026-12-15: 12 turrets, 9.4k-15.2k tris each.
