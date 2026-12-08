-- Country name checks for Roblox Studio (pure: no saving, no remotes). NOT synced.
-- How to run: Play (F5), Test tab > switch to "Server", paste into the Command Bar, Enter.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local Config = require(ReplicatedStorage.Config)
local CountryNameService = require(ServerScriptService.CountryNameService)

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

local function accepts(text, expect)
	local name, problem = Config.CleanCountryName(text)
	return problem == nil and (expect == nil or name == expect)
end
local function rejects(text)
	local _, problem = Config.CleanCountryName(text)
	return problem ~= nil
end

-- format
check("plain name", accepts("Avalon", "Avalon"))
check("spaces tidied", accepts("  New   Avalon  ", "New Avalon"))
check("apostrophe / hyphen", accepts("Ka'ar-Tun", "Ka'ar-Tun"))
check("digits allowed with a letter", accepts("Sector 7", "Sector 7"))
check("exactly 3", accepts("Oza"))
check("exactly 20", accepts(string.rep("a", 20)))
check("empty rejected", rejects(""))
check("spaces only rejected", rejects("     "))
check("2 chars rejected", rejects("Ab"))
check("21 chars rejected", rejects(string.rep("a", 21)))
check("digits only rejected", rejects("12345"))
check("symbols rejected", rejects("Avalon!!"))
check("emoji rejected", rejects("Avalon 🔥"))
check("non-string rejected", rejects(42) and rejects(nil) and rejects({}))
check("double separator rejected", rejects("Ava--lon") and rejects("Ava' lon"))
check("leading separator rejected", rejects("-Avalon") and rejects("'Avalon"))
check("trailing separator rejected", rejects("Avalon-"))
check("newline/tab tidied", accepts("New\n\tAvalon", "New Avalon"))
check("very long input rejected", rejects(string.rep("a", 500)))

-- save migration
local old = Config.DefaultData()
check("default CountryName is empty", old.CountryName == "" and old.CountryNamedAt == 0)
local tampered = { CountryName = "<b>Hack</b>", CountryNamedAt = 99, CountryRenames = -3 }
CountryNameService.SanitizeData(tampered)
check("malformed saved name cleared", tampered.CountryName == "" and tampered.CountryNamedAt == 0 and tampered.CountryRenames == 0)
local saved = { CountryName = "New Avalon", CountryNamedAt = 1700000000, CountryRenames = 0 }
CountryNameService.SanitizeData(saved)
check("good saved name kept", saved.CountryName == "New Avalon" and saved.CountryNamedAt == 1700000000)
check("tier system untouched", Config.Country(old).Name == Config.Countries[1].Name)

print(string.format("Country name tests: %d passed, %d failed", passed, failed))
