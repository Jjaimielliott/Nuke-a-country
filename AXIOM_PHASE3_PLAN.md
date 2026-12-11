# Axiom Collective arsenal: Phase 3 plan (revision 2, for review)

Status: direction approved 2026-12-11 with corrections (below). **Not implemented yet:** no code, Config, UI, save, monetisation or git changes have been made. Implementation starts only after you review this revision.
Models: `blender/axiom_meshy/` (Phase 2, done).

## Revision 2: approved decisions and corrections (2026-12-11)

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

### Balance check (recalculated, reloads included)

Sustained DPS = damage x pellets x magazine / (magazine x fire interval + reload): one target, body shots, no splash, no Disruption, no headshots. Melee = damage / swing time. Terran weapons only gain damage (+12% a level), so Terran Lv 9 = x2.08, Lv 10 = x2.20, Lv 20 = x3.40 of Lv 0. Terran magazines and reloads are the game's `Config.ClassAmmo` values (no Terran weapon overrides them).

| Weapon | Lv 0 DPS | Terran Lv 0 | Lv 0 vs Terran (target +10..25%) | Lv 9 DPS | Terran Lv 9 / Lv 10 | Lv 16 DPS | Target (Terran Lv 20 x1.05) | Lv 16 vs target | Burst DPS Lv 16 (no reload) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A-22 Laser Pistol | 72 | 59 (Vanguard) | +21% | 131 | 123 / 131 | 217 | 212 | +2.3% | 283 |
| A-71 Particle Rifle | 97 | 88 (Breach) | +11% | 195 | 182 / 193 | 312 | 312 | -0.0% | 421 |
| A-91 Convergence SMG | 94 | 84 (Raptor) | +12% | 183 | 175 / 185 | 299 | 301 | -0.5% | 443 |
| A-63 Rupture Shotgun | 86 | 75 (Hammer) | +15% | 162 | 157 / 166 | 270 | 269 | +0.2% | 347 |
| A-150 Coherence Sniper | 60 | 53 (Longshot) | +12% | 123 | 111 / 117 | 193 | 191 | +1.1% | 245 |
| A-180 Annihilator RPG | 52 | 44 (Bastion) | +18% | 94 | 92 / 98 | 157 | 159 | -1.3% | 215 |
| A-54 Disruptor | 80 | none | n/a | 141 | n/a | 201 | 200 (own cap) | +0.6% | 254 |
| A-80 Solstice Blade | 100 | 80 (Breacher) | +25% | 184 | 166 / 176 | 286 | 286 | +0.0% | 286 |

How this compares with the intended targets:
- **Lv 0, target +10-25% over the Terran counterpart:** all inside (+11% Rifle to +25% Blade). The Blade sits at the top of the range because melee has to close distance first.
- **Lv 9, target about Terran Lv 9-10:** Pistol, Rifle, SMG, Shotgun and Annihilator fall between Terran Lv 9 and Lv 10. **Two run slightly above Terran Lv 10:** Sniper 123 vs 117 (+5%) and Blade 184 vs 176 (+5%). Both are small, and the sniper's headshot ceiling is lower than before (below); I'd leave them, but can trim one damage step each if you prefer.
- **Lv 16, target Terran Lv 20 x1.05:** every weapon within ±2.5% of it (largest: Pistol +2.3%, Annihilator -1.3%). The differences come from rounding damage steps to whole percentages.
- **Disruptor:** no Terran counterpart; its own cap is 200 sustained DPS at Lv 16 (between the Longshot and Vanguard ceilings), reached at +0.6%. Disruption itself (+10% to +25% damage taken for 3 s, for every attacker) is on top and is not in these numbers.
- **What the numbers leave out:** headshots (Pistol x2 to x2.25, Sniper x2 to x2.2, other guns x2), splash on groups (Annihilator, Disruptor), and burst DPS (last column, before the reload).

### Sniper lethality (Coherence Sniper)

Player health = 100 + armour, and armour health grows +10% per armour level up to Lv 20 (x3). The sniper does 120 body / 240 headshot at Lv 0, 227 / 476 at Lv 9, 320 / 705 at Lv 16 (headshot x2.2; revision 1 had x2.4, now Precision Matrix II and III give +0.05 each instead of +0.15).

