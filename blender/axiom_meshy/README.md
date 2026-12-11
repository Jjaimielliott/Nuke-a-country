# Axiom Collective weapons from Meshy (staging)

The 8 catalogue Axiom weapons, prepared for Roblox from the owner's Meshy "Roblox 6k/8k" textured GLBs.
The originals stay in `NukeACountry/Axiom Collective weapons/`; `source/` holds copies (git-ignored).
Nothing here is imported into the game yet.

| Tag (`source/<tag>.glb`) | Game id | Length (studs) | Moving parts |
| --- | --- | --- | --- |
| A_22_Laser_Pistol | AxiomLaserPistol | 1.7 | PlateTop, PlateFront, PlateRear (floating), Cell (cut) |
| A_71_Particle_Rifle | AxiomParticleRifle | 4.0 | Core (cut) |
| A_91_Convergence_SMG | AxiomConvergenceSMG | 2.7 | Mag (cut) |
| A_63_Rupture_Shotgun | AxiomRuptureShotgun | 4.0 | Cell, Pump (cut) |
| A_150_Coherence_Sniper | AxiomCoherenceSniper | 5.8 | CellTop, CellLow (cut) |
| A_180_Annihilator | AxiomAnnihilator | 4.9 | FinsRear, FinsFront (floating) |
| A_54_Disruptor | AxiomDisruptor | 3.6 | Orb, RingRear, RingFront, Emitter (floating) |
| A_80_Solstice_Blade | AxiomSolsticeBlade | 3.4 | Blade (cut from the guard) |

The Cataclysm (A-38) and Singularity (A-97) exports are not in the catalogue and are not built.

## Scripts (Blender 5.x, run headless)

    blender -b --factory-startup --python analyze.py -- <tag>   # grid renders + piece list, for choosing cuts
    blender -b --factory-startup --python build.py -- <tag>     # the real build

- `axiom_common.py`: the weapon table (id, length, which way the Meshy model points) and loading. Model space is
  muzzle +X, up +Z, 1 unit = 1 stud, centred on the weapon's bounding box.
- `build.py`: `PARTS` says how each weapon is split. `islands` parts are pieces Meshy already made separate
  (floating plates, rings). `faces` parts are cut from the fused body along clean planes, and the openings on both
  sides are closed. Meshy's shading normals are kept.

## Output: `export/<Id>/`

- `<Id>_GAME.fbx`: same axes and settings as `blender/faction_weapons/run.py` (muzzle along +Y = Roblox forward).
  Meshes are `Weapon_<Id>_Body` (static) and `Weapon_<Id>_<Part>_Body` (moving). Textures are embedded.
- `<Id>_ColorMap/NormalMap/RoughnessMap/MetalnessMap.png`: 1024 maps for a SurfaceAppearance. Every part of a
  weapon shares the same set.
- `<Id>_game.json`: body centre, part list and each part's centre (pivot) in model space, for rigs later.

Review sheet: `renders/REVIEW_axiom_meshy.jpg`.

Known limits: cut parts come from a fused AI mesh, so the closed openings are rough. They only show while a
part moves. The SMG Mag cut is the roughest. No `Glow` parts: the glow is in the texture, so the game's neon
repaint doesn't apply.
