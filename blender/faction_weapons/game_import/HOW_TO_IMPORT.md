# Importing the Terran arsenal into Roblox Studio

Only Studio can upload meshes, so this step is manual. It takes about 5 minutes.

1. Open the place in Studio with Rojo connected. The code side (`Config`, `WeaponRigs`,
   CombatController, GameServer, ClientUI) syncs automatically.
2. For each of the 7 files in this folder (`Terran*_GAME.fbx`):
   - Go to **Home › Import 3D** and pick the file.
   - In the import settings, keep **textures** on and leave the rest at the defaults.
   - Click **Import**. You get a Model holding MeshParts named `Weapon_Terran<Name>_...`.
     Some are moving parts, like `Weapon_TerranRaptor_Mag_Dark`. Keep every one of them,
     because the reload animation moves them.
   - Drag that Model into **ReplicatedStorage › Models** (anywhere under it is fine).
3. Check one MeshPart, such as `Weapon_TerranBreach_Body`. It should have a **SurfaceAppearance**
   child holding the textures. If the importer brought in only colour, or no textures at all,
   the gun still works but looks flatter. Tell Claude, and it can set up the SurfaceAppearance
   from the PNGs in `../export/<ID>/`.
4. Save the models: right-click Models › Save to File… over `Models.rbxm`.

Until the meshes are imported, each Terran gun borrows its ModelFrom gun's look (Ranger, Vespid,
Thornback, Breaker, Longwatch, Redline or Combat Knife), so nothing breaks.

## Testing

- Join the **Terran Directorate** faction. These weapons are Terran-only.
- Open Shop › WEAPONS and buy the TD Breach. It's free, like the Ranger. Then equip it.
- Arm, go to first person, fire a few shots and press **R**. The mag should drop out, a new one
  should slide in, and the charging handle should pull back.
- The others: TD Raptor (mag and knob), TD Longshot (bolt and mag), TD Hammer (shells and pump),
  TD Bastion (the hood opens and a rocket loads), TD Vanguard (the cylinder swings out).
- In third person you see the held gun with all its parts. The arm reload pose is the existing one,
  and the parts themselves only animate in first person for now.

If a moving part flies off in the wrong direction, the axis conversion is off. Tell Claude which
weapon and which way it went.