- **Body shots (new "Coherence Limit", sniper only):** a body shot on a player deals at most 90% of that player's maximum health, so it never kills from full health, at any weapon level, against any armour, Disruption included (the limit is applied last). NPCs, defences and airships take full damage. The existing Terran Longshot is not changed (at Lv 20 its 323 body shot already one-shots up to Iron; that is existing behaviour, left as it is).
- **Headshots:** lethal against lower tiers, never against the top ones:

| Armour tier | Max health (armour Lv 0 / Lv 20) | Headshot Lv 0 (240) | Headshot Lv 9 (476) | Headshot Lv 16 (705) |
|---|---:|---|---|---|
| No Armour | 100 / 100 | one-shot | one-shot | one-shot |
| Leather | 125 / 175 | one-shot | one-shot | one-shot |
| Chainmail | 150 / 250 | one-shot up to armour Lv 18 | one-shot | one-shot |
| Iron | 190 / 370 | one-shot up to armour Lv 5 | one-shot | one-shot |
| Gold | 240 / 520 | one-shot up to armour Lv 0 | one-shot up to armour Lv 16 | one-shot |
| Diamond | 320 / 760 | survives | one-shot up to armour Lv 7 | one-shot up to armour Lv 17 |
| Obsidian | 450 / 1150 | survives | one-shot up to armour Lv 0 | one-shot up to armour Lv 7 |
| Vibranium | 620 / 1660 | survives | survives | one-shot up to armour Lv 1 |
| Mjolnir | 850 / 2350 | survives | survives | survives |
| Energy Shield | 1200 / 3400 | survives | survives | survives |

Mjolnir and Energy Shield always survive a Coherence headshot; Vibranium survives from armour Lv 2. For comparison the existing Longshot at Lv 20 headshots for 646. Disruption (+25% at most) on the target raises headshots by up to a quarter; if you want headshots to ignore Disruption I can exclude the sniper from it.

## 0. Audit: what the game does today (from the code, not assumed)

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

## Pricing and premium summary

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

## Balance approach

- **Level 0:** each Axiom weapon is 10-25% stronger than its Terran counterpart. They are faction-only and cost more.
- **Level 9 (free maximum):** about level 9-10 of a Terran weapon (Sniper and Blade 5% above Lv 10; see the balance check).
- **Level 16 (premium maximum):** about 5% above the Terran weapon at level 20 (measured: within ±2.5% of that target), which is the game's existing ceiling. Paying never makes a weapon stronger than what the game already allows, and a paid Axiom weapon is never worse than a free maxed Terran one.
- **Each upgrade changes one or two stats**, and every weapon has its own mix. Damage, the biggest lever, is spread out so no single level is a spike.
- **Disruptor:** it has no Terran counterpart, so it's capped at about 200 sustained damage per second, between the Longshot and Vanguard ceilings. Its value is the Disruption debuff on top of that.
- **Sniper:** body shots never kill a player from full health (Coherence Limit); headshots one-shot lower armour tiers only (x2 rising to x2.2 at level 16). See "Sniper lethality".

## A. Weapon balance table: base statistics (level 0) and prices

| Weapon | Slot / class | Damage | Headshot | Fire interval | Capacity | Reload | Range | Spread | Recoil* | Special | Price |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| A-22 Laser Pistol | Primary / Hand Cannon | 24 | x2 | 0.24s | 15 | 1.4s | 450 | 0.006 | 0.3 | Focus: semi-auto, near-perfect accuracy; headshots x2. | $15K |
| A-71 Particle Rifle | Primary / Auto Rifle | 17 | x2 | 0.12s | 36 | 2.0s | 500 | 0.01 | 0.35 | Steady particle stream; the all-rounder. | $40K |
| A-91 Convergence SMG | Primary / SMG | 11 | x2 | 0.075s | 48 | 2.0s | 230 | 0.03 | 0.35 | Very high fire rate, short range; crystal magazine. | $50K |
| A-63 Rupture Shotgun | Special / Shotgun | 12 x9 | x2 | 0.85s | 6 | 2.4s | 150 | 0.055 | 0.9 | 9 hard-light pellets; devastating up close. | $100K |
| A-150 Coherence Sniper | Special / Sniper Rifle | 120 | x2 | 1.45s | 5 | 2.8s | 1600 | 0.0 | 0.9 | Twin-cell lance. COHERENCE LIMIT (new code): a body shot on a player deals at most 90% of their max health, so it never kills from full health at any level; NPCs and airships take full damage. Headshots one-shot lower armour tiers only (see the sniper table). | $200K |
| A-180 Annihilator RPG | Heavy / Rocket Launcher | 220 (26-stud blast) | - | 2.5s | 2 | 3.4s | 900 | 0.0 | 0.9 | Heavy blast (26-stud splash). Players take 60% of it as splash, like the Bastion. | $1.25M |
| A-54 Disruptor | Special / Pulse Rifle | 60 (6-stud blast) | - | 0.55s | 12 | 2.4s | 400 | 0.008 | 0.6 | Energy burst (6-stud splash). DISRUPTION (new code): a hit target takes +10% damage from everyone for 3 s, rising to +25% at Lv 16. | $250K |
| A-80 Solstice Blade | Melee / Hard-Light Blade | 85 | - | 0.85s | - | - | 12 | 0 | 0 | Melee: hits everything in a short cone, lunges forward. No ammo. | $1M |

