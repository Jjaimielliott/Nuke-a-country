-- Tries to get around the faction weapon lock through the REAL server. NOT synced.
-- How to run: Play (F5), stay on the "Client" view, paste into the Command Bar, Enter.
-- It only sends requests the server must refuse, so it never spends your cash.
-- Run it after picking a faction (and also once on an account with no faction).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Factions = require(ReplicatedStorage.Factions)
local remote = ReplicatedStorage.Remotes.Weapon
local player = Players.LocalPlayer

local passed, failed = 0, 0
local function check(name, condition, detail)
	if condition then
		passed += 1
		print("PASS  " .. name .. "  (" .. tostring(detail) .. ")")
	else
		failed += 1
		warn("FAIL  " .. name .. "  (" .. tostring(detail) .. ")")
	end
end

-- your faction, as the server last told the faction window
local mine = ""
local link = player.PlayerGui:FindFirstChild("NukeHUD") and player.PlayerGui.NukeHUD:FindFirstChild("FactionLink", true)
for _, fid in ipairs(Factions.Order) do
	if link and link.Text:upper():find(Factions.List[fid].Name:upper(), 1, true) then
		mine = fid
	end
end
print("Your faction: " .. (mine ~= "" and mine or "(none)"))

for _, fid in ipairs(Factions.Order) do
	local id = Factions.List[fid].SignatureWeapon.Id
	if Factions.List[fid].SignatureWeapon.Status ~= "Live" then
		print("(skipping " .. id .. ": not in the game yet)")
	elseif fid ~= mine then
		for _, action in ipairs({ "Buy", "Upgrade", "Equip" }) do
			local ok, msg = remote:InvokeServer(action, id)
			check(action .. " another faction's " .. id .. " refused", ok == false and type(msg) == "string" and msg:find("Only the", 1, true) ~= nil, msg)
		end
	else
		print("(skipping " .. id .. ": it's your faction's weapon. Buy it from the shop to test it.)")
	end
end
local ok, msg = remote:InvokeServer("Buy", "NotAWeapon")
check("unknown weapon refused", ok == false, msg)
ok, msg = remote:InvokeServer("Buy", { "AegisRailgun" })
check("table instead of id refused", ok == false, msg)
ok, msg = remote:InvokeServer("Steal", "TerranBreach")
check("unknown action refused", ok == false, msg)

print(string.format("Faction weapon remote tests: %d passed, %d failed", passed, failed))
