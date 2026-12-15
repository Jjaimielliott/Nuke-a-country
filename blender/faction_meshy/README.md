# Owner's Meshy faction weapons (staging)

Static game meshes prepared from `NukeACountry/faction weapons/` (read only, never modified).
The 8 catalogue Axiom weapons with moving parts are in `blender/axiom_meshy/`; this folder holds everything else.
Nothing here is imported into the game yet.

    blender -b --factory-startup --python probe.py              # tris / textures / axis renders of every source
    blender -b --factory-startup --python build.py -- <filter>  # filter = faction (Human, Kethar, Axiom, Veydran) or tag

- `common.py`: source discovery, the `CATALOG` (tag -> game id, length in studs, which way the raw model points).
  Sources above `MAX_TRIS` (50k) are skipped as high-poly.
- Output `export/<Id>/`: `<Id>_GAME.fbx` (one mesh `Weapon_<Id>_Body`, muzzle +Y = Roblox forward, textures embedded),
  `<Id>_ColorMap/NormalMap/RoughnessMap/MetalnessMap.png` (1024; Kethar has no normal map and flat 64px rough/metal),
  `<Id>_game.json`.
- Renders: `renders/<tag>_tex_side.png`, `_tex_34.png`; contact sheet `renders/check_34.jpg`.

Status 2026-12-11: 21 built (Axiom Cataclysm + Singularity, 8 Human, 9 Kethar, Veydran beam sniper + energy blade).
8 Veydran sources are 0.8-1.7M-tri image-to-3D exports; the owner is re-exporting them low-poly.
