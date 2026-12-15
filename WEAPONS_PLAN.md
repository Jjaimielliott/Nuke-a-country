# Nuke a Country: weapons plan (all factions)

The single plan for every weapon: roster, balance rules, models, the Axiom Phase 3 plan, the
other factions, and the future Legendary / Mythic tier. Merged on 2026-12-12 from
`AXIOM_PHASE3_PLAN.md` (now section 4, word for word) and `PLAN.md` sections 5c/5d (now
section 7, word for word). `PLAN.md` keeps the project-wide rules and points here.

**In the game today:** only the 7 TD weapons. Decided 2026-12-12: every faction's guns are exclusive, the Human Union models replace 6 TD guns as the Terran arsenal, and each faction's pistol is its free default (section 5). Nothing below is implemented unless it says so.
The project rules in `PLAN.md` section 1 apply (no save/key changes, no top-level locals in
GameServer/ClientUI, never remove a weapon id, ask before changing prices or stats, no commit or
merge without approval).

## 1. Roster

Every faction model is built and was imported into Studio by the owner on 2026-12-12
(`blender/faction_meshy/game_import/ALL`, 37 FBX). A weapon appears in the game only once it has
a `Config.Weapons` entry.

| Faction | Weapon (game id) | Role (from the name; to confirm) | Model | Stats / price |
|---|---|---|---|---|
| Terran (TD, today) | TerranBreach, TerranRaptor, TerranVanguard, TerranHammer, TerranLongshot, TerranBastion | rifle, SMG, hand cannon, shotgun, sniper, rocket | in game | **live** today; to be **replaced** by the Human Union guns below (stats kept as the balance baseline) |
| Shared | TerranBreacher (TD Breacher) | melee | in game | live; stays as the free melee for every faction |
| Axiom | AxiomLaserPistol | hand cannon | built, rigged | planned (section 4) |
| Axiom | AxiomParticleRifle | auto rifle | built, rigged | planned |
| Axiom | AxiomConvergenceSMG | SMG | built, rigged | planned |
| Axiom | AxiomRuptureShotgun | shotgun | built, rigged | planned |
| Axiom | AxiomCoherenceSniper | sniper | built, rigged | planned |
| Axiom | AxiomDisruptor | pulse rifle | built, rigged | planned |
| Axiom | AxiomAnnihilator | rocket launcher | built, rigged | planned |
| Axiom | AxiomSolsticeBlade | melee | built, rigged | planned |
| Axiom | AxiomCataclysm (A-38) | heavy? | built, static | none; role not decided |
| Axiom | AxiomSingularity (A-97) | heavy? | built, static | none; role not decided |
| Terran | HU-6 Sidearm (HumanM6CSidearm) | pistol | built, static | drafted (section 5) |
| Terran | HU-7 SMG (HumanM7SMG) | SMG | built, static | drafted (section 5) |
| Terran | HU-MASC Battle Rifle (HumanMASCBattleRifle) | battle rifle | built, static | drafted (section 5) |
| Terran | HU-90 Shotgun (HumanM90Shotgun) | shotgun | built, static | drafted (section 5) |
| Terran | HU-99 Anti-Materiel Rifle (HumanSRS99Sniper) | sniper | built, static | drafted (section 5) |
| Terran | HU-39 Squad LMG (HumanM739LMG) | LMG | built, static | drafted (section 5) |
| Terran | HU-16 Grenade Launcher (HumanM16GrenadeLauncher) | grenade launcher | built, static | drafted (section 5) |
| Terran | HU-41 Rocket Launcher (HumanM41RocketLauncher) | rocket launcher | built, static | drafted (section 5) |
| Kethar | KetharRuptureSMG | SMG | built, static | drafted (section 5) |
| Kethar | KetharDominionRepeater | auto rifle | built, static | drafted (section 5) |
| Kethar | KetharHellforgedPlasma | plasma rifle | built, static | drafted (section 5) |
| Kethar | KetharRavagerShotgun | shotgun | built, static | drafted (section 5) |
| Kethar | KetharBloodspikeSniper | sniper | built, static | drafted (section 5) |
| Kethar | KetharScrapfireLMG | LMG | built, static | drafted (section 5) |
| Kethar | KetharScourgeLauncher | launcher | built, static | drafted (section 5) |
| Kethar | KetharCrimsonAnnihilator | heavy | built, static | drafted (section 5) |
| Kethar | KetharEnergyMace | melee | built, static | drafted (section 5) |
| Veydran | VeydranPlasmaPistol | pistol | built, static | drafted (section 5) |
| Veydran | VeydranPlasmaSMG | SMG | built, static | drafted (section 5) |
| Veydran | VeydranPlasmaRifle | auto rifle | built, static | drafted (section 5) |
| Veydran | VeydranCrystalRifle | rifle | built, static | drafted (section 5) |
| Veydran | VeydranTraceRifle | beam rifle | built, static | drafted (section 5) |
| Veydran | VeydranCrystalShotgun | shotgun | built, static | drafted (section 5) |
| Veydran | VeydranBeamSniper | sniper | built, static | drafted (section 5) |
| Veydran | VeydranPlasmaLauncher | launcher | built, static | drafted (section 5) |
| Veydran | VeydranGravityHammer | melee | built, static | drafted (section 5) |
| Veydran | VeydranEnergyBlade | melee | built, static | drafted (section 5) |

"Rigged" = has moving reload parts (`WeaponRigs`). "Static" = one mesh; hold, ADS, reload arm
motion and melee swing are procedural, so static models work as they are (owner confirmed).

## 2. Shared rules for every faction arsenal

The Axiom plan (section 4) was approved as a direction on 2026-12-11. The proposal is to reuse
its framework for Human, Kethar and Veydran so all four factions feel equal:

- **Faction-locked**, server-enforced through `Config.WeaponAllowed` (existing). Every faction's
  guns are exclusive (owner, 2026-12-12); only the TD Breacher melee is shared.
- **Free default:** each faction's pistol costs $0 and is equipped by default (upgrades priced as a
  $15K weapon).
- **Power curve:** Lv 0 is 10-25% above the Terran counterpart; Lv 9 (free max) sits between
  Terran Lv 9 and Lv 10; Lv 16 (premium max) is about 5% above Terran Lv 20, the game's
  existing ceiling.
- **Upgrades:** 16 levels, cash cost from the existing `Config.WeaponUpgradeCost`; levels 10-16
  need that weapon's Game Pass (or the faction bundle). Each level changes one or two stats.
- **Prices:** cash prices above the Terran counterpart, Robux unlocks R$ 149-499 per weapon,
  one bundle pass per faction (Axiom: R$ 1,799).
- **Saves:** levels go in the existing `data.Weapons`; pass ownership comes from Roblox, never
  the save. Never remove an id once it ships.
- Each faction gets **one signature mechanic** of its own (Axiom: Disruption). The others are
  still to be designed.

## 3. Models and import

- Source models (the owner's Meshy exports): `NukeACountry/faction weapons/`.
- Axiom catalogue weapons with moving parts: `blender/axiom_meshy/` (see its README).
- Every other faction model, static: `blender/faction_meshy/` (see its README). Each export is
  `export/<Id>/<Id>_GAME.fbx` plus 1024 PBR maps, 7.5k-15.3k tris. Contact sheets:
  `renders/check_34.jpg` and `renders/check_veydran_34.jpg`.
- Import folder: `blender/faction_meshy/game_import/` (by faction, and `ALL/` for one Ctrl+A
  import). Steps: `game_import/HOW_TO_IMPORT.md`.
- Imported into Studio by the owner on 2026-12-12. Still to do: check every part has its
  SurfaceAppearance, then save `Models.rbxm`.
- The Blender-built faction models (section 7) are superseded by the owner's Meshy models and
  kept only as staging. Don't remodel in Blender.

## R. Regenerating shields and faction damage types (approved and implemented 2026-12-12)

**Status: approved 2026-12-12 and implemented on branch `faction-combat` (from `axiom-arsenal`), not
committed, not tested in Studio yet.** Owner's answers to R.13: shields in raids and PvP (NPC damage
compensated); **Halo-style headshots** (the x2 applies only when the shield was already down); every
other R value approved as proposed; implement straight away.

What is implemented:
- `Config.PersonalShield`, `Config.DamageTypes`, `Config.FactionDamageType`,
  `Config.ResolvePlayerHit` (the only place the multipliers are read), `Config.BloomDecay/BloomCap`.
- `GameServer`: `L.damagePlayer` for every player-damage path (raid player fire, NPC defender
  fire, PvP direct hits, PvP splash), the regeneration loop with the interrupt rule, `L.bloomSpread`
  (server-side recoil bloom), hit-marker kinds.
- `CombatController`: SHIELD / ARMOUR / HEALTH bars, the break flash and "SHIELD DOWN", the regen
  pulse, cyan hit markers; the armour shop text now says "armour".
- The 35 faction weapons in `Config.Weapons` (generated by `tools/gen_weapon_config.py` from R.5),
  exclusive to their faction, free faction pistols (`Config.FactionDefaultWeapon`, `UpgradeBase`),
  the 6 TD guns retired from the shop (still defined, usable only before a faction is picked). The
  TD Breacher was removed altogether (owner, 2026-12-12); Terran has no melee for now.

- The 16-level upgrades (R.14, `WeaponLevels.lua`): every stat per level through `Config.WeaponStats`
  on server and client, the shop shows "Lv x/16" and the next upgrade, the premium gate at Lv 9.

Still to do: the game pass ids for premium levels, Disruption (Axiom Disruptor), sounds, and
checking PvPHook in Studio (below).

What the owner asked for (2026-12-12):
- Four genuinely different combat identities, not the same DPS edge everywhere.
- A separate Halo-style regenerating shield layer on every player, in front of health and armour.
- Every incoming hit interrupts regeneration and resets its delay.
- Provisional damage multipliers used as simulation targets only, not hard-coded:

| Faction | vs shield | vs health |
|---|---:|---:|
| Terran | 0.90 | 1.10 |
| Kethar | 0.75 | 1.25 |
| Veydran | 1.30 | 0.85 |
| Axiom | 1.05 | 1.05 |

### R.1 What the code does today (checked, nothing changed)

| Thing | Today | Where |
|---|---|---|
| Player health | Humanoid health = 100 + armour (`Config.ArmorHealth`). Armour is simply extra health, scaled +10% per armour level | Config.lua ~605-630, `L.applyArmor` GameServer ~5663 |
| The blue "SHIELD" bar | **Is armour**: any health above 100, drawn as a blue bar labelled "SHIELD" | CombatController ~200-226 |
| Other uses of "shield" | Country protection (`ShieldUntil`, "SHIELDED" in the target list), the armour shop's "+N shield in raids" text, and the **Energy Shield armour tier** | GameServer ~625, ClientUI ~770, Config `Armors.EnergyShield` |
| Where players take damage | Raids: player gunfire (`TakeDamage`, ~4215) and NPC defenders shooting raiders (~3741). PvP: the `ServerStorage.PvPHook` script ("Hit" and "Splash", ~4157 / ~4190), which lives in the place file, **not in the repo** | GameServer.server.lua |
| Headshots | x2 for every gun, applied before damage | ~4194, ~4215 |
| Spread | Server-side: each axis off by up to +-Spread (uniform) | ~4270 |
| Recoil | **Cosmetic only**: it kicks the gun model and widens the crosshair, but never moves the aim | CombatController ~591, ~1377 |
| Faction damage bonus | Veydran +10% inside `Config.WeaponDamage` (ConventionalManufacturing) | Config.lua ~428 |

### R.2 Proposed shield system (technical)

**Name.** The word "shield" already means armour on screen, country protection and an armour
tier. The new pool is called **Personal Shield** in code (`Config.PersonalShield`,
`L.pshield`, character attributes `PShield` / `PShieldMax`) and **SHIELD** on screen. The existing
blue armour bar is relabelled **ARMOUR** and the shop text becomes "+N armour". The Energy Shield
armour tier keeps its name and stats; it is armour, and it gets nothing from the new pool.

**Proposed values (all configurable in one table):**

```lua
Config.PersonalShield = {
	Enabled = true,
	Ratio = 0.60,          -- capacity = 60% of the player's max health (100 + armour)
	Min = 60,              -- never below 60
	Delay = 5.0,           -- seconds with no incoming hit before regeneration starts
	BrokenDelay = 6.0,     -- the delay when the shield was fully broken
	RegenPerSecond = 0.40, -- share of capacity regained per second (full in 2.5 s)
	Modes = { Raid = true, PvP = true },
}
```

| Player | Max health (100 + armour) | Shield | Total |
|---|---:|---:|---:|
| No armour | 100 | 60 | 160 |
| Iron Lv 10 | 280 | 168 | 448 |
| Diamond Lv 0 | 320 | 192 | 512 |
| Mjolnir Lv 20 | 2,350 | 1,410 | 3,760 |
| Energy Shield armour Lv 20 | 3,400 | 2,040 | 5,440 |

Why a ratio and not a flat value: with a flat shield (say 100), a high-armour player's shield
would be a tiny slice of their total (4% at Mjolnir Lv 20). Kethar would then win every late-game
fight and Veydran's shield role would vanish. At 60%, the shield is always 37.5% of a player's
total, so the faction matchups in R.7 hold at every armour tier. At that share the four damage
types come out almost even against a fresh target, which is the intended starting point.
Everyone's total grows by 60%, so times to kill in PvP get longer by the same factor.

