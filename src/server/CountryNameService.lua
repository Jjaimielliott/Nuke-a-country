-- CountryNameService (ModuleScript in ServerScriptService)
-- Player-chosen country names. GameServer owns the save table; this module reads and
-- writes only CountryName / CountryNamedAt / CountryRenames, through the accessors
-- GameServer passes to Init. The client can suggest a name; the server decides.
--
-- Roblox rules for player text: a name is only ever shown to others after it has passed
-- TextService filtering. Saved names are filtered again every time the player joins
-- (filter results change over time); until that check passes, nobody sees the name.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TextService = game:GetService("TextService")

local Config = require(ReplicatedStorage:WaitForChild("Config"))

local CountryNameService = {}

local MIN_GAP = 0.75 -- seconds between requests
local WINDOW, MAX_IN_WINDOW = 60, 8 -- at most this many requests a minute
local RECHECK_TRIES, RECHECK_WAIT = 4, 15 -- re-filtering a saved name when the filter is down

local deps = nil -- { GetData, CanSave, AllowUnsaved, OnChanged(player), OnShownChanged(player) }
local shown = {} -- [player] = { Name = filtered name others may see } | { Rejected = true } | { Checking = true }
local recent = {} -- [player] = { os.clock() of recent requests }
local busy = {} -- [player] = true while a Set request is filtering

function CountryNameService.Init(dependencies)
	deps = dependencies
end

local function dataFor(player)
	return deps and deps.GetData(player) or nil
end

-- loadData calls this for every save: keep a well-formed name, else "not named".
-- (Filtering needs the player in the game, so that happens in PlayerLoaded.)
function CountryNameService.SanitizeData(data)
	local name, problem = Config.CleanCountryName(data.CountryName)
	if data.CountryName == "" or problem then
		data.CountryName = ""
	else
		data.CountryName = name
	end
	data.CountryNamedAt = math.max(0, math.floor(tonumber(data.CountryNamedAt) or 0))
	data.CountryRenames = math.max(0, math.floor(tonumber(data.CountryRenames) or 0))
	if data.CountryName == "" then
		data.CountryNamedAt = 0
	end
end

