-- Config (ModuleScript in ReplicatedStorage)
-- Every number, name and price in the game lives here.

local Config = {}

-- Faction bonuses (ReplicatedStorage.Factions). A cost/production formula below takes
-- an optional save table (or the client's state); without one, or with no faction, or
-- while the stat is inactive, the modifier is exactly 1 and the number is unchanged.
local Factions = require(script.Parent:WaitForChild("Factions"))
function Config.FactionModifier(data, stat)
	return type(data) == "table" and Factions.Modifier(data.FactionId, stat) or 1
end

Config.SaveKey = "NukeACountry_v1" -- change this to wipe everyone's saves
Config.MaxPlots = 10 -- set Max Players to 10 in Game Settings to match
Config.StudioDemoBots = true -- fill empty plots with bot countries when testing in Studio
Config.PlotSpacing = 440
Config.RingRadius = 1150 -- islands sit in a circle this far from the centre

Config.StartCash = 0
Config.StartUranium = 10
Config.BaseCooldown = 30 -- launching is free but slow; the skill tree speeds it up
Config.PayoutScale = 8 -- one big payout per launch
Config.IslandSize = 320 -- your country: base in the middle, city around it
Config.OfflineCapHours = 8
Config.AutoSaveEvery = 60 -- seconds between autosaves
Config.SessionLockSeconds = 120 -- how long another server's lock is respected
Config.OfflineRate = 0.5
Config.AutosaveInterval = 60

-- Rebirth resets your stats (upgrade and skill levels, cash) but keeps everything you
-- bought (skins, weapons, turret types, jets, specials). Each rebirth gives a bigger
-- multiplier and raises the level cap of the big upgrades so you can go further.
-- Safe Rebirth (Robux) keeps your stats and cash too.
Config.RebirthBaseCost = 1e9
Config.RebirthGrowth = 40
Config.RebirthBonus = 0.5
Config.RebirthExtraLevels = 10 -- extra max levels per rebirth for upgrades marked Rebirth = true

-- Shields
Config.JoinShield = 120
Config.HitShield = 120 -- after a raid on foot
Config.LockDuration = 90
Config.LockCooldown = 300
Config.SpecialCooldown = 10

-- Buildings take damage when other players nuke you (nobody loses cash)
Config.BuildingHP = 100
Config.NukeBuildingDamage = 20
Config.SpecialBuildingDamage = 12 -- per airstrike bomb / barrage nuke
Config.HannibalBuildingDamage = 60
Config.RepairTime = 3 -- seconds holding E
Config.ShootDownWindow = 0.7 -- share of the flight you can still shoot it down in

-- Raids on foot (by boat)
Config.RaidDuration = 75
Config.RaidTimePerBoatLevel = 0.5
Config.RaidCooldown = 120
Config.RaidHoldTime = 4
Config.GroundRaidSteal = 0.10
Config.GroundRaidBonus = 5
Config.BoatSpeed = 140 -- studs per second at level 0
Config.BoatSpeedPerLevel = 0.02

-- Combat
Config.GunFireRate = 0.11
Config.GunDamage = 20
Config.HeadshotDamage = 40
Config.DefenseDamage = 25
Config.SoldierHealth = 40
Config.SoldierDamage = 5
Config.SoldierRange = 90
Config.TroopTurretHealth = 150
Config.TroopTurretDamage = 4
Config.TroopTurretRange = 110

-- Movement during raids
Config.CombatWalkSpeed = 22
Config.CombatSprintSpeed = 30
Config.SlideSpeed = 50
Config.SlideTime = 0.75

-- Clans
Config.ClanCost = 5000
Config.ClanBonusPerMember = 0.1
Config.ClanBonusMax = 0.5

-- Spin wheel
Config.FreeSpinInterval = 12 * 3600

-- Fictional country tiers. "Country Tier" upgrades your country: bigger city, bigger payouts.
Config.Countries = {
	{ Name = "Pebble Isle", Grid = 4, Value = 25, Cost = 10 },
	{ Name = "Grumbleshire", Grid = 5, Value = 90, Cost = 18 },
	{ Name = "Vexmoor", Grid = 6, Value = 300, Cost = 30 },
	{ Name = "Duskreach", Grid = 7, Value = 1000, Cost = 45 },
	{ Name = "Ironvale", Grid = 8, Value = 3500, Cost = 65 },
	{ Name = "Cindermark", Grid = 9, Value = 12000, Cost = 90 },
	{ Name = "Stormhollow", Grid = 10, Value = 40000, Cost = 120 },
	{ Name = "Titanreach", Grid = 11, Value = 140000, Cost = 160 },
	{ Name = "Megalopia", Grid = 12, Value = 500000, Cost = 210 },
	{ Name = "Omnia Prime", Grid = 13, Value = 2000000, Cost = 280 },
}

---------------------------------------------------------------------------
-- Upgrades (bought on the pads in front of each building, or in the shop)
---------------------------------------------------------------------------
Config.UpgradeOrder = {
	"CountrySize",
	"NukePad",
	"Expansion",
	"Reactor",
	"Bank",
	"AATurrets",
	"TurretPower",
	"TroopTurrets",
	"Soldiers",
	"Boat",
	"AirWing",
}

-- Cash is everything: the Reactor makes it, every upgrade costs it.
-- Costs grow ~75% a level (Reactor Lv 40 is ~700B), income grows almost as fast.
Config.Upgrades = {
	CountrySize = { Name = "Country Tier", Desc = "Grow your country's city: bigger nuke payouts.", Max = 9, BaseCost = 5000, Growth = 200 },
	NukePad = { Name = "Nuke Level", Desc = "Tougher nukes: harder for anti-air to shoot down, +3% cash each.", Max = 100, BaseCost = 500, Growth = 1.62, Rebirth = true },
	Expansion = { Name = "Island Expansion", Desc = "Buy another island next to yours (+10% cash). Move buildings onto it!", Max = 3, BaseCost = 1e7, Growth = 1000 },
	Reactor = { Name = "Reactor", Desc = "Makes cash every second. Collect it at the Reactor.", Max = 100, BaseCost = 130, Growth = 1.75, Rebirth = true },
	Bank = { Name = "Reactor Storage", Desc = "Reactor holds +1 minute of cash before you collect.", Max = 20, BaseCost = 1000, Growth = 3.5 },
	AATurrets = { Name = "Anti-Air Turret", Desc = "+9% chance to shoot down incoming nukes.", Max = 8, BaseCost = 2000, Growth = 8 },
	TurretPower = { Name = "Turret Power", Desc = "+0.4% shoot-down chance. New turret design every 10 levels.", Max = 100, BaseCost = 1500, Growth = 1.6, Rebirth = true },
	TroopTurrets = { Name = "Anti-Troop Turret", Desc = "Gun turret that shoots raiders.", Max = 6, BaseCost = 3000, Growth = 10 },
	Soldiers = { Name = "Soldier Squad", Desc = "Soldiers guard your vault from raiders.", Max = 12, BaseCost = 1500, Growth = 5 },
	Boat = { Name = "Raid Boat", Desc = "Faster boat, +0.5s raid time. New warship every 10 levels.", Max = 100, BaseCost = 2000, Growth = 1.6, Rebirth = true },
	AirWing = { Name = "Air Wing", Desc = "Free airstrikes on a timer. Each level: +25% airstrike cash, faster recharge, +1 jet every 3 levels.", Max = 50, BaseCost = 25000, Growth = 1.7, Rebirth = true },
	-- old uranium upgrades: kept only so old saves load; not sold any more
	Drills = { Name = "Uranium Drill", Desc = "", Max = 0, BaseCost = 0, Growth = 1, Hidden = true },
	DrillSpeed = { Name = "Drill Speed", Desc = "", Max = 0, BaseCost = 0, Growth = 1, Hidden = true },
}

-- Which building's pads sell which upgrades
Config.BuildingUpgrades = {
	Launch = { "CountrySize", "NukePad", "Expansion" },
	Reactor = { "Reactor" },
	Bank = { "Bank" },
	AirDefense = { "AATurrets", "TurretPower" },
	Barracks = { "Soldiers", "TroopTurrets" },
	Dock = { "Boat" },
	Airbase = { "AirWing" },
}
Config.BuildingNames = {
	Launch = "Launch Control",
	Mine = "Uranium Mine",
	Reactor = "Reactor",
	Bank = "Bank",
	AirDefense = "Air Defense",
	Barracks = "Barracks",
	Depot = "Weapons Depot",
	Airbase = "Airbase",
}

---------------------------------------------------------------------------
-- Nuke Skill Tree (paid with cash, or gems). Cash cost = BaseCost x SkillCashScale x Growth^(level x 1.6). Grid = where the node sits
-- in the tree window (column, row). Requires = { { node, level } ... }
---------------------------------------------------------------------------
-- One-time skill wipe: any save whose SkillWipe is below this has every skill reset to 0 on load.
Config.SkillWipeVersion = 1
Config.SkillOrder = { "Yield", "Radius", "Demolition", "Reload", "Salvo", "Speed", "Stealth", "AutoLaunch", "Cluster" }
Config.SkillMax = 30
Config.Skills = {
	Yield = { Name = "Warhead Yield", Desc = "+50% cash per nuke.", Max = 30, BaseCost = 20, Growth = 1.45, Grid = Vector2.new(2, 1), Requires = {} },
	Radius = { Name = "Blast Radius", Desc = "Bigger blast: flattens more of their city.", Max = 30, BaseCost = 60, Growth = 1.6, Grid = Vector2.new(1, 2), Requires = { { "Yield", 2 } } },
	Demolition = { Name = "Demolition", Desc = "+25% damage to enemy buildings.", Max = 30, BaseCost = 150, Growth = 1.7, Grid = Vector2.new(1, 3), Requires = { { "Radius", 3 } } },
	Reload = { Name = "Reload Speed", Desc = "Launch 6% faster.", Max = 30, BaseCost = 40, Growth = 1.5, Grid = Vector2.new(2, 2), Requires = { { "Yield", 1 } } },
	Salvo = { Name = "Salvo", Desc = "+1 extra nuke every launch for every 3 levels.", Max = 30, BaseCost = 150, Growth = 2, Grid = Vector2.new(2, 3), Requires = { { "Reload", 1 } } },
	Speed = { Name = "Missile Speed", Desc = "Nukes fly faster.", Max = 30, BaseCost = 80, Growth = 1.55, Grid = Vector2.new(2, 4), Requires = { { "Salvo", 1 } } },
	Stealth = { Name = "Stealth Coating", Desc = "+2 Nuke Level each: harder to shoot down.", Max = 30, BaseCost = 120, Growth = 1.6, Grid = Vector2.new(3, 2), Requires = { { "Yield", 3 } } },
	AutoLaunch = { Name = "Auto-Launcher", Desc = "Fires for you, even AFK. Kept after rebirth.", Max = 1, BaseCost = 800, Growth = 1, Grid = Vector2.new(3, 3), Requires = { { "Reload", 5 } } },
	-- Robux only: extra cash + building damage on every nuke (bomblet blasts removed 2026-12-15 for performance)
	Cluster = { Name = "Cluster Bombs", Desc = "ROBUX ONLY. +15% nuke cash and +20% building damage per level.", Max = 30, BaseCost = 400, Growth = 1.5, Grid = Vector2.new(3, 4), Requires = {}, RobuxOnly = true },
}

-- Enemy airship event
Config.Airship = {
	FirstAfter = 90, -- seconds after the server starts
	Every = 300,
	Lifetime = 100,
	Count = 5, -- ships per attack
	BaseHP = 200,
	HPPerPlayer = 120,
	ClickDamage = 12,
	TurretDamage = 4, -- per anti-air turret level, per volley
	BombEvery = 3,
	BombDamage = 10, -- to a building
	RewardPayouts = 10, -- cash per ship = this many of your nuke payouts
	RewardUranium = 120, -- uranium is only for cosmetics now (floors)
	XP = 50, -- per ship
	NukeDamage = 150, -- per nuke that hits a ship (x warhead yield)
	-- every attack is led by one boss ship (the Harbinger): more health, bigger reward
	BossHPMultiplier = 4,
	BossRewardMultiplier = 4,
}

---------------------------------------------------------------------------
-- Personal weapons: shoot airships any time (Q to arm), and fight in raids.
-- Loadout slots: 1 Primary, 2 Special, 3 Heavy, 4 Melee (also V, or F in combat).
-- Every weapon is unlocked with cash and upgraded to Lv 20.
-- Models: Weapon_<Id>_<Body|Trim|Dark|Glow> in ReplicatedStorage > Models.
-- To add a gun: add it to WeaponOrder and Weapons, then model it in Blender.
---------------------------------------------------------------------------
-- Magazine size and reload time (seconds) by weapon class. Melee never reloads.
Config.ClassAmmo = {
	["Auto Rifle"] = { 32, 1.6 },
	["Hand Cannon"] = { 8, 1.8 },
	SMG = { 40, 1.4 },
	["Pulse Rifle"] = { 30, 1.7 },
	Shotgun = { 6, 2.2 },
	["Sniper Rifle"] = { 5, 2.4 },
	["Grenade Launcher"] = { 1, 1.6 },
	["Machine Gun"] = { 100, 3.2 },
	["Drum Launcher"] = { 8, 2.6 },
	["Rocket Launcher"] = { 2, 2.8 },
}
function Config.WeaponAmmo(id, level)
	local weapon = Config.Weapons[id] and Config.WeaponStats(id, level or 0)
	local ammo = weapon and not weapon.Melee and Config.ClassAmmo[weapon.Class]
	if not ammo then
		return nil
	end
	return weapon.Mag or ammo[1], weapon.ReloadTime or ammo[2]
end

-- 16-level faction weapons (WeaponLevels.lua, generated by tools/weapon_levels.py). Levels 1-9 are
-- bought with cash; 10-16 also need the weapon's premium unlock (Robux). Weapons without a
-- WeaponLevels entry (the TD guns) keep the old path: only damage scales, +12% a level, max 20.
function Config.WeaponLevelData(id)
	if Config._weaponLevels == nil then
		local module = script.Parent:WaitForChild("WeaponLevels", 5) -- (a client can run before it replicates)
		local ok, levels = false, nil
		if module then
			ok, levels = pcall(require, module)
		end
		Config._weaponLevels = ok and levels or false
	end
	return Config._weaponLevels and Config._weaponLevels[id] or nil
end

function Config.WeaponMaxLevelFor(id)
	local levels = Config.WeaponLevelData(id)
	return levels and #levels or Config.WeaponMaxLevel
end

-- the highest level reachable without the premium unlock
function Config.WeaponFreeLevels(id)
	local levels = Config.WeaponLevelData(id)
	return levels and levels.FreeLevels or Config.WeaponMaxLevel
end

-- Every stat of a weapon at a level: the Config.Weapons entry with that level's values on top
-- (cached; read-only). Level 0, or a weapon without level data, is the plain entry.
Config._statCache = {}
function Config.WeaponStats(id, level)
	local weapon = Config.Weapons[id]
	local levels = Config.WeaponLevelData(id)
	level = math.floor(tonumber(level) or 0)
	if not weapon or not levels or level <= 0 then
		return weapon
	end
	level = math.min(level, #levels)
	local cache = Config._statCache[id]
	if not cache then
		cache = {}
		Config._statCache[id] = cache
	end
	if not cache[level] then
		local stats = {}
		for key, value in pairs(levels[level]) do
			if key ~= "Name" and key ~= "Benefit" then
				stats[key] = value
			end
		end
		cache[level] = setmetatable(stats, { __index = weapon })
	end
	return cache[level]
end

Config.WeaponSlots = { "Primary", "Special", "Heavy", "Melee" }
Config.WeaponSlotKeys = { "1", "2", "3", "4 / V" }
Config.WeaponOrder = {
	-- (2026-12-12: the faction arsenals replace the TD guns, and the owner removed the TD Breacher.
	-- The old TD guns stay defined below so saves still load, but aren't sold.)
	"HumanM6CSidearm", "HumanM7SMG", "HumanMASCBattleRifle", "HumanM90Shotgun", "HumanSRS99Sniper", "HumanM16GrenadeLauncher", "HumanM739LMG", "HumanM41RocketLauncher", -- Terran
	"KetharRuptureSMG", "KetharDominionRepeater", "KetharHellforgedPlasma", "KetharRavagerShotgun", "KetharBloodspikeSniper", "KetharScrapfireLMG", "KetharScourgeLauncher", "KetharCrimsonAnnihilator", "KetharEnergyMace", -- Kethar
	"VeydranPlasmaPistol", "VeydranPlasmaSMG", "VeydranPlasmaRifle", "VeydranCrystalRifle", "VeydranTraceRifle", "VeydranCrystalShotgun", "VeydranBeamSniper", "VeydranPlasmaLauncher", "VeydranGravityHammer", "VeydranEnergyBlade", -- Veydran
	"AxiomLaserPistol", "AxiomParticleRifle", "AxiomConvergenceSMG", "AxiomRuptureShotgun", "AxiomCoherenceSniper", "AxiomDisruptor", "AxiomAnnihilator", "AxiomSolsticeBlade", -- Axiom
}

local function rgb(r, g, b)
	return Color3.fromRGB(r, g, b)
end

-- Class: what kind of weapon it is. Burst = shots per trigger pull.
-- Melee weapons lunge forward and hit everything in a short cone.
-- Colours: Body (main shell), Trim (accent), Dark (grips, barrels), Glow (neon), Tracer.
Config.Weapons = {
	-- >>> FACTION ARSENALS (generated) >>>
	-- FACTION ARSENALS (generated by tools/gen_weapon_config.py from the approved section R model,
	-- 2026-12-12). Each set is exclusive to its faction. Level 0 stats; levels 1-16 are in
	-- WeaponLevels.lua (tools/weapon_levels.py). Bloom = recoil (section R).
	-- TERRAN DIRECTORATE: Human Union arsenal (Ballistic: accurate, low recoil, big magazines) ----
	HumanM6CSidearm = {
		Name = "HU-6 Sidearm", Faction = "Terran", Slot = "Primary", Class = "Hand Cannon", Desc = "Semi-auto service pistol. Terran's free default weapon.",
		Textured = true,
		Damage = 23.8, Pellets = 1, Spread = 0.0037, Bloom = 0.04, FireRate = 0.27, Range = 450, Mag = 16, ReloadTime = 1.35, Cash = 0, UpgradeBase = 15000,
		Body = rgb(80, 86, 92), Trim = rgb(196, 118, 38), Dark = rgb(40, 42, 46), Glow = rgb(255, 170, 60), Tracer = rgb(255, 200, 120),
	},
	HumanM7SMG = {
		Name = "HU-7 SMG", Faction = "Terran", Slot = "Primary", Class = "SMG", Desc = "Compact SMG with a deep magazine.",
		Textured = true,
		Damage = 7.4, Pellets = 1, Spread = 0.0225, Bloom = 0.04, FireRate = 0.059, Range = 240, Mag = 57, ReloadTime = 1.35, Cash = 50000,
		Body = rgb(80, 86, 92), Trim = rgb(196, 118, 38), Dark = rgb(40, 42, 46), Glow = rgb(255, 170, 60), Tracer = rgb(255, 200, 120),
	},
	HumanMASCBattleRifle = {
		Name = "HU-MASC Battle Rifle", Faction = "Terran", Slot = "Primary", Class = "Pulse Rifle", Desc = "3-round burst, accurate at range. Magazine counts bursts.",
		Textured = true,
		Damage = 12.5, Pellets = 1, Burst = 3, Spread = 0.0053, Bloom = 0.04, FireRate = 0.324, Range = 550, Mag = 16, ReloadTime = 1.62, Cash = 40000,
		Body = rgb(80, 86, 92), Trim = rgb(196, 118, 38), Dark = rgb(40, 42, 46), Glow = rgb(255, 170, 60), Tracer = rgb(255, 200, 120),
	},
	HumanM90Shotgun = {
		Name = "HU-90 Shotgun", Faction = "Terran", Slot = "Special", Class = "Shotgun", Desc = "10-pellet pump shotgun.",
		Textured = true,
		Damage = 9.1, Pellets = 10, Spread = 0.045, Bloom = 0, FireRate = 0.765, Range = 160, Mag = 8, ReloadTime = 2.07, Cash = 100000,
		Body = rgb(80, 86, 92), Trim = rgb(196, 118, 38), Dark = rgb(40, 42, 46), Glow = rgb(255, 170, 60), Tracer = rgb(255, 200, 120),
	},
	HumanSRS99Sniper = {
		Name = "HU-99 Anti-Materiel Rifle", Faction = "Terran", Slot = "Special", Class = "Sniper Rifle", Desc = "Heavy anti-materiel sniper. Body shots never kill from full health.",
		Textured = true,
		Damage = 102.3, Pellets = 1, Spread = 0, Bloom = 0, FireRate = 1.26, Range = 1700, Mag = 5, ReloadTime = 2.16, Cash = 200000,
		Body = rgb(80, 86, 92), Trim = rgb(196, 118, 38), Dark = rgb(40, 42, 46), Glow = rgb(255, 170, 60), Tracer = rgb(255, 200, 120),
	},
	HumanM739LMG = {
		Name = "HU-39 Squad LMG", Faction = "Terran", Slot = "Heavy", Class = "Machine Gun", Desc = "Belt-fed LMG, the steadiest long-range fire.",
		Textured = true,
		Damage = 11.9, Pellets = 1, Spread = 0.021, Bloom = 0.04, FireRate = 0.081, Range = 450, Mag = 117, ReloadTime = 3.24, Cash = 250000,
		Body = rgb(80, 86, 92), Trim = rgb(196, 118, 38), Dark = rgb(40, 42, 46), Glow = rgb(255, 170, 60), Tracer = rgb(255, 200, 120),
	},
	HumanM16GrenadeLauncher = {
		Name = "HU-16 Grenade Launcher", Faction = "Terran", Slot = "Special", Class = "Grenade Launcher", Desc = "Drum of grenades (14-stud blast). Players take 60% as splash.",
		Textured = true,
		Damage = 53.8, Pellets = 1, Spread = 0, Bloom = 0, FireRate = 0.72, Range = 500, Mag = 5, ReloadTime = 2.34, Splash = 14, Cash = 250000, Headshot = 1,
		Body = rgb(80, 86, 92), Trim = rgb(196, 118, 38), Dark = rgb(40, 42, 46), Glow = rgb(255, 170, 60), Tracer = rgb(255, 200, 120),
	},
	HumanM41RocketLauncher = {
		Name = "HU-41 Rocket Launcher", Faction = "Terran", Slot = "Heavy", Class = "Rocket Launcher", Desc = "Twin-tube rocket launcher (26-stud blast).",
		Textured = true,
		Damage = 154, Pellets = 1, Spread = 0, Bloom = 0, FireRate = 2.16, Range = 900, Mag = 3, ReloadTime = 2.7, Splash = 26, Cash = 1250000, Headshot = 1,
		Body = rgb(80, 86, 92), Trim = rgb(196, 118, 38), Dark = rgb(40, 42, 46), Glow = rgb(255, 170, 60), Tracer = rgb(255, 200, 120),
	},
	-- KETHAR DOMINION (Scrap: brutal health damage, loose and heavy recoil) ----
	KetharRuptureSMG = {
		Name = "Rupture SMG", Faction = "Kethar", Slot = "Primary", Class = "SMG", Desc = "Hard-hitting, wild SMG.",
		Textured = true,
		Damage = 17.8, Pellets = 1, Spread = 0.0405, Bloom = 0.18, FireRate = 0.081, Range = 220, Mag = 40, ReloadTime = 1.65, Cash = 50000,
		Body = rgb(70, 40, 36), Trim = rgb(170, 40, 30), Dark = rgb(30, 22, 20), Glow = rgb(255, 70, 40), Tracer = rgb(255, 110, 70),
	},
	KetharDominionRepeater = {
		Name = "Dominion Repeater", Faction = "Kethar", Slot = "Primary", Class = "Auto Rifle", Desc = "Slow, heavy-calibre auto rifle.",
		Textured = true,
		Damage = 25.7, Pellets = 1, Spread = 0.0162, Bloom = 0.18, FireRate = 0.15, Range = 450, Mag = 29, ReloadTime = 1.87, Cash = 40000,
		Body = rgb(70, 40, 36), Trim = rgb(170, 40, 30), Dark = rgb(30, 22, 20), Glow = rgb(255, 70, 40), Tracer = rgb(255, 110, 70),
	},
	KetharHellforgedPlasma = {
		Name = "Hellforged Plasma", Faction = "Kethar", Slot = "Primary", Class = "Hand Cannon", Desc = "Heavy plasma bolts. Kethar's free default weapon.",
		Textured = true,
		Damage = 52.5, Pellets = 1, Spread = 0.0121, Bloom = 0.18, FireRate = 0.5, Range = 450, Mag = 7, ReloadTime = 1.65, Cash = 0, UpgradeBase = 15000,
		Body = rgb(70, 40, 36), Trim = rgb(170, 40, 30), Dark = rgb(30, 22, 20), Glow = rgb(255, 70, 40), Tracer = rgb(255, 110, 70),
	},
	KetharRavagerShotgun = {
		Name = "Ravager Shotgun", Faction = "Kethar", Slot = "Special", Class = "Shotgun", Desc = "7 jagged slugs; brutal up close.",
		Textured = true,
		Damage = 20.3, Pellets = 7, Spread = 0.081, Bloom = 0, FireRate = 1.062, Range = 140, Mag = 5, ReloadTime = 2.53, Cash = 100000,
		Body = rgb(70, 40, 36), Trim = rgb(170, 40, 30), Dark = rgb(30, 22, 20), Glow = rgb(255, 70, 40), Tracer = rgb(255, 110, 70),
	},
	KetharBloodspikeSniper = {
		Name = "Bloodspike Sniper", Faction = "Kethar", Slot = "Special", Class = "Sniper Rifle", Desc = "Spike-throwing sniper. Body shots never kill from full health.",
		Textured = true,
		Damage = 166, Pellets = 1, Spread = 0.0047, Bloom = 0, FireRate = 1.75, Range = 1500, Mag = 4, ReloadTime = 2.64, Cash = 200000,
		Body = rgb(70, 40, 36), Trim = rgb(170, 40, 30), Dark = rgb(30, 22, 20), Glow = rgb(255, 70, 40), Tracer = rgb(255, 110, 70),
	},
	KetharScrapfireLMG = {
		Name = "Scrapfire LMG", Faction = "Kethar", Slot = "Heavy", Class = "Machine Gun", Desc = "Scrap-fed LMG: huge hits, heavy recoil.",
		Textured = true,
		Damage = 32.2, Pellets = 1, Spread = 0.0297, Bloom = 0.18, FireRate = 0.112, Range = 400, Mag = 81, ReloadTime = 3.96, Cash = 250000,
		Body = rgb(70, 40, 36), Trim = rgb(170, 40, 30), Dark = rgb(30, 22, 20), Glow = rgb(255, 70, 40), Tracer = rgb(255, 110, 70),
	},
	KetharScourgeLauncher = {
		Name = "Scourge Launcher", Faction = "Kethar", Slot = "Heavy", Class = "Drum Launcher", Desc = "Drum of bio-charges (12-stud blast).",
		Textured = true,
		Damage = 72.3, Pellets = 1, Spread = 0, Bloom = 0, FireRate = 1, Range = 600, Mag = 5, ReloadTime = 2.86, Splash = 12, Cash = 1000000, Headshot = 1,
		Body = rgb(70, 40, 36), Trim = rgb(170, 40, 30), Dark = rgb(30, 22, 20), Glow = rgb(255, 70, 40), Tracer = rgb(255, 110, 70),
	},
	KetharCrimsonAnnihilator = {
		Name = "Crimson Annihilator", Faction = "Kethar", Slot = "Heavy", Class = "Rocket Launcher", Desc = "Bigger hit, tighter blast than a rocket.",
		Textured = true,
		Damage = 237.7, Pellets = 1, Spread = 0, Bloom = 0, FireRate = 3, Range = 900, Mag = 2, ReloadTime = 3.3, Splash = 22, Cash = 1250000, Headshot = 1,
		Body = rgb(70, 40, 36), Trim = rgb(170, 40, 30), Dark = rgb(30, 22, 20), Glow = rgb(255, 70, 40), Tracer = rgb(255, 110, 70),
	},
	KetharEnergyMace = {
		Name = "Energy Mace", Faction = "Kethar", Slot = "Melee", Class = "Energy Mace", Desc = "Heavy swings that hit everything in a short cone.",
		Textured = true,
		Damage = 69, Pellets = 1, Spread = 0, FireRate = 0.75, Range = 11, Melee = true, Lunge = 28, Cash = 1000000,
		Body = rgb(70, 40, 36), Trim = rgb(170, 40, 30), Dark = rgb(30, 22, 20), Glow = rgb(255, 70, 40), Tracer = rgb(255, 110, 70),
	},
	-- VEYDRAN ASCENDANCY (Plasma: breaks shields, fast cycling; crystal weapons are their own type) ----
	VeydranPlasmaPistol = {
		Name = "Plasma Pistol", Faction = "Veydran", Slot = "Primary", Class = "Hand Cannon", Desc = "Rapid, precise plasma sidearm. Veydran's free default weapon.",
		Textured = true,
		Damage = 24.18, Pellets = 1, Spread = 0.0045, Bloom = 0.12, FireRate = 0.255, Range = 450, Mag = 12, ReloadTime = 1.5, Cash = 0, UpgradeBase = 15000,
		Body = rgb(60, 70, 90), Trim = rgb(90, 200, 160), Dark = rgb(24, 28, 36), Glow = rgb(120, 255, 190), Tracer = rgb(150, 255, 200),
	},
	VeydranPlasmaSMG = {
		Name = "Plasma SMG", Faction = "Veydran", Slot = "Primary", Class = "SMG", Desc = "Fast-cycling plasma SMG.",
		Textured = true,
		Damage = 9.55, Pellets = 1, Spread = 0.027, Bloom = 0.12, FireRate = 0.055, Range = 240, Mag = 44, ReloadTime = 1.5, Cash = 50000,
		Body = rgb(60, 70, 90), Trim = rgb(90, 200, 160), Dark = rgb(24, 28, 36), Glow = rgb(120, 255, 190), Tracer = rgb(150, 255, 200),
	},
	VeydranPlasmaRifle = {
		Name = "Plasma Rifle", Faction = "Veydran", Slot = "Primary", Class = "Auto Rifle", Desc = "Steady plasma auto rifle; strips shields.",
		Textured = true,
		Damage = 14.82, Pellets = 1, Spread = 0.0108, Bloom = 0.12, FireRate = 0.102, Range = 480, Mag = 32, ReloadTime = 1.7, Cash = 40000,
		Body = rgb(60, 70, 90), Trim = rgb(90, 200, 160), Dark = rgb(24, 28, 36), Glow = rgb(120, 255, 190), Tracer = rgb(150, 255, 200),
	},
	VeydranCrystalRifle = {
		Name = "Crystal Rifle", Faction = "Veydran", Slot = "Primary", Class = "Pulse Rifle", Desc = "3-shard burst. Magazine counts bursts.",
		Textured = true,
		Damage = 12.82, Pellets = 1, Burst = 3, Spread = 0.0063, Bloom = 0.12, FireRate = 0.306, Range = 550, Mag = 12, ReloadTime = 1.8, Cash = 40000, DamageType = "Crystal",
		Body = rgb(60, 70, 90), Trim = rgb(170, 110, 255), Dark = rgb(24, 28, 36), Glow = rgb(200, 150, 255), Tracer = rgb(215, 180, 255),
	},
	VeydranTraceRifle = {
		Name = "Trace Rifle", Faction = "Veydran", Slot = "Special", Class = "Auto Rifle", Desc = "Continuous beam: very fast, pin-point, long range.",
		Textured = true,
		Damage = 4.91, Pellets = 1, Spread = 0.0027, Bloom = 0.12, FireRate = 0.034, Range = 600, Mag = 90, ReloadTime = 2.2, Cash = 250000,
		Body = rgb(60, 70, 90), Trim = rgb(90, 200, 160), Dark = rgb(24, 28, 36), Glow = rgb(120, 255, 190), Tracer = rgb(150, 255, 200),
	},
	VeydranCrystalShotgun = {
		Name = "Crystal Shotgun", Faction = "Veydran", Slot = "Special", Class = "Shotgun", Desc = "8 crystal shards, tighter spread.",
		Textured = true,
		Damage = 12, Pellets = 8, Spread = 0.045, Bloom = 0, FireRate = 0.722, Range = 170, Mag = 6, ReloadTime = 2.3, Cash = 100000, DamageType = "Crystal",
		Body = rgb(60, 70, 90), Trim = rgb(170, 110, 255), Dark = rgb(24, 28, 36), Glow = rgb(200, 150, 255), Tracer = rgb(215, 180, 255),
	},
	VeydranBeamSniper = {
		Name = "Beam Sniper", Faction = "Veydran", Slot = "Special", Class = "Sniper Rifle", Desc = "Fast-cycling beam sniper. Body shots never kill from full health.",
		Textured = true,
		Damage = 102.27, Pellets = 1, Spread = 0, Bloom = 0, FireRate = 1.19, Range = 1700, Mag = 4, ReloadTime = 2.4, Cash = 200000,
		Body = rgb(60, 70, 90), Trim = rgb(90, 200, 160), Dark = rgb(24, 28, 36), Glow = rgb(120, 255, 190), Tracer = rgb(150, 255, 200),
	},
	VeydranPlasmaLauncher = {
		Name = "Plasma Launcher", Faction = "Veydran", Slot = "Heavy", Class = "Drum Launcher", Desc = "Plasma orbs (16-stud blast).",
		Textured = true,
		Damage = 56.91, Pellets = 1, Spread = 0, Bloom = 0, FireRate = 0.68, Range = 700, Mag = 4, ReloadTime = 2.6, Splash = 16, Cash = 1000000, Headshot = 1,
		Body = rgb(60, 70, 90), Trim = rgb(90, 200, 160), Dark = rgb(24, 28, 36), Glow = rgb(120, 255, 190), Tracer = rgb(150, 255, 200),
	},
	VeydranGravityHammer = {
		Name = "Gravity Hammer", Faction = "Veydran", Slot = "Melee", Class = "Gravity Hammer", Desc = "Slow, crushing swings with longer reach.",
		Textured = true,
		Damage = 89.91, Pellets = 1, Spread = 0, FireRate = 1.05, Range = 13, Melee = true, Lunge = 22, Cash = 1000000,
		Body = rgb(60, 70, 90), Trim = rgb(90, 200, 160), Dark = rgb(24, 28, 36), Glow = rgb(120, 255, 190), Tracer = rgb(150, 255, 200),
	},
	VeydranEnergyBlade = {
		Name = "Energy Blade", Faction = "Veydran", Slot = "Melee", Class = "Energy Blade", Desc = "Fast cuts and the longest lunge.",
		Textured = true,
		Damage = 51.36, Pellets = 1, Spread = 0, FireRate = 0.6, Range = 11, Melee = true, Lunge = 40, Cash = 1000000,
		Body = rgb(60, 70, 90), Trim = rgb(90, 200, 160), Dark = rgb(24, 28, 36), Glow = rgb(120, 255, 190), Tracer = rgb(150, 255, 200),
	},
	-- AXIOM COLLECTIVE (Hard-light: versatile, precise, smaller magazines) ----
	AxiomLaserPistol = {
		Name = "A-22 Laser Pistol", Faction = "Axiom", Slot = "Primary", Class = "Hand Cannon", Desc = "Precise hard-light sidearm. Axiom's free default weapon.",
		Textured = true,
		Damage = 29.8, Pellets = 1, Spread = 0.0043, Bloom = 0.06, FireRate = 0.3, Range = 450, Mag = 9, ReloadTime = 1.42, Cash = 0, UpgradeBase = 15000,
		Body = rgb(210, 214, 220), Trim = rgb(60, 200, 255), Dark = rgb(40, 44, 52), Glow = rgb(90, 220, 255), Tracer = rgb(150, 235, 255),
	},
	AxiomParticleRifle = {
		Name = "A-71 Particle Rifle", Faction = "Axiom", Slot = "Primary", Class = "Auto Rifle", Desc = "Accurate, steady particle rifle.",
		Textured = true,
		Damage = 17.4, Pellets = 1, Spread = 0.0102, Bloom = 0.06, FireRate = 0.12, Range = 500, Mag = 24, ReloadTime = 1.61, Cash = 40000,
		Body = rgb(210, 214, 220), Trim = rgb(60, 200, 255), Dark = rgb(40, 44, 52), Glow = rgb(90, 220, 255), Tracer = rgb(150, 235, 255),
	},
	AxiomConvergenceSMG = {
		Name = "A-91 Convergence SMG", Faction = "Axiom", Slot = "Primary", Class = "SMG", Desc = "Controlled close-range SMG.",
		Textured = true,
		Damage = 9.7, Pellets = 1, Spread = 0.0255, Bloom = 0.06, FireRate = 0.065, Range = 230, Mag = 33, ReloadTime = 1.42, Cash = 50000,
		Body = rgb(210, 214, 220), Trim = rgb(60, 200, 255), Dark = rgb(40, 44, 52), Glow = rgb(90, 220, 255), Tracer = rgb(150, 235, 255),
	},
	AxiomRuptureShotgun = {
		Name = "A-63 Rupture Shotgun", Faction = "Axiom", Slot = "Special", Class = "Shotgun", Desc = "9-pellet hard-light shotgun.",
		Textured = true,
		Damage = 12.8, Pellets = 9, Spread = 0.051, Bloom = 0, FireRate = 0.85, Range = 150, Mag = 4, ReloadTime = 2.18, Cash = 100000,
		Body = rgb(210, 214, 220), Trim = rgb(60, 200, 255), Dark = rgb(40, 44, 52), Glow = rgb(90, 220, 255), Tracer = rgb(150, 235, 255),
	},
	AxiomCoherenceSniper = {
		Name = "A-150 Coherence Sniper", Faction = "Axiom", Slot = "Special", Class = "Sniper Rifle", Desc = "Coherent-beam sniper. Body shots never kill from full health.",
		Textured = true,
		Damage = 126.3, Pellets = 1, Spread = 0, Bloom = 0, FireRate = 1.4, Range = 1600, Mag = 3, ReloadTime = 2.28, Cash = 200000,
		Body = rgb(210, 214, 220), Trim = rgb(60, 200, 255), Dark = rgb(40, 44, 52), Glow = rgb(90, 220, 255), Tracer = rgb(150, 235, 255),
	},
	AxiomDisruptor = {
		Name = "A-54 Disruptor", Faction = "Axiom", Slot = "Special", Class = "Pulse Rifle", Desc = "Energy pulses with a small blast.",
		Textured = true,
		Damage = 70.1, Pellets = 1, Spread = 0.0068, Bloom = 0.06, FireRate = 0.55, Range = 400, Mag = 9, ReloadTime = 2.28, Splash = 6, Cash = 250000, Headshot = 1,
		Body = rgb(210, 214, 220), Trim = rgb(60, 200, 255), Dark = rgb(40, 44, 52), Glow = rgb(90, 220, 255), Tracer = rgb(150, 235, 255),
	},
	AxiomAnnihilator = {
		Name = "A-180 Annihilator RPG", Faction = "Axiom", Slot = "Heavy", Class = "Rocket Launcher", Desc = "Twin hard-light rockets, huge blast.",
		Textured = true,
		Damage = 186.2, Pellets = 1, Spread = 0, Bloom = 0, FireRate = 2.4, Range = 900, Mag = 2, ReloadTime = 2.85, Splash = 26, Cash = 1250000, Headshot = 1,
		Body = rgb(210, 214, 220), Trim = rgb(60, 200, 255), Dark = rgb(40, 44, 52), Glow = rgb(90, 220, 255), Tracer = rgb(150, 235, 255),
	},
	AxiomSolsticeBlade = {
		Name = "A-80 Solstice Blade", Faction = "Axiom", Slot = "Melee", Class = "Hard-Light Blade", Desc = "Hard-light blade: hits everything in a short cone, lunges forward.",
		Textured = true,
		Damage = 74.5, Pellets = 1, Spread = 0, FireRate = 0.85, Range = 12, Melee = true, Lunge = 29, Cash = 1000000,
		Body = rgb(210, 214, 220), Trim = rgb(60, 200, 255), Dark = rgb(40, 44, 52), Glow = rgb(90, 220, 255), Tracer = rgb(150, 235, 255),
	},
	-- <<< FACTION ARSENALS <<<

	-- TERRAN ARSENAL ----------------------------------------------------------
	-- The whole armoury: textured Blender models with animated reloads (blender/faction_weapons).
	-- 2026-12-12: retired from the shop (not in WeaponOrder): the Human Union guns above replace them.
	-- Kept defined so older saves still load; the TD Breacher is still everyone's shared melee.
	-- Was open to every faction since the older guns were removed (2026-12-09). Stats and prices are
	-- copied 1:1 from the old gun named in ModelFrom; ModelFrom is also the fallback look (those old
	-- meshes are still in ReplicatedStorage > Models) if Weapon_Terran*_ meshes are missing.
	-- Textured = keep the baked SurfaceAppearance instead of repainting the parts. Free to rebalance.
	TerranBreach = {
		Retired = true, -- not sold; only for players with no faction yet
		Name = "TD Breach", Slot = "Primary", Class = "Auto Rifle", Desc = "Directorate service rifle.",
		ModelFrom = "Ranger", Textured = true,
		Damage = 14, Pellets = 1, Spread = 0.012, FireRate = 0.11, Range = 450, Cash = 0,
		Body = rgb(80, 86, 92), Trim = rgb(196, 118, 38), Dark = rgb(40, 42, 46), Glow = rgb(255, 170, 60), Tracer = rgb(255, 200, 120),
	},
	TerranRaptor = {
		Retired = true, -- not sold; only for players with no faction yet
		Name = "TD Raptor", Slot = "Primary", Class = "SMG", Desc = "Armoured SMG, sprays up close.",
		ModelFrom = "Vespid", Textured = true,
		Damage = 8, Pellets = 1, Spread = 0.03, FireRate = 0.06, Range = 260, Cash = 15000,
		Body = rgb(80, 86, 92), Trim = rgb(196, 118, 38), Dark = rgb(40, 42, 46), Glow = rgb(255, 170, 60), Tracer = rgb(255, 200, 120),
	},
	TerranVanguard = {
		Retired = true, -- not sold; only for players with no faction yet
		Name = "TD Vanguard", Slot = "Primary", Class = "Hand Cannon", Desc = "Six-shot hand cannon.",
		ModelFrom = "Thornback", Textured = true,
		Damage = 46, Pellets = 1, Spread = 0.004, FireRate = 0.55, Range = 500, Cash = 8000,
		Body = rgb(80, 86, 92), Trim = rgb(196, 118, 38), Dark = rgb(40, 42, 46), Glow = rgb(255, 170, 60), Tracer = rgb(255, 200, 120),
	},
	TerranHammer = {
		Retired = true, -- not sold; only for players with no faction yet
		Name = "TD Hammer", Slot = "Special", Class = "Shotgun", Desc = "Pump shotgun with a side-saddle.",
		ModelFrom = "Breaker", Textured = true,
		Damage = 11, Pellets = 8, Spread = 0.06, FireRate = 0.8, Range = 160, Cash = 5000,
		Body = rgb(80, 86, 92), Trim = rgb(196, 118, 38), Dark = rgb(40, 42, 46), Glow = rgb(255, 170, 60), Tracer = rgb(255, 200, 120),
	},
	TerranLongshot = {
		Retired = true, -- not sold; only for players with no faction yet
		Name = "TD Longshot", Slot = "Special", Class = "Sniper Rifle", Desc = "Bolt-action sniper. Headshots x2.",
		ModelFrom = "Longwatch", Textured = true,
		Damage = 95, Pellets = 1, Spread = 0, FireRate = 1.3, Range = 1500, Cash = 40000,
		Body = rgb(80, 86, 92), Trim = rgb(196, 118, 38), Dark = rgb(40, 42, 46), Glow = rgb(255, 170, 60), Tracer = rgb(255, 200, 120),
	},
	TerranBastion = {
		Retired = true, -- not sold; only for players with no faction yet
		Name = "TD Bastion", Slot = "Heavy", Class = "Rocket Launcher", Desc = "Heavy rocket launcher, huge blast.",
		ModelFrom = "Redline", Textured = true,
		Damage = 160, Pellets = 1, Spread = 0, FireRate = 2.2, Range = 900, Splash = 25, Cash = 500000,
		Body = rgb(80, 86, 92), Trim = rgb(196, 118, 38), Dark = rgb(40, 42, 46), Glow = rgb(255, 170, 60), Tracer = rgb(255, 200, 120),
	},
	TerranBreacher = {
		Removed = true, -- removed by the owner 2026-12-12: nobody can use it (kept so saves load)
		Name = "TD Breacher", Slot = "Melee", Class = "Hatchet", Desc = "Breaching hatchet.",
		ModelFrom = "CombatKnife", Textured = true,
		Damage = 40, Pellets = 1, Spread = 0, FireRate = 0.5, Range = 10, Melee = true, Lunge = 30, Cash = 0,
		Body = rgb(80, 86, 92), Trim = rgb(196, 118, 38), Dark = rgb(40, 42, 46), Glow = rgb(255, 170, 60), Tracer = rgb(255, 200, 120),
	},
}
Config.WeaponMaxLevel = 20 -- TD guns; faction weapons: Config.WeaponMaxLevelFor (16)

-- Aiming (Halo-style: armed = the camera aims, crosshair in the middle).
-- Hold right mouse / L2 (or tap AIM on a phone) to aim down sights.
Config.AimPitchLimit = math.rad(50) -- arms tilt up / down with the view, at most this far
Config.AimShoulder = Vector3.new(1.6, 0.4, 0) -- third-person camera over the right shoulder
Config.AimShoulderADS = Vector3.new(0.4, 0.1, 0) -- extra shoulder offset when fully aimed in
Config.AimSightHeight = -0.42 -- first-person gun height when aimed in (0 = eye level)
-- how much the view zooms when aimed in (0.2 = 20% narrower), by weapon class
Config.AimZoom = { Default = 0.2, ["Sniper Rifle"] = 0.55, ["Hand Cannon"] = 0.25, ["Pulse Rifle"] = 0.28 }
-- classes that look through a full scope when aiming in first person (others use a red dot);
-- a weapon can override with Scope = true / false
Config.AimScope = { ["Sniper Rifle"] = true }
function Config.AimScoped(weapon)
	if not weapon or weapon.Melee then
		return false
	end
	if weapon.Scope ~= nil then
		return weapon.Scope == true
	end
	return Config.AimScope[weapon.Class] == true
end
function Config.AimZoomFor(weapon)
	if not weapon or weapon.Melee then
		return 0
	end
	return weapon.AimZoom or Config.AimZoom[weapon.Class] or Config.AimZoom.Default
end

-- Faction weapons: can this player (data) buy / upgrade / equip / fire it?
-- Weapons without a Faction are open to everyone. Server-authoritative: the client
-- only uses this to show the lock.
function Config.WeaponAllowed(id, data)
	local weapon = Config.Weapons[id]
	if not weapon then
		return false
	end
	local factionId = type(data) == "table" and data.FactionId or ""
	if weapon.Removed then
		return false
	end
	if weapon.Retired then
		-- the old TD guns: only until a faction is picked (then the faction arsenal replaces them)
		return Config.FactionDefaultWeapon[factionId] == nil
	end
	return weapon.Faction == nil or factionId == weapon.Faction
end

-- Each faction's free default weapon (approved 2026-12-12); no faction yet = the old TD rifle
Config.FactionDefaultWeapon = {
	Terran = "HumanM6CSidearm",
	Kethar = "KetharHellforgedPlasma",
	Veydran = "VeydranPlasmaPistol",
	Axiom = "AxiomLaserPistol",
}
function Config.DefaultWeapon(data)
	return type(data) == "table" and Config.FactionDefaultWeapon[data.FactionId] or "TerranBreach"
end

-- Give a player their faction's free pistol and clear slots holding guns they can't use.
-- Only adds (never removes owned weapons or levels). Called after loading and on a faction pick.
function Config.EnsureFactionWeapons(data)
	if type(data) ~= "table" or type(data.Weapons) ~= "table" or type(data.Loadout) ~= "table" then
		return
	end
	local default = Config.DefaultWeapon(data)
	data.Weapons[default] = data.Weapons[default] or 0
	for slot = 1, #Config.WeaponSlots do
		local id = data.Loadout[slot]
		if id and id ~= "" and not (data.Weapons[id] and Config.WeaponAllowed(id, data)) then
			data.Loadout[slot] = ""
		end
	end
	if (data.Loadout[1] or "") == "" then
		data.Loadout[1] = default
	end
end

-- Display name of the faction a weapon belongs to (nil = everyone's)
function Config.WeaponFactionName(id)
	local weapon = Config.Weapons[id]
	local faction = weapon and weapon.Faction and Factions.Get(weapon.Faction)
	return faction and faction.Name or nil
end

-- Which mesh set to show: the weapon's own Weapon_<Id>_* meshes if they've been imported
-- into `models` (ReplicatedStorage > Models), else its ModelFrom stand-in.
function Config.WeaponModelId(id, models)
	local weapon = Config.Weapons[id]
	if weapon and weapon.ModelFrom and not (models and models:FindFirstChild("Weapon_" .. id .. "_Body", true)) then
		return weapon.ModelFrom
	end
	return id
end

-- Moving-part rigs and reload keyframes for weapons modelled in blender/faction_weapons
-- (ReplicatedStorage > WeaponRigs, generated). Only used once the weapon's own meshes are imported.
function Config.WeaponRig(id, models)
	if Config.WeaponModelId(id, models) ~= id then
		return nil
	end
	local module = script.Parent:FindFirstChild("WeaponRigs")
	if not module then
		return nil
	end
	local ok, rigs = pcall(require, module)
	local rig = ok and rigs[id] or nil
	-- a rig made for a different model (e.g. the old Blender Axiom guns, replaced by the Meshy models)
	-- names moving parts that don't exist: ignore it rather than lose parts
	if rig and models then
		for _, part in ipairs(rig.Parts or {}) do
			if not models:FindFirstChild("Weapon_" .. id .. "_" .. part, true) then
				return nil
			end
		end
	end
	return rig
end

-- Every mesh name a weapon is built from: Body/Trim/Dark/Glow plus any moving parts (mag, bolt...).
function Config.WeaponMeshNames(id, models)
	local prefix = "Weapon_" .. Config.WeaponModelId(id, models) .. "_"
	local names = { prefix .. "Body", prefix .. "Trim", prefix .. "Dark", prefix .. "Glow" }
	local rig = Config.WeaponRig(id, models)
	for _, part in ipairs(rig and rig.Parts or {}) do
		table.insert(names, prefix .. part)
	end
	-- every other part imported with the weapon (the Meshy models' Blade_Body, Mag_Body, Fins...)
	local body = models and models:FindFirstChild(prefix .. "Body", true)
	if body and body.Parent then
		for _, child in ipairs(body.Parent:GetChildren()) do
			if child:IsA("BasePart") and string.sub(child.Name, 1, #prefix) == prefix and not table.find(names, child.Name) then
				table.insert(names, child.Name)
			end
		end
	end
	return names
end

-- Reload pose at progress p (0..1): { [tag] = { CFrame (rig space), visible } }, eased between keys.
function Config.WeaponRigPose(rig, p)
	if not (rig and rig.Tracks) then
		return nil
	end
	local t = math.clamp(p, 0, 1) * rig.Length
	local pose = {}
	for tag, keys in pairs(rig.Tracks) do
		local a, b = keys[1], keys[#keys]
		for i = 1, #keys - 1 do
			if t >= keys[i][1] and t <= keys[i + 1][1] then
				a, b = keys[i], keys[i + 1]
				break
			end
		end
		local span = b[1] - a[1]
		local x = span > 0 and math.clamp((t - a[1]) / span, 0, 1) or 1
		x = x * x * (3 - 2 * x) -- ease in/out
		pose[tag] = { a[2]:Lerp(b[2], x), (a[3] and b[3]) or (x < 0.5 and a[3]) or (x >= 0.5 and b[3]) }
	end
	return pose
end

-- Old weapon names from earlier saves
-- Old weapon names from earlier saves. Guns removed on 2026-12-09 carry over (with their upgrade
-- level) to the Terran gun that copied their stats; the rest are dropped on load.
Config.WeaponRenames = {
	Rifle = "TerranBreach", Shotgun = "TerranHammer", Sniper = "TerranLongshot", Launcher = "TerranBastion",
	Ranger = "TerranBreach", Vespid = "TerranRaptor", Thornback = "TerranVanguard", Breaker = "TerranHammer",
	Longwatch = "TerranLongshot", Redline = "TerranBastion", CombatKnife = "TerranBreacher",
}

function Config.WeaponSlotIndex(id)
	local weapon = Config.Weapons[id]
	return weapon and table.find(Config.WeaponSlots, weapon.Slot)
end

function Config.WeaponUpgradeCost(id, level, data)
	-- UpgradeBase: free faction pistols are upgraded as if they cost $15K (approved 2026-12-12)
	local base = math.max(Config.Weapons[id].UpgradeBase or Config.Weapons[id].Cash or 0, 2000)
	return math.floor(base * 0.5 * (1.6 ^ level) * Config.FactionModifier(data, "MilitaryManufacturingCost"))
end

-- Cash price to unlock a weapon (faction: military manufacturing)
function Config.WeaponPrice(id, data)
	return math.floor((Config.Weapons[id].Cash or 0) * Config.FactionModifier(data, "MilitaryManufacturingCost"))
end

-- data (optional): the shooter, for the faction weapon-damage bonus
function Config.WeaponDamage(id, level, data)
	local base
	if Config.WeaponLevelData(id) then
		base = Config.WeaponStats(id, level).Damage -- 16-level weapons: the generated table
	else
		base = Config.Weapons[id].Damage * (1 + 0.12 * level) -- TD guns: unchanged
	end
	return base * Config.FactionModifier(data, "ConventionalManufacturing")
end

-- Premium (levels 10-16): one game pass per weapon, or the faction's arsenal bundle.
-- 0 = not created yet: set the real ids after making the passes on the Creator Dashboard.
-- Until then premium levels can only be tested in Studio.
Config.WeaponPasses = {} -- [weapon id] = game pass id
Config.FactionBundlePass = { Terran = 0, Kethar = 0, Veydran = 0, Axiom = 0 }
function Config.WeaponPassId(id)
	return Config.WeaponPasses[id] or 0
end

---------------------------------------------------------------------------
-- Personal Shield (approved 2026-12-12, WEAPONS_PLAN.md section R): a Halo-style regenerating
-- layer in front of health on every player in combat. NOT the Energy Shield armour tier, NOT the
-- country protection shield, and never saved (session state only, full on spawn).
---------------------------------------------------------------------------
Config.PersonalShield = {
	Enabled = true,
	Ratio = 0.60, -- capacity = 60% of the player's max health (100 + armour)
	Min = 60, -- never below 60
	Delay = 5.0, -- seconds with no incoming hit before regeneration starts
	BrokenDelay = 6.0, -- the delay when the shield was knocked to 0
	RegenPerSecond = 0.40, -- share of capacity regained per second (full in 2.5 s)
	-- which Combat modes have shields ("Defend" = the owner defending a raid, counts as Raid)
	Modes = { Raid = true, Defend = true, PvP = true },
	-- NPC defenders / turrets hit players harder to make up for the new shield (1 + Ratio keeps
	-- their time to kill the same as before shields)
	NpcDamageScale = 1.60,
	HeadshotMultiplier = 2, -- Halo style: only when the shield was already down before the hit
	SniperBodyCap = 0.90, -- sniper body shots: at most 90% of max health per hit (never kills from full)
}

-- Faction damage types: multipliers against the Personal Shield and against health. Players only;
-- NPCs, turrets, buildings and airships always take raw damage. Read ONLY by
-- Config.ResolvePlayerHit, so they are never applied twice.
-- Veydran values are the approved totals / 1.10: Veydran's +10% faction damage bonus is already
-- inside Config.WeaponDamage, so plasma totals come out at exactly 1.30 / 0.85.
Config.DamageTypes = {
	Ballistic = { Shield = 0.90, Health = 1.10 }, -- Terran
	Scrap = { Shield = 0.75, Health = 1.25 }, -- Kethar
	Plasma = { Shield = 1.30 / 1.10, Health = 0.85 / 1.10 }, -- Veydran plasma
	Crystal = { Shield = 1.15 / 1.10, Health = 0.95 / 1.10 }, -- Veydran crystal weapons
	HardLight = { Shield = 1.05, Health = 1.05 }, -- Axiom
	Neutral = { Shield = 1, Health = 1 }, -- shared weapons, NPC fire
}
Config.FactionDamageType = { Terran = "Ballistic", Kethar = "Scrap", Veydran = "Plasma", Axiom = "HardLight" }

function Config.WeaponDamageType(id)
	local weapon = Config.Weapons[id]
	if not weapon then
		return "Neutral"
	end
	return weapon.DamageType or (weapon.Faction and Config.FactionDamageType[weapon.Faction]) or "Neutral"
end

function Config.PersonalShieldMax(maxHealth)
	local s = Config.PersonalShield
	return math.max(s.Min, s.Ratio * (maxHealth or 100))
end

-- One hit on a player (pure maths, no side effects; GameServer L.damagePlayer applies it).
-- shield: the target's current Personal Shield (0 if they have none right now)
-- raw: weapon damage (Config.WeaponDamage, x0.6 already for splash on players)
-- info: { Type = damage type name, Head = true, HeadMult = n, Sniper = true, MaxHealth = n }
-- Returns: newShield, healthDamage, shieldDamage, broke
function Config.ResolvePlayerHit(shield, raw, info)
	local kind = Config.DamageTypes[info.Type or "Neutral"] or Config.DamageTypes.Neutral
	local settings = Config.PersonalShield
	local shieldDamage, broke = 0, false
	local wasDown = shield <= 0
	if shield > 0 then
		local absorb = raw * kind.Shield
		if absorb < shield then
			return shield - absorb, 0, absorb, false -- the shield took all of it
		end
		shieldDamage = shield
		raw -= shield / kind.Shield -- the raw damage the shield couldn't absorb carries on
		shield = 0
		broke = true
	end
	local head = info.Head and wasDown -- Halo style: no headshot bonus through a shield
	if head then
		raw *= info.HeadMult or settings.HeadshotMultiplier
	end
	local healthDamage = math.max(raw, 0) * kind.Health
	if info.Sniper and not head then
		healthDamage = math.min(healthDamage, settings.SniperBodyCap * (info.MaxHealth or 100))
	end
	return shield, healthDamage, shieldDamage, broke
end

-- Recoil bloom (server-side, authoritative): each shot adds weapon.Bloom to heat, heat decays
-- BloomDecay per second up to BloomCap, real spread = Spread x (1 + heat).
Config.BloomDecay = 1.0
Config.BloomCap = 1.5

---------------------------------------------------------------------------
-- Special weapons: Robux only (also from codes and the wheel)
---------------------------------------------------------------------------
Config.SpecialOrder = { "Airstrike", "Barrage", "Wolfpack", "NovaBomb", "Satellite", "HaloRing", "BloodMoon", "Hannibal" }
Config.Specials = {
	Airstrike = { Name = "Airstrike", Icon = "✈", Desc = "3 jets bomb a target.", Hits = 3, SelfPayout = 10 },
	Barrage = { Name = "Nuclear Barrage", Icon = "☄", Desc = "10 nukes rain down on one target.", Hits = 10, SelfPayout = 40 },
	Wolfpack = { Name = "Wolfpack Rounds", Icon = "🐺", Desc = "A rocket splits into 8 hunter missiles over their city.", Hits = 8, SelfPayout = 45, Color = Color3.fromRGB(255, 120, 40) },
	NovaBomb = { Name = "Nova Bomb", Icon = "🌌", Desc = "A slow void orb that collapses into a giant purple blast.", Hits = 1, SelfPayout = 70, Color = Color3.fromRGB(170, 70, 255), RadiusScale = 2.5 },
	Satellite = { Name = "Orbital Laser", Icon = "🛰", Desc = "A satellite burns a line of lasers across their city.", Hits = 6, SelfPayout = 60, Color = Color3.fromRGB(80, 220, 255) },
	HaloRing = { Name = "Halo Ring", Icon = "💫", Desc = "A giant ring slams down and blasts all around it.", Hits = 8, SelfPayout = 80, Color = Color3.fromRGB(120, 200, 255) },
	BloodMoon = { Name = "Berserk Blood Moon", Icon = "🌕", Desc = "The sky turns red and a blood moon rains meteors.", Hits = 14, SelfPayout = 100, Color = Color3.fromRGB(220, 30, 40) },
	Hannibal = {
		Name = "Hannibal Directive",
		Icon = "☢",
		Desc = "Nukes EVERY country and base on the server.",
		Hits = 1,
		SelfPayout = 150,
		OtherCountryPayout = 15,
	},
}

---------------------------------------------------------------------------
-- Robux developer products. Create them on the Creator Hub
-- (your game > Monetization > Developer Products) and paste the IDs here.
-- Id = 0 means "not set up yet".
---------------------------------------------------------------------------
Config.CashPackOrder = { "Cash1K", "Cash2_5K", "Cash5K", "Cash10K", "Cash50K", "Cash100K", "Cash1M", "Cash1_5M", "Cash5M", "Cash10M", "Cash100M", "Cash1B", "Cash10B", "Cash100B", "Cash1T", "Cash10T", "Cash100T", "Cash1Qa", "Cash10Qa", "Cash100Qa", "Cash1Qi" }
Config.ProductOrder = { "Airstrike", "Barrage", "Wolfpack", "NovaBomb", "Satellite", "HaloRing", "BloodMoon", "Hannibal", "SafeRebirth", "CashSmall", "CashMedium", "CashLarge", "Spins3", "Spins10", "Revenge" }
Config.Products = {
	Airstrike = { Id = 0, Name = "3x Airstrike", Price = 49, Grant = { Airstrike = 3 } },
	Barrage = { Id = 0, Name = "Nuclear Barrage", Price = 99, Grant = { Barrage = 1 } },
	Wolfpack = { Id = 0, Name = "Wolfpack Rounds", Price = 99, Grant = { Wolfpack = 1 } },
	NovaBomb = { Id = 0, Name = "Nova Bomb", Price = 149, Grant = { NovaBomb = 1 } },
	Satellite = { Id = 0, Name = "Orbital Laser", Price = 149, Grant = { Satellite = 1 } },
	HaloRing = { Id = 0, Name = "Halo Ring", Price = 199, Grant = { HaloRing = 1 } },
	BloodMoon = { Id = 0, Name = "Berserk Blood Moon", Price = 249, Grant = { BloodMoon = 1 } },
	Hannibal = { Id = 0, Name = "Hannibal Directive", Price = 249, Grant = { Hannibal = 1 } },
	UraniumCrate = { Id = 0, Name = "Uranium Crate", Price = 25, Desc = "Gives cash (uranium is gone).", CashPayouts = 10 },
	ExtraSilo = { Id = 0, Name = "Extra Launch Silo", Price = 149, Desc = "+1 launch silo, +1 nuke every launch (up to 5 extra).", ExtraSilo = true },
	SafeRebirth = { Id = 0, Name = "Safe Rebirth", Price = 199, Desc = "Rebirth and KEEP your cash, upgrades and skills.", SafeRebirth = true },
	-- Cash packs scale with your progress (worth N of your nuke payouts)
	CashSmall = { Id = 0, Name = "Cash Pack", Price = 49, CashPayouts = 30 },
	-- fixed cash packs (SHOP > PACKS)
	Cash1K = { Id = 0, Name = "$1K", Price = 5, Cash = 1e3 },
	Cash2_5K = { Id = 0, Name = "$2.5K", Price = 10, Cash = 2.5e3 },
	Cash5K = { Id = 0, Name = "$5K", Price = 15, Cash = 5e3 },
	Cash10K = { Id = 0, Name = "$10K", Price = 25, Cash = 1e4 },
	Cash50K = { Id = 0, Name = "$50K", Price = 49, Cash = 5e4 },
	Cash100K = { Id = 0, Name = "$100K", Price = 75, Cash = 1e5 },
	Cash1M = { Id = 0, Name = "$1M", Price = 99, Cash = 1e6 },
	Cash1_5M = { Id = 0, Name = "$1.5M", Price = 129, Cash = 1.5e6 },
	Cash5M = { Id = 0, Name = "$5M", Price = 199, Cash = 5e6 },
	Cash10M = { Id = 0, Name = "$10M", Price = 249, Cash = 1e7 },
	Cash100M = { Id = 0, Name = "$100M", Price = 349, Cash = 1e8 },
	Cash1B = { Id = 0, Name = "$1B", Price = 449, Cash = 1e9 },
	Cash10B = { Id = 0, Name = "$10B", Price = 599, Cash = 1e10 },
	Cash100B = { Id = 0, Name = "$100B", Price = 799, Cash = 1e11 },
	Cash1T = { Id = 0, Name = "$1T", Price = 999, Cash = 1e12 },
	Cash10T = { Id = 0, Name = "$10T", Price = 1499, Cash = 1e13 },
	Cash100T = { Id = 0, Name = "$100T", Price = 1999, Cash = 1e14 },
	Cash1Qa = { Id = 0, Name = "$1Qa", Price = 2999, Cash = 1e15 },
	Cash10Qa = { Id = 0, Name = "$10Qa", Price = 4999, Cash = 1e16 },
	Cash100Qa = { Id = 0, Name = "$100Qa", Price = 7499, Cash = 1e17 },
	Cash1Qi = { Id = 0, Name = "$1Qi", Price = 9999, Cash = 1e18 },
	CashMedium = { Id = 0, Name = "Cash Crate", Price = 199, CashPayouts = 150 },
	CashLarge = { Id = 0, Name = "Cash Vault", Price = 399, CashPayouts = 400 },
	Spins3 = { Id = 0, Name = "3 Spins", Price = 39, Spins = 3 },
	Spins10 = { Id = 0, Name = "10 Spins", Price = 99, Spins = 10 },
	Revenge = { Id = 0, Name = "Revenge Barrage", Price = 99, Revenge = true },
	-- Robux upgrade tiers: one product per price. Higher levels use pricier tiers.
	Upgrade1 = { Id = 0, Name = "Upgrade (Tier 1)", Price = 15, UpgradeTier = 1 },
	Upgrade2 = { Id = 0, Name = "Upgrade (Tier 2)", Price = 25, UpgradeTier = 2 },
	Upgrade3 = { Id = 0, Name = "Upgrade (Tier 3)", Price = 45, UpgradeTier = 3 },
	Upgrade4 = { Id = 0, Name = "Upgrade (Tier 4)", Price = 75, UpgradeTier = 4 },
	Upgrade5 = { Id = 0, Name = "Upgrade (Tier 5)", Price = 125, UpgradeTier = 5 },
	Upgrade6 = { Id = 0, Name = "Upgrade (Tier 6)", Price = 199, UpgradeTier = 6 },
	Upgrade7 = { Id = 0, Name = "Upgrade (Tier 7)", Price = 299, UpgradeTier = 7 },
	Upgrade8 = { Id = 0, Name = "Upgrade (Tier 8)", Price = 499, UpgradeTier = 8 },
	-- Floor skins bought with Robux: one product per price tier
	Floor1 = { Id = 0, Name = "Floor (Tier 1)", Price = 49, FloorTier = 1 },
	Floor2 = { Id = 0, Name = "Floor (Tier 2)", Price = 99, FloorTier = 2 },
	Floor3 = { Id = 0, Name = "Floor (Tier 3)", Price = 199, FloorTier = 3 },
}
Config.UpgradeTierCount = 8

-- Which Robux tier an upgrade/skill level costs (rises with level)
function Config.RobuxTier(maxLevel, level)
	return math.clamp(1 + math.floor(level / math.max(maxLevel, 1) * Config.UpgradeTierCount), 1, Config.UpgradeTierCount)
end

function Config.RobuxUpgradePrice(kind, id, level)
	local info = kind == "Skill" and Config.Skills[id] or Config.Upgrades[id]
	local tier = Config.RobuxTier(info.Max, level)
	return Config.Products["Upgrade" .. tier].Price, tier
end

---------------------------------------------------------------------------
-- Skins
---------------------------------------------------------------------------
Config.Rarities = {
	Common = Color3.fromRGB(200, 200, 200),
	Rare = Color3.fromRGB(80, 160, 255),
	Epic = Color3.fromRGB(190, 90, 255),
	Legendary = Color3.fromRGB(255, 190, 40),
	Mythic = Color3.fromRGB(255, 60, 90),
}

Config.RocketSkinOrder = { "Classic", "Toxic", "Frost", "Inferno", "Galaxy", "Golden", "Void", "Heatvent", "Sawtooth", "Voidspine", "ClockworkRelic", "CrimsonSwarm", "Wyrmfire" }
Config.RocketSkins = {
	Classic = { Name = "Classic", Rarity = "Common", Body = Color3.fromRGB(230, 230, 235), Trail = Color3.fromRGB(255, 150, 40), Blast = Color3.fromRGB(255, 210, 100), Cloud = Color3.fromRGB(150, 130, 115) },
	Toxic = { Name = "Toxic", Rarity = "Rare", Body = Color3.fromRGB(90, 200, 60), Trail = Color3.fromRGB(150, 255, 60), Blast = Color3.fromRGB(170, 255, 80), Cloud = Color3.fromRGB(80, 150, 50), CashPrice = 25000 },
	Frost = { Name = "Frost", Rarity = "Rare", Body = Color3.fromRGB(200, 235, 255), Trail = Color3.fromRGB(120, 200, 255), Blast = Color3.fromRGB(190, 240, 255), Cloud = Color3.fromRGB(160, 200, 230), CashPrice = 25000 },
	Inferno = { Name = "Inferno", Rarity = "Epic", Body = Color3.fromRGB(180, 40, 30), Trail = Color3.fromRGB(255, 80, 20), Blast = Color3.fromRGB(255, 90, 40), Cloud = Color3.fromRGB(120, 40, 30), CashPrice = 150000 },
	Galaxy = { Name = "Galaxy", Rarity = "Epic", Body = Color3.fromRGB(70, 30, 140), Trail = Color3.fromRGB(200, 90, 255), Blast = Color3.fromRGB(220, 120, 255), Cloud = Color3.fromRGB(110, 60, 170), CashPrice = 150000 },
	Golden = { Name = "Golden", Rarity = "Legendary", Body = Color3.fromRGB(240, 190, 50), Trail = Color3.fromRGB(255, 230, 120), Blast = Color3.fromRGB(255, 230, 140), Cloud = Color3.fromRGB(230, 180, 80) },
	Void = { Name = "Void", Rarity = "Legendary", Body = Color3.fromRGB(20, 20, 25), Trail = Color3.fromRGB(150, 60, 255), Blast = Color3.fromRGB(40, 0, 80), Cloud = Color3.fromRGB(25, 10, 40) },
	-- Shaped skins: their own 3D rocket (Models: RocketSkin_<Shape>_<Body|Accent|Dark|Glow>)
	Heatvent = { Name = "Heatvent", Rarity = "Epic", Shape = "Heatvent", Body = Color3.fromRGB(60, 62, 68), Trail = Color3.fromRGB(255, 120, 30), Blast = Color3.fromRGB(255, 140, 40), Cloud = Color3.fromRGB(110, 70, 50), CashPrice = 300000 },
	Sawtooth = { Name = "Sawtooth", Rarity = "Epic", Shape = "Sawtooth", Body = Color3.fromRGB(235, 235, 240), Trail = Color3.fromRGB(220, 40, 40), Blast = Color3.fromRGB(255, 80, 70), Cloud = Color3.fromRGB(90, 90, 95), CashPrice = 450000 },
	Voidspine = { Name = "Voidspine", Rarity = "Legendary", Shape = "Voidspine", Body = Color3.fromRGB(25, 22, 35), Trail = Color3.fromRGB(150, 70, 255), Blast = Color3.fromRGB(170, 90, 255), Cloud = Color3.fromRGB(40, 20, 70) },
	ClockworkRelic = { Name = "Clockwork Relic", Rarity = "Legendary", Shape = "Clockwork", Body = Color3.fromRGB(200, 170, 100), Trail = Color3.fromRGB(255, 70, 40), Blast = Color3.fromRGB(255, 200, 120), Cloud = Color3.fromRGB(150, 120, 80) },
	CrimsonSwarm = { Name = "Crimson Swarm", Rarity = "Mythic", Shape = "Swarm", Body = Color3.fromRGB(30, 28, 30), Trail = Color3.fromRGB(230, 30, 40), Blast = Color3.fromRGB(255, 50, 50), Cloud = Color3.fromRGB(80, 20, 25) },
	Wyrmfire = { Name = "Wyrmfire", Rarity = "Mythic", Shape = "Wyrm", Body = Color3.fromRGB(235, 230, 220), Trail = Color3.fromRGB(190, 120, 60), Blast = Color3.fromRGB(255, 160, 60), Cloud = Color3.fromRGB(140, 110, 80) },
}

---------------------------------------------------------------------------
-- Floor skins: the ground of your whole island. Bought with uranium
-- (from airships, quests, daily rewards and nuking players) or Robux.
-- "Default" uses your country skin's ground.
---------------------------------------------------------------------------
Config.NukeHitUranium = 5 -- uranium for every nuke that lands on another player
Config.FloorOrder = { "Default", "Grass", "Concrete", "Desert", "Asphalt", "Snow", "Brick", "Cobblestone", "WoodDeck", "Salt", "Marble", "Glacier", "MetalPlate", "LavaRock" }
Config.Floors = {
	Default = { Name = "Country Default", Rarity = "Common", Uranium = 0 },
	Grass = { Name = "Grass", Rarity = "Common", Ground = Color3.fromRGB(100, 165, 75), Material = Enum.Material.Grass, Uranium = 300, RobuxTier = 1 },
	Concrete = { Name = "Concrete", Rarity = "Common", Ground = Color3.fromRGB(165, 165, 160), Material = Enum.Material.Concrete, Uranium = 500, RobuxTier = 1 },
	Desert = { Name = "Desert Sand", Rarity = "Common", Ground = Color3.fromRGB(225, 195, 135), Material = Enum.Material.Sand, Uranium = 500, RobuxTier = 1 },
	Asphalt = { Name = "Asphalt", Rarity = "Rare", Ground = Color3.fromRGB(55, 57, 62), Material = Enum.Material.Asphalt, Uranium = 800, RobuxTier = 1 },
	Snow = { Name = "Snow", Rarity = "Rare", Ground = Color3.fromRGB(240, 246, 255), Material = Enum.Material.Snow, Uranium = 800, RobuxTier = 1 },
	Brick = { Name = "Brick Plaza", Rarity = "Rare", Ground = Color3.fromRGB(160, 80, 60), Material = Enum.Material.Brick, Uranium = 1200, RobuxTier = 2 },
	Cobblestone = { Name = "Cobblestone", Rarity = "Rare", Ground = Color3.fromRGB(130, 125, 118), Material = Enum.Material.Cobblestone, Uranium = 1200, RobuxTier = 2 },
	WoodDeck = { Name = "Wood Deck", Rarity = "Rare", Ground = Color3.fromRGB(150, 105, 65), Material = Enum.Material.WoodPlanks, Uranium = 1500, RobuxTier = 2 },
	Salt = { Name = "Salt Flats", Rarity = "Epic", Ground = Color3.fromRGB(235, 230, 225), Material = Enum.Material.Salt, Uranium = 2000, RobuxTier = 2 },
	Marble = { Name = "Marble", Rarity = "Epic", Ground = Color3.fromRGB(225, 222, 215), Material = Enum.Material.Marble, Uranium = 2500, RobuxTier = 2 },
	Glacier = { Name = "Glacier", Rarity = "Epic", Ground = Color3.fromRGB(150, 205, 240), Material = Enum.Material.Glacier, Uranium = 3500, RobuxTier = 3 },
	MetalPlate = { Name = "Metal Plate", Rarity = "Legendary", Ground = Color3.fromRGB(110, 115, 125), Material = Enum.Material.DiamondPlate, Uranium = 5000, RobuxTier = 3 },
	LavaRock = { Name = "Lava Rock", Rarity = "Legendary", Ground = Color3.fromRGB(70, 45, 40), Material = Enum.Material.CrackedLava, Uranium = 8000, RobuxTier = 3 },
}

---------------------------------------------------------------------------
-- Decorations: place them anywhere on your base and islands (DECOR in the shop).
-- Models: Decor_<Id>_<Body|Trim|Dark|Glow|Leaf>. Paid with uranium.
---------------------------------------------------------------------------
Config.MaxDecorations = 60
Config.DecorOrder = { "Bush", "PineTree", "PalmTree", "FlowerBed", "Bench", "StreetLamp", "Flag", "Fountain", "Statue", "NeonSign", "Dish", "Crystal" }
Config.Decorations = {
	Bush = { Name = "Bush", Uranium = 20, Radius = 2 },
	PineTree = { Name = "Pine Tree", Uranium = 40, Radius = 3 },
	PalmTree = { Name = "Palm Tree", Uranium = 60, Radius = 3 },
	FlowerBed = { Name = "Flower Bed", Uranium = 50, Radius = 3 },
	Bench = { Name = "Bench", Uranium = 40, Radius = 3 },
	StreetLamp = { Name = "Street Lamp", Uranium = 70, Radius = 1.5 },
	Flag = { Name = "Flag", Uranium = 80, Radius = 2 },
	Fountain = { Name = "Fountain", Uranium = 300, Radius = 6 },
	Statue = { Name = "Soldier Statue", Uranium = 500, Radius = 4 },
	NeonSign = { Name = "Neon Sign", Uranium = 400, Radius = 4 },
	Dish = { Name = "Satellite Dish", Uranium = 600, Radius = 5 },
	Crystal = { Name = "Energy Crystal", Uranium = 1200, Radius = 3 },
}

---------------------------------------------------------------------------
-- Armour: Minecraft-style tiered sets (helmet, chestplate, sleeves, leggings, boots).
-- The extra health shows as a blue shield bar, Fortnite-style. Upgrade to Lv 20.
-- Models: Armor_<Id>_<Helmet|Chest|ArmL|ArmR|LegL|LegR|BootL|BootR><Main|Trim|Visor>
---------------------------------------------------------------------------
Config.ArmorMaxLevel = 20
Config.ArmorOrder = { "Recruit", "Leather", "Chainmail", "Iron", "Gold", "Diamond", "Obsidian", "Vibranium", "Mjolnir", "EnergyShield" }
Config.Armors = {
	Recruit = { Name = "No Armour", Health = 0, Cash = 0, Main = Color3.fromRGB(90, 100, 70), Trim = Color3.fromRGB(60, 65, 50), Visor = Color3.fromRGB(255, 180, 60) },
	Leather = { Name = "Leather Armour", Health = 25, Cash = 20e3, Main = Color3.fromRGB(150, 95, 55), Trim = Color3.fromRGB(95, 58, 32), Visor = Color3.fromRGB(205, 160, 110), Material = Enum.Material.Fabric },
	Chainmail = { Name = "Chainmail Armour", Health = 50, Cash = 2e6, Main = Color3.fromRGB(120, 124, 132), Trim = Color3.fromRGB(70, 72, 78), Visor = Color3.fromRGB(180, 185, 195), Material = Enum.Material.DiamondPlate },
	Iron = { Name = "Iron Armour", Health = 90, Cash = 200e6, Main = Color3.fromRGB(205, 205, 210), Trim = Color3.fromRGB(150, 150, 158), Visor = Color3.fromRGB(240, 240, 245), Material = Enum.Material.Metal },
	Gold = { Name = "Gold Armour", Health = 140, Cash = 20e9, Main = Color3.fromRGB(240, 200, 60), Trim = Color3.fromRGB(200, 150, 30), Visor = Color3.fromRGB(255, 240, 150), Material = Enum.Material.Metal },
	Diamond = { Name = "Diamond Armour", Health = 220, Cash = 2e12, Main = Color3.fromRGB(80, 225, 215), Trim = Color3.fromRGB(40, 160, 160), Visor = Color3.fromRGB(190, 255, 250), Material = Enum.Material.Glass },
	Obsidian = { Name = "Obsidian Armour", Health = 350, Cash = 50e12, Main = Color3.fromRGB(45, 38, 58), Trim = Color3.fromRGB(28, 24, 34), Visor = Color3.fromRGB(150, 110, 255), Material = Enum.Material.Basalt },
	Vibranium = { Name = "Vibranium Suit", Health = 520, Cash = 5e15, Main = Color3.fromRGB(30, 30, 38), Trim = Color3.fromRGB(170, 175, 190), Visor = Color3.fromRGB(170, 90, 255), Material = Enum.Material.Metal },
	Mjolnir = { Name = "Mjolnir Power Armour", Health = 750, Cash = 500e15, Main = Color3.fromRGB(70, 95, 60), Trim = Color3.fromRGB(50, 52, 50), Visor = Color3.fromRGB(255, 185, 40), Material = Enum.Material.Metal },
	EnergyShield = { Name = "Energy Shield", Health = 1100, Cash = 25e18, Main = Color3.fromRGB(210, 235, 255), Trim = Color3.fromRGB(80, 200, 255), Visor = Color3.fromRGB(120, 230, 255), Material = Enum.Material.Glass, TrimMaterial = Enum.Material.ForceField, Glow = Color3.fromRGB(90, 210, 255) },
}
-- shield (the blue bar) = armour health
function Config.ArmorShield(id, level)
	local armor = Config.Armors[id] or Config.Armors.Recruit
	return math.floor(armor.Health * (1 + 0.1 * (level or 0)))
end
function Config.ArmorHealth(id, level)
	return 100 + Config.ArmorShield(id, level)
end
-- Fortnite-style rarity colours for each tier
Config.ArmorRarity = {
	Recruit = { "None", Color3.fromRGB(150, 150, 150) },
	Leather = { "Common", Color3.fromRGB(176, 176, 176) },
	Chainmail = { "Uncommon", Color3.fromRGB(96, 170, 58) },
	Iron = { "Rare", Color3.fromRGB(73, 172, 242) },
	Gold = { "Epic", Color3.fromRGB(177, 91, 230) },
	Diamond = { "Legendary", Color3.fromRGB(240, 165, 50) },
	Obsidian = { "Mythic", Color3.fromRGB(255, 70, 90) },
	Vibranium = { "Exotic", Color3.fromRGB(255, 215, 60) },
	Mjolnir = { "Exotic", Color3.fromRGB(255, 215, 60) },
	EnergyShield = { "Transcendent", Color3.fromRGB(90, 230, 255) },
}
function Config.ArmorUpgradeCost(id, level, data)
	local base = math.max(Config.Armors[id].Cash, 20e3)
	return math.floor(base * 0.4 * (1.7 ^ level) * Config.FactionModifier(data, "MilitaryManufacturingCost"))
end

-- Cash price to unlock an armour set (faction: military manufacturing)
function Config.ArmorPrice(id, data)
	return math.floor(Config.Armors[id].Cash * Config.FactionModifier(data, "MilitaryManufacturingCost"))
end

-- Raids: when you land, the boat fights their anti-troop turrets and soldiers.
-- Stronger boat = it wrecks their turrets and you land at full health.
-- Stronger defences = turrets survive and you land hurt.
Config.RaidSpawnProtection = 4 -- seconds the turrets can't hit you after landing
function Config.BoatPower(data)
	return 10 + 2 * data.Upgrades.Boat
end
function Config.TroopDefensePower(data)
	return 20 * data.Upgrades.TroopTurrets + 3 * data.Upgrades.Soldiers
end

-- Faction biological-production bonus: the defender's soldiers and anti-troop turrets
-- hit harder, and their wrecked buildings take less time to repair (data = the owner)
function Config.DefenderDamageMultiplier(data)
	return Config.FactionModifier(data, "BiologicalProduction")
end
function Config.RepairTimeFor(data)
	return Config.RepairTime / Config.FactionModifier(data, "BiologicalProduction")
end

---------------------------------------------------------------------------
-- Player country names. Named once for free; a paid rename is planned but not live.
-- The server (CountryNameService) re-checks everything and filters with TextService;
-- Config.CleanCountryName is shared so the naming window can show problems as you type.
---------------------------------------------------------------------------
Config.CountryNameMin = 3
Config.CountryNameMax = 20
Config.CountryRenameEnabled = false -- future paid rename: keep false until it's built

-- Tidies a typed name (trims, single spaces) and says what's wrong with it, if anything.
-- Returns name, problem (problem = nil means the format is fine).
function Config.CleanCountryName(text)
	if type(text) ~= "string" then
		return "", "Type a name for your country."
	end
	if #text > 200 then
		return "", "That name is too long."
	end
	local name = text:gsub("%s+", " ")
	name = name:gsub("^ ", "")
	name = name:gsub(" $", "")
	if #name < Config.CountryNameMin then
		return name, string.format("Use at least %d characters.", Config.CountryNameMin)
	end
	if #name > Config.CountryNameMax then
		return name, string.format("Use %d characters or fewer.", Config.CountryNameMax)
	end
	-- letters and numbers, with single spaces, apostrophes or hyphens between them
	if not name:match("^[%w][%w '%-]*[%w]$") or name:find("[ '%-][ '%-]") then
		return name, "Use letters and numbers, with single spaces, ' or - between words."
	end
	if not name:find("%a") then
		return name, "Include at least one letter."
	end
	return name, nil
end

Config.CountrySkinOrder = { "Grassland", "Desert", "Arctic", "Volcano", "NeonCity" }
Config.CountrySkins = {
	Grassland = { Name = "Grassland", Rarity = "Common", Ground = Color3.fromRGB(110, 160, 80), Material = Enum.Material.Grass, Buildings = { Color3.fromRGB(220, 220, 210), Color3.fromRGB(190, 200, 215), Color3.fromRGB(230, 205, 160), Color3.fromRGB(170, 175, 185) }, BuildingMaterial = Enum.Material.SmoothPlastic },
	Desert = { Name = "Desert", Rarity = "Rare", Ground = Color3.fromRGB(220, 190, 130), Material = Enum.Material.Sand, Buildings = { Color3.fromRGB(200, 160, 110), Color3.fromRGB(230, 200, 150), Color3.fromRGB(180, 130, 90) }, BuildingMaterial = Enum.Material.Sandstone, CashPrice = 40000 },
	Arctic = { Name = "Arctic", Rarity = "Rare", Ground = Color3.fromRGB(235, 245, 255), Material = Enum.Material.Snow, Buildings = { Color3.fromRGB(170, 200, 230), Color3.fromRGB(210, 230, 250), Color3.fromRGB(130, 160, 200) }, BuildingMaterial = Enum.Material.Ice, CashPrice = 40000 },
	Volcano = { Name = "Volcano", Rarity = "Epic", Ground = Color3.fromRGB(50, 40, 40), Material = Enum.Material.Basalt, Buildings = { Color3.fromRGB(90, 40, 30), Color3.fromRGB(60, 50, 50), Color3.fromRGB(255, 100, 30) }, BuildingMaterial = Enum.Material.Slate, CashPrice = 200000 },
	NeonCity = { Name = "Neon City", Rarity = "Legendary", Ground = Color3.fromRGB(20, 20, 35), Material = Enum.Material.SmoothPlastic, Buildings = { Color3.fromRGB(255, 60, 200), Color3.fromRGB(60, 220, 255), Color3.fromRGB(150, 80, 255) }, BuildingMaterial = Enum.Material.Neon },
}

-- Wheel prizes. Weight = how likely. Duplicate skins turn into gems.
Config.WheelPrizes = {
	{ Kind = "Cash", Payouts = 20, Weight = 28, Rarity = "Common" },
	{ Kind = "Cash", Payouts = 15, Weight = 16, Rarity = "Common" },
	{ Kind = "Cash", Payouts = 10, Weight = 18, Rarity = "Common" },
	{ Kind = "Cash", Payouts = 80, Weight = 8, Rarity = "Rare" },
	{ Kind = "Cash", Payouts = 40, Weight = 5, Rarity = "Rare" },
	{ Kind = "RocketSkin", Id = "Toxic", Weight = 5 },
	{ Kind = "RocketSkin", Id = "Frost", Weight = 5 },
	{ Kind = "CountrySkin", Id = "Desert", Weight = 4 },
	{ Kind = "CountrySkin", Id = "Arctic", Weight = 4 },
	{ Kind = "RocketSkin", Id = "Inferno", Weight = 2.5 },
	{ Kind = "RocketSkin", Id = "Galaxy", Weight = 2.5 },
	{ Kind = "CountrySkin", Id = "Volcano", Weight = 2 },
	{ Kind = "Special", Id = "Airstrike", Weight = 2, Rarity = "Epic" },
	{ Kind = "RocketSkin", Id = "Golden", Weight = 0.8 },
	{ Kind = "RocketSkin", Id = "Void", Weight = 0.6 },
	{ Kind = "RocketSkin", Id = "Heatvent", Weight = 1.5 },
	{ Kind = "RocketSkin", Id = "Sawtooth", Weight = 1.2 },
	{ Kind = "RocketSkin", Id = "Voidspine", Weight = 0.5 },
	{ Kind = "RocketSkin", Id = "ClockworkRelic", Weight = 0.5 },
	{ Kind = "RocketSkin", Id = "CrimsonSwarm", Weight = 0.2 },
	{ Kind = "RocketSkin", Id = "Wyrmfire", Weight = 0.2 },
	{ Kind = "JetSkin", Id = "Modular", Weight = 0.5 },
	{ Kind = "JetSkin", Id = "Aurum", Weight = 0.15 },
	{ Kind = "CountrySkin", Id = "NeonCity", Weight = 0.6 },
	{ Kind = "Special", Id = "Barrage", Weight = 0.6, Rarity = "Legendary" },
	{ Kind = "Special", Id = "Hannibal", Weight = 0.15, Rarity = "Legendary" },
}
Config.DuplicatePayouts = { Common = 5, Rare = 20, Epic = 50, Legendary = 120, Mythic = 300 } -- duplicate skin = this many nuke payouts in cash

Config.Codes = {
	NUKE = { Cash = 500 },
	BOOM = { Specials = { Airstrike = 1 } },
	HANNIBAL = { Specials = { Hannibal = 1 } },
	SPIN = { Spins = 2 },
	CASH = { Cash = 2000 },
}

---------------------------------------------------------------------------
-- Save data
---------------------------------------------------------------------------
function Config.DefaultData()
	local upgrades = {}
	for _, id in ipairs(Config.UpgradeOrder) do
		upgrades[id] = 0
	end
	local skills = {}
	for _, id in ipairs(Config.SkillOrder) do
		skills[id] = 0
	end
	local specials = {}
	for _, id in ipairs(Config.SpecialOrder) do
		specials[id] = 0
	end
	return {
		Cash = Config.StartCash,
		Uranium = Config.StartUranium,
		BankStored = 0,
		Upgrades = upgrades,
		Skills = skills,
		Specials = specials,
		SkillWipe = Config.SkillWipeVersion, -- saves below this get their skills reset once on load
		Codes = {},
		Clan = "",
		Spins = 0,
		LastFreeSpin = 0,
		Weapons = { TerranBreach = 0 }, -- owned weapons and their upgrade level
		Loadout = { "TerranBreach", "", "", "" }, -- Primary, Special, Heavy, Melee
		RocketSkins = { Classic = true },
		CountrySkins = { Grassland = true },
		EquippedRocket = "Classic",
		EquippedCountry = "Grassland",
		Rebirths = 0,
		Rank = 1,
		XP = 0,
		TotalNukes = 0,
		LastOnline = 0,
		Daily = { Streak = 0, LastClaim = 0 },
		Quests = { Day = 0, List = {} },
		Tutorial = 1, -- current tutorial step (99 = finished)
		WarWins = 0,
		ShipsDowned = 0,
		TurretTypes = {}, -- the faction starter turret is granted by Config.EnsureFactionTurret
		JetSkins = { Classic = true },
		EquippedJet = "Classic",
		Floors = { Default = true },
		ExtraSilos = 0, -- launch silos bought with Robux
		Decor = {}, -- { { Id, X, Z, R } } placed decorations (offset from your island centre)
		Armors = { Recruit = 0 }, -- owned armour and its level
		EquippedArmor = "Recruit",
		Layout = {}, -- [building] = { X, Z } offset after moving it
		EquippedFloor = "Default",
		EquippedTurret = "",
		Buildings = {}, -- [building id] = { HP, Wrecked } so damage carries over
		FactionId = "", -- "" = not picked yet (see ReplicatedStorage.Factions)
		FactionJoinedAt = 0, -- os.time() of the pick (for a future switching cooldown)
		FactionSwitches = 0, -- times switched (for a future rising switch cost)
		CountryName = "", -- the player's own name for their country ("" = not named yet).
		-- Not the tier name: Config.Countries / Upgrades.CountrySize stay the progression.
		CountryNamedAt = 0, -- os.time() it was named (for a future rename cooldown)
		CountryRenames = 0, -- paid renames used (future feature)
		Session = nil, -- { Job, Time } server lock so two servers never overwrite each other
	}
end

---------------------------------------------------------------------------
-- Formulas
---------------------------------------------------------------------------
-- data (optional): the buyer, for the faction building-cost modifier
function Config.UpgradeCost(id, level, data)
	local u = Config.Upgrades[id]
	return math.floor(u.BaseCost * (u.Growth ^ level) * Config.FactionModifier(data, "BuildingCost"))
end

function Config.GemCost(id, level)
	return math.max(2, math.ceil(Config.UpgradeCost(id, level) ^ 0.38 / 2))
end

function Config.RebirthCost(rebirths)
	return math.floor(Config.RebirthBaseCost * (Config.RebirthGrowth ^ rebirths))
end

function Config.Country(data)
	return Config.Countries[data.Upgrades.CountrySize + 1]
end

function Config.DrillCount(data)
	return 1 + data.Upgrades.Drills
end

Config.SkillCashScale = 100

-- uranium-era price, used for gem prices
local function skillBaseCost(id, level)
	local s = Config.Skills[id]
	return s.BaseCost * (s.Growth ^ level)
end

-- data (optional): the buyer. "Advanced research" = any skill that needs another
-- skill first (everything past the root of the tree) for the faction modifier.
-- Research is instant here, so the faction research-time stat applies to the cost.
function Config.SkillCost(id, level, data)
	local s = Config.Skills[id]
	local modifier = #s.Requires > 0 and Config.FactionModifier(data, "AdvancedResearchCost") or 1
	modifier *= Config.FactionModifier(data, "ResearchTime")
	return math.floor(s.BaseCost * Config.SkillCashScale * (s.Growth ^ (level * 1.6)) * modifier)
end

function Config.SkillGemCost(id, level)
	return math.max(2, math.ceil(skillBaseCost(id, level) ^ 0.5))
end

function Config.SkillUnlocked(data, id)
	for _, need in ipairs(Config.Skills[id].Requires) do
		if (data.Skills[need[1]] or 0) < need[2] then
			return false
		end
	end
	return true
end

-- Launch silos: earned by levelling up (2 from Rank 1, 5 by Rank 20),
-- plus up to 5 more bought with Robux (10 in total).
Config.MaxExtraSilos = 5
function Config.RankSilos(rank)
	return math.min(5, 1 + math.ceil((rank or 0) / 5))
end
function Config.SiloCount(data)
	return Config.RankSilos(data.Rank) + math.clamp(data.ExtraSilos or 0, 0, Config.MaxExtraSilos)
end

-- nukes per launch: one per silo, +1 every 3 Salvo levels
function Config.NukesPerLaunch(data)
	return Config.SiloCount(data) + math.floor(data.Skills.Salvo / 3)
end

-- Air Wing (upgrade at the Weapons Depot): free airstrikes on a recharge timer
-- data (optional): the owner, for the faction automated-production bonus (recharges faster)
function Config.AirWingCooldown(level, data)
	return math.max(30, 180 * (0.96 ^ math.max(0, level - 1))) / Config.FactionModifier(data, "AutomatedProduction")
end
function Config.AirWingJets(level)
	return 3 + math.floor(level / 3)
end
function Config.AirWingPower(level)
	return 1 + 0.25 * level
end

function Config.BlastRadius(data)
	local r = data.Skills.Radius
	return 30 + 6 * math.min(r, 10) + 2 * math.max(0, r - 10)
end

function Config.BuildingDamageMultiplier(data)
	return 1 + 0.25 * data.Skills.Demolition
end

function Config.FlightTimeMultiplier(data)
	local speed = data.Skills.Speed
	return (0.9 ^ math.min(speed, 10)) * (0.97 ^ math.max(0, speed - 10))
end

function Config.StealthReduction(data)
	return 0.06 * data.Skills.Stealth
end

function Config.UraniumPerSecond(data)
	return 0 -- uranium mines were removed: cash from the Reactor runs the economy
end

-- Max level of an upgrade; big upgrades go further with every rebirth
function Config.UpgradeMax(id, data)
	local u = Config.Upgrades[id]
	if u.Rebirth and data then
		return u.Max + Config.RebirthExtraLevels * (data.Rebirths or 0)
	end
	return u.Max
end

function Config.RebirthMultiplier(data)
	return 1 + Config.RebirthBonus * data.Rebirths
end

-- Extra islands you bought next to your country
Config.ExpansionRadius = 60
Config.ExpansionDistance = 250 -- from your island's centre
Config.ExpansionBonus = 0.1 -- +10% cash each

function Config.Multiplier(data)
	return (1 + 0.5 * data.Skills.Yield) * Config.RebirthMultiplier(data) * (1 + Config.ExpansionBonus * (data.Upgrades.Expansion or 0)) * (1 + 0.03 * (data.Upgrades.NukePad or 0))
end

-- Reactor cash per second before multipliers
function Config.ReactorBase(level)
	if level <= 0 then
		return 0
	end
	-- Up to level 40 income grows a bit faster than the upgrade cost (x1.75), so it pays
	-- off more and more. After that it still grows every level but slower than the cost,
	-- so Qa (quadrillions) and Qi (quintillions) take a long time to reach.
	return 2.2 * (1.76 ^ math.min(level, 40)) * (1.5 ^ math.max(0, level - 40))
end

-- One nuke = your country's value plus ~30 seconds of Reactor output, times your multipliers.
-- Everything else (airships, quests, daily rewards, war prizes) is paid in "payouts",
-- so it all scales with your Reactor too.
function Config.Payout(data)
	local base = Config.Country(data).Value * Config.PayoutScale + Config.ReactorBase(data.Upgrades.Reactor) * 30
	return math.floor(base * Config.Multiplier(data))
end

function Config.NukeCost(data)
	return 0
end

function Config.Cooldown(data)
	local cooldown = Config.BaseCooldown * (0.94 ^ data.Skills.Reload)
	if data.Skills.AutoLaunch >= 1 then
		cooldown /= Config.FactionModifier(data, "AutomatedProduction") -- faction: the Auto-Launcher reloads faster
	end
	return cooldown
end

function Config.ReactorPerSecond(data)
	return Config.ReactorBase(data.Upgrades.Reactor) * Config.RebirthMultiplier(data) * Config.FactionModifier(data, "EnergyProduction")
end

function Config.BankCapacity(data)
	return math.max(500, Config.ReactorPerSecond(data) * (120 + 60 * data.Upgrades.Bank))
end

---------------------------------------------------------------------------
-- Rank: earn XP by nuking, raiding and shooting airships. Higher ranks
-- unlock more nuke stations and anti-air turrets.
---------------------------------------------------------------------------
Config.XP = { NukePlayer = 25, NukePractice = 10, SpecialHit = 10, Plunder = 60, Airship = 120, Upgrade = 5 }
Config.RankUpPayouts = 3 -- cash reward per rank reached = this many nuke payouts x rank

function Config.XPToNext(rank)
	return math.floor(100 * rank ^ 1.6)
end

function Config.MaxNukeStations(rank)
	return Config.RankSilos(rank) -- rank 1: 2, 6: 3, 11: 4, 16: 5
end

function Config.MaxAATurrets(rank)
	return math.min(8, 1 + math.floor(rank / 3)) -- rank 3: 2, 6: 3 ... 21: 8
end

function Config.InterceptChance(data)
	if data.Upgrades.AATurrets <= 0 then
		return 0
	end
	local turret = Config.TurretTypes[data.EquippedTurret] or Config.TurretTypes.Bulwark
	return math.min(0.09 * data.Upgrades.AATurrets + 0.004 * (data.Upgrades.TurretPower or 0) + turret.Intercept, 0.9)
end

-- Nuke level vs anti-air level: a stronger nuke is harder to shoot down,
-- stronger anti-air hits more often. Each 25 levels of difference doubles or
-- halves the chance (between x0.25 and x2.5), capped at 90%.
function Config.NukeLevel(data)
	return (data.Upgrades.NukePad or 0) + 2 * (data.Skills.Stealth or 0)
end
function Config.AntiAirLevel(data)
	return (data.Upgrades.TurretPower or 0) + 10 * (data.Upgrades.AATurrets or 0)
end
function Config.InterceptChanceVs(attackerData, victimData)
	local base = Config.InterceptChance(victimData)
	if base <= 0 then
		return 0
	end
	local factor = math.clamp(2 ^ ((Config.AntiAirLevel(victimData) - Config.NukeLevel(attackerData)) / 25), 0.25, 2.5)
	return math.min(base * factor, 0.9)
end

-- Which model design to show: a new one every `perTier` levels, up to `maxTier`
function Config.ModelTier(level, perTier, maxTier)
	return math.clamp(math.floor(level / perTier) + 1, 1, maxTier)
end

function Config.RaidDurationFor(data)
	return Config.RaidDuration + Config.RaidTimePerBoatLevel * data.Upgrades.Boat
end

function Config.BoatSpeedFor(data)
	return Config.BoatSpeed * (1 + Config.BoatSpeedPerLevel * data.Upgrades.Boat)
end

local SUFFIXES = { "", "K", "M", "B", "T", "Qa", "Qi", "Sx", "Sp", "Oc" }

function Config.Format(n)
	n = math.floor(n or 0)
	if n < 1000 then
		return tostring(n)
	end
	local i = 1
	local value = n
	while value >= 1000 and i < #SUFFIXES do
		value = value / 1000
		i += 1
	end
	if value >= 100 then
		return string.format("%d%s", math.floor(value), SUFFIXES[i])
	end
	return string.format("%.1f%s", math.floor(value * 10) / 10, SUFFIXES[i])
end

---------------------------------------------------------------------------
-- Daily login rewards (7-day streak). "Payouts" = that many nuke payouts in cash
---------------------------------------------------------------------------
Config.DailyCooldown = 20 * 3600 -- can claim again after 20h
Config.DailyStreakBreak = 48 * 3600 -- streak resets if you miss more than 48h
Config.DailyRewards = {
	{ Payouts = 10, Text = "Cash" },
	{ Uranium = 250, Text = "Uranium" },
	{ Payouts = 25, Text = "Cash" },
	{ Spins = 1, Text = "1 Spin" },
	{ Payouts = 50, Uranium = 500, Text = "Cash + Uranium" },
	{ Uranium = 1500, Text = "Big Uranium" },
	{ Payouts = 150, Spins = 2, Text = "JACKPOT" },
}

---------------------------------------------------------------------------
-- Daily quests: 3 picked each day (UTC), reset at midnight UTC
---------------------------------------------------------------------------
Config.QuestsPerDay = 3
Config.Quests = {
	Nukes = { Text = "Land %d nukes", Goals = { 15, 30, 60 } },
	PlayerHits = { Text = "Nuke other players %d times", Goals = { 5, 12, 25 } },
	Ships = { Text = "Help shoot down %d airships", Goals = { 1, 2, 3 } },
	Collect = { Text = "Collect from your Reactor %d times", Goals = { 3, 6, 10 } },
	Upgrades = { Text = "Buy %d upgrades", Goals = { 3, 6, 12 } },
	Skills = { Text = "Buy %d nuke skills", Goals = { 1, 2, 3 } },
	Plunder = { Text = "Plunder %d vaults on raids", Goals = { 1, 3, 6 } },
}
Config.QuestOrder = { "Nukes", "PlayerHits", "Ships", "Collect", "Upgrades", "Skills", "Plunder" }
Config.QuestRewardPayouts = { 8, 20, 45 } -- by difficulty
Config.QuestRewardUranium = { 100, 250, 600 }

---------------------------------------------------------------------------
-- Tutorial for new players
---------------------------------------------------------------------------
Config.Tutorial = {
	{ Quest = "Nukes", Text = "Press LAUNCH and pick the Practice Island to fire your first nuke!" },
	{ Quest = "ReactorUpgrade", Text = "Follow the arrow to the Reactor station and press E to upgrade it. It makes cash!" },
	{ Quest = "Collect", Text = "Your Reactor is filling up. Go to the yellow COLLECT pad and hold E!" },
	{ Quest = "Skills", Text = "Open SKILLS and spend cash on your first nuke skill." },
	{ Quest = "PlayerHits", Text = "Last step: LAUNCH at another player's country to earn more!" },
}
Config.TutorialRewardPayouts = 3

---------------------------------------------------------------------------
-- War mode: challenge a player; both sides score for a few minutes
---------------------------------------------------------------------------
Config.War = {
	Duration = 300, -- seconds
	InviteTimeout = 30,
	Cooldown = 120, -- between declarations
	MinRank = 2,
	PayoutMultiplier = 2, -- nukes on your war enemy pay double
	Score = { NukeHit = 1, Wreck = 3, Plunder = 2, ShootDown = 1 },
	PrizePayouts = 60, -- winner's prize in nuke payouts
	PrizeUranium = 800,
	LoserPayouts = 10, -- consolation for taking part
}

---------------------------------------------------------------------------
-- Leaderboards (global, OrderedDataStore)
---------------------------------------------------------------------------
Config.LeaderboardKey = "NukeACountry_LB_v1"
Config.LeaderboardRefresh = 120 -- seconds
Config.LeaderboardSize = 10

---------------------------------------------------------------------------
-- Anti-air turret types (bought with cash in Shop > TURRETS, one equipped
-- for all your turrets). Models: <Id>_T<tier>_<Base|BaseTrim|Head|HeadTrim|Gun|Glow>
-- Tier = Turret Power level / 10 (5 designs per type).
---------------------------------------------------------------------------
Config.TurretTierLevels = 10
Config.TurretMaxTier = 10
-- The 7 original tiered turret types were REMOVED by the owner (2026-12-15): kept defined below so old
-- saves load, but marked Removed (never sold, equipped or built). The shop lists only the faction turrets.
Config.OldTurretTypes = { "Bulwark", "Ripper", "Hailstorm", "Warden", "Plasma", "Flak", "Railgun" }
Config.TurretTypeOrder = {} -- filled with Config.FactionTurretOrder below
Config.TurretTypes = {
	Bulwark = { Name = "Bulwark Twin Cannon", Desc = "Armoured dome with twin cannons. Reliable starter.", Price = 0, Intercept = 0, Armor = Color3.fromRGB(85, 102, 62), Glow = Color3.fromRGB(255, 170, 60), Tracer = Color3.fromRGB(255, 235, 120) },
	Ripper = { Name = "Ripper Tripod Gun", Desc = "Fast-firing heavy gun on a tripod.", Price = 25000, Intercept = 0.03, Armor = Color3.fromRGB(70, 88, 56), Glow = Color3.fromRGB(255, 120, 40), Tracer = Color3.fromRGB(255, 200, 80) },
	Hailstorm = { Name = "Hailstorm Missile Pod", Desc = "Fires a swarm of seeker missiles.", Price = 60000, Intercept = 0.06, Armor = Color3.fromRGB(110, 115, 100), Glow = Color3.fromRGB(255, 60, 50), Tracer = Color3.fromRGB(255, 120, 90) },
	Warden = { Name = "Warden Walker Gatling", Desc = "Four-legged gatling with burning vents.", Price = 150000, Intercept = 0.08, Armor = Color3.fromRGB(78, 96, 58), Glow = Color3.fromRGB(255, 120, 20), Tracer = Color3.fromRGB(255, 150, 40) },
	Plasma = { Name = "Plasma Lance", Desc = "Alien tech. Melts warheads mid-air.", Price = 400000, Intercept = 0.1, Armor = Color3.fromRGB(95, 55, 120), Glow = Color3.fromRGB(230, 90, 255), Tracer = Color3.fromRGB(220, 110, 255) },
	Flak = { Name = "Skyshredder Flak", Desc = "Huge multi-barrel flak battery.", Price = 1000000, Intercept = 0.12, Armor = Color3.fromRGB(120, 124, 128), Glow = Color3.fromRGB(255, 200, 60), Tracer = Color3.fromRGB(255, 230, 140) },
	Railgun = { Name = "Railgun", Desc = "Magnetic rail. One shot, one kill.", Price = 3000000, Intercept = 0.15, Armor = Color3.fromRGB(60, 64, 72), Glow = Color3.fromRGB(80, 220, 255), Tracer = Color3.fromRGB(120, 235, 255) },
}

for _, id in ipairs(Config.OldTurretTypes) do
	Config.TurretTypes[id].Removed = true
	Config.TurretTypes[id].Intercept = 0
end

-- TEST (2026-12-15): the owner's Meshy faction turrets (blender/faction_turrets). One textured mesh each,
-- Models > Turret_<Id>_Body, turning left/right only (no tiers). Each is EXCLUSIVE to its faction
-- (owner, 2026-12-15). Free with no shoot-down bonus until real prices / stats are decided.
Config.FactionTurretOrder = {
	"HumanMACBattery", "HumanHeavyCannon", "HumanCoilgun", "HumanAutocannon", "HumanSAMPod", "HumanPedestal",
	"KetharShrapnelMAC",
	"VeydranAntiAir", "VeydranCrystalBeam", "VeydranHeavyCannon", "VeydranLightPlasma", "VeydranPlasmaMortar",
}
do
	local looks = {
		Terran = { Glow = Color3.fromRGB(90, 220, 255), Tracer = Color3.fromRGB(150, 235, 255) },
		Kethar = { Glow = Color3.fromRGB(255, 80, 60), Tracer = Color3.fromRGB(255, 140, 90) },
		Veydran = { Glow = Color3.fromRGB(200, 110, 255), Tracer = Color3.fromRGB(215, 150, 255) },
	}
	local turrets = {
		HumanMACBattery = { "Fortress Duo MAC Battery", "Terran" },
		HumanHeavyCannon = { "Triple Heavy Cannon", "Terran" },
		HumanCoilgun = { "Triple Linear Coilgun", "Terran" },
		HumanAutocannon = { "Triple Rotary Autocannon", "Terran" },
		HumanSAMPod = { "Triple SAM Missile Pod", "Terran" },
		HumanPedestal = { "Turret Pedestal Mount", "Terran" },
		KetharShrapnelMAC = { "Kethar Shrapnel MAC", "Kethar" },
		VeydranAntiAir = { "Veydran Anti-Air Spire", "Veydran" },
		VeydranCrystalBeam = { "Veydran Crystal Beam", "Veydran" },
		VeydranHeavyCannon = { "Veydran Heavy Cannon", "Veydran" },
		VeydranLightPlasma = { "Veydran Light Plasma", "Veydran" },
		VeydranPlasmaMortar = { "Veydran Plasma Mortar", "Veydran" },
	}
	for _, id in ipairs(Config.FactionTurretOrder) do
		local name, faction = turrets[id][1], turrets[id][2]
		Config.TurretTypes[id] = {
			Name = name,
			Desc = "TEST: " .. faction .. " turret model.",
			Price = 0,
			Intercept = 0,
			Faction = faction,
			Mesh = "Turret_" .. id .. "_Body",
			Size = 14, -- studs, largest dimension
			Armor = Color3.fromRGB(80, 84, 90),
			Glow = looks[faction].Glow,
			Tracer = looks[faction].Tracer,
		}
		table.insert(Config.TurretTypeOrder, id)
	end
end

-- Each faction's free starter turret. Axiom has no turrets yet, so Axiom / no-faction bases show the
-- plain block turret until it does.
Config.FactionDefaultTurret = {
	Terran = "HumanHeavyCannon",
	Kethar = "KetharShrapnelMAC",
	Veydran = "VeydranLightPlasma",
}

-- Can this player (data) buy / equip this turret type? Only their own faction's turrets.
function Config.TurretAllowed(id, data)
	local info = Config.TurretTypes[id]
	if not info or info.Removed then
		return false
	end
	local factionId = type(data) == "table" and data.FactionId or ""
	return info.Faction ~= nil and info.Faction == factionId
end

-- Give the faction's free starter turret and swap off any equipped turret the player can't use
-- (an old removed type, or another faction's). Called after loading and on a faction pick.
function Config.EnsureFactionTurret(data)
	if type(data) ~= "table" or type(data.TurretTypes) ~= "table" then
		return
	end
	local default = Config.FactionDefaultTurret[data.FactionId]
	if default then
		data.TurretTypes[default] = true
	end
	if not (data.TurretTypes[data.EquippedTurret] and Config.TurretAllowed(data.EquippedTurret, data)) then
		data.EquippedTurret = default or ""
	end
end
-- Accent ("Trim") colour for each tier, so upgrades read at a glance
Config.TierTrim = {
	Color3.fromRGB(70, 80, 60), -- 1 olive
	Color3.fromRGB(150, 130, 90), -- 2 khaki
	Color3.fromRGB(190, 160, 100), -- 3 desert
	Color3.fromRGB(110, 115, 120), -- 4 gunmetal
	Color3.fromRGB(120, 150, 190), -- 5 steel blue
	Color3.fromRGB(170, 40, 40), -- 6 crimson
	Color3.fromRGB(30, 30, 34), -- 7 black ops
	Color3.fromRGB(230, 230, 235), -- 8 white
	Color3.fromRGB(240, 190, 50), -- 9 gold
	Color3.fromRGB(150, 80, 255), -- 10 prismatic
}

-- Reactor: 10 designs (new one every 10 levels). Boat: 5 designs (every 10 levels).
Config.ReactorTierLevels = 10
Config.ReactorMaxTier = 10
-- warm yellow-white core like the generator pictures, getting hotter and brighter with tier
Config.ReactorGlow = {
	Color3.fromRGB(255, 225, 140), Color3.fromRGB(255, 228, 145), Color3.fromRGB(255, 230, 150), Color3.fromRGB(255, 232, 160),
	Color3.fromRGB(255, 236, 170), Color3.fromRGB(255, 240, 180), Color3.fromRGB(255, 244, 195), Color3.fromRGB(255, 248, 210),
	Color3.fromRGB(255, 251, 228), Color3.fromRGB(255, 255, 245),
}
-- Airstrike jet skins (Shop > SKINS). Models: Jet_<Id>_<Body|Trim|Dark|Glow>. Classic = the basic block jet.
Config.JetSkinOrder = { "Classic", "Striker", "Dropship", "Specter", "Crystal", "Modular", "Aurum" }
Config.JetSkins = {
	Classic = { Name = "Classic", Rarity = "Common", Body = Color3.fromRGB(100, 110, 100), Trail = Color3.fromRGB(85, 95, 85), Glow = Color3.fromRGB(120, 170, 255) },
	Striker = { Name = "Striker", Rarity = "Rare", Body = Color3.fromRGB(180, 180, 185), Trail = Color3.fromRGB(180, 40, 40), Glow = Color3.fromRGB(255, 150, 80), CashPrice = 50000 },
	Dropship = { Name = "Dropship", Rarity = "Rare", Body = Color3.fromRGB(140, 145, 148), Trail = Color3.fromRGB(100, 105, 110), Glow = Color3.fromRGB(120, 200, 255), CashPrice = 80000 },
	Specter = { Name = "Specter", Rarity = "Epic", Body = Color3.fromRGB(55, 62, 80), Trail = Color3.fromRGB(80, 85, 100), Glow = Color3.fromRGB(235, 240, 255), CashPrice = 250000 },
	Crystal = { Name = "Crystal Fang", Rarity = "Epic", Body = Color3.fromRGB(20, 30, 36), Trail = Color3.fromRGB(30, 50, 60), Glow = Color3.fromRGB(80, 255, 220), CashPrice = 400000 },
	Modular = { Name = "Modular", Rarity = "Legendary", Body = Color3.fromRGB(40, 80, 160), Trail = Color3.fromRGB(80, 90, 130), Glow = Color3.fromRGB(190, 90, 255) },
	Aurum = { Name = "Aurum Needle", Rarity = "Mythic", Body = Color3.fromRGB(235, 235, 242), Trail = Color3.fromRGB(220, 175, 50), Glow = Color3.fromRGB(90, 180, 255) },
}

Config.BoatScale = 3 -- boats are 3x their modelled size
Config.BoatTierLevels = 10
Config.BoatMaxTier = 10

-- Enemy alien ships (event): one design picked at random per ship.
-- Models: Alien_<Id>_<Hull|Trim|Glow|Dark>
Config.AlienShips = { "Cruiser", "Blade", "Twinprong", "Pyramid", "Reaver", "Bloom" }
-- Two factions. Hive ships are organic, purple and gold with plasma glow;
-- the military ships are grey armoured battleships with blue drive light.
Config.AlienFaction = {
	Harbinger = "Hive", Reaver = "Hive", Blade = "Hive", Bloom = "Hive",
	Cruiser = "Navy", Twinprong = "Navy", Pyramid = "Navy",
}
Config.AlienHull = {
	Harbinger = Color3.fromRGB(48, 26, 72), -- the boss
	Reaver = Color3.fromRGB(42, 24, 66),
	Blade = Color3.fromRGB(52, 30, 82),
	Bloom = Color3.fromRGB(38, 22, 60),
	Cruiser = Color3.fromRGB(96, 104, 112),
	Twinprong = Color3.fromRGB(128, 134, 138),
	Pyramid = Color3.fromRGB(44, 47, 52),
}
-- "Trim": gold on Hive ships, gunmetal on Navy ones
Config.AlienTrim = {
	Harbinger = Color3.fromRGB(214, 172, 86),
	Reaver = Color3.fromRGB(222, 180, 92),
	Blade = Color3.fromRGB(206, 166, 84),
	Bloom = Color3.fromRGB(230, 190, 100),
	Cruiser = Color3.fromRGB(150, 156, 162),
	Twinprong = Color3.fromRGB(168, 174, 178),
	Pyramid = Color3.fromRGB(96, 100, 106),
}
Config.AlienDark = {
	Harbinger = Color3.fromRGB(22, 14, 34),
	Reaver = Color3.fromRGB(20, 13, 32),
	Blade = Color3.fromRGB(24, 15, 38),
	Bloom = Color3.fromRGB(18, 12, 30),
	Cruiser = Color3.fromRGB(52, 56, 62),
	Twinprong = Color3.fromRGB(62, 66, 70),
	Pyramid = Color3.fromRGB(24, 26, 30),
}
Config.AlienGlow = {
	Harbinger = Color3.fromRGB(190, 110, 255),
	Reaver = Color3.fromRGB(175, 95, 255),
	Blade = Color3.fromRGB(205, 130, 255),
	Bloom = Color3.fromRGB(160, 90, 255),
	Cruiser = Color3.fromRGB(90, 170, 255),
	Twinprong = Color3.fromRGB(120, 200, 255),
	Pyramid = Color3.fromRGB(70, 150, 255),
}

return Config