**Regeneration (the owner's rule):**
1. Every incoming hit sets `lastHit = now` and stops any regeneration in progress. This includes
   a hit the shield fully absorbs, a hit on health after the shield is gone, splash, melee and NPC
   fire.
2. Regeneration starts only after `Delay` seconds with no hit (`BrokenDelay` if the shield reached
   0).
3. While regenerating, the shield gains `RegenPerSecond x capacity` per second until full.
4. A hit during regeneration stops it at the current value and restarts the delay.
5. The delay (5 s) is longer than every reload (the longest is 4.0 s), so reloading never refills
   a shield mid-fight.
6. Respawn: full shield. Changing armour: capacity is recalculated and the shield keeps its
   current percentage, like health does today.
7. Health itself does not regenerate through this system. Health behaves exactly as today.

**Damage pipeline: one function, `L.damagePlayer(target, attacker, raw, info)`, used by every
player-damage path.** `info` = damage type, headshot, sniper, splash, source.
1. `raw` = `Config.WeaponDamage(id, level, attackerData)` (unchanged; it already includes the
   Veydran +10% bonus), x0.6 for splash on players (unchanged). Headshots: Halo style (owner,
   2026-12-12): x2 only if the shield was already down before the hit, applied to the health damage.
2. `lastHit = now` (always, even if nothing gets through).
3. Shield: `shieldDamage = raw x typeShield`. If it fits, the shield absorbs it and the hit ends.
   Otherwise the shield goes to 0 (a "break" event) and the raw damage it couldn't absorb carries
   on: `rawLeft = raw - shield / typeShield`.
4. Health: `healthDamage = rawLeft x typeHealth`.
5. Sniper body shots: `healthDamage` is capped at 90% of max health (the approved Coherence
   Limit, applied last, after the shield). So a body shot never kills from full health.
6. Disruption and its one-shot guard (Axiom plan) wrap around this same function.
7. Apply `healthDamage` to the Humanoid (raids), or hand it to PvPHook (PvP).
8. Pellets are separate hits, one after another, so a shield breaking mid-blast carries the rest
   of that blast into health correctly.

**Multipliers live in exactly one place.** `Config.DamageTypes` holds them, and only
`L.damagePlayer` reads them. Each weapon gets `DamageType` (default: its faction's type). Veydran's
stored values are the targets divided by 1.10, because its existing +10% faction bonus already
sits in `WeaponDamage`. That way the total is exactly the target, and nothing is applied twice. A
test asserts the totals.

**Who the multipliers apply to:** players only (shield and health). NPC soldiers, turrets,
buildings and airships keep taking raw damage, so PvE stays equal between factions. NPC fire
against players uses the Neutral type (1.0 / 1.0).

**Recoil becomes real (proposed):** server-side "bloom". Each shot adds the weapon's `Bloom` to a
per-player heat value. Heat decays at 1.0 per second, up to 1.5, and the real spread is
`Spread x (1 + heat)`. It is authoritative on the server, so it can't be exploited. The crosshair
shows the same value. This is what lets "high recoil" (Kethar) and "controllable" (Axiom, Terran)
actually change results.

**Player UI (CombatController bars):**
- Three bars: **SHIELD** (new, white-cyan, on top), **ARMOUR** (the existing blue bar, relabelled
  and recoloured steel), **HEALTH** (green, unchanged).
- Shield break: the bar flashes and shakes, a cyan crack flashes at the screen edges, and a short
  "SHIELD DOWN" appears.
- Regeneration: the bar pulses, then fills smoothly; a faint cyan shimmer plays on the character
  so other players see it.
- Attacker feedback: the hit marker is cyan on shield, white on health, a distinct "break" marker
  when you pop a shield, and red on a kill.
- Break and recharge sounds need asset ids from you.

**Files that would change (after approval):**

| File | Change |
|---|---|
| `src/shared/Config.lua` | `Config.PersonalShield`, `Config.DamageTypes`, `Config.FactionDamageType`, per-weapon `DamageType` / `Bloom`, `Config.FactionHandling` |
| `src/server/GameServer.server.lua` (no new top-level locals) | `L.pshield` state, `L.damagePlayer`, a 10 Hz regeneration loop, the three damage call sites routed through it, bloom in the fire code, shield capacity in `L.applyArmor` |
| `ServerStorage.PvPHook` (place file, not in the repo) | Has to cooperate. GameServer applies the shield and hands the hook only health damage; splash needs the hook to report who is in the blast. **I need to read this script in Studio before PvP can be wired.** |
| `src/client/CombatController.client.lua` | Shield bar, ARMOUR relabel, break/regen effects, hit markers, bloom crosshair |
| `src/client/ClientUI.client.lua` | "+N shield in raids" becomes "+N armour" |
| `tools/ShieldTests.lua` (new) | Server command-bar tests of `L.damagePlayer` |

**No save change.** The shield is session state (full on spawn), never saved. No DataStore or key
change. Armour, its tiers, prices and levels are untouched.

### R.3 Balance model (how R.4-R.9 were made)

`tools/combat_sim.py` simulates every shot:
- **Hit chance** comes from the server's real spread code, against a 2 x 5 stud body.
- **Bloom** is included, along with magazine and reload.
- **Damage** goes shield first, then health, through the type multipliers.
- **The sniper limit and splash rule** are applied as approved.

Each weapon's damage is then solved so that its practical damage rate against a fresh target
(full shield + health), averaged over close 30% / mid 45% / long 25%, is 1.15x its TD counterpart.
That is the same power level as before, so the identities show up as **where** each faction wins,
not how much stronger it is overall.

Faction handling (proposed; multiplies each role's normal values):

| Faction | Spread | Bloom per shot | Magazine | Reload | Fire interval | Damage type |
|---|---:|---:|---:|---:|---:|---|
| Terran | x0.75 (best) | 0.04 (least) | x1.30 | x0.90 | x0.90 (more, lighter shots) | Ballistic 0.90 / 1.10 |
| Axiom | x0.85 | 0.06 | **x0.75** | x0.95 | x1.00 | Hard-light 1.05 / 1.05 |
| Veydran | x0.90 | 0.12 | x1.00 | x1.00 | x0.85 (fast cycling) | Plasma 1.30 / 0.85, Crystal 1.15 / 0.95 |
| Kethar | **x1.35 (worst)** | **0.18 (most)** | x0.90 | x1.10 | x1.25 (heavy hits) | Scrap 0.75 / 1.25 |

Kethar's precision weapons also get wider spreads of their own (Hellforged Plasma 0.009,
Bloodspike Sniper 0.0035, Scrapfire LMG 0.022), so their accuracy cost shows at range too.
Veydran's crystal weapons keep their own type: less anti-shield than plasma, but better on health.

Generated by `tools/combat_sim.py` (rerun it after any change).

### R.4 Damage types (approved 2026-12-12; in `Config.DamageTypes`)

| Damage type | Used by | vs shield (total) | vs health (total) | Stored multiplier (shield / health) |
|---|---|---:|---:|---|
| Ballistic | Terran (Human Union guns) | x0.90 | x1.10 | same |
| Scrap | Kethar | x0.75 | x1.25 | same |
| Plasma | Veydran plasma weapons | x1.30 | x0.85 | x1.182 / x0.773 (the +10% Veydran bonus supplies the rest) |
| Crystal | Veydran Crystal Rifle, Crystal Shotgun (proposed) | x1.15 | x0.95 | x1.045 / x0.864 (the +10% Veydran bonus supplies the rest) |
| HardLight | Axiom | x1.05 | x1.05 | same |
| Neutral | TD Breacher, NPC defenders, the TD baseline | x1.00 | x1.00 | same |

### R.5 Weapon statistics (level 0, now in `Config.Weapons`)

Damage is the effective number after faction bonuses; the Config value for Veydran is this / 1.10. Accuracy: 100 = pin-point, each 0.01 of spread costs 8 points.

| Faction | Weapon | Type | Damage | Pellets / burst | Fire interval | Magazine | Reload | Spread (accuracy) | Bloom per shot | Splash | Note |
|---|---|---|---:|---|---:|---:|---:|---|---:|---:|---|
| Axiom | A-22 Laser Pistol | HardLight | 29.8 | - | 0.300s | 9 | 1.42s | 0.0043 (97) | 0.06 | - |  |
| Axiom | A-71 Particle Rifle | HardLight | 17.4 | - | 0.120s | 24 | 1.61s | 0.0102 (92) | 0.06 | - |  |
| Axiom | A-91 Convergence SMG | HardLight | 9.7 | - | 0.065s | 33 | 1.42s | 0.0255 (80) | 0.06 | - |  |
| Axiom | A-63 Rupture Shotgun | HardLight | 12.8 | x9 pellets | 0.850s | 4 | 2.18s | 0.0510 (59) | 0.00 | - |  |
| Axiom | A-150 Coherence Sniper | HardLight | 126.3 | - | 1.400s | 3 | 2.28s | 0.0000 (100) | 0.00 | - |  |
| Axiom | A-54 Disruptor | HardLight | 70.1 | - | 0.550s | 9 | 2.28s | 0.0068 (95) | 0.06 | 6 |  |
| Axiom | A-180 Annihilator RPG | HardLight | 186.2 | - | 2.400s | 2 | 2.85s | 0.0000 (100) | 0.00 | 26 |  |
| Axiom | A-80 Solstice Blade | HardLight | 74.5 | melee | 0.85s | - | - | reach 12 | - | - | |
| Terran | HU-6 Sidearm | Ballistic | 23.8 | - | 0.270s | 16 | 1.35s | 0.0037 (97) | 0.04 | - |  |
| Terran | HU-7 SMG | Ballistic | 7.4 | - | 0.059s | 57 | 1.35s | 0.0225 (82) | 0.04 | - |  |
| Terran | HU-MASC Battle Rifle | Ballistic | 12.5 | burst 3 | 0.324s | 16 | 1.62s | 0.0053 (96) | 0.04 | - |  |
| Terran | HU-90 Shotgun | Ballistic | 9.1 | x10 pellets | 0.765s | 8 | 2.07s | 0.0450 (64) | 0.00 | - | +5% over budget to keep the point-blank kill |
| Terran | HU-99 Anti-Materiel Rifle | Ballistic | 102.3 | - | 1.260s | 5 | 2.16s | 0.0000 (100) | 0.00 | - |  |
| Terran | HU-39 Squad LMG | Ballistic | 11.9 | - | 0.081s | 117 | 3.24s | 0.0210 (83) | 0.04 | - |  |
| Terran | HU-16 Grenade Launcher | Ballistic | 53.8 | - | 0.720s | 5 | 2.34s | 0.0000 (100) | 0.00 | 14 |  |
| Terran | HU-41 Rocket Launcher | Ballistic | 154.0 | - | 2.160s | 3 | 2.70s | 0.0000 (100) | 0.00 | 26 |  |
| Kethar | Rupture SMG | Scrap | 17.8 | - | 0.081s | 40 | 1.65s | 0.0405 (68) | 0.18 | - |  |
| Kethar | Dominion Repeater | Scrap | 25.7 | - | 0.150s | 29 | 1.87s | 0.0162 (87) | 0.18 | - |  |
| Kethar | Hellforged Plasma | Scrap | 52.5 | - | 0.500s | 7 | 1.65s | 0.0121 (90) | 0.18 | - |  |
| Kethar | Ravager Shotgun | Scrap | 20.3 | x7 pellets | 1.062s | 5 | 2.53s | 0.0810 (35) | 0.00 | - |  |
| Kethar | Bloodspike Sniper | Scrap | 166.0 | - | 1.750s | 4 | 2.64s | 0.0047 (96) | 0.00 | - |  |
| Kethar | Scrapfire LMG | Scrap | 32.2 | - | 0.112s | 81 | 3.96s | 0.0297 (76) | 0.18 | - |  |
| Kethar | Scourge Launcher | Scrap | 72.3 | - | 1.000s | 5 | 2.86s | 0.0000 (100) | 0.00 | 12 |  |
| Kethar | Crimson Annihilator | Scrap | 237.7 | - | 3.000s | 2 | 3.30s | 0.0000 (100) | 0.00 | 22 |  |
| Kethar | Energy Mace | Scrap | 69.0 | melee | 0.75s | - | - | reach 11 | - | - | |
| Veydran | Plasma Pistol | Plasma | 26.6 | - | 0.255s | 12 | 1.50s | 0.0045 (96) | 0.12 | - |  |
| Veydran | Plasma SMG | Plasma | 10.5 | - | 0.055s | 44 | 1.50s | 0.0270 (78) | 0.12 | - |  |
| Veydran | Plasma Rifle | Plasma | 16.3 | - | 0.102s | 32 | 1.70s | 0.0108 (91) | 0.12 | - |  |
| Veydran | Crystal Rifle | Crystal | 14.1 | burst 3 | 0.306s | 12 | 1.80s | 0.0063 (95) | 0.12 | - |  |
| Veydran | Trace Rifle | Plasma | 5.4 | - | 0.034s | 90 | 2.20s | 0.0027 (98) | 0.12 | - |  |
| Veydran | Crystal Shotgun | Crystal | 13.2 | x8 pellets | 0.722s | 6 | 2.30s | 0.0450 (64) | 0.00 | - | +12% over budget to keep the point-blank kill |
| Veydran | Beam Sniper | Plasma | 112.5 | - | 1.190s | 4 | 2.40s | 0.0000 (100) | 0.00 | - |  |
| Veydran | Plasma Launcher | Plasma | 62.6 | - | 0.680s | 4 | 2.60s | 0.0000 (100) | 0.00 | 16 |  |
| Veydran | Gravity Hammer | Plasma | 98.9 | melee | 1.05s | - | - | reach 13 | - | - | |
| Veydran | Energy Blade | Plasma | 56.5 | melee | 0.60s | - | - | reach 11 | - | - | |

### R.6 Time to kill an unarmoured player, by range (seconds; lower is better)

Fresh = full shield (60) + health (100). Exposed = shield already broken (100 health). Shield = time to break a full shield. Each cell: Fresh / Exposed / Shield. `-` = out of reach or more than 40 s.

| Faction | Weapon | Ref range | 10 studs | 40 studs | 100 studs | 200 studs |
|---|---|---:|---|---|---|---|
| Axiom | A-22 Laser Pistol | 40 | 1.50 / 0.90 / 0.30 | 1.50 / 0.90 / 0.30 | 1.50 / 0.90 / 0.30 | 1.50 / 0.90 / 0.30 |
| Axiom | A-71 Particle Rifle | 50 | 0.96 / 0.60 / 0.36 | 0.96 / 0.60 / 0.36 | 0.96 / 0.60 / 0.36 | 2.04 / 1.32 / 0.72 |
| Axiom | A-91 Convergence SMG | 20 | 0.97 / 0.58 / 0.33 | 1.04 / 0.65 / 0.39 | 4.02 / 1.62 / 0.97 | 16.27 / 10.89 / 5.39 |
| Axiom | A-63 Rupture Shotgun | 8 | 0.85 / 0.00 / 0.00 | 1.70 / 0.85 / 0.85 | 17.59 / 11.16 / 6.43 | - / - / 27.90 |
| Axiom | A-150 Coherence Sniper | 150 | 1.40 / 1.40 / 0.00 | 1.40 / 1.40 / 0.00 | 1.40 / 1.40 / 0.00 | 1.40 / 1.40 / 0.00 |
| Axiom | A-54 Disruptor | 40 | 1.10 / 0.55 / 0.00 | 1.10 / 0.55 / 0.00 | 1.10 / 0.55 / 0.00 | 1.10 / 0.55 / 0.55 |
| Axiom | A-180 Annihilator RPG | 40 | 0.00 / 0.00 / 0.00 | 0.00 / 0.00 / 0.00 | 0.00 / 0.00 / 0.00 | 0.00 / 0.00 / 0.00 |
| Axiom | A-80 Solstice Blade | 0 | 1.70 / 0.85 / 0.00 | - / - / - | - / - / - | - / - / - |
| Terran | HU-6 Sidearm | 40 | 1.62 / 0.81 / 0.54 | 1.62 / 0.81 / 0.54 | 1.62 / 0.81 / 0.54 | 1.62 / 0.81 / 0.54 |
| Terran | HU-7 SMG | 20 | 1.23 / 0.70 / 0.53 | 1.23 / 0.70 / 0.53 | 2.75 / 1.58 / 1.17 | 14.11 / 7.14 / 5.56 |
| Terran | HU-MASC Battle Rifle | 60 | 1.30 / 0.72 / 0.46 | 1.30 / 0.72 / 0.46 | 1.30 / 0.72 / 0.46 | 1.37 / 0.72 / 0.46 |
| Terran | HU-90 Shotgun | 8 | 0.77 / 0.00 / 0.00 | 2.29 / 0.77 / 0.77 | 12.78 / 8.19 / 3.83 | - / 32.76 / 21.74 |
| Terran | HU-99 Anti-Materiel Rifle | 150 | 1.26 / 1.26 / 0.00 | 1.26 / 1.26 / 0.00 | 1.26 / 1.26 / 0.00 | 1.26 / 1.26 / 0.00 |
| Terran | HU-39 Squad LMG | 40 | 1.05 / 0.57 / 0.41 | 1.05 / 0.57 / 0.41 | 2.19 / 1.30 / 0.89 | 7.53 / 4.29 / 3.16 |
| Terran | HU-16 Grenade Launcher | 40 | 1.44 / 0.72 / 0.72 | 1.44 / 0.72 / 0.72 | 1.44 / 0.72 / 0.72 | 1.44 / 0.72 / 0.72 |
| Terran | HU-41 Rocket Launcher | 40 | 2.16 / 0.00 / 0.00 | 2.16 / 0.00 / 0.00 | 2.16 / 0.00 / 0.00 | 2.16 / 0.00 / 0.00 |
| Kethar | Rupture SMG | 20 | 0.65 / 0.33 / 0.33 | 3.01 / 0.81 / 0.81 | 25.23 / 11.67 / 11.67 | - / - / - |
| Kethar | Dominion Repeater | 50 | 0.90 / 0.45 / 0.45 | 0.90 / 0.45 / 0.45 | 1.65 / 0.75 / 0.75 | 8.32 / 3.00 / 3.00 |
| Kethar | Hellforged Plasma | 40 | 1.50 / 0.50 / 0.50 | 1.50 / 0.50 / 0.50 | 1.50 / 0.50 / 0.50 | 5.15 / 1.50 / 1.50 |
| Kethar | Ravager Shotgun | 8 | 1.06 / 0.00 / 0.00 | 4.25 / 2.12 / 2.12 | - / 19.93 / 19.93 | - / - / - |
| Kethar | Bloodspike Sniper | 150 | 1.75 / 1.75 / 0.00 | 1.75 / 1.75 / 0.00 | 1.75 / 1.75 / 0.00 | 1.75 / 1.75 / 0.00 |
| Kethar | Scrapfire LMG | 40 | 0.45 / 0.22 / 0.22 | 0.79 / 0.34 / 0.34 | 7.65 / 2.14 / 2.14 | - / 19.37 / 19.37 |
| Kethar | Scourge Launcher | 40 | 2.00 / 1.00 / 1.00 | 2.00 / 1.00 / 1.00 | 2.00 / 1.00 / 1.00 | 2.00 / 1.00 / 1.00 |
| Kethar | Crimson Annihilator | 40 | 0.00 / 0.00 / 0.00 | 0.00 / 0.00 / 0.00 | 0.00 / 0.00 / 0.00 | 0.00 / 0.00 / 0.00 |
| Kethar | Energy Mace | 0 | 1.50 / 0.75 / 0.75 | - / - / - | - / - / - | - / - / - |
| Veydran | Plasma Pistol | 40 | 1.53 / 1.02 / 0.26 | 1.53 / 1.02 / 0.26 | 1.53 / 1.02 / 0.26 | 1.53 / 1.02 / 0.26 |
| Veydran | Plasma SMG | 20 | 0.83 / 0.61 / 0.22 | 1.60 / 0.94 / 0.28 | 12.23 / 8.36 / 2.27 | - / 37.42 / 13.73 |
| Veydran | Plasma Rifle | 50 | 1.02 / 0.71 / 0.20 | 1.02 / 0.71 / 0.20 | 1.12 / 0.82 / 0.31 | 2.96 / 1.84 / 0.61 |
| Veydran | Crystal Rifle | 60 | 1.06 / 0.68 / 0.31 | 1.06 / 0.68 / 0.31 | 1.06 / 0.68 / 0.31 | 1.60 / 0.99 / 0.38 |
| Veydran | Trace Rifle | 60 | 1.02 / 0.71 / 0.27 | 1.02 / 0.71 / 0.27 | 1.02 / 0.71 / 0.27 | 1.19 / 0.82 / 0.27 |
| Veydran | Crystal Shotgun | 8 | 0.72 / 0.00 / 0.00 | 1.44 / 0.72 / 0.00 | 13.27 / 8.08 / 2.89 | - / 34.62 / 16.16 |
| Veydran | Beam Sniper | 150 | 1.19 / 1.19 / 0.00 | 1.19 / 1.19 / 0.00 | 1.19 / 1.19 / 0.00 | 1.19 / 1.19 / 0.00 |
| Veydran | Plasma Launcher | 40 | 1.36 / 0.68 / 0.00 | 1.36 / 0.68 / 0.00 | 1.36 / 0.68 / 0.00 | 1.36 / 0.68 / 0.00 |
| Veydran | Gravity Hammer | 0 | 1.05 / 1.05 / 0.00 | - / - / - | - / - / - | - / - / - |
| Veydran | Energy Blade | 0 | 1.20 / 1.20 / 0.00 | - / - / - | - / - / - | - / - / - |

### R.7 Faction matchup summary (practical damage rate, 100 = the average of the four factions)

Practical rate = expected damage per second after hit chance, recoil bloom, magazine and reload, through the damage-type multipliers. Every weapon is tuned to the same power on a fresh target averaged over range (close 30%, mid 45%, long 25%), at 1.15x its TD counterpart; the columns show where each identity wins and loses. The A-54 Disruptor has no counterpart in other factions and is not in these groups.

Average over each faction's weapons in the group. Higher is better. Close = 10 studs (shotguns 5), Mid = the role's reference range, Long = 2.5x the reference (shotguns 15, melee excluded). Bold = best in that column.

**Pistols**

| Faction | Fresh target, close | Fresh target, mid | Fresh target, long | Exposed health, close | Exposed health, mid | Exposed health, long | Shield break, mid |
|---|---:|---:|---:|---:|---:|---:|---:|
| Terran | 99 | 99 | 103 | 102 | 102 | **107** | 88 |
| Kethar | **103** | **103** | 89 | **123** | **123** | 107 | 78 |
| Veydran | 99 | 99 | **104** | 82 | 82 | 87 | **133** |
| Axiom | 99 | 99 | 104 | 94 | 94 | 99 | 100 |

**Rifles (auto, burst, beam)**

| Faction | Fresh target, close | Fresh target, mid | Fresh target, long | Exposed health, close | Exposed health, mid | Exposed health, long | Shield break, mid |
|---|---:|---:|---:|---:|---:|---:|---:|
| Terran | 89 | 93 | **128** | 90 | 95 | **135** | 84 |
| Kethar | **119** | **107** | 55 | **139** | **127** | 66 | 83 |
| Veydran | 95 | 99 | 108 | 79 | 83 | 93 | **129** |
| Axiom | 97 | 101 | 110 | 91 | 95 | 106 | 104 |

**LMGs**

| Faction | Fresh target, close | Fresh target, mid | Fresh target, long | Exposed health, close | Exposed health, mid | Exposed health, long | Shield break, mid |
|---|---:|---:|---:|---:|---:|---:|---:|
| Terran | 72 | **120** | **159** | 65 | **113** | **154** | **128** |
| Kethar | **128** | 80 | 41 | **135** | 87 | 46 | 72 |

**SMGs**

| Faction | Fresh target, close | Fresh target, mid | Fresh target, long | Exposed health, close | Exposed health, mid | Exposed health, long | Shield break, mid |
|---|---:|---:|---:|---:|---:|---:|---:|
| Terran | 82 | 98 | **149** | 83 | 102 | **156** | 87 |
| Kethar | **130** | 94 | 43 | **153** | **113** | 51 | 71 |
| Veydran | 103 | **106** | 72 | 84 | 88 | 61 | **141** |
| Axiom | 85 | 102 | 136 | 79 | 97 | 131 | 101 |

**Shotguns**

| Faction | Fresh target, close | Fresh target, mid | Fresh target, long | Exposed health, close | Exposed health, mid | Exposed health, long | Shield break, mid |
|---|---:|---:|---:|---:|---:|---:|---:|
| Terran | 99 | 99 | 104 | 101 | 101 | **106** | 93 |
| Kethar | 99 | 99 | 86 | **117** | **117** | 101 | 79 |
| Veydran | **106** | **106** | **111** | 93 | 93 | 98 | **128** |
| Axiom | 95 | 95 | 100 | 89 | 89 | 94 | 101 |

**Snipers**

| Faction | Fresh target, close | Fresh target, mid | Fresh target, long | Exposed health, close | Exposed health, mid | Exposed health, long | Shield break, mid |
|---|---:|---:|---:|---:|---:|---:|---:|
| Terran | 97 | 97 | 110 | 99 | 99 | **116** | 87 |
| Kethar | **109** | **109** | 70 | **129** | **129** | 85 | 83 |
| Veydran | 97 | 97 | 110 | 80 | 80 | 93 | **131** |
| Axiom | 97 | 97 | **110** | 92 | 92 | 107 | 99 |

**Grenade / drum launchers**

| Faction | Fresh target, close | Fresh target, mid | Fresh target, long | Exposed health, close | Exposed health, mid | Exposed health, long | Shield break, mid |
|---|---:|---:|---:|---:|---:|---:|---:|
| Terran | 100 | 100 | 100 | 101 | 101 | 101 | 90 |
| Kethar | **100** | **100** | **100** | **117** | **117** | **117** | 76 |
| Veydran | 100 | 100 | 100 | 81 | 81 | 81 | **135** |

**Rocket launchers**

| Faction | Fresh target, close | Fresh target, mid | Fresh target, long | Exposed health, close | Exposed health, mid | Exposed health, long | Shield break, mid |
|---|---:|---:|---:|---:|---:|---:|---:|
| Terran | 100 | 100 | 100 | 97 | 97 | 97 | 101 |
| Kethar | **100** | **100** | **100** | **113** | **113** | **113** | 85 |
| Axiom | 100 | 100 | 100 | 90 | 90 | 90 | **114** |

**Melee**

| Faction | Fresh target, close | Fresh target, mid | Fresh target, long | Exposed health, close | Exposed health, mid | Exposed health, long | Shield break, mid |
|---|---:|---:|---:|---:|---:|---:|---:|
| Kethar | 100 | 100 | - | **120** | **120** | - | 73 |
| Veydran | 100 | 100 | - | 84 | 84 | - | **130** |
| Axiom | **100** | **100** | - | 96 | 96 | - | 97 |

### R.8 Who wins where

A column counts as won only with a lead of 3 points or more over the next faction; the rest are ties.

| Faction | Columns won (of 61) | Average across every cell | Lowest cell |
|---|---:|---:|---:|
| Terran | 11 | 103 | 65 |
| Kethar | 27 | 99 | 41 |
| Veydran | 11 | 98 | 61 |
| Axiom | 1 | 99 | 79 |

### R.9 Damage pipeline examples and checks (level 0, unarmoured target: 60 shield + 100 health)

| Case | Weapon | Raw damage | Shield taken | Health taken | Result |
|---|---|---:|---:|---:|---|
| Direct hit (one round) | HU-MASC Battle Rifle | 12.5 | 11.2 | 0.0 | alive: 49 shield, 100 health |
| Direct hit, Veydran (bonus inside the total) | Plasma Rifle | 16.3 | 21.2 | 0.0 | alive: 39 shield, 100 health (Config damage 14.8 x 1.10 bonus) |
| Pellets: point blank, all hit, fresh | Ravager Shotgun | 142.1 | 60.0 | 77.6 | alive: 0 shield, 22 health |
| Pellets: point blank, all hit, shield already down | Ravager Shotgun | 142.1 | 0.0 | 177.6 | dead |
| Pellets: point blank, shield down | HU-90 Shotgun | 91.0 | 0.0 | 100.1 | dead |
| Pellets: point blank, shield down | Crystal Shotgun | 105.6 | 0.0 | 100.3 | dead |
| Pellets: point blank, shield down | A-63 Rupture Shotgun | 115.2 | 0.0 | 121.0 | dead |
| Splash (60% to players, near miss) | A-180 Annihilator RPG | 111.7 | 60.0 | 57.3 | alive: 0 shield, 43 health |
| Rocket direct hit | A-180 Annihilator RPG | 186.2 | 60.0 | 135.5 | dead |
| Sniper body shot, fresh | HU-99 Anti-Materiel Rifle | 102.3 | 60.0 | 39.2 | alive: 0 shield, 61 health |
| Sniper body shot, shield down | HU-99 Anti-Materiel Rifle | 102.3 | 0.0 | 90.0 | alive: 0 shield, 10 health (Coherence Limit: max 90% of max health) |
| Sniper body shot, fresh | Bloodspike Sniper | 166.0 | 60.0 | 90.0 | alive: 0 shield, 10 health |
| Sniper body shot, shield down | Bloodspike Sniper | 166.0 | 0.0 | 90.0 | alive: 0 shield, 10 health (Coherence Limit: max 90% of max health) |
| Sniper body shot, fresh | Beam Sniper | 112.5 | 60.0 | 56.4 | alive: 0 shield, 44 health |
| Sniper body shot, shield down | Beam Sniper | 112.5 | 0.0 | 90.0 | alive: 0 shield, 10 health (Coherence Limit: max 90% of max health) |
| Sniper body shot, fresh | A-150 Coherence Sniper | 126.3 | 60.0 | 72.6 | alive: 0 shield, 27 health |
| Sniper body shot, shield down | A-150 Coherence Sniper | 126.3 | 0.0 | 90.0 | alive: 0 shield, 10 health (Coherence Limit: max 90% of max health) |
| Sniper headshot, fresh (no x2 while shielded) | HU-99 Anti-Materiel Rifle | 102.3 | 60.0 | 39.2 | alive: 0 shield, 61 health |
| Sniper headshot, shield down (x2) | HU-99 Anti-Materiel Rifle | 204.6 | 0.0 | 225.1 | dead |
| Headshot, fresh (no x2 while shielded) | Plasma Pistol | 26.6 | 34.6 | 0.0 | alive: 25 shield, 100 health |
| Headshot, shield down (x2) | Plasma Pistol | 53.2 | 0.0 | 45.2 | alive: 0 shield, 55 health |

### R.10 What the model shows

- **Kethar** is the strongest against exposed health in every group: 113-153 at close range, and
  135-153 with automatic weapons. It is the weakest against shields (71-85). With automatic
  weapons it falls off hard at range (41-66 at long range): its low accuracy and heavy recoil cost
  it real damage. Its launchers and melee lose nothing to accuracy, so there the offset is the
  shield weakness (73-85).
- **Veydran** breaks shields fastest in every group (128-141) and is the weakest against exposed
  health (61-93). The Crystal Rifle and Crystal Shotgun sit between plasma and the other factions,
  as their own identity. The +10% faction bonus is inside the totals, not on top of them.
- **Terran** wins at long range with automatic weapons (128-169) thanks to the best accuracy and
  least recoil. It is steady elsewhere. Its weak spot is close range (65-89), where its lighter
  shots trail Kethar.
- **Axiom** wins little outright but has the best floor: its lowest cell is 79, against 41-65 for
  the others, and it never has a severe damage-type weakness. Its magazines are 25% smaller, and
  it stays competitive because its accuracy and control keep nearly every shot on target.
- **No faction wins every matchup.** Columns won (a lead of 3 or more points): Kethar 27,
  Terran 11, Veydran 11, Axiom 1, of 61. Kethar's count is mostly the exposed-health columns the
  brief requires it to win. Average across every cell: 97-103 for all four.

**Approved behaviour preserved:**
- **Sniper body-shot limit:** a body shot never kills from full health, with or without a shield.
  The cap applies to health after the shield (R.9). With Halo-style headshots (owner, 2026-12-12)
  a sniper headshot no longer kills through a full shield: it strips the shield, and the next
  headshot (shield down, x2) kills.
- **Shotgun point-blank kill:** every shotgun still kills an unarmoured player at point blank (all
  pellets) **once the shield is down**. Through a full shield it now takes two blasts, because the
  shield is new effective health. Keeping that kill needed +5% pellet damage on the HU-90 and +12%
  on the Crystal Shotgun (shown in R.5). Keeping a one-blast kill through a full shield would need
  about 1.6x pellet damage, which would make shotguns too strong everywhere else. Not proposed.

### R.11 Testing plan (after approval)

- **Direct hits:** each damage type against shield only, against health only, and on the hit
  where the shield breaks (the carry-over is exact).
- **Pellets:** a blast that breaks the shield mid-volley; the point-blank kill once the shield is
  down, for all four shotguns.
- **Splash:** 60% to players, through the shield; rockets, drums and the Disruptor.
- **Headshots:** no x2 while the shield is up; x2 on the health damage once it is down; applied once.
- **Snipers:** a body shot never kills from full health at levels 0 / 9 / 16, on every armour tier,
  shield up and down; the headshot table re-checked.
- **Regeneration:** a hit during the delay restarts it; a hit during regeneration stops it; a hit
  that is fully absorbed still resets it; it resumes after 5 s (6 s after a break); full in 2.5 s;
  reloading never refills it mid-fight.
- **Multipliers applied once:** a Veydran plasma hit's total equals 1.30 / 0.85 exactly, with the
  bonus included; NPC targets take raw damage; NPC fire uses Neutral.
- **Armour:** every tier, including Energy Shield, gives the same health as today; the shield
  capacity follows the ratio; changing armour keeps the shield's percentage.
- **UI:** three bars, break and regeneration effects, attacker hit markers.
- **Modes:** raids (player and NPC fire) and PvP (after PvPHook is read in Studio); 2-player local
  server.
- **Regression:** home combat off, saves load unchanged, the TD Breacher unchanged.

### R.12 Risks

| Risk | Mitigation |
|---|---|
| PvPHook is in the place, not the repo | Read it in Studio first; PvP shields wait until then (raids work without it) |
| Raids get easier: raiders gain 60% more total health against NPC defenders | A configurable `NpcVsShield` damage multiplier, tuned in Studio; or shields in PvP only (`Modes.Raid = false`) |
| Longer times to kill in PvP (+60% total health) | Intended with a shield layer; `Ratio` is one number to tune |
| The word "shield" means four things | New internal name `PersonalShield`, the armour bar relabelled ARMOUR |
| Multipliers applied twice | One function reads them; a test asserts the totals |
| 200-local limit | Everything in `L.*` / Config; checked before testing |

### R.13 Decisions (answered 2026-12-12)

Answers: 1 yes; 2 raids + PvP (`NpcDamageScale` 1.6); 3 yes; 4 **Halo style**; 5-8 yes; 9 implement
straight away (regenerated R.4-R.9 above; the 16-level tables are still to do). The original
questions:

1. **Shield values:** ratio 60% of max health (minimum 60), delay 5 s (6 s after a break), regen
   40% per second.
2. **Modes:** shields in raids and PvP, with an NPC damage multiplier to keep raids as hard as
   today? Or PvP only?
3. **Damage-type multipliers on players only** (PvE stays faction-neutral)?
4. **Headshots:** keep x2 on both layers (today's rule)? Or the Halo style, where the headshot
   bonus applies only once the shield is down?
5. **Crystal type** at 1.15 / 0.95.
6. **Recoil becomes server-side bloom** (needed for the Kethar / Axiom / Terran handling to mean
   anything).
7. **The faction handling table in R.3**, including Axiom's 25% smaller magazines. This changes
   the approved Axiom stats; section 4 would be regenerated.
8. **Shotguns:** a one-blast kill only once the shield is down (+5% HU-90, +12% Crystal Shotgun).
9. Then: regenerate sections 4 and 5 (base stats and all 16-level tables) from this model, for a
   final check before any code.

### R.14 Upgrade levels: all 16, every faction weapon (generated, implemented 2026-12-12)

Generated by `tools/weapon_levels.py` into `src/shared/WeaponLevels.lua` (game data, read by
`Config.WeaponStats`) and these tables, from the R.5 base stats. These replace the level tables in
sections 4 and 5.D. Rules:
- Lv 1-9 free (cash), Lv 10-16 premium (the weapon's Robux unlock or its faction bundle, then cash).
- Damage at Lv 1, 4, 6, 8 (free step) and 10, 12, 15 (premium step); Lv 16 capstone = free step +
  6% fire rate. Other levels: spread, capacity, fire rate, reload, blast, headshot (+0.25x, snipers
  +0.1x), reach, lunge.
- The steps are solved with the section R model: practical rate on a fresh target, range-blended,
  is 2.14x the TD counterpart's Lv 0 at Lv 9 and 3.57x at Lv 16 (all 35 weapons hit both exactly).
- Costs: `Config.WeaponUpgradeCost`, unchanged (free pistols priced as $15K weapons; Terran -10%).
- Premium passes: `Config.WeaponPasses` / `Config.FactionBundlePass` are 0 until the passes exist.
  Until then premium levels are open in Studio only.

#### Power check (practical rate on a fresh target, range-blended; 1.00 = the TD counterpart at Lv 0)

| Faction | Weapon | Lv 0 | Lv 9 (target 2.14) | Lv 16 (target 3.57) | Damage step free / premium |
|---|---|---:|---:|---:|---|
| Axiom | A-22 Laser Pistol | 1.15 | 2.14 | 3.57 | +13.9% / +18.8% |
| Axiom | A-71 Particle Rifle | 1.15 | 2.14 | 3.57 | +13.0% / +17.4% |
| Axiom | A-91 Convergence SMG | 1.16 | 2.14 | 3.57 | +12.8% / +18.7% |
| Axiom | A-63 Rupture Shotgun | 1.15 | 2.14 | 3.57 | +11.1% / +16.8% |
| Axiom | A-150 Coherence Sniper | 1.15 | 2.14 | 3.57 | +10.7% / +16.7% |
| Axiom | A-54 Disruptor | 1.15 | 2.14 | 3.57 | +14.1% / +19.1% |
| Axiom | A-180 Annihilator RPG | 1.15 | 2.14 | 3.57 | +8.8% / +15.9% |
| Axiom | A-80 Solstice Blade | 1.15 | 2.14 | 3.57 | +16.4% / +21.3% |
| Terran | HU-6 Sidearm | 1.15 | 2.14 | 3.57 | +14.6% / +19.4% |
| Terran | HU-7 SMG | 1.15 | 2.14 | 3.57 | +13.3% / +19.0% |
| Terran | HU-MASC Battle Rifle | 1.15 | 2.14 | 3.57 | +14.5% / +19.4% |
| Terran | HU-90 Shotgun | 1.20 | 2.14 | 3.57 | +12.9% / +18.8% |
| Terran | HU-99 Anti-Materiel Rifle | 1.15 | 2.14 | 3.57 | +13.5% / +18.6% |
| Terran | HU-39 Squad LMG | 1.15 | 2.14 | 3.57 | +13.7% / +18.0% |
| Terran | HU-16 Grenade Launcher | 1.15 | 2.14 | 3.57 | +11.9% / +17.2% |
| Terran | HU-41 Rocket Launcher | 1.15 | 2.14 | 3.57 | +11.6% / +17.5% |
| Kethar | Rupture SMG | 1.15 | 2.14 | 3.57 | +11.9% / +15.1% |
| Kethar | Dominion Repeater | 1.15 | 2.14 | 3.57 | +15.8% / +19.8% |
| Kethar | Hellforged Plasma | 1.15 | 2.14 | 3.57 | +12.2% / +17.6% |
| Kethar | Ravager Shotgun | 1.15 | 2.14 | 3.57 | +11.4% / +17.0% |
| Kethar | Bloodspike Sniper | 1.15 | 2.14 | 3.57 | +11.7% / +16.4% |
| Kethar | Scrapfire LMG | 1.15 | 2.14 | 3.57 | +11.3% / +15.6% |
| Kethar | Scourge Launcher | 1.15 | 2.14 | 3.57 | +12.2% / +17.5% |
| Kethar | Crimson Annihilator | 1.15 | 2.14 | 3.57 | +9.1% / +16.3% |
| Kethar | Energy Mace | 1.15 | 2.14 | 3.57 | +16.4% / +21.3% |
| Veydran | Plasma Pistol | 1.15 | 2.14 | 3.57 | +14.5% / +19.4% |
| Veydran | Plasma SMG | 1.15 | 2.14 | 3.57 | +11.9% / +14.8% |
| Veydran | Plasma Rifle | 1.15 | 2.14 | 3.57 | +14.3% / +19.3% |
| Veydran | Crystal Rifle | 1.15 | 2.14 | 3.57 | +14.7% / +19.8% |
| Veydran | Trace Rifle | 1.16 | 2.14 | 3.57 | +13.3% / +18.5% |
| Veydran | Crystal Shotgun | 1.29 | 2.14 | 3.57 | +8.9% / +17.0% |
| Veydran | Beam Sniper | 1.15 | 2.14 | 3.57 | +11.9% / +17.4% |
| Veydran | Plasma Launcher | 1.15 | 2.14 | 3.57 | +9.8% / +15.7% |
| Veydran | Gravity Hammer | 1.15 | 2.14 | 3.57 | +16.4% / +21.3% |
| Veydran | Energy Blade | 1.15 | 2.14 | 3.57 | +16.4% / +21.3% |

Shotguns start above 1.15 because of the point-blank-kill floor; launchers and the Disruptor are measured against a share of their counterpart (as in R.5). Damage below is the effective number (Veydran includes its +10% bonus).

##### Axiom

**A-22 Laser Pistol** (`AxiomLaserPistol`), premium unlock R$ 149

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Calibrated emitter | +14% damage | $7.5K | 33.9 | 0.300s | 9 | 1.42s | 0.0043 |
| 2 | FREE | Precision lens | -15% spread | $12K | 33.9 | 0.300s | 9 | 1.42s | 0.0036 |
| 3 | FREE | Efficient cell | +1 capacity | $19.2K | 33.9 | 0.300s | 10 | 1.42s | 0.0036 |
| 4 | FREE | Calibrated emitter II | +14% damage | $30.7K | 38.1 | 0.300s | 10 | 1.42s | 0.0036 |
| 5 | FREE | Rapid cycling | +6% fire rate | $49.2K | 38.1 | 0.283s | 10 | 1.42s | 0.0036 |
| 6 | FREE | Calibrated emitter III | +14% damage | $78.6K | 42.2 | 0.283s | 10 | 1.42s | 0.0036 |
| 7 | FREE | Quick-swap cell | -10% reload time | $126K | 42.2 | 0.283s | 10 | 1.28s | 0.0036 |
| 8 | FREE | Calibrated emitter IV | +14% damage | $201K | 46.4 | 0.283s | 10 | 1.28s | 0.0036 |
| 9 | FREE | Rapid cycling + mag | +6% fire rate, +1 capacity | $322K | 46.4 | 0.267s | 11 | 1.28s | 0.0036 |
| 10 | PREMIUM | Hard-light emitter | +19% damage | $515K | 52.0 | 0.267s | 11 | 1.28s | 0.0036 |
| 11 | PREMIUM | Rapid cycling II | +6% fire rate | $825K | 52.0 | 0.252s | 11 | 1.28s | 0.0036 |
| 12 | PREMIUM | Hard-light emitter II | +19% damage | $1.32M | 57.6 | 0.252s | 11 | 1.28s | 0.0036 |
| 13 | PREMIUM | Focal array | +0.25x headshot, -10% spread | $2.11M | 57.6 | 0.252s | 11 | 1.28s | 0.0033 |
| 14 | PREMIUM | Efficient cell + quick-change | +1 capacity, -10% reload time | $3.38M | 57.6 | 0.252s | 12 | 1.15s | 0.0033 |
| 15 | PREMIUM | Hard-light emitter III | +19% damage | $5.4M | 63.2 | 0.252s | 12 | 1.15s | 0.0033 |
| 16 | PREMIUM | CAPSTONE Overcharge | +14% damage, +6% fire rate | $8.65M | 67.3 | 0.238s | 12 | 1.15s | 0.0033 |

**A-71 Particle Rifle** (`AxiomParticleRifle`), premium unlock R$ 199

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Calibrated emitter | +13% damage | $20K | 19.7 | 0.120s | 24 | 1.61s | 0.0102 |
| 2 | FREE | Precision lens | -15% spread | $32K | 19.7 | 0.120s | 24 | 1.61s | 0.0087 |
| 3 | FREE | Efficient cell | +2 capacity | $51.2K | 19.7 | 0.120s | 26 | 1.61s | 0.0087 |
| 4 | FREE | Calibrated emitter II | +13% damage | $81.9K | 21.9 | 0.120s | 26 | 1.61s | 0.0087 |
| 5 | FREE | Rapid cycling | +6% fire rate | $131K | 21.9 | 0.113s | 26 | 1.61s | 0.0087 |
| 6 | FREE | Calibrated emitter III | +13% damage | $210K | 24.2 | 0.113s | 26 | 1.61s | 0.0087 |
| 7 | FREE | Quick-swap cell | -10% reload time | $336K | 24.2 | 0.113s | 26 | 1.45s | 0.0087 |
| 8 | FREE | Calibrated emitter IV | +13% damage | $537K | 26.4 | 0.113s | 26 | 1.45s | 0.0087 |
| 9 | FREE | Rapid cycling + mag | +6% fire rate, +2 capacity | $859K | 26.4 | 0.107s | 28 | 1.45s | 0.0087 |
| 10 | PREMIUM | Hard-light emitter | +17% damage | $1.37M | 29.5 | 0.107s | 28 | 1.45s | 0.0087 |
| 11 | PREMIUM | Rapid cycling II | +6% fire rate | $2.2M | 29.5 | 0.101s | 28 | 1.45s | 0.0087 |
| 12 | PREMIUM | Hard-light emitter II | +17% damage | $3.52M | 32.5 | 0.101s | 28 | 1.45s | 0.0087 |
| 13 | PREMIUM | Focal array | +0.25x headshot, -10% spread | $5.63M | 32.5 | 0.101s | 28 | 1.45s | 0.0078 |
| 14 | PREMIUM | Efficient cell + quick-change | +2 capacity, -10% reload time | $9.01M | 32.5 | 0.101s | 30 | 1.30s | 0.0078 |
| 15 | PREMIUM | Hard-light emitter III | +17% damage | $14.4M | 35.5 | 0.101s | 30 | 1.30s | 0.0078 |
| 16 | PREMIUM | CAPSTONE Overcharge | +13% damage, +6% fire rate | $23.1M | 37.8 | 0.095s | 30 | 1.30s | 0.0078 |

**A-91 Convergence SMG** (`AxiomConvergenceSMG`), premium unlock R$ 199

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Calibrated emitter | +13% damage | $25K | 10.9 | 0.065s | 33 | 1.42s | 0.0255 |
| 2 | FREE | Precision lens | -15% spread | $40K | 10.9 | 0.065s | 33 | 1.42s | 0.0217 |
| 3 | FREE | Efficient cell | +3 capacity | $64K | 10.9 | 0.065s | 36 | 1.42s | 0.0217 |
| 4 | FREE | Calibrated emitter II | +13% damage | $102K | 12.2 | 0.065s | 36 | 1.42s | 0.0217 |
| 5 | FREE | Rapid cycling | +6% fire rate | $164K | 12.2 | 0.061s | 36 | 1.42s | 0.0217 |
| 6 | FREE | Calibrated emitter III | +13% damage | $262K | 13.4 | 0.061s | 36 | 1.42s | 0.0217 |
| 7 | FREE | Quick-swap cell | -10% reload time | $419K | 13.4 | 0.061s | 36 | 1.28s | 0.0217 |
| 8 | FREE | Calibrated emitter IV | +13% damage | $671K | 14.7 | 0.061s | 36 | 1.28s | 0.0217 |
| 9 | FREE | Rapid cycling + mag | +6% fire rate, +3 capacity | $1.07M | 14.7 | 0.058s | 39 | 1.28s | 0.0217 |
| 10 | PREMIUM | Hard-light emitter | +19% damage | $1.72M | 16.5 | 0.058s | 39 | 1.28s | 0.0217 |
| 11 | PREMIUM | Rapid cycling II | +6% fire rate | $2.75M | 16.5 | 0.055s | 39 | 1.28s | 0.0217 |
| 12 | PREMIUM | Hard-light emitter II | +19% damage | $4.4M | 18.3 | 0.055s | 39 | 1.28s | 0.0217 |
| 13 | PREMIUM | Focal array | +0.25x headshot, -10% spread | $7.04M | 18.3 | 0.055s | 39 | 1.28s | 0.0195 |
| 14 | PREMIUM | Efficient cell + quick-change | +3 capacity, -10% reload time | $11.3M | 18.3 | 0.055s | 42 | 1.15s | 0.0195 |
| 15 | PREMIUM | Hard-light emitter III | +19% damage | $18M | 20.1 | 0.055s | 42 | 1.15s | 0.0195 |
| 16 | PREMIUM | CAPSTONE Overcharge | +13% damage, +6% fire rate | $28.8M | 21.3 | 0.051s | 42 | 1.15s | 0.0195 |

**A-63 Rupture Shotgun** (`AxiomRuptureShotgun`), premium unlock R$ 299

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Calibrated emitter | +11% damage | $50K | 14.2 | 0.850s | 4 | 2.18s | 0.0510 |
| 2 | FREE | Precision lens | -15% spread | $80K | 14.2 | 0.850s | 4 | 2.18s | 0.0433 |
| 3 | FREE | Efficient cell | +1 capacity | $128K | 14.2 | 0.850s | 5 | 2.18s | 0.0433 |
| 4 | FREE | Calibrated emitter II | +11% damage | $205K | 15.6 | 0.850s | 5 | 2.18s | 0.0433 |
| 5 | FREE | Rapid cycling | +6% fire rate | $328K | 15.6 | 0.802s | 5 | 2.18s | 0.0433 |
| 6 | FREE | Calibrated emitter III | +11% damage | $524K | 17.1 | 0.802s | 5 | 2.18s | 0.0433 |
| 7 | FREE | Quick-swap cell | -10% reload time | $839K | 17.1 | 0.802s | 5 | 1.96s | 0.0433 |
| 8 | FREE | Calibrated emitter IV | +11% damage | $1.34M | 18.5 | 0.802s | 5 | 1.96s | 0.0433 |
| 9 | FREE | Rapid cycling + mag | +6% fire rate, +1 capacity | $2.15M | 18.5 | 0.756s | 6 | 1.96s | 0.0433 |
| 10 | PREMIUM | Hard-light emitter | +17% damage | $3.44M | 20.6 | 0.756s | 6 | 1.96s | 0.0433 |
| 11 | PREMIUM | Rapid cycling II | +6% fire rate | $5.5M | 20.6 | 0.714s | 6 | 1.96s | 0.0433 |
| 12 | PREMIUM | Hard-light emitter II | +17% damage | $8.8M | 22.8 | 0.714s | 6 | 1.96s | 0.0433 |
| 13 | PREMIUM | Focal array | -15% spread, +10% range | $14.1M | 22.8 | 0.714s | 6 | 1.96s | 0.0368 |
| 14 | PREMIUM | Efficient cell + quick-change | +1 capacity, -10% reload time | $22.5M | 22.8 | 0.714s | 7 | 1.77s | 0.0368 |
| 15 | PREMIUM | Hard-light emitter III | +17% damage | $36M | 24.9 | 0.714s | 7 | 1.77s | 0.0368 |
| 16 | PREMIUM | CAPSTONE Overcharge | +11% damage, +6% fire rate | $57.6M | 26.4 | 0.673s | 7 | 1.77s | 0.0368 |

**A-150 Coherence Sniper** (`AxiomCoherenceSniper`), premium unlock R$ 399

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Calibrated emitter | +11% damage | $100K | 139.8 | 1.400s | 3 | 2.28s | 0.0000 |
| 2 | FREE | Precision lens | -15% spread | $160K | 139.8 | 1.400s | 3 | 2.28s | 0.0000 |
| 3 | FREE | Efficient cell | +1 capacity | $256K | 139.8 | 1.400s | 4 | 2.28s | 0.0000 |
| 4 | FREE | Calibrated emitter II | +11% damage | $410K | 153.3 | 1.400s | 4 | 2.28s | 0.0000 |
| 5 | FREE | Rapid cycling | +6% fire rate | $655K | 153.3 | 1.321s | 4 | 2.28s | 0.0000 |
| 6 | FREE | Calibrated emitter III | +11% damage | $1.05M | 166.8 | 1.321s | 4 | 2.28s | 0.0000 |
| 7 | FREE | Quick-swap cell | -10% reload time | $1.68M | 166.8 | 1.321s | 4 | 2.05s | 0.0000 |
| 8 | FREE | Calibrated emitter IV | +11% damage | $2.68M | 180.4 | 1.321s | 4 | 2.05s | 0.0000 |
| 9 | FREE | Rapid cycling + mag | +6% fire rate, +1 capacity | $4.29M | 180.4 | 1.246s | 5 | 2.05s | 0.0000 |
| 10 | PREMIUM | Hard-light emitter | +17% damage | $6.87M | 201.4 | 1.246s | 5 | 2.05s | 0.0000 |
| 11 | PREMIUM | Rapid cycling II | +6% fire rate | $11M | 201.4 | 1.175s | 5 | 2.05s | 0.0000 |
| 12 | PREMIUM | Hard-light emitter II | +17% damage | $17.6M | 222.5 | 1.175s | 5 | 2.05s | 0.0000 |
| 13 | PREMIUM | Focal array | +0.1x headshot, -10% spread | $28.1M | 222.5 | 1.175s | 5 | 2.05s | 0.0000 |
| 14 | PREMIUM | Efficient cell + quick-change | +1 capacity, -10% reload time | $45M | 222.5 | 1.175s | 6 | 1.85s | 0.0000 |
| 15 | PREMIUM | Hard-light emitter III | +17% damage | $72.1M | 243.6 | 1.175s | 6 | 1.85s | 0.0000 |
| 16 | PREMIUM | CAPSTONE Overcharge | +11% damage, +6% fire rate | $115M | 257.1 | 1.109s | 6 | 1.85s | 0.0000 |

**A-54 Disruptor** (`AxiomDisruptor`), premium unlock R$ 399

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Calibrated emitter | +14% damage | $125K | 80.0 | 0.550s | 9 | 2.28s | 0.0068 |
| 2 | FREE | Precision lens | +10% blast radius | $200K | 80.0 | 0.550s | 9 | 2.28s | 0.0068 |
| 3 | FREE | Efficient cell | +1 capacity | $320K | 80.0 | 0.550s | 10 | 2.28s | 0.0068 |
| 4 | FREE | Calibrated emitter II | +14% damage | $512K | 89.9 | 0.550s | 10 | 2.28s | 0.0068 |
| 5 | FREE | Rapid cycling | +6% fire rate | $819K | 89.9 | 0.519s | 10 | 2.28s | 0.0068 |
| 6 | FREE | Calibrated emitter III | +14% damage | $1.31M | 99.8 | 0.519s | 10 | 2.28s | 0.0068 |
| 7 | FREE | Quick-swap cell | -10% reload time | $2.1M | 99.8 | 0.519s | 10 | 2.05s | 0.0068 |
| 8 | FREE | Calibrated emitter IV | +14% damage | $3.36M | 109.6 | 0.519s | 10 | 2.05s | 0.0068 |
| 9 | FREE | Rapid cycling + mag | +6% fire rate, +1 capacity | $5.37M | 109.6 | 0.489s | 11 | 2.05s | 0.0068 |
| 10 | PREMIUM | Hard-light emitter | +19% damage | $8.59M | 123.0 | 0.489s | 11 | 2.05s | 0.0068 |
| 11 | PREMIUM | Rapid cycling II | +6% fire rate | $13.7M | 123.0 | 0.462s | 11 | 2.05s | 0.0068 |
| 12 | PREMIUM | Hard-light emitter II | +19% damage | $22M | 136.4 | 0.462s | 11 | 2.05s | 0.0068 |
| 13 | PREMIUM | Precision lens II | +10% blast radius | $35.2M | 136.4 | 0.462s | 11 | 2.05s | 0.0068 |
| 14 | PREMIUM | Efficient cell + quick-change | +1 capacity, -10% reload time | $56.3M | 136.4 | 0.462s | 12 | 1.85s | 0.0068 |
| 15 | PREMIUM | Hard-light emitter III | +19% damage | $90.1M | 149.8 | 0.462s | 12 | 1.85s | 0.0068 |
| 16 | PREMIUM | CAPSTONE Overcharge | +14% damage, +6% fire rate | $144M | 159.7 | 0.436s | 12 | 1.85s | 0.0068 |

**A-180 Annihilator RPG** (`AxiomAnnihilator`), premium unlock R$ 499

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Calibrated emitter | +9% damage | $625K | 202.6 | 2.400s | 2 | 2.85s | 0.0000 |
| 2 | FREE | Precision lens | +10% blast radius | $1M | 202.6 | 2.400s | 2 | 2.85s | 0.0000 |
| 3 | FREE | Efficient cell | +1 capacity | $1.6M | 202.6 | 2.400s | 3 | 2.85s | 0.0000 |
| 4 | FREE | Calibrated emitter II | +9% damage | $2.56M | 219.0 | 2.400s | 3 | 2.85s | 0.0000 |
| 5 | FREE | Rapid cycling | +6% fire rate | $4.1M | 219.0 | 2.264s | 3 | 2.85s | 0.0000 |
| 6 | FREE | Calibrated emitter III | +9% damage | $6.55M | 235.4 | 2.264s | 3 | 2.85s | 0.0000 |
| 7 | FREE | Quick-swap cell | -10% reload time | $10.5M | 235.4 | 2.264s | 3 | 2.56s | 0.0000 |
| 8 | FREE | Calibrated emitter IV | +9% damage | $16.8M | 251.7 | 2.264s | 3 | 2.56s | 0.0000 |
| 9 | FREE | Rapid cycling + mag | +6% fire rate, +1 capacity | $26.8M | 251.7 | 2.136s | 4 | 2.56s | 0.0000 |
| 10 | PREMIUM | Hard-light emitter | +16% damage | $42.9M | 281.3 | 2.136s | 4 | 2.56s | 0.0000 |
| 11 | PREMIUM | Rapid cycling II | +6% fire rate | $68.7M | 281.3 | 2.015s | 4 | 2.56s | 0.0000 |
| 12 | PREMIUM | Hard-light emitter II | +16% damage | $110M | 311.0 | 2.015s | 4 | 2.56s | 0.0000 |
| 13 | PREMIUM | Precision lens II | +10% blast radius | $176M | 311.0 | 2.015s | 4 | 2.56s | 0.0000 |
| 14 | PREMIUM | Efficient cell + quick-change | +1 capacity, -10% reload time | $281M | 311.0 | 2.015s | 5 | 2.31s | 0.0000 |
| 15 | PREMIUM | Hard-light emitter III | +16% damage | $450M | 340.6 | 2.015s | 5 | 2.31s | 0.0000 |
| 16 | PREMIUM | CAPSTONE Overcharge | +9% damage, +6% fire rate | $721M | 356.9 | 1.901s | 5 | 2.31s | 0.0000 |

**A-80 Solstice Blade** (`AxiomSolsticeBlade`), premium unlock R$ 499

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Swing time | Reach | Lunge |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Edge resonance | +16% damage | $500K | 86.7 | 0.850s | 12 | 29 |
| 2 | FREE | Phase step | +15% lunge | $800K | 86.7 | 0.850s | 12 | 33 |
| 3 | FREE | Extended edge | +1 reach | $1.28M | 86.7 | 0.850s | 13 | 33 |
| 4 | FREE | Edge resonance II | +16% damage | $2.05M | 98.9 | 0.850s | 13 | 33 |
| 5 | FREE | Swift recovery | +6% swing speed | $3.28M | 98.9 | 0.802s | 13 | 33 |
| 6 | FREE | Edge resonance III | +16% damage | $5.24M | 111.2 | 0.802s | 13 | 33 |
| 7 | FREE | Phase step II | +15% lunge | $8.39M | 111.2 | 0.802s | 13 | 38 |
| 8 | FREE | Edge resonance IV | +16% damage | $13.4M | 123.4 | 0.802s | 13 | 38 |
| 9 | FREE | Swift recovery II | +6% swing speed | $21.5M | 123.4 | 0.756s | 13 | 38 |
| 10 | PREMIUM | Hard-light edge | +21% damage | $34.4M | 139.2 | 0.756s | 13 | 38 |
| 11 | PREMIUM | Swift recovery III | +6% swing speed | $55M | 139.2 | 0.714s | 13 | 38 |
| 12 | PREMIUM | Hard-light edge II | +21% damage | $88M | 155.1 | 0.714s | 13 | 38 |
| 13 | PREMIUM | Extended edge II | +1 reach | $141M | 155.1 | 0.714s | 14 | 38 |
| 14 | PREMIUM | Phase step III | +15% lunge | $225M | 155.1 | 0.714s | 14 | 44 |
| 15 | PREMIUM | Hard-light edge III | +21% damage | $360M | 171.0 | 0.714s | 14 | 44 |
| 16 | PREMIUM | CAPSTONE Overcharge | +16% damage, +6% swing speed | $576M | 183.2 | 0.673s | 14 | 44 |

##### Terran

**HU-6 Sidearm** (`HumanM6CSidearm`), premium unlock R$ 149

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Match-grade rounds | +15% damage | $6.75K | 27.3 | 0.270s | 16 | 1.35s | 0.0037 |
| 2 | FREE | Stabiliser | -15% spread | $10.8K | 27.3 | 0.270s | 16 | 1.35s | 0.0032 |
| 3 | FREE | Extended magazine | +2 capacity | $17.3K | 27.3 | 0.270s | 18 | 1.35s | 0.0032 |
| 4 | FREE | Match-grade rounds II | +15% damage | $27.6K | 30.7 | 0.270s | 18 | 1.35s | 0.0032 |
| 5 | FREE | Tuned action | +6% fire rate | $44.2K | 30.7 | 0.255s | 18 | 1.35s | 0.0032 |
| 6 | FREE | Match-grade rounds III | +15% damage | $70.8K | 34.2 | 0.255s | 18 | 1.35s | 0.0032 |
| 7 | FREE | Quick-change kit | -10% reload time | $113K | 34.2 | 0.255s | 18 | 1.22s | 0.0032 |
| 8 | FREE | Match-grade rounds IV | +15% damage | $181K | 37.7 | 0.255s | 18 | 1.22s | 0.0032 |
| 9 | FREE | Tuned action + mag | +6% fire rate, +2 capacity | $290K | 37.7 | 0.240s | 20 | 1.22s | 0.0032 |
| 10 | PREMIUM | Armour-piercing rounds | +19% damage | $464K | 42.3 | 0.240s | 20 | 1.22s | 0.0032 |
| 11 | PREMIUM | Tuned action II | +6% fire rate | $742K | 42.3 | 0.227s | 20 | 1.22s | 0.0032 |
| 12 | PREMIUM | Armour-piercing rounds II | +19% damage | $1.19M | 46.9 | 0.227s | 20 | 1.22s | 0.0032 |
| 13 | PREMIUM | Marksman optic | +0.25x headshot, -10% spread | $1.9M | 46.9 | 0.227s | 20 | 1.22s | 0.0029 |
| 14 | PREMIUM | Extended magazine + quick-change | +2 capacity, -10% reload time | $3.04M | 46.9 | 0.227s | 22 | 1.09s | 0.0029 |
| 15 | PREMIUM | Armour-piercing rounds III | +19% damage | $4.86M | 51.6 | 0.227s | 22 | 1.09s | 0.0029 |
| 16 | PREMIUM | CAPSTONE Veteran's edge | +15% damage, +6% fire rate | $7.78M | 55.0 | 0.214s | 22 | 1.09s | 0.0029 |

**HU-7 SMG** (`HumanM7SMG`), premium unlock R$ 199

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Match-grade rounds | +13% damage | $22.5K | 8.4 | 0.059s | 57 | 1.35s | 0.0225 |
| 2 | FREE | Stabiliser | -15% spread | $36K | 8.4 | 0.059s | 57 | 1.35s | 0.0191 |
| 3 | FREE | Extended magazine | +6 capacity | $57.6K | 8.4 | 0.059s | 63 | 1.35s | 0.0191 |
| 4 | FREE | Match-grade rounds II | +13% damage | $92.2K | 9.4 | 0.059s | 63 | 1.35s | 0.0191 |
| 5 | FREE | Tuned action | +6% fire rate | $147K | 9.4 | 0.055s | 63 | 1.35s | 0.0191 |
| 6 | FREE | Match-grade rounds III | +13% damage | $236K | 10.4 | 0.055s | 63 | 1.35s | 0.0191 |
| 7 | FREE | Quick-change kit | -10% reload time | $377K | 10.4 | 0.055s | 63 | 1.22s | 0.0191 |
| 8 | FREE | Match-grade rounds IV | +13% damage | $604K | 11.3 | 0.055s | 63 | 1.22s | 0.0191 |
| 9 | FREE | Tuned action + mag | +6% fire rate, +6 capacity | $966K | 11.3 | 0.052s | 69 | 1.22s | 0.0191 |
| 10 | PREMIUM | Armour-piercing rounds | +19% damage | $1.55M | 12.7 | 0.052s | 69 | 1.22s | 0.0191 |
| 11 | PREMIUM | Tuned action II | +6% fire rate | $2.47M | 12.7 | 0.049s | 69 | 1.22s | 0.0191 |
| 12 | PREMIUM | Armour-piercing rounds II | +19% damage | $3.96M | 14.1 | 0.049s | 69 | 1.22s | 0.0191 |
| 13 | PREMIUM | Marksman optic | +0.25x headshot, -10% spread | $6.33M | 14.1 | 0.049s | 69 | 1.22s | 0.0172 |
| 14 | PREMIUM | Extended magazine + quick-change | +6 capacity, -10% reload time | $10.1M | 14.1 | 0.049s | 75 | 1.09s | 0.0172 |
| 15 | PREMIUM | Armour-piercing rounds III | +19% damage | $16.2M | 15.6 | 0.049s | 75 | 1.09s | 0.0172 |
| 16 | PREMIUM | CAPSTONE Veteran's edge | +13% damage, +6% fire rate | $25.9M | 16.5 | 0.046s | 75 | 1.09s | 0.0172 |

**HU-MASC Battle Rifle** (`HumanMASCBattleRifle`), premium unlock R$ 199

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Match-grade rounds | +14% damage | $18K | 14.3 | 0.324s | 16 | 1.62s | 0.0053 |
| 2 | FREE | Stabiliser | -15% spread | $28.8K | 14.3 | 0.324s | 16 | 1.62s | 0.0045 |
| 3 | FREE | Extended magazine | +2 capacity | $46.1K | 14.3 | 0.324s | 18 | 1.62s | 0.0045 |
| 4 | FREE | Match-grade rounds II | +14% damage | $73.7K | 16.1 | 0.324s | 18 | 1.62s | 0.0045 |
| 5 | FREE | Tuned action | +6% fire rate | $118K | 16.1 | 0.306s | 18 | 1.62s | 0.0045 |
| 6 | FREE | Match-grade rounds III | +14% damage | $189K | 17.9 | 0.306s | 18 | 1.62s | 0.0045 |
| 7 | FREE | Quick-change kit | -10% reload time | $302K | 17.9 | 0.306s | 18 | 1.46s | 0.0045 |
| 8 | FREE | Match-grade rounds IV | +14% damage | $483K | 19.8 | 0.306s | 18 | 1.46s | 0.0045 |
| 9 | FREE | Tuned action + mag | +6% fire rate, +2 capacity | $773K | 19.8 | 0.288s | 20 | 1.46s | 0.0045 |
| 10 | PREMIUM | Armour-piercing rounds | +19% damage | $1.24M | 22.2 | 0.288s | 20 | 1.46s | 0.0045 |
| 11 | PREMIUM | Tuned action II | +6% fire rate | $1.98M | 22.2 | 0.272s | 20 | 1.46s | 0.0045 |
| 12 | PREMIUM | Armour-piercing rounds II | +19% damage | $3.17M | 24.6 | 0.272s | 20 | 1.46s | 0.0045 |
| 13 | PREMIUM | Marksman optic | +0.25x headshot, -10% spread | $5.07M | 24.6 | 0.272s | 20 | 1.46s | 0.0040 |
| 14 | PREMIUM | Extended magazine + quick-change | +2 capacity, -10% reload time | $8.11M | 24.6 | 0.272s | 22 | 1.31s | 0.0040 |
| 15 | PREMIUM | Armour-piercing rounds III | +19% damage | $13M | 27.0 | 0.272s | 22 | 1.31s | 0.0040 |
| 16 | PREMIUM | CAPSTONE Veteran's edge | +14% damage, +6% fire rate | $20.8M | 28.8 | 0.257s | 22 | 1.31s | 0.0040 |

**HU-90 Shotgun** (`HumanM90Shotgun`), premium unlock R$ 299

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Match-grade rounds | +13% damage | $45K | 10.3 | 0.765s | 8 | 2.07s | 0.0450 |
| 2 | FREE | Stabiliser | -15% spread | $72K | 10.3 | 0.765s | 8 | 2.07s | 0.0382 |
| 3 | FREE | Extended magazine | +1 capacity | $115K | 10.3 | 0.765s | 9 | 2.07s | 0.0382 |
| 4 | FREE | Match-grade rounds II | +13% damage | $184K | 11.4 | 0.765s | 9 | 2.07s | 0.0382 |
| 5 | FREE | Tuned action | +6% fire rate | $295K | 11.4 | 0.722s | 9 | 2.07s | 0.0382 |
| 6 | FREE | Match-grade rounds III | +13% damage | $472K | 12.6 | 0.722s | 9 | 2.07s | 0.0382 |
| 7 | FREE | Quick-change kit | -10% reload time | $755K | 12.6 | 0.722s | 9 | 1.86s | 0.0382 |
| 8 | FREE | Match-grade rounds IV | +13% damage | $1.21M | 13.8 | 0.722s | 9 | 1.86s | 0.0382 |
| 9 | FREE | Tuned action + mag | +6% fire rate, +1 capacity | $1.93M | 13.8 | 0.681s | 10 | 1.86s | 0.0382 |
| 10 | PREMIUM | Armour-piercing rounds | +19% damage | $3.09M | 15.5 | 0.681s | 10 | 1.86s | 0.0382 |
| 11 | PREMIUM | Tuned action II | +6% fire rate | $4.95M | 15.5 | 0.642s | 10 | 1.86s | 0.0382 |
| 12 | PREMIUM | Armour-piercing rounds II | +19% damage | $7.92M | 17.2 | 0.642s | 10 | 1.86s | 0.0382 |
| 13 | PREMIUM | Marksman optic | -15% spread, +10% range | $12.7M | 17.2 | 0.642s | 10 | 1.86s | 0.0325 |
| 14 | PREMIUM | Extended magazine + quick-change | +1 capacity, -10% reload time | $20.3M | 17.2 | 0.642s | 11 | 1.68s | 0.0325 |
| 15 | PREMIUM | Armour-piercing rounds III | +19% damage | $32.4M | 18.9 | 0.642s | 11 | 1.68s | 0.0325 |
| 16 | PREMIUM | CAPSTONE Veteran's edge | +13% damage, +6% fire rate | $51.9M | 20.1 | 0.606s | 11 | 1.68s | 0.0325 |

**HU-99 Anti-Materiel Rifle** (`HumanSRS99Sniper`), premium unlock R$ 399

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Match-grade rounds | +14% damage | $90K | 116.1 | 1.260s | 5 | 2.16s | 0.0000 |
| 2 | FREE | Stabiliser | -15% spread | $144K | 116.1 | 1.260s | 5 | 2.16s | 0.0000 |
| 3 | FREE | Extended magazine | +1 capacity | $230K | 116.1 | 1.260s | 6 | 2.16s | 0.0000 |
| 4 | FREE | Match-grade rounds II | +14% damage | $369K | 129.9 | 1.260s | 6 | 2.16s | 0.0000 |
| 5 | FREE | Tuned action | +6% fire rate | $590K | 129.9 | 1.189s | 6 | 2.16s | 0.0000 |
| 6 | FREE | Match-grade rounds III | +14% damage | $944K | 143.7 | 1.189s | 6 | 2.16s | 0.0000 |
| 7 | FREE | Quick-change kit | -10% reload time | $1.51M | 143.7 | 1.189s | 6 | 1.94s | 0.0000 |
| 8 | FREE | Match-grade rounds IV | +14% damage | $2.42M | 157.5 | 1.189s | 6 | 1.94s | 0.0000 |
| 9 | FREE | Tuned action + mag | +6% fire rate, +1 capacity | $3.87M | 157.5 | 1.121s | 7 | 1.94s | 0.0000 |
| 10 | PREMIUM | Armour-piercing rounds | +19% damage | $6.18M | 176.6 | 1.121s | 7 | 1.94s | 0.0000 |
| 11 | PREMIUM | Tuned action II | +6% fire rate | $9.9M | 176.6 | 1.058s | 7 | 1.94s | 0.0000 |
| 12 | PREMIUM | Armour-piercing rounds II | +19% damage | $15.8M | 195.6 | 1.058s | 7 | 1.94s | 0.0000 |
| 13 | PREMIUM | Marksman optic | +0.1x headshot, -10% spread | $25.3M | 195.6 | 1.058s | 7 | 1.94s | 0.0000 |
| 14 | PREMIUM | Extended magazine + quick-change | +1 capacity, -10% reload time | $40.5M | 195.6 | 1.058s | 8 | 1.75s | 0.0000 |
| 15 | PREMIUM | Armour-piercing rounds III | +19% damage | $64.9M | 214.6 | 1.058s | 8 | 1.75s | 0.0000 |
| 16 | PREMIUM | CAPSTONE Veteran's edge | +14% damage, +6% fire rate | $104M | 228.4 | 0.998s | 8 | 1.75s | 0.0000 |

**HU-39 Squad LMG** (`HumanM739LMG`), premium unlock R$ 399

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Match-grade rounds | +14% damage | $112K | 13.5 | 0.081s | 117 | 3.24s | 0.0210 |
| 2 | FREE | Stabiliser | -15% spread | $180K | 13.5 | 0.081s | 117 | 3.24s | 0.0179 |
| 3 | FREE | Extended magazine | +12 capacity | $288K | 13.5 | 0.081s | 129 | 3.24s | 0.0179 |
| 4 | FREE | Match-grade rounds II | +14% damage | $461K | 15.2 | 0.081s | 129 | 3.24s | 0.0179 |
| 5 | FREE | Tuned action | +6% fire rate | $737K | 15.2 | 0.076s | 129 | 3.24s | 0.0179 |
| 6 | FREE | Match-grade rounds III | +14% damage | $1.18M | 16.8 | 0.076s | 129 | 3.24s | 0.0179 |
| 7 | FREE | Quick-change kit | -10% reload time | $1.89M | 16.8 | 0.076s | 129 | 2.92s | 0.0179 |
| 8 | FREE | Match-grade rounds IV | +14% damage | $3.02M | 18.4 | 0.076s | 129 | 2.92s | 0.0179 |
| 9 | FREE | Tuned action + mag | +6% fire rate, +12 capacity | $4.83M | 18.4 | 0.072s | 141 | 2.92s | 0.0179 |
| 10 | PREMIUM | Armour-piercing rounds | +18% damage | $7.73M | 20.6 | 0.072s | 141 | 2.92s | 0.0179 |
| 11 | PREMIUM | Tuned action II | +6% fire rate | $12.4M | 20.6 | 0.068s | 141 | 2.92s | 0.0179 |
| 12 | PREMIUM | Armour-piercing rounds II | +18% damage | $19.8M | 22.7 | 0.068s | 141 | 2.92s | 0.0179 |
| 13 | PREMIUM | Marksman optic | +0.25x headshot, -10% spread | $31.7M | 22.7 | 0.068s | 141 | 2.92s | 0.0161 |
| 14 | PREMIUM | Extended magazine + quick-change | +12 capacity, -10% reload time | $50.7M | 22.7 | 0.068s | 153 | 2.62s | 0.0161 |
| 15 | PREMIUM | Armour-piercing rounds III | +18% damage | $81.1M | 24.8 | 0.068s | 153 | 2.62s | 0.0161 |
| 16 | PREMIUM | CAPSTONE Veteran's edge | +14% damage, +6% fire rate | $130M | 26.5 | 0.064s | 153 | 2.62s | 0.0161 |

**HU-16 Grenade Launcher** (`HumanM16GrenadeLauncher`), premium unlock R$ 399

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Match-grade rounds | +12% damage | $112K | 60.2 | 0.720s | 5 | 2.34s | 0.0000 |
| 2 | FREE | Stabiliser | +10% blast radius | $180K | 60.2 | 0.720s | 5 | 2.34s | 0.0000 |
| 3 | FREE | Extended magazine | +1 capacity | $288K | 60.2 | 0.720s | 6 | 2.34s | 0.0000 |
| 4 | FREE | Match-grade rounds II | +12% damage | $461K | 66.6 | 0.720s | 6 | 2.34s | 0.0000 |
| 5 | FREE | Tuned action | +6% fire rate | $737K | 66.6 | 0.679s | 6 | 2.34s | 0.0000 |
| 6 | FREE | Match-grade rounds III | +12% damage | $1.18M | 73.0 | 0.679s | 6 | 2.34s | 0.0000 |
| 7 | FREE | Quick-change kit | -10% reload time | $1.89M | 73.0 | 0.679s | 6 | 2.11s | 0.0000 |
| 8 | FREE | Match-grade rounds IV | +12% damage | $3.02M | 79.4 | 0.679s | 6 | 2.11s | 0.0000 |
| 9 | FREE | Tuned action + mag | +6% fire rate, +1 capacity | $4.83M | 79.4 | 0.641s | 7 | 2.11s | 0.0000 |
| 10 | PREMIUM | Armour-piercing rounds | +17% damage | $7.73M | 88.7 | 0.641s | 7 | 2.11s | 0.0000 |
| 11 | PREMIUM | Tuned action II | +6% fire rate | $12.4M | 88.7 | 0.605s | 7 | 2.11s | 0.0000 |
| 12 | PREMIUM | Armour-piercing rounds II | +17% damage | $19.8M | 97.9 | 0.605s | 7 | 2.11s | 0.0000 |
| 13 | PREMIUM | Stabiliser II | +10% blast radius | $31.7M | 97.9 | 0.605s | 7 | 2.11s | 0.0000 |
| 14 | PREMIUM | Extended magazine + quick-change | +1 capacity, -10% reload time | $50.7M | 97.9 | 0.605s | 8 | 1.90s | 0.0000 |
| 15 | PREMIUM | Armour-piercing rounds III | +17% damage | $81.1M | 107.2 | 0.605s | 8 | 1.90s | 0.0000 |
| 16 | PREMIUM | CAPSTONE Veteran's edge | +12% damage, +6% fire rate | $130M | 113.6 | 0.570s | 8 | 1.90s | 0.0000 |

**HU-41 Rocket Launcher** (`HumanM41RocketLauncher`), premium unlock R$ 499

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Match-grade rounds | +12% damage | $562K | 171.9 | 2.160s | 3 | 2.70s | 0.0000 |
| 2 | FREE | Stabiliser | +10% blast radius | $900K | 171.9 | 2.160s | 3 | 2.70s | 0.0000 |
| 3 | FREE | Extended magazine | +1 capacity | $1.44M | 171.9 | 2.160s | 4 | 2.70s | 0.0000 |
| 4 | FREE | Match-grade rounds II | +12% damage | $2.3M | 189.7 | 2.160s | 4 | 2.70s | 0.0000 |
| 5 | FREE | Tuned action | +6% fire rate | $3.69M | 189.7 | 2.038s | 4 | 2.70s | 0.0000 |
| 6 | FREE | Match-grade rounds III | +12% damage | $5.9M | 207.6 | 2.038s | 4 | 2.70s | 0.0000 |
| 7 | FREE | Quick-change kit | -10% reload time | $9.44M | 207.6 | 2.038s | 4 | 2.43s | 0.0000 |
| 8 | FREE | Match-grade rounds IV | +12% damage | $15.1M | 225.5 | 2.038s | 4 | 2.43s | 0.0000 |
| 9 | FREE | Tuned action + mag | +6% fire rate, +1 capacity | $24.2M | 225.5 | 1.922s | 5 | 2.43s | 0.0000 |
| 10 | PREMIUM | Armour-piercing rounds | +18% damage | $38.7M | 252.4 | 1.922s | 5 | 2.43s | 0.0000 |
| 11 | PREMIUM | Tuned action II | +6% fire rate | $61.8M | 252.4 | 1.814s | 5 | 2.43s | 0.0000 |
| 12 | PREMIUM | Armour-piercing rounds II | +18% damage | $99M | 279.4 | 1.814s | 5 | 2.43s | 0.0000 |
| 13 | PREMIUM | Stabiliser II | +10% blast radius | $158M | 279.4 | 1.814s | 5 | 2.43s | 0.0000 |
| 14 | PREMIUM | Extended magazine + quick-change | +1 capacity, -10% reload time | $253M | 279.4 | 1.814s | 6 | 2.19s | 0.0000 |
| 15 | PREMIUM | Armour-piercing rounds III | +18% damage | $405M | 306.3 | 1.814s | 6 | 2.19s | 0.0000 |
| 16 | PREMIUM | CAPSTONE Veteran's edge | +12% damage, +6% fire rate | $649M | 324.2 | 1.711s | 6 | 2.19s | 0.0000 |

##### Kethar

**Rupture SMG** (`KetharRuptureSMG`), premium unlock R$ 199

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Serrated rounds | +12% damage | $25K | 19.9 | 0.081s | 40 | 1.65s | 0.0405 |
| 2 | FREE | Clamped barrel | -15% spread | $40K | 19.9 | 0.081s | 40 | 1.65s | 0.0344 |
| 3 | FREE | Scavenged mag | +4 capacity | $64K | 19.9 | 0.081s | 44 | 1.65s | 0.0344 |
| 4 | FREE | Serrated rounds II | +12% damage | $102K | 22.0 | 0.081s | 44 | 1.65s | 0.0344 |
| 5 | FREE | Blood-forged action | +6% fire rate | $164K | 22.0 | 0.077s | 44 | 1.65s | 0.0344 |
| 6 | FREE | Serrated rounds III | +12% damage | $262K | 24.2 | 0.077s | 44 | 1.65s | 0.0344 |
| 7 | FREE | Raider's grip | -10% reload time | $419K | 24.2 | 0.077s | 44 | 1.48s | 0.0344 |
| 8 | FREE | Serrated rounds IV | +12% damage | $671K | 26.3 | 0.077s | 44 | 1.48s | 0.0344 |
| 9 | FREE | Blood-forged action + mag | +6% fire rate, +4 capacity | $1.07M | 26.3 | 0.072s | 48 | 1.48s | 0.0344 |
| 10 | PREMIUM | Hellfire rounds | +15% damage | $1.72M | 29.0 | 0.072s | 48 | 1.48s | 0.0344 |
| 11 | PREMIUM | Blood-forged action II | +6% fire rate | $2.75M | 29.0 | 0.068s | 48 | 1.48s | 0.0344 |
| 12 | PREMIUM | Hellfire rounds II | +15% damage | $4.4M | 31.6 | 0.068s | 48 | 1.48s | 0.0344 |
| 13 | PREMIUM | Hunter's eye | +0.25x headshot, -10% spread | $7.04M | 31.6 | 0.068s | 48 | 1.48s | 0.0310 |
| 14 | PREMIUM | Scavenged mag + quick-change | +4 capacity, -10% reload time | $11.3M | 31.6 | 0.068s | 52 | 1.34s | 0.0310 |
| 15 | PREMIUM | Hellfire rounds III | +15% damage | $18M | 34.3 | 0.068s | 52 | 1.34s | 0.0310 |
| 16 | PREMIUM | CAPSTONE Dominion's wrath | +12% damage, +6% fire rate | $28.8M | 36.5 | 0.064s | 52 | 1.34s | 0.0310 |

**Dominion Repeater** (`KetharDominionRepeater`), premium unlock R$ 199

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Serrated rounds | +16% damage | $20K | 29.8 | 0.150s | 29 | 1.87s | 0.0162 |
| 2 | FREE | Clamped barrel | -15% spread | $32K | 29.8 | 0.150s | 29 | 1.87s | 0.0138 |
| 3 | FREE | Scavenged mag | +3 capacity | $51.2K | 29.8 | 0.150s | 32 | 1.87s | 0.0138 |
| 4 | FREE | Serrated rounds II | +16% damage | $81.9K | 33.8 | 0.150s | 32 | 1.87s | 0.0138 |
| 5 | FREE | Blood-forged action | +6% fire rate | $131K | 33.8 | 0.142s | 32 | 1.87s | 0.0138 |
| 6 | FREE | Serrated rounds III | +16% damage | $210K | 37.9 | 0.142s | 32 | 1.87s | 0.0138 |
| 7 | FREE | Raider's grip | -10% reload time | $336K | 37.9 | 0.142s | 32 | 1.68s | 0.0138 |
| 8 | FREE | Serrated rounds IV | +16% damage | $537K | 41.9 | 0.142s | 32 | 1.68s | 0.0138 |
| 9 | FREE | Blood-forged action + mag | +6% fire rate, +3 capacity | $859K | 41.9 | 0.133s | 35 | 1.68s | 0.0138 |
| 10 | PREMIUM | Hellfire rounds | +20% damage | $1.37M | 47.0 | 0.133s | 35 | 1.68s | 0.0138 |
| 11 | PREMIUM | Blood-forged action II | +6% fire rate | $2.2M | 47.0 | 0.126s | 35 | 1.68s | 0.0138 |
| 12 | PREMIUM | Hellfire rounds II | +20% damage | $3.52M | 52.1 | 0.126s | 35 | 1.68s | 0.0138 |
| 13 | PREMIUM | Hunter's eye | +0.25x headshot, -10% spread | $5.63M | 52.1 | 0.126s | 35 | 1.68s | 0.0124 |
| 14 | PREMIUM | Scavenged mag + quick-change | +3 capacity, -10% reload time | $9.01M | 52.1 | 0.126s | 38 | 1.51s | 0.0124 |
| 15 | PREMIUM | Hellfire rounds III | +20% damage | $14.4M | 57.2 | 0.126s | 38 | 1.51s | 0.0124 |
| 16 | PREMIUM | CAPSTONE Dominion's wrath | +16% damage, +6% fire rate | $23.1M | 61.3 | 0.119s | 38 | 1.51s | 0.0124 |

**Hellforged Plasma** (`KetharHellforgedPlasma`), premium unlock R$ 149

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Serrated rounds | +12% damage | $7.5K | 58.9 | 0.500s | 7 | 1.65s | 0.0121 |
| 2 | FREE | Clamped barrel | -15% spread | $12K | 58.9 | 0.500s | 7 | 1.65s | 0.0103 |
| 3 | FREE | Scavenged mag | +1 capacity | $19.2K | 58.9 | 0.500s | 8 | 1.65s | 0.0103 |
| 4 | FREE | Serrated rounds II | +12% damage | $30.7K | 65.3 | 0.500s | 8 | 1.65s | 0.0103 |
| 5 | FREE | Blood-forged action | +6% fire rate | $49.2K | 65.3 | 0.472s | 8 | 1.65s | 0.0103 |
| 6 | FREE | Serrated rounds III | +12% damage | $78.6K | 71.7 | 0.472s | 8 | 1.65s | 0.0103 |
| 7 | FREE | Raider's grip | -10% reload time | $126K | 71.7 | 0.472s | 8 | 1.48s | 0.0103 |
| 8 | FREE | Serrated rounds IV | +12% damage | $201K | 78.1 | 0.472s | 8 | 1.48s | 0.0103 |
| 9 | FREE | Blood-forged action + mag | +6% fire rate, +1 capacity | $322K | 78.1 | 0.445s | 9 | 1.48s | 0.0103 |
| 10 | PREMIUM | Hellfire rounds | +18% damage | $515K | 87.4 | 0.445s | 9 | 1.48s | 0.0103 |
| 11 | PREMIUM | Blood-forged action II | +6% fire rate | $825K | 87.4 | 0.420s | 9 | 1.48s | 0.0103 |
| 12 | PREMIUM | Hellfire rounds II | +18% damage | $1.32M | 96.6 | 0.420s | 9 | 1.48s | 0.0103 |
| 13 | PREMIUM | Hunter's eye | +0.25x headshot, -10% spread | $2.11M | 96.6 | 0.420s | 9 | 1.48s | 0.0093 |
| 14 | PREMIUM | Scavenged mag + quick-change | +1 capacity, -10% reload time | $3.38M | 96.6 | 0.420s | 10 | 1.34s | 0.0093 |
| 15 | PREMIUM | Hellfire rounds III | +18% damage | $5.4M | 105.8 | 0.420s | 10 | 1.34s | 0.0093 |
| 16 | PREMIUM | CAPSTONE Dominion's wrath | +12% damage, +6% fire rate | $8.65M | 112.2 | 0.396s | 10 | 1.34s | 0.0093 |

**Ravager Shotgun** (`KetharRavagerShotgun`), premium unlock R$ 299

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Serrated rounds | +11% damage | $50K | 22.6 | 1.062s | 5 | 2.53s | 0.0810 |
| 2 | FREE | Clamped barrel | -15% spread | $80K | 22.6 | 1.062s | 5 | 2.53s | 0.0688 |
| 3 | FREE | Scavenged mag | +1 capacity | $128K | 22.6 | 1.062s | 6 | 2.53s | 0.0688 |
| 4 | FREE | Serrated rounds II | +11% damage | $205K | 24.9 | 1.062s | 6 | 2.53s | 0.0688 |
| 5 | FREE | Blood-forged action | +6% fire rate | $328K | 24.9 | 1.002s | 6 | 2.53s | 0.0688 |
| 6 | FREE | Serrated rounds III | +11% damage | $524K | 27.2 | 1.002s | 6 | 2.53s | 0.0688 |
| 7 | FREE | Raider's grip | -10% reload time | $839K | 27.2 | 1.002s | 6 | 2.28s | 0.0688 |
| 8 | FREE | Serrated rounds IV | +11% damage | $1.34M | 29.6 | 1.002s | 6 | 2.28s | 0.0688 |
| 9 | FREE | Blood-forged action + mag | +6% fire rate, +1 capacity | $2.15M | 29.6 | 0.946s | 7 | 2.28s | 0.0688 |
| 10 | PREMIUM | Hellfire rounds | +17% damage | $3.44M | 33.0 | 0.946s | 7 | 2.28s | 0.0688 |
| 11 | PREMIUM | Blood-forged action II | +6% fire rate | $5.5M | 33.0 | 0.892s | 7 | 2.28s | 0.0688 |
| 12 | PREMIUM | Hellfire rounds II | +17% damage | $8.8M | 36.5 | 0.892s | 7 | 2.28s | 0.0688 |
| 13 | PREMIUM | Hunter's eye | -15% spread, +10% range | $14.1M | 36.5 | 0.892s | 7 | 2.28s | 0.0585 |
| 14 | PREMIUM | Scavenged mag + quick-change | +1 capacity, -10% reload time | $22.5M | 36.5 | 0.892s | 8 | 2.05s | 0.0585 |
| 15 | PREMIUM | Hellfire rounds III | +17% damage | $36M | 39.9 | 0.892s | 8 | 2.05s | 0.0585 |
| 16 | PREMIUM | CAPSTONE Dominion's wrath | +11% damage, +6% fire rate | $57.6M | 42.2 | 0.842s | 8 | 2.05s | 0.0585 |

**Bloodspike Sniper** (`KetharBloodspikeSniper`), premium unlock R$ 399

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Serrated rounds | +12% damage | $100K | 185.4 | 1.750s | 4 | 2.64s | 0.0047 |
| 2 | FREE | Clamped barrel | -15% spread | $160K | 185.4 | 1.750s | 4 | 2.64s | 0.0040 |
| 3 | FREE | Scavenged mag | +1 capacity | $256K | 185.4 | 1.750s | 5 | 2.64s | 0.0040 |
| 4 | FREE | Serrated rounds II | +12% damage | $410K | 204.8 | 1.750s | 5 | 2.64s | 0.0040 |
| 5 | FREE | Blood-forged action | +6% fire rate | $655K | 204.8 | 1.651s | 5 | 2.64s | 0.0040 |
| 6 | FREE | Serrated rounds III | +12% damage | $1.05M | 224.3 | 1.651s | 5 | 2.64s | 0.0040 |
| 7 | FREE | Raider's grip | -10% reload time | $1.68M | 224.3 | 1.651s | 5 | 2.38s | 0.0040 |
| 8 | FREE | Serrated rounds IV | +12% damage | $2.68M | 243.7 | 1.651s | 5 | 2.38s | 0.0040 |
| 9 | FREE | Blood-forged action + mag | +6% fire rate, +1 capacity | $4.29M | 243.7 | 1.557s | 6 | 2.38s | 0.0040 |
| 10 | PREMIUM | Hellfire rounds | +16% damage | $6.87M | 270.9 | 1.557s | 6 | 2.38s | 0.0040 |
| 11 | PREMIUM | Blood-forged action II | +6% fire rate | $11M | 270.9 | 1.469s | 6 | 2.38s | 0.0040 |
| 12 | PREMIUM | Hellfire rounds II | +16% damage | $17.6M | 298.1 | 1.469s | 6 | 2.38s | 0.0040 |
| 13 | PREMIUM | Hunter's eye | +0.1x headshot, -10% spread | $28.1M | 298.1 | 1.469s | 6 | 2.38s | 0.0036 |
| 14 | PREMIUM | Scavenged mag + quick-change | +1 capacity, -10% reload time | $45M | 298.1 | 1.469s | 7 | 2.14s | 0.0036 |
| 15 | PREMIUM | Hellfire rounds III | +16% damage | $72.1M | 325.4 | 1.469s | 7 | 2.14s | 0.0036 |
| 16 | PREMIUM | CAPSTONE Dominion's wrath | +12% damage, +6% fire rate | $115M | 344.8 | 1.386s | 7 | 2.14s | 0.0036 |

**Scrapfire LMG** (`KetharScrapfireLMG`), premium unlock R$ 399

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Serrated rounds | +11% damage | $125K | 35.8 | 0.112s | 81 | 3.96s | 0.0297 |
| 2 | FREE | Clamped barrel | -15% spread | $200K | 35.8 | 0.112s | 81 | 3.96s | 0.0252 |
| 3 | FREE | Scavenged mag | +8 capacity | $320K | 35.8 | 0.112s | 89 | 3.96s | 0.0252 |
| 4 | FREE | Serrated rounds II | +11% damage | $512K | 39.5 | 0.112s | 89 | 3.96s | 0.0252 |
| 5 | FREE | Blood-forged action | +6% fire rate | $819K | 39.5 | 0.106s | 89 | 3.96s | 0.0252 |
| 6 | FREE | Serrated rounds III | +11% damage | $1.31M | 43.1 | 0.106s | 89 | 3.96s | 0.0252 |
| 7 | FREE | Raider's grip | -10% reload time | $2.1M | 43.1 | 0.106s | 89 | 3.56s | 0.0252 |
| 8 | FREE | Serrated rounds IV | +11% damage | $3.36M | 46.8 | 0.106s | 89 | 3.56s | 0.0252 |
| 9 | FREE | Blood-forged action + mag | +6% fire rate, +8 capacity | $5.37M | 46.8 | 0.100s | 97 | 3.56s | 0.0252 |
| 10 | PREMIUM | Hellfire rounds | +16% damage | $8.59M | 51.8 | 0.100s | 97 | 3.56s | 0.0252 |
| 11 | PREMIUM | Blood-forged action II | +6% fire rate | $13.7M | 51.8 | 0.094s | 97 | 3.56s | 0.0252 |
| 12 | PREMIUM | Hellfire rounds II | +16% damage | $22M | 56.8 | 0.094s | 97 | 3.56s | 0.0252 |
| 13 | PREMIUM | Hunter's eye | +0.25x headshot, -10% spread | $35.2M | 56.8 | 0.094s | 97 | 3.56s | 0.0227 |
| 14 | PREMIUM | Scavenged mag + quick-change | +8 capacity, -10% reload time | $56.3M | 56.8 | 0.094s | 105 | 3.21s | 0.0227 |
| 15 | PREMIUM | Hellfire rounds III | +16% damage | $90.1M | 61.8 | 0.094s | 105 | 3.21s | 0.0227 |
| 16 | PREMIUM | CAPSTONE Dominion's wrath | +11% damage, +6% fire rate | $144M | 65.5 | 0.089s | 105 | 3.21s | 0.0227 |

**Scourge Launcher** (`KetharScourgeLauncher`), premium unlock R$ 499

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Serrated rounds | +12% damage | $500K | 81.1 | 1.000s | 5 | 2.86s | 0.0000 |
| 2 | FREE | Clamped barrel | +10% blast radius | $800K | 81.1 | 1.000s | 5 | 2.86s | 0.0000 |
| 3 | FREE | Scavenged mag | +1 capacity | $1.28M | 81.1 | 1.000s | 6 | 2.86s | 0.0000 |
| 4 | FREE | Serrated rounds II | +12% damage | $2.05M | 89.9 | 1.000s | 6 | 2.86s | 0.0000 |
| 5 | FREE | Blood-forged action | +6% fire rate | $3.28M | 89.9 | 0.943s | 6 | 2.86s | 0.0000 |
| 6 | FREE | Serrated rounds III | +12% damage | $5.24M | 98.8 | 0.943s | 6 | 2.86s | 0.0000 |
| 7 | FREE | Raider's grip | -10% reload time | $8.39M | 98.8 | 0.943s | 6 | 2.57s | 0.0000 |
| 8 | FREE | Serrated rounds IV | +12% damage | $13.4M | 107.6 | 0.943s | 6 | 2.57s | 0.0000 |
| 9 | FREE | Blood-forged action + mag | +6% fire rate, +1 capacity | $21.5M | 107.6 | 0.890s | 7 | 2.57s | 0.0000 |
| 10 | PREMIUM | Hellfire rounds | +18% damage | $34.4M | 120.2 | 0.890s | 7 | 2.57s | 0.0000 |
| 11 | PREMIUM | Blood-forged action II | +6% fire rate | $55M | 120.2 | 0.840s | 7 | 2.57s | 0.0000 |
| 12 | PREMIUM | Hellfire rounds II | +18% damage | $88M | 132.9 | 0.840s | 7 | 2.57s | 0.0000 |
| 13 | PREMIUM | Clamped barrel II | +10% blast radius | $141M | 132.9 | 0.840s | 7 | 2.57s | 0.0000 |
| 14 | PREMIUM | Scavenged mag + quick-change | +1 capacity, -10% reload time | $225M | 132.9 | 0.840s | 8 | 2.32s | 0.0000 |
| 15 | PREMIUM | Hellfire rounds III | +18% damage | $360M | 145.5 | 0.840s | 8 | 2.32s | 0.0000 |
| 16 | PREMIUM | CAPSTONE Dominion's wrath | +12% damage, +6% fire rate | $576M | 154.4 | 0.792s | 8 | 2.32s | 0.0000 |

**Crimson Annihilator** (`KetharCrimsonAnnihilator`), premium unlock R$ 499

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Serrated rounds | +9% damage | $625K | 259.3 | 3.000s | 2 | 3.30s | 0.0000 |
| 2 | FREE | Clamped barrel | +10% blast radius | $1M | 259.3 | 3.000s | 2 | 3.30s | 0.0000 |
| 3 | FREE | Scavenged mag | +1 capacity | $1.6M | 259.3 | 3.000s | 3 | 3.30s | 0.0000 |
| 4 | FREE | Serrated rounds II | +9% damage | $2.56M | 281.0 | 3.000s | 3 | 3.30s | 0.0000 |
| 5 | FREE | Blood-forged action | +6% fire rate | $4.1M | 281.0 | 2.830s | 3 | 3.30s | 0.0000 |
| 6 | FREE | Serrated rounds III | +9% damage | $6.55M | 302.6 | 2.830s | 3 | 3.30s | 0.0000 |
| 7 | FREE | Raider's grip | -10% reload time | $10.5M | 302.6 | 2.830s | 3 | 2.97s | 0.0000 |
| 8 | FREE | Serrated rounds IV | +9% damage | $16.8M | 324.2 | 2.830s | 3 | 2.97s | 0.0000 |
| 9 | FREE | Blood-forged action + mag | +6% fire rate, +1 capacity | $26.8M | 324.2 | 2.670s | 4 | 2.97s | 0.0000 |
| 10 | PREMIUM | Hellfire rounds | +16% damage | $42.9M | 363.0 | 2.670s | 4 | 2.97s | 0.0000 |
| 11 | PREMIUM | Blood-forged action II | +6% fire rate | $68.7M | 363.0 | 2.519s | 4 | 2.97s | 0.0000 |
| 12 | PREMIUM | Hellfire rounds II | +16% damage | $110M | 401.7 | 2.519s | 4 | 2.97s | 0.0000 |
| 13 | PREMIUM | Clamped barrel II | +10% blast radius | $176M | 401.7 | 2.519s | 4 | 2.97s | 0.0000 |
| 14 | PREMIUM | Scavenged mag + quick-change | +1 capacity, -10% reload time | $281M | 401.7 | 2.519s | 5 | 2.67s | 0.0000 |
| 15 | PREMIUM | Hellfire rounds III | +16% damage | $450M | 440.5 | 2.519s | 5 | 2.67s | 0.0000 |
| 16 | PREMIUM | CAPSTONE Dominion's wrath | +9% damage, +6% fire rate | $721M | 462.1 | 2.376s | 5 | 2.67s | 0.0000 |

**Energy Mace** (`KetharEnergyMace`), premium unlock R$ 499

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Swing time | Reach | Lunge |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Brutal edge | +16% damage | $500K | 80.3 | 0.750s | 11 | 28 |
| 2 | FREE | Charge stride | +15% lunge | $800K | 80.3 | 0.750s | 11 | 32 |
| 3 | FREE | Long haft | +1 reach | $1.28M | 80.3 | 0.750s | 12 | 32 |
| 4 | FREE | Brutal edge II | +16% damage | $2.05M | 91.6 | 0.750s | 12 | 32 |
| 5 | FREE | Frenzy | +6% swing speed | $3.28M | 91.6 | 0.708s | 12 | 32 |
| 6 | FREE | Brutal edge III | +16% damage | $5.24M | 102.9 | 0.708s | 12 | 32 |
| 7 | FREE | Charge stride II | +15% lunge | $8.39M | 102.9 | 0.708s | 12 | 37 |
| 8 | FREE | Brutal edge IV | +16% damage | $13.4M | 114.3 | 0.708s | 12 | 37 |
| 9 | FREE | Frenzy II | +6% swing speed | $21.5M | 114.3 | 0.667s | 12 | 37 |
| 10 | PREMIUM | Molten edge | +21% damage | $34.4M | 129.0 | 0.667s | 12 | 37 |
| 11 | PREMIUM | Frenzy III | +6% swing speed | $55M | 129.0 | 0.630s | 12 | 37 |
| 12 | PREMIUM | Molten edge II | +21% damage | $88M | 143.7 | 0.630s | 12 | 37 |
| 13 | PREMIUM | Long haft II | +1 reach | $141M | 143.7 | 0.630s | 13 | 37 |
| 14 | PREMIUM | Charge stride III | +15% lunge | $225M | 143.7 | 0.630s | 13 | 43 |
| 15 | PREMIUM | Molten edge III | +21% damage | $360M | 158.4 | 0.630s | 13 | 43 |
| 16 | PREMIUM | CAPSTONE Dominion's wrath | +16% damage, +6% swing speed | $576M | 169.7 | 0.594s | 13 | 43 |

##### Veydran

**Plasma Pistol** (`VeydranPlasmaPistol`), premium unlock R$ 149

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Plasma intensifier | +14% damage | $7.5K | 30.5 | 0.255s | 12 | 1.50s | 0.0045 |
| 2 | FREE | Focusing lens | -15% spread | $12K | 30.5 | 0.255s | 12 | 1.50s | 0.0038 |
| 3 | FREE | Expanded cell | +1 capacity | $19.2K | 30.5 | 0.255s | 13 | 1.50s | 0.0038 |
| 4 | FREE | Plasma intensifier II | +14% damage | $30.7K | 34.3 | 0.255s | 13 | 1.50s | 0.0038 |
| 5 | FREE | Pulse accelerator | +6% fire rate | $49.2K | 34.3 | 0.241s | 13 | 1.50s | 0.0038 |
| 6 | FREE | Plasma intensifier III | +14% damage | $78.6K | 38.2 | 0.241s | 13 | 1.50s | 0.0038 |
| 7 | FREE | Rapid recharge | -10% reload time | $126K | 38.2 | 0.241s | 13 | 1.35s | 0.0038 |
| 8 | FREE | Plasma intensifier IV | +14% damage | $201K | 42.0 | 0.241s | 13 | 1.35s | 0.0038 |
| 9 | FREE | Pulse accelerator + mag | +6% fire rate, +1 capacity | $322K | 42.0 | 0.227s | 14 | 1.35s | 0.0038 |
| 10 | PREMIUM | Ascendant core | +19% damage | $515K | 47.2 | 0.227s | 14 | 1.35s | 0.0038 |
| 11 | PREMIUM | Pulse accelerator II | +6% fire rate | $825K | 47.2 | 0.214s | 14 | 1.35s | 0.0038 |
| 12 | PREMIUM | Ascendant core II | +19% damage | $1.32M | 52.3 | 0.214s | 14 | 1.35s | 0.0038 |
| 13 | PREMIUM | Ascendant sight | +0.25x headshot, -10% spread | $2.11M | 52.3 | 0.214s | 14 | 1.35s | 0.0034 |
| 14 | PREMIUM | Expanded cell + quick-change | +1 capacity, -10% reload time | $3.38M | 52.3 | 0.214s | 15 | 1.22s | 0.0034 |
| 15 | PREMIUM | Ascendant core III | +19% damage | $5.4M | 57.5 | 0.214s | 15 | 1.22s | 0.0034 |
| 16 | PREMIUM | CAPSTONE Ascendancy | +14% damage, +6% fire rate | $8.65M | 61.4 | 0.202s | 15 | 1.22s | 0.0034 |

**Plasma SMG** (`VeydranPlasmaSMG`), premium unlock R$ 199

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Plasma intensifier | +12% damage | $25K | 11.7 | 0.055s | 44 | 1.50s | 0.0270 |
| 2 | FREE | Focusing lens | -15% spread | $40K | 11.7 | 0.055s | 44 | 1.50s | 0.0229 |
| 3 | FREE | Expanded cell | +4 capacity | $64K | 11.7 | 0.055s | 48 | 1.50s | 0.0229 |
| 4 | FREE | Plasma intensifier II | +12% damage | $102K | 13.0 | 0.055s | 48 | 1.50s | 0.0229 |
| 5 | FREE | Pulse accelerator | +6% fire rate | $164K | 13.0 | 0.052s | 48 | 1.50s | 0.0229 |
| 6 | FREE | Plasma intensifier III | +12% damage | $262K | 14.2 | 0.052s | 48 | 1.50s | 0.0229 |
| 7 | FREE | Rapid recharge | -10% reload time | $419K | 14.2 | 0.052s | 48 | 1.35s | 0.0229 |
| 8 | FREE | Plasma intensifier IV | +12% damage | $671K | 15.5 | 0.052s | 48 | 1.35s | 0.0229 |
| 9 | FREE | Pulse accelerator + mag | +6% fire rate, +4 capacity | $1.07M | 15.5 | 0.049s | 52 | 1.35s | 0.0229 |
| 10 | PREMIUM | Ascendant core | +15% damage | $1.72M | 17.1 | 0.049s | 52 | 1.35s | 0.0229 |
| 11 | PREMIUM | Pulse accelerator II | +6% fire rate | $2.75M | 17.1 | 0.046s | 52 | 1.35s | 0.0229 |
| 12 | PREMIUM | Ascendant core II | +15% damage | $4.4M | 18.6 | 0.046s | 52 | 1.35s | 0.0229 |
| 13 | PREMIUM | Ascendant sight | +0.25x headshot, -10% spread | $7.04M | 18.6 | 0.046s | 52 | 1.35s | 0.0207 |
| 14 | PREMIUM | Expanded cell + quick-change | +4 capacity, -10% reload time | $11.3M | 18.6 | 0.046s | 56 | 1.22s | 0.0207 |
| 15 | PREMIUM | Ascendant core III | +15% damage | $18M | 20.2 | 0.046s | 56 | 1.22s | 0.0207 |
| 16 | PREMIUM | CAPSTONE Ascendancy | +12% damage, +6% fire rate | $28.8M | 21.4 | 0.044s | 56 | 1.22s | 0.0207 |

**Plasma Rifle** (`VeydranPlasmaRifle`), premium unlock R$ 199

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Plasma intensifier | +14% damage | $20K | 18.6 | 0.102s | 32 | 1.70s | 0.0108 |
| 2 | FREE | Focusing lens | -15% spread | $32K | 18.6 | 0.102s | 32 | 1.70s | 0.0092 |
| 3 | FREE | Expanded cell | +3 capacity | $51.2K | 18.6 | 0.102s | 35 | 1.70s | 0.0092 |
| 4 | FREE | Plasma intensifier II | +14% damage | $81.9K | 21.0 | 0.102s | 35 | 1.70s | 0.0092 |
| 5 | FREE | Pulse accelerator | +6% fire rate | $131K | 21.0 | 0.096s | 35 | 1.70s | 0.0092 |
| 6 | FREE | Plasma intensifier III | +14% damage | $210K | 23.3 | 0.096s | 35 | 1.70s | 0.0092 |
| 7 | FREE | Rapid recharge | -10% reload time | $336K | 23.3 | 0.096s | 35 | 1.53s | 0.0092 |
| 8 | FREE | Plasma intensifier IV | +14% damage | $537K | 25.6 | 0.096s | 35 | 1.53s | 0.0092 |
| 9 | FREE | Pulse accelerator + mag | +6% fire rate, +3 capacity | $859K | 25.6 | 0.091s | 38 | 1.53s | 0.0092 |
| 10 | PREMIUM | Ascendant core | +19% damage | $1.37M | 28.8 | 0.091s | 38 | 1.53s | 0.0092 |
| 11 | PREMIUM | Pulse accelerator II | +6% fire rate | $2.2M | 28.8 | 0.086s | 38 | 1.53s | 0.0092 |
| 12 | PREMIUM | Ascendant core II | +19% damage | $3.52M | 31.9 | 0.086s | 38 | 1.53s | 0.0092 |
| 13 | PREMIUM | Ascendant sight | +0.25x headshot, -10% spread | $5.63M | 31.9 | 0.086s | 38 | 1.53s | 0.0083 |
| 14 | PREMIUM | Expanded cell + quick-change | +3 capacity, -10% reload time | $9.01M | 31.9 | 0.086s | 41 | 1.38s | 0.0083 |
| 15 | PREMIUM | Ascendant core III | +19% damage | $14.4M | 35.1 | 0.086s | 41 | 1.38s | 0.0083 |
| 16 | PREMIUM | CAPSTONE Ascendancy | +14% damage, +6% fire rate | $23.1M | 37.4 | 0.081s | 41 | 1.38s | 0.0083 |

**Crystal Rifle** (`VeydranCrystalRifle`), premium unlock R$ 199

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Plasma intensifier | +15% damage | $20K | 16.2 | 0.306s | 12 | 1.80s | 0.0063 |
| 2 | FREE | Focusing lens | -15% spread | $32K | 16.2 | 0.306s | 12 | 1.80s | 0.0054 |
| 3 | FREE | Expanded cell | +1 capacity | $51.2K | 16.2 | 0.306s | 13 | 1.80s | 0.0054 |
| 4 | FREE | Plasma intensifier II | +15% damage | $81.9K | 18.2 | 0.306s | 13 | 1.80s | 0.0054 |
| 5 | FREE | Pulse accelerator | +6% fire rate | $131K | 18.2 | 0.289s | 13 | 1.80s | 0.0054 |
| 6 | FREE | Plasma intensifier III | +15% damage | $210K | 20.3 | 0.289s | 13 | 1.80s | 0.0054 |
| 7 | FREE | Rapid recharge | -10% reload time | $336K | 20.3 | 0.289s | 13 | 1.62s | 0.0054 |
| 8 | FREE | Plasma intensifier IV | +15% damage | $537K | 22.4 | 0.289s | 13 | 1.62s | 0.0054 |
| 9 | FREE | Pulse accelerator + mag | +6% fire rate, +1 capacity | $859K | 22.4 | 0.272s | 14 | 1.62s | 0.0054 |
| 10 | PREMIUM | Ascendant core | +20% damage | $1.37M | 25.2 | 0.272s | 14 | 1.62s | 0.0054 |
| 11 | PREMIUM | Pulse accelerator II | +6% fire rate | $2.2M | 25.2 | 0.257s | 14 | 1.62s | 0.0054 |
| 12 | PREMIUM | Ascendant core II | +20% damage | $3.52M | 28.0 | 0.257s | 14 | 1.62s | 0.0054 |
| 13 | PREMIUM | Ascendant sight | +0.25x headshot, -10% spread | $5.63M | 28.0 | 0.257s | 14 | 1.62s | 0.0048 |
| 14 | PREMIUM | Expanded cell + quick-change | +1 capacity, -10% reload time | $9.01M | 28.0 | 0.257s | 15 | 1.46s | 0.0048 |
| 15 | PREMIUM | Ascendant core III | +20% damage | $14.4M | 30.8 | 0.257s | 15 | 1.46s | 0.0048 |
| 16 | PREMIUM | CAPSTONE Ascendancy | +15% damage, +6% fire rate | $23.1M | 32.8 | 0.242s | 15 | 1.46s | 0.0048 |

**Trace Rifle** (`VeydranTraceRifle`), premium unlock R$ 399

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Plasma intensifier | +13% damage | $125K | 6.1 | 0.034s | 90 | 2.20s | 0.0027 |
| 2 | FREE | Focusing lens | -15% spread | $200K | 6.1 | 0.034s | 90 | 2.20s | 0.0023 |
| 3 | FREE | Expanded cell | +9 capacity | $320K | 6.1 | 0.034s | 99 | 2.20s | 0.0023 |
| 4 | FREE | Plasma intensifier II | +13% damage | $512K | 6.8 | 0.034s | 99 | 2.20s | 0.0023 |
| 5 | FREE | Pulse accelerator | +6% fire rate | $819K | 6.8 | 0.032s | 99 | 2.20s | 0.0023 |
| 6 | FREE | Plasma intensifier III | +13% damage | $1.31M | 7.6 | 0.032s | 99 | 2.20s | 0.0023 |
| 7 | FREE | Rapid recharge | -10% reload time | $2.1M | 7.6 | 0.032s | 99 | 1.98s | 0.0023 |
| 8 | FREE | Plasma intensifier IV | +13% damage | $3.36M | 8.3 | 0.032s | 99 | 1.98s | 0.0023 |
| 9 | FREE | Pulse accelerator + mag | +6% fire rate, +9 capacity | $5.37M | 8.3 | 0.030s | 108 | 1.98s | 0.0023 |
| 10 | PREMIUM | Ascendant core | +18% damage | $8.59M | 9.3 | 0.030s | 108 | 1.98s | 0.0023 |
| 11 | PREMIUM | Pulse accelerator II | +6% fire rate | $13.7M | 9.3 | 0.029s | 108 | 1.98s | 0.0023 |
| 12 | PREMIUM | Ascendant core II | +18% damage | $22M | 10.3 | 0.029s | 108 | 1.98s | 0.0023 |
| 13 | PREMIUM | Ascendant sight | +0.25x headshot, -10% spread | $35.2M | 10.3 | 0.029s | 108 | 1.98s | 0.0021 |
| 14 | PREMIUM | Expanded cell + quick-change | +9 capacity, -10% reload time | $56.3M | 10.3 | 0.029s | 117 | 1.78s | 0.0021 |
| 15 | PREMIUM | Ascendant core III | +18% damage | $90.1M | 11.3 | 0.029s | 117 | 1.78s | 0.0021 |
| 16 | PREMIUM | CAPSTONE Ascendancy | +13% damage, +6% fire rate | $144M | 12.0 | 0.027s | 117 | 1.78s | 0.0021 |

**Crystal Shotgun** (`VeydranCrystalShotgun`), premium unlock R$ 299

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Plasma intensifier | +9% damage | $50K | 14.4 | 0.722s | 6 | 2.30s | 0.0450 |
| 2 | FREE | Focusing lens | -15% spread | $80K | 14.4 | 0.722s | 6 | 2.30s | 0.0383 |
| 3 | FREE | Expanded cell | +1 capacity | $128K | 14.4 | 0.722s | 7 | 2.30s | 0.0383 |
| 4 | FREE | Plasma intensifier II | +9% damage | $205K | 15.5 | 0.722s | 7 | 2.30s | 0.0383 |
| 5 | FREE | Pulse accelerator | +6% fire rate | $328K | 15.5 | 0.682s | 7 | 2.30s | 0.0383 |
| 6 | FREE | Plasma intensifier III | +9% damage | $524K | 16.7 | 0.682s | 7 | 2.30s | 0.0383 |
| 7 | FREE | Rapid recharge | -10% reload time | $839K | 16.7 | 0.682s | 7 | 2.07s | 0.0383 |
| 8 | FREE | Plasma intensifier IV | +9% damage | $1.34M | 17.9 | 0.682s | 7 | 2.07s | 0.0383 |
| 9 | FREE | Pulse accelerator + mag | +6% fire rate, +1 capacity | $2.15M | 17.9 | 0.643s | 8 | 2.07s | 0.0383 |
| 10 | PREMIUM | Ascendant core | +17% damage | $3.44M | 20.1 | 0.643s | 8 | 2.07s | 0.0383 |
| 11 | PREMIUM | Pulse accelerator II | +6% fire rate | $5.5M | 20.1 | 0.607s | 8 | 2.07s | 0.0383 |
| 12 | PREMIUM | Ascendant core II | +17% damage | $8.8M | 22.4 | 0.607s | 8 | 2.07s | 0.0383 |
| 13 | PREMIUM | Ascendant sight | -15% spread, +10% range | $14.1M | 22.4 | 0.607s | 8 | 2.07s | 0.0325 |
| 14 | PREMIUM | Expanded cell + quick-change | +1 capacity, -10% reload time | $22.5M | 22.4 | 0.607s | 9 | 1.86s | 0.0325 |
| 15 | PREMIUM | Ascendant core III | +17% damage | $36M | 24.6 | 0.607s | 9 | 1.86s | 0.0325 |
| 16 | PREMIUM | CAPSTONE Ascendancy | +9% damage, +6% fire rate | $57.6M | 25.8 | 0.572s | 9 | 1.86s | 0.0325 |

**Beam Sniper** (`VeydranBeamSniper`), premium unlock R$ 399

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Plasma intensifier | +12% damage | $100K | 125.9 | 1.190s | 4 | 2.40s | 0.0000 |
| 2 | FREE | Focusing lens | -15% spread | $160K | 125.9 | 1.190s | 4 | 2.40s | 0.0000 |
| 3 | FREE | Expanded cell | +1 capacity | $256K | 125.9 | 1.190s | 5 | 2.40s | 0.0000 |
| 4 | FREE | Plasma intensifier II | +12% damage | $410K | 139.3 | 1.190s | 5 | 2.40s | 0.0000 |
| 5 | FREE | Pulse accelerator | +6% fire rate | $655K | 139.3 | 1.123s | 5 | 2.40s | 0.0000 |
| 6 | FREE | Plasma intensifier III | +12% damage | $1.05M | 152.7 | 1.123s | 5 | 2.40s | 0.0000 |
| 7 | FREE | Rapid recharge | -10% reload time | $1.68M | 152.7 | 1.123s | 5 | 2.16s | 0.0000 |
| 8 | FREE | Plasma intensifier IV | +12% damage | $2.68M | 166.1 | 1.123s | 5 | 2.16s | 0.0000 |
| 9 | FREE | Pulse accelerator + mag | +6% fire rate, +1 capacity | $4.29M | 166.1 | 1.059s | 6 | 2.16s | 0.0000 |
| 10 | PREMIUM | Ascendant core | +17% damage | $6.87M | 185.6 | 1.059s | 6 | 2.16s | 0.0000 |
| 11 | PREMIUM | Pulse accelerator II | +6% fire rate | $11M | 185.6 | 0.999s | 6 | 2.16s | 0.0000 |
| 12 | PREMIUM | Ascendant core II | +17% damage | $17.6M | 205.2 | 0.999s | 6 | 2.16s | 0.0000 |
| 13 | PREMIUM | Ascendant sight | +0.1x headshot, -10% spread | $28.1M | 205.2 | 0.999s | 6 | 2.16s | 0.0000 |
| 14 | PREMIUM | Expanded cell + quick-change | +1 capacity, -10% reload time | $45M | 205.2 | 0.999s | 7 | 1.94s | 0.0000 |
| 15 | PREMIUM | Ascendant core III | +17% damage | $72.1M | 224.8 | 0.999s | 7 | 1.94s | 0.0000 |
| 16 | PREMIUM | CAPSTONE Ascendancy | +12% damage, +6% fire rate | $115M | 238.2 | 0.943s | 7 | 1.94s | 0.0000 |

**Plasma Launcher** (`VeydranPlasmaLauncher`), premium unlock R$ 499

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | FREE | Plasma intensifier | +10% damage | $500K | 68.7 | 0.680s | 4 | 2.60s | 0.0000 |
| 2 | FREE | Focusing lens | +10% blast radius | $800K | 68.7 | 0.680s | 4 | 2.60s | 0.0000 |
| 3 | FREE | Expanded cell | +1 capacity | $1.28M | 68.7 | 0.680s | 5 | 2.60s | 0.0000 |
| 4 | FREE | Plasma intensifier II | +10% damage | $2.05M | 74.9 | 0.680s | 5 | 2.60s | 0.0000 |
| 5 | FREE | Pulse accelerator | +6% fire rate | $3.28M | 74.9 | 0.642s | 5 | 2.60s | 0.0000 |
| 6 | FREE | Plasma intensifier III | +10% damage | $5.24M | 81.0 | 0.642s | 5 | 2.60s | 0.0000 |
| 7 | FREE | Rapid recharge | -10% reload time | $8.39M | 81.0 | 0.642s | 5 | 2.34s | 0.0000 |
| 8 | FREE | Plasma intensifier IV | +10% damage | $13.4M | 87.1 | 0.642s | 5 | 2.34s | 0.0000 |
| 9 | FREE | Pulse accelerator + mag | +6% fire rate, +1 capacity | $21.5M | 87.1 | 0.605s | 6 | 2.34s | 0.0000 |
| 10 | PREMIUM | Ascendant core | +16% damage | $34.4M | 97.0 | 0.605s | 6 | 2.34s | 0.0000 |
| 11 | PREMIUM | Pulse accelerator II | +6% fire rate | $55M | 97.0 | 0.571s | 6 | 2.34s | 0.0000 |
| 12 | PREMIUM | Ascendant core II | +16% damage | $88M | 106.8 | 0.571s | 6 | 2.34s | 0.0000 |
| 13 | PREMIUM | Focusing lens II | +10% blast radius | $141M | 106.8 | 0.571s | 6 | 2.34s | 0.0000 |
| 14 | PREMIUM | Expanded cell + quick-change | +1 capacity, -10% reload time | $225M | 106.8 | 0.571s | 7 | 2.11s | 0.0000 |
| 15 | PREMIUM | Ascendant core III | +16% damage | $360M | 116.6 | 0.571s | 7 | 2.11s | 0.0000 |
| 16 | PREMIUM | CAPSTONE Ascendancy | +10% damage, +6% fire rate | $576M | 122.8 | 0.539s | 7 | 2.11s | 0.0000 |

**Gravity Hammer** (`VeydranGravityHammer`), premium unlock R$ 499

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Swing time | Reach | Lunge |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Field amplifier | +16% damage | $500K | 115.1 | 1.050s | 13 | 22 |
| 2 | FREE | Phase stride | +15% lunge | $800K | 115.1 | 1.050s | 13 | 25 |
| 3 | FREE | Extended field | +1 reach | $1.28M | 115.1 | 1.050s | 14 | 25 |
| 4 | FREE | Field amplifier II | +16% damage | $2.05M | 131.3 | 1.050s | 14 | 25 |
| 5 | FREE | Harmonic swing | +6% swing speed | $3.28M | 131.3 | 0.991s | 14 | 25 |
| 6 | FREE | Field amplifier III | +16% damage | $5.24M | 147.6 | 0.991s | 14 | 25 |
| 7 | FREE | Phase stride II | +15% lunge | $8.39M | 147.6 | 0.991s | 14 | 29 |
| 8 | FREE | Field amplifier IV | +16% damage | $13.4M | 163.8 | 0.991s | 14 | 29 |
| 9 | FREE | Harmonic swing II | +6% swing speed | $21.5M | 163.8 | 0.934s | 14 | 29 |
| 10 | PREMIUM | Singularity field | +21% damage | $34.4M | 184.8 | 0.934s | 14 | 29 |
| 11 | PREMIUM | Harmonic swing III | +6% swing speed | $55M | 184.8 | 0.882s | 14 | 29 |
| 12 | PREMIUM | Singularity field II | +21% damage | $88M | 205.9 | 0.882s | 14 | 29 |
| 13 | PREMIUM | Extended field II | +1 reach | $141M | 205.9 | 0.882s | 15 | 29 |
| 14 | PREMIUM | Phase stride III | +15% lunge | $225M | 205.9 | 0.882s | 15 | 33 |
| 15 | PREMIUM | Singularity field III | +21% damage | $360M | 227.0 | 0.882s | 15 | 33 |
| 16 | PREMIUM | CAPSTONE Ascendancy | +16% damage, +6% swing speed | $576M | 243.2 | 0.832s | 15 | 33 |

**Energy Blade** (`VeydranEnergyBlade`), premium unlock R$ 499

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Swing time | Reach | Lunge |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Field amplifier | +16% damage | $500K | 65.8 | 0.600s | 11 | 40 |
| 2 | FREE | Phase stride | +15% lunge | $800K | 65.8 | 0.600s | 11 | 46 |
| 3 | FREE | Extended field | +1 reach | $1.28M | 65.8 | 0.600s | 12 | 46 |
| 4 | FREE | Field amplifier II | +16% damage | $2.05M | 75.0 | 0.600s | 12 | 46 |
| 5 | FREE | Harmonic swing | +6% swing speed | $3.28M | 75.0 | 0.566s | 12 | 46 |
| 6 | FREE | Field amplifier III | +16% damage | $5.24M | 84.3 | 0.566s | 12 | 46 |
| 7 | FREE | Phase stride II | +15% lunge | $8.39M | 84.3 | 0.566s | 12 | 53 |
| 8 | FREE | Field amplifier IV | +16% damage | $13.4M | 93.6 | 0.566s | 12 | 53 |
| 9 | FREE | Harmonic swing II | +6% swing speed | $21.5M | 93.6 | 0.534s | 12 | 53 |
| 10 | PREMIUM | Singularity field | +21% damage | $34.4M | 105.6 | 0.534s | 12 | 53 |
| 11 | PREMIUM | Harmonic swing III | +6% swing speed | $55M | 105.6 | 0.504s | 12 | 53 |
| 12 | PREMIUM | Singularity field II | +21% damage | $88M | 117.6 | 0.504s | 12 | 53 |
| 13 | PREMIUM | Extended field II | +1 reach | $141M | 117.6 | 0.504s | 13 | 53 |
| 14 | PREMIUM | Phase stride III | +15% lunge | $225M | 117.6 | 0.504s | 13 | 61 |
| 15 | PREMIUM | Singularity field III | +21% damage | $360M | 129.7 | 0.504s | 13 | 61 |
| 16 | PREMIUM | CAPSTONE Ascendancy | +16% damage, +6% swing speed | $576M | 138.9 | 0.475s | 13 | 61 |

## 4. Axiom Collective arsenal: Phase 3 plan (revision 3, for review)

> **2026-12-12 change from section 5:** the A-22 Laser Pistol becomes free to unlock as Axiom's
> default weapon (it was $15K). Its upgrade costs below stay the same (`UpgradeBase = 15000`).
> The rest of this section is unchanged.
>
> **Section R (2026-12-12) proposes revising these stats too** (Axiom: smaller magazines, hard-light
> damage type, shields). They stay as they are until R is approved.

Status: direction approved 2026-12-11 with corrections (below). **Not implemented yet:** no code, Config, UI, save, monetisation or git changes have been made. Implementation starts only after you approve this revision. Git: checkpoint `18291ba` on `level0-buildings`, work branch `axiom-arsenal` (created 2026-12-11, no code changes on it yet).
Models: `blender/axiom_meshy/` (Phase 2, done).

### Revision 3 (2026-12-11): your two decisions

1. **Sniper and Blade trimmed to Terran Lv 10 at Axiom Lv 9**, Lv 16 target unchanged (Terran Lv 20 x1.05). Their free-level damage steps are smaller and their premium damage steps larger; names, order and the other stats are unchanged.
   - Coherence Sniper: Lv 9 sustained 117 (= Longshot Lv 10, 117), Lv 16 190 (target 191). Damage steps: free +19% / +23%, premium +28%. Body damage Lv 9 216 (was 227), Lv 16 317 (was 320).
   - Solstice Blade: Lv 9 sustained 173 (Breacher Lv 10, 176), Lv 16 288 (target 286, +0.9%). Damage steps: free +10% / +13%, premium +18%. Swing damage Lv 9 130, Lv 16 191.
   - Consequence: for these two weapons the premium levels now carry more of the power (Sniper Lv 9 -> 16 is +63% DPS, Blade +66%; the other weapons +42% to +66%).
2. **The Coherence Sniper ignores Disruption completely** (body shots and headshots). Its headshot table below is final whether the target is disrupted or not.
3. **New, for your approval: Disruption one-shot guard (all weapons).** Excluding only the sniper is not enough: with Disruption, a Lv 16 Annihilator direct hit (990) would one-shot Mjolnir armour and a point-blank Rupture Shotgun with all 10 pellets on the head (693) would one-shot Vibranium. The guard: **the Disruption bonus on one trigger pull is limited so that the pull can't kill a target that it would not have killed without Disruption.** In code: bonus = min(bonus, max(0, target max health - 1 - damage of the pull without Disruption)). Disruption still adds its full +10-25% to sustained fire (rifles, SMG, pistol, Disruptor and Blade hits are far below any armoured player's health); it simply never creates a one-shot, against any armour tier. Per-weapon worst cases at Lv 16 (from full health):

| Weapon (Lv 16) | Worst single trigger pull on a player | Damage | One-shots up to | With Disruption +25% | One-shots up to |
|---|---|---:|---|---:|---|
| A-22 Laser Pistol | headshot | 119 | No Armour (all levels) | 149 | Leather up to armour Lv 9 |
| A-71 Particle Rifle | headshot | 82 | none | 103 | No Armour (all levels) |
| A-91 Convergence SMG | headshot | 54 | none | 68 | none |
| A-63 Rupture Shotgun | all 10 pellets on the head, point blank | 554 | Obsidian up to armour Lv 2 | 693 | Vibranium up to armour Lv 1 |
| A-150 Coherence Sniper | headshot (body shots capped at 90% of max health) | 697 | Vibranium up to armour Lv 1 | ignores Disruption | (same) |
| A-180 Annihilator RPG | direct hit + its own blast (60%), no headshot bonus | 792 | Vibranium up to armour Lv 3 | 990 | Mjolnir up to armour Lv 1 |
| A-54 Disruptor | direct hit + its own blast (60%), no headshot bonus | 198 | Iron up to armour Lv 0 | 247 | Gold up to armour Lv 0 |
| A-80 Solstice Blade | one swing | 191 | Iron up to armour Lv 0 | 239 | Iron up to armour Lv 5 |
| *Existing Terran, for comparison* | | | | | |
| TD Longshot Lv 20 | headshot | 646 | Vibranium up to armour Lv 0 | (no Disruption) | |
| TD Bastion Lv 20 | direct headshot + blast (today's code gives splash weapons x2 on the head) | 1414 | Energy Shield up to armour Lv 1 | (no Disruption) | |
| TD Hammer Lv 20 | all 8 pellets on the head | 598 | Obsidian up to armour Lv 4 | (no Disruption) | |

   With the guard, the "With Disruption" column can never one-shot more than the column before it. Two side notes:
   - Today's code doubles damage on **any** direct head hit except melee, rockets included (the Bastion row). The Axiom Annihilator and Disruptor get `Headshot = 1` (no head bonus), as section A already lists. The Terran Bastion keeps today's behaviour.
   - Without Disruption, the Annihilator (792) and a perfect point-blank shotgun blast (554) one-shot some heavy tiers. Both are about at their Terran counterparts' Lv 20 ceilings (Bastion 1,414 with its head bonus, Hammer 598), so I left them; say if you want them lower.

### Revision 2: approved decisions and corrections (2026-12-11)

**Approved by you**
- All eight weapons, their cash prices, identities, upgrade names and mechanics, each with its own 16 levels and Lv 16 capstone.
- Levels 1-9: in-game cash, for every Axiom player. Levels 10-16: the weapon's permanent Game Pass **plus** cash for each level.
- Eight Game Passes at the listed Robux prices, plus the R$ 1,799 Axiom Arsenal bundle. The bundle counts as owning all eight weapon passes. Roblox stays the source of truth: ownership is never stored as a trusted save value. Pass ids stay placeholders (0) until you create the passes; I create and publish nothing.
- Disruption, per-weapon headshot multipliers, per-weapon recoil and non-damage stat progression. Annihilator stays at 220 base damage, Solstice Blade at 85.

**Corrections made in this revision**
1. **Upgrade cost formula reconciled.** The tables in revision 1 charged every level as if it were one level lower (the generator shifted the level twice): the pistol's first upgrade showed $4.69K, the game charges $7.5K. All 128 costs are now generated from the game's own unchanged function, `Config.WeaponUpgradeCost(id, current)`, and an independent check found 0 mismatches. The step to level N costs floor(max(price, $2K) x 0.5 x 1.6^(N-1)). The totals I quoted in chat for the $15K-$1.25M prices ($529K ... $1.2B) were too low by the same factor; the correct ones are in the table below and in section B.
2. **DPS recalculated** independently, reloads included (results and differences from the targets in "Balance check" below).
3. **Coherence Sniper:** body shots can no longer one-shot a player at any level, and headshots stop short of the top armour tiers (see "Sniper lethality").
4. **Server-side ammo validation** added to the plan and to testing (section D).
5. **Git starting point** inspected; checkpoint plan in section D.
6. **Nothing in the economy changes.** Axiom weapons use the existing price and upgrade functions as they are; Terran weapons, prices, progression (cap 20, +12% damage per level) and all other systems are untouched. No DataStore key change, no wipe, no save migration, no weapon id removed or renamed.

| Weapon | Price | Cash to reach Lv 9 | Cash to reach Lv 16 | Robux unlock |
|---|---:|---:|---:|---:|
| A-22 Laser Pistol | $15K | $846K | $23M | R$ 149 |
| A-71 Particle Rifle | $40K | $2.26M | $61.5M | R$ 199 |
| A-91 Convergence SMG | $50K | $2.82M | $76.8M | R$ 199 |
| A-63 Rupture Shotgun | $100K | $5.64M | $154M | R$ 299 |
| A-150 Coherence Sniper | $200K | $11.3M | $307M | R$ 399 |
| A-54 Disruptor | $250K | $14.1M | $384M | R$ 399 |
| A-80 Solstice Blade | $1M | $56.4M | $1.54B | R$ 499 |
| A-180 Annihilator RPG | $1.25M | $70.5M | $1.92B | R$ 499 |

(Upgrade totals exclude the purchase price. Bundle: R$ 1,799 for all eight, against R$ 2,642 separately.)

#### Balance check (recalculated, reloads included)

Sustained DPS = damage x pellets x magazine / (magazine x fire interval + reload): one target, body shots, no splash, no Disruption, no headshots. Melee = damage / swing time. Terran weapons only gain damage (+12% a level), so Terran Lv 9 = x2.08, Lv 10 = x2.20, Lv 20 = x3.40 of Lv 0. Terran magazines and reloads are the game's `Config.ClassAmmo` values (no Terran weapon overrides them).

| Weapon | Lv 0 DPS | Terran Lv 0 | Lv 0 vs Terran (target +10..25%) | Lv 9 DPS | Terran Lv 9 / Lv 10 | Lv 16 DPS | Target (Terran Lv 20 x1.05) | Lv 16 vs target | Burst DPS Lv 16 (no reload) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A-22 Laser Pistol | 72 | 59 (Vanguard) | +21% | 131 | 123 / 131 | 217 | 212 | +2.3% | 283 |
| A-71 Particle Rifle | 97 | 88 (Breach) | +11% | 195 | 182 / 193 | 312 | 312 | -0.0% | 421 |
| A-91 Convergence SMG | 94 | 84 (Raptor) | +12% | 183 | 175 / 185 | 299 | 301 | -0.5% | 443 |
| A-63 Rupture Shotgun | 86 | 75 (Hammer) | +15% | 162 | 157 / 166 | 270 | 269 | +0.2% | 347 |
| A-150 Coherence Sniper | 60 | 53 (Longshot) | +12% | 117 | 111 / 117 | 190 | 191 | -0.0% | 242 |
| A-180 Annihilator RPG | 52 | 44 (Bastion) | +18% | 94 | 92 / 98 | 157 | 159 | -1.3% | 215 |
| A-54 Disruptor | 80 | none | n/a | 141 | n/a | 201 | 200 (own cap) | +0.6% | 254 |
| A-80 Solstice Blade | 100 | 80 (Breacher) | +25% | 173 | 166 / 176 | 288 | 286 | +0.9% | 288 |

How this compares with the intended targets:
- **Lv 0, target +10-25% over the Terran counterpart:** all inside (+11% Rifle to +25% Blade). The Blade sits at the top of the range because melee has to close distance first.
- **Lv 9, target about Terran Lv 9-10, never above Lv 10:** all eight fall between Terran Lv 9 and Lv 10 (Sniper exactly at Lv 10, Blade 2% under it; revision 2 had both about 5% above).
- **Lv 16, target Terran Lv 20 x1.05:** every weapon within ±2.5% of it (largest: Pistol +2.3%, Annihilator -1.3%; Sniper 0.0%, Blade +0.9%). The differences come from rounding damage steps to whole percentages.
- **Disruptor:** no Terran counterpart; its own cap is 200 sustained DPS at Lv 16 (between the Longshot and Vanguard ceilings), reached at +0.6%. Disruption itself (+10% to +25% damage taken for 3 s, for every attacker) is on top and is not in these numbers.
- **What the numbers leave out:** headshots (Pistol x2 to x2.25, Sniper x2 to x2.2, other guns x2), splash on groups (Annihilator, Disruptor), and burst DPS (last column, before the reload).

#### Sniper lethality (Coherence Sniper)

Player health = 100 + armour, and armour health grows +10% per armour level up to Lv 20 (x3). The sniper does 120 body / 240 headshot at Lv 0, 216 / 454 at Lv 9, 317 / 697 at Lv 16 (headshot x2.2; revision 1 had x2.4, now Precision Matrix II and III give +0.05 each instead of +0.15).

- **Body shots (new "Coherence Limit", sniper only):** a body shot on a player deals at most 90% of that player's maximum health, so it never kills from full health, at any weapon level, against any armour, Disruption included (the limit is applied last). NPCs, defences and airships take full damage. The sniper ignores Disruption entirely (revision 3). The existing Terran Longshot is not changed (at Lv 20 its 323 body shot already one-shots up to Iron; that is existing behaviour, left as it is).
- **Headshots:** lethal against lower tiers, never against the top ones:

| Armour tier | Max health (armour Lv 0 / Lv 20) | Headshot Lv 0 (240) | Headshot Lv 9 (454) | Headshot Lv 16 (697) |
|---|---:|---|---|---|
| No Armour | 100 / 100 | one-shot | one-shot | one-shot |
| Leather | 125 / 175 | one-shot | one-shot | one-shot |
| Chainmail | 150 / 250 | one-shot up to armour Lv 18 | one-shot | one-shot |
| Iron | 190 / 370 | one-shot up to armour Lv 5 | one-shot | one-shot |
| Gold | 240 / 520 | one-shot up to armour Lv 0 | one-shot up to armour Lv 15 | one-shot |
| Diamond | 320 / 760 | survives | one-shot up to armour Lv 6 | one-shot up to armour Lv 17 |
| Obsidian | 450 / 1150 | survives | one-shot up to armour Lv 0 | one-shot up to armour Lv 7 |
| Vibranium | 620 / 1660 | survives | survives | one-shot up to armour Lv 1 |
| Mjolnir | 850 / 2350 | survives | survives | survives |
| Energy Shield | 1200 / 3400 | survives | survives | survives |

Mjolnir and Energy Shield always survive a Coherence headshot; Vibranium survives from armour Lv 2. For comparison the existing Longshot at Lv 20 headshots for 646. Disruption has no effect on the sniper (revision 3), so this table holds for disrupted targets too.

### 0. Audit: what the game does today (from the code, not assumed)

| System | What exists | Where |
|---|---|---|
| Player health | 100 + armour. Armour runs from +0 (Recruit) to +1,100 (Energy Shield) and from $20K to $25 quintillion | `Config.ArmorHealth`, `Config.Armors` (Config.lua ~611-628), `L.applyArmor` |
| NPC health | Soldier 40, troop turret 150, buildings 100, airships 200 + 120 per player (boss x multiplier) | Config.lua 48-73, 182-196 |
| Weapons in game | **Only the 7 Terran weapons** (open to every faction since 2026-12-09). **No Veydran or Axiom weapons exist** in Config | `Config.WeaponOrder`, `Config.Weapons` |
| Terran stats / prices | Breach 14 dmg / 0.11 s ($0), Raptor 8 / 0.06 s ($15K), Vanguard 46 / 0.55 s ($8K), Hammer 11x8 / 0.8 s ($5K), Longshot 95 / 1.3 s ($40K), Bastion 160 splash 25 / 2.2 s ($500K), Breacher 40 melee / 0.5 s ($0) | Config.lua 248-296 |
| Mag / reload | Per class (`Config.ClassAmmo`); a weapon can override with `Mag` / `ReloadTime` | Config.lua 210-229 |
| Upgrades | One level number per weapon, cap 20 for all. Damage x(1 + 0.12 x level). Cost = max(price, $2K) x 0.5 x 1.6^level. **Only damage improves with level** | `Config.WeaponMaxLevel`, `WeaponDamage`, `WeaponUpgradeCost` |
| Currency / income | Cash. Reactor: 2.2 x 1.76^level per second up to Lv 40, then x1.5 per level (Lv 10 ~$630/s, Lv 20 ~$178K/s, Lv 30 ~$51M/s, Lv 40 ~$15B/s), x rebirth multiplier. One nuke = (country value x 8 + 30 s of Reactor) x multipliers = one **payout**, every ~30 s per silo. Airships, quests, rank-ups and cash packs pay in payouts. Uranium is cosmetic only | `Config.ReactorBase`, `Config.Payout`, `Config.Cooldown` |
| Faction bonuses | Veydran +10% weapon damage (ConventionalManufacturing); Terran -10% weapon/armour prices; Axiom: +10% automated production, +10% building cost (nothing on weapons) | `Factions.lua` |
| Faction lock | `weapon.Faction`. `Config.WeaponAllowed` is checked on the server for buy, upgrade, equip and fire | Config.lua 330, GameServer ~3786, ~4320 |
| Ownership / save | `data.Weapons[id] = level`, `data.Loadout[slot] = id`. UpdateAsync into the `NukeACountry_v1` store. On load, levels are clamped to 0..WeaponMaxLevel and **unknown ids are dropped** | GameServer ~4921-4936, ~5040-5100 |
| Firing | Hitscan raycasts on the server. Fire rate is enforced at 80% of `FireRate`. Headshot x2 is fixed for all guns. Splash goes to players at 60% via `ServerStorage.PvPHook` (in the place file, **not in the repo**). `Burst` is supported. **No projectiles**, so "projectile speed" has nothing to act on | GameServer 4122-4290 |
| Ammo | Tracked **on the client only** (the server doesn't count shots or reloads) | CombatController 422-560 |
| Recoil | Client only, the same for every gun (0.35 per shot, 0.9 for splash weapons) | CombatController 591 |
| Animations | Reload keyframes per weapon in `WeaponRigs.lua` (generated by `make_rigs.py`); the Axiom* entries there are from the old Blender models and are stale | `src/shared/WeaponRigs.lua` |
| Robux | Developer products only, **every Id = 0 (none set up yet)**. `ProcessReceipt` does not record `PurchaseId` (no duplicate-receipt guard). No game passes anywhere | Config.lua 455-516, GameServer 5936 |
| Weapon UI | One list row per weapon (name, Lv x/20, stats line, buy/upgrade/equip, faction lock) | ClientUI ~1990-2030 |
| Limits | `GameServer.server.lua` and `ClientUI.client.lua` are at Luau's 200-local limit: new code goes in `L.*` / `R.*` or new modules | CLAUDE.md |

What that means for the brief:
- **"Balanced against other factions"** means balanced against the Terran set, which every faction (Axiom included) can already use.
- **Two stats in the brief have nothing to act on today.** "Projectile speed" doesn't exist (shots are instant), so those upgrades are replaced by blast radius, range or reload. "Energy" for the blade doesn't exist either, so it maps to swing recovery and lunge.
- **Four mechanics need new code:** per-weapon headshot multiplier, per-weapon recoil, Disruption, and stats other than damage improving per level. Each is small, but it's still new code.

### Pricing and premium summary

| Weapon | Game id | Slot | Cash price | Robux unlock (Lv 10-16) |
|---|---|---|---:|---:|
| A-22 Laser Pistol | AxiomLaserPistol | Primary | $15K | R$ 149 |
| A-71 Particle Rifle | AxiomParticleRifle | Primary | $40K | R$ 199 |
| A-91 Convergence SMG | AxiomConvergenceSMG | Primary | $50K | R$ 199 |
| A-63 Rupture Shotgun | AxiomRuptureShotgun | Special | $100K | R$ 299 |
| A-150 Coherence Sniper | AxiomCoherenceSniper | Special | $200K | R$ 399 |
| A-54 Disruptor | AxiomDisruptor | Special | $250K | R$ 399 |
| A-180 Annihilator RPG | AxiomAnnihilator | Heavy | $1.25M | R$ 499 |
| A-80 Solstice Blade | AxiomSolsticeBlade | Melee | $1M | R$ 499 |

How these were set:
- **Cash prices** (owner's choice, 2026-12-11) follow your intended order and sit above their Terran counterparts (Vanguard $8K, Raptor $15K, Longshot $40K, Bastion $500K). Upgrades use the game's existing cash formula. Terran prices are unchanged.
- **Robux prices** (raised about 1.5x on 2026-12-11 at the owner's request) top out at R$ 499, the same as the game's most expensive upgrade tier; specials are R$ 49-249, cash packs go up to R$ 9,999.
- **Axiom Arsenal bundle (approved):** one pass at R$ 1,799 that counts as all eight weapon passes, against R$ 2,642 bought separately.

### Balance approach

- **Level 0:** each Axiom weapon is 10-25% stronger than its Terran counterpart. They are faction-only and cost more.
- **Level 9 (free maximum):** between level 9 and level 10 of the Terran counterpart, never above level 10.
- **Level 16 (premium maximum):** about 5% above the Terran weapon at level 20 (measured: within ±2.5% of that target), which is the game's existing ceiling. Paying never makes a weapon stronger than what the game already allows, and a paid Axiom weapon is never worse than a free maxed Terran one.
- **Each upgrade changes one or two stats**, and every weapon has its own mix. Damage, the biggest lever, is spread out so no single level is a spike.
- **Disruptor:** it has no Terran counterpart, so it's capped at about 200 sustained damage per second, between the Longshot and Vanguard ceilings. Its value is the Disruption debuff on top of that.
- **Sniper:** body shots never kill a player from full health (Coherence Limit); headshots one-shot lower armour tiers only (x2 rising to x2.2 at level 16); Disruption doesn't affect it. See "Sniper lethality".
- **Disruption** never creates a one-shot (one-shot guard, revision 3).

### A. Weapon balance table: base statistics (level 0) and prices

| Weapon | Slot / class | Damage | Headshot | Fire interval | Capacity | Reload | Range | Spread | Recoil* | Special | Price |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| A-22 Laser Pistol | Primary / Hand Cannon | 24 | x2 | 0.24s | 15 | 1.4s | 450 | 0.006 | 0.3 | Focus: semi-auto, near-perfect accuracy; headshots x2. | $15K |
| A-71 Particle Rifle | Primary / Auto Rifle | 17 | x2 | 0.12s | 36 | 2.0s | 500 | 0.01 | 0.35 | Steady particle stream; the all-rounder. | $40K |
| A-91 Convergence SMG | Primary / SMG | 11 | x2 | 0.075s | 48 | 2.0s | 230 | 0.03 | 0.35 | Very high fire rate, short range; crystal magazine. | $50K |
| A-63 Rupture Shotgun | Special / Shotgun | 12 x9 | x2 | 0.85s | 6 | 2.4s | 150 | 0.055 | 0.9 | 9 hard-light pellets; devastating up close. | $100K |
| A-150 Coherence Sniper | Special / Sniper Rifle | 120 | x2 | 1.45s | 5 | 2.8s | 1600 | 0.0 | 0.9 | Twin-cell lance. COHERENCE LIMIT (new code): a body shot on a player deals at most 90% of their max health, so it never kills from full health at any level; NPCs and airships take full damage. Headshots one-shot lower armour tiers only (see the sniper table). Ignores Disruption. | $200K |
| A-180 Annihilator RPG | Heavy / Rocket Launcher | 220 (26-stud blast) | - | 2.5s | 2 | 3.4s | 900 | 0.0 | 0.9 | Heavy blast (26-stud splash). Players take 60% of it as splash, like the Bastion. | $1.25M |
| A-54 Disruptor | Special / Pulse Rifle | 60 (6-stud blast) | - | 0.55s | 12 | 2.4s | 400 | 0.008 | 0.6 | Energy burst (6-stud splash). DISRUPTION (new code): a hit target takes +10% damage from everyone for 3 s, rising to +25% at Lv 16. Never applies to the Coherence Sniper and never creates a one-shot (one-shot guard). | $250K |
| A-80 Solstice Blade | Melee / Hard-Light Blade | 85 | - | 0.85s | - | - | 12 | 0 | 0 | Melee: hits everything in a short cone, lunges forward. No ammo. | $1M |

*Recoil is the per-shot camera kick (the client uses 0.35, or 0.9 for splash weapons, today). Making it per-weapon needs a small client change.

#### Power check against the Terran set: sustained damage per second (incl. reloads), one target, body shots

| Weapon | Lv 0 | Lv 9 (free max) | Lv 16 (premium max) | x at Lv 9 | x at Lv 16 | Terran counterpart |
|---|---:|---:|---:|---:|---:|---|
| A-22 Laser Pistol | 72 | 131 | 217 | x1.82 | x3.01 | TD Vanguard (Hand Cannon) |
| A-71 Particle Rifle | 97 | 195 | 312 | x2.01 | x3.22 | TD Breach (Auto Rifle) |
| A-91 Convergence SMG | 94 | 183 | 299 | x1.94 | x3.17 | TD Raptor (SMG) |
| A-63 Rupture Shotgun | 86 | 162 | 270 | x1.88 | x3.12 | TD Hammer (Shotgun) |
| A-150 Coherence Sniper | 60 | 117 | 190 | x1.96 | x3.19 | TD Longshot (Sniper) |
| A-180 Annihilator RPG | 52 | 94 | 157 | x1.80 | x2.99 | TD Bastion (Rocket) |
| A-54 Disruptor | 80 | 141 | 201 | x1.76 | x2.51 | - |
| A-80 Solstice Blade | 100 | 173 | 288 | x1.73 | x2.88 | TD Breacher (Melee) |

| Terran (open to every faction) | Lv 0 | Lv 9 | Lv 20 (max) |  |  |
|---|---:|---:|---:|---:|---:|
| TD Breach (Auto Rifle) | 88 | 182 | 298 | x2.08 | x3.40 |
| TD Raptor (SMG) | 84 | 175 | 286 | x2.08 | x3.40 |
| TD Vanguard (Hand Cannon) | 59 | 123 | 202 | x2.08 | x3.40 |
| TD Hammer (Shotgun) | 75 | 157 | 256 | x2.08 | x3.40 |
| TD Longshot (Sniper) | 53 | 111 | 181 | x2.08 | x3.40 |
| TD Bastion (Rocket) | 44 | 92 | 151 | x2.08 | x3.40 |
| TD Breacher (Melee) | 80 | 166 | 272 | x2.08 | x3.40 |

### B. Upgrade progression: all 16 levels

Levels 1-9 cost cash only. Levels 10-16 also cost cash, but stay locked until the weapon's Robux unlock is owned. Cost is the game's existing function, unchanged: `Config.WeaponUpgradeCost(id, current)` = floor(max(price, $2K) x 0.5 x 1.6^current x faction modifier), where *current* is the level before the upgrade, so the step to level N costs max(price, $2K) x 0.5 x 1.6^(N-1). Axiom's Military-manufacturing modifier is 1.0 today. Example, Laser Pistol ($15K): Lv 1 = $7.5K, Lv 2 = $12K, Lv 16 = $8.65M.

##### A-22 Laser Pistol (`AxiomLaserPistol`), premium unlock R$ 149

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Calibrated emitter | +14% damage | $7.5K | 27.4 | 0.240s | 15 | 1.4s |
| 2 | FREE | Precision lens | -15% spread | $12K | 27.4 | 0.240s | 15 | 1.4s |
| 3 | FREE | Efficient cell | +2 capacity | $19.2K | 27.4 | 0.240s | 17 | 1.4s |
| 4 | FREE | Calibrated emitter II | +14% damage | $30.7K | 30.7 | 0.240s | 17 | 1.4s |
| 5 | FREE | Rapid cycling | +6% fire rate | $49.2K | 30.7 | 0.226s | 17 | 1.4s |
| 6 | FREE | Calibrated emitter III | +14% damage | $78.6K | 34.1 | 0.226s | 17 | 1.4s |
| 7 | FREE | Precision lens II | -15% spread | $126K | 34.1 | 0.226s | 17 | 1.4s |
| 8 | FREE | Calibrated emitter IV | +14% damage | $201K | 37.4 | 0.226s | 17 | 1.4s |
| 9 | FREE | Rapid cycling II + cell | +6% fire rate, +2 capacity | $322K | 37.4 | 0.212s | 19 | 1.4s |
| 10 | PREMIUM | Hard-light emitter | +17% damage | $515K | 41.5 | 0.212s | 19 | 1.4s |
| 11 | PREMIUM | Rapid cycling III | +6% fire rate | $825K | 41.5 | 0.199s | 19 | 1.4s |
| 12 | PREMIUM | Hard-light emitter II | +17% damage | $1.32M | 45.6 | 0.199s | 19 | 1.4s |
| 13 | PREMIUM | Focal array | +0.25x headshot, -10% spread | $2.11M | 45.6 | 0.199s | 19 | 1.4s |
| 14 | PREMIUM | Expanded cell | +3 capacity, -10% reload time | $3.38M | 45.6 | 0.199s | 22 | 1.26s |
| 15 | PREMIUM | Hard-light emitter III | +17% damage | $5.4M | 49.7 | 0.199s | 22 | 1.26s |
| 16 | PREMIUM | CAPSTONE Overcharge | +14% damage, +6% fire rate | $8.65M | 53.0 | 0.187s | 22 | 1.26s |

**Max (Lv 16):** damage 53.0, interval 0.187s, capacity 22, headshot x2.25, spread 0.0036, range 450, recoil 0.30. Cash to reach Lv 9: $846K; Lv 16: $23M.

##### A-71 Particle Rifle (`AxiomParticleRifle`), premium unlock R$ 199

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Particle density | +18% damage | $20K | 20.1 | 0.120s | 36 | 2.0s |
| 2 | FREE | Accelerator coil | +5% fire rate | $32K | 20.1 | 0.114s | 36 | 2.0s |
| 3 | FREE | Particle reservoir | +4 capacity | $51.2K | 20.1 | 0.114s | 40 | 2.0s |
| 4 | FREE | Particle density II | +18% damage | $81.9K | 23.1 | 0.114s | 40 | 2.0s |
| 5 | FREE | Beam collimator | -15% spread | $131K | 23.1 | 0.114s | 40 | 2.0s |
| 6 | FREE | Particle density III | +18% damage | $210K | 26.2 | 0.114s | 40 | 2.0s |
| 7 | FREE | Accelerator coil II | +5% fire rate | $336K | 26.2 | 0.108s | 40 | 2.0s |
| 8 | FREE | Particle reservoir II | +4 capacity | $537K | 26.2 | 0.108s | 44 | 2.0s |
| 9 | FREE | Particle density IV | +22% damage | $859K | 29.9 | 0.108s | 44 | 2.0s |
| 10 | PREMIUM | Forerunner lattice | +22% damage | $1.37M | 33.7 | 0.108s | 44 | 2.0s |
| 11 | PREMIUM | Accelerator coil III | +5% fire rate | $2.2M | 33.7 | 0.103s | 44 | 2.0s |
| 12 | PREMIUM | Beam collimator II | -15% spread | $3.52M | 33.7 | 0.103s | 44 | 2.0s |
| 13 | PREMIUM | Particle reservoir III | +6 capacity | $5.63M | 33.7 | 0.103s | 50 | 2.0s |
| 14 | PREMIUM | Forerunner lattice II | +22% damage | $9.01M | 37.4 | 0.103s | 50 | 2.0s |
| 15 | PREMIUM | Accelerator coil IV | +5% fire rate | $14.4M | 37.4 | 0.098s | 50 | 2.0s |
| 16 | PREMIUM | CAPSTONE Particle Cascade | +22% damage, -15% reload time | $23.1M | 41.1 | 0.098s | 50 | 1.7s |

**Max (Lv 16):** damage 41.1, interval 0.098s, capacity 50, spread 0.0070, range 500, recoil 0.35. Cash to reach Lv 9: $2.26M; Lv 16: $61.5M.

##### A-91 Convergence SMG (`AxiomConvergenceSMG`), premium unlock R$ 199

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Convergence cycler | +5% fire rate | $25K | 11.0 | 0.071s | 48 | 2.0s |
| 2 | FREE | Inertial dampers | -20% recoil | $40K | 11.0 | 0.071s | 48 | 2.0s |
| 3 | FREE | Close-field focus | +21% damage | $64K | 13.3 | 0.071s | 48 | 2.0s |
| 4 | FREE | Crystal capacity | +6 capacity | $102K | 13.3 | 0.071s | 54 | 2.0s |
| 5 | FREE | Convergence cycler II | +5% fire rate | $164K | 13.3 | 0.068s | 54 | 2.0s |
| 6 | FREE | Close-field focus II | +21% damage | $262K | 15.6 | 0.068s | 54 | 2.0s |
| 7 | FREE | Inertial dampers II | -20% recoil | $419K | 15.6 | 0.068s | 54 | 2.0s |
| 8 | FREE | Crystal capacity II | +6 capacity | $671K | 15.6 | 0.068s | 60 | 2.0s |
| 9 | FREE | Close-field focus III | +26% damage | $1.07M | 18.5 | 0.068s | 60 | 2.0s |
| 10 | PREMIUM | Convergence cycler III | +5% fire rate | $1.72M | 18.5 | 0.064s | 60 | 2.0s |
| 11 | PREMIUM | Close-field focus IV | +26% damage | $2.75M | 21.3 | 0.064s | 60 | 2.0s |
| 12 | PREMIUM | Inertial dampers III | -20% recoil | $4.4M | 21.3 | 0.064s | 60 | 2.0s |
| 13 | PREMIUM | Crystal capacity III | +8 capacity | $7.04M | 21.3 | 0.064s | 68 | 2.0s |
| 14 | PREMIUM | Close-field focus V | +26% damage | $11.3M | 24.2 | 0.064s | 68 | 2.0s |
| 15 | PREMIUM | Convergence cycler IV | +5% fire rate | $18M | 24.2 | 0.061s | 68 | 2.0s |
| 16 | PREMIUM | CAPSTONE Total Convergence | +26% damage, -20% spread | $28.8M | 27.1 | 0.061s | 68 | 2.0s |

**Max (Lv 16):** damage 27.1, interval 0.061s, capacity 68, spread 0.0240, range 230, recoil 0.14. Cash to reach Lv 9: $2.82M; Lv 16: $76.8M.

##### A-63 Rupture Shotgun (`AxiomRuptureShotgun`), premium unlock R$ 299

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Pellet charge | +17% damage | $50K | 14.0 x9 | 0.850s | 6 | 2.4s |
| 2 | FREE | Choke field | -10% spread | $80K | 14.0 x9 | 0.850s | 6 | 2.4s |
| 3 | FREE | Quick cycle | -8% reload time | $128K | 14.0 x9 | 0.850s | 6 | 2.21s |
| 4 | FREE | Pellet charge II | +17% damage | $205K | 16.1 x9 | 0.850s | 6 | 2.21s |
| 5 | FREE | Pellet coherence | +10% range | $328K | 16.1 x9 | 0.850s | 6 | 2.21s |
| 6 | FREE | Pellet charge III | +17% damage | $524K | 18.1 x9 | 0.850s | 6 | 2.21s |
| 7 | FREE | Choke field II | -10% spread | $839K | 18.1 x9 | 0.850s | 6 | 2.21s |
| 8 | FREE | Quick cycle II | -8% reload time | $1.34M | 18.1 x9 | 0.850s | 6 | 2.02s |
| 9 | FREE | Pellet charge IV + shell | +20% damage, +1 shell | $2.15M | 20.5 x9 | 0.850s | 7 | 2.02s |
| 10 | PREMIUM | Rupture core | +20% damage | $3.44M | 22.9 x9 | 0.850s | 7 | 2.02s |
| 11 | PREMIUM | Choke field III | -10% spread | $5.5M | 22.9 x9 | 0.850s | 7 | 2.02s |
| 12 | PREMIUM | Pump servo | +6% fire rate | $8.8M | 22.9 x9 | 0.799s | 7 | 2.02s |
| 13 | PREMIUM | Rupture core II | +20% damage | $14.1M | 25.3 x9 | 0.799s | 7 | 2.02s |
| 14 | PREMIUM | Quick cycle III | -8% reload time | $22.5M | 25.3 x9 | 0.799s | 7 | 1.82s |
| 15 | PREMIUM | Rupture core III | +20% damage | $36M | 27.7 x9 | 0.799s | 7 | 1.82s |
| 16 | PREMIUM | CAPSTONE Rupture | +1 pellet, +1 shell | $57.6M | 27.7 x10 | 0.799s | 8 | 1.82s |

**Max (Lv 16):** damage 27.7 x10, interval 0.799s, capacity 8, spread 0.0385, range 165, recoil 0.90. Cash to reach Lv 9: $5.64M; Lv 16: $154M.

##### A-150 Coherence Sniper (`AxiomCoherenceSniper`), premium unlock R$ 399

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Coherence focus | +19% damage | $100K | 142.8 | 1.450s | 5 | 2.8s |
| 2 | FREE | Cell swap | -8% reload time | $160K | 142.8 | 1.450s | 5 | 2.58s |
| 3 | FREE | Precision matrix | +0.1x headshot | $256K | 142.8 | 1.450s | 5 | 2.58s |
| 4 | FREE | Coherence focus II | +19% damage | $410K | 165.6 | 1.450s | 5 | 2.58s |
| 5 | FREE | Long-field lens | +10% range | $655K | 165.6 | 1.450s | 5 | 2.58s |
| 6 | FREE | Capacitor | +5% fire rate | $1.05M | 165.6 | 1.377s | 5 | 2.58s |
| 7 | FREE | Coherence focus III | +19% damage | $1.68M | 188.4 | 1.377s | 5 | 2.58s |
| 8 | FREE | Cell swap II | -8% reload time | $2.68M | 188.4 | 1.377s | 5 | 2.35s |
| 9 | FREE | Coherence focus IV | +23% damage | $4.29M | 216.0 | 1.377s | 5 | 2.35s |
| 10 | PREMIUM | Precision matrix II | +0.05x headshot | $6.87M | 216.0 | 1.377s | 5 | 2.35s |
| 11 | PREMIUM | Coherence focus V | +28% damage | $11M | 249.6 | 1.377s | 5 | 2.35s |
| 12 | PREMIUM | Cell swap III | -8% reload time | $17.6M | 249.6 | 1.377s | 5 | 2.13s |
| 13 | PREMIUM | Capacitor II | +5% fire rate | $28.1M | 249.6 | 1.309s | 5 | 2.13s |
| 14 | PREMIUM | Coherence focus VI | +28% damage | $45M | 283.2 | 1.309s | 5 | 2.13s |
| 15 | PREMIUM | Precision matrix III | +0.05x headshot | $72.1M | 283.2 | 1.309s | 5 | 2.13s |
| 16 | PREMIUM | CAPSTONE Coherent Lance | +28% damage, +1 capacity | $115M | 316.8 | 1.309s | 6 | 2.13s |

**Max (Lv 16):** damage 316.8, interval 1.309s, capacity 6, headshot x2.2, range 1760, recoil 0.90. Cash to reach Lv 9: $11.3M; Lv 16: $307M.

##### A-180 Annihilator RPG (`AxiomAnnihilator`), premium unlock R$ 499

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Warhead yield | +15% damage | $625K | 253.0 | 2.500s | 2 | 3.4s |
| 2 | FREE | Blast lens | +2 studs blast radius | $1M | 253.0 | 2.500s | 2 | 3.4s |
| 3 | FREE | Autoloader | -8% reload time | $1.6M | 253.0 | 2.500s | 2 | 3.13s |
| 4 | FREE | Warhead yield II | +15% damage | $2.56M | 286.0 | 2.500s | 2 | 3.13s |
| 5 | FREE | Blast lens II | +2 studs blast radius | $4.1M | 286.0 | 2.500s | 2 | 3.13s |
| 6 | FREE | Warhead yield III | +15% damage | $6.55M | 319.0 | 2.500s | 2 | 3.13s |
| 7 | FREE | Autoloader II | -8% reload time | $10.5M | 319.0 | 2.500s | 2 | 2.86s |
| 8 | FREE | Warhead yield IV | +15% damage | $16.8M | 352.0 | 2.500s | 2 | 2.86s |
| 9 | FREE | Blast lens III + yield | +2 studs blast radius, +8% damage | $26.8M | 369.6 | 2.500s | 2 | 2.86s |
| 10 | PREMIUM | Singularity charge | +19% damage | $42.9M | 411.4 | 2.500s | 2 | 2.86s |
| 11 | PREMIUM | Autoloader III | -8% reload time | $68.7M | 411.4 | 2.500s | 2 | 2.58s |
| 12 | PREMIUM | Blast lens IV | +3 studs blast radius | $110M | 411.4 | 2.500s | 2 | 2.58s |
| 13 | PREMIUM | Singularity charge II | +19% damage | $176M | 453.2 | 2.500s | 2 | 2.58s |
| 14 | PREMIUM | Fin stabilisers | +8% fire rate | $281M | 453.2 | 2.300s | 2 | 2.58s |
| 15 | PREMIUM | Singularity charge III | +19% damage | $450M | 495.0 | 2.300s | 2 | 2.58s |
| 16 | PREMIUM | CAPSTONE Annihilation | +1 capacity, +3 studs blast radius | $721M | 495.0 | 2.300s | 3 | 2.58s |

**Max (Lv 16):** damage 495.0, interval 2.300s, capacity 3, blast 38 studs, range 900, recoil 0.90. Cash to reach Lv 9: $70.5M; Lv 16: $1.92B.

##### A-54 Disruptor (`AxiomDisruptor`), premium unlock R$ 399

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Orb charge | +14% damage | $125K | 68.4 | 0.550s | 12 | 2.4s |
| 2 | FREE | Disruption field | +3% disruption | $200K | 68.4 | 0.550s | 12 | 2.4s |
| 3 | FREE | Charge efficiency | +2 capacity | $320K | 68.4 | 0.550s | 14 | 2.4s |
| 4 | FREE | Orb charge II | +14% damage | $512K | 76.8 | 0.550s | 14 | 2.4s |
| 5 | FREE | Ring spin-up | +6% fire rate | $819K | 76.8 | 0.517s | 14 | 2.4s |
| 6 | FREE | Disruption field II | +3% disruption | $1.31M | 76.8 | 0.517s | 14 | 2.4s |
| 7 | FREE | Orb charge III | +14% damage | $2.1M | 85.2 | 0.517s | 14 | 2.4s |
| 8 | FREE | Charge efficiency II | -8% reload time | $3.36M | 85.2 | 0.517s | 14 | 2.21s |
| 9 | FREE | Orb charge IV | +16% damage | $5.37M | 94.8 | 0.517s | 14 | 2.21s |
| 10 | PREMIUM | Overcharged orb | +16% damage | $8.59M | 104.4 | 0.517s | 14 | 2.21s |
| 11 | PREMIUM | Disruption field III | +4% disruption | $13.7M | 104.4 | 0.517s | 14 | 2.21s |
| 12 | PREMIUM | Ring spin-up II | +6% fire rate | $22M | 104.4 | 0.486s | 14 | 2.21s |
| 13 | PREMIUM | Charge efficiency III | +3 capacity | $35.2M | 104.4 | 0.486s | 17 | 2.21s |
| 14 | PREMIUM | Overcharged orb II | +16% damage | $56.3M | 114.0 | 0.486s | 17 | 2.21s |
| 15 | PREMIUM | Disruption field IV | +5% disruption | $90.1M | 114.0 | 0.486s | 17 | 2.21s |
| 16 | PREMIUM | CAPSTONE Overload | +16% damage, +2 studs blast radius | $144M | 123.6 | 0.486s | 17 | 2.21s |

**Max (Lv 16):** damage 123.6, interval 0.486s, capacity 17, blast 8 studs, disruption +25%, spread 0.0080, range 400, recoil 0.60. Cash to reach Lv 9: $14.1M; Lv 16: $384M.

##### A-80 Solstice Blade (`AxiomSolsticeBlade`), premium unlock R$ 499

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Edge resonance | +10% damage | $500K | 93.5 | 0.850s | - | - |
| 2 | FREE | Swift recovery | -6% swing recovery | $800K | 93.5 | 0.799s | - | - |
| 3 | FREE | Extended edge | +8% range | $1.28M | 93.5 | 0.799s | - | - |
| 4 | FREE | Edge resonance II | +10% damage | $2.05M | 102.0 | 0.799s | - | - |
| 5 | FREE | Lunge thrusters | +4 lunge | $3.28M | 102.0 | 0.799s | - | - |
| 6 | FREE | Edge resonance III | +10% damage | $5.24M | 110.5 | 0.799s | - | - |
| 7 | FREE | Swift recovery II | -6% swing recovery | $8.39M | 110.5 | 0.751s | - | - |
| 8 | FREE | Edge resonance IV | +10% damage | $13.4M | 119.0 | 0.751s | - | - |
| 9 | FREE | Edge resonance V | +13% damage | $21.5M | 130.1 | 0.751s | - | - |
| 10 | PREMIUM | Solar edge | +18% damage | $34.4M | 145.3 | 0.751s | - | - |
| 11 | PREMIUM | Swift recovery III | -6% swing recovery | $55M | 145.3 | 0.706s | - | - |
| 12 | PREMIUM | Extended edge II | +8% range | $88M | 145.3 | 0.706s | - | - |
| 13 | PREMIUM | Solar edge II | +18% damage | $141M | 160.7 | 0.706s | - | - |
| 14 | PREMIUM | Lunge thrusters II | +4 lunge | $225M | 160.7 | 0.706s | - | - |
| 15 | PREMIUM | Solar edge III | +18% damage | $360M | 176.0 | 0.706s | - | - |
| 16 | PREMIUM | CAPSTONE Solstice | +18% damage, -6% swing recovery | $576M | 191.2 | 0.664s | - | - |

**Max (Lv 16):** damage 191.2, interval 0.664s, capacity -, lunge 44, range 14. Cash to reach Lv 9: $56.4M; Lv 16: $1.54B.


### C. Monetisation design

**Approved: one Game Pass per weapon (8 passes) plus the Axiom Arsenal bundle pass (R$ 1,799)**, not Developer Products.

| | Game Pass | Developer Product |
|---|---|---|
| Made for | Permanent, one-off ownership | Consumables bought again and again |
| Who stores ownership | Roblox (`UserOwnsGamePassAsync`) | Us, in the save, which can be lost or rolled back |
| Duplicate purchase | Impossible: Roblox won't sell a pass twice | Must be guarded in `ProcessReceipt` (the game has no `PurchaseId` guard today) |
| Survives a lost save / rejoin | Yes | Only if the save survives |
| Shows on the game page | Yes, in the Store tab | No |

How purchase and verification would work (all on the server):
1. **Prompt:** the client asks a new `R.WeaponPassRemote` to "Unlock <id>". The server checks the id is an Axiom weapon, the player owns it, is Axiom, and doesn't own the pass. Only then does it call `MarketplaceService:PromptGamePassPurchase`. The client never prompts by itself.
2. **Purchase:** on `PromptGamePassPurchaseFinished` (server side) with `wasPurchased`, the server confirms with `UserOwnsGamePassAsync`. It then marks the pass owned for this session and shows "Premium upgrades unlocked for <weapon>".
3. **Join:** `UserOwnsGamePassAsync` for each Axiom pass and the bundle pass (pcall, with retries) fills a session-only cache. **Bundle:** a weapon counts as unlocked if the player owns that weapon's pass *or* the bundle pass, checked the same way; buying the bundle after some single passes is allowed (Roblox shows the price; the store text says it includes all eight). The unlock button offers the single pass and, if the bundle isn't owned, the bundle. **Ownership is never written to our save**, because Roblox is the source of truth. That makes forging it through the save impossible and survives any save problem.
4. **Upgrade check:** `WeaponRemote "Upgrade"` refuses levels 10-16 unless the cache says the pass is owned. If the check failed (Roblox API down), it says "Couldn't verify premium, try again" and retries. It never removes levels.
5. **Effective level:** a saved level above 9 without the pass (for example after a pass refund) stays in the save but is used as 9 until the pass is owned again. Nothing is ever deleted.

**What you'd need to do:** create the 9 passes (8 weapons + bundle) on the Creator Hub (Monetization > Passes) with the prices above, then paste their ids into `Config.WeaponPasses` / `Config.AxiomBundlePass` (same pattern as `Config.Products`). They ship as placeholders (`0`). Until an id is set, the unlock button shows "COMING SOON" and levels 10-16 stay locked. I won't create or publish any pass.

### D. Technical implementation plan

#### Git starting point (inspected 2026-12-11, nothing changed)

- Current branch **`level0-buildings`**, HEAD `7c9a06b` ("Only raise a building once its first upgrade is bought"). No upstream is set, so it has not been pushed.
- **158 uncommitted entries, about 91 MB:**
  - 6 modified tracked files: `PLAN.md`, `src/shared/WeaponRigs.lua` (+774 lines), `blender/faction_weapons/run.py`, `wlib.py`, `.gitignore` and `__pycache__/wlib.cpython-313.pyc`.
  - Untracked: `AXIOM_PHASE3_PLAN.md`, `blender/axiom_meshy/`, `graphify-out/`, and in `blender/faction_weapons/` about 60 `.blend` files (the bulk of the 91 MB, up to 9 MB each), their `.py` build scripts, the kit and review scripts, and 45 `export/` folders (Axiom, Kethar and Veydran models).

**Checkpoint, in this order, once you say go** (nothing is discarded, reset, stashed or overwritten at any point):
1. **Backup copy outside the repo:** every modified and untracked file copied with its folder structure to `C:\Users\Jaimi\PersonalProjects\NukeACountry\checkpoints\2026-12-11_level0-buildings\`, plus `git diff` saved there as `tracked_changes.patch`. Then compare file counts and sizes.
2. **Checkpoint commit on `level0-buildings`** of the text work: `PLAN.md`, `WeaponRigs.lua`, `run.py`, `wlib.py`, `.gitignore`, the new `.py` / `.ps1` scripts, `blender/axiom_meshy/` (its own `.gitignore` already keeps out the GLB sources, exports and renders) and `AXIOM_PHASE3_PLAN.md`. **Left out of the commit, still on disk and in the backup:** the `.blend` files and `export/` folders (about 90 MB of binaries; I'd add them to `.gitignore` only if you agree), the tracked `.pyc` (a build artefact) and `graphify-out/`. Say if you want the binaries committed instead.
3. **`git switch -c axiom-arsenal`** from that commit. Switching to a new branch doesn't touch the working tree, so untracked files stay exactly where they are.
4. Nothing is pushed or merged.

#### Files

| File | Change |
|---|---|
| `src/shared/Config.lua` | 8 entries in `Config.Weapons` (`Faction = "Axiom"`, `Textured = true`, `MaxLevel = 16`, `FreeLevels = 9`, `Mag` / `ReloadTime` / `Splash` / `Pellets` / `Melee` / `Lunge`, `Headshot`, `Recoil`, and an `Upgrades` list of the 16 steps above). Add them to `WeaponOrder`. New `Config.WeaponPasses`. New `Config.WeaponStats(id, level, data)` that returns every stat at a level. **Terran weapons take the exact same path as today** (only damage scales, cap 20). `WeaponDamage` / `WeaponAmmo` call it. New `Config.WeaponMaxLevelFor(id)`. New `Config.WeaponPasses` (8 placeholder ids) and `Config.AxiomBundlePass` (placeholder). `BodyShotCap = 0.9` on the Coherence Sniper only. `Config.AmmoCheck = "log"` (see below). Existing functions keep their exact results for Terran ids |
| `src/server/GameServer.server.lua` (no new top-level locals) | `WeaponRemote`: per-weapon cap and the premium gate. `FireRemote`: fire-rate check, damage, range, spread, pellets, splash and headshot from `WeaponStats`. Disruption: a short `L.disrupted[target] = {until, bonus}` that raises damage taken, skipped for the Coherence Sniper, and limited per trigger pull by the one-shot guard (the pull's damage without Disruption is summed first, pellets included, then the bonus is clipped). `Headshot = 1` for the Annihilator and Disruptor. Pass cache on join (weapon passes + bundle), `R.WeaponPassRemote`, `PromptGamePassPurchaseFinished`. Sniper Coherence Limit applied last, just before damage reaches a player (direct hits and the `PvPHook` "Hit" call). Server ammo tracking (below). Save loader: clamp with `WeaponMaxLevelFor` (16 for Axiom, still 20 for Terran) |
| `src/client/CombatController.client.lua` | Magazine, reload, fire interval and recoil from `WeaponStats` at the player's level (a display/feel change only; the server stays authoritative) |
| `src/client/ClientUI.client.lua` | Axiom rows show "Lv x/16" and a PREMIUM badge, and open the terminal |
| **new** `src/client/AxiomTerminal.lua` (ModuleScript) | The Axiom upgrade terminal, kept out of ClientUI because of the local limit |
| `src/shared/WeaponRigs.lua` | Regenerated: stale Axiom* entries replaced with rigs for the 8 new ids (cell pull, pump rack, orb spin, fin spread, blade materialise) |
| `blender/axiom_meshy/` | Add reload keyframes per weapon and a rig export that `make_rigs.py` reads |
| Studio (you) | Import the 8 `export/<Id>/<Id>_GAME.fbx` with Import 3D into `ReplicatedStorage.Models`, then save `Models.rbxm` (as in `blender/IMPORT_NEW_MODELS.md`). I'll write exact steps |
| `PLAN.md`, `blender/IMPORT_NEW_MODELS.md` | Updated |

#### Server-side ammo validation (security)

Today the client alone counts rounds and reloads; the server only limits fire rate. What I found in the code:
- The client spends exactly one round per `FireRemote` (burst extra shots are added by the server, not sent), keeps a count per weapon id, keeps it across respawns and weapon swaps, and before every reload sends `PoseRemote("Reload", time)` with the time from `Config.WeaponAmmo`.

Proposed design, the same for every gun (Terran and Axiom; melee has no ammo and is skipped):
1. **Server mirror:** `L.ammo[player][weaponId] = { left, refillAt }`, session-only, never saved. It starts full, like the client's.
2. **Shot:** after the existing fire-rate check, if a reload is due (`now >= refillAt`) the magazine refills; then a shot with no rounds left, or during a reload, is refused. Otherwise one round is spent.
3. **Reload:** on `PoseRemote "Reload"` the server ignores the time the client sends and uses `Config` (`WeaponAmmo`, at the player's level for Axiom): `refillAt = now + reload time x 0.85`. The 15% margin covers network delay, so a legitimate player is never refused.
4. **Always lenient towards the player:** every path where client and server can disagree (a shot dropped by the fire-rate check, a reload cancelled by a weapon swap, lag) leaves the server thinking the player has **more** rounds, never fewer. Enforcement also allows one round of slack.
5. **Rollout in two steps with a switch:** `Config.AmmoCheck = "log"` first: the server counts would-be refusals per player and weapon and prints them, refusing nothing. After testing every Terran and Axiom gun with zero false positives, it becomes `"enforce"`. Setting it back to `"off"` returns to today's behaviour at once.
6. All state lives in `L.*` tables (no new top-level locals).

#### Save data

**Save data:** no new top-level field and no DataStore or key change. Axiom levels go into the existing `data.Weapons` map like any weapon. Premium ownership is not saved (see C). Existing Terran ownership and levels are untouched.

**UI: Axiom terminal.** It extends the current list, which stays as it is, by opening a panel from any Axiom row:
- **Look:** white and pale-gold frame, cyan glow lines, angular cut corners, a scan-line header "AXIOM ARMOURY // <WEAPON>".
- **Model:** the weapon itself, slowly turning in a ViewportFrame.
- **Progress:** 16 pips; 1-9 cyan "FREE", 10-16 gold "PREMIUM" with a lock until unlocked.
- **Stats:** current against next level for damage, fire rate, capacity, reload, range, plus the weapon's special stat. Changes are highlighted with ▲.
- **Next upgrade:** its name and benefit, the cash cost, and an UPGRADE button.
- **Premium:** an "UNLOCK PREMIUM: R$ X" button with the line "One-time purchase. Unlocks levels 10-16 for this weapon permanently; each level still costs cash."

**Testing:**
- **Studio Play** per weapon: equip, first and third person, firing, damage on soldiers, turrets and airships, reload/recovery and animations.
- **Levels:** set to 0, 9 and 16 with a Studio-only test command, checking damage and stats each time.
- **Premium gate:** pass not owned must refuse levels 10-16; Studio has a test mode for pass purchases.
- **Save:** rejoin keeps levels; a Terran save loads unchanged.
- **Faction lock:** a non-Axiom player is refused buy, upgrade, equip and fire on the server.
- **2-player local server:** PvP, splash and Disruption; Coherence Limit (a body shot never kills from full health at sniper Lv 0, 9 and 16 against each armour tier) and the headshot table above. PvP Disruption is wired only after I have read `PvPHook` in Studio (the guard needs the target's max health and the damage the hook really applies).
- **Disruption:** a disrupted target takes +10% (Lv 0) to +25% (Lv 16) from rifle/SMG fire; the Coherence Sniper does exactly the same body and headshot damage to disrupted and undisrupted targets; a Lv 16 Annihilator direct hit and a point-blank all-pellet shotgun blast on disrupted targets in every armour tier at Lv 0 and Lv 20 kill only where they also kill without Disruption.
- **Bundle:** owning only the bundle unlocks levels 10-16 on all eight weapons; owning neither keeps them locked.
- **Ammo validation:** in `"log"` mode, play every Terran and Axiom gun (normal fire, empty-mag auto reload, manual reload, swapping mid-reload, death and respawn, high fire rate, simulated lag in Studio): zero logged refusals. In `"enforce"` mode, a test script that fires without reloading is refused after the magazine empties.
- **Terran regression:** Terran prices, upgrade costs, damage at Lv 0/9/20, magazines and reloads are identical to before (checked against the current values).
- **Performance:** 8 players holding Axiom weapons.

### E. Risk assessment

| Risk | Impact | Mitigation |
|---|---|---|
| **Removing an Axiom id from Config later drops its saved levels** (the loader drops unknown ids) | Lost progress | Never remove ids; a retired weapon stays in `Config.Weapons`, just hidden |
| Player leaves the Axiom faction | Keeps ownership but can't use the weapon (existing rule); the loadout falls back to TD Breach | Existing behaviour; the terminal says "Axiom only" |
| Roblox ownership API down at join | Premium looks locked | Retry, show "verifying", never remove levels |
| **Ammo is client-side only** (existing) | An exploiter can skip reloads | Fixed by server-side validation above, introduced in log-only mode first so it can't break Terran guns; switchable off |
| Ammo validation refuses a legitimate shot | A player's gun stops firing | Lenient by design (15% reload margin, one round of slack), log-only phase first, instant off switch |
| `PvPHook` lives in the place, not the repo | PvP splash and Disruption can't be checked from code | I need to read it in Studio before wiring Disruption into PvP |
| `ProcessReceipt` has no duplicate-receipt guard (existing, other products) | Not caused by this work | Game passes avoid it; worth fixing separately |
| 200-local limit in GameServer / ClientUI | Script fails to compile | All new code in `L.*` / `R.*` / new modules; checked before testing |
| Old Axiom rigs in `WeaponRigs.lua` | Wrong reload animations | Regenerated for the new ids |
| Performance | 8 weapons x 2-5 MeshParts, about 7-10K triangles each, 4 textures of 1024 per weapon | Same scale as the Terran set; textures are shared between a weapon's parts |
| Cut parts (cells, mag, pump) have rough closed edges | Visible only while moving | Short, small movements in the rigs; the SMG mag to be checked in Studio first |

### Implementation safeguards (as you set them)

- No DataStore key change, no progress wipe, no save migration.
- No change to the map or unrelated systems; Terran weapons and their progression untouched; no weapon id removed or renamed.
- New code stays within the Luau local limits (`L.*` / `R.*` / new modules).
- `PvPHook` read in Studio before PvP Disruption is built.
- All eight weapons tested: upgrades, saving, faction restrictions, multiplayer combat and performance.
- No commit beyond the checkpoint above without your approval; nothing pushed, merged or published.

### Still open for your review

1. Revision 3 as a whole (Sniper and Blade progression, sniper ignores Disruption).
2. **The Disruption one-shot guard** for all weapons (new mechanic).
3. Leave the Annihilator and point-blank shotgun ceilings as they are (at their Terran counterparts' level), or lower them?

Done: backup in `NukeACountry\checkpoints\2026-12-11_level0-buildings` (2,177 files, 2.8 GB, verified), checkpoint commit `18291ba` on `level0-buildings`, branch `axiom-arsenal` created. Binaries were kept out of git (on disk and in the backup).

## 5. Terran (Human Union models), Kethar Dominion, Veydran Ascendancy: stats and prices (draft for approval, 2026-12-12)

> **Superseded by section R (approved 2026-12-12).** The level-0 stats in the game now come from
> R.5 (`tools/gen_weapon_config.py`). The prices in 5.C are used as they are. The level tables below
> are the old draft and still need regenerating from the new base stats.

Not implemented. Every number below is generated by `tools/weapon_balance.py` from the game's own
formulas (the same rules as the Axiom plan), so the plan and the future Config entries come from
one source. Rerun it after any change: `python tools/weapon_balance.py` writes
`tools/weapon_balance_out.md`, which is pasted here.

**Decided by the owner, 2026-12-12:**
- **No new faction.** The Terran Directorate are the humans. The owner's Human Union models
  **replace the TD guns** as the Terran arsenal (`Faction = "Terran"`).
- **Every faction's guns are exclusive to that faction** (Axiom, Terran, Kethar, Veydran).
- **Each faction's pistol is free and is that faction's default weapon:** Terran HU-6 Sidearm,
  Axiom A-22 Laser Pistol, Kethar Hellforged Plasma, Veydran Plasma Pistol. The TD Breacher
  hatchet stays as the one free melee shared by everyone (there is no human melee model).
- **16 levels for every faction**, Terran included (1-9 cash, 10-16 need the weapon's pass).
- **Human display names** moved away from Halo designations (ids unchanged): M6C → HU-6 Sidearm,
  M7 → HU-7 SMG, MASC → HU-MASC Battle Rifle, M90 → HU-90 Shotgun, SRS99 → HU-99 Anti-Materiel
  Rifle, M739 → HU-39 Squad LMG, M16 → HU-16 Grenade Launcher, M41 → HU-41 Rocket Launcher.
- The game is not released, so no player saves need protecting from these changes. The DataStore
  key still stays as it is, and the owner's test saves are carried over (below).

**What that means in the game:**
- The 6 TD guns with a Human replacement leave the shop: Breach → HU-MASC Battle Rifle, Raptor →
  HU-7 SMG, Vanguard → HU-6 Sidearm, Hammer → HU-90 Shotgun, Longshot → HU-99, Bastion → HU-41.
  Their entries in `Config.WeaponRenames` carry any test-save levels over (capped at 16). The TD
  meshes and Blender files are kept, not deleted.
- The TD guns' stats stay in this plan as the **balance baseline** ("Terran counterpart" below),
  because every faction is measured against them.
- Default loadout depends on the faction: its free pistol + the TD Breacher. A player with no
  faction yet gets the TD Breacher only, until they pick.
- **Free pistols:** unlock price $0, but upgrades are priced as a $15K weapon (a new
  `UpgradeBase = 15000` field). Without it the game's formula, max(price, $2K), would make pistol
  upgrades about 7x cheaper than the approved Axiom pistol's. This changes the approved A-22 price
  from $15K to free; its upgrade costs in section 4 stay the same.

**Proposed (please confirm):**
- **Snipers** (HU-99, Bloodspike, Beam Sniper) use the Axiom sniper's lethality rules: a body shot
  never kills a player from full health (90% cap) and headshots go from x2 to x2.2.
- **Faction feel through base stats:** Terran: big magazines, quick reloads, dependable. Kethar:
  heavy hits, slower fire, looser spread. Veydran: accurate plasma, fast cycling (plus its
  existing +10% damage bonus).
- **Signature mechanics** (like Axiom's Disruption) come later, as a separate phase. Ideas:
  Terran *Field Resupply* (a kill refills 25% of the magazine), Kethar *Bleed* (short
  damage-over-time; not snipers), Veydran *Overcharge* (5 hits on one target in 2 s make the next
  hit +30%). Kethar and Veydran use the same one-shot guard as Disruption. The DPS numbers leave
  these out, as the Axiom numbers leave out Disruption.
- **Axiom Cataclysm and Singularity:** no stats yet; kept as Legendary / Mythic candidates
  (section 6).
- **Shotguns** one-shot an unarmoured player at point blank (all pellets hitting), as the approved
  Axiom Rupture Shotgun does. The TD Hammer needed two. Armour changes this (section 4 has the
  armour tiers). Say if you want them under 100 per blast instead.

### Implementation order (once approved)

1. **Shared weapon engine** (Axiom plan section D, made faction-generic): `Config.WeaponStats`
   (every stat at a level from an `Upgrades` list), `MaxLevel = 16` / `FreeLevels = 9`,
   `UpgradeBase`, `Config.WeaponPasses` per weapon plus `Config.FactionBundlePass[faction]`, the
   server-side premium gate, the save clamp per weapon, faction default loadouts, client stats,
   and Lv x/16 + PREMIUM in the shop rows. Server ammo validation ships in `"log"` mode.
2. **Weapon data:** all 35 entries (8 Axiom + 27 here) in `Config.Weapons` / `WeaponOrder`,
   generated from `tools/weapon_balance.py` and the Axiom tables, so nothing is retyped by hand.
   The 6 replaced TD guns go to `Config.WeaponRenames`; TD Breacher stays, shared. Pass ids stay
   `0` (shown as COMING SOON) until you create the passes.
3. **Test in Studio:** every weapon at levels 0 / 9 / 16, faction locks, default loadouts per
   faction, the premium gate, saves, and that the TD Breacher is unchanged.
4. **Later, separately approved:** signature mechanics, faction upgrade terminals (the Axiom
   terminal design, re-skinned per faction), sounds (asset ids from you), Legendary / Mythic.

Rules as always: no DataStore or key change, no top-level locals in GameServer/ClientUI, no commit
or merge without your approval.

### 5.A Base statistics (level 0) and prices

| Weapon | Game id | Faction | Slot / class | Damage | Headshot | Fire interval | Capacity | Reload | Range | Spread | Recoil | Special | Price | Robux unlock |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| HU-6 Sidearm | HumanM6CSidearm | Terran | Primary / Hand Cannon | 30 | x2 | 0.32s | 12 | 1.3s | 450 | 0.005 | 0.3 | Semi-auto service pistol; quick reload. | FREE | R$ 149 |
| HU-7 SMG | HumanM7SMG | Terran | Primary / SMG | 9 | x2 | 0.06s | 60 | 1.6s | 240 | 0.03 | 0.35 | Compact SMG with a 60-round magazine. | $50K | R$ 199 |
| HU-MASC Battle Rifle | HumanMASCBattleRifle | Terran | Primary / Pulse Rifle | 17 x3 burst | x2 | 0.36s | 12 | 1.8s | 550 | 0.006 | 0.4 | 3-round burst, accurate at range. Magazine counts bursts. | $40K | R$ 199 |
| HU-90 Shotgun | HumanM90Shotgun | Terran | Special / Shotgun | 10 x10 | x2 | 0.85s | 8 | 2.6s | 160 | 0.06 | 0.9 | 10-pellet pump shotgun, 8 shells. | $100K | R$ 299 |
| HU-99 Anti-Materiel Rifle | HumanSRS99Sniper | Terran | Special / Sniper Rifle | 125 | x2 | 1.5s | 4 | 2.2s | 1700 | 0 | 0.9 | Heavy anti-materiel sniper. Sniper lethality rules (Coherence Limit) apply. | $200K | R$ 399 |
| HU-39 Squad LMG | HumanM739LMG | Terran | Heavy / Machine Gun | 12 | x2 | 0.085s | 100 | 3.6s | 450 | 0.025 | 0.4 | 100-round belt; long reload. | $250K | R$ 399 |
| HU-16 Grenade Launcher | HumanM16GrenadeLauncher | Terran | Special / Grenade Launcher | 65 (14-stud blast) | - | 0.9s | 4 | 2.6s | 500 | 0 | 0.9 | 4-round drum of grenades (14-stud blast). Players take 60% as splash. | $250K | R$ 399 |
| HU-41 Rocket Launcher | HumanM41RocketLauncher | Terran | Heavy / Rocket Launcher | 190 (26-stud blast) | - | 2.4s | 2 | 3s | 900 | 0 | 0.9 | Twin-tube rocket launcher (26-stud blast). | $1.25M | R$ 499 |
| Rupture SMG | KetharRuptureSMG | Kethar | Primary / SMG | 12 | x2 | 0.075s | 36 | 1.6s | 220 | 0.04 | 0.4 | Hard-hitting, wild SMG. | $50K | R$ 199 |
| Dominion Repeater | KetharDominionRepeater | Kethar | Primary / Auto Rifle | 22 | x2 | 0.15s | 28 | 1.9s | 450 | 0.016 | 0.45 | Slow, heavy-calibre auto rifle. | $40K | R$ 199 |
| Hellforged Plasma | KetharHellforgedPlasma | Kethar | Primary / Hand Cannon | 48 | x2 | 0.46s | 8 | 1.8s | 450 | 0.006 | 0.5 | Eight heavy plasma bolts per cell. | FREE | R$ 149 |
| Ravager Shotgun | KetharRavagerShotgun | Kethar | Special / Shotgun | 17 x7 | x2 | 0.9s | 5 | 2.4s | 140 | 0.07 | 0.9 | 7 jagged slugs; brutal up close. | $100K | R$ 299 |
| Bloodspike Sniper | KetharBloodspikeSniper | Kethar | Special / Sniper Rifle | 145 | x2 | 1.7s | 4 | 2.8s | 1500 | 0 | 0.9 | Spike-throwing sniper. Sniper lethality rules apply. | $200K | R$ 399 |
| Scrapfire LMG | KetharScrapfireLMG | Kethar | Heavy / Machine Gun | 15 | x2 | 0.1s | 80 | 3.8s | 400 | 0.035 | 0.45 | Scrap-fed LMG, 80 rounds. | $250K | R$ 399 |
| Scourge Launcher | KetharScourgeLauncher | Kethar | Heavy / Drum Launcher | 52 (12-stud blast) | - | 0.7s | 6 | 2.8s | 600 | 0 | 0.9 | 6-shot drum of bio-charges (12-stud blast). | $1M | R$ 499 |
| Crimson Annihilator | KetharCrimsonAnnihilator | Kethar | Heavy / Rocket Launcher | 210 (22-stud blast) | - | 2.8s | 2 | 2.8s | 900 | 0 | 0.9 | Bigger hit, tighter blast (22 studs) than a rocket. | $1.25M | R$ 499 |
| Energy Mace | KetharEnergyMace | Kethar | Melee / Energy Mace | 70 | - | 0.75s | - | - | 11 | 0 | 0 | Heavy swings that hit everything in a short cone. Lunge 28. | $1M | R$ 499 |
| Plasma Pistol | VeydranPlasmaPistol | Veydran | Primary / Hand Cannon | 26 | x2 | 0.28s | 14 | 1.5s | 450 | 0.004 | 0.3 | Rapid, precise plasma sidearm. | FREE | R$ 149 |
| Plasma SMG | VeydranPlasmaSMG | Veydran | Primary / SMG | 10 | x2 | 0.07s | 44 | 1.5s | 240 | 0.025 | 0.35 | Plasma SMG; tighter than most. | $50K | R$ 199 |
| Plasma Rifle | VeydranPlasmaRifle | Veydran | Primary / Auto Rifle | 17 | x2 | 0.12s | 36 | 1.7s | 480 | 0.01 | 0.35 | Steady plasma auto rifle. | $40K | R$ 199 |
| Crystal Rifle | VeydranCrystalRifle | Veydran | Primary / Pulse Rifle | 16 x3 burst | x2 | 0.34s | 14 | 1.9s | 550 | 0.006 | 0.4 | 3-shard burst. Magazine counts bursts. | $40K | R$ 199 |
| Trace Rifle | VeydranTraceRifle | Veydran | Special / Auto Rifle | 6.5 | x2 | 0.04s | 90 | 2.2s | 600 | 0.002 | 0.15 | Continuous beam: very fast, pin-point, long range. | $250K | R$ 399 |
| Crystal Shotgun | VeydranCrystalShotgun | Veydran | Special / Shotgun | 13 x8 | x2 | 0.85s | 6 | 2.3s | 170 | 0.05 | 0.9 | 8 crystal shards, tighter spread. | $100K | R$ 299 |
| Beam Sniper | VeydranBeamSniper | Veydran | Special / Sniper Rifle | 115 | x2 | 1.3s | 4 | 2.4s | 1700 | 0 | 0.8 | Fast-cycling beam sniper. Sniper lethality rules apply. | $200K | R$ 399 |
| Plasma Launcher | VeydranPlasmaLauncher | Veydran | Heavy / Drum Launcher | 78 (16-stud blast) | - | 0.9s | 4 | 2.6s | 700 | 0 | 0.9 | 4 plasma orbs per charge (16-stud blast). | $1M | R$ 499 |
| Gravity Hammer | VeydranGravityHammer | Veydran | Melee / Gravity Hammer | 95 | - | 1.05s | - | - | 13 | 0 | 0 | Slow, crushing swings with longer reach. Lunge 22. | $1M | R$ 499 |
| Energy Blade | VeydranEnergyBlade | Veydran | Melee / Energy Blade | 55 | - | 0.60s | - | - | 11 | 0 | 0 | Fast cuts and the longest lunge. Lunge 40. | $1M | R$ 499 |

Human Union weapons are the Terran arsenal, so Terran's existing faction bonus (-10% weapon prices) applies to their price and upgrades. Pistols are free to unlock; their upgrades cost the same as a $15K weapon.

### 5.A2 Stat sheet: every faction weapon at level 0

Accuracy: 100 = pin-point (spread 0), each 0.01 of spread costs 8 points. Fire rate in rounds per minute (bursts count every round). Time to kill: a 100-health player with no armour, body shots, every pellet hitting, before any reload (snipers: 2 shots because of the Coherence Limit). Splash weapons: direct hit only. DPS: sustained, reloads included.

| Faction | Weapon | Slot / class | Damage per shot | Accuracy | Fire rate (RPM) | Range (studs) | Magazine | Reload | DPS | Time to kill (shots) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Axiom | A-22 Laser Pistol | Primary / Hand Cannon | 24 | 95 | 250 | 450 | 15 | 1.4s | 72 | 0.96s (5) |
| Axiom | A-71 Particle Rifle | Primary / Auto Rifle | 17 | 92 | 500 | 500 | 36 | 2.0s | 97 | 0.60s (6) |
| Axiom | A-91 Convergence SMG | Primary / SMG | 11 | 76 | 800 | 230 | 48 | 2.0s | 94 | 0.67s (10) |
| Axiom | A-63 Rupture Shotgun | Special / Shotgun | 12 x9 | 56 | 71 | 150 | 6 | 2.4s | 86 | 0.00s (1) |
| Axiom | A-150 Coherence Sniper | Special / Sniper Rifle | 120 | 100 | 41 | 1600 | 5 | 2.8s | 60 | 1.45s (2) |
| Axiom | A-54 Disruptor | Special / Pulse Rifle | 60 (blast 6) | 94 | 109 | 400 | 12 | 2.4s | 80 | 0.55s (2) |
| Axiom | A-180 Annihilator RPG | Heavy / Rocket Launcher | 220 (blast 26) | 100 | 24 | 900 | 2 | 3.4s | 52 | 0.00s (1) |
| Axiom | A-80 Solstice Blade | Melee / Hard-Light Blade | 85 | - | 71 swings | 12 (lunge 0) | - | - | 100 | 0.85s (2) |
| Terran (Human Union) | HU-6 Sidearm | Primary / Hand Cannon | 30 | 96 | 188 | 450 | 12 | 1.3s | 70 | 0.96s (4) |
| Terran (Human Union) | HU-7 SMG | Primary / SMG | 9 | 76 | 1000 | 240 | 60 | 1.6s | 104 | 0.66s (12) |
| Terran (Human Union) | HU-MASC Battle Rifle | Primary / Pulse Rifle | 17 | 95 | 500 (burst 3) | 550 | 12 | 1.8s | 100 | 0.50s (6) |
| Terran (Human Union) | HU-90 Shotgun | Special / Shotgun | 10 x10 | 52 | 71 | 160 | 8 | 2.6s | 85 | 0.00s (1) |
| Terran (Human Union) | HU-99 Anti-Materiel Rifle | Special / Sniper Rifle | 125 | 100 | 40 | 1700 | 4 | 2.2s | 61 | 1.50s (2) |
| Terran (Human Union) | HU-39 Squad LMG | Heavy / Machine Gun | 12 | 80 | 706 | 450 | 100 | 3.6s | 99 | 0.68s (9) |
| Terran (Human Union) | HU-16 Grenade Launcher | Special / Grenade Launcher | 65 (blast 14) | 100 | 67 | 500 | 4 | 2.6s | 42 | 0.90s (2) |
| Terran (Human Union) | HU-41 Rocket Launcher | Heavy / Rocket Launcher | 190 (blast 26) | 100 | 25 | 900 | 2 | 3.0s | 49 | 0.00s (1) |
| Kethar | Rupture SMG | Primary / SMG | 12 | 68 | 800 | 220 | 36 | 1.6s | 100 | 0.60s (9) |
| Kethar | Dominion Repeater | Primary / Auto Rifle | 22 | 87 | 400 | 450 | 28 | 1.9s | 101 | 0.60s (5) |
| Kethar | Hellforged Plasma | Primary / Hand Cannon | 48 | 95 | 130 | 450 | 8 | 1.8s | 70 | 0.92s (3) |
| Kethar | Ravager Shotgun | Special / Shotgun | 17 x7 | 44 | 67 | 140 | 5 | 2.4s | 86 | 0.00s (1) |
| Kethar | Bloodspike Sniper | Special / Sniper Rifle | 145 | 100 | 35 | 1500 | 4 | 2.8s | 60 | 1.70s (2) |
| Kethar | Scrapfire LMG | Heavy / Machine Gun | 15 | 72 | 600 | 400 | 80 | 3.8s | 102 | 0.60s (7) |
| Kethar | Scourge Launcher | Heavy / Drum Launcher | 52 (blast 12) | 100 | 86 | 600 | 6 | 2.8s | 45 | 0.70s (2) |
| Kethar | Crimson Annihilator | Heavy / Rocket Launcher | 210 (blast 22) | 100 | 21 | 900 | 2 | 2.8s | 50 | 0.00s (1) |
| Kethar | Energy Mace | Melee / Energy Mace | 70 | - | 80 swings | 11 (lunge 28) | - | - | 93 | 0.75s (2) |
| Veydran | Plasma Pistol | Primary / Hand Cannon | 26 | 97 | 214 | 450 | 14 | 1.5s | 67 | 0.84s (4) |
| Veydran | Plasma SMG | Primary / SMG | 10 | 80 | 857 | 240 | 44 | 1.5s | 96 | 0.63s (10) |
| Veydran | Plasma Rifle | Primary / Auto Rifle | 17 | 92 | 500 | 480 | 36 | 1.7s | 102 | 0.60s (6) |
| Veydran | Crystal Rifle | Primary / Pulse Rifle | 16 | 95 | 529 (burst 3) | 550 | 14 | 1.9s | 101 | 0.68s (7) |
| Veydran | Trace Rifle | Special / Auto Rifle | 6.5 | 98 | 1500 | 600 | 90 | 2.2s | 101 | 0.60s (16) |
| Veydran | Crystal Shotgun | Special / Shotgun | 13 x8 | 60 | 71 | 170 | 6 | 2.3s | 84 | 0.00s (1) |
| Veydran | Beam Sniper | Special / Sniper Rifle | 115 | 100 | 46 | 1700 | 4 | 2.4s | 61 | 1.30s (2) |
| Veydran | Plasma Launcher | Heavy / Drum Launcher | 78 (blast 16) | 100 | 67 | 700 | 4 | 2.6s | 50 | 0.90s (2) |
| Veydran | Gravity Hammer | Melee / Gravity Hammer | 95 | - | 57 swings | 13 (lunge 22) | - | - | 90 | 1.05s (2) |
| Veydran | Energy Blade | Melee / Energy Blade | 55 | - | 100 swings | 11 (lunge 40) | - | - | 92 | 0.60s (2) |
| Terran (shared) | TD Breacher | Melee / Hatchet | 40 | - | 120 swings | 10 (lunge 30) | - | - | 80 | 1.00s (3) |

### 5.B Power check against the Terran set (sustained DPS, reloads included, one target, body shots)

| Weapon | Counterpart | Terran Lv 0 | Lv 0 | vs Terran (target +10..25%) | Lv 9 | Terran Lv 9 / 10 | Lv 16 | Target (x3.57) | Lv 16 vs target | Damage steps (free / premium) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| HU-6 Sidearm | Vanguard | 59 | 70 | +18% | 127 | 123 / 131 | 211 | 212 | -0.3% | +14% / +18% |
| HU-7 SMG | Raptor | 84 | 104 | +23% | 181 | 175 / 185 | 303 | 301 | +0.8% | +12% / +17% |
| HU-MASC Battle Rifle | Breach | 88 | 100 | +14% | 187 | 182 / 193 | 315 | 312 | +0.8% | +15% / +19% |
| HU-90 Shotgun | Hammer | 75 | 85 | +13% | 162 | 157 / 166 | 268 | 269 | -0.4% | +15% / +18% |
| HU-99 Anti-Materiel Rifle | Longshot | 53 | 61 | +14% | 114 | 111 / 117 | 191 | 191 | +0.0% | +13% / +17% |
| HU-39 Squad LMG | Breach | 88 | 99 | +13% | 187 | 182 / 193 | 310 | 312 | -0.7% | +15% / +18% |
| HU-16 Grenade Launcher | Bastion x0.85 | 38 | 42 | +11% | 81 | 79 / 83 | 136 | 135 | +0.8% | +12% / +16% |
| HU-41 Rocket Launcher | Bastion | 44 | 49 | +10% | 95 | 92 / 98 | 159 | 159 | +0.3% | +10% / +15% |
| Rupture SMG | Raptor | 84 | 100 | +19% | 179 | 175 / 185 | 300 | 301 | -0.2% | +12% / +17% |
| Dominion Repeater | Breach | 88 | 101 | +15% | 187 | 182 / 193 | 313 | 312 | +0.1% | +14% / +18% |
| Hellforged Plasma | Vanguard | 59 | 70 | +18% | 128 | 123 / 131 | 213 | 212 | +0.3% | +13% / +17% |
| Ravager Shotgun | Hammer | 75 | 86 | +14% | 163 | 157 / 166 | 269 | 269 | -0.1% | +13% / +16% |
| Bloodspike Sniper | Longshot | 53 | 60 | +13% | 114 | 111 / 117 | 191 | 191 | +0.2% | +13% / +17% |
| Scrapfire LMG | Breach | 88 | 102 | +16% | 188 | 182 / 193 | 314 | 312 | +0.6% | +14% / +18% |
| Scourge Launcher | Bastion x0.9 | 40 | 45 | +11% | 86 | 83 / 88 | 142 | 143 | -0.7% | +14% / +16% |
| Crimson Annihilator | Bastion | 44 | 50 | +13% | 94 | 92 / 98 | 157 | 159 | -0.9% | +10% / +15% |
| Energy Mace | Breacher | 80 | 93 | +17% | 172 | 166 / 176 | 288 | 286 | +0.7% | +16% / +20% |
| Plasma Pistol | Vanguard | 59 | 67 | +13% | 128 | 123 / 131 | 213 | 212 | +0.4% | +16% / +19% |
| Plasma SMG | Raptor | 84 | 96 | +14% | 181 | 175 / 185 | 301 | 301 | +0.0% | +15% / +18% |
| Plasma Rifle | Breach | 88 | 102 | +16% | 187 | 182 / 193 | 313 | 312 | +0.3% | +14% / +18% |
| Crystal Rifle | Breach | 88 | 101 | +15% | 188 | 182 / 193 | 315 | 312 | +0.8% | +15% / +19% |
| Trace Rifle | Breach | 88 | 101 | +15% | 188 | 182 / 193 | 310 | 312 | -0.6% | +14% / +17% |
| Crystal Shotgun | Hammer | 75 | 84 | +12% | 160 | 157 / 166 | 269 | 269 | +0.0% | +14% / +18% |
| Beam Sniper | Longshot | 53 | 61 | +13% | 115 | 111 / 117 | 190 | 191 | -0.3% | +13% / +16% |
| Plasma Launcher | Bastion | 44 | 50 | +13% | 94 | 92 / 98 | 160 | 159 | +0.9% | +11% / +16% |
| Gravity Hammer | Breacher | 80 | 90 | +13% | 171 | 166 / 176 | 288 | 286 | +0.8% | +17% / +21% |
| Energy Blade | Breacher | 80 | 92 | +15% | 173 | 166 / 176 | 287 | 286 | +0.5% | +17% / +20% |

Counterparts without a Terran equivalent: LMGs are measured against the TD Breach, the Grenade Launcher against the TD Bastion x0.85, the Scourge Launcher against the Bastion x0.9. Splash, headshots and burst damage before a reload are not in these numbers (as in the Axiom plan).

### 5.C Prices, upgrade costs and Robux

| Weapon | Price | Cash to reach Lv 9 | Cash to reach Lv 16 | Robux unlock (Lv 10-16) |
|---|---:|---:|---:|---:|
| HU-6 Sidearm | FREE (faction default) | $762K | $20.7M | R$ 149 |
| HU-7 SMG | $45K ($50K list) | $2.54M | $69.1M | R$ 199 |
| HU-MASC Battle Rifle | $36K ($40K list) | $2.03M | $55.3M | R$ 199 |
| HU-90 Shotgun | $90K ($100K list) | $5.08M | $138M | R$ 299 |
| HU-99 Anti-Materiel Rifle | $180K ($200K list) | $10.2M | $277M | R$ 399 |
| HU-39 Squad LMG | $225K ($250K list) | $12.7M | $346M | R$ 399 |
| HU-16 Grenade Launcher | $225K ($250K list) | $12.7M | $346M | R$ 399 |
| HU-41 Rocket Launcher | $1.12M ($1.25M list) | $63.5M | $1.73B | R$ 499 |
| Rupture SMG | $50K | $2.82M | $76.8M | R$ 199 |
| Dominion Repeater | $40K | $2.26M | $61.5M | R$ 199 |
| Hellforged Plasma | FREE (faction default) | $846K | $23M | R$ 149 |
| Ravager Shotgun | $100K | $5.64M | $154M | R$ 299 |
| Bloodspike Sniper | $200K | $11.3M | $307M | R$ 399 |
| Scrapfire LMG | $250K | $14.1M | $384M | R$ 399 |
| Scourge Launcher | $1M | $56.4M | $1.54B | R$ 499 |
| Crimson Annihilator | $1.25M | $70.5M | $1.92B | R$ 499 |
| Energy Mace | $1M | $56.4M | $1.54B | R$ 499 |
| Plasma Pistol | FREE (faction default) | $846K | $23M | R$ 149 |
| Plasma SMG | $50K | $2.82M | $76.8M | R$ 199 |
| Plasma Rifle | $40K | $2.26M | $61.5M | R$ 199 |
| Crystal Rifle | $40K | $2.26M | $61.5M | R$ 199 |
| Trace Rifle | $250K | $14.1M | $384M | R$ 399 |
| Crystal Shotgun | $100K | $5.64M | $154M | R$ 299 |
| Beam Sniper | $200K | $11.3M | $307M | R$ 399 |
| Plasma Launcher | $1M | $56.4M | $1.54B | R$ 499 |
| Gravity Hammer | $1M | $56.4M | $1.54B | R$ 499 |
| Energy Blade | $1M | $56.4M | $1.54B | R$ 499 |

| Faction bundle | Weapons | Separately | Bundle (about 68%, as Axiom) |
|---|---:|---:|---:|
| Human Union Arsenal | 8 | R$ 2,542 | R$ 1,699 |
| Kethar Dominion Arsenal | 9 | R$ 3,141 | R$ 2,099 |
| Veydran Ascendancy Arsenal | 10 | R$ 3,340 | R$ 2,299 |

### 5.D Upgrade progression: all 16 levels

Same structure for every weapon: damage at Lv 1, 4, 6, 8 (free) and 10, 12, 15, 16 (premium); the other levels improve one or two other stats. Level costs are the game's `Config.WeaponUpgradeCost`, unchanged (Human weapons x0.9 from the Terran faction bonus).

#### Human Union (Terran faction arsenal)

**HU-6 Sidearm** (`HumanM6CSidearm`), premium unlock R$ 149

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Match-grade rounds | +14% damage | $6.75K | 34.2 | 0.320s | 12 | 1.30s |
| 2 | FREE | Stabiliser | -15% spread | $10.8K | 34.2 | 0.320s | 12 | 1.30s |
| 3 | FREE | Extended magazine | +1 capacity | $17.3K | 34.2 | 0.320s | 13 | 1.30s |
| 4 | FREE | Match-grade rounds II | +14% damage | $27.6K | 38.4 | 0.320s | 13 | 1.30s |
| 5 | FREE | Tuned action | +6% fire rate | $44.2K | 38.4 | 0.302s | 13 | 1.30s |
| 6 | FREE | Match-grade rounds III | +14% damage | $70.8K | 42.6 | 0.302s | 13 | 1.30s |
| 7 | FREE | Quick-change kit | -10% reload time | $113K | 42.6 | 0.302s | 13 | 1.17s |
| 8 | FREE | Match-grade rounds IV | +14% damage | $181K | 46.8 | 0.302s | 13 | 1.17s |
| 9 | FREE | Tuned action + mag | +6% fire rate, +1 capacity | $290K | 46.8 | 0.285s | 14 | 1.17s |
| 10 | PREMIUM | Armour-piercing rounds | +18% damage | $464K | 52.2 | 0.285s | 14 | 1.17s |
| 11 | PREMIUM | Tuned action II | +6% fire rate | $742K | 52.2 | 0.269s | 14 | 1.17s |
| 12 | PREMIUM | Armour-piercing rounds II | +18% damage | $1.19M | 57.6 | 0.269s | 14 | 1.17s |
| 13 | PREMIUM | Marksman optic | +0.25x headshot, -10% spread | $1.9M | 57.6 | 0.269s | 14 | 1.17s |
| 14 | PREMIUM | Extended magazine + quick-change | +1 capacity, -10% reload time | $3.04M | 57.6 | 0.269s | 15 | 1.05s |
| 15 | PREMIUM | Armour-piercing rounds III | +18% damage | $4.86M | 63.0 | 0.269s | 15 | 1.05s |
| 16 | PREMIUM | CAPSTONE Veteran's edge | +18% damage, +6% fire rate | $7.78M | 68.4 | 0.253s | 15 | 1.05s |

**HU-7 SMG** (`HumanM7SMG`), premium unlock R$ 199

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Match-grade rounds | +12% damage | $22.5K | 10.1 | 0.060s | 60 | 1.60s |
| 2 | FREE | Stabiliser | -15% spread | $36K | 10.1 | 0.060s | 60 | 1.60s |
| 3 | FREE | Extended magazine | +6 capacity | $57.6K | 10.1 | 0.060s | 66 | 1.60s |
| 4 | FREE | Match-grade rounds II | +12% damage | $92.2K | 11.2 | 0.060s | 66 | 1.60s |
| 5 | FREE | Tuned action | +6% fire rate | $147K | 11.2 | 0.057s | 66 | 1.60s |
| 6 | FREE | Match-grade rounds III | +12% damage | $236K | 12.2 | 0.057s | 66 | 1.60s |
| 7 | FREE | Quick-change kit | -10% reload time | $377K | 12.2 | 0.057s | 66 | 1.44s |
| 8 | FREE | Match-grade rounds IV | +12% damage | $604K | 13.3 | 0.057s | 66 | 1.44s |
| 9 | FREE | Tuned action + mag | +6% fire rate, +6 capacity | $966K | 13.3 | 0.053s | 72 | 1.44s |
| 10 | PREMIUM | Armour-piercing rounds | +17% damage | $1.55M | 14.9 | 0.053s | 72 | 1.44s |
| 11 | PREMIUM | Tuned action II | +6% fire rate | $2.47M | 14.9 | 0.050s | 72 | 1.44s |
| 12 | PREMIUM | Armour-piercing rounds II | +17% damage | $3.96M | 16.4 | 0.050s | 72 | 1.44s |
| 13 | PREMIUM | Marksman optic | +0.25x headshot, -10% spread | $6.33M | 16.4 | 0.050s | 72 | 1.44s |
| 14 | PREMIUM | Extended magazine + quick-change | +6 capacity, -10% reload time | $10.1M | 16.4 | 0.050s | 78 | 1.30s |
| 15 | PREMIUM | Armour-piercing rounds III | +17% damage | $16.2M | 17.9 | 0.050s | 78 | 1.30s |
| 16 | PREMIUM | CAPSTONE Veteran's edge | +17% damage, +6% fire rate | $25.9M | 19.4 | 0.048s | 78 | 1.30s |

**HU-MASC Battle Rifle** (`HumanMASCBattleRifle`), premium unlock R$ 199

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Match-grade rounds | +15% damage | $18K | 19.5 | 0.360s | 12 | 1.80s |
| 2 | FREE | Stabiliser | -15% spread | $28.8K | 19.5 | 0.360s | 12 | 1.80s |
| 3 | FREE | Extended magazine | +1 capacity | $46.1K | 19.5 | 0.360s | 13 | 1.80s |
| 4 | FREE | Match-grade rounds II | +15% damage | $73.7K | 22.1 | 0.360s | 13 | 1.80s |
| 5 | FREE | Tuned action | +6% fire rate | $118K | 22.1 | 0.340s | 13 | 1.80s |
| 6 | FREE | Match-grade rounds III | +15% damage | $189K | 24.6 | 0.340s | 13 | 1.80s |
| 7 | FREE | Quick-change kit | -10% reload time | $302K | 24.6 | 0.340s | 13 | 1.62s |
| 8 | FREE | Match-grade rounds IV | +15% damage | $483K | 27.2 | 0.340s | 13 | 1.62s |
| 9 | FREE | Tuned action + mag | +6% fire rate, +1 capacity | $773K | 27.2 | 0.320s | 14 | 1.62s |
| 10 | PREMIUM | Armour-piercing rounds | +19% damage | $1.24M | 30.4 | 0.320s | 14 | 1.62s |
| 11 | PREMIUM | Tuned action II | +6% fire rate | $1.98M | 30.4 | 0.302s | 14 | 1.62s |
| 12 | PREMIUM | Armour-piercing rounds II | +19% damage | $3.17M | 33.7 | 0.302s | 14 | 1.62s |
| 13 | PREMIUM | Marksman optic | +0.25x headshot, -10% spread | $5.07M | 33.7 | 0.302s | 14 | 1.62s |
| 14 | PREMIUM | Extended magazine + quick-change | +1 capacity, -10% reload time | $8.11M | 33.7 | 0.302s | 15 | 1.46s |
| 15 | PREMIUM | Armour-piercing rounds III | +19% damage | $13M | 36.9 | 0.302s | 15 | 1.46s |
| 16 | PREMIUM | CAPSTONE Veteran's edge | +19% damage, +6% fire rate | $20.8M | 40.1 | 0.285s | 15 | 1.46s |

**HU-90 Shotgun** (`HumanM90Shotgun`), premium unlock R$ 299

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Match-grade rounds | +15% damage | $45K | 11.5 | 0.850s | 8 | 2.60s |
| 2 | FREE | Stabiliser | -15% spread | $72K | 11.5 | 0.850s | 8 | 2.60s |
| 3 | FREE | Extended magazine | +1 capacity | $115K | 11.5 | 0.850s | 9 | 2.60s |
| 4 | FREE | Match-grade rounds II | +15% damage | $184K | 13.0 | 0.850s | 9 | 2.60s |
| 5 | FREE | Tuned action | +6% fire rate | $295K | 13.0 | 0.802s | 9 | 2.60s |
| 6 | FREE | Match-grade rounds III | +15% damage | $472K | 14.5 | 0.802s | 9 | 2.60s |
| 7 | FREE | Quick-change kit | -10% reload time | $755K | 14.5 | 0.802s | 9 | 2.34s |
| 8 | FREE | Match-grade rounds IV | +15% damage | $1.21M | 16.0 | 0.802s | 9 | 2.34s |
| 9 | FREE | Tuned action + mag | +6% fire rate, +1 capacity | $1.93M | 16.0 | 0.756s | 10 | 2.34s |
| 10 | PREMIUM | Armour-piercing rounds | +18% damage | $3.09M | 17.8 | 0.756s | 10 | 2.34s |
| 11 | PREMIUM | Tuned action II | +6% fire rate | $4.95M | 17.8 | 0.714s | 10 | 2.34s |
| 12 | PREMIUM | Armour-piercing rounds II | +18% damage | $7.92M | 19.6 | 0.714s | 10 | 2.34s |
| 13 | PREMIUM | Marksman optic | -15% spread, +10% range | $12.7M | 19.6 | 0.714s | 10 | 2.34s |
| 14 | PREMIUM | Extended magazine + quick-change | +1 capacity, -10% reload time | $20.3M | 19.6 | 0.714s | 11 | 2.11s |
| 15 | PREMIUM | Armour-piercing rounds III | +18% damage | $32.4M | 21.4 | 0.714s | 11 | 2.11s |
| 16 | PREMIUM | CAPSTONE Veteran's edge | +18% damage, +6% fire rate | $51.9M | 23.2 | 0.673s | 11 | 2.11s |

**HU-99 Anti-Materiel Rifle** (`HumanSRS99Sniper`), premium unlock R$ 399

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Match-grade rounds | +13% damage | $90K | 141.2 | 1.500s | 4 | 2.20s |
| 2 | FREE | Stabiliser | -15% spread | $144K | 141.2 | 1.500s | 4 | 2.20s |
| 3 | FREE | Extended magazine | +1 capacity | $230K | 141.2 | 1.500s | 5 | 2.20s |
| 4 | FREE | Match-grade rounds II | +13% damage | $369K | 157.5 | 1.500s | 5 | 2.20s |
| 5 | FREE | Tuned action | +6% fire rate | $590K | 157.5 | 1.415s | 5 | 2.20s |
| 6 | FREE | Match-grade rounds III | +13% damage | $944K | 173.7 | 1.415s | 5 | 2.20s |
| 7 | FREE | Quick-change kit | -10% reload time | $1.51M | 173.7 | 1.415s | 5 | 1.98s |
| 8 | FREE | Match-grade rounds IV | +13% damage | $2.42M | 190.0 | 1.415s | 5 | 1.98s |
| 9 | FREE | Tuned action + mag | +6% fire rate, +1 capacity | $3.87M | 190.0 | 1.335s | 6 | 1.98s |
| 10 | PREMIUM | Armour-piercing rounds | +17% damage | $6.18M | 211.2 | 1.335s | 6 | 1.98s |
| 11 | PREMIUM | Tuned action II | +6% fire rate | $9.9M | 211.2 | 1.259s | 6 | 1.98s |
| 12 | PREMIUM | Armour-piercing rounds II | +17% damage | $15.8M | 232.5 | 1.259s | 6 | 1.98s |
| 13 | PREMIUM | Marksman optic | +0.1x headshot, -10% spread | $25.3M | 232.5 | 1.259s | 6 | 1.98s |
| 14 | PREMIUM | Extended magazine + quick-change | +1 capacity, -10% reload time | $40.5M | 232.5 | 1.259s | 7 | 1.78s |
| 15 | PREMIUM | Armour-piercing rounds III | +17% damage | $64.9M | 253.7 | 1.259s | 7 | 1.78s |
| 16 | PREMIUM | CAPSTONE Veteran's edge | +17% damage, +6% fire rate | $104M | 275.0 | 1.188s | 7 | 1.78s |

**HU-39 Squad LMG** (`HumanM739LMG`), premium unlock R$ 399

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Match-grade rounds | +15% damage | $112K | 13.8 | 0.085s | 100 | 3.60s |
| 2 | FREE | Stabiliser | -15% spread | $180K | 13.8 | 0.085s | 100 | 3.60s |
| 3 | FREE | Extended magazine | +10 capacity | $288K | 13.8 | 0.085s | 110 | 3.60s |
| 4 | FREE | Match-grade rounds II | +15% damage | $461K | 15.6 | 0.085s | 110 | 3.60s |
| 5 | FREE | Tuned action | +6% fire rate | $737K | 15.6 | 0.080s | 110 | 3.60s |
| 6 | FREE | Match-grade rounds III | +15% damage | $1.18M | 17.4 | 0.080s | 110 | 3.60s |
| 7 | FREE | Quick-change kit | -10% reload time | $1.89M | 17.4 | 0.080s | 110 | 3.24s |
| 8 | FREE | Match-grade rounds IV | +15% damage | $3.02M | 19.2 | 0.080s | 110 | 3.24s |
| 9 | FREE | Tuned action + mag | +6% fire rate, +10 capacity | $4.83M | 19.2 | 0.076s | 120 | 3.24s |
| 10 | PREMIUM | Armour-piercing rounds | +18% damage | $7.73M | 21.4 | 0.076s | 120 | 3.24s |
| 11 | PREMIUM | Tuned action II | +6% fire rate | $12.4M | 21.4 | 0.071s | 120 | 3.24s |
| 12 | PREMIUM | Armour-piercing rounds II | +18% damage | $19.8M | 23.5 | 0.071s | 120 | 3.24s |
| 13 | PREMIUM | Marksman optic | +0.25x headshot, -10% spread | $31.7M | 23.5 | 0.071s | 120 | 3.24s |
| 14 | PREMIUM | Extended magazine + quick-change | +10 capacity, -10% reload time | $50.7M | 23.5 | 0.071s | 130 | 2.92s |
| 15 | PREMIUM | Armour-piercing rounds III | +18% damage | $81.1M | 25.7 | 0.071s | 130 | 2.92s |
| 16 | PREMIUM | CAPSTONE Veteran's edge | +18% damage, +6% fire rate | $130M | 27.8 | 0.067s | 130 | 2.92s |

**HU-16 Grenade Launcher** (`HumanM16GrenadeLauncher`), premium unlock R$ 399

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Match-grade rounds | +12% damage | $112K | 72.8 | 0.900s | 4 | 2.60s |
| 2 | FREE | Stabiliser | +10% blast radius | $180K | 72.8 | 0.900s | 4 | 2.60s |
| 3 | FREE | Extended magazine | +1 capacity | $288K | 72.8 | 0.900s | 5 | 2.60s |
| 4 | FREE | Match-grade rounds II | +12% damage | $461K | 80.6 | 0.900s | 5 | 2.60s |
| 5 | FREE | Tuned action | +6% fire rate | $737K | 80.6 | 0.849s | 5 | 2.60s |
| 6 | FREE | Match-grade rounds III | +12% damage | $1.18M | 88.4 | 0.849s | 5 | 2.60s |
| 7 | FREE | Quick-change kit | -10% reload time | $1.89M | 88.4 | 0.849s | 5 | 2.34s |
| 8 | FREE | Match-grade rounds IV | +12% damage | $3.02M | 96.2 | 0.849s | 5 | 2.34s |
| 9 | FREE | Tuned action + mag | +6% fire rate, +1 capacity | $4.83M | 96.2 | 0.801s | 6 | 2.34s |
| 10 | PREMIUM | Armour-piercing rounds | +16% damage | $7.73M | 106.6 | 0.801s | 6 | 2.34s |
| 11 | PREMIUM | Tuned action II | +6% fire rate | $12.4M | 106.6 | 0.756s | 6 | 2.34s |
| 12 | PREMIUM | Armour-piercing rounds II | +16% damage | $19.8M | 117.0 | 0.756s | 6 | 2.34s |
| 13 | PREMIUM | Stabiliser II | +10% blast radius | $31.7M | 117.0 | 0.756s | 6 | 2.34s |
| 14 | PREMIUM | Extended magazine + quick-change | +1 capacity, -10% reload time | $50.7M | 117.0 | 0.756s | 7 | 2.11s |
| 15 | PREMIUM | Armour-piercing rounds III | +16% damage | $81.1M | 127.4 | 0.756s | 7 | 2.11s |
| 16 | PREMIUM | CAPSTONE Veteran's edge | +16% damage, +6% fire rate | $130M | 137.8 | 0.713s | 7 | 2.11s |

**HU-41 Rocket Launcher** (`HumanM41RocketLauncher`), premium unlock R$ 499

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Match-grade rounds | +10% damage | $562K | 209.0 | 2.400s | 2 | 3.00s |
| 2 | FREE | Stabiliser | +10% blast radius | $900K | 209.0 | 2.400s | 2 | 3.00s |
| 3 | FREE | Extended magazine | +1 capacity | $1.44M | 209.0 | 2.400s | 3 | 3.00s |
| 4 | FREE | Match-grade rounds II | +10% damage | $2.3M | 228.0 | 2.400s | 3 | 3.00s |
| 5 | FREE | Tuned action | +6% fire rate | $3.69M | 228.0 | 2.264s | 3 | 3.00s |
| 6 | FREE | Match-grade rounds III | +10% damage | $5.9M | 247.0 | 2.264s | 3 | 3.00s |
| 7 | FREE | Quick-change kit | -10% reload time | $9.44M | 247.0 | 2.264s | 3 | 2.70s |
| 8 | FREE | Match-grade rounds IV | +10% damage | $15.1M | 266.0 | 2.264s | 3 | 2.70s |
| 9 | FREE | Tuned action + mag | +6% fire rate, +1 capacity | $24.2M | 266.0 | 2.136s | 4 | 2.70s |
| 10 | PREMIUM | Armour-piercing rounds | +15% damage | $38.7M | 294.5 | 2.136s | 4 | 2.70s |
| 11 | PREMIUM | Tuned action II | +6% fire rate | $61.8M | 294.5 | 2.015s | 4 | 2.70s |
| 12 | PREMIUM | Armour-piercing rounds II | +15% damage | $99M | 323.0 | 2.015s | 4 | 2.70s |
| 13 | PREMIUM | Stabiliser II | +10% blast radius | $158M | 323.0 | 2.015s | 4 | 2.70s |
| 14 | PREMIUM | Extended magazine + quick-change | +1 capacity, -10% reload time | $253M | 323.0 | 2.015s | 5 | 2.43s |
| 15 | PREMIUM | Armour-piercing rounds III | +15% damage | $405M | 351.5 | 2.015s | 5 | 2.43s |
| 16 | PREMIUM | CAPSTONE Veteran's edge | +15% damage, +6% fire rate | $649M | 380.0 | 1.901s | 5 | 2.43s |

#### Kethar Dominion

**Rupture SMG** (`KetharRuptureSMG`), premium unlock R$ 199

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Serrated rounds | +12% damage | $25K | 13.4 | 0.075s | 36 | 1.60s |
| 2 | FREE | Clamped barrel | -15% spread | $40K | 13.4 | 0.075s | 36 | 1.60s |
| 3 | FREE | Scavenged mag | +4 capacity | $64K | 13.4 | 0.075s | 40 | 1.60s |
| 4 | FREE | Serrated rounds II | +12% damage | $102K | 14.9 | 0.075s | 40 | 1.60s |
| 5 | FREE | Blood-forged action | +6% fire rate | $164K | 14.9 | 0.071s | 40 | 1.60s |
| 6 | FREE | Serrated rounds III | +12% damage | $262K | 16.3 | 0.071s | 40 | 1.60s |
| 7 | FREE | Raider's grip | -10% reload time | $419K | 16.3 | 0.071s | 40 | 1.44s |
| 8 | FREE | Serrated rounds IV | +12% damage | $671K | 17.8 | 0.071s | 40 | 1.44s |
| 9 | FREE | Blood-forged action + mag | +6% fire rate, +4 capacity | $1.07M | 17.8 | 0.067s | 44 | 1.44s |
| 10 | PREMIUM | Hellfire rounds | +17% damage | $1.72M | 19.8 | 0.067s | 44 | 1.44s |
| 11 | PREMIUM | Blood-forged action II | +6% fire rate | $2.75M | 19.8 | 0.063s | 44 | 1.44s |
| 12 | PREMIUM | Hellfire rounds II | +17% damage | $4.4M | 21.8 | 0.063s | 44 | 1.44s |
| 13 | PREMIUM | Hunter's eye | +0.25x headshot, -10% spread | $7.04M | 21.8 | 0.063s | 44 | 1.44s |
| 14 | PREMIUM | Scavenged mag + quick-change | +4 capacity, -10% reload time | $11.3M | 21.8 | 0.063s | 48 | 1.30s |
| 15 | PREMIUM | Hellfire rounds III | +17% damage | $18M | 23.9 | 0.063s | 48 | 1.30s |
| 16 | PREMIUM | CAPSTONE Dominion's wrath | +17% damage, +6% fire rate | $28.8M | 25.9 | 0.059s | 48 | 1.30s |

**Dominion Repeater** (`KetharDominionRepeater`), premium unlock R$ 199

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Serrated rounds | +14% damage | $20K | 25.1 | 0.150s | 28 | 1.90s |
| 2 | FREE | Clamped barrel | -15% spread | $32K | 25.1 | 0.150s | 28 | 1.90s |
| 3 | FREE | Scavenged mag | +3 capacity | $51.2K | 25.1 | 0.150s | 31 | 1.90s |
| 4 | FREE | Serrated rounds II | +14% damage | $81.9K | 28.2 | 0.150s | 31 | 1.90s |
| 5 | FREE | Blood-forged action | +6% fire rate | $131K | 28.2 | 0.142s | 31 | 1.90s |
| 6 | FREE | Serrated rounds III | +14% damage | $210K | 31.2 | 0.142s | 31 | 1.90s |
| 7 | FREE | Raider's grip | -10% reload time | $336K | 31.2 | 0.142s | 31 | 1.71s |
| 8 | FREE | Serrated rounds IV | +14% damage | $537K | 34.3 | 0.142s | 31 | 1.71s |
| 9 | FREE | Blood-forged action + mag | +6% fire rate, +3 capacity | $859K | 34.3 | 0.133s | 34 | 1.71s |
| 10 | PREMIUM | Hellfire rounds | +18% damage | $1.37M | 38.3 | 0.133s | 34 | 1.71s |
| 11 | PREMIUM | Blood-forged action II | +6% fire rate | $2.2M | 38.3 | 0.126s | 34 | 1.71s |
| 12 | PREMIUM | Hellfire rounds II | +18% damage | $3.52M | 42.2 | 0.126s | 34 | 1.71s |
| 13 | PREMIUM | Hunter's eye | +0.25x headshot, -10% spread | $5.63M | 42.2 | 0.126s | 34 | 1.71s |
| 14 | PREMIUM | Scavenged mag + quick-change | +3 capacity, -10% reload time | $9.01M | 42.2 | 0.126s | 37 | 1.54s |
| 15 | PREMIUM | Hellfire rounds III | +18% damage | $14.4M | 46.2 | 0.126s | 37 | 1.54s |
| 16 | PREMIUM | CAPSTONE Dominion's wrath | +18% damage, +6% fire rate | $23.1M | 50.2 | 0.119s | 37 | 1.54s |

**Hellforged Plasma** (`KetharHellforgedPlasma`), premium unlock R$ 149

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Serrated rounds | +13% damage | $7.5K | 54.2 | 0.460s | 8 | 1.80s |
| 2 | FREE | Clamped barrel | -15% spread | $12K | 54.2 | 0.460s | 8 | 1.80s |
| 3 | FREE | Scavenged mag | +1 capacity | $19.2K | 54.2 | 0.460s | 9 | 1.80s |
| 4 | FREE | Serrated rounds II | +13% damage | $30.7K | 60.5 | 0.460s | 9 | 1.80s |
| 5 | FREE | Blood-forged action | +6% fire rate | $49.2K | 60.5 | 0.434s | 9 | 1.80s |
| 6 | FREE | Serrated rounds III | +13% damage | $78.6K | 66.7 | 0.434s | 9 | 1.80s |
| 7 | FREE | Raider's grip | -10% reload time | $126K | 66.7 | 0.434s | 9 | 1.62s |
| 8 | FREE | Serrated rounds IV | +13% damage | $201K | 73.0 | 0.434s | 9 | 1.62s |
| 9 | FREE | Blood-forged action + mag | +6% fire rate, +1 capacity | $322K | 73.0 | 0.409s | 10 | 1.62s |
| 10 | PREMIUM | Hellfire rounds | +17% damage | $515K | 81.1 | 0.409s | 10 | 1.62s |
| 11 | PREMIUM | Blood-forged action II | +6% fire rate | $825K | 81.1 | 0.386s | 10 | 1.62s |
| 12 | PREMIUM | Hellfire rounds II | +17% damage | $1.32M | 89.3 | 0.386s | 10 | 1.62s |
| 13 | PREMIUM | Hunter's eye | +0.25x headshot, -10% spread | $2.11M | 89.3 | 0.386s | 10 | 1.62s |
| 14 | PREMIUM | Scavenged mag + quick-change | +1 capacity, -10% reload time | $3.38M | 89.3 | 0.386s | 11 | 1.46s |
| 15 | PREMIUM | Hellfire rounds III | +17% damage | $5.4M | 97.4 | 0.386s | 11 | 1.46s |
| 16 | PREMIUM | CAPSTONE Dominion's wrath | +17% damage, +6% fire rate | $8.65M | 105.6 | 0.364s | 11 | 1.46s |

**Ravager Shotgun** (`KetharRavagerShotgun`), premium unlock R$ 299

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Serrated rounds | +13% damage | $50K | 19.2 | 0.900s | 5 | 2.40s |
| 2 | FREE | Clamped barrel | -15% spread | $80K | 19.2 | 0.900s | 5 | 2.40s |
| 3 | FREE | Scavenged mag | +1 capacity | $128K | 19.2 | 0.900s | 6 | 2.40s |
| 4 | FREE | Serrated rounds II | +13% damage | $205K | 21.4 | 0.900s | 6 | 2.40s |
| 5 | FREE | Blood-forged action | +6% fire rate | $328K | 21.4 | 0.849s | 6 | 2.40s |
| 6 | FREE | Serrated rounds III | +13% damage | $524K | 23.6 | 0.849s | 6 | 2.40s |
| 7 | FREE | Raider's grip | -10% reload time | $839K | 23.6 | 0.849s | 6 | 2.16s |
| 8 | FREE | Serrated rounds IV | +13% damage | $1.34M | 25.8 | 0.849s | 6 | 2.16s |
| 9 | FREE | Blood-forged action + mag | +6% fire rate, +1 capacity | $2.15M | 25.8 | 0.801s | 7 | 2.16s |
| 10 | PREMIUM | Hellfire rounds | +16% damage | $3.44M | 28.6 | 0.801s | 7 | 2.16s |
| 11 | PREMIUM | Blood-forged action II | +6% fire rate | $5.5M | 28.6 | 0.756s | 7 | 2.16s |
| 12 | PREMIUM | Hellfire rounds II | +16% damage | $8.8M | 31.3 | 0.756s | 7 | 2.16s |
| 13 | PREMIUM | Hunter's eye | -15% spread, +10% range | $14.1M | 31.3 | 0.756s | 7 | 2.16s |
| 14 | PREMIUM | Scavenged mag + quick-change | +1 capacity, -10% reload time | $22.5M | 31.3 | 0.756s | 8 | 1.94s |
| 15 | PREMIUM | Hellfire rounds III | +16% damage | $36M | 34.0 | 0.756s | 8 | 1.94s |
| 16 | PREMIUM | CAPSTONE Dominion's wrath | +16% damage, +6% fire rate | $57.6M | 36.7 | 0.713s | 8 | 1.94s |

**Bloodspike Sniper** (`KetharBloodspikeSniper`), premium unlock R$ 399

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Serrated rounds | +13% damage | $100K | 163.8 | 1.700s | 4 | 2.80s |
| 2 | FREE | Clamped barrel | -15% spread | $160K | 163.8 | 1.700s | 4 | 2.80s |
| 3 | FREE | Scavenged mag | +1 capacity | $256K | 163.8 | 1.700s | 5 | 2.80s |
| 4 | FREE | Serrated rounds II | +13% damage | $410K | 182.7 | 1.700s | 5 | 2.80s |
| 5 | FREE | Blood-forged action | +6% fire rate | $655K | 182.7 | 1.604s | 5 | 2.80s |
| 6 | FREE | Serrated rounds III | +13% damage | $1.05M | 201.5 | 1.604s | 5 | 2.80s |
| 7 | FREE | Raider's grip | -10% reload time | $1.68M | 201.5 | 1.604s | 5 | 2.52s |
| 8 | FREE | Serrated rounds IV | +13% damage | $2.68M | 220.4 | 1.604s | 5 | 2.52s |
| 9 | FREE | Blood-forged action + mag | +6% fire rate, +1 capacity | $4.29M | 220.4 | 1.513s | 6 | 2.52s |
| 10 | PREMIUM | Hellfire rounds | +17% damage | $6.87M | 245.0 | 1.513s | 6 | 2.52s |
| 11 | PREMIUM | Blood-forged action II | +6% fire rate | $11M | 245.0 | 1.427s | 6 | 2.52s |
| 12 | PREMIUM | Hellfire rounds II | +17% damage | $17.6M | 269.7 | 1.427s | 6 | 2.52s |
| 13 | PREMIUM | Hunter's eye | +0.1x headshot, -10% spread | $28.1M | 269.7 | 1.427s | 6 | 2.52s |
| 14 | PREMIUM | Scavenged mag + quick-change | +1 capacity, -10% reload time | $45M | 269.7 | 1.427s | 7 | 2.27s |
| 15 | PREMIUM | Hellfire rounds III | +17% damage | $72.1M | 294.3 | 1.427s | 7 | 2.27s |
| 16 | PREMIUM | CAPSTONE Dominion's wrath | +17% damage, +6% fire rate | $115M | 319.0 | 1.347s | 7 | 2.27s |

**Scrapfire LMG** (`KetharScrapfireLMG`), premium unlock R$ 399

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Serrated rounds | +14% damage | $125K | 17.1 | 0.100s | 80 | 3.80s |
| 2 | FREE | Clamped barrel | -15% spread | $200K | 17.1 | 0.100s | 80 | 3.80s |
| 3 | FREE | Scavenged mag | +8 capacity | $320K | 17.1 | 0.100s | 88 | 3.80s |
| 4 | FREE | Serrated rounds II | +14% damage | $512K | 19.2 | 0.100s | 88 | 3.80s |
| 5 | FREE | Blood-forged action | +6% fire rate | $819K | 19.2 | 0.094s | 88 | 3.80s |
| 6 | FREE | Serrated rounds III | +14% damage | $1.31M | 21.3 | 0.094s | 88 | 3.80s |
| 7 | FREE | Raider's grip | -10% reload time | $2.1M | 21.3 | 0.094s | 88 | 3.42s |
| 8 | FREE | Serrated rounds IV | +14% damage | $3.36M | 23.4 | 0.094s | 88 | 3.42s |
| 9 | FREE | Blood-forged action + mag | +6% fire rate, +8 capacity | $5.37M | 23.4 | 0.089s | 96 | 3.42s |
| 10 | PREMIUM | Hellfire rounds | +18% damage | $8.59M | 26.1 | 0.089s | 96 | 3.42s |
| 11 | PREMIUM | Blood-forged action II | +6% fire rate | $13.7M | 26.1 | 0.084s | 96 | 3.42s |
| 12 | PREMIUM | Hellfire rounds II | +18% damage | $22M | 28.8 | 0.084s | 96 | 3.42s |
| 13 | PREMIUM | Hunter's eye | +0.25x headshot, -10% spread | $35.2M | 28.8 | 0.084s | 96 | 3.42s |
| 14 | PREMIUM | Scavenged mag + quick-change | +8 capacity, -10% reload time | $56.3M | 28.8 | 0.084s | 104 | 3.08s |
| 15 | PREMIUM | Hellfire rounds III | +18% damage | $90.1M | 31.5 | 0.084s | 104 | 3.08s |
| 16 | PREMIUM | CAPSTONE Dominion's wrath | +18% damage, +6% fire rate | $144M | 34.2 | 0.079s | 104 | 3.08s |

**Scourge Launcher** (`KetharScourgeLauncher`), premium unlock R$ 499

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Serrated rounds | +14% damage | $500K | 59.3 | 0.700s | 6 | 2.80s |
| 2 | FREE | Clamped barrel | +10% blast radius | $800K | 59.3 | 0.700s | 6 | 2.80s |
| 3 | FREE | Scavenged mag | +1 capacity | $1.28M | 59.3 | 0.700s | 7 | 2.80s |
| 4 | FREE | Serrated rounds II | +14% damage | $2.05M | 66.6 | 0.700s | 7 | 2.80s |
| 5 | FREE | Blood-forged action | +6% fire rate | $3.28M | 66.6 | 0.660s | 7 | 2.80s |
| 6 | FREE | Serrated rounds III | +14% damage | $5.24M | 73.8 | 0.660s | 7 | 2.80s |
| 7 | FREE | Raider's grip | -10% reload time | $8.39M | 73.8 | 0.660s | 7 | 2.52s |
| 8 | FREE | Serrated rounds IV | +14% damage | $13.4M | 81.1 | 0.660s | 7 | 2.52s |
| 9 | FREE | Blood-forged action + mag | +6% fire rate, +1 capacity | $21.5M | 81.1 | 0.623s | 8 | 2.52s |
| 10 | PREMIUM | Hellfire rounds | +16% damage | $34.4M | 89.4 | 0.623s | 8 | 2.52s |
| 11 | PREMIUM | Blood-forged action II | +6% fire rate | $55M | 89.4 | 0.588s | 8 | 2.52s |
| 12 | PREMIUM | Hellfire rounds II | +16% damage | $88M | 97.8 | 0.588s | 8 | 2.52s |
| 13 | PREMIUM | Clamped barrel II | +10% blast radius | $141M | 97.8 | 0.588s | 8 | 2.52s |
| 14 | PREMIUM | Scavenged mag + quick-change | +1 capacity, -10% reload time | $225M | 97.8 | 0.588s | 9 | 2.27s |
| 15 | PREMIUM | Hellfire rounds III | +16% damage | $360M | 106.1 | 0.588s | 9 | 2.27s |
| 16 | PREMIUM | CAPSTONE Dominion's wrath | +16% damage, +6% fire rate | $576M | 114.4 | 0.554s | 9 | 2.27s |

**Crimson Annihilator** (`KetharCrimsonAnnihilator`), premium unlock R$ 499

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Serrated rounds | +10% damage | $625K | 231.0 | 2.800s | 2 | 2.80s |
| 2 | FREE | Clamped barrel | +10% blast radius | $1M | 231.0 | 2.800s | 2 | 2.80s |
| 3 | FREE | Scavenged mag | +1 capacity | $1.6M | 231.0 | 2.800s | 3 | 2.80s |
| 4 | FREE | Serrated rounds II | +10% damage | $2.56M | 252.0 | 2.800s | 3 | 2.80s |
| 5 | FREE | Blood-forged action | +6% fire rate | $4.1M | 252.0 | 2.642s | 3 | 2.80s |
| 6 | FREE | Serrated rounds III | +10% damage | $6.55M | 273.0 | 2.642s | 3 | 2.80s |
| 7 | FREE | Raider's grip | -10% reload time | $10.5M | 273.0 | 2.642s | 3 | 2.52s |
| 8 | FREE | Serrated rounds IV | +10% damage | $16.8M | 294.0 | 2.642s | 3 | 2.52s |
| 9 | FREE | Blood-forged action + mag | +6% fire rate, +1 capacity | $26.8M | 294.0 | 2.492s | 4 | 2.52s |
| 10 | PREMIUM | Hellfire rounds | +15% damage | $42.9M | 325.5 | 2.492s | 4 | 2.52s |
| 11 | PREMIUM | Blood-forged action II | +6% fire rate | $68.7M | 325.5 | 2.351s | 4 | 2.52s |
| 12 | PREMIUM | Hellfire rounds II | +15% damage | $110M | 357.0 | 2.351s | 4 | 2.52s |
| 13 | PREMIUM | Clamped barrel II | +10% blast radius | $176M | 357.0 | 2.351s | 4 | 2.52s |
| 14 | PREMIUM | Scavenged mag + quick-change | +1 capacity, -10% reload time | $281M | 357.0 | 2.351s | 5 | 2.27s |
| 15 | PREMIUM | Hellfire rounds III | +15% damage | $450M | 388.5 | 2.351s | 5 | 2.27s |
| 16 | PREMIUM | CAPSTONE Dominion's wrath | +15% damage, +6% fire rate | $721M | 420.0 | 2.218s | 5 | 2.27s |

**Energy Mace** (`KetharEnergyMace`), premium unlock R$ 499

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Swing time | Reach | Lunge |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Brutal edge | +16% damage | $500K | 81.2 | 0.750s | 11 | 28 |
| 2 | FREE | Charge stride | +15% lunge | $800K | 81.2 | 0.750s | 11 | 32 |
| 3 | FREE | Long haft | +1 reach | $1.28M | 81.2 | 0.750s | 12 | 32 |
| 4 | FREE | Brutal edge II | +16% damage | $2.05M | 92.4 | 0.750s | 12 | 32 |
| 5 | FREE | Frenzy | +6% swing speed | $3.28M | 92.4 | 0.708s | 12 | 32 |
| 6 | FREE | Brutal edge III | +16% damage | $5.24M | 103.6 | 0.708s | 12 | 32 |
| 7 | FREE | Charge stride II | +15% lunge | $8.39M | 103.6 | 0.708s | 12 | 37 |
| 8 | FREE | Brutal edge IV | +16% damage | $13.4M | 114.8 | 0.708s | 12 | 37 |
| 9 | FREE | Frenzy II | +6% swing speed | $21.5M | 114.8 | 0.667s | 12 | 37 |
| 10 | PREMIUM | Molten edge | +20% damage | $34.4M | 128.8 | 0.667s | 12 | 37 |
| 11 | PREMIUM | Frenzy III | +6% swing speed | $55M | 128.8 | 0.630s | 12 | 37 |
| 12 | PREMIUM | Molten edge II | +20% damage | $88M | 142.8 | 0.630s | 12 | 37 |
| 13 | PREMIUM | Long haft II | +1 reach | $141M | 142.8 | 0.630s | 13 | 37 |
| 14 | PREMIUM | Charge stride III | +15% lunge | $225M | 142.8 | 0.630s | 13 | 43 |
| 15 | PREMIUM | Molten edge III | +20% damage | $360M | 156.8 | 0.630s | 13 | 43 |
| 16 | PREMIUM | CAPSTONE Dominion's wrath | +20% damage, +6% swing speed | $576M | 170.8 | 0.594s | 13 | 43 |

#### Veydran Ascendancy

**Plasma Pistol** (`VeydranPlasmaPistol`), premium unlock R$ 149

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Plasma intensifier | +16% damage | $7.5K | 30.2 | 0.280s | 14 | 1.50s |
| 2 | FREE | Focusing lens | -15% spread | $12K | 30.2 | 0.280s | 14 | 1.50s |
| 3 | FREE | Expanded cell | +1 capacity | $19.2K | 30.2 | 0.280s | 15 | 1.50s |
| 4 | FREE | Plasma intensifier II | +16% damage | $30.7K | 34.3 | 0.280s | 15 | 1.50s |
| 5 | FREE | Pulse accelerator | +6% fire rate | $49.2K | 34.3 | 0.264s | 15 | 1.50s |
| 6 | FREE | Plasma intensifier III | +16% damage | $78.6K | 38.5 | 0.264s | 15 | 1.50s |
| 7 | FREE | Rapid recharge | -10% reload time | $126K | 38.5 | 0.264s | 15 | 1.35s |
| 8 | FREE | Plasma intensifier IV | +16% damage | $201K | 42.6 | 0.264s | 15 | 1.35s |
| 9 | FREE | Pulse accelerator + mag | +6% fire rate, +1 capacity | $322K | 42.6 | 0.249s | 16 | 1.35s |
| 10 | PREMIUM | Ascendant core | +19% damage | $515K | 47.6 | 0.249s | 16 | 1.35s |
| 11 | PREMIUM | Pulse accelerator II | +6% fire rate | $825K | 47.6 | 0.235s | 16 | 1.35s |
| 12 | PREMIUM | Ascendant core II | +19% damage | $1.32M | 52.5 | 0.235s | 16 | 1.35s |
| 13 | PREMIUM | Ascendant sight | +0.25x headshot, -10% spread | $2.11M | 52.5 | 0.235s | 16 | 1.35s |
| 14 | PREMIUM | Expanded cell + quick-change | +1 capacity, -10% reload time | $3.38M | 52.5 | 0.235s | 17 | 1.22s |
| 15 | PREMIUM | Ascendant core III | +19% damage | $5.4M | 57.5 | 0.235s | 17 | 1.22s |
| 16 | PREMIUM | CAPSTONE Ascendancy | +19% damage, +6% fire rate | $8.65M | 62.4 | 0.222s | 17 | 1.22s |

**Plasma SMG** (`VeydranPlasmaSMG`), premium unlock R$ 199

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Plasma intensifier | +15% damage | $25K | 11.5 | 0.070s | 44 | 1.50s |
| 2 | FREE | Focusing lens | -15% spread | $40K | 11.5 | 0.070s | 44 | 1.50s |
| 3 | FREE | Expanded cell | +4 capacity | $64K | 11.5 | 0.070s | 48 | 1.50s |
| 4 | FREE | Plasma intensifier II | +15% damage | $102K | 13.0 | 0.070s | 48 | 1.50s |
| 5 | FREE | Pulse accelerator | +6% fire rate | $164K | 13.0 | 0.066s | 48 | 1.50s |
| 6 | FREE | Plasma intensifier III | +15% damage | $262K | 14.5 | 0.066s | 48 | 1.50s |
| 7 | FREE | Rapid recharge | -10% reload time | $419K | 14.5 | 0.066s | 48 | 1.35s |
| 8 | FREE | Plasma intensifier IV | +15% damage | $671K | 16.0 | 0.066s | 48 | 1.35s |
| 9 | FREE | Pulse accelerator + mag | +6% fire rate, +4 capacity | $1.07M | 16.0 | 0.062s | 52 | 1.35s |
| 10 | PREMIUM | Ascendant core | +18% damage | $1.72M | 17.8 | 0.062s | 52 | 1.35s |
| 11 | PREMIUM | Pulse accelerator II | +6% fire rate | $2.75M | 17.8 | 0.059s | 52 | 1.35s |
| 12 | PREMIUM | Ascendant core II | +18% damage | $4.4M | 19.6 | 0.059s | 52 | 1.35s |
| 13 | PREMIUM | Ascendant sight | +0.25x headshot, -10% spread | $7.04M | 19.6 | 0.059s | 52 | 1.35s |
| 14 | PREMIUM | Expanded cell + quick-change | +4 capacity, -10% reload time | $11.3M | 19.6 | 0.059s | 56 | 1.22s |
| 15 | PREMIUM | Ascendant core III | +18% damage | $18M | 21.4 | 0.059s | 56 | 1.22s |
| 16 | PREMIUM | CAPSTONE Ascendancy | +18% damage, +6% fire rate | $28.8M | 23.2 | 0.055s | 56 | 1.22s |

**Plasma Rifle** (`VeydranPlasmaRifle`), premium unlock R$ 199

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Plasma intensifier | +14% damage | $20K | 19.4 | 0.120s | 36 | 1.70s |
| 2 | FREE | Focusing lens | -15% spread | $32K | 19.4 | 0.120s | 36 | 1.70s |
| 3 | FREE | Expanded cell | +4 capacity | $51.2K | 19.4 | 0.120s | 40 | 1.70s |
| 4 | FREE | Plasma intensifier II | +14% damage | $81.9K | 21.8 | 0.120s | 40 | 1.70s |
| 5 | FREE | Pulse accelerator | +6% fire rate | $131K | 21.8 | 0.113s | 40 | 1.70s |
| 6 | FREE | Plasma intensifier III | +14% damage | $210K | 24.1 | 0.113s | 40 | 1.70s |
| 7 | FREE | Rapid recharge | -10% reload time | $336K | 24.1 | 0.113s | 40 | 1.53s |
| 8 | FREE | Plasma intensifier IV | +14% damage | $537K | 26.5 | 0.113s | 40 | 1.53s |
| 9 | FREE | Pulse accelerator + mag | +6% fire rate, +4 capacity | $859K | 26.5 | 0.107s | 44 | 1.53s |
| 10 | PREMIUM | Ascendant core | +18% damage | $1.37M | 29.6 | 0.107s | 44 | 1.53s |
| 11 | PREMIUM | Pulse accelerator II | +6% fire rate | $2.2M | 29.6 | 0.101s | 44 | 1.53s |
| 12 | PREMIUM | Ascendant core II | +18% damage | $3.52M | 32.6 | 0.101s | 44 | 1.53s |
| 13 | PREMIUM | Ascendant sight | +0.25x headshot, -10% spread | $5.63M | 32.6 | 0.101s | 44 | 1.53s |
| 14 | PREMIUM | Expanded cell + quick-change | +4 capacity, -10% reload time | $9.01M | 32.6 | 0.101s | 48 | 1.38s |
| 15 | PREMIUM | Ascendant core III | +18% damage | $14.4M | 35.7 | 0.101s | 48 | 1.38s |
| 16 | PREMIUM | CAPSTONE Ascendancy | +18% damage, +6% fire rate | $23.1M | 38.8 | 0.095s | 48 | 1.38s |

**Crystal Rifle** (`VeydranCrystalRifle`), premium unlock R$ 199

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Plasma intensifier | +15% damage | $20K | 18.4 | 0.340s | 14 | 1.90s |
| 2 | FREE | Focusing lens | -15% spread | $32K | 18.4 | 0.340s | 14 | 1.90s |
| 3 | FREE | Expanded cell | +1 capacity | $51.2K | 18.4 | 0.340s | 15 | 1.90s |
| 4 | FREE | Plasma intensifier II | +15% damage | $81.9K | 20.8 | 0.340s | 15 | 1.90s |
| 5 | FREE | Pulse accelerator | +6% fire rate | $131K | 20.8 | 0.321s | 15 | 1.90s |
| 6 | FREE | Plasma intensifier III | +15% damage | $210K | 23.2 | 0.321s | 15 | 1.90s |
| 7 | FREE | Rapid recharge | -10% reload time | $336K | 23.2 | 0.321s | 15 | 1.71s |
| 8 | FREE | Plasma intensifier IV | +15% damage | $537K | 25.6 | 0.321s | 15 | 1.71s |
| 9 | FREE | Pulse accelerator + mag | +6% fire rate, +1 capacity | $859K | 25.6 | 0.303s | 16 | 1.71s |
| 10 | PREMIUM | Ascendant core | +19% damage | $1.37M | 28.6 | 0.303s | 16 | 1.71s |
| 11 | PREMIUM | Pulse accelerator II | +6% fire rate | $2.2M | 28.6 | 0.285s | 16 | 1.71s |
| 12 | PREMIUM | Ascendant core II | +19% damage | $3.52M | 31.7 | 0.285s | 16 | 1.71s |
| 13 | PREMIUM | Ascendant sight | +0.25x headshot, -10% spread | $5.63M | 31.7 | 0.285s | 16 | 1.71s |
| 14 | PREMIUM | Expanded cell + quick-change | +1 capacity, -10% reload time | $9.01M | 31.7 | 0.285s | 17 | 1.54s |
| 15 | PREMIUM | Ascendant core III | +19% damage | $14.4M | 34.7 | 0.285s | 17 | 1.54s |
| 16 | PREMIUM | CAPSTONE Ascendancy | +19% damage, +6% fire rate | $23.1M | 37.8 | 0.269s | 17 | 1.54s |

**Trace Rifle** (`VeydranTraceRifle`), premium unlock R$ 399

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Plasma intensifier | +14% damage | $125K | 7.4 | 0.040s | 90 | 2.20s |
| 2 | FREE | Focusing lens | -15% spread | $200K | 7.4 | 0.040s | 90 | 2.20s |
| 3 | FREE | Expanded cell | +9 capacity | $320K | 7.4 | 0.040s | 99 | 2.20s |
| 4 | FREE | Plasma intensifier II | +14% damage | $512K | 8.3 | 0.040s | 99 | 2.20s |
| 5 | FREE | Pulse accelerator | +6% fire rate | $819K | 8.3 | 0.038s | 99 | 2.20s |
| 6 | FREE | Plasma intensifier III | +14% damage | $1.31M | 9.2 | 0.038s | 99 | 2.20s |
| 7 | FREE | Rapid recharge | -10% reload time | $2.1M | 9.2 | 0.038s | 99 | 1.98s |
| 8 | FREE | Plasma intensifier IV | +14% damage | $3.36M | 10.1 | 0.038s | 99 | 1.98s |
| 9 | FREE | Pulse accelerator + mag | +6% fire rate, +9 capacity | $5.37M | 10.1 | 0.036s | 108 | 1.98s |
| 10 | PREMIUM | Ascendant core | +17% damage | $8.59M | 11.2 | 0.036s | 108 | 1.98s |
| 11 | PREMIUM | Pulse accelerator II | +6% fire rate | $13.7M | 11.2 | 0.034s | 108 | 1.98s |
| 12 | PREMIUM | Ascendant core II | +17% damage | $22M | 12.4 | 0.034s | 108 | 1.98s |
| 13 | PREMIUM | Ascendant sight | +0.25x headshot, -10% spread | $35.2M | 12.4 | 0.034s | 108 | 1.98s |
| 14 | PREMIUM | Expanded cell + quick-change | +9 capacity, -10% reload time | $56.3M | 12.4 | 0.034s | 117 | 1.78s |
| 15 | PREMIUM | Ascendant core III | +17% damage | $90.1M | 13.5 | 0.034s | 117 | 1.78s |
| 16 | PREMIUM | CAPSTONE Ascendancy | +17% damage, +6% fire rate | $144M | 14.6 | 0.032s | 117 | 1.78s |

**Crystal Shotgun** (`VeydranCrystalShotgun`), premium unlock R$ 299

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Plasma intensifier | +14% damage | $50K | 14.8 | 0.850s | 6 | 2.30s |
| 2 | FREE | Focusing lens | -15% spread | $80K | 14.8 | 0.850s | 6 | 2.30s |
| 3 | FREE | Expanded cell | +1 capacity | $128K | 14.8 | 0.850s | 7 | 2.30s |
| 4 | FREE | Plasma intensifier II | +14% damage | $205K | 16.6 | 0.850s | 7 | 2.30s |
| 5 | FREE | Pulse accelerator | +6% fire rate | $328K | 16.6 | 0.802s | 7 | 2.30s |
| 6 | FREE | Plasma intensifier III | +14% damage | $524K | 18.5 | 0.802s | 7 | 2.30s |
| 7 | FREE | Rapid recharge | -10% reload time | $839K | 18.5 | 0.802s | 7 | 2.07s |
| 8 | FREE | Plasma intensifier IV | +14% damage | $1.34M | 20.3 | 0.802s | 7 | 2.07s |
| 9 | FREE | Pulse accelerator + mag | +6% fire rate, +1 capacity | $2.15M | 20.3 | 0.756s | 8 | 2.07s |
| 10 | PREMIUM | Ascendant core | +18% damage | $3.44M | 22.6 | 0.756s | 8 | 2.07s |
| 11 | PREMIUM | Pulse accelerator II | +6% fire rate | $5.5M | 22.6 | 0.714s | 8 | 2.07s |
| 12 | PREMIUM | Ascendant core II | +18% damage | $8.8M | 25.0 | 0.714s | 8 | 2.07s |
| 13 | PREMIUM | Ascendant sight | -15% spread, +10% range | $14.1M | 25.0 | 0.714s | 8 | 2.07s |
| 14 | PREMIUM | Expanded cell + quick-change | +1 capacity, -10% reload time | $22.5M | 25.0 | 0.714s | 9 | 1.86s |
| 15 | PREMIUM | Ascendant core III | +18% damage | $36M | 27.3 | 0.714s | 9 | 1.86s |
| 16 | PREMIUM | CAPSTONE Ascendancy | +18% damage, +6% fire rate | $57.6M | 29.6 | 0.673s | 9 | 1.86s |

**Beam Sniper** (`VeydranBeamSniper`), premium unlock R$ 399

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Plasma intensifier | +13% damage | $100K | 129.9 | 1.300s | 4 | 2.40s |
| 2 | FREE | Focusing lens | -15% spread | $160K | 129.9 | 1.300s | 4 | 2.40s |
| 3 | FREE | Expanded cell | +1 capacity | $256K | 129.9 | 1.300s | 5 | 2.40s |
| 4 | FREE | Plasma intensifier II | +13% damage | $410K | 144.9 | 1.300s | 5 | 2.40s |
| 5 | FREE | Pulse accelerator | +6% fire rate | $655K | 144.9 | 1.226s | 5 | 2.40s |
| 6 | FREE | Plasma intensifier III | +13% damage | $1.05M | 159.8 | 1.226s | 5 | 2.40s |
| 7 | FREE | Rapid recharge | -10% reload time | $1.68M | 159.8 | 1.226s | 5 | 2.16s |
| 8 | FREE | Plasma intensifier IV | +13% damage | $2.68M | 174.8 | 1.226s | 5 | 2.16s |
| 9 | FREE | Pulse accelerator + mag | +6% fire rate, +1 capacity | $4.29M | 174.8 | 1.157s | 6 | 2.16s |
| 10 | PREMIUM | Ascendant core | +16% damage | $6.87M | 193.2 | 1.157s | 6 | 2.16s |
| 11 | PREMIUM | Pulse accelerator II | +6% fire rate | $11M | 193.2 | 1.092s | 6 | 2.16s |
| 12 | PREMIUM | Ascendant core II | +16% damage | $17.6M | 211.6 | 1.092s | 6 | 2.16s |
| 13 | PREMIUM | Ascendant sight | +0.1x headshot, -10% spread | $28.1M | 211.6 | 1.092s | 6 | 2.16s |
| 14 | PREMIUM | Expanded cell + quick-change | +1 capacity, -10% reload time | $45M | 211.6 | 1.092s | 7 | 1.94s |
| 15 | PREMIUM | Ascendant core III | +16% damage | $72.1M | 230.0 | 1.092s | 7 | 1.94s |
| 16 | PREMIUM | CAPSTONE Ascendancy | +16% damage, +6% fire rate | $115M | 248.4 | 1.030s | 7 | 1.94s |

**Plasma Launcher** (`VeydranPlasmaLauncher`), premium unlock R$ 499

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Plasma intensifier | +11% damage | $500K | 86.6 | 0.900s | 4 | 2.60s |
| 2 | FREE | Focusing lens | +10% blast radius | $800K | 86.6 | 0.900s | 4 | 2.60s |
| 3 | FREE | Expanded cell | +1 capacity | $1.28M | 86.6 | 0.900s | 5 | 2.60s |
| 4 | FREE | Plasma intensifier II | +11% damage | $2.05M | 95.2 | 0.900s | 5 | 2.60s |
| 5 | FREE | Pulse accelerator | +6% fire rate | $3.28M | 95.2 | 0.849s | 5 | 2.60s |
| 6 | FREE | Plasma intensifier III | +11% damage | $5.24M | 103.7 | 0.849s | 5 | 2.60s |
| 7 | FREE | Rapid recharge | -10% reload time | $8.39M | 103.7 | 0.849s | 5 | 2.34s |
| 8 | FREE | Plasma intensifier IV | +11% damage | $13.4M | 112.3 | 0.849s | 5 | 2.34s |
| 9 | FREE | Pulse accelerator + mag | +6% fire rate, +1 capacity | $21.5M | 112.3 | 0.801s | 6 | 2.34s |
| 10 | PREMIUM | Ascendant core | +16% damage | $34.4M | 124.8 | 0.801s | 6 | 2.34s |
| 11 | PREMIUM | Pulse accelerator II | +6% fire rate | $55M | 124.8 | 0.756s | 6 | 2.34s |
| 12 | PREMIUM | Ascendant core II | +16% damage | $88M | 137.3 | 0.756s | 6 | 2.34s |
| 13 | PREMIUM | Focusing lens II | +10% blast radius | $141M | 137.3 | 0.756s | 6 | 2.34s |
| 14 | PREMIUM | Expanded cell + quick-change | +1 capacity, -10% reload time | $225M | 137.3 | 0.756s | 7 | 2.11s |
| 15 | PREMIUM | Ascendant core III | +16% damage | $360M | 149.8 | 0.756s | 7 | 2.11s |
| 16 | PREMIUM | CAPSTONE Ascendancy | +16% damage, +6% fire rate | $576M | 162.2 | 0.713s | 7 | 2.11s |

**Gravity Hammer** (`VeydranGravityHammer`), premium unlock R$ 499

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Swing time | Reach | Lunge |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Field amplifier | +17% damage | $500K | 111.1 | 1.050s | 13 | 22 |
| 2 | FREE | Phase stride | +15% lunge | $800K | 111.1 | 1.050s | 13 | 25 |
| 3 | FREE | Extended field | +1 reach | $1.28M | 111.1 | 1.050s | 14 | 25 |
| 4 | FREE | Field amplifier II | +17% damage | $2.05M | 127.3 | 1.050s | 14 | 25 |
| 5 | FREE | Harmonic swing | +6% swing speed | $3.28M | 127.3 | 0.991s | 14 | 25 |
| 6 | FREE | Field amplifier III | +17% damage | $5.24M | 143.4 | 0.991s | 14 | 25 |
| 7 | FREE | Phase stride II | +15% lunge | $8.39M | 143.4 | 0.991s | 14 | 29 |
| 8 | FREE | Field amplifier IV | +17% damage | $13.4M | 159.6 | 0.991s | 14 | 29 |
| 9 | FREE | Harmonic swing II | +6% swing speed | $21.5M | 159.6 | 0.934s | 14 | 29 |
| 10 | PREMIUM | Singularity field | +21% damage | $34.4M | 179.5 | 0.934s | 14 | 29 |
| 11 | PREMIUM | Harmonic swing III | +6% swing speed | $55M | 179.5 | 0.882s | 14 | 29 |
| 12 | PREMIUM | Singularity field II | +21% damage | $88M | 199.5 | 0.882s | 14 | 29 |
| 13 | PREMIUM | Extended field II | +1 reach | $141M | 199.5 | 0.882s | 15 | 29 |
| 14 | PREMIUM | Phase stride III | +15% lunge | $225M | 199.5 | 0.882s | 15 | 33 |
| 15 | PREMIUM | Singularity field III | +21% damage | $360M | 219.4 | 0.882s | 15 | 33 |
| 16 | PREMIUM | CAPSTONE Ascendancy | +21% damage, +6% swing speed | $576M | 239.4 | 0.832s | 15 | 33 |

**Energy Blade** (`VeydranEnergyBlade`), premium unlock R$ 499

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Swing time | Reach | Lunge |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Field amplifier | +17% damage | $500K | 64.3 | 0.600s | 11 | 40 |
| 2 | FREE | Phase stride | +15% lunge | $800K | 64.3 | 0.600s | 11 | 46 |
| 3 | FREE | Extended field | +1 reach | $1.28M | 64.3 | 0.600s | 12 | 46 |
| 4 | FREE | Field amplifier II | +17% damage | $2.05M | 73.7 | 0.600s | 12 | 46 |
| 5 | FREE | Harmonic swing | +6% swing speed | $3.28M | 73.7 | 0.566s | 12 | 46 |
| 6 | FREE | Field amplifier III | +17% damage | $5.24M | 83.0 | 0.566s | 12 | 46 |
| 7 | FREE | Phase stride II | +15% lunge | $8.39M | 83.0 | 0.566s | 12 | 53 |
| 8 | FREE | Field amplifier IV | +17% damage | $13.4M | 92.4 | 0.566s | 12 | 53 |
| 9 | FREE | Harmonic swing II | +6% swing speed | $21.5M | 92.4 | 0.534s | 12 | 53 |
| 10 | PREMIUM | Singularity field | +20% damage | $34.4M | 103.4 | 0.534s | 12 | 53 |
| 11 | PREMIUM | Harmonic swing III | +6% swing speed | $55M | 103.4 | 0.504s | 12 | 53 |
| 12 | PREMIUM | Singularity field II | +20% damage | $88M | 114.4 | 0.504s | 12 | 53 |
| 13 | PREMIUM | Extended field II | +1 reach | $141M | 114.4 | 0.504s | 13 | 53 |
| 14 | PREMIUM | Phase stride III | +15% lunge | $225M | 114.4 | 0.504s | 13 | 61 |
| 15 | PREMIUM | Singularity field III | +20% damage | $360M | 125.4 | 0.504s | 13 | 61 |
| 16 | PREMIUM | CAPSTONE Ascendancy | +20% damage, +6% swing speed | $576M | 136.4 | 0.475s | 13 | 61 |

## 6. Legendary and Mythic weapons (later update; idea stage, not designed)

The owner's idea (2026-12-12): Legendary and Mythic weapons that are the culmination of a
faction's arsenal, released in a later update after the four faction arsenals.

Starting points to decide later:
- **Tiers:** Legendary = the top of a faction's arsenal; Mythic = the very top, the rarest. For
  example one Legendary per faction, plus one Mythic per faction or a single cross-faction one.
- **Earned, not just bought:** unlocked by progression, for example owning that faction's whole
  arsenal at a set level or reaching a faction rank. Robux could speed it up but shouldn't be
  the only way in.
- **Power:** the faction arsenals already reach the game's ceiling (Terran Lv 20 + ~5%). So
  either Legendary / Mythic stay at that ceiling and stand out through a unique mechanic and
  looks, or the ceiling is raised on purpose. Owner's call, because it changes PvP balance.
- **Look:** a tier colour and effects (trails, muzzle flash, an aura in the hand, a shop badge),
  and their own models from the owner.
- **Tech:** same pipeline (models through `faction_meshy`, entries in `Config.Weapons`,
  levels in `data.Weapons`). A `Tier = "Legendary" | "Mythic"` field would drive the UI badge
  and unlock rules; no save change.
- Candidates: the Axiom Cataclysm and Singularity have no role yet.

## 7. History: faction weapon modelling log (moved from PLAN.md 5c/5d)

#### 5c. Faction weapon 3D models in Blender (branch `faction-weapon-models`, not in the game yet)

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

#### 5d. Full faction arsenals (branch `faction-arsenal`, from `kethar-dominion`; uncommitted, awaiting approval)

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
        - 2026-12-11: the owner REJECTED the Blender v3 round ("these are terrible") and kept their own Meshy models. The v2/v3 `ax_*` Blender files stay only as unused staging. Do not redesign Axiom in Blender again.
      - The melee weapons (energy blade, gravity axe) are not redone yet.
      - 2026-12-11: the owner chose Meshy models instead of the Blender v2/v3 Axiom models. Audit: the OBJ exports were 0.5-2.8M tris (colour only), and the first FBX low-poly had only a normal map. The owner then supplied textured "Roblox 6k/8k" GLBs (colour + normal + metal/rough), which are now the only files in `Axiom Collective weapons/`.
        - Phase 2 (prep) is done in `blender/axiom_meshy/` (see its README): 8 catalogue weapons are split into static body + moving parts, sized against the Terran set and exported as `export/<Id>/<Id>_GAME.fbx` + 1024 PBR maps. Totals are 6.9k-10.3k tris; the largest single mesh is 8.6k. Review sheet: `blender/axiom_meshy/renders/REVIEW_axiom_meshy.jpg`. Awaiting approval.
        - New game ids: AxiomLaserPistol, AxiomParticleRifle, AxiomConvergenceSMG, AxiomRuptureShotgun, AxiomCoherenceSniper, AxiomAnnihilator, AxiomDisruptor, AxiomSolsticeBlade. The Axiom* entries in `WeaponRigs.lua` from the v2 Blender models are stale and must be replaced when rigs are made.
        - Not built: A-38 Cataclysm and A-97 Singularity (not in the catalogue; waiting on the owner).
        - Phase 3 plan: `AXIOM_PHASE3_PLAN.md`. Direction approved 2026-12-11 (8 weapons and prices, 8 Game Passes + R$ 1,799 bundle, Disruption, per-weapon headshot/recoil, non-damage stat upgrades). Revision 2 fixed the cost formula to match `Config.WeaponUpgradeCost`, rechecked DPS, added the sniper Coherence Limit and server-side ammo validation. Checkpoint `18291ba` on `level0-buildings` (backup in `NukeACountry/checkpoints/2026-12-11_level0-buildings`), work branch `axiom-arsenal`. Revision 3 (Sniper/Blade Lv 9 = Terran Lv 10, sniper ignores Disruption, proposed Disruption one-shot guard) is waiting for the owner's approval. Nothing implemented yet.
      - 2026-12-11: all faction models are in `NukeACountry/faction weapons/` (Axiom, Veydran, Kethar, human union). The owner confirmed that models alone are enough: hold, ADS, reload arm motion and melee swing are all procedural, and `WeaponRigs` moving parts are optional. New static pipeline in `blender/faction_meshy/` (see its README).
        - 21 built: Axiom Cataclysm + Singularity, 8 Human*, 9 Kethar*, VeydranBeamSniper, VeydranEnergyBlade (7.5k-15.3k tris). Contact sheet: `blender/faction_meshy/renders/check_34.jpg`.
        - 2026-12-11 later: the owner re-exported all 10 Veydran at ~10k tris; all 10 rebuilt (VeydranCrystalRifle, CrystalShotgun, GravityHammer, PlasmaLauncher, PlasmaPistol (new compact design), PlasmaRifle, PlasmaSMG, TraceRifle, BeamSniper, EnergyBlade). 31 built in total. `common.sources()` now keeps the newest file when several share a tag, so the old high-poly files can stay in the folder. Contact sheet: `renders/check_veydran_34.jpg`.
        - All 37 game FBX (incl. the 8 axiom_meshy ones) copied by faction into `blender/faction_meshy/game_import/` with HOW_TO_IMPORT.md (multi-select Import 3D per faction). No Studio connection exists from Claude's side (only Rojo, which can't upload meshes), so the owner imports.
        - Waiting on: whether the human union guns replace the Terran set (kept as separate Human* ids until told); stats/prices for `Config.Weapons`; the Studio import (owner).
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

## 8. Open decisions (all weapons)

1. **Section R** (shields, damage types, faction identities): the decisions listed in R.13.
2. Then sections 4 and 5 are regenerated from the new model, for a final stats and price check.
3. Axiom Phase 3 open items (section 4, "Still open for your review").
4. Signature mechanics for Terran / Kethar / Veydran (later phase).
5. Axiom Cataclysm and Singularity: Legendary / Mythic candidates or regular weapons.
6. Legendary / Mythic: later update (section 6).
7. Sound ids: all weapons, plus the shield break and recharge sounds.

Decided 2026-12-12: Human renames; no new faction (Terran = humans, the Human Union models
replace the TD guns); every faction's guns exclusive; free faction pistol as the default plus the
shared TD Breacher; 16 levels for every faction; a separate regenerating shield layer (Halo-style)
that every incoming hit interrupts; the provisional damage multipliers as simulation targets only.
