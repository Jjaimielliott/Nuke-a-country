-- FactionService (ModuleScript in ServerScriptService)
-- Server-side owner of faction membership. GameServer keeps owning the save data;
-- this module reads/writes only the Faction* fields of it, through the accessors
-- GameServer passes to Init. The client can ask to join a faction, never decide it.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Factions = require(ReplicatedStorage:WaitForChild("Factions"))

local FactionService = {}

local REQUEST_COOLDOWN = 1.5 -- seconds between faction requests per player (remote spam)

local deps = nil -- { GetData(player) -> data?, CanSave(player) -> bool, AllowUnsaved: bool, OnChanged(player) }
local lastRequest = {} -- [player] = os.clock()

function FactionService.Init(dependencies)
	deps = dependencies
end

-- Called by loadData after an old or new save is merged: keep only a real faction id
-- and sane counters. Never assigns a faction.
function FactionService.SanitizeData(data)
	data.FactionId = Factions.Normalize(data.FactionId)
	data.FactionJoinedAt = math.max(0, math.floor(tonumber(data.FactionJoinedAt) or 0))
	data.FactionSwitches = math.max(0, math.floor(tonumber(data.FactionSwitches) or 0))
	if data.FactionId == Factions.None then
		data.FactionJoinedAt = 0
	end
end

local function dataFor(player)
	return deps and deps.GetData(player) or nil
end

function FactionService.GetInfo(id)
	return Factions.Get(id)
end

function FactionService.IsValid(id)
	return Factions.IsValid(id)
end

function FactionService.GetFactionId(player)
	local data = dataFor(player)
	return data and Factions.Normalize(data.FactionId) or Factions.None
end

function FactionService.HasFaction(player)
	return FactionService.GetFactionId(player) ~= Factions.None
end

-- Bonus multiplier for one stat (1 = no effect). Use this, or Factions.Modifier with
-- the save table, at the single point where a stat is calculated.
function FactionService.GetModifier(player, stat)
	return Factions.Modifier(FactionService.GetFactionId(player), stat)
end

-- What the client is told about its own faction (put into the state table)
function FactionService.ClientState(data)
	local id = data and Factions.Normalize(data.FactionId) or Factions.None
	return {
		Id = id,
		CanChoose = id == Factions.None,
		CanSwitch = Factions.Switching.Enabled == true and id ~= Factions.None,
	}
end

-- Join a faction. First pick only: switching is not part of this release.
function FactionService.Select(player, id)
	local data = dataFor(player)
	if not data then
		return false, "Still loading..."
	end
	if typeof(player) ~= "Instance" then
		return false, "Not a player."
	end
	local t = os.clock()
	if t - (lastRequest[player] or -math.huge) < REQUEST_COOLDOWN then
		return false, "Slow down a moment."
	end
	lastRequest[player] = t
	if type(id) ~= "string" or #id > 32 or not Factions.IsValid(id) then
		return false, "That faction doesn't exist."
	end
	if Factions.Normalize(data.FactionId) ~= Factions.None then
		if data.FactionId == id then
			return false, "You're already in the " .. Factions.List[id].Name .. "."
		end
		-- Studio only, for testing faction content: real switching (cooldown / cost) isn't designed yet
		if not Factions.CanTestSwitch(player) then
			return false, "You've already chosen a faction. Switching factions isn't available yet."
		end
	end
	local unsaved = deps.CanSave ~= nil and not deps.CanSave(player)
	if unsaved and not deps.AllowUnsaved then
		-- the save didn't load this session, so the choice couldn't be kept
		return false, "Your save didn't load this session, so a faction can't be saved. Rejoin and try again."
	end
	data.FactionId = id
	data.FactionJoinedAt = os.time()
	if deps.OnChanged then
		deps.OnChanged(player)
	end
	local message = "You joined the " .. Factions.List[id].Name .. "!"
	if unsaved then
		message ..= " (Studio: saving is off, so this won't be kept.)"
	end
	return true, message
end

-- One RemoteFunction ("Faction") for all faction requests: (action, arg)
function FactionService.HandleRemote(player, action, arg)
	if action == "Select" then
		return FactionService.Select(player, arg)
	end
	return false, "Unknown action."
end

Players.PlayerRemoving:Connect(function(player)
	lastRequest[player] = nil
end)

return FactionService
