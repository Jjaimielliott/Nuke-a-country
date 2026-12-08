-- Exploit checks against the REAL server, sent the way an exploiter would.
-- NOT synced into the game (outside src/).
-- How to run: Play (F5), keep the view on "Client", paste into the Command Bar, Enter.
-- Read the Output window. Sends only invalid requests, so your faction is untouched.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local remote = ReplicatedStorage.Remotes.Faction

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

local function ask(...)
	task.wait(1.6) -- stay outside the spam limit so each request is really validated
	return remote:InvokeServer(...)
end

local ok, message = ask("Select", "Bogus")
check("unknown id rejected (" .. tostring(message) .. ")", ok == false)
ok, message = ask("Select", 42)
check("number rejected (" .. tostring(message) .. ")", ok == false)
ok, message = ask("Select", nil)
check("nil rejected (" .. tostring(message) .. ")", ok == false)
ok, message = ask("Select", { Id = "Veydran" })
check("table rejected (" .. tostring(message) .. ")", ok == false)
ok, message = ask("Select", string.rep("A", 5000))
check("huge string rejected (" .. tostring(message) .. ")", ok == false)
ok, message = ask("Delete", "Veydran")
check("unknown action rejected (" .. tostring(message) .. ")", ok == false)
ok, message = ask("SetBonus", 999)
check("no bonus remote (" .. tostring(message) .. ")", ok == false)

task.wait(1.6)
remote:InvokeServer("Select", "Bogus")
ok, message = remote:InvokeServer("Select", "Bogus")
check("spam throttled (" .. tostring(message) .. ")", ok == false and message == "Slow down a moment.")

print("Your faction (FactionLink text): " .. tostring(Players.LocalPlayer.PlayerGui:FindFirstChild("FactionLink", true) and Players.LocalPlayer.PlayerGui:FindFirstChild("FactionLink", true).Text))
print(string.format("Faction remote tests: %d passed, %d failed", passed, failed))
print("If you already have a faction, also run: Remotes.Faction:InvokeServer('Select', '<another id>') - it must fail.")