*Recoil is the per-shot camera kick (the client uses 0.35, or 0.9 for splash weapons, today). Making it per-weapon needs a small client change.

### Power check against the Terran set: sustained damage per second (incl. reloads), one target, body shots

| Weapon | Lv 0 | Lv 9 (free max) | Lv 16 (premium max) | x at Lv 9 | x at Lv 16 | Terran counterpart |
|---|---:|---:|---:|---:|---:|---|
| A-22 Laser Pistol | 72 | 131 | 217 | x1.82 | x3.01 | TD Vanguard (Hand Cannon) |
| A-71 Particle Rifle | 97 | 195 | 312 | x2.01 | x3.22 | TD Breach (Auto Rifle) |
| A-91 Convergence SMG | 94 | 183 | 299 | x1.94 | x3.17 | TD Raptor (SMG) |
| A-63 Rupture Shotgun | 86 | 162 | 270 | x1.88 | x3.12 | TD Hammer (Shotgun) |
| A-150 Coherence Sniper | 60 | 123 | 193 | x2.06 | x3.23 | TD Longshot (Sniper) |
| A-180 Annihilator RPG | 52 | 94 | 157 | x1.80 | x2.99 | TD Bastion (Rocket) |
| A-54 Disruptor | 80 | 141 | 201 | x1.76 | x2.51 | - |
| A-80 Solstice Blade | 100 | 184 | 286 | x1.84 | x2.86 | TD Breacher (Melee) |

| Terran (open to every faction) | Lv 0 | Lv 9 | Lv 20 (max) |  |  |
|---|---:|---:|---:|---:|---:|
| TD Breach (Auto Rifle) | 88 | 182 | 298 | x2.08 | x3.40 |
| TD Raptor (SMG) | 84 | 175 | 286 | x2.08 | x3.40 |
| TD Vanguard (Hand Cannon) | 59 | 123 | 202 | x2.08 | x3.40 |
| TD Hammer (Shotgun) | 75 | 157 | 256 | x2.08 | x3.40 |
| TD Longshot (Sniper) | 53 | 111 | 181 | x2.08 | x3.40 |
| TD Bastion (Rocket) | 44 | 92 | 151 | x2.08 | x3.40 |
| TD Breacher (Melee) | 80 | 166 | 272 | x2.08 | x3.40 |

## B. Upgrade progression: all 16 levels

Levels 1-9 cost cash only. Levels 10-16 also cost cash, but stay locked until the weapon's Robux unlock is owned. Cost is the game's existing function, unchanged: `Config.WeaponUpgradeCost(id, current)` = floor(max(price, $2K) x 0.5 x 1.6^current x faction modifier), where *current* is the level before the upgrade, so the step to level N costs max(price, $2K) x 0.5 x 1.6^(N-1). Axiom's Military-manufacturing modifier is 1.0 today. Example, Laser Pistol ($15K): Lv 1 = $7.5K, Lv 2 = $12K, Lv 16 = $8.65M.

#### A-22 Laser Pistol (`AxiomLaserPistol`), premium unlock R$ 149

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

#### A-71 Particle Rifle (`AxiomParticleRifle`), premium unlock R$ 199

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

#### A-91 Convergence SMG (`AxiomConvergenceSMG`), premium unlock R$ 199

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

#### A-63 Rupture Shotgun (`AxiomRuptureShotgun`), premium unlock R$ 299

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

