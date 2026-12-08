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

-- 2. Validation
check("valid id accepted", Factions.IsValid("Veydran"))
check("unknown id rejected", not Factions.IsValid("Bogus"))
check("wrong case rejected", not Factions.IsValid("veydran"))
check("number rejected", not Factions.IsValid(5))
check("nil rejected", not Factions.IsValid(nil))
check("Normalize junk -> unassigned", Factions.Normalize("Bogus") == Factions.None)

-- 3. Bonuses: nobody gets anything while stats are inactive; no faction = 1
for stat in pairs(Factions.Stats) do
	check("no faction, " .. stat .. " = 1", Factions.Modifier("", stat) == 1)
	if not Factions.Stats[stat].Active then
		for _, id in ipairs(Factions.Order) do
			check(id .. " inactive " .. stat .. " = 1", Factions.Modifier(id, stat) == 1)
		end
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

-- 5. Economy unchanged while bonuses are inactive: every faction (and none) pays
-- exactly what the old formulas charged, and earns the same Reactor income.
local sample = Config.DefaultData()
sample.Upgrades.Reactor = 37
sample.Rebirths = 2
local function same(a, b)
	return a == b
end
local allSame = true
for _, fid in ipairs({ "", "Veydran", "Terran", "ZhaKari", "Axiom" }) do
	local d = table.clone(sample)
	d.FactionId = fid
	for _, id in ipairs(Config.UpgradeOrder) do
		allSame = allSame and same(Config.UpgradeCost(id, 12, d), Config.UpgradeCost(id, 12))
	end
	for _, id in ipairs(Config.SkillOrder) do
		allSame = allSame and same(Config.SkillCost(id, 7, d), Config.SkillCost(id, 7))
	end
	for _, id in ipairs(Config.WeaponOrder) do
		allSame = allSame and same(Config.WeaponPrice(id, d), Config.Weapons[id].Cash) and same(Config.WeaponUpgradeCost(id, 5, d), Config.WeaponUpgradeCost(id, 5))
	end
	for _, id in ipairs(Config.ArmorOrder) do
		allSame = allSame and same(Config.ArmorPrice(id, d), Config.Armors[id].Cash) and same(Config.ArmorUpgradeCost(id, 5, d), Config.ArmorUpgradeCost(id, 5))
	end
	allSame = allSame and same(Config.ReactorPerSecond(d), Config.ReactorBase(37) * Config.RebirthMultiplier(d))
end
check("inactive bonuses: all prices and Reactor income unchanged", allSame)

-- 6. Bonus maths when a stat is switched on (only in this test's own module copy)
local function withActive(stat, fn)
	Factions.Stats[stat].Active = true
	local ok, err = pcall(fn)
	Factions.Stats[stat].Active = false
	if not ok then
		warn(err)
	end
end
withActive("EnergyProduction", function()
	local v = table.clone(sample)
	v.FactionId = "Veydran"
	local base = Config.ReactorBase(37) * Config.RebirthMultiplier(v)
	check("Veydran Reactor x1.10", math.abs(Config.ReactorPerSecond(v) - base * 1.1) < 1e-6 * base)
	local t = table.clone(sample)
	t.FactionId = "Terran"
	check("Terran Reactor unaffected", Config.ReactorPerSecond(t) == base)
	local none = table.clone(sample)
	check("no faction Reactor unaffected", Config.ReactorPerSecond(none) == base)
end)
withActive("MilitaryManufacturingCost", function()
	local t = { FactionId = "Terran" }
	check("Terran weapon price x0.90", Config.WeaponPrice("Longwatch", t) == math.floor(40000 * 0.9))
	check("Terran armour price x0.90", Config.ArmorPrice("Iron", t) == math.floor(200e6 * 0.9))
end)
withActive("AdvancedResearchCost", function()
	local z = { FactionId = "ZhaKari" }
	check("Zha'Kari root skill (Yield) unchanged", Config.SkillCost("Yield", 3, z) == Config.SkillCost("Yield", 3))
	check("Zha'Kari advanced skill (Salvo) x1.10", Config.SkillCost("Salvo", 3, z) == math.floor(150 * Config.SkillCashScale * (2 ^ (3 * 1.6)) * 1.1))
	check("Veydran pays normal skill price", Config.SkillCost("Salvo", 3, { FactionId = "Veydran" }) == Config.SkillCost("Salvo", 3))
end)
withActive("BuildingCost", function()
	local a = { FactionId = "Axiom" }
	check("Axiom upgrade pad x1.10", Config.UpgradeCost("Reactor", 10, a) == math.floor(130 * 1.75 ^ 10 * 1.1))
end)

-- (The live remote is tested from the client: see tools/FactionRemoteTests.lua.
-- A module required from the command bar is a separate copy from GameServer's.)
local _ = Players

print(string.format("Faction tests: %d passed, %d failed", passed, failed))