-- true = allowed. Checks the name as typed AND the forms people use to sneak words
-- past a filter: other capitalisation, and with the spaces / ' / - taken out.
-- Returns ok (false = the filter couldn't be reached), allowed.
local function passesFilter(name, userId)
	local squashed = name:gsub("[%s'%-]", "")
	local variants = { name, name:lower(), name:upper(), squashed, squashed:lower() }
	local seen = {}
	for _, text in ipairs(variants) do
		if not seen[text] then
			seen[text] = true
			local ok, result = pcall(function()
				local filtered = TextService:FilterStringAsync(text, userId, Enum.TextFilterContext.PublicChat)
				return filtered:GetNonChatStringForBroadcastAsync()
			end)
			if not ok then
				return false, false
			end
			if result ~= text then
				return true, false
			end
		end
	end
	return true, true
end

local function rateLimited(player)
	local t = os.clock()
	local kept = {}
	for _, at in ipairs(recent[player] or {}) do
		if t - at < WINDOW then
			table.insert(kept, at)
		end
	end
	recent[player] = kept
	if (#kept > 0 and t - kept[#kept] < MIN_GAP) or #kept >= MAX_IN_WINDOW then
		return true
	end
	table.insert(kept, t)
	return false
end

-- Can this player choose a name right now? (first naming, or their saved name was
-- rejected by the filter on a later check: replacing it is free)
local function canName(player, data)
	local state = shown[player]
	if data.CountryName == "" then
		return true
	end
	return state ~= nil and state.Rejected == true
end

-- The name other players may see (filtered), or nil (not named / not checked / rejected)
function CountryNameService.DisplayName(player)
	local state = shown[player]
	return state and state.Name or nil
end

function CountryNameService.DisplayForUserId(userId)
	for player, state in pairs(shown) do
		if state.Name and typeof(player) == "Instance" and player.UserId == userId then
			return state.Name
		end
	end
	return nil
end

-- What the owner's client is told (part of the state table)
function CountryNameService.ClientState(player, data)
	local state = shown[player]
	return {
		Name = state and state.Name or nil,
		CanName = data ~= nil and typeof(player) == "Instance" and canName(player, data),
		Checking = state ~= nil and state.Checking == true,
		Rejected = state ~= nil and state.Rejected == true,
		RenameEnabled = Config.CountryRenameEnabled == true,
	}
end

-- Called once the player's save is loaded: re-filter their saved name in the background
function CountryNameService.PlayerLoaded(player)
	if typeof(player) ~= "Instance" then
		return
	end
	task.spawn(function()
		while not deps do
			task.wait(0.1)
		end
		local data = dataFor(player)
		if not data or data.CountryName == "" then
			return
		end
		shown[player] = { Checking = true }
		local name = data.CountryName
		for try = 1, RECHECK_TRIES do
			local ok, allowed = passesFilter(name, player.UserId)
			if not player.Parent or dataFor(player) ~= data or data.CountryName ~= name then
				return -- left, or renamed meanwhile
			end
			if ok then
				shown[player] = allowed and { Name = name } or { Rejected = true }
				if not allowed then
					warn(string.format("[NukeACountry] %s's saved country name no longer passes the filter; it's hidden and they can pick a new one.", player.Name))
				end
				if deps.OnShownChanged then
					deps.OnShownChanged(player)
				end
				return
			end
			if try < RECHECK_TRIES then
				task.wait(RECHECK_WAIT)
			end
		end
		-- the filter stayed unreachable: keep the name hidden (never show unfiltered text)
		shown[player] = nil
		warn(string.format("[NukeACountry] Couldn't filter %s's country name; it stays hidden this session.", player.Name))
	end)
end

-- Validate a name for this player. Returns ok, nameOrMessage. Yields (filtering).
local function validate(player, text)
	local data = dataFor(player)
	if not data then
		return false, "Still loading..."
	end
	if typeof(player) ~= "Instance" then
		return false, "Not a player."
	end
	if rateLimited(player) then
		return false, "Slow down a moment."
	end
	if not canName(player, data) then
		return false, "Your country already has a name. Renaming isn't available yet."
	end
	local name, problem = Config.CleanCountryName(text)
	if problem then
		return false, problem
	end
	local ok, allowed = passesFilter(name, player.UserId)
	if not ok then
		return false, "Couldn't check that name right now. Try again in a moment."
	end
	if not allowed then
		return false, "That name isn't allowed. Try another one."
	end
	return true, name
end

-- "Check": would this name be accepted? (before the confirmation screen)
function CountryNameService.Check(player, text)
	return validate(player, text)
end

-- "Set": name the country. Validates and filters again: never trusts an earlier Check.
function CountryNameService.Set(player, text)
	if busy[player] then
		return false, "Still checking your last name..."
	end
	busy[player] = true
	local ok, result = validate(player, text)
	busy[player] = nil
	if not ok then
		return false, result
	end
	-- filtering yielded: make sure nothing changed while we waited
	local data = dataFor(player)
	if not data or not player.Parent or not canName(player, data) then
		return false, "Your country already has a name."
	end
	local unsaved = deps.CanSave ~= nil and not deps.CanSave(player)
	if unsaved and not deps.AllowUnsaved then
		return false, "Your save didn't load this session, so a name can't be saved. Rejoin and try again."
	end
	data.CountryName = result
	data.CountryNamedAt = os.time()
	shown[player] = { Name = result }
	if deps.OnChanged then
		deps.OnChanged(player)
	end
	if deps.OnShownChanged then
		deps.OnShownChanged(player)
	end
	local message = "Welcome to " .. result .. "!"
	if unsaved then
		message ..= " (Studio: saving is off, so this won't be kept.)"
	end
	return true, message, result
end

-- One RemoteFunction ("CountryName"): (action, text)
function CountryNameService.HandleRemote(player, action, text)
	if action == "Check" then
		return CountryNameService.Check(player, text)
	elseif action == "Set" then
		return CountryNameService.Set(player, text)
	end
	return false, "Unknown action."
end

Players.PlayerRemoving:Connect(function(player)
	shown[player] = nil
	recent[player] = nil
	busy[player] = nil
end)

return CountryNameService