#### A-150 Coherence Sniper (`AxiomCoherenceSniper`), premium unlock R$ 399

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Coherence focus | +21% damage | $100K | 145.2 | 1.450s | 5 | 2.8s |
| 2 | FREE | Cell swap | -8% reload time | $160K | 145.2 | 1.450s | 5 | 2.58s |
| 3 | FREE | Precision matrix | +0.1x headshot | $256K | 145.2 | 1.450s | 5 | 2.58s |
| 4 | FREE | Coherence focus II | +21% damage | $410K | 170.4 | 1.450s | 5 | 2.58s |
| 5 | FREE | Long-field lens | +10% range | $655K | 170.4 | 1.450s | 5 | 2.58s |
| 6 | FREE | Capacitor | +5% fire rate | $1.05M | 170.4 | 1.377s | 5 | 2.58s |
| 7 | FREE | Coherence focus III | +21% damage | $1.68M | 195.6 | 1.377s | 5 | 2.58s |
| 8 | FREE | Cell swap II | -8% reload time | $2.68M | 195.6 | 1.377s | 5 | 2.35s |
| 9 | FREE | Coherence focus IV | +26% damage | $4.29M | 226.8 | 1.377s | 5 | 2.35s |
| 10 | PREMIUM | Precision matrix II | +0.05x headshot | $6.87M | 226.8 | 1.377s | 5 | 2.35s |
| 11 | PREMIUM | Coherence focus V | +26% damage | $11M | 258.0 | 1.377s | 5 | 2.35s |
| 12 | PREMIUM | Cell swap III | -8% reload time | $17.6M | 258.0 | 1.377s | 5 | 2.13s |
| 13 | PREMIUM | Capacitor II | +5% fire rate | $28.1M | 258.0 | 1.309s | 5 | 2.13s |
| 14 | PREMIUM | Coherence focus VI | +26% damage | $45M | 289.2 | 1.309s | 5 | 2.13s |
| 15 | PREMIUM | Precision matrix III | +0.05x headshot | $72.1M | 289.2 | 1.309s | 5 | 2.13s |
| 16 | PREMIUM | CAPSTONE Coherent Lance | +26% damage, +1 capacity | $115M | 320.4 | 1.309s | 6 | 2.13s |

**Max (Lv 16):** damage 320.4, interval 1.309s, capacity 6, headshot x2.2, range 1760, recoil 0.90. Cash to reach Lv 9: $11.3M; Lv 16: $307M.

#### A-180 Annihilator RPG (`AxiomAnnihilator`), premium unlock R$ 499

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

#### A-54 Disruptor (`AxiomDisruptor`), premium unlock R$ 399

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

#### A-80 Solstice Blade (`AxiomSolsticeBlade`), premium unlock R$ 499

| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | FREE | Edge resonance | +12% damage | $500K | 95.2 | 0.850s | - | - |
| 2 | FREE | Swift recovery | -6% swing recovery | $800K | 95.2 | 0.799s | - | - |
| 3 | FREE | Extended edge | +8% range | $1.28M | 95.2 | 0.799s | - | - |
| 4 | FREE | Edge resonance II | +12% damage | $2.05M | 105.4 | 0.799s | - | - |
| 5 | FREE | Lunge thrusters | +4 lunge | $3.28M | 105.4 | 0.799s | - | - |
| 6 | FREE | Edge resonance III | +12% damage | $5.24M | 115.6 | 0.799s | - | - |
| 7 | FREE | Swift recovery II | -6% swing recovery | $8.39M | 115.6 | 0.751s | - | - |
| 8 | FREE | Edge resonance IV | +12% damage | $13.4M | 125.8 | 0.751s | - | - |
| 9 | FREE | Edge resonance V | +15% damage | $21.5M | 138.5 | 0.751s | - | - |
| 10 | PREMIUM | Solar edge | +15% damage | $34.4M | 151.3 | 0.751s | - | - |
| 11 | PREMIUM | Swift recovery III | -6% swing recovery | $55M | 151.3 | 0.706s | - | - |
| 12 | PREMIUM | Extended edge II | +8% range | $88M | 151.3 | 0.706s | - | - |
| 13 | PREMIUM | Solar edge II | +15% damage | $141M | 164.1 | 0.706s | - | - |
| 14 | PREMIUM | Lunge thrusters II | +4 lunge | $225M | 164.1 | 0.706s | - | - |
| 15 | PREMIUM | Solar edge III | +15% damage | $360M | 176.8 | 0.706s | - | - |
| 16 | PREMIUM | CAPSTONE Solstice | +15% damage, -6% swing recovery | $576M | 189.6 | 0.664s | - | - |

