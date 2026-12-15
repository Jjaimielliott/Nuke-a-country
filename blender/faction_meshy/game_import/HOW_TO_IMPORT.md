# Importing the faction arsenals into Roblox Studio

37 weapons, one FBX each, grouped by faction: Axiom 10, Human 8, Kethar 9, Veydran 10.
Textures are embedded in each FBX. Only Studio can upload meshes, so this step is manual.

1. Open the place in Studio. In Explorer, make a Folder under **ReplicatedStorage › Models**
   for each faction (e.g. `Axiom`, `Human`, `Kethar`, `Veydran`) so things stay tidy.
2. Go to **Home › Import 3D**. In the file picker, open one faction folder here, press
   **Ctrl+A** to select every FBX in it, and click Open. The importer takes several files at once.
3. In the import window keep the defaults (textures on). Click **Import All**.
4. Drag the imported Models into that faction's folder.
5. Repeat for the other three faction folders.

Check a part, such as `Weapon_VeydranPlasmaRifle_Body`. It should have a **SurfaceAppearance**
child with the colour, normal, roughness and metal maps. If any came in flat or untextured, tell
Claude the weapon name. The separate PNGs are in `../export/<Id>/` (Axiom catalogue weapons:
`../../axiom_meshy/export/<Id>/`).

The 8 Axiom catalogue weapons (LaserPistol, ParticleRifle, ConvergenceSMG, RuptureShotgun,
CoherenceSniper, Annihilator, Disruptor, SolsticeBlade) have moving parts with names like
`Weapon_AxiomParticleRifle_Mag_Dark`. Keep every part; the reload animation moves them.

Save the models afterwards: right-click Models › Save to File… over `Models.rbxm`.

Nothing uses these meshes until each weapon has a `Config.Weapons` entry (stats and prices,
pending the owner's approval). Importing them early is harmless.
