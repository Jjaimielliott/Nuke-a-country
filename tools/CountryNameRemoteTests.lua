-- Exploit / validation checks against the REAL server. NOT synced.
-- How to run: Play (F5), stay on the "Client" view, paste into the Command Bar, Enter.
-- Uses only "Check" (never "Set"), so it can't name your country.
-- Run it BEFORE naming your country (afterwards every check says "already has a name").

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local remote = ReplicatedStorage.Remotes.CountryName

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
local function ask(...)
	task.wait(1) -- stay outside the spam limit so each request is really checked
	return remote:InvokeServer(...)
end

-- the server allows 8 checks a minute; this list uses exactly 8, then tests the limit
local ok, msg = ask("Check", "  New   Avalon ")
check("good name accepted and tidied", ok == true and msg == "New Avalon", msg)
ok, msg = ask("Check", "")
check("empty rejected", ok == false, msg)
ok, msg = ask("Check", "Ab")
check("too short rejected", ok == false, msg)
ok, msg = ask("Check", string.rep("a", 21))
check("too long rejected", ok == false, msg)
ok, msg = ask("Check", "<font>Hack</font>")
check("markup rejected", ok == false, msg)
ok, msg = ask("Check", 12345)
check("number rejected", ok == false, msg)
ok, msg = ask("Check", { "Avalon" })
check("table rejected", ok == false, msg)
ok, msg = ask("Check", string.rep("x", 100000))
check("huge string rejected", ok == false, msg)
ok, msg = ask("Rename", "Avalon")
check("unknown action rejected", ok == false, msg)

-- spam: quick repeats get throttled
task.wait(1)
remote:InvokeServer("Check", "Avalon")
ok, msg = remote:InvokeServer("Check", "Avalon")
check("spam throttled", ok == false and msg == "Slow down a moment.", msg)

print(string.format("Country name remote tests: %d passed, %d failed", passed, failed))
print("Filter test (manual): in the naming window, try a name Roblox's filter blocks,")
print("including with odd capitals or spaces between letters; each must be refused.")
print("Note: Studio's filter is lenient. Repeat the filter test in the published game.")