**Max (Lv 16):** damage 189.6, interval 0.664s, capacity -, lunge 44, range 14. Cash to reach Lv 9: $56.4M; Lv 16: $1.54B.


## C. Monetisation design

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

## D. Technical implementation plan

### Git starting point (inspected 2026-12-11, nothing changed)

- Current branch **`level0-buildings`**, HEAD `7c9a06b` ("Only raise a building once its first upgrade is bought"). No upstream is set, so it has not been pushed.
- **158 uncommitted entries, about 91 MB:**
  - 6 modified tracked files: `PLAN.md`, `src/shared/WeaponRigs.lua` (+774 lines), `blender/faction_weapons/run.py`, `wlib.py`, `.gitignore` and `__pycache__/wlib.cpython-313.pyc`.
  - Untracked: `AXIOM_PHASE3_PLAN.md`, `blender/axiom_meshy/`, `graphify-out/`, and in `blender/faction_weapons/` about 60 `.blend` files (the bulk of the 91 MB, up to 9 MB each), their `.py` build scripts, the kit and review scripts, and 45 `export/` folders (Axiom, Kethar and Veydran models).

**Checkpoint, in this order, once you say go** (nothing is discarded, reset, stashed or overwritten at any point):
1. **Backup copy outside the repo:** every modified and untracked file copied with its folder structure to `C:\Users\Jaimi\PersonalProjects\NukeACountry\checkpoints\2026-12-11_level0-buildings\`, plus `git diff` saved there as `tracked_changes.patch`. Then compare file counts and sizes.
2. **Checkpoint commit on `level0-buildings`** of the text work: `PLAN.md`, `WeaponRigs.lua`, `run.py`, `wlib.py`, `.gitignore`, the new `.py` / `.ps1` scripts, `blender/axiom_meshy/` (its own `.gitignore` already keeps out the GLB sources, exports and renders) and `AXIOM_PHASE3_PLAN.md`. **Left out of the commit, still on disk and in the backup:** the `.blend` files and `export/` folders (about 90 MB of binaries; I'd add them to `.gitignore` only if you agree), the tracked `.pyc` (a build artefact) and `graphify-out/`. Say if you want the binaries committed instead.
3. **`git switch -c axiom-arsenal`** from that commit. Switching to a new branch doesn't touch the working tree, so untracked files stay exactly where they are.
4. Nothing is pushed or merged.

### Files

| File | Change |
|---|---|
| `src/shared/Config.lua` | 8 entries in `Config.Weapons` (`Faction = "Axiom"`, `Textured = true`, `MaxLevel = 16`, `FreeLevels = 9`, `Mag` / `ReloadTime` / `Splash` / `Pellets` / `Melee` / `Lunge`, `Headshot`, `Recoil`, and an `Upgrades` list of the 16 steps above). Add them to `WeaponOrder`. New `Config.WeaponPasses`. New `Config.WeaponStats(id, level, data)` that returns every stat at a level. **Terran weapons take the exact same path as today** (only damage scales, cap 20). `WeaponDamage` / `WeaponAmmo` call it. New `Config.WeaponMaxLevelFor(id)`. New `Config.WeaponPasses` (8 placeholder ids) and `Config.AxiomBundlePass` (placeholder). `BodyShotCap = 0.9` on the Coherence Sniper only. `Config.AmmoCheck = "log"` (see below). Existing functions keep their exact results for Terran ids |
| `src/server/GameServer.server.lua` (no new top-level locals) | `WeaponRemote`: per-weapon cap and the premium gate. `FireRemote`: fire-rate check, damage, range, spread, pellets, splash and headshot from `WeaponStats`. Disruption: a short `L.disrupted[target] = {until, bonus}` that raises damage taken. Pass cache on join (weapon passes + bundle), `R.WeaponPassRemote`, `PromptGamePassPurchaseFinished`. Sniper Coherence Limit applied last, just before damage reaches a player (direct hits and the `PvPHook` "Hit" call). Server ammo tracking (below). Save loader: clamp with `WeaponMaxLevelFor` (16 for Axiom, still 20 for Terran) |
| `src/client/CombatController.client.lua` | Magazine, reload, fire interval and recoil from `WeaponStats` at the player's level (a display/feel change only; the server stays authoritative) |
| `src/client/ClientUI.client.lua` | Axiom rows show "Lv x/16" and a PREMIUM badge, and open the terminal |
| **new** `src/client/AxiomTerminal.lua` (ModuleScript) | The Axiom upgrade terminal, kept out of ClientUI because of the local limit |
| `src/shared/WeaponRigs.lua` | Regenerated: stale Axiom* entries replaced with rigs for the 8 new ids (cell pull, pump rack, orb spin, fin spread, blade materialise) |
| `blender/axiom_meshy/` | Add reload keyframes per weapon and a rig export that `make_rigs.py` reads |
| Studio (you) | Import the 8 `export/<Id>/<Id>_GAME.fbx` with Import 3D into `ReplicatedStorage.Models`, then save `Models.rbxm` (as in `blender/IMPORT_NEW_MODELS.md`). I'll write exact steps |
| `PLAN.md`, `blender/IMPORT_NEW_MODELS.md` | Updated |

### Server-side ammo validation (security)

Today the client alone counts rounds and reloads; the server only limits fire rate. What I found in the code:
- The client spends exactly one round per `FireRemote` (burst extra shots are added by the server, not sent), keeps a count per weapon id, keeps it across respawns and weapon swaps, and before every reload sends `PoseRemote("Reload", time)` with the time from `Config.WeaponAmmo`.

Proposed design, the same for every gun (Terran and Axiom; melee has no ammo and is skipped):
1. **Server mirror:** `L.ammo[player][weaponId] = { left, refillAt }`, session-only, never saved. It starts full, like the client's.
2. **Shot:** after the existing fire-rate check, if a reload is due (`now >= refillAt`) the magazine refills; then a shot with no rounds left, or during a reload, is refused. Otherwise one round is spent.
3. **Reload:** on `PoseRemote "Reload"` the server ignores the time the client sends and uses `Config` (`WeaponAmmo`, at the player's level for Axiom): `refillAt = now + reload time x 0.85`. The 15% margin covers network delay, so a legitimate player is never refused.
4. **Always lenient towards the player:** every path where client and server can disagree (a shot dropped by the fire-rate check, a reload cancelled by a weapon swap, lag) leaves the server thinking the player has **more** rounds, never fewer. Enforcement also allows one round of slack.
5. **Rollout in two steps with a switch:** `Config.AmmoCheck = "log"` first: the server counts would-be refusals per player and weapon and prints them, refusing nothing. After testing every Terran and Axiom gun with zero false positives, it becomes `"enforce"`. Setting it back to `"off"` returns to today's behaviour at once.
6. All state lives in `L.*` tables (no new top-level locals).

### Save data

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
- **2-player local server:** PvP, splash and Disruption; Coherence Limit (a body shot never kills from full health at sniper Lv 0, 9 and 16 against each armour tier) and the headshot table above. PvP Disruption is wired only after I have read `PvPHook` in Studio.
- **Bundle:** owning only the bundle unlocks levels 10-16 on all eight weapons; owning neither keeps them locked.
- **Ammo validation:** in `"log"` mode, play every Terran and Axiom gun (normal fire, empty-mag auto reload, manual reload, swapping mid-reload, death and respawn, high fire rate, simulated lag in Studio): zero logged refusals. In `"enforce"` mode, a test script that fires without reloading is refused after the magazine empties.
- **Terran regression:** Terran prices, upgrade costs, damage at Lv 0/9/20, magazines and reloads are identical to before (checked against the current values).
- **Performance:** 8 players holding Axiom weapons.

## E. Risk assessment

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

## Implementation safeguards (as you set them)

- No DataStore key change, no progress wipe, no save migration.
- No change to the map or unrelated systems; Terran weapons and their progression untouched; no weapon id removed or renamed.
- New code stays within the Luau local limits (`L.*` / `R.*` / new modules).
- `PvPHook` read in Studio before PvP Disruption is built.
- All eight weapons tested: upgrades, saving, faction restrictions, multiplayer combat and performance.
- No commit beyond the checkpoint above without your approval; nothing pushed, merged or published.

## Still open for your review

1. This revision as a whole.
2. **Checkpoint:** the backup + text-only checkpoint commit on `level0-buildings`, then `axiom-arsenal`. Should the `.blend` and `export/` binaries (about 90 MB) be committed, or kept out of git (on disk and in the backup)?
3. Sniper and Blade at Lv 9 are about 5% above Terran Lv 10: keep, or trim one damage step each?
4. Should Disruption raise Coherence Sniper headshots, or should the sniper ignore it?
