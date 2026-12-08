-- Faction signature weapon checks (pure: reads config, buys nothing). NOT synced.
-- How to run: Play (F5), Test tab > switch to "Server", paste into the Command Bar, Enter.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Config = require(ReplicatedStorage.Config)
local Factions = require(ReplicatedStorage.Factions)
local Models = ReplicatedStorage:FindFirstChild("Models")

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

local signature = {}
for _, fid in ipairs(Factions.Order) do
	local sig = Factions.List[fid].SignatureWeapon
	local weapon = Config.Weapons[sig.Id]
	signature[sig.Id] = fid
	check(fid .. ": signature weapon " .. sig.Id .. " exists", weapon ~= nil)
	if weapon then
		check(sig.Id .. " belongs to " .. fid, weapon.Faction == fid)
		check(sig.Id .. " is in the shop list", table.find(Config.WeaponOrder, sig.Id) ~= nil)
		check(sig.Id .. " has a valid slot", Config.WeaponSlotIndex(sig.Id) ~= nil)
		check(sig.Id .. " has magazine / reload (class " .. weapon.Class .. ")", Config.WeaponAmmo(sig.Id) ~= nil)
		check(sig.Id .. " stand-in model is a real weapon", Config.Weapons[weapon.ModelFrom] ~= nil and Config.Weapons[weapon.ModelFrom].Faction == nil)
		local modelId = Config.WeaponModelId(sig.Id, Models)
		check(sig.Id .. " mesh found (" .. modelId .. ")", Models ~= nil and Models:FindFirstChild("Weapon_" .. modelId .. "_Body", true) ~= nil)
		check(sig.Id .. " stats are numbers", type(weapon.Damage) == "number" and type(weapon.FireRate) == "number" and type(weapon.Range) == "number" and type(weapon.Cash) == "number")
		-- who may use it
		for _, other in ipairs(Factions.Order) do
			check(sig.Id .. (other == fid and " allowed for " or " refused for ") .. other, Config.WeaponAllowed(sig.Id, { FactionId = other }) == (other == fid))
		end
		check(sig.Id .. " refused with no faction", not Config.WeaponAllowed(sig.Id, { FactionId = "" }))
		check(sig.Id .. " refused with no data", not Config.WeaponAllowed(sig.Id, nil))
		check(sig.Id .. " faction name", Config.WeaponFactionName(sig.Id) == Factions.List[fid].Name)
	end
end

-- every older weapon is untouched and open to everyone
local open = true
for _, id in ipairs(Config.WeaponOrder) do
	if not signature[id] then
		local weapon = Config.Weapons[id]
		open = open and weapon.Faction == nil and Config.WeaponAllowed(id, { FactionId = "" }) and Config.WeaponModelId(id, Models) == id
	end
end
check("existing weapons: no faction lock, own models", open)
check("unknown weapon refused", not Config.WeaponAllowed("Bogus", { FactionId = "Axiom" }))
check("16 original weapons + 4 faction weapons", #Config.WeaponOrder == 20)

-- saving: the loader keeps any owned weapon that exists in Config.Weapons
local saved = { HeliosParticleLance = 7, Bogus = 3 }
local kept = {}
for id, level in pairs(saved) do
	if Config.Weapons[id] and type(level) == "number" then
		kept[id] = math.clamp(math.floor(level), 0, Config.WeaponMaxLevel)
	end
end
check("faction weapon level survives the loader rule", kept.HeliosParticleLance == 7 and kept.Bogus == nil)

print(string.format("Faction weapon tests: %d passed, %d failed", passed, failed))
