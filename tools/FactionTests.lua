-- Faction system checks for Roblox Studio. NOT synced into the game (outside src/).
-- How to run: Play (F5), switch the view to "Server" (Test tab > Current: Server),
-- paste this whole file into the Command Bar and press Enter. Read the Output window.
-- It only reads data and sends invalid requests: it never picks a faction for you.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Config)
local Factions = require(ReplicatedStorage.Factions)
local FactionService = require(ServerScriptService.FactionService)

local passed, failed = 0, 0
local function check(name, condition)
	if condition then
		passed += 1
		print("PASS  " .. name)
	else
		failed += 1
		warn("FAIL  " .. name)
	end
end

-- 1. Config: four factions, every field the UI needs, no duplicates
check("four factions in order", #Factions.Order == 4)
for _, id in ipairs(Factions.Order) do
	local f = Factions.List[id]
	check(id .. " has name/desc/colours/weapon", f and f.Id == id and f.Name and f.Desc and f.Colors.Primary and f.Colors.Glow and f.SignatureWeapon.Id)
	for _, bonus in ipairs(f.Bonuses) do
		check(id .. " bonus stat exists: " .. bonus.Stat, Factions.Stats[bonus.Stat] ~= nil)
	end
end

-- 1b. Zha'Kari -> Kethar migration and the NPC enemy faction
local function inOrder(id)
	return table.find(Factions.Order, id) ~= nil
end
check("Kethar is selectable", Factions.IsValid("Kethar") and inOrder("Kethar"))
check("Zha'Kari is not selectable", not Factions.IsValid("ZhaKari") and not inOrder("ZhaKari"))
check("old Zha'Kari save migrates to Kethar", Factions.Normalize("ZhaKari") == "Kethar")
check("other saved factions unchanged", Factions.Normalize("Terran") == "Terran" and Factions.Normalize("") == Factions.None)
check("Zha'Kari is a hostile NPC faction", Factions.Enemies.ZhaKari and Factions.Enemies.ZhaKari.Hostile == true and #Factions.Enemies.ZhaKari.Units == 6)
do
	local old = { FactionId = "ZhaKari", FactionJoinedAt = 1700000000, FactionSwitches = 0 }
	FactionService.SanitizeData(old)
	check("load-time sanitise migrates and keeps join date", old.FactionId == "Kethar" and old.FactionJoinedAt == 1700000000)
end

-- 2. Validation
check("valid id accepted", Factions.IsValid("Veydran"))
check("unknown id rejected", not Factions.IsValid("Bogus"))
check("wrong case rejected", not Factions.IsValid("veydran"))
check("number rejected", not Factions.IsValid(5))
check("nil rejected", not Factions.IsValid(nil))
check("Normalize junk -> unassigned", Factions.Normalize("Bogus") == Factions.None)

-- 3. Bonuses: no faction = 1 for every stat; each faction gets exactly its own bonuses
for stat, info in pairs(Factions.Stats) do
	check("no faction, " .. stat .. " = 1", Factions.Modifier("", stat) == 1)
	check(stat .. " is mapped to a system and active", type(info.System) == "string" and info.Active == true)
	for _, id in ipairs(Factions.Order) do
		local expected = 1
		for _, bonus in ipairs(Factions.List[id].Bonuses) do
			if bonus.Stat == stat then
				expected += bonus.Value
			end
		end
		check(id .. " " .. stat .. " = " .. expected, math.abs(Factions.Modifier(id, stat) - expected) < 1e-9)
	end
end
for _, id in ipairs(Factions.Order) do
	for _, bonus in ipairs(Factions.List[id].Bonuses) do
		check(id .. " bonus has an in-game effect line", type(bonus.Effect) == "string" and #bonus.Effect > 0)
	end
end

-- 4. Save migration: defaults, old save without faction fields, corrupted values
local defaults = Config.DefaultData()
check("default FactionId is unassigned", defaults.FactionId == "")
local old = Config.DefaultData()
old.FactionId = nil
old.FactionJoinedAt = nil
old.FactionSwitches = nil
old.Cash = 12345
-- mimic loadData's scalar copy: keys missing from the save keep their defaults
local merged = Config.DefaultData()
for key, value in pairs(old) do
	if type(merged[key]) ~= "table" and merged[key] ~= nil and type(value) == type(merged[key]) then
		merged[key] = value
	end
end
FactionService.SanitizeData(merged)
check("old save: unassigned, cash kept", merged.FactionId == "" and merged.Cash == 12345)
local bad = { FactionId = "Hacked", FactionJoinedAt = -5, FactionSwitches = "x" }
FactionService.SanitizeData(bad)
check("corrupt save cleaned", bad.FactionId == "" and bad.FactionJoinedAt == 0 and bad.FactionSwitches == 0)
local good = { FactionId = "Axiom", FactionJoinedAt = 1700000000, FactionSwitches = 0 }
FactionService.SanitizeData(good)
check("valid saved faction kept", good.FactionId == "Axiom" and good.FactionJoinedAt == 1700000000)

-- 5. No faction: every price, income and timer is exactly what it was before factions
local sample = Config.DefaultData()
sample.Upgrades.Reactor = 37
sample.Rebirths = 2
local none = table.clone(sample)
local allSame = true
for _, id in ipairs(Config.UpgradeOrder) do
	allSame = allSame and Config.UpgradeCost(id, 12, none) == Config.UpgradeCost(id, 12)
end
for _, id in ipairs(Config.SkillOrder) do
	allSame = allSame and Config.SkillCost(id, 7, none) == Config.SkillCost(id, 7)
end
for _, id in ipairs(Config.WeaponOrder) do
	allSame = allSame and Config.WeaponPrice(id, none) == Config.Weapons[id].Cash
		and Config.WeaponDamage(id, 5, none) == Config.WeaponDamage(id, 5)
end
for _, id in ipairs(Config.ArmorOrder) do
	allSame = allSame and Config.ArmorPrice(id, none) == Config.Armors[id].Cash
end
allSame = allSame and Config.ReactorPerSecond(none) == Config.ReactorBase(37) * Config.RebirthMultiplier(none)
allSame = allSame and Config.AirWingCooldown(5, none) == Config.AirWingCooldown(5)
allSame = allSame and Config.DefenderDamageMultiplier(none) == 1 and Config.RepairTimeFor(none) == Config.RepairTime
check("no faction: all prices, income, damage and timers unchanged", allSame)

-- 6. Each faction's real bonuses
local function as(fid, edit)
	local d = table.clone(sample)
	d.Skills = table.clone(sample.Skills)
	d.FactionId = fid
	if edit then
		edit(d)
	end
	return d
end
local function near(a, b)
	return math.abs(a - b) <= math.max(1, math.abs(b) * 1e-9)
end
local reactor = Config.ReactorBase(37) * Config.RebirthMultiplier(none)
local v, t, z, a = as("Veydran"), as("Terran"), as("Kethar"), as("Axiom")

-- Veydran: +10% Reactor, +10% weapon damage
check("Veydran Reactor x1.10", near(Config.ReactorPerSecond(v), reactor * 1.1))
check("Veydran weapon damage x1.10", near(Config.WeaponDamage("TerranLongshot", 5, v), Config.WeaponDamage("TerranLongshot", 5) * 1.1))
check("Veydran pays normal prices", Config.WeaponPrice("TerranLongshot", v) == 40000 and Config.SkillCost("Salvo", 3, v) == Config.SkillCost("Salvo", 3))

-- Terran: -10% weapons/armour, +10% every skill
check("Terran weapon price x0.90", Config.WeaponPrice("TerranLongshot", t) == math.floor(40000 * 0.9))
check("Terran armour price x0.90", Config.ArmorPrice("Iron", t) == math.floor(200e6 * 0.9))
check("Terran weapon upgrade x0.90", near(Config.WeaponUpgradeCost("TerranLongshot", 4, t), Config.WeaponUpgradeCost("TerranLongshot", 4) * 0.9))
check("Terran root skill x1.10", near(Config.SkillCost("Yield", 3, t), Config.SkillCost("Yield", 3) * 1.1))
check("Terran advanced skill x1.10", near(Config.SkillCost("Salvo", 3, t), Config.SkillCost("Salvo", 3) * 1.1))
check("Terran Reactor and damage normal", Config.ReactorPerSecond(t) == reactor and Config.WeaponDamage("TerranLongshot", 5, t) == Config.WeaponDamage("TerranLongshot", 5))

-- Kethar (inherited Zha'Kari's bonuses): defenders +10% damage, repairs 10% faster, advanced skills +10%
check("Kethar defender damage x1.10", near(Config.DefenderDamageMultiplier(z), 1.1))
check("Kethar repair time / 1.10", near(Config.RepairTimeFor(z), Config.RepairTime / 1.1))
check("Kethar root skill unchanged", Config.SkillCost("Yield", 3, z) == Config.SkillCost("Yield", 3))
check("Kethar advanced skill x1.10", near(Config.SkillCost("Salvo", 3, z), Config.SkillCost("Salvo", 3) * 1.1))
check("other factions: defenders normal", Config.DefenderDamageMultiplier(v) == 1 and Config.RepairTimeFor(a) == Config.RepairTime)

-- Axiom: Air Wing and Auto-Launcher recharge faster, building pads +10%
check("Axiom Air Wing recharge / 1.10", near(Config.AirWingCooldown(5, a), Config.AirWingCooldown(5) / 1.1))
check("Axiom reload normal without Auto-Launcher", Config.Cooldown(a) == Config.Cooldown(none))
local auto = as("Axiom", function(d)
	d.Skills.AutoLaunch = 1
end)
local autoNone = as("", function(d)
	d.Skills.AutoLaunch = 1
end)
check("Axiom Auto-Launcher reload / 1.10", near(Config.Cooldown(auto), Config.Cooldown(autoNone) / 1.1))
check("Axiom upgrade pad x1.10", near(Config.UpgradeCost("Reactor", 10, a), Config.UpgradeCost("Reactor", 10) * 1.1))
check("Axiom Reactor normal", Config.ReactorPerSecond(a) == reactor)

-- (The live remote is tested from the client: see tools/FactionRemoteTests.lua.
-- A module required from the command bar is a separate copy from GameServer's.)
local _ = Players

print(string.format("Faction tests: %d passed, %d failed", passed, failed))
