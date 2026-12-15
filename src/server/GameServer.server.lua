-- GameServer (Script in ServerScriptService)
-- The "referee": owns every player's cash, gems, uranium, upgrades, skins and saves.
-- Builds each base (launch pads, mine, reactor, bank, air defense, barracks, dock)
-- plus the player's own country. Players nuke OTHER players' countries: the attacker
-- earns cash, the victim loses nothing but gets buildings damaged (hold E to repair).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
game:GetService("StarterPlayer").EnableMouseLockOption = false -- Shift is sprint (RIVALS-style), not shift-lock
local HttpService = game:GetService("HttpService")
local DataStoreService = game:GetService("DataStoreService")
local MarketplaceService = game:GetService("MarketplaceService")
local TweenService = game:GetService("TweenService")
local RunService = game:GetService("RunService")
local Debris = game:GetService("Debris")
local Lighting = game:GetService("Lighting")
local TextService = game:GetService("TextService")

local Config = require(ReplicatedStorage:WaitForChild("Config"))

Players.CharacterAutoLoads = false
Lighting.ClockTime = 14.5

---------------------------------------------------------------------------
-- Remotes
---------------------------------------------------------------------------
local remotes = Instance.new("Folder")
remotes.Name = "Remotes"
remotes.Parent = ReplicatedStorage

local function newRemote(className, name)
	local r = Instance.new(className)
	r.Name = name
	r.Parent = remotes
	return r
end

local R = {} -- all RemoteEvents/RemoteFunctions (keeps the script under the 200-local limit)
R.StateUpdate = newRemote("RemoteEvent", "StateUpdate")
R.Notify = newRemote("RemoteEvent", "Notify")
R.Boom = newRemote("RemoteEvent", "Boom")
R.IncomingRemote = newRemote("RemoteEvent", "Incoming")
R.NukedByRemote = newRemote("RemoteEvent", "NukedBy")
R.RocketCamRemote = newRemote("RemoteEvent", "RocketCam")
R.LaunchRemote = newRemote("RemoteEvent", "Launch")
R.FireRemote = newRemote("RemoteEvent", "Fire")
R.HitMarker = newRemote("RemoteEvent", "HitMarker")
R.SetTargetRemote = newRemote("RemoteFunction", "SetTarget")
R.SetAimRemote = newRemote("RemoteFunction", "SetAim")
R.TargetInfoRemote = newRemote("RemoteFunction", "TargetInfo")
R.MoveModeRemote = newRemote("RemoteEvent", "MoveMode")
R.MoveBuildingRemote = newRemote("RemoteFunction", "MoveBuilding")
R.DecorRemote = newRemote("RemoteFunction", "Decor")
R.ArmorRemote = newRemote("RemoteFunction", "Armor")
R.PoseRemote = newRemote("RemoteEvent", "Pose")
R.ShootDownRemote = newRemote("RemoteFunction", "ShootDown")
R.LockRemote = newRemote("RemoteFunction", "Lock")
R.BuyRemote = newRemote("RemoteFunction", "Buy")
R.UseSpecialRemote = newRemote("RemoteFunction", "UseSpecial")
R.RedeemRemote = newRemote("RemoteFunction", "Redeem")
R.RebirthRemote = newRemote("RemoteFunction", "Rebirth")
R.HelloRemote = newRemote("RemoteFunction", "Hello")
R.GroundRaidRemote = newRemote("RemoteFunction", "GroundRaid")
R.ReturnHomeRemote = newRemote("RemoteFunction", "ReturnHome")
R.SpinRemote = newRemote("RemoteFunction", "Spin")
R.EquipSkinRemote = newRemote("RemoteFunction", "EquipSkin")
R.BuySkinRemote = newRemote("RemoteFunction", "BuySkin")
R.ClanCreateRemote = newRemote("RemoteFunction", "ClanCreate")
R.ClanInviteRemote = newRemote("RemoteFunction", "ClanInvite")
R.ClanAcceptRemote = newRemote("RemoteFunction", "ClanAccept")
R.ClanLeaveRemote = newRemote("RemoteFunction", "ClanLeave")
R.BuySkillRemote = newRemote("RemoteFunction", "BuySkill")
R.RideRemote = newRemote("RemoteFunction", "Ride")
R.OpenPickerRemote = newRemote("RemoteEvent", "OpenPicker")
R.RobuxUpgradeRemote = newRemote("RemoteFunction", "RobuxUpgrade")
R.LaunchAtRemote = newRemote("RemoteFunction", "LaunchAt")
R.WeaponRemote = newRemote("RemoteFunction", "Weapon")
R.SlotRemote = newRemote("RemoteEvent", "Slot")
R.TurretTypeRemote = newRemote("RemoteFunction", "TurretType")

-- Send to a real player only (demo bots are plain tables)
local function fire(remote, player, ...)
	if typeof(player) == "Instance" and player:IsA("Player") then
		remote:FireClient(player, ...)
	end
end

local bots = {} -- [userId] = fake player table (Studio demo only)
local function getPlayerById(userId)
	return Players:GetPlayerByUserId(userId) or bots[userId]
end

---------------------------------------------------------------------------
-- State
---------------------------------------------------------------------------
local playerData = {} -- [player] = save table
local playerPlot = {} -- [player] = plot table
local plotOwners = {} -- [plot index] = player
local pendingMessage = {} -- [player] = welcome-back text
local noSave = {} -- [player] = true if loading failed
local combatPlot = {} -- [player] = plot they're fighting on
local lastShot = {}
local raidReadyAt = {}
local riding = {} -- [player] = true while on the raid boat
local pendingInvites = {}
local defenseByPart = {}
local lastAttacker = {} -- [victim] = attacking player (for revenge)
local missiles = {} -- [id] = flight control table (for shoot-downs)
local airships = {} -- active enemy airships (event)
local shipByPart = {} -- [part] = ship, for weapon hits
local damageShip -- defined in the event section
local activeSlot = {} -- [player] = 1 or 2
local nextMissileId = 0

local store
do
	local ok, err = pcall(function()
		store = DataStoreService:GetDataStore(Config.SaveKey)
	end)
	if not ok then
		warn("[NukeACountry] DataStore unavailable, progress won't save: " .. tostring(err))
	end
end

---------------------------------------------------------------------------
-- Helpers
---------------------------------------------------------------------------
local function make(className, props, parent)
	local inst = Instance.new(className)
	for key, value in pairs(props) do
		inst[key] = value
	end
	inst.Parent = parent
	return inst
end

local function weldTo(root, part)
	part.Anchored = false
	part.CanCollide = false
	part.CanQuery = false
	part.Massless = true
	make("WeldConstraint", { Part0 = root, Part1 = part }, part)
	return part
end

local function makeBillboard(adornee, text, size, offset, color)
	local gui = make("BillboardGui", {
		Size = size,
		StudsOffset = offset or Vector3.zero,
		AlwaysOnTop = false,
		MaxDistance = 300,
		LightInfluence = 0,
	}, adornee)
	local label = make("TextLabel", {
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		Text = text,
		TextScaled = true,
		Font = Enum.Font.GothamBlack,
		TextColor3 = color or Color3.new(1, 1, 1),
		TextStrokeTransparency = 0.3,
	}, gui)
	return gui, label
end

local function anchorPart(position, parent)
	return make("Part", {
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		Transparency = 1,
		Size = Vector3.one,
		Position = position,
	}, parent)
end

local function formatTime(seconds)
	local h = math.floor(seconds / 3600)
	local m = math.floor((seconds % 3600) / 60)
	if h > 0 then
		return string.format("%dh %dm", h, m)
	end
	return string.format("%dm", m)
end

local function bezier(a, b, c, t)
	return a:Lerp(b, t):Lerp(b:Lerp(c, t), t)
end

local function randomOffset(radius)
	return Vector3.new((math.random() * 2 - 1) * radius, 0, (math.random() * 2 - 1) * radius)
end

local function now()
	return workspace:GetServerTimeNow()
end

local function aliveRoot(player)
	local character = player and player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if humanoid and root and humanoid.Health > 0 then
		return root, humanoid
	end
	return nil, nil
end

local function rocketSkin(player)
	local data = playerData[player]
	return Config.RocketSkins[data and data.EquippedRocket or "Classic"] or Config.RocketSkins.Classic
end

local L = {} -- island layout: colours and building spots (relative to the island centre)

-- Imported weapon meshes must live in ReplicatedStorage > Models. Studio's Import 3D drops them in
-- Workspace, so at startup the first copy of each Weapon_<Id>_Body found elsewhere has its imported
-- model moved into Models > <Faction>; extra copies (imported twice) go to ServerStorage >
-- ImportedDuplicates, out of sight. Nothing is deleted, and the saved place is unchanged, so drag
-- them in Explorer whenever convenient to make it permanent.
function L.gatherWeaponModels()
	local models = ReplicatedStorage:FindFirstChild("Models")
	if not models then
		models = Instance.new("Folder")
		models.Name = "Models"
		models.Parent = ReplicatedStorage
	end
	local serverStorage = game:GetService("ServerStorage")
	local roots = { workspace, serverStorage, Lighting, game:GetService("StarterPack") }
	local duplicates = nil
	local moved, extra = 0, 0
	local function topModel(part, root)
		local top = part
		while top.Parent and top.Parent ~= root and top.Parent:IsA("Model") do
			top = top.Parent
		end
		return top
	end
	-- { mesh name, Models subfolder }: faction weapons, then the Meshy faction turrets
	local wanted = {}
	for id, weapon in pairs(Config.Weapons) do
		table.insert(wanted, { "Weapon_" .. id .. "_Body", weapon.Faction or "Shared" })
	end
	for _, id in ipairs(Config.FactionTurretOrder or {}) do
		local info = Config.TurretTypes[id]
		table.insert(wanted, { info.Mesh, "Turrets" })
	end
	for _, entry in ipairs(wanted) do
		local name = entry[1]
		local placed = models:FindFirstChild(name, true) ~= nil
		for _, root in ipairs(roots) do
			for _, part in ipairs(root:GetDescendants()) do
				if part.Name == name and part:IsA("BasePart") and not part:IsDescendantOf(models)
					and not (duplicates and part:IsDescendantOf(duplicates)) then
					local top = topModel(part, root)
					if not placed then
						local factionName = entry[2]
						local folder = models:FindFirstChild(factionName)
						if not folder then
							folder = Instance.new("Folder")
							folder.Name = factionName
							folder.Parent = models
						end
						top.Parent = folder
						placed = true
						moved += 1
					elseif top ~= part or top.Parent ~= nil then
						if not duplicates then
							duplicates = serverStorage:FindFirstChild("ImportedDuplicates") or Instance.new("Folder")
							duplicates.Name = "ImportedDuplicates"
							duplicates.Parent = serverStorage
						end
						top.Parent = duplicates
						extra += 1
					end
				end
			end
		end
	end
	if moved + extra > 0 then
		print(string.format("[NukeACountry] Weapon / turret models: moved %d into ReplicatedStorage > Models, %d extra copies into ServerStorage > ImportedDuplicates (this session only; drag them in Explorer to make it permanent).", moved, extra))
	end
	-- weapons in the shop whose model isn't in the place at all (they show the block gun)
	local missing = {}
	for _, id in ipairs(Config.WeaponOrder) do
		if not models:FindFirstChild("Weapon_" .. id .. "_Body", true) then
			table.insert(missing, id .. "_GAME.fbx")
		end
	end
	if #missing > 0 then
		warn("[NukeACountry] Weapon models not in the place (import from blender/faction_meshy/game_import/ALL): " .. table.concat(missing, ", "))
	end
	local missingTurrets = {}
	for _, id in ipairs(Config.FactionTurretOrder or {}) do
		if not models:FindFirstChild(Config.TurretTypes[id].Mesh, true) then
			table.insert(missingTurrets, id .. "_GAME.fbx")
		end
	end
	if #missingTurrets > 0 then
		warn("[NukeACountry] Turret models not in the place (import from blender/faction_turrets/game_import/ALL): " .. table.concat(missingTurrets, ", "))
	end
end
L.gatherWeaponModels()

L.FactionService = require(game:GetService("ServerScriptService"):WaitForChild("FactionService")) -- on L: 200-local limit
L.CountryNameService = require(game:GetService("ServerScriptService"):WaitForChild("CountryNameService"))
L.OLIVE = Color3.fromRGB(85, 100, 60)
L.RUST = Color3.fromRGB(110, 60, 35)

---------------------------------------------------------------------------
-- Base layout (relative to the base centre; the country is towards -Z,
-- the dock and water towards +Z)
---------------------------------------------------------------------------
L.PAD_SPOTS = {
	Vector3.new(0, 0, -50),
	Vector3.new(-24, 0, -50),
	Vector3.new(24, 0, -50),
	Vector3.new(-48, 0, -50),
	Vector3.new(48, 0, -50),
	-- Robux silos: a second row behind
	Vector3.new(-42, 0, -72),
	Vector3.new(42, 0, -72),
	Vector3.new(-66, 0, -72),
	Vector3.new(66, 0, -72),
	Vector3.new(0, 0, -72),
}
L.LAUNCH_SPOT = Vector3.new(0, 0, -25)
L.MINE_SPOT = Vector3.new(-42, 0, 32)
L.CITY_MAX_HEIGHT = 5 -- studs; a player is about 5.5 tall
L.REACTOR_SPOT = Vector3.new(48, 0, 44)
L.BANK_SPOT = Vector3.new(50, 0, 12)
L.BANK_COLLECT_SPOT = Vector3.new(48, 0, 24) -- reactor collect pad
L.AIR_HQ_SPOT = Vector3.new(56, 0, -30)
L.BARRACKS_SPOT = Vector3.new(-42, 0, -18)
L.DOCK_SPOT = Vector3.new(0, 0, 64)
L.DEPOT_SPOT = Vector3.new(0, 0, -92)
L.SPAWN_SPOT = Vector3.new(-12, 5, -8)
L.RAIDER_SPAWN = Vector3.new(0, 5, 60)

-- where each building's upgrade pads go (first pair; more pairs step along +X)
L.PAD_ANCHORS = {
	Launch = Vector3.new(-25, 0, -36),
	Mine = Vector3.new(-62, 0, -4),
	Reactor = Vector3.new(16, 0, 44),
	Bank = Vector3.new(28, 0, -2),
	AirDefense = Vector3.new(36, 0, -22),
	Barracks = Vector3.new(-62, 0, -30),
	Dock = Vector3.new(12, 0, 62),
	Airbase = Vector3.new(-84, 0, 50), -- Air Wing pad, beside the runway
}

-- Airbase: runway down the west side of the base, hangar, control tower
L.AIRBASE_BLOCKERS = {
	{ Vector3.new(-96, 0, -46), 10 },
	{ Vector3.new(-96, 0, -14), 10 },
	{ Vector3.new(-96, 0, 18), 10 },
	{ Vector3.new(-96, 0, 50), 10 },
	{ Vector3.new(-96, 0, 82), 10 },
	{ Vector3.new(-74, 0, 76), 15 },
	{ Vector3.new(-76, 0, 100), 6 },
	{ Vector3.new(-78, 0, 50), 7 },
}
L.DEPOT_WEAPONS = { Airstrike = -12, Barrage = 0, Hannibal = 12 }

L.TURRET_SPOTS = {
	Vector3.new(-62, 0, -62),
	Vector3.new(62, 0, -62),
	Vector3.new(-62, 0, 62),
	Vector3.new(62, 0, 62),
	Vector3.new(-66, 0, -40),
	Vector3.new(66, 0, -40),
	Vector3.new(-34, 0, -66),
	Vector3.new(34, 0, -66),
}
L.TROOP_TURRET_SPOTS = {
	Vector3.new(-18, 0, 30),
	Vector3.new(18, 0, 30),
	Vector3.new(-18, 0, 10),
	Vector3.new(18, 0, 10),
	Vector3.new(0, 0, 44),
	Vector3.new(0, 0, -4),
}

-- Movable buildings: each one's offset from its default spot (data.Layout)
L.MOVABLE = { Launch = 50, Reactor = 20, Bank = 16, AirDefense = 16, Barracks = 22, Depot = 22 } -- footprint radius

-- What stands on a brand new island. Everything else only appears once you buy
-- its first upgrade, so a fresh plot isn't cluttered with level 0 buildings that
-- do nothing yet. The upgrade consoles are always there, so you can still buy them.
L.ALWAYS_BUILT = { Launch = true, Bank = true, Depot = true }
L.BUILD_SPEC = { -- id -> { spot key, label height }
	Reactor = { "REACTOR_SPOT", 34 },
	AirDefense = { "AIR_HQ_SPOT", 16 },
	Barracks = { "BARRACKS_SPOT", 14 },
}
-- Walk up to one of your buildings and press T to move it. Used both when the
-- plot is first raised and when a building appears later, on its first upgrade.
function L.addMovePrompt(plot, player, id)
	local building = plot.B[id]
	if not building or not L.MOVABLE[id] then
		return
	end
	local prompt = make("ProximityPrompt", {
		ActionText = "Move building",
		ObjectText = Config.BuildingNames[id] or id,
		KeyboardKeyCode = Enum.KeyCode.T,
		HoldDuration = 0,
		MaxActivationDistance = 30,
		RequiresLineOfSight = false,
		UIOffset = Vector2.new(0, 60),
	}, building.Anchor)
	prompt.Triggered:Connect(function(who)
		if who ~= player then
			return
		end
		if plot.Raider or combatPlot[player] then
			fire(R.Notify, player, "You can't move buildings during a raid.")
			return
		end
		fire(R.MoveModeRemote, player, id, L.MOVABLE[id])
	end)
end

function L.buildingUnlocked(id, data)
	if L.ALWAYS_BUILT[id] then
		return true
	end
	for _, upgrade in ipairs(Config.BuildingUpgrades[id] or {}) do
		if (data.Upgrades[upgrade] or 0) > 0 then
			return true
		end
	end
	return false
end
L.BASE_HALF = 100 -- the concrete base pad is 200 x 200
L.CITY_INNER = 108 -- the city starts this far from the centre
L.ROAD = 130 -- ring road distance from the centre
function L.off(plot, id)
	return plot.Off and plot.Off[id] or Vector3.zero
end
-- where a building group sits (world space)
function L.at(plot, id, localSpot)
	return plot.Origin + localSpot + L.off(plot, id)
end

L.PLUNDER = {
	Bank = 0.05,
	Reactor = 0.025,
	Launch = 0.025,
}

---------------------------------------------------------------------------
-- World
---------------------------------------------------------------------------
local worldFolder = make("Folder", { Name = "World" }, workspace)
local plotsFolder = make("Folder", { Name = "Plots" }, workspace)

do
	local width = Config.RingRadius * 2 + 700
	local terrain = workspace.Terrain
	terrain:FillBlock(CFrame.new(0, -10, 0), Vector3.new(width, 12, width), Enum.Material.Water)
	terrain:FillBlock(CFrame.new(0, -20, 0), Vector3.new(width, 8, width), Enum.Material.Sand)
end

-- Islands sit in a ring around the Practice Island, like planets in orbit.
local function plotOrigin(index)
	local angle = (index - 1) / Config.MaxPlots * math.pi * 2
	return Vector3.new(math.cos(angle) * Config.RingRadius, 0, math.sin(angle) * Config.RingRadius)
end

---------------------------------------------------------------------------
-- Clans
---------------------------------------------------------------------------
local function isAlly(a, b)
	local da, db = playerData[a], playerData[b]
	return da ~= nil and db ~= nil and da.Clan ~= "" and da.Clan == db.Clan
end

local function clanmatesOnline(player)
	local names = {}
	for other in pairs(playerData) do
		if other ~= player and isAlly(player, other) then
			table.insert(names, other.DisplayName)
		end
	end
	return names
end

local function clanBonus(player)
	return math.min(#clanmatesOnline(player) * Config.ClanBonusPerMember, Config.ClanBonusMax)
end

local function payoutFor(player)
	return math.floor(Config.Payout(playerData[player]) * (1 + clanBonus(player)))
end

local refresh -- defined below
-- defined in the progression section further down
local atWar, warScore, progressQuest, extraState, forfeitWar
local clanPending = {} -- [clan name] = nukes landed since the last leaderboard push

local function addXP(player, amount)
	local data = playerData[player]
	if not data or amount <= 0 then
		return
	end
	data.XP += amount
	local ranked = false
	while data.XP >= Config.XPToNext(data.Rank) do
		data.XP -= Config.XPToNext(data.Rank)
		data.Rank += 1
		data.Cash += math.floor(Config.Payout(data) * Config.RankUpPayouts * data.Rank)
		ranked = true
	end
	if ranked then
		local stations = Config.MaxNukeStations(data.Rank)
		local plot = playerPlot[player]
		if plot and plot.Pads and #plot.Pads ~= Config.SiloCount(data) and L.rebuildLaunch then
			L.rebuildLaunch(plot, data) -- a new silo for levelling up
		end
		local turrets = Config.MaxAATurrets(data.Rank)
		fire(R.Notify, player, string.format("RANK UP! You're Rank %d (cash bonus!). Nuke stations: %d, anti-air slots: %d.", data.Rank, stations, turrets))
	end
end

local function displayName(player)
	local data = playerData[player]
	if data and data.Clan ~= "" then
		return "[" .. data.Clan .. "] " .. player.DisplayName
	end
	return player.DisplayName
end

-- "[Clan] Name of Avalon" for attack / raid messages; just the name until the country is
-- named and its name has passed the filter
function L.withCountry(player)
	local own = L.CountryNameService.DisplayName(player)
	return own and (displayName(player) .. " of " .. own) or displayName(player)
end

-- leaderboard row name: adds the country for players on this server
function L.lbName(userId, name)
	local own = L.CountryNameService.DisplayForUserId(userId)
	return own and (name .. " (" .. own .. ")") or name
end

---------------------------------------------------------------------------
-- Buildings: HP, wrecking and repairing
---------------------------------------------------------------------------
local function buildingLabelText(plot, building)
	local data = playerData[plot.Owner]
	local name = Config.BuildingNames[building.Id] or building.Id
	if building.Wrecked then
		return name .. "\nWRECKED - hold E to repair"
	end
	local hp = math.floor(building.HP / Config.BuildingHP * 100)
	local extra = ""
	if building.Id == "Reactor" and data then
		extra = "\nCOLLECT $" .. Config.Format(data.BankStored) .. " / $" .. Config.Format(Config.BankCapacity(data))
	end
	return string.format("%s  %d%%%s", name, hp, extra)
end

local function updateBuildingLabel(plot, building)
	if building.Label then
		building.Label.Text = buildingLabelText(plot, building)
		building.Label.TextColor3 = building.Wrecked and Color3.fromRGB(255, 90, 70)
			or (building.HP < Config.BuildingHP and Color3.fromRGB(255, 200, 90) or Color3.new(1, 1, 1))
	end
end

local function wreckVisual(building)
	for _, part in ipairs(building.Folder:GetDescendants()) do
		if part:IsA("BasePart") and not building.Saved[part] then
			building.Saved[part] = { Color = part.Color, Material = part.Material }
			part.Color = L.RUST
			part.Material = Enum.Material.CorrodedMetal
		end
	end
	if not building.Fire then
		building.Fire = make("Fire", { Size = 12, Heat = 8, Color = Color3.fromRGB(255, 120, 40) }, building.Anchor)
		building.Smoke = make("Smoke", { Size = 10, Opacity = 0.4, RiseVelocity = 6, Color = Color3.fromRGB(60, 60, 60) }, building.Anchor)
	end
end

-- Launch Control's Repair (E) and Launch Nuke (F) prompts sit in the same spot, so they
-- drew on top of each other while it was wrecked. You can't launch from a wrecked console
-- anyway, so show only Repair until it's fixed.
function L.syncLaunchPrompt(plot)
	local building = plot.B and plot.B.Launch
	if plot.LaunchPrompt and building then
		plot.LaunchPrompt.Enabled = not building.Wrecked
	end
end

local function makeBuilding(plot, id, spot, labelHeight)
	local folder = make("Folder", { Name = id }, plot.Folder)
	local anchor = anchorPart(plot.Origin + spot + Vector3.new(0, labelHeight or 16, 0), plot.Folder)
	local building = {
		Id = id,
		Folder = folder,
		Anchor = anchor,
		HP = Config.BuildingHP,
		Wrecked = false,
		Saved = {},
	}
	local _, label = makeBillboard(anchor, "", UDim2.fromScale(20, 4), Vector3.zero)
	building.Label = label
	building.RepairPrompt = make("ProximityPrompt", {
		ActionText = "Repair",
		ObjectText = Config.BuildingNames[id] or id,
		HoldDuration = Config.RepairTime,
		MaxActivationDistance = 50,
		RequiresLineOfSight = false,
		Enabled = false,
	}, anchor)
	building.RepairPrompt.Triggered:Connect(function(who)
		if who ~= plot.Owner and not isAlly(who, plot.Owner) then
			return
		end
		building.Wrecked = false
		building.HP = Config.BuildingHP
		for part, saved in pairs(building.Saved) do
			if part.Parent then
				part.Color = saved.Color
				part.Material = saved.Material
			end
		end
		building.Saved = {}
		if building.Fire then
			building.Fire:Destroy()
			building.Smoke:Destroy()
			building.Fire = nil
		end
		building.RepairPrompt.Enabled = false
		L.syncLaunchPrompt(plot)
		updateBuildingLabel(plot, building)
		fire(R.Notify, plot.Owner, (Config.BuildingNames[id] or id) .. " repaired!")
	end)
	plot.B[id] = building
	return building
end

local function isWorking(plot, id)
	local building = plot.B[id]
	return building == nil or not building.Wrecked
end

local function damageBuilding(plot, building, amount)
	if building.Wrecked then
		return
	end
	building.HP -= amount
	if building.HP <= 0 then
		building.HP = 0
		building.Wrecked = true
		building.RepairPrompt.HoldDuration = Config.RepairTimeFor(playerData[plot.Owner]) -- faction repair bonus
		building.RepairPrompt.Enabled = true
		wreckVisual(building)
		L.syncLaunchPrompt(plot)
		fire(R.Notify, plot.Owner, "⚠ Your " .. (Config.BuildingNames[building.Id] or building.Id) .. " was WRECKED! Hold E on it to repair.")
	end
	updateBuildingLabel(plot, building)
end

local function damageRandomBuilding(plot, amount)
	local choices = {}
	for _, building in pairs(plot.B) do
		if not building.Wrecked then
			table.insert(choices, building)
		end
	end
	if #choices == 0 then
		return nil
	end
	local building = choices[math.random(1, #choices)]
	damageBuilding(plot, building, amount)
	return building
end

---------------------------------------------------------------------------
-- State sent to the client
---------------------------------------------------------------------------
local function setPlayerStats(player)
	if typeof(player) ~= "Instance" then
		local plot = playerPlot[player]
		local data = playerData[player]
		if plot and plot.SignLabel and data then
			plot.SignLabel.Text = player.DisplayName .. "'s " .. Config.Country(data).Name
		end
		return
	end
	local data = playerData[player]
	local stats = player:FindFirstChild("leaderstats")
	if not data or not stats then
		return
	end
	stats.Cash.Value = "$" .. Config.Format(data.Cash)
	stats.Nukes.Value = data.TotalNukes
	stats.Rank.Value = data.Rank
	stats.Rebirths.Value = data.Rebirths
	stats.Clan.Value = data.Clan ~= "" and data.Clan or "-"
	local plot = playerPlot[player]
	if plot and plot.SignLabel then
		local own = L.CountryNameService.DisplayName(player) -- filtered; nil until named and checked
		plot.SignLabel.Text = own and (own .. "\n" .. displayName(player) .. "  •  " .. Config.Country(data).Name)
			or (displayName(player) .. "'s " .. Config.Country(data).Name)
	end
end

local function targetPlotFor(player)
	local plot = playerPlot[player]
	local target = plot and plot.TargetUserId ~= 0 and getPlayerById(plot.TargetUserId) or nil
	local targetPlot = target and playerPlot[target]
	if not targetPlot or isAlly(player, target) or targetPlot.ShieldUntil > now() then
		return nil, nil
	end
	return target, targetPlot
end

local function buildState(player)
	local data = playerData[player]
	local plot = playerPlot[player]
	local country = Config.Country(data)
	local t = now()

	local targets = {}
	for other, otherPlot in pairs(playerPlot) do
		local otherData = playerData[other]
		if other ~= player and otherData then
			table.insert(targets, {
				UserId = other.UserId,
				Name = displayName(other),
				Ally = isAlly(player, other),
				Shielded = otherPlot.ShieldUntil > t,
				BeingRaided = otherPlot.Raider ~= nil,
				Tier = otherData.Upgrades.CountrySize + 1,
				Origin = otherPlot.Origin,
				IslandSize = otherPlot.IslandSize or Config.IslandSize,
				Country = L.CountryNameService.DisplayName(other) or Config.Country(otherData).Name, -- their name, else the tier
				TierName = Config.Country(otherData).Name,
				Intercept = Config.InterceptChance(otherData),
			})
		end
	end

	local buildings = {}
	for id, building in pairs(plot.B) do
		buildings[id] = { HP = building.HP, Wrecked = building.Wrecked }
	end

	local invites = {}
	for clanName, from in pairs(pendingInvites[player] or {}) do
		table.insert(invites, { Clan = clanName, From = from })
	end

	local target = targetPlotFor(player)

	local state = {
		Cash = data.Cash,
		Uranium = data.Uranium,
		BankStored = data.BankStored,
		BankCapacity = Config.BankCapacity(data),
		Upgrades = data.Upgrades,
		Specials = data.Specials,
		AirWingReadyAt = plot and plot.AirWingReadyAt or 0,
		Rebirths = data.Rebirths,
		Rank = data.Rank,
		XP = data.XP,
		XPToNext = Config.XPToNext(data.Rank),
		MaxStations = Config.MaxNukeStations(data.Rank),
		MaxAA = Config.MaxAATurrets(data.Rank),
		TotalNukes = data.TotalNukes,
		NextLaunch = plot.NextLaunch,
		SpecialReadyAt = plot.SpecialReadyAt,
		ShieldUntil = plot.ShieldUntil,
		LockReadyAt = plot.LockReadyAt,
		Skills = data.Skills,
		BlastRadius = Config.BlastRadius(data),
		Silos = Config.SiloCount(data),
		Payout = payoutFor(player),
		UPS = 0,
		ReactorPS = isWorking(plot, "Reactor") and Config.ReactorPerSecond(data) or 0,
		Intercept = isWorking(plot, "AirDefense") and Config.InterceptChance(data) or 0,
		CountryName = country.Name,
		CountryLevel = data.Upgrades.CountrySize + 1,
		RebirthCost = Config.RebirthCost(data.Rebirths),
		Multiplier = Config.Multiplier(data),
		Clan = data.Clan,
		ClanBonus = clanBonus(player),
		ClanOnline = clanmatesOnline(player),
		Invites = invites,
		RaidReadyAt = raidReadyAt[player] or 0,
		Targets = targets,
		TargetUserId = target and target.UserId or 0,
		PracticeOrigin = R.PracticePlot and R.PracticePlot.Origin or Vector3.zero,
		PracticeSize = R.PracticePlot and R.PracticePlot.IslandSize or 160,
		Aimed = (function()
			local list = {}
			for id in pairs(plot.Aim or {}) do
				list[tostring(id)] = true
			end
			return list
		end)(),
		TargetName = target and displayName(target) or "Practice Island",
		Buildings = buildings,
		Ships = (function()
			local list = {}
			for _, ship in ipairs(airships) do
				if not ship.Gone then
					table.insert(list, { Id = ship.Id, HP = math.max(ship.HP, 0), MaxHP = ship.MaxHP })
				end
			end
			return list
		end)(),
		Weapons = data.Weapons,
		Loadout = data.Loadout,
		Spins = data.Spins,
		FreeSpinAt = data.LastFreeSpin + Config.FreeSpinInterval,
		ServerOsTime = os.time(),
		RocketSkins = data.RocketSkins,
		CountrySkins = data.CountrySkins,
		EquippedRocket = data.EquippedRocket,
		EquippedCountry = data.EquippedCountry,
		TurretTypes = data.TurretTypes,
		JetSkins = data.JetSkins,
		EquippedJet = data.EquippedJet,
		Floors = data.Floors,
		EquippedFloor = data.EquippedFloor,
		Decor = data.Decor,
		Armors = data.Armors,
		EquippedArmor = data.EquippedArmor,
		NukesPerLaunch = Config.NukesPerLaunch(data),
		EquippedTurret = data.EquippedTurret,
		Faction = L.FactionService.ClientState(data),
		FactionId = data.FactionId, -- lets Config's price formulas match the server on the client
		WeaponPremium = L.weaponPremiumList and L.weaponPremiumList(player) or {}, -- premium levels 10-16 unlocked
		-- the player's own country name (CountryName above is the tier name, e.g. "Pebble Isle")
		OwnCountry = L.CountryNameService.ClientState(player, data),
	}
	if extraState then
		extraState(player, state)
	end
	return state
end

local function pushState(player)
	if playerData[player] and playerPlot[player] then
		fire(R.StateUpdate, player, buildState(player))
	end
end

local updatePadLabels -- defined below

refresh = function(player)
	setPlayerStats(player)
	local plot = playerPlot[player]
	if plot and playerData[player] then
		updatePadLabels(plot, playerData[player])
	end
	pushState(player)
end

local function refreshAll()
	for player in pairs(playerData) do
		refresh(player)
	end
end

---------------------------------------------------------------------------
-- Building the base (placeholder shapes; Blender models will replace these)
---------------------------------------------------------------------------
-- Blender models: imported into ReplicatedStorage > Models (Rocket, Reactor, Turret, Boat).
-- Every caller falls back to the old block shapes when a model hasn't been imported yet.
-- align "bottom" puts the model's base on anchorCF; "center" puts its middle there.
local function fitModel(model, anchorCF, height, parent, align)
	for _, item in ipairs(model:GetDescendants()) do
		if item:IsA("SurfaceAppearance") then
			item:Destroy() -- let Color/Material show (skins recolour parts)
		elseif item:IsA("BasePart") then
			item.Anchored = true
			item.CanCollide = false
			item.CanQuery = false
			item.CanTouch = false
		end
	end
	local _, size = model:GetBoundingBox()
	if height and size.Y > 0 then
		model:ScaleTo(model:GetScale() * height / size.Y)
	end
	local bbCF, bbSize = model:GetBoundingBox()
	local pivotOffset = bbCF:ToObjectSpace(model:GetPivot())
	local target = align == "center" and anchorCF or anchorCF * CFrame.new(0, bbSize.Y / 2, 0)
	model:PivotTo(target * pivotOffset)
	model.Parent = parent
	return model
end

local function placeModel(name, anchorCF, height, parent, align)
	local folder = ReplicatedStorage:FindFirstChild("Models")
	local template = folder and folder:FindFirstChild(name, true)
	if not template then
		return nil
	end
	local model = template:Clone()
	if model:IsA("BasePart") then
		local wrapper = Instance.new("Model")
		wrapper.Name = name
		model.Parent = wrapper
		model = wrapper
	end
	return fitModel(model, anchorCF, height, parent, align)
end

-- Build one model from several separately-coloured meshes, e.g. Reactor_T3_Shell + Reactor_T3_Core.
-- Returns nil when the first (main) mesh hasn't been imported yet.
local function assembleModel(names, anchorCF, parent, align, height)
	local folder = ReplicatedStorage:FindFirstChild("Models")
	if not folder or not folder:FindFirstChild(names[1], true) then
		return nil
	end
	local model = Instance.new("Model")
	model.Name = names[1]
	for _, name in ipairs(names) do
		local mesh = folder:FindFirstChild(name, true)
		if mesh and mesh:IsA("BasePart") then
			mesh:Clone().Parent = model
		end
	end
	return fitModel(model, anchorCF, height, parent, align)
end

-- colours by the part's name ending: { Shell = { Color, Material }, Core = {...} }
local function paintBySuffix(model, looks)
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") then
			local suffix = string.match(part.Name, "_([%a]+)%d*$")
			local look = suffix and looks[suffix]
			if look then
				part.Color = look[1]
				part.Material = look[2] or part.Material
			end
		end
	end
end

-- colours: { PartName = { Color, Material } }
local function paintModel(model, colours)
	for _, part in ipairs(model:GetDescendants()) do
		local look = part:IsA("BasePart") and colours[part.Name]
		if look then
			part.Color = look[1]
			if look[2] then
				part.Material = look[2]
			end
		end
	end
end

local function weldModel(model, carrier)
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") then
			weldTo(carrier, part)
		end
	end
	model.Parent = carrier
end

local function rocketColours(skin)
	local metal = Enum.Material.Metal
	return {
		Body = { skin.Body, metal },
		Nose = { skin.Body, metal },
		Band = { skin.Trail, Enum.Material.SmoothPlastic },
		Band2 = { skin.Trail, Enum.Material.SmoothPlastic },
		Fins = { skin.Trail, metal },
		Badge = { skin.Trail, Enum.Material.Neon },
	}
end

-- Shaped rocket skins (Heatvent, Voidspine...) have their own meshes
local function shapedRocket(skin, anchorCF, height, parent)
	if not skin.Shape then
		return nil
	end
	local prefix = "RocketSkin_" .. skin.Shape .. "_"
	local model = assembleModel({ prefix .. "Body", prefix .. "Accent", prefix .. "Dark", prefix .. "Glow" }, anchorCF, parent, nil, height)
	if model then
		paintBySuffix(model, {
			Body = { skin.Body, Enum.Material.Metal },
			Accent = { skin.Trail, Enum.Material.Metal },
			Dark = { Color3.fromRGB(28, 28, 32), Enum.Material.Metal },
			Glow = { skin.Blast, Enum.Material.Neon },
		})
	end
	return model
end

local function box(parent, size, position, color, material, extra)
	local props = {
		Anchored = true,
		Size = size,
		Position = position,
		Color = color,
		Material = material or Enum.Material.SmoothPlastic,
	}
	for key, value in pairs(extra or {}) do
		props[key] = value
	end
	return make("Part", props, parent)
end

local function cylinderUp(parent, height, width, position, color, material)
	return make("Part", {
		Anchored = true,
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(height, width, width),
		CFrame = CFrame.new(position) * CFrame.Angles(0, 0, math.rad(90)),
		Color = color,
		Material = material or Enum.Material.SmoothPlastic,
	}, parent)
end

-- A rocket standing on a launch pad (or flying). Coloured by skin.
local function buildRocketModel(parent, base, skin)
	local shaped = shapedRocket(skin, CFrame.new(base), 19, parent)
	if shaped then
		shaped.Name = "Rocket"
		return shaped
	end
	-- the detailed default rocket (NukeRocket.fbx): four parts, painted by the skin
	local built = assembleModel({ "Rocket_Body", "Rocket_Accent", "Rocket_Dark", "Rocket_Glow" }, CFrame.new(base), parent, nil, 19)
	if built then
		built.Name = "Rocket"
		paintBySuffix(built, {
			Body = { skin.Body, Enum.Material.Metal },
			Accent = { skin.Trail, Enum.Material.Metal },
			Dark = { Color3.fromRGB(28, 28, 32), Enum.Material.Metal },
			Glow = { skin.Blast, Enum.Material.Neon },
		})
		return built
	end
	local imported = placeModel("Rocket", CFrame.new(base), 19, parent)
	if imported then
		imported.Name = "Rocket"
		paintModel(imported, rocketColours(skin))
		return imported
	end
	local model = make("Model", { Name = "Rocket" }, parent)
	cylinderUp(model, 16, 4, base + Vector3.new(0, 9, 0), skin.Body, Enum.Material.Metal)
	cylinderUp(model, 2, 4.2, base + Vector3.new(0, 13, 0), skin.Trail, Enum.Material.Neon)
	make("Part", {
		Anchored = true,
		Shape = Enum.PartType.Ball,
		Size = Vector3.new(4, 6, 4),
		Position = base + Vector3.new(0, 17.5, 0),
		Color = skin.Body,
		Material = Enum.Material.Metal,
	}, model)
	for i = 0, 2 do
		local angle = math.rad(i * 120)
		local offset = Vector3.new(math.cos(angle) * 2.6, 2.5, math.sin(angle) * 2.6)
		make("Part", {
			Anchored = true,
			Size = Vector3.new(2.2, 4, 0.4),
			CFrame = CFrame.new(base + offset) * CFrame.Angles(0, -angle, 0),
			Color = skin.Trail,
			Material = Enum.Material.Metal,
		}, model)
	end
	return model
end

-- Blender building model (Building_<Id>_<Body|Trim|Dark|Glow>) standing on `spot`,
-- painted with `looks`. Returns nil if it hasn't been imported (block fallback).
function L.buildingModel(id, spot, parent, looks)
	local prefix = "Building_" .. id .. "_"
	local model = assembleModel({ prefix .. "Body", prefix .. "Trim", prefix .. "Dark", prefix .. "Glow" }, CFrame.new(spot), parent, "bottom")
	if not model then
		return nil
	end
	paintBySuffix(model, looks)
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") then
			part.CanCollide = not string.find(part.Name, "_Glow$")
		end
	end
	return model
end
L.METAL = {
	Body = { Color3.fromRGB(96, 104, 92), Enum.Material.Metal },
	Trim = { Color3.fromRGB(230, 140, 40), Enum.Material.Metal },
	Dark = { Color3.fromRGB(35, 37, 42), Enum.Material.Metal },
	Glow = { Color3.fromRGB(80, 220, 255), Enum.Material.Neon },
}

local rebuildLaunch
function L.rebuildLaunch(plot, data)
	return rebuildLaunch(plot, data)
end
function rebuildLaunch(plot, data)
	local b = plot.B.Launch
	b.Folder:ClearAllChildren()
	b.Saved = {}
	plot.Pads = {}
	local skin = Config.RocketSkins[data.EquippedRocket] or Config.RocketSkins.Classic
	local o = plot.Origin

	-- control console
	local _ = o
	if not L.buildingModel("Launch", L.at(plot, "Launch", L.LAUNCH_SPOT), b.Folder, L.METAL) then
		box(b.Folder, Vector3.new(10, 4, 6), L.at(plot, "Launch", L.LAUNCH_SPOT) + Vector3.new(0, 2, 0), Color3.fromRGB(60, 64, 72), Enum.Material.DiamondPlate)
		box(b.Folder, Vector3.new(8, 2, 1), L.at(plot, "Launch", L.LAUNCH_SPOT) + Vector3.new(0, 5, -2.2), Color3.fromRGB(40, 200, 255), Enum.Material.Neon)
	end

	for i = 1, Config.SiloCount(data) do
		local p = L.at(plot, "Launch", L.PAD_SPOTS[i])
		if not L.buildingModel("LaunchPad", p, b.Folder, L.METAL) then
			box(b.Folder, Vector3.new(16, 1.5, 16), p + Vector3.new(0, 0.75, 0), Color3.fromRGB(40, 42, 48), Enum.Material.DiamondPlate)
		end
		local light = box(b.Folder, Vector3.new(4, 0.2, 4), p + Vector3.new(0, 1.55, 6.2), Color3.fromRGB(255, 60, 60), Enum.Material.Neon, { CanCollide = false })
		local rocket = buildRocketModel(b.Folder, p + Vector3.new(0, 1.5, 0), skin)
		table.insert(plot.Pads, { Top = p + Vector3.new(0, 20, 0), Light = light, Rocket = rocket })
	end
	if b.Wrecked then
		wreckVisual(b)
	end
end

local function rebuildMine(plot, data)
	local b = plot.B.Mine
	if not b then
		return -- uranium mines were removed
	end
	b.Folder:ClearAllChildren()
	b.Saved = {}
	local o = plot.Origin
	for i = 1, Config.DrillCount(data) do
		local col = (i - 1) % 3
		local row = math.floor((i - 1) / 3)
		local p = o + Vector3.new(-56 + col * 14, 0, 56 - row * 16)
		box(b.Folder, Vector3.new(11, 2, 11), p + Vector3.new(0, 1, 0), Color3.fromRGB(60, 60, 66), Enum.Material.DiamondPlate)
		for _, offset in ipairs({ Vector3.new(4.5, 0, 4.5), Vector3.new(-4.5, 0, 4.5), Vector3.new(4.5, 0, -4.5), Vector3.new(-4.5, 0, -4.5) }) do
			box(b.Folder, Vector3.new(1, 14, 1), p + offset + Vector3.new(0, 9, 0), Color3.fromRGB(240, 190, 40), Enum.Material.Metal)
		end
		box(b.Folder, Vector3.new(11, 1, 11), p + Vector3.new(0, 16.5, 0), Color3.fromRGB(240, 190, 40), Enum.Material.Metal)
		local head = box(b.Folder, Vector3.new(3, 9, 3), p + Vector3.new(0, 11, 0), Color3.fromRGB(190, 195, 205), Enum.Material.Metal, { CanCollide = false })
		local glow = make("Part", {
			Anchored = true,
			CanCollide = false,
			Shape = Enum.PartType.Ball,
			Size = Vector3.new(2.5, 2.5, 2.5),
			Position = p + Vector3.new(3, 3.3, 3),
			Color = Color3.fromRGB(120, 255, 80),
			Material = Enum.Material.Neon,
		}, b.Folder)
		make("PointLight", { Color = glow.Color, Range = 12, Brightness = 2 }, glow)
		local bob = TweenInfo.new(0.55, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true)
		TweenService:Create(head, bob, { Position = head.Position - Vector3.new(0, 5, 0) }):Play()
	end
	if b.Wrecked then
		wreckVisual(b)
	end
end

local function rebuildReactor(plot, data)
	local b = plot.B.Reactor
	if not b then
		return -- not unlocked yet; it is built when its first upgrade is bought
	end
	b.Folder:ClearAllChildren()
	b.Saved = {}
	local level = data.Upgrades.Reactor
	local p = L.at(plot, "Reactor", L.REACTOR_SPOT)
	box(b.Folder, Vector3.new(26, 1, 26), p + Vector3.new(0, 0.5, 0), Color3.fromRGB(50, 52, 58), Enum.Material.DiamondPlate)
	if level > 0 then
		local height = 16 + math.min(level, 30) * 0.5
		local width = 14 + math.min(level, 30) * 0.2
		local tier = Config.ModelTier(level, Config.ReactorTierLevels, Config.ReactorMaxTier)
		local prefix = "Reactor_T" .. tier .. "_"
		local tiered = assembleModel({ prefix .. "Shell", prefix .. "Trim", prefix .. "Base", prefix .. "Core", prefix .. "Core2", prefix .. "Core3", prefix .. "Core4", prefix .. "Core5" }, CFrame.new(p + Vector3.new(0, 1, 0)), b.Folder)
		if tiered then
			local glow = Config.ReactorGlow[tier]
			paintBySuffix(tiered, {
				Shell = { Color3.fromRGB(96, 104, 92), Enum.Material.Metal },
				Trim = { Color3.fromRGB(230, 140, 40), Enum.Material.SmoothPlastic },
				Base = { Color3.fromRGB(70, 74, 80), Enum.Material.DiamondPlate },
				Core = { glow, Enum.Material.Neon },
			})
			local core = tiered:FindFirstChild(prefix .. "Core")
			if core then
				make("PointLight", { Color = glow, Range = 40 + tier * 4, Brightness = 4 }, core)
			end
			if b.Wrecked then
				wreckVisual(b)
			end
			return
		end
		local tower = placeModel("Reactor", CFrame.new(p + Vector3.new(0, 1, 0)), height + 4, b.Folder)
		if tower then
			paintModel(tower, {
				Tower = { Color3.fromRGB(215, 215, 220), Enum.Material.Concrete },
				Stripe = { Color3.fromRGB(220, 50, 40), Enum.Material.SmoothPlastic },
				Core = { Color3.fromRGB(80, 200, 255), Enum.Material.Neon },
				Base = { Color3.fromRGB(70, 74, 80), Enum.Material.DiamondPlate },
			})
			local core = tower:FindFirstChild("Core", true)
			if core then
				make("PointLight", { Color = core.Color, Range = 40, Brightness = 4 }, core)
			end
			if b.Wrecked then
				wreckVisual(b)
			end
			return
		end
		cylinderUp(b.Folder, height, width, p + Vector3.new(0, height / 2 + 1, 0), Color3.fromRGB(215, 215, 220), Enum.Material.Concrete)
		local core = make("Part", {
			Anchored = true,
			CanCollide = false,
			Shape = Enum.PartType.Ball,
			Size = Vector3.one * (width * 0.6),
			Position = p + Vector3.new(0, height + 1, 0),
			Color = Color3.fromRGB(80, 200, 255),
			Material = Enum.Material.Neon,
		}, b.Folder)
		make("PointLight", { Color = core.Color, Range = 30, Brightness = 3 }, core)
		local pulse = TweenInfo.new(1.2, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true)
		TweenService:Create(core, pulse, { Size = core.Size * 1.25 }):Play()
	end
	if b.Wrecked then
		wreckVisual(b)
	end
end

local function rebuildBank(plot, data)
	local b = plot.B.Bank
	b.Folder:ClearAllChildren()
	b.Saved = {}
	local p = L.at(plot, "Bank", L.BANK_SPOT)
	if L.buildingModel("Bank", p, b.Folder, {
		Body = { Color3.fromRGB(235, 235, 228), Enum.Material.Marble },
		Trim = { Color3.fromRGB(215, 175, 70), Enum.Material.Metal },
		Dark = { Color3.fromRGB(60, 55, 50), Enum.Material.Metal },
		Glow = { Color3.fromRGB(255, 200, 60), Enum.Material.Neon },
	}) then
		if b.Wrecked then
			wreckVisual(b)
		end
		return
	end
	box(b.Folder, Vector3.new(18, 1, 12), p + Vector3.new(0, 0.5, 0), Color3.fromRGB(200, 200, 195), Enum.Material.Marble)
	box(b.Folder, Vector3.new(16, 9, 10), p + Vector3.new(0, 5.5, 0), Color3.fromRGB(235, 235, 228), Enum.Material.Marble)
	make("WedgePart", {
		Anchored = true,
		Size = Vector3.new(18, 4, 6),
		CFrame = CFrame.new(p + Vector3.new(0, 12, -3)) * CFrame.Angles(0, math.rad(180), 0),
		Color = Color3.fromRGB(225, 225, 218),
		Material = Enum.Material.Marble,
	}, b.Folder)
	make("WedgePart", {
		Anchored = true,
		Size = Vector3.new(18, 4, 6),
		CFrame = CFrame.new(p + Vector3.new(0, 12, 3)),
		Color = Color3.fromRGB(225, 225, 218),
		Material = Enum.Material.Marble,
	}, b.Folder)
	for x = -6, 6, 4 do
		cylinderUp(b.Folder, 9, 1.4, p + Vector3.new(x, 5.5, -5.6), Color3.fromRGB(245, 245, 240), Enum.Material.Marble)
	end
	box(b.Folder, Vector3.new(4, 6, 0.4), p + Vector3.new(0, 4, -5.2), Color3.fromRGB(255, 200, 60), Enum.Material.Neon)
	if b.Wrecked then
		wreckVisual(b)
	end
end

-- Meshy faction turret (Config.TurretTypes[id].Mesh): one textured mesh, kept textured, base on `spot`,
-- welded to an invisible TurretHead that only turns left/right (YawOnly) so the base stays flat.
-- Returns the head, or nil when the mesh isn't in ReplicatedStorage > Models yet.
function L.placeMeshTurret(info, spot, parent)
	local folder = ReplicatedStorage:FindFirstChild("Models")
	local template = folder and folder:FindFirstChild(info.Mesh, true)
	if not template or not template:IsA("BasePart") then
		return nil
	end
	local model = Instance.new("Model")
	model.Name = info.Mesh
	local part = template:Clone()
	part.Anchored = false
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CFrame = CFrame.new()
	part.Parent = model
	local _, size = model:GetBoundingBox()
	local largest = math.max(size.X, size.Y, size.Z)
	if largest > 0 then
		model:ScaleTo(model:GetScale() * (info.Size or 14) / largest)
	end
	local bbCF, bbSize = model:GetBoundingBox()
	local centre = spot + Vector3.new(0, bbSize.Y / 2, 0)
	model:PivotTo(CFrame.new(centre) * CFrame.new(bbCF.Position):ToObjectSpace(model:GetPivot()))
	local head = make("Part", {
		Name = "TurretHead",
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		Transparency = 1,
		Size = Vector3.new(2, 2, 2),
		CFrame = CFrame.new(centre),
	}, parent)
	head:SetAttribute("YawOnly", true)
	weldModel(model, head)
	return head
end

-- Points a turret head at `target`; YawOnly heads (Meshy turrets) turn flat, never tilt.
function L.aimTurret(head, target)
	local from = head.Position
	if head:GetAttribute("YawOnly") then
		local flat = Vector3.new(target.X, from.Y, target.Z)
		if (flat - from).Magnitude > 0.1 then
			head.CFrame = CFrame.lookAt(from, flat)
		end
	else
		head.CFrame = CFrame.lookAt(from, target)
	end
end

local function rebuildAirDefense(plot, data)
	local b = plot.B.AirDefense
	if not b then
		return -- not unlocked yet; it is built when its first upgrade is bought
	end
	b.Folder:ClearAllChildren()
	b.Saved = {}
	plot.Turrets = {}
	local p = L.at(plot, "AirDefense", L.AIR_HQ_SPOT)
	if not L.buildingModel("AirDefense", p, b.Folder, L.METAL) then
		box(b.Folder, Vector3.new(8, 6, 8), p + Vector3.new(0, 3, 0), Color3.fromRGB(70, 80, 70), Enum.Material.Metal)
	end
	local dish = make("Part", {
		Anchored = true,
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(0.6, 7, 7),
		CFrame = CFrame.new(p + Vector3.new(0, 9, 0)) * CFrame.Angles(0, 0, math.rad(60)),
		Color = Color3.fromRGB(200, 205, 210),
		Material = Enum.Material.Metal,
	}, b.Folder)
	local spin = TweenInfo.new(4, Enum.EasingStyle.Linear, Enum.EasingDirection.InOut, -1)
	TweenService:Create(dish, spin, { CFrame = dish.CFrame * CFrame.Angles(math.rad(180), 0, 0) }):Play()

	local typeId = data.EquippedTurret
	local typeInfo = Config.TurretTypes[typeId]
	if not typeInfo or typeInfo.Removed then
		-- the old turret types were removed (2026-12-15): no faction turret = the plain block turret
		typeId = "None"
		typeInfo = { Armor = L.OLIVE, Glow = Color3.fromRGB(255, 170, 60), Tracer = Color3.fromRGB(255, 235, 120) }
	end
	local tier = Config.ModelTier(data.Upgrades.TurretPower or 0, Config.TurretTierLevels, Config.TurretMaxTier)
	local prefix = typeId .. "_T" .. tier .. "_"
	local looks = {
		Base = { typeInfo.Armor, Enum.Material.Metal },
		Head = { typeInfo.Armor, Enum.Material.Metal },
		BaseTrim = { Config.TierTrim[tier], Enum.Material.Metal },
		HeadTrim = { Config.TierTrim[tier], Enum.Material.Metal },
		Gun = { Color3.fromRGB(30, 30, 34), Enum.Material.Metal },
		Glow = { typeInfo.Glow, Enum.Material.Neon },
		BaseGlow = { typeInfo.Glow, Enum.Material.Neon },
		Coil = { typeInfo.Glow, Enum.Material.Neon },
	}
	plot.TurretTracer = typeInfo.Tracer
	for i = 1, math.min(data.Upgrades.AATurrets, #L.TURRET_SPOTS) do
		local spot = plot.Origin + L.TURRET_SPOTS[i]
		local meshHead = typeInfo.Mesh and L.placeMeshTurret(typeInfo, spot, b.Folder)
		if meshHead then
			table.insert(plot.Turrets, meshHead)
			continue
		end
		local tieredBase = assembleModel({ prefix .. "Base", prefix .. "BaseTrim", prefix .. "BaseGlow" }, CFrame.new(spot), b.Folder)
		local tieredHead = tieredBase and assembleModel({ prefix .. "Head", prefix .. "HeadTrim", prefix .. "Gun", prefix .. "Glow", prefix .. "Coil1", prefix .. "Coil2", prefix .. "Coil3" }, CFrame.new(), nil, "center")
		if tieredHead then
			paintBySuffix(tieredBase, looks)
			paintBySuffix(tieredHead, looks)
			local _, baseSize = tieredBase:GetBoundingBox()
			local _, headSize = tieredHead:GetBoundingBox()
			local centre = spot + Vector3.new(0, baseSize.Y + headSize.Y * 0.4, 0)
			local aim = CFrame.lookAt(centre, centre + Vector3.new(0, 0.35, -1))
			local head = make("Part", {
				Name = "TurretHead",
				Anchored = true,
				CanCollide = false,
				CanQuery = false,
				CanTouch = false,
				Transparency = 1,
				Size = Vector3.new(2, 2, 2),
				CFrame = aim,
			}, b.Folder)
			tieredHead:PivotTo(aim * tieredHead:GetBoundingBox():ToObjectSpace(tieredHead:GetPivot()))
			weldModel(tieredHead, head)
			table.insert(plot.Turrets, head)
			continue
		end
		if tieredBase then
			tieredBase:Destroy()
		end
		local base = nil -- the old TurretBase / TurretHead meshes were removed with the old turrets (2026-12-15)
		if base then
			paintModel(base, { TurretBase = { Color3.fromRGB(70, 75, 70), Enum.Material.Metal } })
		else
			cylinderUp(b.Folder, 4, 7, spot + Vector3.new(0, 2, 0), Color3.fromRGB(70, 75, 70), Enum.Material.Metal)
		end
		local headCFrame = CFrame.lookAt(spot + Vector3.new(0, 5.5, 0), spot + Vector3.new(0, 30, -40))
		local head = make("Part", {
			Name = "TurretHead",
			Anchored = true,
			Size = Vector3.new(4, 3, 4),
			CFrame = headCFrame,
			Color = L.OLIVE,
			Material = Enum.Material.Metal,
		}, b.Folder)
		-- Blender head: housing centre sits 2.9 studs behind / 0.65 below the mesh centre
		local headMesh = nil
		if headMesh then
			head.Transparency = 1
			weldModel(headMesh, head)
		end
		for _, side in ipairs(headMesh and {} or { -0.9, 0.9 }) do
			weldTo(head, make("Part", {
				Size = Vector3.new(0.6, 0.6, 6),
				CFrame = headCFrame * CFrame.new(side, 0.3, -4.5),
				Color = Color3.fromRGB(40, 40, 40),
				Material = Enum.Material.Metal,
			}, head))
		end
		table.insert(plot.Turrets, head)
	end
	if b.Wrecked then
		wreckVisual(b)
	end
end

local function clearDefenseParts(plot)
	for part, record in pairs(defenseByPart) do
		if record.Plot == plot then
			defenseByPart[part] = nil
		end
	end
end

-- ---------------------------------------------------------------------
-- Troops. Each one is built from five limb groups (torso, two arms, two
-- legs) joined with Motor6Ds, so they actually walk their patrol instead
-- of sliding. Which rank turns up depends on how far the Barracks is
-- upgraded: a militia of locals at first, marines later, drop troopers
-- at the top, with the odd civilian wandering the base early on.
-- ---------------------------------------------------------------------
L.walking = setmetatable({}, { __mode = "k" })
L.TROOP_JOINTS = { -- in model space, feet at y = 0 (see the Blender script)
	Hip = 2.78,
	ShoulderY = 4.26,
	ShoulderX = 0.78,
	Height = 5.9,
}
L.TROOP_LOOKS = {
	Civilian = { Body = Color3.fromRGB(150, 140, 120), Trim = Color3.fromRGB(95, 88, 76), Dark = Color3.fromRGB(58, 52, 46), Skin = Color3.fromRGB(205, 160, 125), SkinMat = Enum.Material.SmoothPlastic },
	Militia = { Body = Color3.fromRGB(96, 106, 72), Trim = Color3.fromRGB(62, 70, 48), Dark = Color3.fromRGB(38, 38, 36), Skin = Color3.fromRGB(205, 160, 125), SkinMat = Enum.Material.SmoothPlastic },
	Marine = { Body = Color3.fromRGB(78, 92, 72), Trim = Color3.fromRGB(48, 56, 46), Dark = Color3.fromRGB(30, 32, 32), Skin = Color3.fromRGB(205, 160, 125), SkinMat = Enum.Material.SmoothPlastic },
	SpecOps = { Body = Color3.fromRGB(46, 50, 56), Trim = Color3.fromRGB(26, 28, 32), Dark = Color3.fromRGB(16, 16, 18), Skin = Color3.fromRGB(90, 190, 240), SkinMat = Enum.Material.Neon },
}
-- a little colour drift so a squad isn't a row of clones
local function tinted(colour, amount)
	local h, sat, v = colour:ToHSV()
	return Color3.fromHSV((h + (math.random() - 0.5) * amount) % 1,
		math.clamp(sat + (math.random() - 0.5) * amount, 0, 1),
		math.clamp(v + (math.random() - 0.5) * amount * 1.4, 0.05, 1))
end

function L.troopRank(level, index)
	if level >= 9 then
		return index % 3 == 0 and "Marine" or "SpecOps"
	elseif level >= 6 then
		return index % 3 == 0 and "Militia" or "Marine"
	elseif level >= 3 then
		return index % 4 == 0 and "Civilian" or "Militia"
	end
	return index % 2 == 0 and "Civilian" or "Militia"
end

-- Build one limb group as a rigid sub-assembly and hang it off the torso
local function attachLimb(torsoPart, parts, jointLocal)
	if #parts == 0 then
		return nil
	end
	local root = parts[1]
	for i = 2, #parts do
		weldTo(root, parts[i])
	end
	-- C0 puts the joint at the hip / shoulder; C1 is chosen so the limb stays
	-- exactly where the import left it while Transform is identity.
	local motor = make("Motor6D", {
		Part0 = torsoPart,
		Part1 = root,
		C0 = CFrame.new(jointLocal),
		C1 = root.CFrame:ToObjectSpace(torsoPart.CFrame * CFrame.new(jointLocal)),
	}, torsoPart)
	return motor
end

local function buildSoldier(plot, i, level)
	local angle = math.rad((i - 1) * 30)
	local center = L.at(plot, "Barracks", Vector3.new(30, 0, 18))
	local p = center + Vector3.new(math.cos(angle) * 18, 0, math.sin(angle) * 18)
	local facing = CFrame.lookAt(p + Vector3.new(0, 3, 0), p + Vector3.new(0, 3, 0) + (p - center))
	local rank = L.troopRank(level or 1, i)
	local torso = make("Part", {
		Name = "Soldier",
		Anchored = true,
		CanCollide = false,
		Size = Vector3.new(2, 2, 1),
		CFrame = facing,
		Color = L.OLIVE,
		Material = Enum.Material.Fabric,
	}, plot.DefenseFolder)
	local function piece(size, offset, color, material)
		local part = make("Part", { Size = size, CFrame = facing * offset, Color = color, Material = material or Enum.Material.SmoothPlastic }, torso)
		weldTo(torso, part)
		part.CanQuery = true
	end
	piece(Vector3.new(2, 2, 1), CFrame.new(0, -2, 0), Color3.fromRGB(60, 70, 45), Enum.Material.Fabric)
	piece(Vector3.new(1.2, 1.2, 1.2), CFrame.new(0, 1.6, 0), Color3.fromRGB(205, 160, 125))
	piece(Vector3.new(1.5, 0.7, 1.5), CFrame.new(0, 2.3, 0), Color3.fromRGB(70, 85, 50), Enum.Material.Metal)
	piece(Vector3.new(0.4, 0.4, 3), CFrame.new(0.9, 0, -1.2), Color3.fromRGB(30, 30, 30), Enum.Material.Metal)

	-- Blender troop: five limb groups assembled as one figure, then split
	local groups, names = { "Torso", "ArmL", "ArmR", "LegL", "LegR" }, {}
	for _, group in ipairs(groups) do
		for _, suffix in ipairs({ "Body", "Trim", "Dark", "Skin" }) do
			table.insert(names, string.format("Soldier_%s_%s_%s", rank, group, suffix))
		end
	end
	local soldierModel = assembleModel(names, CFrame.new(p) * facing.Rotation, nil, "bottom")
	local motors = nil
	if soldierModel then
		local look = L.TROOP_LOOKS[rank] or L.TROOP_LOOKS.Militia
		local body, trim, dark = tinted(look.Body, 0.1), tinted(look.Trim, 0.08), look.Dark
		paintBySuffix(soldierModel, {
			Body = { body, Enum.Material.Fabric },
			Trim = { trim, rank == "Civilian" and Enum.Material.Fabric or Enum.Material.Metal },
			Dark = { dark, Enum.Material.Metal },
			Skin = { look.Skin, look.SkinMat },
		})
		torso.Transparency = 1
		for _, child in ipairs(torso:GetChildren()) do
			if child:IsA("BasePart") then
				child.Transparency = 1
			end
		end
		-- how much the imported figure was scaled, so the joints line up
		local _, size = soldierModel:GetBoundingBox()
		local scale = size.Y / L.TROOP_JOINTS.Height
		local byGroup = {}
		for _, part in ipairs(soldierModel:GetDescendants()) do
			if part:IsA("BasePart") then
				part.Anchored = false
				part.Massless = true
				part.CanQuery = true
				local group = string.match(part.Name, "^Soldier_%a+_(%a+)_")
				byGroup[group or "Torso"] = byGroup[group or "Torso"] or {}
				table.insert(byGroup[group or "Torso"], part)
			end
		end
		-- the torso group welds straight to the hit box; the limbs get motors
		for _, part in ipairs(byGroup.Torso or {}) do
			weldTo(torso, part)
		end
		-- joint positions relative to the torso part (its centre sits 3 above the ground)
		local hipY = (L.TROOP_JOINTS.Hip * scale) - 3
		local shoulderY = (L.TROOP_JOINTS.ShoulderY * scale) - 3
		local shoulderX = L.TROOP_JOINTS.ShoulderX * scale
		motors = {
			ArmR = attachLimb(torso, byGroup.ArmR or {}, Vector3.new(shoulderX, shoulderY, 0)),
			ArmL = attachLimb(torso, byGroup.ArmL or {}, Vector3.new(-shoulderX, shoulderY, 0)),
			LegR = attachLimb(torso, byGroup.LegR or {}, Vector3.new(0.42 * scale, hipY, 0)),
			LegL = attachLimb(torso, byGroup.LegL or {}, Vector3.new(-0.42 * scale, hipY, 0)),
		}
		soldierModel.Parent = torso
	end

	local patrol = TweenInfo.new(2 + math.random() * 2, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true)
	local tween = TweenService:Create(torso, patrol, { CFrame = facing * CFrame.new(3, 0, 0) })
	tween:Play()
	local record = { Kind = "Soldier", Plot = plot, Root = torso, Tween = tween, Rank = rank,
		Motors = motors, Phase = math.random() * 10, Health = Config.SoldierHealth, NextShot = 0 }
	table.insert(plot.Soldiers, record)
	if L.walking and motors then
		L.walking[record] = true
	end
	defenseByPart[torso] = record
	for _, child in ipairs(torso:GetChildren()) do
		if child:IsA("BasePart") then
			defenseByPart[child] = record
		end
	end
end

-- The walk cycle: arms and legs swing in time with how fast the body is
-- actually moving, so a troop standing still just breathes.
task.spawn(function()
	local last = {}
	while true do
		local dt = task.wait(0.05)
		for record in pairs(L.walking) do
			local root, motors = record.Root, record.Motors
			if not root or not root.Parent or not motors then
				L.walking[record] = nil
				continue
			end
			local here = root.Position
			local before = last[record]
			local speed = before and (here - before).Magnitude / math.max(dt, 0.001) or 0
			last[record] = here
			record.Phase += dt * (3.2 + speed * 1.4)
			local stride = math.clamp(speed / 6, 0, 1)
			local swing = math.sin(record.Phase) * (0.12 + stride * 0.85)
			local lift = math.max(0, math.cos(record.Phase)) * stride * 0.35
			if motors.LegR then
				motors.LegR.Transform = CFrame.Angles(swing, 0, 0)
			end
			if motors.LegL then
				motors.LegL.Transform = CFrame.Angles(-swing, 0, 0)
			end
			if motors.ArmR then
				motors.ArmR.Transform = CFrame.Angles(-swing * 0.7, 0, 0)
			end
			if motors.ArmL then
				motors.ArmL.Transform = CFrame.Angles(swing * 0.7, 0, 0)
			end
			local _ = lift
		end
	end
end)

local function buildTroopTurret(plot, spot)
	local p = plot.Origin + spot
	local base = box(plot.DefenseFolder, Vector3.new(5, 4, 5), p + Vector3.new(0, 2, 0), Color3.fromRGB(55, 58, 62), Enum.Material.DiamondPlate)
	local headCFrame = CFrame.lookAt(p + Vector3.new(0, 5.5, 0), p + Vector3.new(0, 5.5, 10))
	local head = make("Part", {
		Name = "TroopTurretHead",
		Anchored = true,
		Size = Vector3.new(3.5, 2.5, 3.5),
		CFrame = headCFrame,
		Color = Color3.fromRGB(150, 60, 50),
		Material = Enum.Material.Metal,
	}, plot.DefenseFolder)
	local barrel = weldTo(head, make("Part", {
		Size = Vector3.new(0.7, 0.7, 5),
		CFrame = headCFrame * CFrame.new(0, 0, -4),
		Color = Color3.fromRGB(35, 35, 35),
		Material = Enum.Material.Metal,
	}, head))
	barrel.CanQuery = true
	local looks = {
		Body = { Color3.fromRGB(150, 60, 50), Enum.Material.Metal },
		Trim = { Color3.fromRGB(60, 62, 66), Enum.Material.Metal },
		Dark = { Color3.fromRGB(30, 30, 32), Enum.Material.Metal },
		Glow = { Color3.fromRGB(255, 80, 60), Enum.Material.Neon },
	}
	local baseModel = assembleModel({ "TroopTurret_Base_Body", "TroopTurret_Base_Trim", "TroopTurret_Base_Dark" }, CFrame.new(p), plot.DefenseFolder, "bottom")
	local headModel = assembleModel({ "TroopTurret_Head_Body", "TroopTurret_Head_Trim", "TroopTurret_Head_Dark", "TroopTurret_Head_Glow" }, headCFrame, nil, "center")
	if baseModel and headModel then
		paintBySuffix(baseModel, looks)
		paintBySuffix(headModel, looks)
		base.Transparency = 1
		head.Transparency = 1
		barrel.Transparency = 1
		for _, part in ipairs(headModel:GetDescendants()) do
			if part:IsA("BasePart") then
				part.Anchored = false
				part.Massless = true
				part.CanQuery = true
				weldTo(head, part)
				defenseByPart[part] = nil -- registered below with the record
			end
		end
		headModel.Parent = head
	end
	local record = { Kind = "TroopTurret", Plot = plot, Root = head, Health = Config.TroopTurretHealth, NextShot = 0 }
	table.insert(plot.TroopTurrets, record)
	defenseByPart[head] = record
	defenseByPart[barrel] = record
	defenseByPart[base] = record
	for _, part in ipairs(head:GetDescendants()) do
		if part:IsA("BasePart") then
			defenseByPart[part] = record -- Blender head meshes are shootable too
		end
	end
end

local function rebuildBarracks(plot, data)
	local b = plot.B.Barracks
	if not b then
		return -- not unlocked yet; it is built when its first upgrade is bought
	end
	b.Folder:ClearAllChildren()
	b.Saved = {}
	local p = L.at(plot, "Barracks", L.BARRACKS_SPOT)
	if not L.buildingModel("Barracks", p, b.Folder, {
		Body = { Color3.fromRGB(95, 105, 75), Enum.Material.CorrodedMetal },
		Trim = { Color3.fromRGB(165, 150, 110), Enum.Material.Fabric },
		Dark = { Color3.fromRGB(40, 42, 38), Enum.Material.Metal },
		Glow = { Color3.fromRGB(255, 70, 60), Enum.Material.Neon },
	}) then
		box(b.Folder, Vector3.new(18, 7, 10), p + Vector3.new(0, 3.5, 0), Color3.fromRGB(95, 105, 75), Enum.Material.Concrete)
		box(b.Folder, Vector3.new(19, 1, 11), p + Vector3.new(0, 7.5, 0), Color3.fromRGB(70, 80, 55), Enum.Material.Metal)
		box(b.Folder, Vector3.new(4, 5, 0.4), p + Vector3.new(0, 2.5, -5.1), Color3.fromRGB(40, 40, 40))
		cylinderUp(b.Folder, 12, 0.4, p + Vector3.new(8, 13, 0), Color3.fromRGB(200, 200, 200), Enum.Material.Metal)
		box(b.Folder, Vector3.new(0.2, 2.5, 4), p + Vector3.new(8, 17.5, 2), Color3.fromRGB(200, 40, 40))
	end

	clearDefenseParts(plot)
	plot.DefenseFolder:ClearAllChildren()
	plot.Soldiers = {}
	plot.TroopTurrets = {}
	for i = 1, data.Upgrades.Soldiers do
		buildSoldier(plot, i, data.Upgrades.Soldiers)
	end
	for i = 1, math.min(data.Upgrades.TroopTurrets, #L.TROOP_TURRET_SPOTS) do
		buildTroopTurret(plot, L.TROOP_TURRET_SPOTS[i])
	end
	if b.Wrecked then
		wreckVisual(b)
	end
end

-- Raid boat: a new ship design every 10 Boat levels (falls back to the single Boat model)
local function buildBoatModel(data, anchorCF, parent)
	local tier = Config.ModelTier(data.Upgrades.Boat, Config.BoatTierLevels, Config.BoatMaxTier)
	local prefix = "Boat_T" .. tier .. "_"
	local model = assembleModel({ prefix .. "Hull", prefix .. "Deck", prefix .. "Super", prefix .. "Gun", prefix .. "Glow" }, anchorCF, parent)
	if model then
		-- boats are 3x bigger; keep them sitting on the same waterline / spot
		model:ScaleTo(model:GetScale() * Config.BoatScale)
		local bb, size = model:GetBoundingBox()
		local shift = Vector3.new(anchorCF.Position.X - bb.Position.X, anchorCF.Position.Y - (bb.Position.Y - size.Y / 2), anchorCF.Position.Z - bb.Position.Z)
		model:PivotTo(model:GetPivot() + shift)
		local future = tier >= 6
		paintBySuffix(model, {
			-- warship grey + wooden decks, then dark gunmetal sci-fi hulls with blue engine glow
			Hull = { future and Color3.fromRGB(55, 58, 66) or Color3.fromRGB(96, 102, 110), Enum.Material.Metal },
			Deck = future and { Color3.fromRGB(40, 42, 48), Enum.Material.DiamondPlate } or { Color3.fromRGB(120, 95, 70), Enum.Material.WoodPlanks },
			Super = { future and Color3.fromRGB(125, 118, 108) or Color3.fromRGB(205, 208, 212), Enum.Material.Metal },
			Gun = { Color3.fromRGB(35, 36, 40), Enum.Material.Metal },
			Glow = { Color3.fromRGB(80, 190, 255), Enum.Material.Neon },
		})
		return model
	end
	return placeModel("Boat", anchorCF, 7.5, parent)
end

local function rebuildDock(plot, data)
	plot.DockFolder:ClearAllChildren()
	local o = plot.Origin
	local edge = Config.IslandSize / 2
	box(plot.DockFolder, Vector3.new(10, 1, edge - 58), o + Vector3.new(0, 0.2, (70 + edge + 12) / 2), Color3.fromRGB(120, 90, 60), Enum.Material.WoodPlanks)
	local boatCFrame = CFrame.new(o + Vector3.new(26, -2.5, edge + 22))
	local docked = buildBoatModel(data, boatCFrame * CFrame.new(0, -1.5, 0), plot.DockFolder)
	if docked then
		-- park the (big) boat alongside the pier, just past the island's edge
		local bb, size = docked:GetBoundingBox()
		local want = o + Vector3.new(8 + size.X / 2, 0, edge + 4 + size.Z / 2)
		docked:PivotTo(docked:GetPivot() + Vector3.new(want.X - bb.Position.X, 0, want.Z - bb.Position.Z))
	end
	if not docked then
		local length = 18 + data.Upgrades.Boat
		box(plot.DockFolder, Vector3.new(7, 3, length), boatCFrame.Position, Color3.fromRGB(90, 95, 100), Enum.Material.Metal)
		box(plot.DockFolder, Vector3.new(5, 3, 5), boatCFrame.Position + Vector3.new(0, 3, 2), Color3.fromRGB(200, 200, 205), Enum.Material.Metal)
	end
	-- RAID pad on the base edge
	local raidPad = box(plot.DockFolder, Vector3.new(8, 0.6, 8), o + L.DOCK_SPOT + Vector3.new(0, 0.3, 0), Color3.fromRGB(60, 160, 255), Enum.Material.Neon)
	makeBillboard(raidPad, "⚔ RAID BY BOAT", UDim2.fromScale(14, 3), Vector3.new(0, 4, 0), Color3.fromRGB(150, 210, 255))
end

local function inCityRing(x, z, practice)
	if practice then
		return true
	end
	return (math.abs(x) > L.CITY_INNER or math.abs(z) > L.CITY_INNER)
		and not (math.abs(x) < 14 and z > 60)
		and (Vector3.new(x, 0, z) - L.DEPOT_SPOT).Magnitude > 24
end

-- Your country: the island under your base, with a city around the edge.
-- City style grows with Country Tier: 1 town, 2 offices, 3 skyscrapers, 4 megacity
local function cityStyle(level)
	return level <= 2 and 1 or (level <= 5 and 2 or (level <= 7 and 3 or 4))
end

-- One piece of a building. Every piece is flattened by nukes and grows back.
local function cityPiece(target, size, cframe, color, material, groundY, extra)
	local props = {
		Anchored = true,
		Size = size,
		CFrame = cframe,
		Color = color,
		Material = material,
		TopSurface = Enum.SurfaceType.Smooth,
		BottomSurface = Enum.SurfaceType.Smooth,
	}
	for key, value in pairs(extra or {}) do
		props[key] = value
	end
	local part = make("Part", props, target.CountryFolder)
	table.insert(target.Buildings, {
		Part = part,
		Size = size,
		Position = cframe.Position,
		Color = color,
		Ground = groundY,
		Cylinder = props.Shape == Enum.PartType.Cylinder,
	})
	return part
end

local function buildCity(target, level, skin, practice)
	target.CountryFolder:ClearAllChildren()
	target.Buildings = {}
	target.Version += 1
	local size = practice and 160 or Config.IslandSize
	target.IslandSize = size
	local origin = target.Origin
	box(target.CountryFolder, Vector3.new(size, 14, size), origin + Vector3.new(0, -7, 0), skin.Ground, skin.Material, { Name = "Island" })

	local style = practice and 2 or cityStyle(level)
	local rng = Random.new(level * 1000 + (practice and 3 or 7))
	local neonSkin = skin.BuildingMaterial == Enum.Material.Neon
	local glass = neonSkin and Color3.fromRGB(30, 20, 60) or Color3.fromRGB(70, 110, 150)
	local accent = neonSkin and skin.Buildings[1] or (skin.Name == "Volcano" and Color3.fromRGB(255, 110, 30) or Color3.fromRGB(120, 220, 255))
	local concreteMat = neonSkin and Enum.Material.SmoothPlastic or skin.BuildingMaterial
	local function wall()
		return skin.Buildings[rng:NextInteger(1, #skin.Buildings)]
	end
	local vertical = CFrame.Angles(0, 0, math.rad(90)) -- turns a cylinder upright

	-- roads: dirt tracks for a town, asphalt with pavements after that
	local half = size / 2
	local roadColor = style == 1 and skin.Ground:Lerp(Color3.fromRGB(90, 70, 50), 0.6) or Color3.fromRGB(45, 47, 52)
	local roadMat = style == 1 and Enum.Material.Ground or Enum.Material.Asphalt
	for _, c in ipairs(practice and { -26, 26 } or { -L.ROAD, L.ROAD }) do
		box(target.CountryFolder, Vector3.new(size - 4, 0.3, 3.4), origin + Vector3.new(0, 0.15, c), roadColor, roadMat, { CanCollide = false })
		box(target.CountryFolder, Vector3.new(3.4, 0.3, size - 4), origin + Vector3.new(c, 0.15, 0), roadColor, roadMat, { CanCollide = false })
		if style >= 2 then
			for _, side in ipairs({ -2.2, 2.2 }) do
				box(target.CountryFolder, Vector3.new(size - 4, 0.4, 0.8), origin + Vector3.new(0, 0.2, c + side), Color3.fromRGB(170, 170, 165), Enum.Material.Concrete, { CanCollide = false })
				box(target.CountryFolder, Vector3.new(0.8, 0.4, size - 4), origin + Vector3.new(c + side, 0.2, 0), Color3.fromRGB(170, 170, 165), Enum.Material.Concrete, { CanCollide = false })
			end
		end
	end

	local fill = practice and 0.8 or math.min(0.95, 0.45 + level * 0.06)
	local spacing = 15
	local cityModels = ReplicatedStorage:FindFirstChild("Models") and ReplicatedStorage.Models:FindFirstChild("City_House_Body", true)
	local variants = ({ { "House", "Cottage", "Shop" }, { "Office", "OfficeB", "Shop" }, { "TowerRound", "TowerStep", "OfficeB" }, { "Spire", "Twin", "TowerRound" } })[style]
	for gx = -half + 7.5, half - 7.5, spacing do
		for gz = -half + 7.5, half - 7.5, spacing do
			if inCityRing(gx, gz, practice) and math.abs(math.abs(gx) - L.ROAD) > 4 and math.abs(math.abs(gz) - L.ROAD) > 4 and rng:NextNumber() < fill then
				local base = origin + Vector3.new(gx + rng:NextNumber(-1, 1), 0, gz + rng:NextNumber(-1, 1))
				local g = base.Y
				local w = rng:NextNumber(6.5, 9.5)
				local first = #target.Buildings + 1
				if cityModels and rng:NextNumber() > 0.15 then
					-- Blender building (already player-sized)
					local id = variants[rng:NextInteger(1, #variants)]
					local prefix = "City_" .. id .. "_"
					local yaw = CFrame.Angles(0, math.rad(rng:NextInteger(0, 3) * 90), 0)
					local model = assembleModel({ prefix .. "Body", prefix .. "Glass", prefix .. "Trim", prefix .. "Dark", prefix .. "Glow" }, CFrame.new(base) * yaw, target.CountryFolder, "bottom")
					if model then
						paintBySuffix(model, {
							Body = { wall(), concreteMat },
							Glass = { glass, Enum.Material.Glass },
							Trim = { style == 1 and Color3.fromRGB(150, 70, 55) or Color3.fromRGB(120, 120, 125), style == 1 and Enum.Material.Slate or Enum.Material.Metal },
							Dark = { Color3.fromRGB(60, 50, 45), Enum.Material.Wood },
							Glow = { style == 1 and Color3.fromRGB(255, 210, 120) or accent, Enum.Material.Neon },
						})
						for _, part in ipairs(model:GetDescendants()) do
							if part:IsA("BasePart") then
								table.insert(target.Buildings, { Part = part, Size = part.Size, Position = part.Position, Color = part.Color, Ground = g })
							end
						end
						continue
					end
				end
				if style == 1 then
					if rng:NextNumber() < 0.3 then
						-- trees
						for _ = 1, 3 do
							local t = base + Vector3.new(rng:NextNumber(-3.5, 3.5), 0, rng:NextNumber(-3.5, 3.5))
							cityPiece(target, Vector3.new(0.6, 2, 0.6), CFrame.new(t + Vector3.new(0, 1, 0)), Color3.fromRGB(100, 70, 45), Enum.Material.Wood, g)
							cityPiece(target, Vector3.one * rng:NextNumber(2.4, 3.4), CFrame.new(t + Vector3.new(0, 3, 0)), Color3.fromRGB(70, 140, 60), Enum.Material.Grass, g, { Shape = Enum.PartType.Ball })
						end
					else
						-- house: walls, roof slab, chimney
						local h = rng:NextNumber(3.5, 5 + level)
						local yaw = CFrame.Angles(0, math.rad(rng:NextInteger(0, 3) * 90), 0)
						cityPiece(target, Vector3.new(w * 0.8, h, w * 0.65), CFrame.new(base + Vector3.new(0, h / 2, 0)) * yaw, wall(), concreteMat, g)
						cityPiece(target, Vector3.new(w * 0.9, 0.8, w * 0.75), CFrame.new(base + Vector3.new(0, h + 0.4, 0)) * yaw, Color3.fromRGB(150, 70, 55), Enum.Material.Slate, g)
						cityPiece(target, Vector3.new(0.8, 1.6, 0.8), CFrame.new(base + Vector3.new(w * 0.2, h + 1.2, 0)) * yaw, Color3.fromRGB(110, 100, 95), Enum.Material.Brick, g)
					end
				elseif style == 2 then
					if rng:NextNumber() < 0.15 then
						-- small park
						cityPiece(target, Vector3.new(w, 0.4, w), CFrame.new(base + Vector3.new(0, 0.2, 0)), Color3.fromRGB(80, 150, 70), Enum.Material.Grass, g)
						cityPiece(target, Vector3.one * 3, CFrame.new(base + Vector3.new(0, 2.5, 0)), Color3.fromRGB(70, 140, 60), Enum.Material.Grass, g, { Shape = Enum.PartType.Ball })
					else
						-- office block: concrete core, glass faces, roof
						local h = rng:NextNumber(10, 18 + level * 4)
						cityPiece(target, Vector3.new(w, h, w), CFrame.new(base + Vector3.new(0, h / 2, 0)), wall(), concreteMat, g)
						cityPiece(target, Vector3.new(w + 0.2, h * 0.8, w * 0.7), CFrame.new(base + Vector3.new(0, h * 0.5, 0)), glass, Enum.Material.Glass, g, { Reflectance = 0.15 })
						cityPiece(target, Vector3.new(w * 0.7, h * 0.8, w + 0.2), CFrame.new(base + Vector3.new(0, h * 0.5, 0)), glass, Enum.Material.Glass, g, { Reflectance = 0.15 })
						cityPiece(target, Vector3.new(w * 0.5, 1.2, w * 0.5), CFrame.new(base + Vector3.new(0, h + 0.6, 0)), Color3.fromRGB(120, 120, 125), Enum.Material.Metal, g)
					end
				elseif style == 3 then
					if rng:NextNumber() < 0.35 then
						-- round glass tower
						local h = rng:NextNumber(28, 40 + level * 4)
						cityPiece(target, Vector3.new(h, w, w), CFrame.new(base + Vector3.new(0, h / 2, 0)) * vertical, glass, Enum.Material.Glass, g, { Shape = Enum.PartType.Cylinder, Reflectance = 0.25 })
						cityPiece(target, Vector3.new(1.2, w + 0.4, w + 0.4), CFrame.new(base + Vector3.new(0, h * 0.66, 0)) * vertical, wall(), concreteMat, g, { Shape = Enum.PartType.Cylinder })
						cityPiece(target, Vector3.new(1.2, w + 0.4, w + 0.4), CFrame.new(base + Vector3.new(0, h, 0)) * vertical, wall(), concreteMat, g, { Shape = Enum.PartType.Cylinder })
					else
						-- stepped skyscraper: three shrinking glass blocks with concrete ledges
						local y = 0
						local ww = w
						for step = 1, 3 do
							local h = rng:NextNumber(10, 14 + level * 2) * (step == 1 and 1.4 or 1)
							cityPiece(target, Vector3.new(ww, h, ww), CFrame.new(base + Vector3.new(0, y + h / 2, 0)), glass, Enum.Material.Glass, g, { Reflectance = 0.2 })
							cityPiece(target, Vector3.new(ww + 0.6, 0.8, ww + 0.6), CFrame.new(base + Vector3.new(0, y + h, 0)), wall(), concreteMat, g)
							y += h + 0.8
							ww *= 0.72
						end
					end
				else
					-- megacity: tapering spires with neon rings, antennae and sky-bridges
					local h = rng:NextNumber(45, 60 + level * 6)
					local segments = 4
					local y = 0
					local d = w
					for seg = 1, segments do
						local sh = h / segments
						local round = (seg % 2 == 0) or rng:NextNumber() < 0.3
						if round then
							cityPiece(target, Vector3.new(sh, d, d), CFrame.new(base + Vector3.new(0, y + sh / 2, 0)) * vertical, glass, Enum.Material.Glass, g, { Shape = Enum.PartType.Cylinder, Reflectance = 0.3 })
						else
							cityPiece(target, Vector3.new(d, sh, d), CFrame.new(base + Vector3.new(0, y + sh / 2, 0)) * CFrame.Angles(0, math.rad(45 * (seg % 2)), 0), glass, Enum.Material.Glass, g, { Reflectance = 0.3 })
						end
						cityPiece(target, Vector3.new(0.6, d + 0.6, d + 0.6), CFrame.new(base + Vector3.new(0, y + sh, 0)) * vertical, accent, Enum.Material.Neon, g, { Shape = Enum.PartType.Cylinder })
						y += sh
						d *= 0.8
					end
					cityPiece(target, Vector3.new(0.4, 8, 0.4), CFrame.new(base + Vector3.new(0, y + 4, 0)), accent, Enum.Material.Neon, g)
					if rng:NextNumber() < 0.25 then
						local dir = math.abs(gx) > math.abs(gz) and Vector3.new(0, 0, spacing) or Vector3.new(spacing, 0, 0)
						cityPiece(target, Vector3.new(dir.X ~= 0 and spacing or 2, 1.6, dir.Z ~= 0 and spacing or 2), CFrame.new(base + dir / 2 + Vector3.new(0, h * 0.45, 0)), wall(), concreteMat, g)
					end
				end
				-- Miniature city: no building is taller than a player. Tall ones are squashed
				-- down and slimmed (but not too thin), keeping their shape.
				local top = 0
				for k = first, #target.Buildings do
					local b = target.Buildings[k]
					local height = b.Cylinder and b.Size.X or b.Size.Y
					top = math.max(top, b.Position.Y - g + height / 2)
				end
				if top > L.CITY_MAX_HEIGHT then
					local fh = L.CITY_MAX_HEIGHT / top
					local fw = math.max(fh, 0.35)
					for k = first, #target.Buildings do
						local b = target.Buildings[k]
						local rel = b.Position - base
						local size = b.Cylinder and Vector3.new(b.Size.X * fh, b.Size.Y * fw, b.Size.Z * fw)
							or (b.Part.Shape == Enum.PartType.Ball and b.Size * fw)
							or Vector3.new(b.Size.X * fw, b.Size.Y * fh, b.Size.Z * fw)
						local position = base + Vector3.new(rel.X * fw, rel.Y * fh, rel.Z * fw)
						b.Part.Size = size
						b.Part.CFrame = b.Part.CFrame.Rotation + position
						b.Size = size
						b.Position = position
					end
				end
			end
		end
	end
end

-- A random spot in someone's city (where nukes land)
local function cityPoint(target)
	local half = (target.IslandSize or Config.IslandSize) / 2 - 10
	for _ = 1, 40 do
		local x = (math.random() * 2 - 1) * half
		local z = (math.random() * 2 - 1) * half
		if inCityRing(x, z, target.Practice) then
			return target.Origin + Vector3.new(x, 0, z)
		end
	end
	return target.Origin + Vector3.new(0, 0, -95)
end

-- Where a player's nuke lands on a target: the spot they aimed at (plus a little
-- scatter for extra nukes in a salvo), or a random spot in the city.
function L.aimPoint(player, target, scatter) -- on L to stay under the 200-local limit
	local plot = playerPlot[player]
	local key = target.Practice and 0 or (target.Owner and target.Owner.UserId)
	local offset = plot and plot.Aim and key and plot.Aim[key]
	if not offset then
		return cityPoint(target)
	end
	local half = (target.IslandSize or Config.IslandSize) / 2 - 4
	local jitter = scatter and Vector3.new((math.random() - 0.5) * scatter, 0, (math.random() - 0.5) * scatter) or Vector3.zero
	local p = offset + jitter
	return target.Origin + Vector3.new(math.clamp(p.X, -half, half), 0, math.clamp(p.Z, -half, half))
end

local function buildCountry(plot, data)
	local skin = Config.CountrySkins[data.EquippedCountry] or Config.CountrySkins.Grassland
	local floor = Config.Floors[data.EquippedFloor or "Default"]
	if floor and floor.Ground then
		skin = table.clone(skin)
		skin.Ground = floor.Ground
		skin.Material = floor.Material
	end
	buildCity(plot, data.Upgrades.CountrySize, skin, false)
end

-- Practice island for when nobody else is on the server
local practicePlot = {
	Practice = true,
	Owner = nil,
	Origin = Vector3.new(0, 0, 0), -- centre of the ring
	B = {},
	Buildings = {},
	Turrets = {},
	Version = 0,
	ShieldUntil = 0,
}
R.PracticePlot = practicePlot -- buildState (defined earlier) reads it from here
practicePlot.Folder = make("Folder", { Name = "PracticeIsland" }, workspace)
practicePlot.CountryFolder = practicePlot.Folder
buildCity(practicePlot, 3, Config.CountrySkins.Desert, true)
do
	local label = anchorPart(practicePlot.Origin + Vector3.new(0, 60, 0), worldFolder)
	local gui = makeBillboard(label, "PRACTICE ISLAND", UDim2.fromScale(50, 10), Vector3.zero, Color3.fromRGB(255, 220, 120))
	gui.MaxDistance = 3000
end

---------------------------------------------------------------------------
-- Upgrade pads (step on green = cash, purple = gems)
---------------------------------------------------------------------------
local buyUpgrade -- defined below

updatePadLabels = function(plot, data)
	for id, label in pairs(plot.PadLabels) do
		local info = Config.Upgrades[id]
		local level = data.Upgrades[id]
		local max = Config.UpgradeMax(id, data)
		local cap = max
		if id == "AATurrets" then
			cap = math.min(cap, Config.MaxAATurrets(data.Rank))
		end
		if level >= max then
			label.Text = string.format("%s\nMAX", info.Name)
		elseif level >= cap then
			label.Text = string.format("%s  Lv %d\nRank up to unlock more", info.Name, level)
		elseif id == "Reactor" then
			local now = Config.ReactorPerSecond(data)
			local nextData = { Upgrades = { Reactor = level + 1 }, Rebirths = data.Rebirths, FactionId = data.FactionId }
			local gain = Config.ReactorPerSecond(nextData) - now
			label.Text = string.format(
				"Reactor  Lv %d/%d  (+$%s/s)\n$%s  |  R$%d",
				level,
				max,
				Config.Format(gain),
				Config.Format(Config.UpgradeCost(id, level, data)),
				Config.RobuxUpgradePrice("Upgrade", id, level)
			)
		else
			label.Text = string.format(
				"%s  Lv %d\n$%s  |  R$%d",
				info.Name,
				level,
				Config.Format(Config.UpgradeCost(id, level, data)),
				Config.RobuxUpgradePrice("Upgrade", id, level)
			)
		end
	end
	for _, building in pairs(plot.B) do
		updateBuildingLabel(plot, building)
	end
	for id, prompts in pairs(plot.PadPrompts or {}) do
		local level = data.Upgrades[id]
		local maxed = level >= Config.UpgradeMax(id, data)
		prompts.Cash.ActionText = maxed and "MAX" or ("Upgrade  $" .. Config.Format(Config.UpgradeCost(id, level, data)))
		prompts.Cash.ObjectText = Config.Upgrades[id].Name .. "  Lv " .. level
		prompts.RobuxLabel.Text = maxed and "MAX" or ("R$" .. Config.RobuxUpgradePrice("Upgrade", id, level) .. " (click)")
	end
	for id, prompt in pairs(plot.DepotPrompts or {}) do
		prompt.ObjectText = "x" .. (data.Specials[id] or 0)
	end
end

local promptRobuxUpgrade -- defined below

local function buildUpgradePads(plot)
	plot.PadLabels = {}
	plot.PadPrompts = {}
	for buildingId, upgradeIds in pairs(Config.BuildingUpgrades) do
		local anchor = L.PAD_ANCHORS[buildingId]
		for i, id in ipairs(upgradeIds) do
			local base = L.at(plot, buildingId, anchor) + Vector3.new((i - 1) * 13, 0, 0)
			local station = box(plot.Folder, Vector3.new(6, 2.5, 6), base + Vector3.new(3, 1.25, 0), Color3.fromRGB(55, 58, 66), Enum.Material.DiamondPlate)
			box(plot.Folder, Vector3.new(2.5, 0.2, 2.5), base + Vector3.new(3, 2.6, 0), Color3.fromRGB(90, 220, 120), Enum.Material.Neon, { CanCollide = false })
			-- Halo-style requisition terminal (Blender) standing on the station
			local terminal = assembleModel({ "Terminal_Body", "Terminal_Trim", "Terminal_Dark", "Terminal_Glow" }, CFrame.new(base + Vector3.new(3, 0, 0)), plot.Folder, "bottom")
			if terminal then
				paintBySuffix(terminal, {
					Body = { Color3.fromRGB(205, 208, 212), Enum.Material.Metal },
					Trim = { Color3.fromRGB(70, 74, 80), Enum.Material.Metal },
					Dark = { Color3.fromRGB(35, 37, 42), Enum.Material.Metal },
					Glow = { Color3.fromRGB(255, 200, 40), Enum.Material.Neon },
				})
				station.Transparency = 1
				for _, child in ipairs(plot.Folder:GetChildren()) do
					if child:IsA("BasePart") and child.Material == Enum.Material.Neon and (child.Position - (base + Vector3.new(3, 2.6, 0))).Magnitude < 0.1 then
						child.Transparency = 1
					end
				end
			end
			local prompts = {}
			-- Robux option: a purple button you click with the mouse
			local robuxButton = box(plot.Folder, Vector3.new(4, 1.2, 4), base + Vector3.new(9, 0.6, 0), Color3.fromRGB(0, 170, 90), Enum.Material.Neon)
			local _, robuxLabel = makeBillboard(robuxButton, "R$", UDim2.fromScale(6, 2), Vector3.new(0, 2.5, 0), Color3.fromRGB(120, 255, 170))
			robuxLabel.Parent.MaxDistance = 60
			local clicker = make("ClickDetector", { MaxActivationDistance = 40 }, robuxButton)
			clicker.MouseClick:Connect(function(who)
				if who ~= plot.Owner then
					fire(R.Notify, who, "That's not your base.")
					return
				end
				local ok, message = promptRobuxUpgrade(who, "Upgrade", id)
				if not ok and message then
					fire(R.Notify, who, message)
				end
			end)
			prompts.RobuxLabel = robuxLabel
			for _, info in ipairs({
				{ Currency = "Cash", Key = Enum.KeyCode.E, Offset = Vector2.new(0, 0) },
			}) do
				local prompt = make("ProximityPrompt", {
					ActionText = "Upgrade",
					ObjectText = Config.Upgrades[id].Name,
					KeyboardKeyCode = info.Key,
					GamepadKeyCode = info.Currency == "Cash" and Enum.KeyCode.ButtonX or Enum.KeyCode.ButtonY,
					HoldDuration = 0,
					MaxActivationDistance = 9,
					RequiresLineOfSight = false,
					UIOffset = info.Offset,
				}, station)
				prompt.Triggered:Connect(function(who)
					if who ~= plot.Owner then
						fire(R.Notify, who, "That's not your base.")
						return
					end
					local ok, message = buyUpgrade(who, id, info.Currency)
					if not ok and message then
						fire(R.Notify, who, message)
					end
				end)
				prompts[info.Currency] = prompt
			end
			plot.PadPrompts[id] = prompts
			local labelAnchor = anchorPart(base + Vector3.new(3, 6, 0), plot.Folder)
			local _, label = makeBillboard(labelAnchor, "", UDim2.fromScale(12, 3), Vector3.zero, Color3.new(1, 1, 1))
			label.Parent.MaxDistance = 60
			plot.PadLabels[id] = label
		end
	end
end

local function rebuildDepot(plot, data)
	local b = plot.B.Depot
	b.Folder:ClearAllChildren()
	b.Saved = {}
	local p = L.at(plot, "Depot", L.DEPOT_SPOT)
	if L.buildingModel("Depot", p, b.Folder, {
		Body = { Color3.fromRGB(60, 62, 70), Enum.Material.DiamondPlate },
		Trim = { Color3.fromRGB(230, 180, 40), Enum.Material.Metal },
		Dark = { Color3.fromRGB(35, 36, 42), Enum.Material.Metal },
		Glow = { Color3.fromRGB(255, 120, 40), Enum.Material.Neon },
	}) then
		if b.Wrecked then
			wreckVisual(b)
		end
		return
	end
	box(b.Folder, Vector3.new(40, 1, 16), p + Vector3.new(0, 0.5, 0), Color3.fromRGB(45, 45, 52), Enum.Material.DiamondPlate)
	local colors = { Airstrike = Color3.fromRGB(230, 120, 40), Barrage = Color3.fromRGB(230, 70, 40), Hannibal = Color3.fromRGB(160, 50, 220) }
	for id, x in pairs(L.DEPOT_WEAPONS) do
		box(b.Folder, Vector3.new(6, 4, 6), p + Vector3.new(x, 3, 0), Color3.fromRGB(70, 72, 80), Enum.Material.Metal)
		box(b.Folder, Vector3.new(4, 0.6, 4), p + Vector3.new(x, 5.3, 0), colors[id], Enum.Material.Neon, { CanCollide = false })
	end
	if b.Wrecked then
		wreckVisual(b)
	end
end

---------------------------------------------------------------------------
-- Island expansions: extra round islands joined to yours by a bridge
---------------------------------------------------------------------------
function L.expansionCenters(plot, count)
	local out = Vector3.new(plot.Origin.X, 0, plot.Origin.Z)
	out = out.Magnitude > 1 and out.Unit or Vector3.new(1, 0, 0)
	local side = Vector3.new(-out.Z, 0, out.X)
	local dirs = { out, side, -side }
	local list = {}
	for i = 1, math.min(count, #dirs) do
		table.insert(list, { Center = plot.Origin + dirs[i] * Config.ExpansionDistance, Dir = dirs[i] })
	end
	return list
end

-- Airbase (home of the Air Wing): runway, Quonset hangar, control tower, parked jets
function L.parkedJet(cframe, parent)
	for _, skinId in ipairs(Config.JetSkinOrder) do
		if skinId ~= "Classic" then
			local model = assembleModel({ "Jet_" .. skinId .. "_Body", "Jet_" .. skinId .. "_Trim", "Jet_" .. skinId .. "_Dark", "Jet_" .. skinId .. "_Glow" }, cframe, parent, "bottom")
			if model then
				local _, size = model:GetBoundingBox()
				local longest = math.max(size.X, size.Z, 0.1)
				model:ScaleTo(model:GetScale() * 18 / longest)
				model:PivotTo(cframe)
				local skin = Config.JetSkins[skinId]
				paintBySuffix(model, {
					Body = { skin.Body, Enum.Material.Metal },
					Trim = { skin.Trail, Enum.Material.Metal },
				})
				return model
			end
		end
	end
	-- fallback: simple part jet
	local grey, dark = Color3.fromRGB(110, 118, 112), Color3.fromRGB(80, 86, 82)
	make("Part", { Anchored = true, Size = Vector3.new(3, 2.5, 16), CFrame = cframe * CFrame.new(0, 1.6, 0), Color = grey, Material = Enum.Material.Metal }, parent)
	make("Part", { Anchored = true, Size = Vector3.new(18, 0.6, 5), CFrame = cframe * CFrame.new(0, 1.4, 1), Color = dark, Material = Enum.Material.Metal }, parent)
	make("Part", { Anchored = true, Size = Vector3.new(0.6, 4, 3), CFrame = cframe * CFrame.new(0, 3.6, 6.5), Color = dark, Material = Enum.Material.Metal }, parent)
	return nil
end

function L.buildAirbase(plot)
	local old = plot.Folder:FindFirstChild("Airbase")
	if old then
		old:Destroy()
	end
	local folder = make("Folder", { Name = "Airbase" }, plot.Folder)
	local o = plot.Origin
	local function at(x, y, z)
		return o + Vector3.new(x, y, z)
	end
	local asphalt, white, yellow = Color3.fromRGB(36, 38, 42), Color3.fromRGB(235, 235, 235), Color3.fromRGB(240, 190, 40)
	local concrete, metal = Color3.fromRGB(150, 150, 146), Color3.fromRGB(120, 126, 120)
	-- runway (north-south)
	box(folder, Vector3.new(18, 0.4, 164), at(-96, 0.2, 20), asphalt, Enum.Material.Asphalt)
	for z = -48, 88, 14 do
		box(folder, Vector3.new(0.8, 0.42, 7), at(-96, 0.22, z), white, Enum.Material.SmoothPlastic, { CanCollide = false })
	end
	for _, z in ipairs({ -58, 98 }) do
		for x = -103, -89, 2.4 do
			box(folder, Vector3.new(1.2, 0.42, 4), at(x, 0.22, z), white, Enum.Material.SmoothPlastic, { CanCollide = false })
		end
	end
	for z = -60, 100, 10 do
		for _, x in ipairs({ -105.4, -86.6 }) do
			box(folder, Vector3.new(0.6, 0.6, 0.6), at(x, 0.5, z), z % 20 == 0 and yellow or Color3.fromRGB(90, 200, 255), Enum.Material.Neon, { CanCollide = false })
		end
	end
	-- apron / taxiway to the hangar
	box(folder, Vector3.new(26, 0.3, 30), at(-74, 0.15, 76), concrete, Enum.Material.Concrete)
	box(folder, Vector3.new(14, 0.32, 0.5), at(-80, 0.17, 76), yellow, Enum.Material.SmoothPlastic, { CanCollide = false })
	-- Quonset hangar: arched roof over the apron, open towards the runway (west)
	local r = 13
	for i = 0, 6 do
		local theta = (i + 0.5) * math.pi / 7
		local pos = at(-74, r * math.sin(theta), 76 + r * math.cos(theta))
		make("Part", {
			Anchored = true,
			Size = Vector3.new(22, 0.8, 2 * r * math.sin(math.pi / 14) + 0.3),
			CFrame = CFrame.new(pos) * CFrame.Angles(math.pi / 2 - theta, 0, 0),
			Color = metal,
			Material = Enum.Material.DiamondPlate,
		}, folder)
	end
	for y = 1, 11, 2 do
		local width = 2 * math.sqrt(r * r - y * y)
		box(folder, Vector3.new(0.8, 2, width), at(-63.4, y, 76), Color3.fromRGB(100, 104, 100), Enum.Material.Metal)
	end
	-- glowing door frame + sign
	for i = 0, 8 do
		local theta = i / 8 * math.pi
		box(folder, Vector3.new(0.5, 0.5, 0.5), at(-85.2, r * math.sin(theta), 76 + r * math.cos(theta)), Color3.fromRGB(90, 200, 255), Enum.Material.Neon, { CanCollide = false })
	end
	local sign = anchorPart(at(-74, 17, 76), folder)
	local _, signLabel = makeBillboard(sign, "✈ AIRBASE", UDim2.fromScale(14, 3), Vector3.zero, Color3.fromRGB(120, 210, 255))
	signLabel.Parent.MaxDistance = 300
	-- control tower
	box(folder, Vector3.new(4, 16, 4), at(-76, 8, 100), concrete, Enum.Material.Concrete)
	box(folder, Vector3.new(9, 4, 9), at(-76, 18, 100), Color3.fromRGB(110, 170, 210), Enum.Material.Glass, { Transparency = 0.35 })
	box(folder, Vector3.new(10, 0.8, 10), at(-76, 20.4, 100), Color3.fromRGB(70, 72, 76), Enum.Material.Metal)
	box(folder, Vector3.new(0.4, 5, 0.4), at(-76, 23.3, 100), metal, Enum.Material.Metal)
	box(folder, Vector3.new(0.8, 0.8, 0.8), at(-76, 26, 100), Color3.fromRGB(255, 50, 50), Enum.Material.Neon, { CanCollide = false })
	-- parked jets: one in the hangar, one waiting at the end of the runway
	L.parkedJet(CFrame.lookAt(at(-74, 0.3, 76), at(-90, 0.3, 76)), folder)
	L.parkedJet(CFrame.lookAt(at(-96, 0.4, -40), at(-96, 0.4, 0)), folder)
	plot.AirbaseFolder = folder
end

-- an Air Wing jet takes off down the runway (just for show)
function L.runwayTakeoff(plot)
	if not plot or not plot.AirbaseFolder or not plot.AirbaseFolder.Parent then
		return
	end
	local o = plot.Origin
	local from = o + Vector3.new(-96, 2.5, -50)
	local jet = L.makeJet(CFrame.lookAt(from, from + Vector3.new(0, 0, 1)), nil)
	local start = os.clock()
	while jet.Parent do
		local t = os.clock() - start
		if t > 3.5 then
			jet:Destroy()
			break
		end
		local z = -50 + 10 * t * t * 4
		local y = 2.5 + math.max(0, t - 1.4) ^ 2 * 18
		local pos = o + Vector3.new(-96, y, z)
		jet.CFrame = CFrame.lookAt(pos, pos + Vector3.new(0, math.max(0, t - 1.4) * 0.5, 1))
		RunService.Heartbeat:Wait()
	end
end

function L.buildExpansions(plot, data)
	if plot.ExpansionFolder then
		plot.ExpansionFolder:Destroy()
	end
	plot.ExpansionFolder = make("Folder", { Name = "Expansions" }, plot.Folder)
	plot.Expansions = L.expansionCenters(plot, data.Upgrades.Expansion or 0)
	local skin = Config.CountrySkins[data.EquippedCountry] or Config.CountrySkins.Grassland
	local floor = Config.Floors[data.EquippedFloor or "Default"]
	local ground = floor and floor.Ground or skin.Ground
	local material = floor and floor.Material or skin.Material
	local radius = Config.ExpansionRadius
	for i, info in ipairs(plot.Expansions) do
		local c = info.Center
		cylinderUp(plot.ExpansionFolder, 14, radius * 2, c + Vector3.new(0, -7, 0), ground, material)
		cylinderUp(plot.ExpansionFolder, 0.4, radius * 2 - 16, c + Vector3.new(0, 0.2, 0), Color3.fromRGB(75, 85, 78), Enum.Material.Concrete)
		-- bridge from your island's edge
		local startPoint = plot.Origin + info.Dir * (Config.IslandSize / 2 - 2)
		local endPoint = c - info.Dir * (radius - 2)
		local length = (endPoint - startPoint).Magnitude
		make("Part", {
			Anchored = true,
			Size = Vector3.new(14, 1, length),
			CFrame = CFrame.lookAt((startPoint + endPoint) / 2, endPoint) + Vector3.new(0, -0.5, 0),
			Color = Color3.fromRGB(120, 90, 60),
			Material = Enum.Material.WoodPlanks,
		}, plot.ExpansionFolder)
		local sign = anchorPart(c + Vector3.new(0, 14, 0), plot.ExpansionFolder)
		local _, label = makeBillboard(sign, "Island " .. (i + 1), UDim2.fromScale(14, 3))
		label.Parent.MaxDistance = 400
	end
end

-- Which building each upgrade belongs to, so buying the first level of an
-- upgrade raises the building it lives on.
L.UPGRADE_BUILDING = {}
for building, upgrades in pairs(Config.BuildingUpgrades) do
	for _, upgrade in ipairs(upgrades) do
		L.UPGRADE_BUILDING[upgrade] = building
	end
end

-- Put up a building that wasn't on the island before. Returns true if it built one.
function L.raiseBuilding(plot, data, player, id)
	if not id or plot.B[id] or not L.buildingUnlocked(id, data) then
		return false
	end
	if id == "Airbase" then
		L.buildAirbase(plot)
		return true
	end
	local spec = L.BUILD_SPEC[id]
	if not spec then
		return false
	end
	makeBuilding(plot, id, L[spec[1]] + L.off(plot, id), spec[2])
	L.addMovePrompt(plot, player, id)
	return true
end

---------------------------------------------------------------------------
-- The whole plot
---------------------------------------------------------------------------
-- the leaderboards at island spot `index` follow the island: shown while it exists
L.lbSpots = {}
L.lbIsland = {}
function L.showIslandBoards(index, islandFolder)
	L.lbIsland[index] = islandFolder
	local spot = L.lbSpots[index]
	if spot then
		spot.Folder.Parent = islandFolder and spot.Parent or nil
	end
end

local function buildPlot(player, index, data)
	local o = plotOrigin(index)
	local folder = make("Folder", { Name = "Plot_" .. player.Name }, plotsFolder)
	L.showIslandBoards(index, folder)
	folder.Destroying:Connect(function()
		if L.lbIsland[index] == folder then
			L.showIslandBoards(index, nil)
		end
	end)
	local plot = {
		Index = index,
		Owner = player,
		Origin = o,
		Folder = folder,
		DefenseFolder = make("Folder", { Name = "Defenses" }, folder),
		DockFolder = make("Folder", { Name = "Dock" }, folder),
		CountryFolder = make("Folder", { Name = "Country" }, folder),
		CountryCenter = o,
		IslandSize = Config.IslandSize,
		SpawnCFrame = CFrame.lookAt(o + L.SPAWN_SPOT, o + L.SPAWN_SPOT + Vector3.new(0, 0, -10)),
		B = {},
		Buildings = {},
		Pads = {},
		Turrets = {},
		Soldiers = {},
		TroopTurrets = {},
		Raider = nil,
		RaidEndsAt = 0,
		Plundered = {},
		Version = 0,
		NextLaunch = 0,
		SpecialReadyAt = 0,
		ShieldUntil = now() + Config.JoinShield,
		LockReadyAt = 0,
		TargetUserId = 0,
		Off = {},
	}
	for id, v in pairs(data.Layout or {}) do
		if L.MOVABLE[id] and type(v) == "table" and type(v.X) == "number" and type(v.Z) == "number" then
			plot.Off[id] = Vector3.new(v.X, 0, v.Z)
		end
	end

	box(folder, Vector3.new(L.BASE_HALF * 2, 0.4, L.BASE_HALF * 2), o + Vector3.new(0, 0, 0), Color3.fromRGB(75, 85, 78), Enum.Material.Concrete, { Name = "BasePad" })

	plot.Shield = make("Part", {
		Name = "ShieldBubble",
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		CastShadow = false,
		Shape = Enum.PartType.Ball,
		Size = Vector3.one * (Config.IslandSize + 60),
		Position = o,
		Color = Color3.fromRGB(90, 170, 255),
		Material = Enum.Material.ForceField,
		Transparency = 1,
	}, folder)

	local signPart = anchorPart(L.at(plot, "Launch", L.LAUNCH_SPOT) + Vector3.new(0, 30, 0), folder)
	local _, signLabel = makeBillboard(signPart, player.DisplayName .. "'s Base", UDim2.fromScale(30, 6))
	signLabel.Parent.MaxDistance = 2000
	plot.SignLabel = signLabel

	makeBuilding(plot, "Launch", L.LAUNCH_SPOT + L.off(plot, "Launch"), 12)
	makeBuilding(plot, "Bank", L.BANK_SPOT + L.off(plot, "Bank"), 18)
	makeBuilding(plot, "Depot", L.DEPOT_SPOT + L.off(plot, "Depot"), 14)
	for id, spec in pairs(L.BUILD_SPEC) do
		if L.buildingUnlocked(id, data) then
			makeBuilding(plot, id, L[spec[1]] + L.off(plot, id), spec[2])
		end
	end
	L.buildExpansions(plot, data)
	if L.buildingUnlocked("Airbase", data) then
		L.buildAirbase(plot)
	end

	-- Move prompts: walk up to one of your buildings and press T to move it
	for id in pairs(L.MOVABLE) do
		L.addMovePrompt(plot, player, id)
	end

	-- Weapons Depot: fire special weapons from here
	plot.DepotPrompts = {}
	for id, x in pairs(L.DEPOT_WEAPONS) do
		local holder = anchorPart(L.at(plot, "Depot", L.DEPOT_SPOT) + Vector3.new(x, 4, 0), folder)
		plot.DepotPrompts[id] = make("ProximityPrompt", {
			ActionText = "Fire " .. Config.Specials[id].Name,
			ObjectText = "x0",
			HoldDuration = 0,
			MaxActivationDistance = 12,
			RequiresLineOfSight = false,
		}, holder)
	end

	-- Launch prompts
	local console = plot.B.Launch.Anchor
	plot.LaunchPrompt = make("ProximityPrompt", {
		ActionText = "Launch Nuke",
		ObjectText = "Launch Control",
		KeyboardKeyCode = Enum.KeyCode.F,
		HoldDuration = 0,
		MaxActivationDistance = 20,
		RequiresLineOfSight = false,
	}, console)
	plot.SkillPrompt = make("ProximityPrompt", {
		ActionText = "Nuke Skill Tree",
		ObjectText = "Launch Control",
		KeyboardKeyCode = Enum.KeyCode.G,
		HoldDuration = 0,
		MaxActivationDistance = 20,
		RequiresLineOfSight = false,
		UIOffset = Vector2.new(0, -60),
	}, console)

	-- Plunder prompts (only active for the raider during a raid)
	plot.PlunderPrompts = {}
	for id in pairs(L.PLUNDER) do
		plot.PlunderPrompts[id] = make("ProximityPrompt", {
			ActionText = "Plunder",
			ObjectText = Config.BuildingNames[id],
			HoldDuration = Config.RaidHoldTime,
			MaxActivationDistance = 50,
			RequiresLineOfSight = false,
			Enabled = false,
			UIOffset = Vector2.new(0, 60),
		}, plot.B[id].Anchor)
	end

	-- Bank collect pad
	local collect = box(folder, Vector3.new(7, 0.4, 7), L.at(plot, "Reactor", L.BANK_COLLECT_SPOT) + Vector3.new(0, 0.2, 0), Color3.fromRGB(255, 200, 60), Enum.Material.Neon, { CanCollide = false })
	makeBillboard(collect, "COLLECT", UDim2.fromScale(8, 2), Vector3.new(0, 3, 0), Color3.fromRGB(255, 220, 120))
	local collectCooldown = 0
	collect.Touched:Connect(function(hit)
		local who = hit.Parent and Players:GetPlayerFromCharacter(hit.Parent)
		if who ~= player or os.clock() < collectCooldown then
			return
		end
		collectCooldown = os.clock() + 1
		if not isWorking(plot, "Reactor") then
			fire(R.Notify, player, "Your Reactor is wrecked! Repair it first.")
			return
		end
		local amount = math.floor(data.BankStored)
		if amount <= 0 then
			return
		end
		data.Cash += amount
		data.BankStored = 0
		progressQuest(player, "Collect")
		fire(R.Notify, player, "Collected $" .. Config.Format(amount) .. " from the Reactor!")
		refresh(player)
	end)

	rebuildLaunch(plot, data)
	rebuildMine(plot, data)
	rebuildReactor(plot, data)
	rebuildBank(plot, data)
	rebuildAirDefense(plot, data)
	rebuildBarracks(plot, data)
	rebuildDock(plot, data)
	rebuildDepot(plot, data)
	buildCountry(plot, data)
	buildUpgradePads(plot)
	updatePadLabels(plot, data)
	return plot
end

local function rebuildAll(plot, data)
	rebuildLaunch(plot, data)
	rebuildMine(plot, data)
	rebuildReactor(plot, data)
	rebuildBank(plot, data)
	rebuildAirDefense(plot, data)
	rebuildBarracks(plot, data)
	rebuildDock(plot, data)
	rebuildDepot(plot, data)
	buildCountry(plot, data)
end

---------------------------------------------------------------------------
-- Effects
---------------------------------------------------------------------------
local function floatingText(position, text, color)
	local part = anchorPart(position, worldFolder)
	local gui, label = makeBillboard(part, text, UDim2.fromScale(30, 7), Vector3.zero, color or Color3.fromRGB(110, 255, 120))
	gui.MaxDistance = 2000
	local info = TweenInfo.new(2, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(gui, info, { StudsOffset = Vector3.new(0, 25, 0) }):Play()
	TweenService:Create(label, info, { TextTransparency = 1, TextStrokeTransparency = 1 }):Play()
	Debris:AddItem(part, 2.2)
end

local function smallBlast(position, size, color)
	local ball = make("Part", {
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		CastShadow = false,
		Shape = Enum.PartType.Ball,
		Size = Vector3.one * 2,
		Position = position,
		Color = color or Color3.fromRGB(255, 170, 60),
		Material = Enum.Material.Neon,
	}, worldFolder)
	TweenService:Create(ball, TweenInfo.new(0.6), { Size = Vector3.one * size, Transparency = 1 }):Play()
	Debris:AddItem(ball, 0.7)
end

local function bigBlast(position, radius, mushroom, skin)
	skin = skin or Config.RocketSkins.Classic
	local explosion = Instance.new("Explosion")
	explosion.Position = position + Vector3.new(0, 4, 0)
	explosion.BlastRadius = radius
	explosion.BlastPressure = 0
	explosion.DestroyJointRadiusPercent = 0
	explosion.ExplosionType = Enum.ExplosionType.NoCraters
	explosion.Parent = workspace

	local flash = make("Part", {
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		CastShadow = false,
		Shape = Enum.PartType.Ball,
		Size = Vector3.new(4, 4, 4),
		Position = position,
		Color = skin.Blast,
		Material = Enum.Material.Neon,
	}, worldFolder)
	TweenService:Create(flash, TweenInfo.new(1.2, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Size = Vector3.one * radius * 2.6,
		Transparency = 1,
	}):Play()
	Debris:AddItem(flash, 1.3)

	if not mushroom then
		return
	end
	local stem = make("Part", {
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		CastShadow = false,
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(4, 10, 10),
		CFrame = CFrame.new(position) * CFrame.Angles(0, 0, math.rad(90)),
		Color = skin.Cloud,
		Transparency = 0.1,
	}, worldFolder)
	local cap = make("Part", {
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		CastShadow = false,
		Shape = Enum.PartType.Ball,
		Size = Vector3.new(10, 10, 10),
		Position = position + Vector3.new(0, 5, 0),
		Color = skin.Blast,
		Material = Enum.Material.Neon,
	}, worldFolder)
	local height = 70 + radius * 0.4
	local rise = TweenInfo.new(1.6, Enum.EasingStyle.Quart, Enum.EasingDirection.Out)
	TweenService:Create(stem, rise, {
		Size = Vector3.new(height, radius * 0.35, radius * 0.35),
		CFrame = CFrame.new(position + Vector3.new(0, height / 2, 0)) * CFrame.Angles(0, 0, math.rad(90)),
	}):Play()
	TweenService:Create(cap, rise, {
		Size = Vector3.one * radius * 1.1,
		Position = position + Vector3.new(0, height, 0),
		Color = skin.Cloud,
	}):Play()
	task.delay(2.2, function()
		local fade = TweenInfo.new(1.5)
		TweenService:Create(stem, fade, { Transparency = 1 }):Play()
		TweenService:Create(cap, fade, { Transparency = 1 }):Play()
	end)
	Debris:AddItem(stem, 4)
	Debris:AddItem(cap, 4)
end

local function flattenNear(plot, position, radius)
	local scorch = TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	local regrow = TweenInfo.new(1.5, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
	local flat = Vector3.new(position.X, 0, position.Z)
	for _, b in ipairs(plot.Buildings) do
		if b.Part.Parent and not b.Down and (Vector3.new(b.Position.X, 0, b.Position.Z) - flat).Magnitude <= radius then
			b.Down = true
			local groundY = b.Ground or (b.Position.Y - b.Size.Y / 2)
			TweenService:Create(b.Part, scorch, {
				Size = b.Cylinder and Vector3.new(1, b.Size.Y, b.Size.Z) or Vector3.new(b.Size.X, 1, b.Size.Z),
				Position = Vector3.new(b.Position.X, groundY + 0.5, b.Position.Z),
				Color = Color3.fromRGB(35, 30, 28),
			}):Play()
			task.delay(6 + math.random() * 2, function()
				if b.Part.Parent then
					TweenService:Create(b.Part, regrow, { Size = b.Size, Position = b.Position, Color = b.Color }):Play()
				end
				b.Down = false
			end)
		end
	end
end

local function turretFire(victimPlot, position)
	local turrets = victimPlot.Turrets
	if #turrets == 0 then
		return
	end
	local head = turrets[math.random(1, #turrets)]
	if not head.Parent then
		return
	end
	local from = head.Position
	L.aimTurret(head, position)
	local distance = (position - from).Magnitude
	local tracerPart = make("Part", {
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		CastShadow = false,
		Size = Vector3.new(0.5, 0.5, distance),
		CFrame = CFrame.lookAt(from, position) * CFrame.new(0, 0, -distance / 2),
		Color = victimPlot.TurretTracer or Color3.fromRGB(255, 235, 120),
		Material = Enum.Material.Neon,
	}, worldFolder)
	Debris:AddItem(tracerPart, 0.15)
end

-- Anti-air turrets fire interceptor rockets at incoming nukes. `hits` = this one
-- takes the nuke down; misses fly past and pop in the air.
function L.interceptor(victimPlot, target, hits)
	local turrets = victimPlot.Turrets
	if #turrets == 0 then
		return
	end
	local head = turrets[math.random(1, #turrets)]
	if not head.Parent then
		return
	end
	local from = head.Position
	local aim = hits and target or (target + Vector3.new(math.random(-25, 25), math.random(-10, 20), math.random(-25, 25)))
	L.aimTurret(head, aim)
	local rocket = make("Part", {
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		CastShadow = false,
		Size = Vector3.new(0.6, 0.6, 3),
		CFrame = CFrame.lookAt(from, aim),
		Color = victimPlot.TurretTracer or Color3.fromRGB(255, 235, 120),
		Material = Enum.Material.Neon,
	}, worldFolder)
	make("Fire", { Size = 2, Heat = 0, Color = Color3.fromRGB(255, 170, 60) }, rocket)
	local flight = math.clamp((aim - from).Magnitude / 500, 0.2, 0.6)
	local tween = TweenService:Create(rocket, TweenInfo.new(flight, Enum.EasingStyle.Linear), { CFrame = CFrame.lookAt(aim, aim + (aim - from).Unit) })
	tween.Completed:Connect(function()
		smallBlast(aim, hits and 14 or 6, Color3.fromRGB(255, 200, 120))
		rocket:Destroy()
	end)
	tween:Play()
end

---------------------------------------------------------------------------
-- Projectiles. They return true if they hit, false if shot down.
---------------------------------------------------------------------------
local function makeMissile(cframe, skin)
	local missile = make("Part", {
		Name = "Rocket",
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		Size = Vector3.new(3, 3, 12),
		CFrame = cframe,
		Color = skin.Body,
		Material = Enum.Material.Metal,
	}, worldFolder)
	-- the Blender rocket rides on the (now invisible) part, nose forward
	local riding = cframe * CFrame.Angles(-math.rad(90), 0, 0) * CFrame.new(0, -6, 0)
	local imported = shapedRocket(skin, riding, 12, nil)
	if not imported then
		imported = placeModel("Rocket", riding, 12, nil)
		if imported then
			paintModel(imported, rocketColours(skin))
		end
	end
	if imported then
		missile.Transparency = 1
		weldModel(imported, missile)
	end
	local exhaust = make("Attachment", { Position = Vector3.new(0, 0, 6) }, missile)
	make("Fire", { Size = 7, Heat = 0, Color = skin.Trail, SecondaryColor = skin.Blast }, exhaust)
	make("PointLight", { Color = skin.Trail, Range = 20, Brightness = 3 }, missile)
	return missile
end

-- opts: From, To, Height, Duration, Skin, Victim (plot), Chance (AA), Control (shoot-down flag), OnSpawn
local function flyArc(opts)
	local from, to = opts.From, opts.To
	local missile = makeMissile(CFrame.new(from) * CFrame.Angles(math.rad(90), 0, 0), opts.Skin or Config.RocketSkins.Classic)
	if opts.OnSpawn then
		opts.OnSpawn(missile)
	end
	local mid = (from + to) / 2 + Vector3.new(0, opts.Height, 0)
	local interceptAt = nil
	if opts.Victim and math.random() < (opts.Chance or 0) then
		interceptAt = 0.6 + math.random() * 0.25
	end
	local startTime = os.clock()
	local nextVolley = 0.3 -- anti-air starts firing once the nuke is on its way down

	while true do
		local a = math.min((os.clock() - startTime) / opts.Duration, 1)
		if opts.Victim and opts.Victim.Folder.Parent and a >= nextVolley and a < 0.97 and not (interceptAt and a >= interceptAt) then
			nextVolley = a + 0.1
			L.interceptor(opts.Victim, bezier(from, mid, to, math.min(a + 0.05, 1)), false)
		end
		if opts.Follow and opts.Follow.Parent then
			to = opts.Follow.Position -- homing (airships move)
		end
		local pos = bezier(from, mid, to, a)
		local ahead = bezier(from, mid, to, math.min(a + 0.02, 1))
		if (ahead - pos).Magnitude > 0.05 then
			missile.CFrame = CFrame.lookAt(pos, ahead)
		else
			missile.Position = pos
		end
		if opts.OnStep then
			opts.OnStep(missile.CFrame)
		end
		local shotDown = opts.Control and opts.Control.Intercepted
		if (interceptAt and a >= interceptAt and opts.Victim.Folder.Parent) or shotDown then
			if not shotDown then
				turretFire(opts.Victim, pos)
				L.interceptor(opts.Victim, pos, true)
			end
			smallBlast(pos, 20)
			missile:Destroy()
			return false
		end
		if opts.Control then
			opts.Control.Progress = a
		end
		if a >= 1 then
			break
		end
		RunService.Heartbeat:Wait()
	end
	missile:Destroy()
	return true
end

-- Animated ship lights: neon parts breathe, and a few run as chasing strobes.
-- One shared loop drives every registered model, so a sky full of ships is cheap.
L.glowing = setmetatable({}, { __mode = "k" })
function L.animateGlow(model, colour, speed, shimmer)
	local parts, strobes = {}, {}
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") and part.Material == Enum.Material.Neon then
			if #parts % 7 == 3 then
				table.insert(strobes, part)
			else
				table.insert(parts, part)
			end
		end
	end
	if #parts + #strobes == 0 then
		return
	end
	table.sort(strobes, function(a, b)
		return a.Position.Z < b.Position.Z
	end)
	L.glowing[model] = {
		Parts = parts,
		Strobes = strobes,
		Colour = colour,
		Speed = speed or 0.8,
		Shimmer = shimmer,
		Phase = math.random() * 10,
	}
end

do
	local dim = Color3.new(0.22, 0.22, 0.26)
	task.spawn(function()
		while true do
			local t = now()
			for model, info in pairs(L.glowing) do
				if not model.Parent then
					L.glowing[model] = nil
					continue
				end
				-- slow breathing pulse over the whole ship
				local pulse = 0.5 + 0.5 * math.sin((t + info.Phase) * info.Speed)
				local lit = info.Colour:Lerp(dim, 0.45 - 0.4 * pulse)
				for _, part in ipairs(info.Parts) do
					part.Color = lit
				end
				-- chasing strobes running nose to tail
				local count = #info.Strobes
				if count > 0 then
					local head = ((t * info.Speed * 2.2 + info.Phase) % 1) * count
					for index, part in ipairs(info.Strobes) do
						local d = math.abs(index - 1 - head)
						d = math.min(d, count - d)
						part.Color = info.Colour:Lerp(dim, math.clamp(d / 2.2, 0, 1) * 0.85)
					end
				end
				-- Hive hulls shimmer: the glass plates brighten with the pulse
				if info.Shimmer then
					local primary = model.PrimaryPart
					local _ = primary
				end
			end
			task.wait(0.06)
		end
	end)
end

function L.makeJet(cframe, jetSkin)
	local body = make("Part", {
		Name = "Jet",
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		Size = Vector3.new(3, 2.5, 16),
		CFrame = cframe,
		Color = Color3.fromRGB(100, 110, 100),
		Material = Enum.Material.Metal,
	}, worldFolder)
	weldTo(body, make("Part", { Size = Vector3.new(18, 0.6, 5), CFrame = cframe * CFrame.new(0, 0, 1), Color = Color3.fromRGB(85, 95, 85), Material = Enum.Material.Metal }, body))
	weldTo(body, make("Part", { Size = Vector3.new(0.6, 4, 3), CFrame = cframe * CFrame.new(0, 2, 6.5), Color = Color3.fromRGB(85, 95, 85), Material = Enum.Material.Metal }, body))
	local skinId = jetSkin and jetSkin.Id
	local model = skinId and skinId ~= "Classic" and assembleModel({ "Jet_" .. skinId .. "_Body", "Jet_" .. skinId .. "_Trim", "Jet_" .. skinId .. "_Dark", "Jet_" .. skinId .. "_Glow" }, cframe, nil, "center")
	if model then
		for _, part in ipairs(body:GetDescendants()) do
			if part:IsA("BasePart") then
				part.Transparency = 1
			end
		end
		body.Transparency = 1
		paintBySuffix(model, {
			Body = { jetSkin.Body, Enum.Material.Metal },
			Trim = { jetSkin.Trail, Enum.Material.Metal },
			Dark = { Color3.fromRGB(25, 26, 30), Enum.Material.Glass },
			Glow = { jetSkin.Glow, Enum.Material.Neon },
		})
		weldModel(model, body)
	end
	make("Fire", { Size = 3, Heat = 0, Color = jetSkin and jetSkin.Glow or Color3.fromRGB(120, 170, 255) }, body)
	return body
end

local function flyJet(target, direction, victimPlot, interceptChance, jetSkin)
	local flat = Vector3.new(direction.X, 0, direction.Z)
	local dir = flat.Magnitude > 0.01 and flat.Unit or Vector3.new(1, 0, 0)
	local altitude = Vector3.new(0, 110, 0)
	local from = target - dir * 450 + altitude
	local to = target + dir * 450 + altitude
	local duration = 3
	local intercepted = victimPlot ~= nil and math.random() < (interceptChance or 0)
	local stopAt = intercepted and (0.25 + math.random() * 0.15) or 1
	local jet = L.makeJet(CFrame.lookAt(from, to), jetSkin)

	task.spawn(function()
		local startTime = os.clock()
		while jet.Parent do
			local a = math.min((os.clock() - startTime) / duration, 1)
			local pos = from:Lerp(to, a)
			jet.CFrame = CFrame.lookAt(pos, pos + dir)
			if a >= stopAt then
				if intercepted then
					turretFire(victimPlot, pos)
					smallBlast(pos, 20)
				end
				jet:Destroy()
				break
			end
			RunService.Heartbeat:Wait()
		end
	end)

	if intercepted then
		task.wait(duration * stopAt)
		return false
	end
	task.wait(duration * 0.42)
	local dropFrom = from:Lerp(to, 0.42)
	local bomb = make("Part", {
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		Shape = Enum.PartType.Ball,
		Size = Vector3.one * 2.5,
		Position = dropFrom,
		Color = Color3.fromRGB(40, 40, 40),
		Material = Enum.Material.Metal,
	}, worldFolder)
	local startTime = os.clock()
	while true do
		local a = math.min((os.clock() - startTime) / 1.1, 1)
		bomb.Position = dropFrom:Lerp(target, a * a)
		if a >= 1 then
			break
		end
		RunService.Heartbeat:Wait()
	end
	bomb:Destroy()
	return true
end

---------------------------------------------------------------------------
-- Hitting things
---------------------------------------------------------------------------
local function pay(player, amount, position)
	local data = playerData[player]
	if not data then
		return
	end
	data.Cash += amount
	data.TotalNukes += 1
	if data.Clan ~= "" and typeof(player) == "Instance" then
		clanPending[data.Clan] = (clanPending[data.Clan] or 0) + 1
	end
	progressQuest(player, "Nukes")
	if position then
		floatingText(position + Vector3.new(0, 30, 0), "+$" .. Config.Format(amount))
	end
end

-- A rocket lands on a country. If it's another player's, their base takes damage.
local function hitCountry(attacker, targetPlot, position, amount, skin, buildingDamage, mushroom, radius)
	if not targetPlot.Folder.Parent then
		return
	end
	radius = radius or 40
	bigBlast(position, radius * (mushroom and 1 or 0.6), mushroom, skin)
	flattenNear(targetPlot, position, radius)
	pay(attacker, amount, position)
	addXP(attacker, targetPlot.Practice and Config.XP.NukePractice or Config.XP.NukePlayer)
	local victim = targetPlot.Owner
	if victim and victim ~= attacker and buildingDamage and buildingDamage > 0 then
		if targetPlot.ShieldUntil <= now() or atWar(attacker, victim) then
			local damaged = damageRandomBuilding(targetPlot, buildingDamage)
			if damaged then
				bigBlast(damaged.Anchor.Position - Vector3.new(0, 8, 0), 14, false, skin)
				fire(R.Boom, victim, damaged.Anchor.Position, 30)
				if damaged.Wrecked then
					warScore(attacker, victim, Config.War.Score.Wreck)
				end
			end
		end
		progressQuest(attacker, "PlayerHits")
		warScore(attacker, victim, Config.War.Score.NukeHit)
		local attackerData = playerData[attacker]
		if attackerData then
			attackerData.Uranium += Config.NukeHitUranium
		end
		lastAttacker[victim] = attacker
		fire(R.NukedByRemote, victim, L.withCountry(attacker))
		refresh(victim)
	end
	if playerData[attacker] then
		fire(R.Boom, attacker, position, radius)
		refresh(attacker)
	end
end

local function newMissileControl(victim)
	nextMissileId += 1
	local control = { Id = nextMissileId, Victim = victim, Intercepted = false, Progress = 0 }
	missiles[control.Id] = control
	return control
end

-- One nuke from a pad towards a target plot (another player's, or your own for practice).
-- One nuke from a pad to a target island. rider = the player rides on top.
-- Returns hit (bool) and where it landed.
local function fireNuke(player, from, targetPlot, payout, cam, rider)
	local data = playerData[player]
	if not data then
		return false, nil
	end
	local skin = rocketSkin(player)
	local victim = targetPlot.Owner ~= player and targetPlot.Owner or nil
	local target = L.aimPoint(player, targetPlot, cam and 0 or 14)
	local distance = (target - from).Magnitude
	local duration = (2.6 + distance / 900) * Config.FlightTimeMultiplier(data)
	if rider then
		duration = math.max(duration, 4)
	end
	local control = nil
	local chance = 0
	if victim and not rider then
		control = newMissileControl(victim)
		control.Attacker = player
		local victimData = playerData[victim]
		if victimData and isWorking(targetPlot, "AirDefense") then
			chance = Config.InterceptChanceVs(data, victimData)
		end
		fire(R.IncomingRemote, victim, control.Id, L.withCountry(player), duration * Config.ShootDownWindow)
	end
	local hit = flyArc({
		From = from,
		To = target,
		Height = 150 + distance * 0.18,
		Duration = duration,
		Skin = skin,
		Victim = victim and targetPlot or nil,
		Chance = chance,
		Control = control,
		OnSpawn = cam and function(missile)
			fire(R.RocketCamRemote, player, missile, duration)
		end or nil,
		OnStep = rider and function(cf)
			local character = player.Character
			if character then
				character:PivotTo(cf * CFrame.new(0, 2.5, 0))
			end
		end or nil,
	})
	if control then
		missiles[control.Id] = nil
	end
	if hit then
		local damage = victim and Config.NukeBuildingDamage * Config.BuildingDamageMultiplier(data) or 0
		-- Cluster Bombs (Robux skill): the bomblet blasts were removed for performance (up to
		-- 30 extra explosions per nuke). Owners keep the value: +15% cash and +20% building
		-- damage per level, paid in the single main hit.
		local clusters = data.Skills.Cluster or 0
		payout += math.floor(payout * 0.15) * clusters
		damage *= 1 + 0.2 * clusters
		hitCountry(player, targetPlot, target, payout, skin, damage, true, Config.BlastRadius(data))
	elseif victim then
		fire(R.Notify, player, displayName(victim) .. "'s defenses shot down your nuke!")
	end
	return hit, target
end

local function findShip(id)
	for _, ship in ipairs(airships) do
		if ship.Id == id and not ship.Gone then
			return ship
		end
	end
	return nil
end

local function fireNukeAtShip(player, from, ship)
	local data = playerData[player]
	if not data then
		return
	end
	local skin = rocketSkin(player)
	local distance = (ship.Hull.Position - from).Magnitude
	local hit = flyArc({
		From = from,
		To = ship.Hull.Position,
		Follow = ship.Hull,
		Height = 40 + distance * 0.1,
		Duration = (1.6 + distance / 1200) * Config.FlightTimeMultiplier(data),
		Skin = skin,
	})
	if hit and not ship.Gone then
		bigBlast(ship.Hull.Position, 30, false, skin)
		damageShip(ship, player, Config.Airship.NukeDamage * (1 + 0.5 * data.Skills.Yield))
	end
end

-- target: { Kind = "Player", UserId = n } | { Kind = "Practice" } | { Kind = "Ship", Id = n }
-- With no target, fires at the last one you picked.
local function launch(player, target)
	local data = playerData[player]
	local plot = playerPlot[player]
	if not data or not plot then
		return false, "Still loading..."
	end
	if not isWorking(plot, "Launch") then
		return false, "Launch Control is wrecked! Hold E on it to repair."
	end
	if riding[player] then
		return false, "You're riding a nuke!"
	end
	if now() < plot.NextLaunch then
		return false, "Silo is reloading!"
	end

	target = target or plot.LastTarget or { Kind = "Practice" }
	local ship = nil
	local targetPlot = nil
	if target.Kind == "Ship" then
		ship = findShip(target.Id)
		if not ship then
			if plot.LastTarget == target then
				target = { Kind = "Practice" }
			else
				return false, "That airship is gone."
			end
		end
	end
	if target.Kind == "Player" then
		local victim = getPlayerById(target.UserId)
		targetPlot = victim and playerPlot[victim]
		if not targetPlot then
			return false, "That player isn't here any more."
		end
		if isAlly(player, victim) then
			return false, "You can't nuke your own clan!"
		end
		if targetPlot.ShieldUntil > now() and not atWar(player, victim) then
			return false, displayName(victim) .. " is shielded right now."
		end
		plot.TargetUserId = target.UserId
	elseif target.Kind ~= "Ship" then
		target = { Kind = "Practice" }
		plot.TargetUserId = 0
	end
	plot.LastTarget = target

	local count = Config.NukesPerLaunch(data)
	plot.NextLaunch = now() + Config.Cooldown(data)
	local payout = payoutFor(player)
	if targetPlot then
		payout = math.floor(payout * 1.25) -- bonus for hitting a real player
		if atWar(player, targetPlot.Owner) then
			payout *= Config.War.PayoutMultiplier
		end
	end
	pushState(player)
	for i = 1, count do
		local pad = plot.Pads[(i - 1) % math.max(#plot.Pads, 1) + 1]
		if pad then
			pad.Rocket:PivotTo(pad.Rocket:GetPivot() - Vector3.new(0, 30, 0)) -- hide while reloading
			if ship then
				task.delay((i - 1) * 0.3, fireNukeAtShip, player, pad.Top, ship)
			else
				task.delay((i - 1) * 0.3, fireNuke, player, pad.Top, targetPlot or practicePlot, payout, i == 1)
			end
		end
	end
	return true
end

---------------------------------------------------------------------------
-- Special weapons (Robux only)
---------------------------------------------------------------------------
-- Glowing effect part that fades out
function L.fx(props, life)
	props.Anchored = true
	props.CanCollide = false
	props.CanQuery = false
	props.CanTouch = false
	props.CastShadow = false
	props.Material = props.Material or Enum.Material.Neon
	local part = make("Part", props, worldFolder)
	if life then
		TweenService:Create(part, TweenInfo.new(life), { Transparency = 1 }):Play()
		Debris:AddItem(part, life + 0.1)
	end
	return part
end

-- Seconds between hits for the new missile types
L.specialGaps = { Wolfpack = 0.12, NovaBomb = 0, Satellite = 0.45, HaloRing = 0.06, BloodMoon = 0.3 }

-- Each new missile type's own flight. Return true if it hits.
L.specialFlights = {
	-- hunter missiles dive in from above the city
	Wolfpack = function(plot, targetPlot, target, victimPlot, chance, spec)
		local from = target + Vector3.new(math.random(-40, 40), 160, math.random(-40, 40))
		return flyArc({
			From = from,
			To = target,
			Height = 40,
			Duration = 1.2 + math.random() * 0.5,
			Skin = { Body = Color3.fromRGB(60, 60, 64), Trail = spec.Color, Blast = spec.Color, Cloud = Color3.fromRGB(90, 70, 60) },
			Victim = victimPlot,
			Chance = chance * 0.5,
		})
	end,
	-- a slow purple void orb, then a collapse and a huge blast
	NovaBomb = function(plot, targetPlot, target)
		local orb = L.fx({ Shape = Enum.PartType.Ball, Size = Vector3.one * 14, Color = Color3.fromRGB(120, 40, 220), Transparency = 0.1, Position = target + Vector3.new(0, 220, 0) })
		make("PointLight", { Color = Color3.fromRGB(170, 70, 255), Range = 60, Brightness = 6 }, orb)
		local fall = TweenService:Create(orb, TweenInfo.new(3, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = target + Vector3.new(0, 8, 0) })
		fall:Play()
		fall.Completed:Wait()
		local ring = L.fx({ Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.6, 120, 120), Color = Color3.fromRGB(60, 10, 110), Transparency = 0.4, CFrame = CFrame.new(target + Vector3.new(0, 1, 0)) * CFrame.Angles(0, 0, math.rad(90)) })
		TweenService:Create(ring, TweenInfo.new(0.6), { Size = Vector3.new(0.6, 4, 4) }):Play()
		TweenService:Create(orb, TweenInfo.new(0.6), { Size = Vector3.one * 3 }):Play()
		task.wait(0.6)
		ring:Destroy()
		orb:Destroy()
		local burst = L.fx({ Shape = Enum.PartType.Ball, Size = Vector3.one * 10, Color = Color3.fromRGB(190, 110, 255), Transparency = 0.2, Position = target }, 1.2)
		TweenService:Create(burst, TweenInfo.new(0.8), { Size = Vector3.one * 160 }):Play()
		return true
	end,
	-- an orbital laser column from the sky, walking across the city
	Satellite = function(plot, targetPlot, target, victimPlot, chance, spec)
		local sky = target + Vector3.new(0, 600, 0)
		local beam = L.fx({ Size = Vector3.new(4, 600, 4), Color = spec.Color, Transparency = 0.1, CFrame = CFrame.new((sky + target) / 2) }, 0.5)
		make("PointLight", { Color = spec.Color, Range = 40, Brightness = 8 }, beam)
		L.fx({ Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.5, 18, 18), Color = Color3.new(1, 1, 1), CFrame = CFrame.new(target + Vector3.new(0, 0.6, 0)) * CFrame.Angles(0, 0, math.rad(90)) }, 0.4)
		task.wait(0.15)
		return true
	end,
	-- a giant ring descends and slams the ground; blasts go off all around it
	HaloRing = function(plot, targetPlot, target)
		local centre = targetPlot.CountryCenter or targetPlot.Origin
		if not targetPlot.HaloActive then
			targetPlot.HaloActive = true
			local ring = L.fx({ Shape = Enum.PartType.Cylinder, Size = Vector3.new(3, 150, 150), Color = Color3.fromRGB(150, 220, 255), Transparency = 0.25, CFrame = CFrame.new(centre + Vector3.new(0, 300, 0)) * CFrame.Angles(0, 0, math.rad(90)) })
			local hole = L.fx({ Shape = Enum.PartType.Cylinder, Size = Vector3.new(3.4, 130, 130), Color = Color3.fromRGB(10, 20, 40), Transparency = 0.6, CFrame = ring.CFrame })
			for _, part in ipairs({ ring, hole }) do
				TweenService:Create(part, TweenInfo.new(1.4, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { CFrame = CFrame.new(centre + Vector3.new(0, 2, 0)) * CFrame.Angles(0, 0, math.rad(90)) }):Play()
			end
			task.delay(1.4, function()
				TweenService:Create(ring, TweenInfo.new(0.8), { Transparency = 1, Size = Vector3.new(3, 220, 220) }):Play()
				Debris:AddItem(ring, 0.9)
				hole:Destroy()
				targetPlot.HaloActive = nil
			end)
		end
		task.wait(1.4)
		return true
	end,
	-- red sky, a blood moon, meteors falling from it
	BloodMoon = function(plot, targetPlot, target, victimPlot, chance, spec)
		local centre = targetPlot.CountryCenter or targetPlot.Origin
		if not targetPlot.MoonActive then
			targetPlot.MoonActive = true
			local moon = L.fx({ Shape = Enum.PartType.Ball, Size = Vector3.one * 70, Color = spec.Color, Transparency = 0.05, Position = centre + Vector3.new(0, 420, -150) })
			make("PointLight", { Color = spec.Color, Range = 60, Brightness = 10 }, moon)
			local fog = L.fx({ Shape = Enum.PartType.Ball, Size = Vector3.one * 420, Color = Color3.fromRGB(120, 0, 10), Transparency = 0.85, Position = centre, Material = Enum.Material.ForceField })
			task.delay(7, function()
				TweenService:Create(moon, TweenInfo.new(1.5), { Transparency = 1 }):Play()
				TweenService:Create(fog, TweenInfo.new(1.5), { Transparency = 1 }):Play()
				Debris:AddItem(moon, 1.6)
				Debris:AddItem(fog, 1.6)
				targetPlot.MoonActive = nil
			end)
		end
		local from = centre + Vector3.new(math.random(-60, 60), 400, -150 + math.random(-40, 40))
		local meteor = L.fx({ Shape = Enum.PartType.Ball, Size = Vector3.one * 6, Color = Color3.fromRGB(255, 70, 40), Position = from })
		make("Fire", { Size = 10, Heat = 4, Color = Color3.fromRGB(255, 60, 30), SecondaryColor = Color3.fromRGB(80, 0, 0) }, meteor)
		local fall = TweenService:Create(meteor, TweenInfo.new(1.1, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = target })
		fall:Play()
		fall.Completed:Wait()
		meteor:Destroy()
		return true
	end,
}

local function runStrike(player, id, targetPlot)
	local plot = playerPlot[player]
	local data = playerData[player]
	if not plot or not data then
		return
	end
	local spec = Config.Specials[id]
	local skin = rocketSkin(player)
	local radius = Config.BlastRadius(data)
	local demolition = Config.BuildingDamageMultiplier(data)
	local perHit = math.floor(payoutFor(player) * spec.SelfPayout / spec.Hits)
	local hits = spec.Hits
	if id == "Airstrike" and (data.Upgrades.AirWing or 0) > 0 then
		-- Air Wing levels: more jets, each hitting harder
		local level = data.Upgrades.AirWing
		hits = math.max(spec.Hits, Config.AirWingJets(level))
		perHit = math.floor(perHit * Config.AirWingPower(level))
		demolition *= Config.AirWingPower(level)
		for jet = 1, math.min(hits, 4) do
			task.delay((jet - 1) * 0.6, L.runwayTakeoff, plot)
		end
	end
	local victim = targetPlot.Owner ~= player and targetPlot.Owner or nil
	local victimData = victim and playerData[victim]
	local chance = (victimData and isWorking(targetPlot, "AirDefense")) and Config.InterceptChanceVs(data, victimData) or 0
	if victim then
		fire(R.Notify, victim, "⚠ INCOMING! " .. displayName(player) .. " launched a " .. spec.Name .. " at you!")
	end
	local lineStart, lineStep = cityPoint(targetPlot), Vector3.new(math.random(-1, 1) * 14 + 7, 0, 14)
	local centre = targetPlot.CountryCenter or targetPlot.Origin
	for hitIndex = 1, hits do
		task.spawn(function()
			local target = cityPoint(targetPlot)
			if id == "Satellite" then
				target = lineStart + lineStep * (hitIndex - 1) -- the laser walks across the city
			elseif id == "HaloRing" then
				local angle = (hitIndex / spec.Hits) * math.pi * 2
				target = centre + Vector3.new(math.cos(angle) * 70, 0, math.sin(angle) * 70)
			end
			local hit
			if L.specialFlights[id] then
				hit = L.specialFlights[id](plot, targetPlot, target, victim and targetPlot or nil, chance, spec)
			elseif id == "Airstrike" then
				local jetId = Config.JetSkins[data.EquippedJet] and data.EquippedJet or "Classic"
				local jetSkin = table.clone(Config.JetSkins[jetId])
				jetSkin.Id = jetId
				hit = flyJet(target, Vector3.new(1, 0, -0.4), victim and targetPlot or nil, chance, jetSkin)
			else
				local from = plot.Pads[math.random(1, #plot.Pads)].Top
				local distance = (target - from).Magnitude
				hit = flyArc({
					From = from,
					To = target,
					Height = 150 + distance * 0.18,
					Duration = 2.4 + distance / 900 + math.random(),
					Skin = skin,
					Victim = victim and targetPlot or nil,
					Chance = chance,
				})
			end
			if hit then
				local blastRadius = id == "Airstrike" and radius * 0.6 or radius * (spec.RadiusScale or 1)
				hitCountry(player, targetPlot, target, perHit, skin, victim and Config.SpecialBuildingDamage * demolition or 0, id ~= "Airstrike", blastRadius)
			end
		end)
		task.wait(L.specialGaps[id] or (id == "Airstrike" and 0.5 or 0.25))
	end
end

local function runHannibal(player)
	local plot = playerPlot[player]
	local data = playerData[player]
	if not plot or not data then
		return
	end
	local spec = Config.Specials.Hannibal
	local skin = rocketSkin(player)
	R.Notify:FireAllClients("☢ " .. displayName(player) .. " has initiated the HANNIBAL DIRECTIVE! ☢")

	local perHit = math.floor(payoutFor(player) * spec.SelfPayout / 5)
	for _ = 1, 5 do
		task.spawn(fireNuke, player, plot.Pads[math.random(1, #plot.Pads)].Top, practicePlot, perHit, false)
		task.wait(0.2)
	end

	local reward = math.floor(payoutFor(player) * spec.OtherCountryPayout)
	for other, otherPlot in pairs(playerPlot) do
		if other ~= player and not isAlly(player, other) then
			task.spawn(function()
				local from = plot.Pads[1].Top
				local distance = (otherPlot.CountryCenter - from).Magnitude
				local otherData = playerData[other]
				local chance = (otherData and isWorking(otherPlot, "AirDefense")) and Config.InterceptChanceVs(data, otherData) or 0
				local hitAt = cityPoint(otherPlot)
				local hit = flyArc({
					From = from,
					To = hitAt,
					Height = 300 + distance * 0.2,
					Duration = 4 + distance / 900,
					Skin = skin,
					Victim = otherPlot,
					Chance = chance,
				})
				if hit and otherPlot.Folder.Parent then
					hitCountry(player, otherPlot, hitAt, reward, skin, Config.HannibalBuildingDamage, true, 400)
					if otherPlot.ShieldUntil <= now() then
						damageRandomBuilding(otherPlot, Config.HannibalBuildingDamage)
					end
				elseif otherPlot.Owner.Parent then
					fire(R.Notify, other, "Your anti-air shot down the Hannibal nuke!")
				end
			end)
		end
	end
end

local function useSpecial(player, id, targetUserId)
	local data = playerData[player]
	local plot = playerPlot[player]
	if not data or not plot then
		return false, "Still loading..."
	end
	local spec = type(id) == "string" and Config.Specials[id]
	if not spec then
		return false, "Unknown weapon."
	end
	local airWing = data.Upgrades.AirWing or 0
	local free = id == "Airstrike" and airWing > 0 and now() >= (plot.AirWingReadyAt or 0)
	if not free and (data.Specials[id] or 0) <= 0 then
		if id == "Airstrike" and airWing > 0 then
			return false, string.format("Air Wing recharging: %ds", math.ceil((plot.AirWingReadyAt or 0) - now()))
		end
		return false, "No " .. spec.Name .. " charges. Get some in the shop!"
	end
	if now() < plot.SpecialReadyAt then
		return false, "Weapons are cooling down..."
	end

	local targetPlot = practicePlot
	if id ~= "Hannibal" and type(targetUserId) == "number" and targetUserId ~= player.UserId then
		local victim = getPlayerById(targetUserId)
		local victimPlot = victim and playerPlot[victim]
		if not victimPlot then
			return false, "That player isn't here any more."
		end
		if isAlly(player, victim) then
			return false, "You can't attack your own clan!"
		end
		if victimPlot.ShieldUntil > now() then
			return false, displayName(victim) .. " is shielded right now."
		end
		targetPlot = victimPlot
	end

	if free then
		plot.AirWingReadyAt = now() + Config.AirWingCooldown(airWing, data)
	else
		data.Specials[id] -= 1
	end
	plot.SpecialReadyAt = now() + Config.SpecialCooldown
	if targetPlot ~= practicePlot or id == "Hannibal" then
		plot.ShieldUntil = 0 -- attacking drops your own shield
	end
	pushState(player)
	if id == "Hannibal" then
		task.spawn(runHannibal, player)
	else
		task.spawn(runStrike, player, id, targetPlot)
	end
	return true
end

---------------------------------------------------------------------------
-- Raids on foot, by boat
---------------------------------------------------------------------------
local function tracer(from, to, color, shooter)
	local distance = (to - from).Magnitude
	if distance < 0.5 then
		return
	end
	local beam = make("Part", {
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		CastShadow = false,
		Size = Vector3.new(0.18, 0.18, distance),
		CFrame = CFrame.lookAt(from, to) * CFrame.new(0, 0, -distance / 2),
		Color = color or Color3.fromRGB(255, 230, 140),
		Material = Enum.Material.Neon,
	})
	-- the shooter's client draws its own tracer from its first-person gun and drops this one
	beam:SetAttribute("Shooter", shooter and shooter.UserId or nil)
	beam.Parent = worldFolder
	Debris:AddItem(beam, 0.08)
end

local function setCombat(player, mode, plot)
	combatPlot[player] = mode and plot or nil
	player:SetAttribute("Combat", mode)
	player:SetAttribute("RaidEndsAt", mode and plot.RaidEndsAt or nil)
	if L.applyHold then
		L.applyHold(player) -- arms up for the invasion, down again after
	end
end

---------------------------------------------------------------------------
-- Personal Shield + faction damage types (WEAPONS_PLAN.md section R, approved 2026-12-12).
-- Every hit on a player goes through L.damagePlayer: shield first, then health. The type
-- multipliers are read only in Config.ResolvePlayerHit. Session state only, never saved.
---------------------------------------------------------------------------
L.pshield = {} -- [player] = { Value, Max, LastHit, Broken, Regen, Humanoid }
L.heat = {} -- [player] = { H = bloom heat, T = os.clock() of the last shot }

function L.pshieldActive(player)
	local settings = Config.PersonalShield
	local mode = player and player:GetAttribute("Combat")
	return settings.Enabled and mode ~= nil and settings.Modes[mode] == true
end

function L.pshieldState(player, humanoid)
	local st = L.pshield[player]
	if not st or st.Humanoid ~= humanoid then
		local max = Config.PersonalShieldMax(humanoid.MaxHealth)
		st = { Value = max, Max = max, LastHit = 0, Broken = false, Regen = false, Humanoid = humanoid } -- full on spawn / entering combat
		L.pshield[player] = st
	end
	return st
end

function L.pshieldSync(st)
	local character = st.Humanoid.Parent
	if not character then
		return
	end
	local shown = math.floor(st.Value * 10 + 0.5) / 10
	if character:GetAttribute("PShield") ~= shown then
		character:SetAttribute("PShield", shown)
	end
	if character:GetAttribute("PShieldMax") ~= st.Max then
		character:SetAttribute("PShieldMax", st.Max)
	end
	if character:GetAttribute("PShieldRegen") ~= st.Regen then
		character:SetAttribute("PShieldRegen", st.Regen)
	end
end

-- a short coloured shimmer on a character that everyone sees (shield break / recharge)
function L.pshieldFx(character, color, strength)
	if not character or not character.Parent then
		return
	end
	local glow = make("Highlight", { FillColor = color, FillTransparency = 1 - strength, OutlineColor = color, OutlineTransparency = 0.1, DepthMode = Enum.HighlightDepthMode.Occluded }, character)
	TweenService:Create(glow, TweenInfo.new(0.45), { FillTransparency = 1, OutlineTransparency = 1 }):Play()
	Debris:AddItem(glow, 0.5)
end

-- One hit on a player's humanoid. target = the Player (nil for an NPC humanoid: raw damage, like
-- before). info = { Type, Head, Sniper, Npc }. Returns the health damage still to apply (the caller
-- applies it, or hands it to PvPHook) and what was hit: "shield", "break", "health" or "none".
function L.damagePlayer(target, humanoid, raw, info)
	local character = humanoid.Parent
	if not target or not character or character ~= target.Character then
		return raw * (info.Head and (info.HeadMult or 2) or 1), "health"
	end
	if character:FindFirstChildOfClass("ForceField") then
		return 0, "none" -- landing protection
	end
	info.MaxHealth = humanoid.MaxHealth
	if not L.pshieldActive(target) then
		local _, healthDamage = Config.ResolvePlayerHit(0, raw, info)
		return healthDamage, "health"
	end
	if info.Npc then
		raw *= Config.PersonalShield.NpcDamageScale
	end
	local st = L.pshieldState(target, humanoid)
	local value, healthDamage, shieldDamage, broke = Config.ResolvePlayerHit(st.Value, raw, info)
	st.Value = value
	st.LastHit = os.clock() -- EVERY hit stops regeneration and restarts the delay, even one fully absorbed
	st.Regen = false
	local result = "health"
	if broke then
		st.Broken = true
		result = "break"
		L.pshieldFx(character, Color3.fromRGB(120, 230, 255), 0.35)
	elseif shieldDamage > 0 then
		result = "shield"
	end
	L.pshieldSync(st)
	return healthDamage, result
end

-- Regeneration: starts only after Delay (BrokenDelay after a break) with no hit; any hit stops it.
task.spawn(function()
	local last = os.clock()
	while true do
		task.wait(0.1)
		local t = os.clock()
		local dt = t - last
		last = t
		local settings = Config.PersonalShield
		for _, player in ipairs(Players:GetPlayers()) do
			local character = player.Character
			local humanoid = character and character:FindFirstChildOfClass("Humanoid")
			if humanoid and humanoid.Health > 0 and L.pshieldActive(player) then
				local st = L.pshieldState(player, humanoid)
				local max = Config.PersonalShieldMax(humanoid.MaxHealth)
				if math.abs(max - st.Max) > 0.01 then
					st.Value = st.Value / st.Max * max -- armour changed: keep the same percentage
					st.Max = max
				end
				local waitFor = st.Broken and settings.BrokenDelay or settings.Delay
				if st.Value < st.Max and t - st.LastHit >= waitFor then
					if not st.Regen then
						st.Regen = true
						L.pshieldFx(character, Color3.fromRGB(170, 240, 255), 0.2)
					end
					st.Value = math.min(st.Max, st.Value + st.Max * settings.RegenPerSecond * dt)
				end
				if st.Value >= st.Max then
					st.Broken = false
					st.Regen = false
				end
				L.pshieldSync(st)
			elseif L.pshield[player] then
				local old = L.pshield[player].Humanoid.Parent
				L.pshield[player] = nil
				if old then
					old:SetAttribute("PShield", nil)
					old:SetAttribute("PShieldMax", nil)
					old:SetAttribute("PShieldRegen", nil)
				end
			end
		end
	end
end)
Players.PlayerRemoving:Connect(function(player)
	L.pshield[player] = nil
	L.heat[player] = nil
end)

-- Recoil bloom: the spread for this shot, then this shot's heat is added (server-authoritative)
function L.bloomSpread(player, weapon)
	local t = os.clock()
	local heat = L.heat[player]
	local h = heat and math.max(0, heat.H - Config.BloomDecay * (t - heat.T)) or 0
	L.heat[player] = { H = math.min(Config.BloomCap, h + (weapon.Bloom or 0)), T = t }
	return (weapon.Spread or 0) * (1 + h)
end

local function damageDefense(record, amount)
	if record.Health <= 0 then
		return false
	end
	record.Health -= amount
	if record.Health > 0 then
		return false
	end
	smallBlast(record.Root.Position, 10)
	if record.Kind == "Soldier" then
		if record.Tween then
			record.Tween:Cancel()
		end
		record.Root:Destroy()
	else
		record.Root.Color = Color3.fromRGB(30, 30, 30)
		make("Fire", { Size = 4, Heat = 3 }, record.Root)
	end
	return true
end

local function setPlunderPrompts(plot, enabled)
	for _, prompt in pairs(plot.PlunderPrompts) do
		prompt.Enabled = enabled
	end
end

local function endRaid(plot, raiderMessage, ownerMessage)
	local raider = plot.Raider
	if not raider then
		return
	end
	plot.Raider = nil
	plot.RaidEndsAt = 0
	setPlunderPrompts(plot, false)
	setCombat(raider, nil)
	local owner = plot.Owner
	if owner and combatPlot[owner] == plot then
		setCombat(owner, nil)
	end
	raidReadyAt[raider] = now() + Config.RaidCooldown

	if plot.Folder.Parent then
		plot.ShieldUntil = now() + Config.HitShield
		local ownerData = playerData[owner]
		if ownerData then
			rebuildBarracks(plot, ownerData)
		end
	end

	local home = playerPlot[raider]
	if aliveRoot(raider) and home and raider.Character then
		raider.Character:PivotTo(home.SpawnCFrame)
	end
	if raiderMessage and raider.Parent then
		fire(R.Notify, raider, raiderMessage)
	end
	if ownerMessage and owner and owner.Parent then
		fire(R.Notify, owner, ownerMessage)
	end
	if playerData[raider] then
		refresh(raider)
	end
	if owner and playerData[owner] then
		refresh(owner)
	end
end

local function canRaid(attacker, victim)
	local attackerPlot = playerPlot[attacker]
	local victimPlot = victim and playerPlot[victim]
	if not attackerPlot then
		return false, "Still loading..."
	end
	if not victimPlot then
		return false, "That player isn't here any more."
	end
	if victim == attacker then
		return false, "You can't raid yourself!"
	end
	if isAlly(attacker, victim) then
		return false, "You can't raid your own clan!"
	end
	if combatPlot[attacker] or riding[attacker] then
		return false, "You're already on a raid!"
	end
	local t = now()
	if t < (raidReadyAt[attacker] or 0) then
		return false, string.format("Boat is refuelling (%ds).", math.ceil(raidReadyAt[attacker] - t))
	end
	if victimPlot.ShieldUntil > t and not atWar(attacker, victim) then
		return false, displayName(victim) .. "'s base is shielded."
	end
	if victimPlot.Raider then
		return false, "Someone is already raiding that base."
	end
	if not aliveRoot(attacker) then
		return false, "Wait until you respawn."
	end
	return true
end

local function beginRaid(attacker, victim, landing)
	local victimPlot = playerPlot[victim]
	local attackerPlot = playerPlot[attacker]
	local attackerData = playerData[attacker]
	victimPlot.Raider = attacker
	victimPlot.RaidEndsAt = now() + Config.RaidDurationFor(attackerData)
	victimPlot.Plundered = {}
	victimPlot.PlunderTotal = 0
	attackerPlot.ShieldUntil = 0
	setPlunderPrompts(victimPlot, true)
	setCombat(attacker, "Raid", victimPlot)
	if aliveRoot(victim) then
		setCombat(victim, "Defend", victimPlot)
	end
	for _, soldier in ipairs(victimPlot.Soldiers) do
		if soldier.Tween then
			soldier.Tween:Cancel()
		end
	end
	local spawnAt = landing and (landing + Vector3.new(0, 5, 0)) or (victimPlot.Origin + L.RAIDER_SPAWN)
	attacker.Character:PivotTo(CFrame.lookAt(spawnAt, victimPlot.Origin + Vector3.new(0, 5, 0)))

	-- Landing: a few seconds of protection, and the boat fights their anti-troop defences.
	-- Stronger boat: it wrecks their turrets and you land at full health.
	-- Stronger defences: the turrets survive and you land hurt.
	victimPlot.RaidProtectUntil = now() + Config.RaidSpawnProtection
	local shield = make("ForceField", { Visible = true }, attacker.Character)
	Debris:AddItem(shield, Config.RaidSpawnProtection)
	local victimData = playerData[victim]
	local boatPower = Config.BoatPower(attackerData)
	local defense = victimData and Config.TroopDefensePower(victimData) or 0
	local _, raiderHumanoid = aliveRoot(attacker)
	if defense > 0 and raiderHumanoid then
		if boatPower >= defense then
			for _, turret in ipairs(victimPlot.TroopTurrets) do
				if turret.Health > 0 and turret.Root.Parent then
					tracer(spawnAt, turret.Root.Position, Color3.fromRGB(255, 200, 90))
					smallBlast(turret.Root.Position, 10, Color3.fromRGB(255, 150, 60))
					damageDefense(turret, turret.Health + 1)
				end
			end
			raiderHumanoid.Health = raiderHumanoid.MaxHealth
			fire(R.Notify, attacker, string.format("Your warship (power %d) wrecked their turrets (power %d)! Full health.", boatPower, defense))
		else
			for _, turret in ipairs(victimPlot.TroopTurrets) do
				if turret.Health > 0 and turret.Root.Parent then
					tracer(turret.Root.Position, spawnAt, Color3.fromRGB(255, 110, 80))
				end
			end
			raiderHumanoid.Health = raiderHumanoid.MaxHealth * math.max(0.15, boatPower / defense)
			fire(R.Notify, attacker, string.format("Their turrets (power %d) out-gunned your boat (power %d)! You landed hurt. Upgrade your Raid Boat.", defense, boatPower))
		end
	end
	fire(R.Notify, victim, "⚠ " .. L.withCountry(attacker) .. " landed on your base! Defend it!")
	fire(R.Notify, attacker, "Landed! PLUNDER the Bank, Reactor and Launch Control (hold E). Return Home when done.")
	refresh(attacker)
	refresh(victim)
end

-- Sail the boat from your dock to theirs, then start the raid.
local function startBoatRaid(attacker, victim)
	local ok, message = canRaid(attacker, victim)
	if not ok then
		return false, message
	end
	local attackerPlot = playerPlot[attacker]
	local victimPlot = playerPlot[victim]
	local data = playerData[attacker]
	riding[attacker] = true
	local root = aliveRoot(attacker)
	root.Anchored = true

	local from = attackerPlot.Origin + Vector3.new(0, -2.5, Config.IslandSize / 2 + 10)
	local to = victimPlot.Origin + Vector3.new(0, -2.5, Config.IslandSize / 2 + 10)
	local distance = (to - from).Magnitude
	local duration = math.clamp(distance / Config.BoatSpeedFor(data), 2, 10)
	local direction = (to - from).Magnitude > 0.1 and (to - from).Unit or Vector3.new(1, 0, 0)

	local boat = box(worldFolder, Vector3.new(7, 3, 20), from, Color3.fromRGB(90, 95, 100), Enum.Material.Metal, { CanCollide = false, CanQuery = false })
	local cabin = box(worldFolder, Vector3.new(5, 3, 5), from + Vector3.new(0, 3, 2), Color3.fromRGB(200, 200, 205), Enum.Material.Metal, { CanCollide = false, CanQuery = false })
	local boatModel = buildBoatModel(data, boat.CFrame * CFrame.new(0, -1.5, 0), nil)
	if boatModel then
		boat.Transparency = 1
		cabin.Transparency = 1
		weldModel(boatModel, boat)
	end
	make("Fire", { Size = 3, Heat = 0, Color = Color3.fromRGB(200, 230, 255) }, boat)
	fire(R.Notify, attacker, "Sailing to " .. L.withCountry(victim) .. "...")

	task.spawn(function()
		local startTime = os.clock()
		while true do
			local a = math.min((os.clock() - startTime) / duration, 1)
			local pos = from:Lerp(to, a) + Vector3.new(0, math.sin(a * 20) * 0.4, 0)
			local cf = CFrame.lookAt(pos, pos + direction)
			boat.CFrame = cf
			cabin.CFrame = cf * CFrame.new(0, 3, 2)
			local character = attacker.Character
			if character and character.Parent then
				character:PivotTo(cf * CFrame.new(0, 5, -4))
			end
			if a >= 1 or not attacker.Parent then
				break
			end
			RunService.Heartbeat:Wait()
		end
		boat:Destroy()
		cabin:Destroy()
		riding[attacker] = nil
		local landedRoot = aliveRoot(attacker)
		if landedRoot then
			landedRoot.Anchored = false
		end
		if not attacker.Parent then
			return
		end
		raidReadyAt[attacker] = 0
		local stillOk, why = canRaid(attacker, victim)
		if stillOk then
			beginRaid(attacker, victim)
		else
			local home = playerPlot[attacker]
			if home and attacker.Character then
				attacker.Character:PivotTo(home.SpawnCFrame)
			end
			fire(R.Notify, attacker, "Raid called off: " .. tostring(why))
		end
	end)
	return true
end

local function onPlunder(plot, id, who)
	if plot.Raider ~= who or plot.Plundered[id] then
		return
	end
	local victim = plot.Owner
	local victimData = playerData[victim]
	local data = playerData[who]
	if not victimData or not data then
		return
	end
	plot.Plundered[id] = true
	plot.PlunderPrompts[id].Enabled = false
	local stolen = math.floor(victimData.Cash * L.PLUNDER[id])
	victimData.Cash -= stolen
	local bonus = math.floor(payoutFor(who) * Config.GroundRaidBonus / 3)
	data.Cash += stolen + bonus
	plot.PlunderTotal = (plot.PlunderTotal or 0) + stolen + bonus
	addXP(who, Config.XP.Plunder)
	progressQuest(who, "Plunder")
	warScore(who, victim, Config.War.Score.Plunder)
	local position = plot.B[id].Anchor.Position
	floatingText(position, "+$" .. Config.Format(stolen + bonus), Color3.fromRGB(255, 220, 90))
	smallBlast(position - Vector3.new(0, 10, 0), 12, Color3.fromRGB(255, 210, 60))
	refresh(who)
	refresh(victim)
	local all = true
	for plunderId in pairs(L.PLUNDER) do
		if not plot.Plundered[plunderId] then
			all = false
		end
	end
	if all then
		endRaid(
			plot,
			"RAID COMPLETE! You plundered $" .. Config.Format(plot.PlunderTotal) .. "!",
			L.withCountry(who) .. " plundered your base!"
		)
	end
end

local function hasLineOfSight(from, root, plot)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { plot.DefenseFolder, worldFolder }
	local result = workspace:Raycast(from, root.Position - from, params)
	return result == nil or result.Instance:IsDescendantOf(root.Parent)
end

local function defenderShoot(record, plot, root, humanoid, range, damage, interval)
	if record.Health <= 0 or not record.Root.Parent or os.clock() < record.NextShot then
		return
	end
	if plot.RaidProtectUntil and now() < plot.RaidProtectUntil then
		return -- the raider just landed: a few seconds of protection
	end
	local from = record.Root.Position
	if (root.Position - from).Magnitude > range then
		return
	end
	record.NextShot = os.clock() + interval * (0.8 + math.random() * 0.4)
	local aimAt = record.Kind == "Soldier" and Vector3.new(root.Position.X, from.Y, root.Position.Z) or root.Position
	if (aimAt - from).Magnitude > 0.1 then
		record.Root.CFrame = CFrame.lookAt(from, aimAt)
	end
	if not hasLineOfSight(from + Vector3.new(0, 0.5, 0), root, plot) then
		return
	end
	tracer(from, root.Position + Vector3.new(math.random() - 0.5, math.random() - 0.5, 0), Color3.fromRGB(255, 110, 80))
	-- NPC fire: Neutral type, through the raider's Personal Shield (scaled up to make up for it)
	local healthDamage = L.damagePlayer(Players:GetPlayerFromCharacter(humanoid.Parent), humanoid, damage, { Type = "Neutral", Npc = true })
	if healthDamage > 0 then
		humanoid:TakeDamage(healthDamage)
	end
end

task.spawn(function()
	while true do
		task.wait(0.15)
		local t = now()
		for _, plot in pairs(playerPlot) do
			local raider = plot.Raider
			if raider then
				if t >= plot.RaidEndsAt then
					endRaid(
						plot,
						"Time's up! You got away with $" .. Config.Format(plot.PlunderTotal or 0) .. ".",
						displayName(raider) .. "'s raid is over."
					)
				else
					local root, humanoid = aliveRoot(raider)
					if root then
						local hits = Config.DefenderDamageMultiplier(playerData[plot.Owner]) -- faction bonus (owner's)
						if isWorking(plot, "Barracks") then
							for _, soldier in ipairs(plot.Soldiers) do
								defenderShoot(soldier, plot, root, humanoid, Config.SoldierRange, Config.SoldierDamage * hits, 1)
							end
						end
						for _, turret in ipairs(plot.TroopTurrets) do
							defenderShoot(turret, plot, root, humanoid, Config.TroopTurretRange, Config.TroopTurretDamage * hits, 0.4)
						end
					end
				end
			end
		end
	end
end)

do -- personal weapons (kept in a block to stay under Luau's 200-local limit)
local heldWeapon = {} -- [player] = { Id, Model } the gun others see in your hand

local function equippedWeapon(player)
	local data = playerData[player]
	if not data then
		return "TerranBreach", 0
	end
	local id = data.Loadout[activeSlot[player] or 1]
	-- (faction weapons only fire for their own faction, whatever the loadout says)
	if not id or id == "" or not data.Weapons[id] or not Config.WeaponAllowed(id, data) then
		local primary = data.Loadout[1]
		id = data.Weapons[primary] and Config.WeaponAllowed(primary, data) and primary or Config.DefaultWeapon(data)
	end
	return id, data.Weapons[id] or 0
end

-- Shows the equipped weapon in the character's right hand (or removes it)
-- Arm poses while holding a weapon (R15): both arms raised to hold it forward.
-- Works with classic Motor6D joints (C0) and the newer AnimationConstraint joints
-- (the torso-side attachment). These changes replicate, so everyone sees the pose.
-- Each joint's rest value is kept as an attribute ON the joint (PoseBase). It used to live
-- in a weak table keyed by the instance, but Roblox can drop those entries while the
-- joint still exists; the next pose then saved the already-raised angle as "rest", and
-- poses stacked up (arms creeping up until the gun pointed at the sky).
local function joint(character, partName, jointName)
	local part = character and character:FindFirstChild(partName)
	local j = part and part:FindFirstChild(jointName)
	local target, prop
	if j and j:IsA("Motor6D") then
		target, prop = j, "C0"
	elseif j and j:IsA("AnimationConstraint") and j.Attachment0 then
		target, prop = j.Attachment0, "CFrame"
	else
		return nil
	end
	local base = target:GetAttribute("PoseBase")
	if typeof(base) ~= "CFrame" then
		base = target[prop]
		target:SetAttribute("PoseBase", base)
	end
	return { Target = target, Prop = prop, Base = base, Joint = j }
end

-- How the gun sits in the right hand, independent of how the avatar's arm parts are
-- oriented: in the arm's rest pose the barrel points down the arm and the top faces the
-- way the torso faces; raising the arm then points it forward. Works it out from the
-- shoulder -> elbow -> wrist joints (rest values, ignoring our pose), so avatars whose
-- hand part is turned don't end up holding the gun sideways or pointing up.
L.GUN_IN_TORSO = CFrame.Angles(math.rad(-90), math.pi, 0) -- barrel down, top forward
function L.gunInHand(character)
	local chain = CFrame.new()
	for _, pair in ipairs({ { "RightUpperArm", "RightShoulder" }, { "RightLowerArm", "RightElbow" }, { "RightHand", "RightWrist" } }) do
		local info = joint(character, pair[1], pair[2])
		if not info then
			return L.GUN_IN_TORSO -- R6 / unusual rig: the original hand-based placement
		end
		local j = info.Joint
		local other = j:IsA("Motor6D") and j.C1 or (j.Attachment1 and j.Attachment1.CFrame or CFrame.new())
		chain = chain * (info.Base * other:Inverse()).Rotation
	end
	return chain:Inverse() * L.GUN_IN_TORSO
end
-- A pose offset is given in the TORSO's frame (x = tilt forward / back, y = turn, z = out
-- to the side), applied around the joint. Some avatars' shoulder joints are turned
-- relative to the torso; applying the offset in the joint's own frame (Base * offset)
-- swung their arms out sideways instead of forward. On a standard rig both are the same.
function L.posed(info, offset)
	local base = info.Base
	return CFrame.new(base.Position) * offset * (base - base.Position)
end
local function setJoint(info, offset)
	if info then
		info.Target[info.Prop] = L.posed(info, offset)
	end
end

function L.holdPose(character, mode)
	local right = joint(character, "RightUpperArm", "RightShoulder")
	local left = joint(character, "LeftUpperArm", "LeftShoulder")
	local elbow = joint(character, "LeftLowerArm", "LeftElbow")
	if not right then
		return
	end
	local pitch = character:GetAttribute("AimPitch") or 0
	if mode == "Gun" then
		-- aimed in (ADS): gun brought up to eye level and pulled in to the cheek
		local ads = character:GetAttribute("ADS") == true
		setJoint(right, CFrame.Angles(0, ads and math.rad(14) or 0, 0) * CFrame.Angles(math.rad(ads and 96 or 88) + pitch, 0, 0))
		setJoint(left, CFrame.Angles(0, math.rad(ads and -46 or -38), 0) * CFrame.Angles(math.rad(ads and 88 or 80) + pitch, 0, 0))
		setJoint(elbow, CFrame.Angles(math.rad(ads and 28 or 20), 0, 0))
	elseif mode == "Melee" then
		setJoint(right, CFrame.Angles(math.rad(70), 0, math.rad(-10)))
		setJoint(left, CFrame.new())
		setJoint(elbow, CFrame.new())
	else
		setJoint(right, CFrame.new())
		setJoint(left, CFrame.new())
		setJoint(elbow, CFrame.new())
	end
end

-- A sword swing: the right arm sweeps over and down, then back to the hold pose
function L.swingPose(character)
	local right = joint(character, "RightUpperArm", "RightShoulder")
	if not right then
		return
	end
	local function tween(time, offset)
		return TweenService:Create(right.Target, TweenInfo.new(time, Enum.EasingStyle.Quad), { [right.Prop] = L.posed(right, offset) })
	end
	local up = tween(0.08, CFrame.Angles(math.rad(150), 0, math.rad(-25)))
	local down = tween(0.12, CFrame.Angles(math.rad(20), 0, math.rad(25)))
	local back = tween(0.2, CFrame.Angles(math.rad(70), 0, math.rad(-10)))
	up.Completed:Connect(function()
		down:Play()
	end)
	down.Completed:Connect(function()
		back:Play()
	end)
	up:Play()
end

-- Sliding: lean back with the legs out in front
function L.slidePose(character, on)
	local root = joint(character, "LowerTorso", "Root")
	local rightHip = joint(character, "RightUpperLeg", "RightHip")
	local leftHip = joint(character, "LeftUpperLeg", "LeftHip")
	local rightKnee = joint(character, "RightLowerLeg", "RightKnee")
	local leftKnee = joint(character, "LeftLowerLeg", "LeftKnee")
	local function set(info, offset)
		if info then
			TweenService:Create(info.Target, TweenInfo.new(0.1, Enum.EasingStyle.Quad), { [info.Prop] = L.posed(info, offset) }):Play()
		end
	end
	if on then
		-- slide: hips down low, body leaning back a little, BOTH legs bent
		-- (knees forward, shins folded back) like a crouched slide
		set(root, CFrame.new(0, -1.35, 0) * CFrame.Angles(math.rad(14), 0, 0))
		set(rightHip, CFrame.Angles(math.rad(62), 0, math.rad(8)))
		set(rightKnee, CFrame.Angles(math.rad(-85), 0, 0))
		set(leftHip, CFrame.Angles(math.rad(48), 0, math.rad(-10)))
		set(leftKnee, CFrame.Angles(math.rad(-100), 0, 0))
		-- The attribute is the time the slide runs OUT, not just a flag: if the
		-- "slide off" message never arrives, everyone's legs still go back to the
		-- walk animation on their own instead of sticking in a crouch.
		character:SetAttribute("Sliding", now() + Config.SlideTime + 0.35)
		-- dust kicked up behind you
		local rootPart = character:FindFirstChild("HumanoidRootPart")
		if rootPart and not rootPart:FindFirstChild("SlideDust") then
			local humanoid = character:FindFirstChildOfClass("Humanoid")
			local drop = (humanoid and humanoid.HipHeight or 2) + rootPart.Size.Y / 2
			local at = make("Attachment", { Name = "SlideDust", Position = Vector3.new(0, -drop + 0.2, 0.6) }, rootPart)
			make("ParticleEmitter", {
				Color = ColorSequence.new(Color3.fromRGB(205, 190, 165), Color3.fromRGB(150, 140, 125)),
				Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(1, 3.2) }),
				Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 1) }),
				Lifetime = NumberRange.new(0.45, 0.8),
				Rate = 70,
				Speed = NumberRange.new(3, 7),
				SpreadAngle = Vector2.new(35, 20),
				EmissionDirection = Enum.NormalId.Back,
				Acceleration = Vector3.new(0, 4, 0),
				Drag = 3,
				RotSpeed = NumberRange.new(-60, 60),
				Rotation = NumberRange.new(0, 360),
				LightInfluence = 1,
			}, at)
		end
	else
		for _, info in ipairs({ root, rightHip, leftHip, rightKnee, leftKnee }) do
			set(info, CFrame.new())
		end
		character:SetAttribute("Sliding", nil)
		local rootPart = character:FindFirstChild("HumanoidRootPart")
		local dust = rootPart and rootPart:FindFirstChild("SlideDust")
		if dust then
			dust.Name = "SlideDustFading"
			local emitter = dust:FindFirstChildOfClass("ParticleEmitter")
			if emitter then
				emitter.Enabled = false
			end
			Debris:AddItem(dust, 1)
		end
	end
end

-- Reloading: the left hand drops to the gun, pulls the mag, slaps a new one in
function L.reloadPose(character, duration)
	local left = joint(character, "LeftUpperArm", "LeftShoulder")
	local right = joint(character, "RightUpperArm", "RightShoulder")
	if not left or not right then
		return
	end
	local gunLeft = CFrame.Angles(0, math.rad(-38), 0) * CFrame.Angles(math.rad(80), 0, 0)
	local steps = {
		{ left, CFrame.Angles(math.rad(25), 0, math.rad(-15)), 0.25 },
		{ right, CFrame.Angles(math.rad(60), 0, math.rad(15)), 0.15 },
		{ left, CFrame.Angles(0, math.rad(-30), 0) * CFrame.Angles(math.rad(55), 0, 0), 0.25 },
		{ left, gunLeft, 0.15 },
		{ right, CFrame.Angles(math.rad(88), 0, 0), 0.15 },
	}
	local scale = (duration or 1.5) / 0.95
	task.spawn(function()
		for _, step in ipairs(steps) do
			local info = step[1]
			TweenService:Create(info.Target, TweenInfo.new(step[3] * scale, Enum.EasingStyle.Quad), { [info.Prop] = L.posed(info, step[2]) }):Play()
			task.wait(step[3] * scale)
		end
	end)
end

R.PoseRemote.OnServerEvent:Connect(function(player, kind, value)
	local character = player.Character
	if not character then
		return
	end
	if kind == "Slide" then
		L.slidePose(character, value == true)
	elseif kind == "Reload" then
		L.reloadPose(character, math.clamp(tonumber(value) or 1.5, 0.3, 4))
	elseif kind == "Aim" and type(value) == "number" and value == value then
		-- aim up / down: the arms follow where you point the gun
		local pitch = math.clamp(value, -Config.AimPitchLimit, Config.AimPitchLimit)
		if math.abs((character:GetAttribute("AimPitch") or 0) - pitch) > 0.03 then
			character:SetAttribute("AimPitch", pitch)
			local held = heldWeapon[player]
			if held and held.Model.Parent and not Config.Weapons[held.Id].Melee then
				L.holdPose(character, "Gun")
			end
		end
	elseif kind == "ADS" then
		-- aiming down sights (looks only: damage and spread are unchanged)
		local on = value == true or nil
		if character:GetAttribute("ADS") ~= on then
			character:SetAttribute("ADS", on)
			local held = heldWeapon[player]
			if held and held.Model.Parent and not Config.Weapons[held.Id].Melee then
				L.holdPose(character, "Gun")
			end
		end
	end
end)

local function showHeldWeapon(player, id)
	local held = heldWeapon[player]
	if held and held.Id == id and held.Model.Parent then
		return
	end
	if held then
		held.Model:Destroy()
		heldWeapon[player] = nil
	end
	local character = player.Character
	if not id and character then
		L.holdPose(character, nil)
		character:SetAttribute("HoldingGun", nil)
	end
	local hand = character and (character:FindFirstChild("RightHand") or character:FindFirstChild("Right Arm"))
	local weapon = id and Config.Weapons[id]
	if not hand or not weapon then
		return
	end
	-- Body/Trim/Dark/Glow plus any moving parts (mag, bolt...); stand-in mesh until its own exists
	local model = assembleModel(Config.WeaponMeshNames(id, ReplicatedStorage:FindFirstChild("Models")), hand.CFrame, nil, "center")
	if not model then
		return
	end
	model.Name = "HeldWeapon"
	model:ScaleTo(model:GetScale() * (weapon.HoldScale or 1.05))
	if weapon.Textured then
		-- baked SurfaceAppearance textures: only the glow parts get painted (as plain neon)
		for _, part in ipairs(model:GetDescendants()) do
			if part:IsA("SurfaceAppearance") and string.match(part.Parent.Name, "Glow$") then
				part:Destroy()
			end
		end
	end
	paintBySuffix(model, {
		Body = { weapon.Body, Enum.Material.Metal },
		Trim = { weapon.Trim, Enum.Material.Metal },
		Dark = { weapon.Dark, Enum.Material.Metal },
		Glow = { weapon.Glow, Enum.Material.Neon },
	})
	-- grip sits in the hand: barrel / blade along the arm (forward once the arm is
	-- raised), the gun's top facing up, its body a bit ahead of and above the fist
	local bbCF, size = model:GetBoundingBox()
	-- The meshes run barrel-along +Z out of Blender; spin them so the barrel
	-- points down the arm rather than back over the shoulder.
	local grip = hand.CFrame
		* L.gunInHand(character)
		* CFrame.new(0, size.Y * 0.2, size.Z * (weapon.Melee and 0.42 or 0.18) + hand.Size.Y / 2 + 0.1)
	model:PivotTo(grip * bbCF:ToObjectSpace(model:GetPivot()))
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") then
			part.Anchored = false
			part.Massless = true
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
			make("WeldConstraint", { Part0 = hand, Part1 = part }, part)
		end
	end
	model.Parent = character
	heldWeapon[player] = { Id = id, Model = model }
	L.applyHold(player)
end

-- Arms up (aiming) whenever a weapon is out: at home (armed with Q), in raids and in PvP.
-- (It used to be raids / PvP only, which left the arms hanging at home and the
-- tracers starting from the lowered gun.)
function L.applyHold(player)
	local character = player.Character
	local held = heldWeapon[player]
	if not character then
		return
	end
	if held and held.Model.Parent then
		local melee = Config.Weapons[held.Id].Melee
		character:SetAttribute("HoldingGun", not melee)
		L.holdPose(character, melee and "Melee" or "Gun")
	else
		character:SetAttribute("HoldingGun", nil)
		L.holdPose(character, nil)
	end
end

-- A sword swing: a quick glowing arc in front of the player
local function slashEffect(origin, direction, range, color)
	local arc = make("Part", {
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		CastShadow = false,
		Size = Vector3.new(range * 1.3, 0.15, 1.2),
		CFrame = CFrame.lookAt(origin, origin + direction) * CFrame.new(0, -0.5, -range * 0.55) * CFrame.Angles(0, 0, math.rad(math.random(-35, 35))),
		Color = color,
		Material = Enum.Material.Neon,
		Transparency = 0.15,
	}, worldFolder)
	TweenService:Create(arc, TweenInfo.new(0.18), { Transparency = 1, Size = arc.Size * Vector3.new(1.2, 1, 2) }):Play()
	Debris:AddItem(arc, 0.2)
end

-- A gun shot or sword swing. Hits airships any time; in a raid it also hits defenders.
R.FireRemote.OnServerEvent:Connect(function(player, origin, direction, clientMuzzle)
	local plot = combatPlot[player]
	local mode = player:GetAttribute("Combat")
	if typeof(origin) ~= "Vector3" or typeof(direction) ~= "Vector3" or direction.Magnitude < 0.01 then
		return
	end
	local weaponId, level = equippedWeapon(player)
	local weapon = Config.WeaponStats(weaponId, level) -- every stat at the player's upgrade level
	local clockNow = os.clock()
	if clockNow - (lastShot[player] or 0) < weapon.FireRate * 0.8 then
		return
	end
	lastShot[player] = clockNow

	local character = player.Character
	local head = character and character:FindFirstChild("Head")
	local _, humanoid = aliveRoot(player)
	if not head or not humanoid then
		return
	end
	if (origin - head.Position).Magnitude > 12 then
		origin = head.Position
	end

	local damage = Config.WeaponDamage(weaponId, level, playerData[player]) -- faction weapon-damage bonus
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { character, worldFolder }
	local anyHit, anyKill = false, false
	local struck = {} -- one hit per target per swing / pellet volley
	-- section R: damage type, sniper body-shot cap, headshot eligibility, hit-marker kind
	local damageType = Config.WeaponDamageType(weaponId)
	local isSniper = weapon.Class == "Sniper Rifle"
	local headMult = weapon.Headshot or 2 -- 2, up to 2.25 (2.2 snipers) with upgrades; 1 = no bonus
	local canHeadshot = not weapon.Melee and headMult > 1
	local hitKind = nil -- strongest of "shield" < "health" < "break" this shot (kills: anyKill)
	local function noteHit(kind)
		local rank = { none = 0, shield = 1, health = 2, ["break"] = 3 }
		if (rank[kind] or 0) > (rank[hitKind] or 0) then
			hitKind = kind
		end
	end
	-- a player's humanoid takes a hit through L.damagePlayer; PvP hands the health damage to PvPHook
	local function hitPlayer(targetHumanoid, raw, head, hook)
		local target = Players:GetPlayerFromCharacter(targetHumanoid.Parent)
		local healthDamage, kind = L.damagePlayer(target, targetHumanoid, raw, { Type = damageType, Head = head, HeadMult = headMult, Sniper = isSniper })
		noteHit(kind)
		if hook then
			local ok, killed = pcall(hook.Invoke, hook, "Hit", player, targetHumanoid, healthDamage)
			if ok and killed ~= nil then
				anyHit = true
				anyKill = anyKill or killed == true
			elseif kind == "shield" or kind == "break" then
				anyHit = true
			end
		elseif healthDamage > 0 then
			targetHumanoid:TakeDamage(healthDamage)
			anyHit = true
			anyKill = anyKill or targetHumanoid.Health <= 0
		else
			anyHit = anyHit or kind ~= "none"
		end
	end

	local function hitResult(result, hitPosition)
		if weapon.Splash and result then
			smallBlast(hitPosition, weapon.Splash, weapon.Tracer)
			if mode == "PvP" then
				local hook = game:GetService("ServerStorage"):FindFirstChild("PvPHook")
				if hook and L.pshieldActive(player) then
					-- section R: splash goes through each target's shield, so it is resolved per player
					-- here (60% to players, as before) and each one handed to PvPHook as a "Hit"
					for _, other in ipairs(Players:GetPlayers()) do
						local otherCharacter = other.Character
						local otherRoot = otherCharacter and otherCharacter:FindFirstChild("HumanoidRootPart")
						local otherHumanoid = otherCharacter and otherCharacter:FindFirstChildOfClass("Humanoid")
						if other ~= player and otherRoot and otherHumanoid and otherHumanoid.Health > 0 and other:GetAttribute("Combat") == "PvP" and (otherRoot.Position - hitPosition).Magnitude <= weapon.Splash then
							hitPlayer(otherHumanoid, damage * 0.6, false, hook)
						end
					end
				elseif hook then
					local ok, hits, kills = pcall(hook.Invoke, hook, "Splash", player, hitPosition, weapon.Splash, damage * 0.6)
					if ok and hits then
						anyHit = anyHit or hits > 0
						anyKill = anyKill or (kills or 0) > 0
					end
				end
			end
			for _, ship in ipairs(airships) do
				if not ship.Gone and (ship.Hull.Position - hitPosition).Magnitude <= weapon.Splash + 25 then
					damageShip(ship, player, damage)
					anyHit = true
				end
			end
		end
		if not result then
			return
		end
		local part = result.Instance
		local ship = shipByPart[part]
		if ship and not weapon.Splash then
			if weapon.Melee and struck[ship] then
				return
			end
			struck[ship] = true
			damageShip(ship, player, damage)
			anyHit = true
			anyKill = anyKill or ship.Gone
		elseif mode == "PvP" then
			-- PvP City (PvPCity script): it decides who can hurt who and handles kills
			local model = part:FindFirstAncestorOfClass("Model")
			local targetHumanoid = model and model:FindFirstChildOfClass("Humanoid")
			local hook = game:GetService("ServerStorage"):FindFirstChild("PvPHook")
			if targetHumanoid and hook and targetHumanoid.Health > 0 and not (weapon.Melee and struck[targetHumanoid]) then
				struck[targetHumanoid] = true
				hitPlayer(targetHumanoid, damage, canHeadshot and part.Name == "Head", hook)
			end
		elseif plot and mode then
			local record = defenseByPart[part]
			if record then
				if mode == "Raid" and record.Plot == plot and not (weapon.Melee and struck[record]) then
					struck[record] = true
					anyKill = damageDefense(record, damage * 1.25) or anyKill
					anyHit = true
				end
			else
				local model = part:FindFirstAncestorOfClass("Model")
				local target = model and Players:GetPlayerFromCharacter(model)
				if target and target ~= player and combatPlot[target] == plot and target:GetAttribute("Combat") ~= mode then
					local targetHumanoid = model:FindFirstChildOfClass("Humanoid")
					if targetHumanoid and targetHumanoid.Health > 0 and not (weapon.Melee and struck[targetHumanoid]) then
						struck[targetHumanoid] = true
						hitPlayer(targetHumanoid, damage, canHeadshot and part.Name == "Head", nil)
					end
				end
			end
		end
	end

	if weapon.Melee then
		-- a fan of short rays covers the blade's sweep
		local forward = direction.Unit
		local flat = CFrame.lookAt(Vector3.zero, forward)
		for i = -3, 3 do
			local unit = (flat * CFrame.Angles(0, math.rad(i * 12), 0)).LookVector
			local result = workspace:Raycast(origin, unit * weapon.Range, params)
			hitResult(result, result and result.Position)
		end
		slashEffect(origin, forward, weapon.Range, weapon.Glow)
		L.swingPose(character)
	else
		-- tracers start at the muzzle of the gun in your hand (the far end along your aim).
		-- The shooter's own client knows where its gun is right now (the server's copy lags
		-- behind while you move), so use that if it's sensible.
		local muzzle = nil
		local held = heldWeapon[player]
		if typeof(clientMuzzle) == "Vector3" and (clientMuzzle - head.Position).Magnitude < 10 then
			muzzle = clientMuzzle
		elseif held and held.Model.Parent then
			local best = -math.huge
			local aim = direction.Unit
			for _, part in ipairs(held.Model:GetDescendants()) do
				if part:IsA("BasePart") then
					local half = part.Size / 2
					for _, corner in ipairs({ Vector3.new(half.X, half.Y, half.Z), Vector3.new(-half.X, half.Y, half.Z), Vector3.new(half.X, -half.Y, half.Z), Vector3.new(half.X, half.Y, -half.Z), Vector3.new(-half.X, -half.Y, half.Z), Vector3.new(-half.X, half.Y, -half.Z), Vector3.new(half.X, -half.Y, -half.Z), Vector3.new(-half.X, -half.Y, -half.Z) }) do
						local point = part.CFrame:PointToWorldSpace(corner)
						local d = (point - origin):Dot(aim)
						if d > best then
							best = d
							muzzle = point
						end
					end
				end
			end
		end
		if muzzle then
			-- muzzle flash at the end of the barrel
			local flash = make("Part", { Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Shape = Enum.PartType.Ball, Size = Vector3.one * 0.9, Position = muzzle, Color = weapon.Tracer, Material = Enum.Material.Neon, Transparency = 0.1 })
			flash:SetAttribute("Shooter", player.UserId)
			flash.Parent = worldFolder
			make("PointLight", { Color = weapon.Tracer, Range = 8, Brightness = 3 }, flash)
			Debris:AddItem(flash, 0.06)
		end
		local function volley()
			local spread = L.bloomSpread(player, weapon) -- recoil bloom (section R)
			for _ = 1, weapon.Pellets do
				local unit = (direction.Unit + Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * spread * 2).Unit
				local result = workspace:Raycast(origin, unit * weapon.Range, params)
				local hitPosition = result and result.Position or (origin + unit * weapon.Range)
				tracer(muzzle or (origin + unit * 2 - Vector3.new(0, 0.4, 0)), hitPosition, weapon.Tracer, player)
				hitResult(result, hitPosition)
			end
		end
		volley()
		if weapon.Burst and weapon.Burst > 1 then
			task.spawn(function()
				for _ = 2, weapon.Burst do
					task.wait(0.07)
					if not aliveRoot(player) then
						break
					end
					anyHit, anyKill, hitKind = false, false, nil
					volley()
					if anyHit then
						fire(R.HitMarker, player, anyKill, hitKind)
					end
				end
			end)
		end
	end
	if anyHit then
		fire(R.HitMarker, player, anyKill, hitKind)
	end
end)

-- Which slot you're holding (1-4) and whether your weapon is out
R.SlotRemote.OnServerEvent:Connect(function(player, slot, armed)
	if type(slot) == "number" and slot >= 1 and slot <= #Config.WeaponSlots and slot % 1 == 0 then
		activeSlot[player] = slot
	end
	local out = armed == true or player:GetAttribute("Combat") ~= nil
	showHeldWeapon(player, out and (equippedWeapon(player)) or nil)
end)

Players.PlayerRemoving:Connect(function(player)
	heldWeapon[player] = nil
end)

-- Buy / upgrade / equip personal weapons. Each weapon goes in its own slot.
R.WeaponRemote.OnServerInvoke = function(player, action, id)
	local data = playerData[player]
	local weapon = type(id) == "string" and Config.Weapons[id]
	if not data or not weapon then
		return false, "Unknown weapon."
	end
	local slot = Config.WeaponSlotIndex(id)
	if not Config.WeaponAllowed(id, data) then
		-- faction signature weapon: buy, upgrade and equip are for that faction only
		return false, "Only the " .. (Config.WeaponFactionName(id) or "right faction") .. " can use the " .. weapon.Name .. "."
	end
	if action == "Buy" then
		if data.Weapons[id] then
			return false, "You already own it."
		end
		local price = Config.WeaponPrice(id, data)
		if data.Cash < price then
			return false, "Not enough cash."
		end
		data.Cash -= price
		data.Weapons[id] = 0
		data.Loadout[slot] = id -- new toys go straight into your hands
	elseif action == "Upgrade" then
		local level = data.Weapons[id]
		if not level then
			return false, "Buy it first."
		end
		if level >= Config.WeaponMaxLevelFor(id) then
			return false, "Already maxed out!"
		end
		if level >= Config.WeaponFreeLevels(id) and not L.hasWeaponPremium(player, id) then
			-- levels 10-16: the weapon's premium unlock (game pass) or its faction bundle
			local passId = Config.WeaponPassId(id)
			local levels = Config.WeaponLevelData(id)
			if passId > 0 then
				MarketplaceService:PromptGamePassPurchase(player, passId)
				return false, string.format("Premium levels %d-%d: unlock the %s for R$ %d.", Config.WeaponFreeLevels(id) + 1, Config.WeaponMaxLevelFor(id), weapon.Name, levels and levels.Robux or 0)
			end
			return false, "Premium levels aren't on sale yet."
		end
		local cost = Config.WeaponUpgradeCost(id, level, data)
		if data.Cash < cost then
			return false, "Not enough cash."
		end
		data.Cash -= cost
		data.Weapons[id] = level + 1
	elseif action == "Equip" then
		if not data.Weapons[id] then
			return false, "Buy it first."
		end
		data.Loadout[slot] = id
	else
		return false, "Unknown action."
	end
	if heldWeapon[player] then
		showHeldWeapon(player, (equippedWeapon(player)))
	end
	refresh(player)
	return true
end
end -- personal weapons

-- Premium weapon levels (10-16): game passes, checked once per pass and cached for the session.
-- Never saved: the pass itself is the record. In Studio every premium level is open for testing.
L.passOwned = {} -- [player] = { [passId] = true / false }
function L.ownsPass(player, passId)
	if not passId or passId <= 0 then
		return false
	end
	local owned = L.passOwned[player]
	if not owned then
		owned = {}
		L.passOwned[player] = owned
	end
	if owned[passId] == nil then
		local ok, result = pcall(MarketplaceService.UserOwnsGamePassAsync, MarketplaceService, player.UserId, passId)
		if not ok then
			return false -- try again next time
		end
		owned[passId] = result == true
	end
	return owned[passId]
end
function L.hasWeaponPremium(player, id)
	if RunService:IsStudio() then
		return true
	end
	local weapon = Config.Weapons[id]
	local bundle = weapon and weapon.Faction and Config.FactionBundlePass[weapon.Faction] or 0
	return L.ownsPass(player, Config.WeaponPassId(id)) or L.ownsPass(player, bundle)
end
-- for the client's shop (only reads what's cached, never waits)
function L.weaponPremiumList(player)
	local list = {}
	local owned = L.passOwned[player] or {}
	for id, weapon in pairs(Config.Weapons) do
		if Config.WeaponLevelData(id) then
			local bundle = weapon.Faction and Config.FactionBundlePass[weapon.Faction] or 0
			if RunService:IsStudio() or owned[Config.WeaponPassId(id)] or owned[bundle] then
				list[id] = true
			end
		end
	end
	return list
end
Players.PlayerAdded:Connect(function(player)
	-- warm the cache for this player's passes so the shop shows them straight away
	for id in pairs(Config.WeaponPasses) do
		L.ownsPass(player, Config.WeaponPassId(id))
	end
	for _, passId in pairs(Config.FactionBundlePass) do
		L.ownsPass(player, passId)
	end
	if playerData[player] then
		refresh(player)
	end
end)
Players.PlayerRemoving:Connect(function(player)
	L.passOwned[player] = nil
end)
MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(player, passId, purchased)
	if purchased then
		L.passOwned[player] = L.passOwned[player] or {}
		L.passOwned[player][passId] = true
		fire(R.Notify, player, "Premium weapon levels unlocked!")
		refresh(player)
	end
end)

-- Ride a nuke to your target's island and land straight into a raid.
local function rideNuke(player)
	local data = playerData[player]
	local plot = playerPlot[player]
	if not data or not plot then
		return false, "Still loading..."
	end
	local victim, targetPlot = targetPlotFor(player)
	if not victim then
		return false, "Pick a player as your TARGET first, then ride a nuke to their island."
	end
	local ok, why = canRaid(player, victim)
	if not ok then
		return false, why
	end
	if not isWorking(plot, "Launch") then
		return false, "Launch Control is wrecked! Repair it first."
	end
	if now() < plot.NextLaunch then
		return false, "Silo is reloading!"
	end
	plot.NextLaunch = now() + Config.Cooldown(data)
	riding[player] = true
	local root = aliveRoot(player)
	root.Anchored = true
	fire(R.Notify, victim, "⚠ " .. L.withCountry(player) .. " is RIDING A NUKE to your island!")
	local payout = math.floor(payoutFor(player) * 1.25)
	task.spawn(function()
		local hit, landing = fireNuke(player, plot.Pads[1].Top + Vector3.new(0, 4, 0), targetPlot, payout, false, true)
		riding[player] = nil
		local landedRoot = aliveRoot(player)
		if landedRoot then
			landedRoot.Anchored = false
		end
		if not player.Parent then
			return
		end
		local stillOk, reason = canRaid(player, victim)
		if hit and landing and stillOk then
			beginRaid(player, victim, landing)
		else
			if player.Character and playerPlot[player] then
				player.Character:PivotTo(playerPlot[player].SpawnCFrame)
			end
			fire(R.Notify, player, "Raid called off: " .. tostring(reason or "the nuke didn't make it"))
		end
	end)
	pushState(player)
	return true
end

local function buySkill(player, id, currency)
	local data = playerData[player]
	local plot = playerPlot[player]
	if not data or not plot then
		return false, "Still loading..."
	end
	local skill = type(id) == "string" and Config.Skills[id]
	if not skill then
		return false, "Unknown skill."
	end
	local level = data.Skills[id]
	if level >= skill.Max then
		return false, "Already maxed out!"
	end
	if not Config.SkillUnlocked(data, id) then
		return false, "Locked! Upgrade the skills above it first."
	end
	if skill.RobuxOnly then
		return false, skill.Name .. " is Robux only."
	end
	if false then -- (silos come from rank / Robux now, not the Salvo skill)
		return false, string.format("Reach Rank %d to build another nuke station.", (level + 1) * 5)
	end
	local cost = Config.SkillCost(id, level, data)
	if data.Cash < cost then
		return false, "Not enough cash. Upgrade your Reactor!"
	end
	data.Cash -= cost
	data.Skills[id] = level + 1
	if id == "Salvo" then
		rebuildLaunch(plot, data)
	end
	fire(R.Notify, player, skill.Name .. " upgraded to Lv " .. data.Skills[id] .. "!")
	refresh(player)
	return true
end

local function onDepotPrompt(plot, id, who)
	if who ~= plot.Owner then
		fire(R.Notify, who, "That's not your Weapons Depot.")
		return
	end
	local data = playerData[who]
	if not data then
		return
	end
	if not isWorking(plot, "Depot") then
		fire(R.Notify, who, "Your Weapons Depot is wrecked! Repair it first.")
		return
	end
	local freeStrike = id == "Airstrike" and (data.Upgrades.AirWing or 0) > 0 and now() >= (plot.AirWingReadyAt or 0)
	if not freeStrike and (data.Specials[id] or 0) <= 0 then
		local product = Config.Products[id]
		if product and product.Id ~= 0 then
			MarketplaceService:PromptProductPurchase(who, product.Id)
		else
			fire(R.Notify, who, "You have no " .. Config.Specials[id].Name .. ". Get them in SHOP > ARSENAL.")
		end
		return
	end
	if id == "Hannibal" then
		local ok, message = useSpecial(who, id, nil)
		if not ok and message then
			fire(R.Notify, who, message)
		end
	else
		fire(R.OpenPickerRemote, who, id)
	end
end

-- Robux upgrades: remember what the player clicked, prompt the right-priced
-- product, and apply +1 level when the receipt comes in.
local pendingRobux = {} -- [player] = { Kind, Id }

local function robuxUpgradeAllowed(player, kind, id)
	local data = playerData[player]
	if not data then
		return false, "Still loading..."
	end
	if kind == "Skill" then
		local skill = type(id) == "string" and Config.Skills[id]
		if not skill then
			return false, "Unknown skill."
		end
		local level = data.Skills[id]
		if level >= skill.Max then
			return false, "Already maxed out!"
		end
		if not Config.SkillUnlocked(data, id) then
			return false, "Locked! Upgrade the skills above it first."
		end
		if false then -- (silos come from rank / Robux now, not the Salvo skill)
			return false, string.format("Reach Rank %d to build another nuke station.", (level + 1) * 5)
		end
		return true, level
	end
	local info = type(id) == "string" and Config.Upgrades[id]
	if not info then
		return false, "Unknown upgrade."
	end
	local level = data.Upgrades[id]
	if level >= Config.UpgradeMax(id, data) then
		return false, "Already maxed out!"
	end
	if id == "AATurrets" and level >= Config.MaxAATurrets(data.Rank) then
		return false, string.format("Reach Rank %d to unlock another anti-air turret.", level * 3)
	end
	return true, level
end

promptRobuxUpgrade = function(player, kind, id)
	local ok, levelOrMessage = robuxUpgradeAllowed(player, kind, id)
	if not ok then
		return false, levelOrMessage
	end
	local _, tier = Config.RobuxUpgradePrice(kind, id, levelOrMessage)
	local product = Config.Products["Upgrade" .. tier]
	if product.Id == 0 and RunService:IsStudio() then
		pendingRobux[player] = { Kind = kind, Id = id }
		return L.applyRobuxUpgrade(player) -- test it in Studio before the products exist
	end
	if product.Id == 0 then
		return false, "Robux upgrades aren't set up yet. Add the Upgrade product IDs in Config."
	end
	pendingRobux[player] = { Kind = kind, Id = id }
	MarketplaceService:PromptProductPurchase(player, product.Id)
	return true
end

local function applyRobuxUpgrade(player)
	return L.applyRobuxUpgrade(player)
end
function L.applyRobuxUpgrade(player)
	local pending = pendingRobux[player]
	pendingRobux[player] = nil
	local data = playerData[player]
	local plot = playerPlot[player]
	if not pending or not data or not plot then
		return false
	end
	local ok = robuxUpgradeAllowed(player, pending.Kind, pending.Id)
	if not ok then
		return false
	end
	if pending.Kind == "Skill" then
		data.Skills[pending.Id] += 1
		if pending.Id == "Salvo" then
			rebuildLaunch(plot, data)
		end
		fire(R.Notify, player, Config.Skills[pending.Id].Name .. " upgraded to Lv " .. data.Skills[pending.Id] .. "!")
	else
		-- reuse the normal upgrade path for rebuilding, at no cash cost
		local id = pending.Id
		local cost = Config.UpgradeCost(id, data.Upgrades[id], data) -- same price buyUpgrade charges
		data.Cash += cost
		buyUpgrade(player, id, "Cash")
	end
	refresh(player)
	return true
end

---------------------------------------------------------------------------
-- Spin wheel and skins
---------------------------------------------------------------------------
local function prizeInfo(prize, player)
	local data = playerData[player]
	if prize.Kind == "Cash" then
		local amount = payoutFor(player) * prize.Payouts
		return "$" .. Config.Format(amount) .. " Cash", prize.Rarity, amount
	elseif prize.Kind == "Uranium" then
		local amount = prize.Amount * (1 + data.Upgrades.CountrySize)
		return Config.Format(amount) .. " Uranium", prize.Rarity, amount
	elseif prize.Kind == "RocketSkin" then
		local skin = Config.RocketSkins[prize.Id]
		return skin.Name .. " Rocket", skin.Rarity
	elseif prize.Kind == "CountrySkin" then
		local skin = Config.CountrySkins[prize.Id]
		return skin.Name .. " Country", skin.Rarity
	elseif prize.Kind == "JetSkin" then
		local skin = Config.JetSkins[prize.Id]
		return skin.Name .. " Jet", skin.Rarity
	elseif prize.Kind == "Special" then
		return Config.Specials[prize.Id].Name, prize.Rarity
	end
	return "?", "Common"
end

local function rollPrize()
	local total = 0
	for _, prize in ipairs(Config.WheelPrizes) do
		total += prize.Weight
	end
	local roll = math.random() * total
	for index, prize in ipairs(Config.WheelPrizes) do
		roll -= prize.Weight
		if roll <= 0 then
			return index, prize
		end
	end
	return #Config.WheelPrizes, Config.WheelPrizes[#Config.WheelPrizes]
end

local function spin(player)
	local data = playerData[player]
	local plot = playerPlot[player]
	if not data or not plot then
		return nil, "Still loading..."
	end
	local free = os.time() >= data.LastFreeSpin + Config.FreeSpinInterval
	if free then
		data.LastFreeSpin = os.time()
	elseif data.Spins > 0 then
		data.Spins -= 1
	else
		return nil, "No spins left. Your next free spin is coming, or buy more!"
	end

	local index, prize = rollPrize()
	local name, rarity, amount = prizeInfo(prize, player)
	local duplicate = false
	if prize.Kind == "Cash" then
		data.Cash += amount
	elseif prize.Kind == "Uranium" then
		data.Uranium += amount
	elseif prize.Kind == "RocketSkin" then
		if data.RocketSkins[prize.Id] then
			duplicate = true
			data.Cash += payoutFor(player) * Config.DuplicatePayouts[rarity]
		else
			data.RocketSkins[prize.Id] = true
		end
	elseif prize.Kind == "CountrySkin" then
		if data.CountrySkins[prize.Id] then
			duplicate = true
			data.Cash += payoutFor(player) * Config.DuplicatePayouts[rarity]
		else
			data.CountrySkins[prize.Id] = true
		end
	elseif prize.Kind == "JetSkin" then
		if data.JetSkins[prize.Id] then
			duplicate = true
			data.Cash += payoutFor(player) * Config.DuplicatePayouts[rarity]
		else
			data.JetSkins[prize.Id] = true
		end
	elseif prize.Kind == "Special" then
		data.Specials[prize.Id] += 1
	end
	refresh(player)
	return {
		Index = index,
		Name = name,
		Rarity = rarity,
		Duplicate = duplicate,
		DuplicateCash = duplicate and payoutFor(player) * Config.DuplicatePayouts[rarity] or 0,
	}
end

local function equipSkin(player, kind, id)
	local data = playerData[player]
	local plot = playerPlot[player]
	if not data or not plot or type(id) ~= "string" then
		return false, "Still loading..."
	end
	if kind == "Rocket" and data.RocketSkins[id] and Config.RocketSkins[id] then
		data.EquippedRocket = id
		rebuildLaunch(plot, data)
	elseif kind == "Country" and data.CountrySkins[id] and Config.CountrySkins[id] then
		data.EquippedCountry = id
		buildCountry(plot, data)
	elseif kind == "Jet" and data.JetSkins[id] and Config.JetSkins[id] then
		data.EquippedJet = id
	elseif kind == "Floor" and data.Floors[id] and Config.Floors[id] then
		data.EquippedFloor = id
		buildCountry(plot, data)
		L.buildExpansions(plot, data)
	else
		return false, "You don't own that skin yet."
	end
	refresh(player)
	return true
end

local function buySkin(player, kind, id)
	local data = playerData[player]
	if not data or type(id) ~= "string" then
		return false, "Still loading..."
	end
	if kind == "Floor" or kind == "FloorRobux" then
		local floor = Config.Floors[id]
		if not floor then
			return false, "Unknown floor."
		end
		if data.Floors[id] then
			return false, "You already own it."
		end
		if kind == "FloorRobux" then
			local product = Config.Products["Floor" .. tostring(floor.RobuxTier or 1)]
			if not product or product.Id == 0 then
				return false, "Robux floors aren't set up yet. Use uranium!"
			end
			pendingRobux[player] = { Kind = "Floor", Id = id }
			MarketplaceService:PromptProductPurchase(player, product.Id)
			return true, "prompted"
		end
		if data.Uranium < floor.Uranium then
			return false, "Not enough uranium. Shoot down airships and do quests!"
		end
		data.Uranium -= floor.Uranium
		data.Floors[id] = true
		equipSkin(player, "Floor", id)
		return true
	end
	local skin = kind == "Rocket" and Config.RocketSkins[id] or (kind == "Country" and Config.CountrySkins[id]) or (kind == "Jet" and Config.JetSkins[id]) or nil
	local owned = kind == "Rocket" and data.RocketSkins or (kind == "Jet" and data.JetSkins or data.CountrySkins)
	if not skin then
		return false, "Unknown skin."
	end
	if owned[id] then
		return false, "You already own it."
	end
	if not skin.CashPrice then
		return false, "This skin only drops from the wheel!"
	end
	if data.Cash < skin.CashPrice then
		return false, "Not enough cash."
	end
	data.Cash -= skin.CashPrice
	owned[id] = true
	refresh(player)
	return true
end

---------------------------------------------------------------------------
-- Upgrades and rebirth
---------------------------------------------------------------------------
buyUpgrade = function(player, id, currency)
	local data = playerData[player]
	local plot = playerPlot[player]
	if not data or not plot then
		return false, "Still loading..."
	end
	if type(id) ~= "string" or not Config.Upgrades[id] or Config.Upgrades[id].Hidden then
		return false, "Unknown upgrade."
	end
	local level = data.Upgrades[id]
	if level >= Config.UpgradeMax(id, data) then
		return false, "Already maxed out!"
	end
	if id == "AATurrets" and level >= Config.MaxAATurrets(data.Rank) then
		return false, string.format("Reach Rank %d to unlock another anti-air turret.", level * 3)
	end
	local cost = Config.UpgradeCost(id, level, data)
	if data.Cash < cost then
		return false, "Not enough cash."
	end
	data.Cash -= cost
	data.Upgrades[id] = level + 1
	addXP(player, Config.XP.Upgrade)
	progressQuest(player, "Upgrades")
	if id == "Reactor" then
		progressQuest(player, "ReactorUpgrade")
	end

	-- first level of an upgrade puts its building on the island
	if L.raiseBuilding(plot, data, player, L.UPGRADE_BUILDING[id]) then
		fire(R.Notify, player, (Config.BuildingNames[L.UPGRADE_BUILDING[id]] or "A building") .. " built!")
	end

	if id == "Drills" then
		rebuildMine(plot, data)
	elseif id == "Reactor" then
		rebuildReactor(plot, data)
	elseif id == "AATurrets" or id == "TurretPower" then
		rebuildAirDefense(plot, data)
	elseif id == "Soldiers" or id == "TroopTurrets" then
		if not plot.Raider then
			rebuildBarracks(plot, data)
		end
	elseif id == "Boat" then
		rebuildDock(plot, data)
	elseif id == "Expansion" then
		L.buildExpansions(plot, data)
		fire(R.Notify, player, "New island! Walk over the bridge, and move buildings onto it (press T at a building).")
	elseif id == "CountrySize" then
		buildCountry(plot, data)
		fire(R.Notify, player, "Your country grew into " .. Config.Country(data).Name .. "!")
	end
	fire(R.Notify, player, Config.Upgrades[id].Name .. " upgraded to Lv " .. data.Upgrades[id] .. "!")
	refresh(player)
	return true
end

-- Normal rebirth: stats (cash, upgrade and skill levels) reset, but everything you
-- bought stays: skins, weapons, turret types, jets, specials, Auto-Launcher.
-- Safe rebirth (Robux): keeps your stats and cash as well.
local function rebirth(player, safe)
	local data = playerData[player]
	local plot = playerPlot[player]
	if not data or not plot then
		return false, "Still loading..."
	end
	local cost = Config.RebirthCost(data.Rebirths)
	if data.Cash < cost then
		return false, "You need $" .. Config.Format(cost) .. " to rebirth."
	end
	if safe then
		data.Rebirths += 1
		rebuildAll(plot, data)
		fire(R.Notify, player, string.format("SAFE REBIRTH! Rebirth %d: x%.1f cash, and you kept everything.", data.Rebirths, Config.RebirthMultiplier(data)))
		refresh(player)
		return true
	end
	for id in pairs(data.Upgrades) do
		data.Upgrades[id] = 0
	end
	local keepAuto = data.Skills.AutoLaunch
	for id in pairs(data.Skills) do
		data.Skills[id] = 0
	end
	data.Skills.AutoLaunch = keepAuto
	data.Cash = Config.StartCash
	data.Uranium = Config.StartUranium
	data.BankStored = 0
	data.Rebirths += 1
	rebuildAll(plot, data)
	refresh(player)
	return true
end

---------------------------------------------------------------------------
-- Saving
---------------------------------------------------------------------------
local function keyFor(player)
	return "player_" .. player.UserId
end

local function mergeCounts(into, from, maxFor)
	if type(from) ~= "table" then
		return
	end
	for id in pairs(into) do
		local value = from[id]
		if type(value) == "number" then
			into[id] = math.clamp(math.floor(value), 0, maxFor and maxFor(id) or math.huge)
		end
	end
end

local function mergeFlags(into, from, valid)
	if type(from) ~= "table" then
		return
	end
	for id, value in pairs(from) do
		if value == true and (valid == nil or valid[id]) then
			into[id] = true
		end
	end
end

local function loadData(player)
	local data = Config.DefaultData()
	if not store then
		return data, false
	end
	local ok, saved
	for attempt = 1, 6 do
		ok, saved = pcall(function()
			return store:GetAsync(keyFor(player))
		end)
		if not ok then
			task.wait(2)
		else
			-- another server still holds this save (player just hopped servers): wait for it to finish saving
			local session = type(saved) == "table" and saved.Session
			local locked = type(session) == "table" and session.Job ~= game.JobId
				and os.time() - (tonumber(session.Time) or 0) < Config.SessionLockSeconds
			if not locked or attempt == 6 then
				break
			end
			task.wait(5)
		end
		if not player.Parent then
			return data, false
		end
	end
	if not ok then
		warn("[NukeACountry] Couldn't load " .. player.Name .. "'s data, saving is off this session: " .. tostring(saved))
		return data, false
	end
	if type(saved) == "table" then
		for key, value in pairs(saved) do
			if type(data[key]) ~= "table" and data[key] ~= nil and type(value) == type(data[key]) then
				data[key] = value
			end
		end
		mergeCounts(data.Upgrades, saved.Upgrades, function(id)
			return Config.UpgradeMax(id, data) -- data.Rebirths is already loaded above
		end)
		mergeCounts(data.Specials, saved.Specials)
		mergeCounts(data.Skills, saved.Skills, function(id)
			return Config.Skills[id].Max
		end)
		-- One-time owner wipe (2026-12-15): every nuke skill back to 0, no compensation.
		-- Runs once per save; bump Config.SkillWipeVersion to wipe again.
		if (tonumber(saved.SkillWipe) or 0) < Config.SkillWipeVersion then
			for id in pairs(data.Skills) do
				data.Skills[id] = 0
			end
		end
		data.SkillWipe = Config.SkillWipeVersion
		mergeFlags(data.Codes, saved.Codes)
		mergeFlags(data.RocketSkins, saved.RocketSkins, Config.RocketSkins)
		if type(saved.Weapons) == "table" then
			for id, level in pairs(saved.Weapons) do
				id = Config.WeaponRenames[id] or id -- old guns carry over to their new versions
				if Config.Weapons[id] and type(level) == "number" then
					data.Weapons[id] = math.max(data.Weapons[id] or 0, math.clamp(math.floor(level), 0, Config.WeaponMaxLevelFor(id)))
				end
			end
		end
		if type(saved.Loadout) == "table" then
			-- each owned gun from the old 2-slot loadout goes into its new slot
			for _, id in ipairs(saved.Loadout) do
				id = type(id) == "string" and (Config.WeaponRenames[id] or id)
				local slot = id and Config.WeaponSlotIndex(id)
				if slot and data.Weapons[id] then
					data.Loadout[slot] = id
				end
			end
		end
		mergeFlags(data.CountrySkins, saved.CountrySkins, Config.CountrySkins)
		mergeFlags(data.TurretTypes, saved.TurretTypes, Config.TurretTypes)
		mergeFlags(data.JetSkins, saved.JetSkins, Config.JetSkins)
		if not data.JetSkins[data.EquippedJet] then
			data.EquippedJet = "Classic"
		end
		if not data.TurretTypes[data.EquippedTurret] then
			data.EquippedTurret = "Bulwark"
		end
		if saved.Tutorial == nil then
			data.Tutorial = 99 -- players from before the tutorial existed skip it
		end
		if type(saved.Daily) == "table" then
			data.Daily.Streak = tonumber(saved.Daily.Streak) or 0
			data.Daily.LastClaim = tonumber(saved.Daily.LastClaim) or 0
		end
		if type(saved.Quests) == "table" and type(saved.Quests.List) == "table" then
			local list = {}
			for _, quest in ipairs(saved.Quests.List) do
				if type(quest) == "table" and Config.Quests[quest.Id] and Config.QuestRewardPayouts[quest.Tier] then
					table.insert(list, {
						Id = quest.Id,
						Tier = quest.Tier,
						Goal = Config.Quests[quest.Id].Goals[quest.Tier],
						Progress = tonumber(quest.Progress) or 0,
						Claimed = quest.Claimed == true,
					})
				end
			end
			data.Quests = { Day = tonumber(saved.Quests.Day) or 0, List = list }
		end
		if type(saved.Buildings) == "table" then
			for id, state in pairs(saved.Buildings) do
				if type(id) == "string" and type(state) == "table" and type(state.HP) == "number" then
					data.Buildings[id] = {
						HP = math.clamp(state.HP, 0, Config.BuildingHP),
						Wrecked = state.Wrecked == true,
					}
				end
			end
		end
		if not data.RocketSkins[data.EquippedRocket] then
			data.EquippedRocket = "Classic"
		end
		if not data.CountrySkins[data.EquippedCountry] then
			data.EquippedCountry = "Grassland"
		end
		mergeFlags(data.Floors, saved.Floors, Config.Floors)
		if type(saved.Layout) == "table" then
			for id, v in pairs(saved.Layout) do
				if L.MOVABLE[id] and type(v) == "table" and type(v.X) == "number" and type(v.Z) == "number" then
					data.Layout[id] = { X = v.X, Z = v.Z }
				end
			end
		end
		if not data.Floors[data.EquippedFloor] then
			data.EquippedFloor = "Default"
		end
		if type(saved.Decor) == "table" then
			for _, item in ipairs(saved.Decor) do
				if #data.Decor < Config.MaxDecorations and type(item) == "table" and Config.Decorations[item.Id] and type(item.X) == "number" and type(item.Z) == "number" then
					table.insert(data.Decor, { Id = item.Id, X = item.X, Z = item.Z, R = tonumber(item.R) or 0 })
				end
			end
		end
		if type(saved.Armors) == "table" then
			for id, level in pairs(saved.Armors) do
				if Config.Armors[id] and type(level) == "number" then
					data.Armors[id] = math.clamp(math.floor(level), 0, Config.ArmorMaxLevel)
				end
			end
		end
		data.ExtraSilos = math.clamp(tonumber(saved.ExtraSilos) or 0, 0, Config.MaxExtraSilos)
		if type(saved.EquippedArmor) == "string" and data.Armors[saved.EquippedArmor] then
			data.EquippedArmor = saved.EquippedArmor
		end
	end
	L.FactionService.SanitizeData(data) -- old saves have no faction: stays "" (unassigned)
	Config.EnsureFactionWeapons(data) -- the faction's free pistol; clears slots holding guns it can't use
	Config.EnsureFactionTurret(data) -- the faction's free turret; swaps off removed / other-faction turrets
	L.CountryNameService.SanitizeData(data) -- old saves have no country name: stays "" (they can name it)
	return data, true
end

local function snapshotBuildings(player)
	local data, plot = playerData[player], playerPlot[player]
	if not data or not plot then
		return
	end
	local buildings = {}
	for id, building in pairs(plot.B) do
		if building.Wrecked or building.HP < Config.BuildingHP then
			buildings[id] = { HP = math.floor(building.HP), Wrecked = building.Wrecked == true }
		end
	end
	data.Buildings = buildings
end

-- Per-player save bookkeeping (on L: 200-local limit).
-- [player] = { Busy = a write is running, Again = save once more when it ends,
--              Leaving = the leave save has started, LeftSaved = it succeeded }
L.saveState = setmetatable({}, { __mode = "k" })

-- Writes the player's whole save table (every field, FactionId included) with UpdateAsync.
-- Returns true only when the data was really written.
-- leaving = true releases the server lock so the next server can load straight away.
-- deadline (os.clock time) = how long a leaving save may keep retrying; the default is
-- 30 seconds, BindToClose passes its own. Ordinary saves never wait on a lock: the next
-- autosave tries again.
-- Only one write per player runs at a time on this server, so two saves can never race
-- (e.g. an autosave putting the server lock back after the leave save released it).
local function saveData(player, leaving, deadline)
	local data = playerData[player]
	if not data or not store or noSave[player] then
		return false, "saving is off"
	end
	local st = L.saveState[player]
	if not st then
		st = {}
		L.saveState[player] = st
	end
	if st.LeftSaved then
		return true -- already written on the way out
	end
	if st.Leaving and not leaving then
		return false, "leaving" -- never re-lock a save once the player is leaving
	end
	if leaving then
		st.Leaving = true
	end
	local giveUpAt = deadline or (os.clock() + 30)
	if st.Busy then
		if not leaving then
			st.Again = true -- the save that's running writes once more (with the newest data)
			return false, "queued"
		end
		while st.Busy and os.clock() < giveUpAt do
			task.wait(0.1)
		end
		if st.LeftSaved then
			return true
		end
		if st.Busy then
			warn(string.format("[NukeACountry] SAVE FAILED for %s: an earlier save was still running at the deadline.", player.Name))
			return false, "busy"
		end
	end

	-- One UpdateAsync, retried. Retrying is safe: every write sends the whole, current table
	-- (nothing is incremented), so writing it twice gives the same result as once.
	local function write()
		local attempt = 0
		while true do
			attempt += 1
			snapshotBuildings(player)
			data.LastOnline = os.time()
			data.Session = (not leaving) and { Job = game.JobId, Time = os.time() } or nil
			local outcome, lockAge = nil, 0 -- "written" or "locked", from the latest transform call
			local ok, err = pcall(function()
				store:UpdateAsync(keyFor(player), function(old)
					-- never let a stale server overwrite a save another server owns
					local session = type(old) == "table" and old.Session
					if type(session) == "table" and session.Job ~= game.JobId
						and os.time() - (tonumber(session.Time) or 0) < Config.SessionLockSeconds then
						outcome, lockAge = "locked", os.time() - (tonumber(session.Time) or 0)
						return nil -- cancels the write: NOT a successful save
					end
					outcome = "written"
					return data
				end, { player.UserId })
			end)
			if ok and outcome == "written" then
				if attempt > 1 then
					print(string.format("[NukeACountry] Saved %s on attempt %d.", player.Name, attempt))
				end
				return true
			end
			local waitFor
			if ok then
				-- another server holds the lock (and may have newer data): don't overwrite it
				if not leaving then
					warn(string.format("[NukeACountry] Save skipped for %s: another server holds the save lock (%ds old). Will retry at the next autosave.", player.Name, lockAge))
					return false, "locked"
				end
				waitFor = math.clamp(Config.SessionLockSeconds - lockAge + 1, 2, 10)
				warn(string.format("[NukeACountry] Leave save for %s blocked by another server's lock (%ds old). Retrying in %ds.", player.Name, lockAge, waitFor))
			else
				if attempt >= (leaving and 5 or 3) then
					warn(string.format("[NukeACountry] SAVE FAILED for %s after %d attempts: %s. Progress since the last good save may be lost.", player.Name, attempt, tostring(err)))
					return false, "error"
				end
				waitFor = 2 ^ (attempt - 1) -- 1, 2, 4, 8 seconds
				warn(string.format("[NukeACountry] Save attempt %d failed for %s: %s. Retrying in %ds.", attempt, player.Name, tostring(err), waitFor))
			end
			if leaving then
				if os.clock() >= giveUpAt then
					warn(string.format("[NukeACountry] SAVE FAILED for %s: out of time before the save could be written. Progress since the last good save may be lost.", player.Name))
					return false, "timeout"
				end
				waitFor = math.min(waitFor, math.max(0.1, giveUpAt - os.clock())) -- one last try at the deadline
			end
			task.wait(waitFor)
		end
	end

	st.Busy = true
	local ok, reason
	repeat
		st.Again = false
		ok, reason = write()
	until not ok or not st.Again or st.Leaving
	st.Busy = false
	if ok and leaving then
		st.LeftSaved = true
	end
	return ok, reason
end

local function applyOfflineEarnings(data)
	if data.LastOnline <= 0 then
		return nil
	end
	local away = math.clamp(os.time() - data.LastOnline, 0, Config.OfflineCapHours * 3600)
	if away < 60 then
		return nil
	end
	local bankBefore = data.BankStored
	data.BankStored = math.min(Config.BankCapacity(data), data.BankStored + Config.ReactorPerSecond(data) * away * Config.OfflineRate)
	local bankGain = data.BankStored - bankBefore
	local ups = Config.UraniumPerSecond(data)
	if data.Skills.AutoLaunch >= 1 then
		local launches = Config.NukesPerLaunch(data) / Config.Cooldown(data)
		local cash = math.floor(launches * Config.Payout(data) * away * Config.OfflineRate)
		data.Cash += cash
		return string.format("Welcome back! You earned $%s, and your Bank filled up by $%s (%s away).", Config.Format(cash), Config.Format(bankGain), formatTime(away))
	end
	local _ = ups
	return string.format("Welcome back! Your Reactor filled up by $%s (%s away).", Config.Format(bankGain), formatTime(away))
end

---------------------------------------------------------------------------
-- Players joining / leaving
---------------------------------------------------------------------------
local function claimPlot(player)
	for i = 1, Config.MaxPlots do
		if not plotOwners[i] then
			plotOwners[i] = player
			return i
		end
	end
	return nil
end

local function makeLeaderstats(player)
	local stats = make("Folder", { Name = "leaderstats" }, player)
	make("StringValue", { Name = "Cash", Value = "$0" }, stats)
	make("IntValue", { Name = "Rank", Value = 1 }, stats)
	make("IntValue", { Name = "Nukes", Value = 0 }, stats)
	make("IntValue", { Name = "Rebirths", Value = 0 }, stats)
	make("StringValue", { Name = "Clan", Value = "-" }, stats)
	setPlayerStats(player)
end

-- If a slide somehow outlives its timer (a dropped message, a death mid-slide),
-- put the legs back to the walk animation rather than leaving the player crouched.
task.spawn(function()
	while true do
		task.wait(0.5)
		for _, player in ipairs(Players:GetPlayers()) do
			local character = player.Character
			local until_ = character and character:GetAttribute("Sliding")
			if character and type(until_) == "number" and now() > until_ + 0.5 then
				L.slidePose(character, false)
			end
		end
	end
end)

local function onCharacterAdded(player, character)
	local plot = playerPlot[player]
	if not plot then
		return
	end
	-- a fresh body always starts standing: no leftover slide or gun pose
	character:SetAttribute("Sliding", nil)
	character:SetAttribute("HoldingGun", nil)
	local root = character:WaitForChild("HumanoidRootPart", 10)
	if root then
		task.wait()
		character:PivotTo(plot.SpawnCFrame)
	end
	local humanoid = character:WaitForChild("Humanoid", 10)
	if humanoid then
		task.defer(function()
			character:WaitForChild("UpperTorso", 5)
			L.applyArmor(player, character)
		end)
		humanoid.Died:Connect(function()
			local fighting = combatPlot[player]
			if fighting and fighting.Raider == player then
				endRaid(fighting, "You were taken out! You kept $" .. Config.Format(fighting.PlunderTotal or 0) .. ".", "Your defenses stopped " .. displayName(player) .. "!")
			end
			task.wait(3)
			if player.Parent then
				player:LoadCharacter()
			end
		end)
	end
end

-- Wrecks from last time, and the prompts that need the player (used on join and after moving buildings)
function L.setupPlot(player, plot, data)
	-- bring back damage / wrecks from last time
	for id, state in pairs(data.Buildings) do
		local building = plot.B[id]
		if building then
			if state.Wrecked then
				building.HP = 0
				building.Wrecked = true
				building.RepairPrompt.HoldDuration = Config.RepairTimeFor(data) -- faction repair bonus
				building.RepairPrompt.Enabled = true
				wreckVisual(building)
				L.syncLaunchPrompt(plot)
			else
				building.HP = math.max(1, state.HP)
			end
			updateBuildingLabel(plot, building)
		end
	end

	plot.LaunchPrompt.Triggered:Connect(function(who)
		if who == player then
			fire(R.OpenPickerRemote, player, "Launch") -- the target menu, then the aim screen
		end
	end)
	for id, prompt in pairs(plot.PlunderPrompts) do
		prompt.Triggered:Connect(function(who)
			onPlunder(plot, id, who)
		end)
	end
	for id, prompt in pairs(plot.DepotPrompts) do
		prompt.Triggered:Connect(function(who)
			onDepotPrompt(plot, id, who)
		end)
	end
	plot.SkillPrompt.Triggered:Connect(function(who)
		if who == player then
			fire(R.OpenPickerRemote, player, "Skills")
		end
	end)

end

-- Rebuild your whole base after moving a building, keeping timers and targets
function L.relayout(player)
	local old = playerPlot[player]
	local data = playerData[player]
	if not old or not data then
		return
	end
	snapshotBuildings(player)
	clearDefenseParts(old)
	old.Folder:Destroy()
	local plot = buildPlot(player, old.Index, data)
	for _, key in ipairs({ "NextLaunch", "SpecialReadyAt", "ShieldUntil", "LockReadyAt", "TargetUserId", "LastTarget", "Aim" }) do
		plot[key] = old[key]
	end
	playerPlot[player] = plot
	L.setupPlot(player, plot, data)
	L.buildDecor(plot, data, player)
	refresh(player)
end


---------------------------------------------------------------------------
-- Decorations: placed anywhere on your base / islands, paid with uranium
---------------------------------------------------------------------------
L.decorLooks = {
	Body = { Color3.fromRGB(200, 200, 205), Enum.Material.Concrete },
	Trim = { Color3.fromRGB(230, 140, 40), Enum.Material.Metal },
	Dark = { Color3.fromRGB(45, 40, 36), Enum.Material.Metal },
	Glow = { Color3.fromRGB(80, 220, 255), Enum.Material.Neon },
	Leaf = { Color3.fromRGB(70, 140, 60), Enum.Material.Grass },
	Wood = { Color3.fromRGB(120, 84, 52), Enum.Material.Wood },
	Water = { Color3.fromRGB(60, 150, 220), Enum.Material.Glass },
	Flower = { Color3.fromRGB(235, 80, 120), Enum.Material.SmoothPlastic },
	Stone = { Color3.fromRGB(150, 150, 140), Enum.Material.Slate },
	Gold = { Color3.fromRGB(230, 185, 70), Enum.Material.Metal },
}
L.decorParts = {} -- cache: Id -> { mesh templates }

function L.decorModel(id, cf, parent)
	local parts = L.decorParts[id]
	if not parts then
		parts = {}
		local folder = ReplicatedStorage:FindFirstChild("Models")
		local prefix = "Decor_" .. id .. "_"
		for _, item in ipairs(folder and folder:GetDescendants() or {}) do
			if item:IsA("BasePart") and string.sub(item.Name, 1, #prefix) == prefix then
				table.insert(parts, item)
			end
		end
		L.decorParts[id] = parts
	end
	local model = Instance.new("Model")
	model.Name = "Decor_" .. id
	if #parts == 0 then
		-- not imported yet: a simple stand-in
		local info = Config.Decorations[id]
		make("Part", { Size = Vector3.new(info.Radius * 1.2, info.Radius * 1.5, info.Radius * 1.2), Color = Color3.fromRGB(90, 160, 80), Material = Enum.Material.Grass }, model)
	else
		for _, part in ipairs(parts) do
			part:Clone().Parent = model
		end
		paintBySuffix(model, L.decorLooks)
	end
	fitModel(model, cf, nil, parent, "bottom")
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") then
			part.CanCollide = not string.find(part.Name, "_Glow%d*$") and not string.find(part.Name, "_Leaf%d*$")
			part.CanQuery = true
			if string.find(part.Name, "_Glow%d*$") then
				make("PointLight", { Color = part.Color, Range = 10, Brightness = 1.5 }, part)
			end
		end
	end
	return model
end

-- is this spot on your base or one of your islands, and clear of buildings?
function L.spotFree(plot, rel, radius, skipBuilding)
	local world = plot.Origin + rel
	local fits = math.abs(rel.X) <= L.BASE_HALF - radius and math.abs(rel.Z) <= L.BASE_HALF - radius
	for _, info in ipairs(plot.Expansions or {}) do
		local flat = Vector3.new(world.X - info.Center.X, 0, world.Z - info.Center.Z)
		if flat.Magnitude <= Config.ExpansionRadius - radius then
			fits = true
		end
	end
	if not fits then
		return false, "Put it on your base or one of your islands."
	end
	-- only the buildings themselves are off-limits (the launch pads too), not their whole move area
	local defaults = { Launch = L.LAUNCH_SPOT, Reactor = L.REACTOR_SPOT, Bank = L.BANK_SPOT, AirDefense = L.AIR_HQ_SPOT, Barracks = L.BARRACKS_SPOT, Depot = L.DEPOT_SPOT }
	local clear = { Launch = 8, Reactor = 14, Bank = 11, AirDefense = 10, Barracks = 14, Depot = 13 }
	local blockers = {}
	for other, otherRadius in pairs(clear) do
		if other ~= skipBuilding then
			table.insert(blockers, { defaults[other] + L.off(plot, other), otherRadius, Config.BuildingNames[other] or other })
		end
	end
	for _, pad in ipairs(L.PAD_SPOTS) do
		table.insert(blockers, { pad + L.off(plot, "Launch"), 9, "launch pad" })
	end
	for _, spot in ipairs(L.AIRBASE_BLOCKERS) do
		table.insert(blockers, { spot[1], spot[2], "airbase" })
	end
	for _, b in ipairs(blockers) do
		if (rel - Vector3.new(b[1].X, 0, b[1].Z)).Magnitude < radius + b[2] then
			return false, "Too close to your " .. b[3] .. "."
		end
	end
	return true
end

function L.buildDecor(plot, data, player)
	if plot.DecorFolder then
		plot.DecorFolder:Destroy()
	end
	plot.DecorFolder = make("Folder", { Name = "Decorations" }, plot.Folder)
	for index, item in ipairs(data.Decor or {}) do
		local info = Config.Decorations[item.Id]
		if info then
			local rel = Vector3.new(item.X, 0, item.Z)
			local ground = plot.Origin.Y
			for _, isle in ipairs(plot.Expansions or {}) do
				local world = plot.Origin + rel
				if Vector3.new(world.X - isle.Center.X, 0, world.Z - isle.Center.Z).Magnitude <= Config.ExpansionRadius then
					ground = isle.Center.Y + 0.4
				end
			end
			local cf = CFrame.new(Vector3.new(plot.Origin.X + item.X, ground, plot.Origin.Z + item.Z)) * CFrame.Angles(0, math.rad(item.R or 0), 0)
			local model = L.decorModel(item.Id, cf, plot.DecorFolder)
			local holder = model.PrimaryPart or model:FindFirstChildWhichIsA("BasePart")
			if holder and player then
				local prompt = make("ProximityPrompt", {
					ActionText = "Pick up (refund)",
					ObjectText = info.Name,
					KeyboardKeyCode = Enum.KeyCode.G,
					HoldDuration = 0.8,
					MaxActivationDistance = 10,
					RequiresLineOfSight = false,
				}, holder)
				prompt.Triggered:Connect(function(who)
					if who == player then
						R.DecorRemote.OnServerInvoke(player, "Remove", index)
					end
				end)
			end
		end
	end
end

R.DecorRemote.OnServerInvoke = function(player, action, id, position, rotation)
	local plot = playerPlot[player]
	local data = playerData[player]
	if not plot or not data then
		return false, "Still loading..."
	end
	data.Decor = data.Decor or {}
	if action == "Remove" then
		local item = type(id) == "number" and data.Decor[id]
		if not item then
			return false, "Nothing there."
		end
		table.remove(data.Decor, id)
		local info = Config.Decorations[item.Id]
		data.Uranium += info and info.Uranium or 0
		L.buildDecor(plot, data, player)
		refresh(player)
		return true, "Picked up. Uranium refunded."
	end
	local info = type(id) == "string" and Config.Decorations[id]
	if action ~= "Place" or not info or typeof(position) ~= "Vector3" then
		return false, "Can't place that."
	end
	if #data.Decor >= Config.MaxDecorations then
		return false, "You can place up to " .. Config.MaxDecorations .. " decorations."
	end
	if data.Uranium < info.Uranium then
		return false, "Not enough uranium."
	end
	local rel = position - plot.Origin
	rel = Vector3.new(math.floor(rel.X * 10 + 0.5) / 10, 0, math.floor(rel.Z * 10 + 0.5) / 10)
	local ok, why = L.spotFree(plot, rel, info.Radius)
	if not ok then
		return false, why
	end
	local spin = type(rotation) == "number" and (math.floor(rotation / 15 + 0.5) * 15) % 360 or 0
	data.Uranium -= info.Uranium
	table.insert(data.Decor, { Id = id, X = rel.X, Z = rel.Z, R = spin })
	L.buildDecor(plot, data, player)
	refresh(player)
	return true, info.Name .. " placed!"
end

---------------------------------------------------------------------------
-- Armour: worn all the time, extra health for raids
---------------------------------------------------------------------------
-- body part each piece sits on, and the reference part size it was modelled for
L.ARMOR_SLOTS = {
	Helmet = { Part = "Head", Ref = Vector3.new(1.2, 1.2, 1.2) },
	Chest = { Part = "UpperTorso", Ref = Vector3.new(2, 1.6, 1) },
	ArmL = { Part = "LeftUpperArm", Ref = Vector3.new(1, 1.2, 1) },
	ArmR = { Part = "RightUpperArm", Ref = Vector3.new(1, 1.2, 1) },
	LegL = { Part = "LeftUpperLeg", Ref = Vector3.new(1, 1.2, 1) },
	LegR = { Part = "RightUpperLeg", Ref = Vector3.new(1, 1.2, 1) },
	BootL = { Part = "LeftLowerLeg", Ref = Vector3.new(1, 1.2, 1) },
	BootR = { Part = "RightLowerLeg", Ref = Vector3.new(1, 1.2, 1) },
}
L.ARMOR_OFFSETS = { -- mesh centres relative to the body part (from blender/NewModels.blend)
	Armor_Chainmail_ArmLMain = Vector3.new(0.0, 0.22, -0.0),
	Armor_Chainmail_ArmLTrim = Vector3.new(0.0, -0.2, -0.0),
	Armor_Chainmail_ArmRMain = Vector3.new(0.0, 0.22, -0.0),
	Armor_Chainmail_ArmRTrim = Vector3.new(0.0, -0.2, -0.0),
	Armor_Chainmail_BootLMain = Vector3.new(0.0, -0.295, -0.12),
	Armor_Chainmail_BootLTrim = Vector3.new(0.0, 0.1, -0.0),
	Armor_Chainmail_BootRMain = Vector3.new(0.0, -0.295, -0.12),
	Armor_Chainmail_BootRTrim = Vector3.new(0.0, 0.1, -0.0),
	Armor_Chainmail_ChestMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_Chainmail_ChestTrim = Vector3.new(0.0, -0.0775, -0.0),
	Armor_Chainmail_HelmetMain = Vector3.new(0.0, 0.07, -0.0),
	Armor_Chainmail_HelmetTrim = Vector3.new(0.0, 0.32, -0.0),
	Armor_Chainmail_LegLMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_Chainmail_LegLTrim = Vector3.new(0.0, 0.55, -0.0),
	Armor_Chainmail_LegRMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_Chainmail_LegRTrim = Vector3.new(0.0, 0.55, -0.0),
	Armor_Diamond_ArmLMain = Vector3.new(0.0, 0.22, -0.0),
	Armor_Diamond_ArmLTrim = Vector3.new(-0.015, 0.24, -0.0),
	Armor_Diamond_ArmRMain = Vector3.new(0.0, 0.22, -0.0),
	Armor_Diamond_ArmRTrim = Vector3.new(0.015, 0.24, -0.0),
	Armor_Diamond_BootLMain = Vector3.new(0.0, -0.295, -0.12),
	Armor_Diamond_BootLTrim = Vector3.new(0.0, 0.1, -0.0),
	Armor_Diamond_BootRMain = Vector3.new(0.0, -0.295, -0.12),
	Armor_Diamond_BootRTrim = Vector3.new(0.0, 0.1, -0.0),
	Armor_Diamond_ChestMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_Diamond_ChestTrim = Vector3.new(0.0, -0.09, -0.015),
	Armor_Diamond_ChestVisor = Vector3.new(0.0, 0.3, -0.7),
	Armor_Diamond_HelmetMain = Vector3.new(0.0, 0.07, -0.0),
	Armor_Diamond_HelmetTrim = Vector3.new(0.0, 0.15, -0.02),
	Armor_Diamond_HelmetVisor = Vector3.new(0.0, 0.82, -0.0),
	Armor_Diamond_LegLMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_Diamond_LegLTrim = Vector3.new(0.0, 0.1125, -0.015),
	Armor_Diamond_LegRMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_Diamond_LegRTrim = Vector3.new(0.0, 0.1125, -0.015),
	Armor_EnergyShield_ArmLMain = Vector3.new(-0.08, 0.3982, 0.0),
	Armor_EnergyShield_ArmLTrim = Vector3.new(-0.0744, 0.13, -0.0),
	Armor_EnergyShield_ArmLVisor = Vector3.new(-0.76, 0.5, -0.0),
	Armor_EnergyShield_ArmRMain = Vector3.new(0.08, 0.3982, 0.0),
	Armor_EnergyShield_ArmRTrim = Vector3.new(0.0744, 0.13, -0.0),
	Armor_EnergyShield_ArmRVisor = Vector3.new(0.76, 0.5, -0.0),
	Armor_EnergyShield_BootLMain = Vector3.new(0.0, -0.255, -0.15),
	Armor_EnergyShield_BootLTrim = Vector3.new(0.0, -0.35, -0.8),
	Armor_EnergyShield_BootRMain = Vector3.new(0.0, -0.255, -0.15),
	Armor_EnergyShield_BootRTrim = Vector3.new(0.0, -0.35, -0.8),
	Armor_EnergyShield_ChestMain = Vector3.new(0.0, 0.0, -0.0125),
	Armor_EnergyShield_ChestTrim = Vector3.new(0.0, 0.13, -0.075),
	Armor_EnergyShield_ChestVisor = Vector3.new(0.0, 0.2, 0.0),
	Armor_EnergyShield_HelmetMain = Vector3.new(-0.0, 0.08, 0.03),
	Armor_EnergyShield_HelmetTrim = Vector3.new(0.0, 0.18, -0.06),
	Armor_EnergyShield_HelmetVisor = Vector3.new(0.0, 0.02, -0.3282),
	Armor_EnergyShield_LegLMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_EnergyShield_LegLTrim = Vector3.new(-0.25, -0.0375, -0.21),
	Armor_EnergyShield_LegLVisor = Vector3.new(0.0, -0.25, -0.78),
	Armor_EnergyShield_LegRMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_EnergyShield_LegRTrim = Vector3.new(0.25, -0.0375, -0.21),
	Armor_EnergyShield_LegRVisor = Vector3.new(0.0, -0.25, -0.78),
	Armor_Gold_ArmLMain = Vector3.new(0.0, 0.22, -0.0),
	Armor_Gold_ArmLTrim = Vector3.new(-0.015, 0.24, -0.0),
	Armor_Gold_ArmRMain = Vector3.new(0.0, 0.22, -0.0),
	Armor_Gold_ArmRTrim = Vector3.new(0.015, 0.24, -0.0),
	Armor_Gold_BootLMain = Vector3.new(0.0, -0.295, -0.12),
	Armor_Gold_BootLTrim = Vector3.new(0.0, 0.1, -0.0),
	Armor_Gold_BootRMain = Vector3.new(0.0, -0.295, -0.12),
	Armor_Gold_BootRTrim = Vector3.new(0.0, 0.1, -0.0),
	Armor_Gold_ChestMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_Gold_ChestTrim = Vector3.new(0.0, -0.09, -0.015),
	Armor_Gold_ChestVisor = Vector3.new(0.0, 0.3, -0.7),
	Armor_Gold_HelmetMain = Vector3.new(0.0, 0.07, -0.0),
	Armor_Gold_HelmetTrim = Vector3.new(0.0, 0.15, -0.02),
	Armor_Gold_LegLMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_Gold_LegLTrim = Vector3.new(0.0, 0.1125, -0.015),
	Armor_Gold_LegRMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_Gold_LegRTrim = Vector3.new(0.0, 0.1125, -0.015),
	Armor_Iron_ArmLMain = Vector3.new(0.0, 0.22, -0.0),
	Armor_Iron_ArmLTrim = Vector3.new(-0.015, 0.24, -0.0),
	Armor_Iron_ArmRMain = Vector3.new(0.0, 0.22, -0.0),
	Armor_Iron_ArmRTrim = Vector3.new(0.015, 0.24, -0.0),
	Armor_Iron_BootLMain = Vector3.new(0.0, -0.295, -0.12),
	Armor_Iron_BootLTrim = Vector3.new(0.0, 0.1, -0.0),
	Armor_Iron_BootRMain = Vector3.new(0.0, -0.295, -0.12),
	Armor_Iron_BootRTrim = Vector3.new(0.0, 0.1, -0.0),
	Armor_Iron_ChestMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_Iron_ChestTrim = Vector3.new(0.0, -0.09, -0.015),
	Armor_Iron_HelmetMain = Vector3.new(0.0, 0.07, -0.0),
	Armor_Iron_HelmetTrim = Vector3.new(0.0, 0.15, -0.02),
	Armor_Iron_LegLMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_Iron_LegLTrim = Vector3.new(0.0, 0.1125, -0.015),
	Armor_Iron_LegRMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_Iron_LegRTrim = Vector3.new(0.0, 0.1125, -0.015),
	Armor_Leather_ArmLMain = Vector3.new(0.0, 0.22, -0.0),
	Armor_Leather_ArmLTrim = Vector3.new(0.0, -0.2, -0.0),
	Armor_Leather_ArmRMain = Vector3.new(0.0, 0.22, -0.0),
	Armor_Leather_ArmRTrim = Vector3.new(0.0, -0.2, -0.0),
	Armor_Leather_BootLMain = Vector3.new(0.0, -0.295, -0.12),
	Armor_Leather_BootLTrim = Vector3.new(0.0, 0.1, -0.0),
	Armor_Leather_BootRMain = Vector3.new(0.0, -0.295, -0.12),
	Armor_Leather_BootRTrim = Vector3.new(0.0, 0.1, -0.0),
	Armor_Leather_ChestMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_Leather_ChestTrim = Vector3.new(0.0, -0.015, -0.015),
	Armor_Leather_HelmetMain = Vector3.new(0.0, 0.07, -0.0),
	Armor_Leather_HelmetTrim = Vector3.new(0.0, 0.32, -0.0),
	Armor_Leather_LegLMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_Leather_LegLTrim = Vector3.new(0.0, 0.55, -0.0),
	Armor_Leather_LegRMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_Leather_LegRTrim = Vector3.new(0.0, 0.55, -0.0),
	Armor_Mjolnir_ArmLMain = Vector3.new(-0.08, 0.3982, 0.0),
	Armor_Mjolnir_ArmLTrim = Vector3.new(-0.0744, 0.13, -0.0),
	Armor_Mjolnir_ArmRMain = Vector3.new(0.08, 0.3982, 0.0),
	Armor_Mjolnir_ArmRTrim = Vector3.new(0.0744, 0.13, -0.0),
	Armor_Mjolnir_BootLMain = Vector3.new(0.0, -0.255, -0.15),
	Armor_Mjolnir_BootLTrim = Vector3.new(0.0, -0.35, -0.8),
	Armor_Mjolnir_BootRMain = Vector3.new(0.0, -0.255, -0.15),
	Armor_Mjolnir_BootRTrim = Vector3.new(0.0, -0.35, -0.8),
	Armor_Mjolnir_ChestMain = Vector3.new(0.0, 0.0, -0.0125),
	Armor_Mjolnir_ChestTrim = Vector3.new(0.0, 0.13, -0.075),
	Armor_Mjolnir_ChestVisor = Vector3.new(0.0, 0.45, -0.92),
	Armor_Mjolnir_HelmetMain = Vector3.new(-0.0, 0.08, 0.03),
	Armor_Mjolnir_HelmetTrim = Vector3.new(0.0, 0.18, -0.06),
	Armor_Mjolnir_HelmetVisor = Vector3.new(0.0, 0.02, -0.34),
	Armor_Mjolnir_LegLMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_Mjolnir_LegLTrim = Vector3.new(-0.25, -0.0375, -0.21),
	Armor_Mjolnir_LegRMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_Mjolnir_LegRTrim = Vector3.new(0.25, -0.0375, -0.21),
	Armor_Obsidian_ArmLMain = Vector3.new(0.0, 0.22, -0.0),
	Armor_Obsidian_ArmLTrim = Vector3.new(-0.015, 0.24, -0.0),
	Armor_Obsidian_ArmRMain = Vector3.new(0.0, 0.22, -0.0),
	Armor_Obsidian_ArmRTrim = Vector3.new(0.015, 0.24, -0.0),
	Armor_Obsidian_BootLMain = Vector3.new(0.0, -0.295, -0.12),
	Armor_Obsidian_BootLTrim = Vector3.new(0.0, 0.1, -0.0),
	Armor_Obsidian_BootRMain = Vector3.new(0.0, -0.295, -0.12),
	Armor_Obsidian_BootRTrim = Vector3.new(0.0, 0.1, -0.0),
	Armor_Obsidian_ChestMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_Obsidian_ChestTrim = Vector3.new(0.0, -0.09, -0.015),
	Armor_Obsidian_ChestVisor = Vector3.new(0.0, 0.3, -0.7),
	Armor_Obsidian_HelmetMain = Vector3.new(0.0, 0.07, -0.0),
	Armor_Obsidian_HelmetTrim = Vector3.new(0.0, 0.15, -0.02),
	Armor_Obsidian_HelmetVisor = Vector3.new(0.0, 0.82, -0.0),
	Armor_Obsidian_LegLMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_Obsidian_LegLTrim = Vector3.new(0.0, 0.1125, -0.015),
	Armor_Obsidian_LegRMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_Obsidian_LegRTrim = Vector3.new(0.0, 0.1125, -0.015),
	Armor_Vibranium_ArmLMain = Vector3.new(0.0, 0.22, -0.0),
	Armor_Vibranium_ArmLTrim = Vector3.new(-0.015, 0.24, -0.0),
	Armor_Vibranium_ArmLVisor = Vector3.new(0.0, 0.15, -0.6),
	Armor_Vibranium_ArmRMain = Vector3.new(0.0, 0.22, -0.0),
	Armor_Vibranium_ArmRTrim = Vector3.new(0.015, 0.24, -0.0),
	Armor_Vibranium_ArmRVisor = Vector3.new(0.0, 0.15, -0.6),
	Armor_Vibranium_BootLMain = Vector3.new(0.0, -0.295, -0.12),
	Armor_Vibranium_BootLTrim = Vector3.new(0.0, 0.1, -0.0),
	Armor_Vibranium_BootRMain = Vector3.new(0.0, -0.295, -0.12),
	Armor_Vibranium_BootRTrim = Vector3.new(0.0, 0.1, -0.0),
	Armor_Vibranium_ChestMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_Vibranium_ChestTrim = Vector3.new(0.0, -0.09, -0.015),
	Armor_Vibranium_ChestVisor = Vector3.new(0.0, 0.0858, -0.6625),
	Armor_Vibranium_HelmetMain = Vector3.new(0.0, 0.07, -0.0),
	Armor_Vibranium_HelmetTrim = Vector3.new(0.0, 0.15, -0.02),
	Armor_Vibranium_HelmetVisor = Vector3.new(0.0, 0.5, -0.141),
	Armor_Vibranium_LegLMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_Vibranium_LegLTrim = Vector3.new(0.0, 0.1125, -0.015),
	Armor_Vibranium_LegLVisor = Vector3.new(0.0, 0.0, -0.6),
	Armor_Vibranium_LegRMain = Vector3.new(0.0, 0.0, -0.0),
	Armor_Vibranium_LegRTrim = Vector3.new(0.0, 0.1125, -0.015),
	Armor_Vibranium_LegRVisor = Vector3.new(0.0, 0.0, -0.6),
}

function L.applyArmor(player, character)
	character = character or player.Character
	local data = playerData[player]
	if not character or not data then
		return
	end
	local old = character:FindFirstChild("Armor")
	if old then
		old:Destroy()
	end
	local id = Config.Armors[data.EquippedArmor] and data.EquippedArmor or "Recruit"
	local level = data.Armors[id] or 0
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if humanoid then
		local max = Config.ArmorHealth(id, level)
		local ratio = humanoid.MaxHealth > 0 and humanoid.Health / humanoid.MaxHealth or 1
		humanoid.MaxHealth = max
		humanoid.Health = max * math.clamp(ratio, 0.05, 1)
	end
	if id == "Recruit" then
		return
	end
	local armor = Config.Armors[id]
	local folder = ReplicatedStorage:FindFirstChild("Models")
	if not folder then
		return
	end
	local holder = make("Folder", { Name = "Armor" }, character)
	local prefix = "Armor_" .. id .. "_"
	local looks = {
		Main = { armor.Main, armor.Material or Enum.Material.Metal },
		Trim = { armor.Trim, armor.TrimMaterial or armor.Material or Enum.Material.Metal },
		Visor = { armor.Visor, armor.Glow and Enum.Material.Neon or Enum.Material.SmoothPlastic },
	}
	if armor.Glow then
		-- Energy Shield: the whole body shimmers
		make("Highlight", { FillColor = armor.Glow, FillTransparency = 0.8, OutlineColor = armor.Glow, OutlineTransparency = 0.2, DepthMode = Enum.HighlightDepthMode.Occluded }, holder)
		holder:FindFirstChildOfClass("Highlight").Adornee = character
	end
	for _, template in ipairs(folder:GetDescendants()) do
		if template:IsA("BasePart") and string.sub(template.Name, 1, #prefix) == prefix then
			local rest = string.gsub(string.sub(template.Name, #prefix + 1), "%d+$", "")
			local slotName, role
			for _, r in ipairs({ "Main", "Trim", "Visor" }) do
				if string.sub(rest, -#r) == r then
					slotName, role = string.sub(rest, 1, #rest - #r), r
				end
			end
			local slot = slotName and L.ARMOR_SLOTS[slotName]
			local bodyPart = slot and character:FindFirstChild(slot.Part)
			local offset = L.ARMOR_OFFSETS[template.Name]
			if bodyPart and offset then
				local scale = bodyPart.Size / slot.Ref
				local piece = template:Clone()
				for _, child in ipairs(piece:GetChildren()) do
					if child:IsA("SurfaceAppearance") then
						child:Destroy()
					end
				end
				piece.Size = piece.Size * scale
				-- the imported meshes face +Z, so turn them round to face the character's front (-Z)
				piece.CFrame = bodyPart.CFrame * CFrame.new(Vector3.new(-offset.X, offset.Y, offset.Z) * scale) * CFrame.Angles(0, math.pi, 0)
				local look = looks[role]
				if look then
					piece.Color = look[1]
					piece.Material = look[2]
				end
				weldTo(bodyPart, piece)
				piece.CanTouch = false
				piece.Parent = holder
			end
		end
	end
end

R.ArmorRemote.OnServerInvoke = function(player, action, id)
	local data = playerData[player]
	local armor = type(id) == "string" and Config.Armors[id]
	if not data or not armor then
		return false, "Unknown armour."
	end
	if combatPlot[player] then
		return false, "Not during a raid!"
	end
	local level = data.Armors[id]
	if action == "Buy" then
		if level then
			return false, "You already own it."
		end
		local price = Config.ArmorPrice(id, data)
		if data.Cash < price then
			return false, "Not enough cash."
		end
		data.Cash -= price
		data.Armors[id] = 0
		data.EquippedArmor = id
	elseif action == "Upgrade" then
		if not level then
			return false, "Buy it first."
		end
		if level >= Config.ArmorMaxLevel then
			return false, "Maxed out!"
		end
		local cost = Config.ArmorUpgradeCost(id, level, data)
		if data.Cash < cost then
			return false, "Not enough cash."
		end
		data.Cash -= cost
		data.Armors[id] = level + 1
	elseif action == "Equip" then
		if not level then
			return false, "Buy it first."
		end
		data.EquippedArmor = id
	else
		return false
	end
	L.applyArmor(player)
	refresh(player)
	return true, armor.Name .. (action == "Upgrade" and (" upgraded to Lv " .. data.Armors[id] .. "!") or " equipped!")
end

-- Move a building to a new spot on your base or one of your expansion islands
R.MoveBuildingRemote.OnServerInvoke = function(player, id, position)
	local plot = playerPlot[player]
	local data = playerData[player]
	local radius = L.MOVABLE[id]
	if not plot or not data or not radius or typeof(position) ~= "Vector3" then
		return false, "Can't move that."
	end
	if plot.Raider or combatPlot[player] then
		return false, "You can't move buildings during a raid."
	end
	local defaults = { Launch = L.LAUNCH_SPOT, Reactor = L.REACTOR_SPOT, Bank = L.BANK_SPOT, AirDefense = L.AIR_HQ_SPOT, Barracks = L.BARRACKS_SPOT, Depot = L.DEPOT_SPOT }
	local rel = position - plot.Origin
	rel = Vector3.new(rel.X, 0, rel.Z)
	local fits = math.abs(rel.X) <= L.BASE_HALF - radius and math.abs(rel.Z) <= L.BASE_HALF - radius
	for _, info in ipairs(plot.Expansions or {}) do
		local flat = Vector3.new(position.X - info.Center.X, 0, position.Z - info.Center.Z)
		if flat.Magnitude <= Config.ExpansionRadius - radius * 0.8 then
			fits = true
		end
	end
	if not fits then
		return false, "Put it on your base or one of your islands."
	end
	for other, otherRadius in pairs(L.MOVABLE) do
		if other ~= id then
			local otherSpot = defaults[other] + L.off(plot, other)
			if (rel - otherSpot).Magnitude < radius + otherRadius then
				return false, "Too close to your " .. (Config.BuildingNames[other] or other) .. "."
			end
		end
	end
	for _, spot in ipairs(L.AIRBASE_BLOCKERS) do
		if (rel - spot[1]).Magnitude < radius * 0.7 + spot[2] then
			return false, "Too close to your airbase."
		end
	end
	for _, item in ipairs(data.Decor or {}) do
		local info = Config.Decorations[item.Id]
		if info and (rel - Vector3.new(item.X, 0, item.Z)).Magnitude < radius + info.Radius - 2 then
			return false, "A decoration is in the way. Pick it up first (hold G)."
		end
	end
	local offset = rel - defaults[id]
	data.Layout = data.Layout or {}
	data.Layout[id] = { X = offset.X, Z = offset.Z }
	L.relayout(player)
	return true
end

local function onPlayerAdded(player)
	local index = claimPlot(player)
	if not index then
		player:Kick("This server is full. Try another one!")
		return
	end
	local data, loaded = loadData(player)
	if not player.Parent then
		plotOwners[index] = nil
		return
	end
	if not loaded then
		noSave[player] = true
	end

	pendingMessage[player] = applyOfflineEarnings(data)
	playerData[player] = data
	L.CountryNameService.PlayerLoaded(player) -- re-filters a saved country name before anyone sees it
	local plot = buildPlot(player, index, data)
	playerPlot[player] = plot
	L.setupPlot(player, plot, data)
	L.buildDecor(plot, data, player)

	makeLeaderstats(player)
	if Config.StudioDemoBots and RunService:IsStudio() then
		player.CameraMaxZoomDistance = 3000 -- scroll out to see every island
	end
	refreshAll()
	player.CharacterAdded:Connect(function(character)
		onCharacterAdded(player, character)
	end)
	player:LoadCharacter()
end

Players.PlayerAdded:Connect(onPlayerAdded)
for _, player in ipairs(Players:GetPlayers()) do
	task.spawn(onPlayerAdded, player)
end

Players.PlayerRemoving:Connect(function(player)
	local fighting = combatPlot[player]
	if fighting and fighting.Raider == player then
		endRaid(fighting, nil, displayName(player) .. " left in the middle of their raid.")
	end
	local ownPlot = playerPlot[player]
	if ownPlot and ownPlot.Raider then
		endRaid(ownPlot, "The base owner left. Raid over.", nil)
	end
	for victim, attacker in pairs(lastAttacker) do
		if attacker == player or victim == player then
			lastAttacker[victim] = nil
		end
	end
	combatPlot[player] = nil
	lastShot[player] = nil
	raidReadyAt[player] = nil
	pendingInvites[player] = nil
	riding[player] = nil
	pendingRobux[player] = nil
	activeSlot[player] = nil
	forfeitWar(player)
	saveData(player, true)
	if ownPlot then
		clearDefenseParts(ownPlot)
		ownPlot.Folder:Destroy()
		plotOwners[ownPlot.Index] = nil
	end
	playerData[player] = nil
	playerPlot[player] = nil
	pendingMessage[player] = nil
	noSave[player] = nil
	refreshAll()
end)

game:BindToClose(function()
	local running = 0
	local started = os.clock()
	for player in pairs(playerData) do
		running += 1
		task.spawn(function()
			-- also waits for a save PlayerRemoving already started, then skips if that one
			-- succeeded; stops retrying in time for Roblox's 30-second shutdown limit
			saveData(player, true, started + 24)
			running -= 1
		end)
	end
	while running > 0 and os.clock() - started < 25 do
		task.wait(0.1)
	end
end)

---------------------------------------------------------------------------
-- Robux purchases (Developer Products)
---------------------------------------------------------------------------
local productKeyById = {}
for key, product in pairs(Config.Products) do
	if product.Id ~= 0 then
		productKeyById[product.Id] = key
	end
end

MarketplaceService.ProcessReceipt = function(receipt)
	local player = getPlayerById(receipt.PlayerId)
	local key = productKeyById[receipt.ProductId]
	local data = player and playerData[player]
	if not key or not data then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	local product = Config.Products[key]
	if product.SafeRebirth then
		local ok = rebirth(player, true)
		if not ok then
			-- not enough cash any more: refund as cash so nobody loses out
			data.Cash += payoutFor(player) * 40
		end
	end
	if product.Grant then
		for id, amount in pairs(product.Grant) do
			data.Specials[id] = (data.Specials[id] or 0) + amount
		end
	end
	if product.Cash then
		data.Cash += product.Cash
		fire(R.Notify, player, "+$" .. Config.Format(product.Cash) .. " added. Thanks for the support!")
	end
	if product.CashPayouts then
		data.Cash += payoutFor(player) * product.CashPayouts
	end
	if product.Spins then
		data.Spins += product.Spins
	end
	if product.ExtraSilo then
		if (data.ExtraSilos or 0) >= Config.MaxExtraSilos then
			data.Cash += payoutFor(player) * 100 -- already maxed: refund as cash
		else
			data.ExtraSilos = (data.ExtraSilos or 0) + 1
			local plot = playerPlot[player]
			if plot then
				rebuildLaunch(plot, data)
			end
			fire(R.Notify, player, string.format("New launch silo built! You now fire %d nukes at once.", Config.NukesPerLaunch(data)))
		end
	end
	if product.FloorTier then
		local pending = pendingRobux[player]
		local floor = pending and pending.Kind == "Floor" and Config.Floors[pending.Id]
		if floor and not data.Floors[pending.Id] then
			pendingRobux[player] = nil
			data.Floors[pending.Id] = true
			equipSkin(player, "Floor", pending.Id)
			fire(R.Notify, player, "Unlocked the " .. floor.Name .. " floor!")
		else
			data.Uranium += 1000 * product.FloorTier -- nothing to unlock: refund as uranium
		end
	end
	if product.UpgradeTier then
		if not applyRobuxUpgrade(player) then
			-- nothing valid to upgrade any more: refund as gems so nobody loses out
			local refund = payoutFor(player) * math.max(5, math.floor(product.Price / 5))
			data.Cash += refund
			fire(R.Notify, player, "That upgrade wasn't available any more, so you got $" .. Config.Format(refund) .. " instead.")
		end
	end
	if product.Revenge then
		data.Specials.Barrage += 1
		local attacker = lastAttacker[player]
		if attacker and attacker.Parent then
			local plot = playerPlot[player]
			if plot then
				plot.SpecialReadyAt = 0
			end
			local ok = useSpecial(player, "Barrage", attacker.UserId)
			if not ok then
				fire(R.Notify, player, "Couldn't hit them right now, so the Barrage was saved for later.")
			end
		end
	end
	fire(R.Notify, player, "Thanks for buying " .. product.Name .. "!")
	refresh(player)
	task.spawn(saveData, player)
	return Enum.ProductPurchaseDecision.PurchaseGranted
end

---------------------------------------------------------------------------
-- Remote handlers (never trust the client: re-check everything here)
---------------------------------------------------------------------------
R.LaunchAtRemote.OnServerInvoke = function(player, kind, id)
	local target
	if kind == "Player" and type(id) == "number" then
		target = { Kind = "Player", UserId = id }
	elseif kind == "Ship" and type(id) == "number" then
		target = { Kind = "Ship", Id = id }
	else
		target = { Kind = "Practice" }
	end
	return launch(player, target)
end

-- Aim: pick the exact spot on a target's island. userId 0 = Practice Island.
-- position nil = clear the aim (random spots again).
R.SetAimRemote.OnServerInvoke = function(player, userId, position)
	local plot = playerPlot[player]
	if not plot then
		return false, "Still loading..."
	end
	local targetPlot
	if userId == 0 or userId == nil then
		targetPlot = practicePlot
		userId = 0
	elseif type(userId) == "number" then
		local target = getPlayerById(userId)
		targetPlot = target and target ~= player and playerPlot[target]
		if not targetPlot then
			return false, "That player isn't here."
		end
		if isAlly(player, target) then
			return false, "You can't target your own clan."
		end
	else
		return false, "Pick a target."
	end
	plot.Aim = plot.Aim or {}
	if typeof(position) ~= "Vector3" then
		plot.Aim[userId] = nil
		return true
	end
	local offset = position - targetPlot.Origin
	local half = (targetPlot.IslandSize or Config.IslandSize) / 2
	if math.abs(offset.X) > half or math.abs(offset.Z) > half then
		return false, "Aim at their island!"
	end
	plot.Aim[userId] = Vector3.new(offset.X, 0, offset.Z)
	plot.TargetUserId = userId
	plot.LastTarget = userId == 0 and { Kind = "Practice" } or { Kind = "Player", UserId = userId }
	refresh(player)
	return true
end

-- Everything the aim screen shows about a target island: where it is, its
-- buildings with HP (for the labels and "nearest building"), your blast radius.
R.TargetInfoRemote.OnServerInvoke = function(player, userId)
	local data = playerData[player]
	if not data then
		return nil
	end
	local targetPlot, name
	if userId == 0 or userId == nil then
		targetPlot, name = practicePlot, "Practice Island"
	elseif type(userId) == "number" then
		local target = getPlayerById(userId)
		targetPlot = target and playerPlot[target]
		name = target and displayName(target)
	end
	if not targetPlot then
		return nil
	end
	local buildings = {}
	for id, building in pairs(targetPlot.B or {}) do
		if building.Anchor then
			table.insert(buildings, {
				Name = Config.BuildingNames[id] or id,
				Position = building.Anchor.Position,
				HP = building.HP or Config.BuildingHP,
				MaxHP = Config.BuildingHP,
				Wrecked = building.Wrecked == true,
			})
		end
	end
	return {
		Name = name,
		Origin = targetPlot.Origin,
		Size = targetPlot.IslandSize or Config.IslandSize,
		BlastRadius = Config.BlastRadius(data),
		Buildings = buildings,
	}
end

R.LaunchRemote.OnServerEvent:Connect(function(player)
	local ok, message = launch(player)
	if not ok and message then
		fire(R.Notify, player, message)
	end
end)

R.SetTargetRemote.OnServerInvoke = function(player, userId)
	local plot = playerPlot[player]
	if not plot then
		return false, "Still loading..."
	end
	if userId == 0 or userId == nil then
		plot.TargetUserId = 0
		refresh(player)
		return true
	end
	if type(userId) ~= "number" then
		return false, "Pick a player."
	end
	local target = getPlayerById(userId)
	if not target or not playerPlot[target] or target == player then
		return false, "That player isn't here."
	end
	if isAlly(player, target) then
		return false, "You can't target your own clan."
	end
	plot.TargetUserId = userId
	refresh(player)
	return true
end

R.ShootDownRemote.OnServerInvoke = function(player, id)
	local control = type(id) == "number" and missiles[id]
	if not control or control.Victim ~= player or control.Intercepted then
		return false
	end
	if control.Progress > Config.ShootDownWindow then
		return false, "Too late!"
	end
	control.Intercepted = true
	fire(R.Notify, player, "Nuke SHOT DOWN!")
	warScore(player, control.Attacker, Config.War.Score.ShootDown)
	return true
end

-- Buy / equip an anti-air turret type (cash)
R.TurretTypeRemote.OnServerInvoke = function(player, action, id)
	local data, plot = playerData[player], playerPlot[player]
	local info = type(id) == "string" and Config.TurretTypes[id]
	if not data or not plot or not info then
		return false, "Unknown turret."
	end
	if not Config.TurretAllowed(id, data) then
		return false, info.Removed and "That turret was removed." or "That turret belongs to another faction."
	end
	if action == "Buy" then
		if data.TurretTypes[id] then
			return false, "You already own it."
		end
		if data.Cash < info.Price then
			return false, "Not enough cash."
		end
		data.Cash -= info.Price
		data.TurretTypes[id] = true
	elseif not data.TurretTypes[id] then
		return false, "Buy it first."
	end
	data.EquippedTurret = id
	rebuildAirDefense(plot, data)
	refresh(player)
	return true, info.Name .. " equipped on all your anti-air turrets!"
end

R.BuyRemote.OnServerInvoke = function(player, id, currency)
	return buyUpgrade(player, id, "Cash")
end

R.UseSpecialRemote.OnServerInvoke = function(player, id, targetUserId)
	return useSpecial(player, id, targetUserId)
end

R.GroundRaidRemote.OnServerInvoke = function(player, userId)
	local victim = type(userId) == "number" and getPlayerById(userId) or nil
	return startBoatRaid(player, victim)
end

R.ReturnHomeRemote.OnServerInvoke = function(player)
	local plot = combatPlot[player]
	if not plot or plot.Raider ~= player then
		return false
	end
	endRaid(plot, "Back home with $" .. Config.Format(plot.PlunderTotal or 0) .. "!", displayName(player) .. " retreated.")
	return true
end

R.BuySkillRemote.OnServerInvoke = function(player, id, currency)
	return buySkill(player, id, "Uranium")
end

R.RobuxUpgradeRemote.OnServerInvoke = function(player, kind, id)
	return promptRobuxUpgrade(player, kind == "Skill" and "Skill" or "Upgrade", id)
end

R.RideRemote.OnServerInvoke = function(player)
	return rideNuke(player)
end

R.SpinRemote.OnServerInvoke = function(player)
	return spin(player)
end

R.EquipSkinRemote.OnServerInvoke = function(player, kind, id)
	return equipSkin(player, kind, id)
end

R.BuySkinRemote.OnServerInvoke = function(player, kind, id)
	return buySkin(player, kind, id)
end

R.LockRemote.OnServerInvoke = function(player)
	local plot = playerPlot[player]
	if not plot then
		return false, "Still loading..."
	end
	local t = now()
	if t < plot.LockReadyAt then
		return false, string.format("Base Lock recharging (%ds).", math.ceil(plot.LockReadyAt - t))
	end
	plot.ShieldUntil = math.max(plot.ShieldUntil, t + Config.LockDuration)
	plot.LockReadyAt = t + Config.LockCooldown
	refreshAll()
	return true
end

R.RedeemRemote.OnServerInvoke = function(player, code)
	local data = playerData[player]
	if not data then
		return false, "Still loading..."
	end
	if type(code) ~= "string" then
		return false, "Type a code first."
	end
	code = string.upper((code:gsub("%s", "")))
	local reward = Config.Codes[code]
	if not reward then
		return false, "That code doesn't exist."
	end
	if data.Codes[code] then
		return false, "You already used that code."
	end
	data.Codes[code] = true
	data.Cash += reward.Cash or 0
	data.Uranium += reward.Uranium or 0
	data.Spins += reward.Spins or 0
	if reward.Specials then
		for id, amount in pairs(reward.Specials) do
			data.Specials[id] = (data.Specials[id] or 0) + amount
		end
	end
	refresh(player)
	return true
end

R.RebirthRemote.OnServerInvoke = function(player, safe)
	if safe == true then
		-- Safe Rebirth is a Robux product: check the cash requirement, then prompt
		local data = playerData[player]
		local product = Config.Products.SafeRebirth
		if not data then
			return false, "Still loading..."
		end
		local cost = Config.RebirthCost(data.Rebirths)
		if data.Cash < cost then
			return false, "You need $" .. Config.Format(cost) .. " to rebirth."
		end
		if product.Id == 0 then
			if RunService:IsStudio() then
				return rebirth(player, true) -- test it in Studio before the product exists
			end
			return false, "Safe Rebirth isn't set up yet."
		end
		MarketplaceService:PromptProductPurchase(player, product.Id)
		return true, "prompted"
	end
	return rebirth(player)
end

R.ClanCreateRemote.OnServerInvoke = function(player, name)
	local data = playerData[player]
	if not data then
		return false, "Still loading..."
	end
	if data.Clan ~= "" then
		return false, "Leave your clan first."
	end
	if type(name) ~= "string" then
		return false, "Type a clan name."
	end
	name = (name:gsub("^%s+", ""))
	name = (name:gsub("%s+$", ""))
	if #name < 3 or #name > 16 or not name:match("^[%w ]+$") then
		return false, "Clan names need 3-16 letters, numbers or spaces."
	end
	if data.Cash < Config.ClanCost then
		return false, "Creating a clan costs $" .. Config.Format(Config.ClanCost) .. "."
	end
	local ok, filtered = pcall(function()
		return TextService:FilterStringAsync(name, player.UserId):GetNonChatStringForBroadcastAsync()
	end)
	if not ok then
		return false, "Couldn't check that name. Try again."
	end
	if filtered ~= name then
		return false, "That clan name isn't allowed."
	end
	data.Cash -= Config.ClanCost
	data.Clan = name
	refreshAll()
	return true
end

R.ClanInviteRemote.OnServerInvoke = function(player, userId)
	local data = playerData[player]
	if not data or data.Clan == "" then
		return false, "Create or join a clan first."
	end
	local target = type(userId) == "number" and getPlayerById(userId) or nil
	if not target or target == player or not playerData[target] then
		return false, "That player isn't here."
	end
	if playerData[target].Clan == data.Clan then
		return false, "They're already in your clan."
	end
	pendingInvites[target] = pendingInvites[target] or {}
	pendingInvites[target][data.Clan] = player.DisplayName
	fire(R.Notify, target, player.DisplayName .. " invited you to clan [" .. data.Clan .. "]! Accept in SHOP > CLAN.")
	pushState(target)
	return true
end

R.ClanAcceptRemote.OnServerInvoke = function(player, clanName)
	local data = playerData[player]
	if not data then
		return false, "Still loading..."
	end
	local invites = pendingInvites[player]
	if type(clanName) ~= "string" or not invites or not invites[clanName] then
		return false, "That invite has expired."
	end
	data.Clan = clanName
	pendingInvites[player] = nil
	refreshAll()
	return true
end

R.ClanLeaveRemote.OnServerInvoke = function(player)
	local data = playerData[player]
	if not data or data.Clan == "" then
		return false, "You're not in a clan."
	end
	data.Clan = ""
	refreshAll()
	return true
end

R.HelloRemote.OnServerInvoke = function(player)
	local started = os.clock()
	while not (playerData[player] and playerPlot[player]) and os.clock() - started < 30 do
		task.wait(0.2)
	end
	if not (playerData[player] and playerPlot[player]) then
		return nil, nil
	end
	local message = pendingMessage[player]
	pendingMessage[player] = nil
	return buildState(player), message
end

-- Factions: FactionService owns the rules; the save stays in playerData and the
-- normal autosave / leave save, plus an immediate save when a faction is picked.
L.FactionService.Init({
	GetData = function(p)
		return playerData[p]
	end,
	CanSave = function(p)
		return store ~= nil and not noSave[p]
	end,
	AllowUnsaved = RunService:IsStudio(), -- test the picker in Studio without API access
	OnChanged = function(p)
		Config.EnsureFactionWeapons(playerData[p]) -- hand over the new faction's free pistol
		Config.EnsureFactionTurret(playerData[p]) -- and its free turret
		if playerPlot[p] and playerData[p] then
			rebuildAirDefense(playerPlot[p], playerData[p])
		end
		refresh(p)
		task.spawn(saveData, p)
	end,
})
R.FactionRemote = newRemote("RemoteFunction", "Faction")
R.FactionRemote.OnServerInvoke = function(player, action, arg)
	return L.FactionService.HandleRemote(player, action, arg)
end

-- Country names: CountryNameService validates and filters; the name lives in playerData
-- and is saved like everything else, plus an immediate save when it's chosen.
L.CountryNameService.Init({
	GetData = function(p)
		return playerData[p]
	end,
	CanSave = function(p)
		return store ~= nil and not noSave[p]
	end,
	AllowUnsaved = RunService:IsStudio(),
	OnChanged = function(p)
		task.spawn(saveData, p)
	end,
	OnShownChanged = function()
		refreshAll() -- island sign, and every player's target list
	end,
})
R.CountryNameRemote = newRemote("RemoteFunction", "CountryName")
R.CountryNameRemote.OnServerInvoke = function(player, action, text)
	return L.CountryNameService.HandleRemote(player, action, text)
end

---------------------------------------------------------------------------
-- Progression: daily rewards, daily quests, tutorial, war mode, leaderboards
---------------------------------------------------------------------------
do
R.ProgressRemote = newRemote("RemoteFunction", "Progress")
R.WarRemote = newRemote("RemoteFunction", "War")
R.WarInviteRemote = newRemote("RemoteEvent", "WarInvite")

local wars = {} -- [player] = war table shared by both sides
local warInvites = {} -- [target] = { From = player, Expires = os.clock() }
local warCooldown = {} -- [player] = os.clock() when they can declare again

local function isBot(player)
	return typeof(player) ~= "Instance"
end

local function questDay()
	local d = os.date("!*t")
	return d.year * 1000 + d.yday
end

local function rollQuests(data)
	local day = questDay()
	if data.Quests.Day == day then
		return
	end
	local pool = table.clone(Config.QuestOrder)
	local rng = Random.new()
	local list = {}
	for _ = 1, math.min(Config.QuestsPerDay, #pool) do
		local id = table.remove(pool, rng:NextInteger(1, #pool))
		local tier = rng:NextInteger(1, 3)
		table.insert(list, { Id = id, Tier = tier, Goal = Config.Quests[id].Goals[tier], Progress = 0, Claimed = false })
	end
	data.Quests = { Day = day, List = list }
end

atWar = function(a, b)
	local war = a and wars[a]
	return war ~= nil and not war.Over and (war.A == b or war.B == b)
end

warScore = function(attacker, victim, points)
	if not atWar(attacker, victim) then
		return
	end
	local war = wars[attacker]
	if war.A == attacker then
		war.ScoreA += points
	else
		war.ScoreB += points
	end
	pushState(war.A)
	pushState(war.B)
end

-- Count progress towards daily quests and the tutorial
progressQuest = function(player, kind, amount)
	local data = playerData[player]
	if not data or isBot(player) then
		return
	end
	amount = amount or 1
	rollQuests(data)
	for _, quest in ipairs(data.Quests.List) do
		if quest.Id == kind and not quest.Claimed and quest.Progress < quest.Goal then
			quest.Progress = math.min(quest.Goal, quest.Progress + amount)
			if quest.Progress >= quest.Goal then
				fire(R.Notify, player, "✅ Quest done: " .. string.format(Config.Quests[quest.Id].Text, quest.Goal) .. " - claim it in DAILY!")
			end
		end
	end
	local step = Config.Tutorial[data.Tutorial]
	if step and step.Quest == kind then
		local reward = payoutFor(player) * Config.TutorialRewardPayouts
		data.Cash += reward
		data.Tutorial += 1
		if Config.Tutorial[data.Tutorial] then
			fire(R.Notify, player, "Tutorial step done! +$" .. Config.Format(reward))
		else
			data.Tutorial = 99
			fire(R.Notify, player, "🎓 Tutorial complete! +$" .. Config.Format(reward) .. ". Check DAILY for quests.")
		end
	end
end

local function tutorialTarget(player, step)
	local plot = playerPlot[player]
	if not plot then
		return nil
	end
	local origin = plot.Origin
	if step == 1 then
		return L.at(plot, "Launch", L.LAUNCH_SPOT) + Vector3.new(0, 6, 0) + (origin - origin)
	elseif step == 2 then
		return L.at(plot, "Reactor", L.PAD_ANCHORS.Reactor) + Vector3.new(0, 4, 0)
	elseif step == 3 then
		return L.at(plot, "Reactor", L.BANK_COLLECT_SPOT) + Vector3.new(0, 4, 0)
	elseif step == 4 then
		local holder = plot.SkillPrompt and plot.SkillPrompt.Parent
		if holder and holder:IsA("BasePart") then
			return holder.Position
		end
	end
	return nil
end

local function dailyInfo(data)
	local streak = data.Daily.Streak
	if data.Daily.LastClaim > 0 and os.time() - data.Daily.LastClaim > Config.DailyStreakBreak then
		streak = 0
	end
	local day = streak % #Config.DailyRewards + 1
	local readyAt = data.Daily.LastClaim > 0 and data.Daily.LastClaim + Config.DailyCooldown or 0
	return day, readyAt, streak
end

local function rewardText(cash, uranium, spins)
	local parts = {}
	if cash and cash > 0 then
		table.insert(parts, "$" .. Config.Format(cash))
	end
	if uranium and uranium > 0 then
		table.insert(parts, Config.Format(uranium) .. " uranium")
	end
	if spins and spins > 0 then
		table.insert(parts, spins .. (spins == 1 and " spin" or " spins"))
	end
	return table.concat(parts, " + ")
end

local function claimDaily(player)
	local data = playerData[player]
	if not data then
		return false, "Still loading..."
	end
	local day, readyAt, streak = dailyInfo(data)
	if os.time() < readyAt then
		return false, "Next reward in " .. formatTime(readyAt - os.time()) .. "."
	end
	local reward = Config.DailyRewards[day]
	local cash = math.floor(payoutFor(player) * (reward.Payouts or 0))
	data.Cash += cash
	data.Uranium += reward.Uranium or 0
	data.Spins += reward.Spins or 0
	data.Daily.Streak = streak + 1
	data.Daily.LastClaim = os.time()
	refresh(player)
	return true, string.format("Day %d reward: %s!", day, rewardText(cash, reward.Uranium, reward.Spins))
end

local function claimQuest(player, index)
	local data = playerData[player]
	if not data or type(index) ~= "number" then
		return false
	end
	rollQuests(data)
	local quest = data.Quests.List[index]
	if not quest or quest.Claimed then
		return false, "Already claimed."
	end
	if quest.Progress < quest.Goal then
		return false, "Not finished yet."
	end
	quest.Claimed = true
	local cash = math.floor(payoutFor(player) * Config.QuestRewardPayouts[quest.Tier])
	local uranium = Config.QuestRewardUranium[quest.Tier]
	data.Cash += cash
	data.Uranium += uranium
	addXP(player, 30 * quest.Tier)
	refresh(player)
	return true, "Quest reward: " .. rewardText(cash, uranium) .. "!"
end

R.ProgressRemote.OnServerInvoke = function(player, action, arg)
	if action == "ClaimDaily" then
		return claimDaily(player)
	elseif action == "ClaimQuest" then
		return claimQuest(player, arg)
	elseif action == "SkipTutorial" then
		local data = playerData[player]
		if data then
			data.Tutorial = 99
			refresh(player)
		end
		return true
	end
	return false
end

---------------------------------------------------------------------------
-- War mode
---------------------------------------------------------------------------
local function endWar(war, forfeitBy)
	if war.Over then
		return
	end
	war.Over = true
	if wars[war.A] == war then
		wars[war.A] = nil
	end
	if wars[war.B] == war then
		wars[war.B] = nil
	end
	local winner, loser
	if forfeitBy then
		winner = forfeitBy == war.A and war.B or war.A
		loser = forfeitBy
	elseif war.ScoreA > war.ScoreB then
		winner, loser = war.A, war.B
	elseif war.ScoreB > war.ScoreA then
		winner, loser = war.B, war.A
	end
	local score = string.format("%d - %d", war.ScoreA, war.ScoreB)
	if winner then
		local data = playerData[winner]
		if data then
			local cash = math.floor(payoutFor(winner) * Config.War.PrizePayouts)
			data.Cash += cash
			data.Uranium += Config.War.PrizeUranium
			data.WarWins += 1
			addXP(winner, 250)
			fire(R.Notify, winner, "🏆 You WON the war! +" .. rewardText(cash, Config.War.PrizeUranium))
			refresh(winner)
		end
		local loserData = playerData[loser]
		if loserData and loser ~= forfeitBy then
			local cash = math.floor(payoutFor(loser) * Config.War.LoserPayouts)
			loserData.Cash += cash
			fire(R.Notify, loser, "You lost the war. Consolation: $" .. Config.Format(cash))
			refresh(loser)
		end
		R.Notify:FireAllClients("⚔ WAR OVER: " .. displayName(winner) .. " beat " .. displayName(loser) .. " (" .. score .. ")")
	else
		for _, side in ipairs({ war.A, war.B }) do
			local data = playerData[side]
			if data then
				local cash = math.floor(payoutFor(side) * Config.War.LoserPayouts)
				data.Cash += cash
				refresh(side)
			end
		end
		R.Notify:FireAllClients("⚔ WAR OVER: it's a draw (" .. score .. ")!")
	end
end

local function startWar(a, b)
	local war = { A = a, B = b, ScoreA = 0, ScoreB = 0, EndsAt = now() + Config.War.Duration }
	wars[a] = war
	wars[b] = war
	warInvites[a] = nil
	warInvites[b] = nil
	R.Notify:FireAllClients("⚔ WAR! " .. displayName(a) .. " vs " .. displayName(b) .. " for " .. math.floor(Config.War.Duration / 60) .. " minutes!")
	refresh(a)
	refresh(b)
	task.delay(Config.War.Duration, endWar, war)
	-- demo bots fight back so you can test wars solo in Studio
	for _, side in ipairs({ a, b }) do
		if isBot(side) then
			local enemy = side == a and b or a
			task.spawn(function()
				while not war.Over do
					task.wait(math.random(12, 25))
					if not war.Over and playerPlot[enemy] then
						launch(side, { Kind = "Player", UserId = enemy.UserId })
					end
				end
			end)
		end
	end
end

local function declareWar(player, userId)
	local data = playerData[player]
	local target = type(userId) == "number" and getPlayerById(userId) or nil
	if not data or not target or target == player or not playerData[target] then
		return false, "Pick a player to declare war on."
	end
	if isAlly(player, target) then
		return false, "You can't go to war with your own clan!"
	end
	if wars[player] then
		return false, "You're already at war!"
	end
	if wars[target] then
		return false, displayName(target) .. " is already at war."
	end
	local rankRule = not RunService:IsStudio() -- skipped in Studio so wars can be tested on bots
	if rankRule and (data.Rank < Config.War.MinRank or playerData[target].Rank < Config.War.MinRank) then
		return false, "Both players need Rank " .. Config.War.MinRank .. "+ to fight a war."
	end
	if os.clock() < (warCooldown[player] or 0) then
		return false, "You can declare war again in " .. math.ceil(warCooldown[player] - os.clock()) .. "s."
	end
	warCooldown[player] = os.clock() + Config.War.Cooldown
	if isBot(target) then
		startWar(player, target)
		return true, "War started!"
	end
	local invite = { From = player, Expires = os.clock() + Config.War.InviteTimeout }
	warInvites[target] = invite
	fire(R.WarInviteRemote, target, player.UserId, displayName(player), Config.War.InviteTimeout)
	task.delay(Config.War.InviteTimeout, function()
		if warInvites[target] == invite then
			warInvites[target] = nil
			fire(R.Notify, player, displayName(target) .. " didn't answer your war declaration.")
		end
	end)
	return true, "War declared! Waiting for " .. displayName(target) .. " to accept..."
end

R.WarRemote.OnServerInvoke = function(player, action, userId)
	if action == "Declare" then
		return declareWar(player, userId)
	end
	local invite = warInvites[player]
	if not invite or os.clock() > invite.Expires or not playerData[invite.From] then
		warInvites[player] = nil
		return false, "That war invite has expired."
	end
	warInvites[player] = nil
	if action == "Accept" then
		if wars[player] or wars[invite.From] then
			return false, "Someone is already at war."
		end
		startWar(invite.From, player)
		return true
	end
	fire(R.Notify, invite.From, displayName(player) .. " refused your war. Coward!")
	return true
end

forfeitWar = function(player)
	local war = wars[player]
	if war then
		endWar(war, player)
	end
	warInvites[player] = nil
	warCooldown[player] = nil
end

-- Extra fields added to every client state update
extraState = function(player, state)
	local data = playerData[player]
	if isBot(player) then
		return
	end
	rollQuests(data)
	local day, readyAt, streak = dailyInfo(data)
	local rewards = {}
	for i, reward in ipairs(Config.DailyRewards) do
		rewards[i] = rewardText(math.floor(payoutFor(player) * (reward.Payouts or 0)), reward.Uranium, reward.Spins)
	end
	state.Daily = { Day = day, ReadyAt = readyAt, Streak = streak, Rewards = rewards }
	local quests = {}
	for i, quest in ipairs(data.Quests.List) do
		quests[i] = {
			Text = string.format(Config.Quests[quest.Id].Text, quest.Goal),
			Progress = quest.Progress,
			Goal = quest.Goal,
			Claimed = quest.Claimed,
			Reward = rewardText(math.floor(payoutFor(player) * Config.QuestRewardPayouts[quest.Tier]), Config.QuestRewardUranium[quest.Tier]),
		}
	end
	state.Quests = quests
	local d = os.date("!*t")
	state.QuestsResetIn = 86400 - (d.hour * 3600 + d.min * 60 + d.sec)
	local step = Config.Tutorial[data.Tutorial]
	if step then
		state.Tutorial = { Step = data.Tutorial, Total = #Config.Tutorial, Text = step.Text, Target = tutorialTarget(player, data.Tutorial) }
	end
	local war = wars[player]
	if war and not war.Over then
		local mine = war.A == player
		local enemy = mine and war.B or war.A
		state.War = {
			Enemy = displayName(enemy),
			EnemyUserId = enemy.UserId,
			EndsAt = war.EndsAt,
			Mine = mine and war.ScoreA or war.ScoreB,
			Theirs = mine and war.ScoreB or war.ScoreA,
		}
	end
	state.WarWins = data.WarWins
end

end

---------------------------------------------------------------------------
-- Leaderboards: global OrderedDataStores, shown on boards in the middle and
-- in the TOP window. Falls back to this server's players if stores are off.
---------------------------------------------------------------------------
local LB_KINDS = {
	{ Id = "Nukes", Title = "💥 MOST NUKES", Value = function(data) return data.TotalNukes end },
	{ Id = "Cash", Title = "💰 RICHEST", Value = function(data) return data.Cash end, Money = true },
	{ Id = "Rank", Title = "⭐ HIGHEST RANK", Value = function(data) return data.Rebirths * 1000 + data.Rank end, Rank = true },
	{ Id = "Clans", Title = "🛡 TOP CLANS", Clan = true },
}
local lbStores = {}
pcall(function()
	for _, kind in ipairs(LB_KINDS) do
		lbStores[kind.Id] = DataStoreService:GetOrderedDataStore(Config.LeaderboardKey .. "_" .. kind.Id)
	end
end)
local nameCache = {}

local function nameFor(userId)
	if nameCache[userId] then
		return nameCache[userId]
	end
	local live = getPlayerById(userId)
	if live then
		nameCache[userId] = live.DisplayName
		return live.DisplayName
	end
	local ok, name = pcall(function()
		return Players:GetNameFromUserIdAsync(userId)
	end)
	nameCache[userId] = ok and name or ("Player " .. userId)
	return nameCache[userId]
end

local function formatLB(kind, value)
	if kind.Money then
		return "$" .. Config.Format(value)
	elseif kind.Rank then
		local rebirths, rank = math.floor(value / 1000), value % 1000
		return rebirths > 0 and string.format("R%d  ★%d", rebirths, rank) or ("Rank " .. rank)
	end
	return Config.Format(value)
end

local boardRows = {} -- [kind id] = { TextLabel x size, for every board }
do
	-- a row of 4 boards on every island (east side of the base, facing in)
	local folder = make("Folder", { Name = "Leaderboards" }, workspace)
	for _, kind in ipairs(LB_KINDS) do
		boardRows[kind.Id] = {}
	end
	for index = 1, Config.MaxPlots do
		local o = plotOrigin(index)
		-- each island spot's boards live in their own folder, shown only while that
		-- island exists (islands are built when a player joins and removed when they leave)
		local spot = make("Folder", { Name = "Island" .. index })
		L.lbSpots[index] = { Folder = spot, Parent = folder }
		spot.Parent = L.lbIsland[index] and folder or nil
		for i, kind in ipairs(LB_KINDS) do
			local position = o + Vector3.new(100, 17, -42 + (i - 1) * 28)
			local facing = Vector3.new(-1, 0, 0)
			local board = make("Part", {
				Name = kind.Id .. "Board",
				Anchored = true,
				CanCollide = true,
				Size = Vector3.new(24, 28, 1),
				CFrame = CFrame.lookAt(position, position + facing),
				Color = Color3.fromRGB(20, 24, 34),
				Material = Enum.Material.SmoothPlastic,
			}, spot)
			for _, side in ipairs({ -10, 10 }) do
				make("Part", {
					Anchored = true,
					Size = Vector3.new(1.2, 3.5, 1.2),
					Position = position + Vector3.new(0.8, -15.25, side),
					Color = Color3.fromRGB(60, 60, 70),
					Material = Enum.Material.Metal,
				}, spot)
			end
			make("Part", { Anchored = true, CanCollide = false, Size = Vector3.new(0.4, 1, 24), Position = position + Vector3.new(-0.6, 14.4, 0), Color = Color3.fromRGB(200, 40, 40), Material = Enum.Material.Neon }, spot)
			local gui = make("SurfaceGui", {
				Face = Enum.NormalId.Front,
				SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud,
				PixelsPerStud = 20,
				LightInfluence = 0,
				Brightness = 1.5,
				MaxDistance = 400,
			}, board)
			make("TextLabel", {
				Size = UDim2.fromScale(1, 0.12),
				BackgroundColor3 = Color3.fromRGB(200, 40, 40),
				Text = kind.Title,
				TextScaled = true,
				Font = Enum.Font.GothamBlack,
				TextColor3 = Color3.new(1, 1, 1),
			}, gui)
			local rowHeight = 0.86 / Config.LeaderboardSize
			for row = 1, Config.LeaderboardSize do
				local label = make("TextLabel", {
					Size = UDim2.new(1, -16, rowHeight, -4),
					Position = UDim2.new(0, 8, 0.13 + (row - 1) * rowHeight, 2),
					BackgroundTransparency = row % 2 == 0 and 1 or 0.85,
					BackgroundColor3 = Color3.new(1, 1, 1),
					Text = "",
					TextScaled = true,
					TextXAlignment = Enum.TextXAlignment.Left,
					Font = Enum.Font.GothamBold,
					TextColor3 = row == 1 and Color3.fromRGB(255, 215, 80) or Color3.new(1, 1, 1),
				}, gui)
				table.insert(boardRows[kind.Id], label)
			end
		end
	end
end

local function localRows(kind)
	local rows = {}
	if kind.Clan then
		local totals = {}
		for _, data in pairs(playerData) do
			if data.Clan ~= "" then
				totals[data.Clan] = (totals[data.Clan] or 0) + data.TotalNukes
			end
		end
		for clan, total in pairs(totals) do
			table.insert(rows, { Name = clan, Value = total })
		end
	else
		for player, data in pairs(playerData) do
			table.insert(rows, { Name = L.lbName(player.UserId, player.DisplayName or player.Name), Value = kind.Value(data) })
		end
	end
	table.sort(rows, function(a, b)
		return a.Value > b.Value
	end)
	while #rows > Config.LeaderboardSize do
		table.remove(rows)
	end
	return rows
end

local function refreshLeaderboards()
	-- push this server's numbers
	for player, data in pairs(playerData) do
		if typeof(player) == "Instance" and not noSave[player] then
			for _, kind in ipairs(LB_KINDS) do
				local store = lbStores[kind.Id]
				if store and not kind.Clan then
					pcall(function()
						store:SetAsync(tostring(player.UserId), math.clamp(math.floor(kind.Value(data)), 0, 2 ^ 53))
					end)
				end
			end
		end
	end
	local pending = clanPending
	clanPending = {}
	if lbStores.Clans then
		for clan, count in pairs(pending) do
			pcall(function()
				lbStores.Clans:IncrementAsync(clan, count)
			end)
		end
	end
	-- read the global top 10 (or fall back to this server)
	local all = {}
	for _, kind in ipairs(LB_KINDS) do
		local rows = nil
		local store = lbStores[kind.Id]
		if store then
			local ok, pages = pcall(function()
				return store:GetSortedAsync(false, Config.LeaderboardSize)
			end)
			if ok and pages then
				rows = {}
				for _, entry in ipairs(pages:GetCurrentPage()) do
					local name = kind.Clan and entry.key or L.lbName(tonumber(entry.key) or 0, nameFor(tonumber(entry.key) or 0))
					table.insert(rows, { Name = name, Value = entry.value })
				end
			end
		end
		if not rows or #rows == 0 then
			rows = localRows(kind)
		end
		local labels = boardRows[kind.Id]
		local shown = {}
		for row = 1, Config.LeaderboardSize do
			local entry = rows[row]
			local text = entry and string.format("%d. %s  -  %s", row, entry.Name, formatLB(kind, entry.Value)) or ""
			shown[row] = text
		end
		for index, label in ipairs(labels) do
			label.Text = shown[(index - 1) % Config.LeaderboardSize + 1]
		end
		all[kind.Id] = { Title = kind.Title, Rows = shown }
	end
	ReplicatedStorage:SetAttribute("Leaderboards", HttpService:JSONEncode(all))
end

task.spawn(function()
	task.wait(8)
	while true do
		local ok, err = pcall(refreshLeaderboards)
		if not ok then
			warn("[NukeACountry] Leaderboard refresh failed: " .. tostring(err))
		end
		task.wait(Config.LeaderboardRefresh)
	end
end)

---------------------------------------------------------------------------
-- Event: enemy airship. Click it to shoot it; anti-air turrets help.
-- Everyone who damaged it shares gems and uranium.
---------------------------------------------------------------------------
local eventFolder = make("Folder", { Name = "Event" }, workspace)

local function updateEventState()
	local hp, maxHp = 0, 0
	for _, ship in ipairs(airships) do
		hp += math.max(ship.HP, 0)
		maxHp += ship.MaxHP
	end
	ReplicatedStorage:SetAttribute("EventActive", #airships > 0)
	ReplicatedStorage:SetAttribute("EventHP", hp)
	ReplicatedStorage:SetAttribute("EventMaxHP", math.max(maxHp, 1))
	ReplicatedStorage:SetAttribute("EventShips", #airships)
end
updateEventState()

local function buildAirship(position, forceId)
	local model = make("Model", { Name = "EnemyAirship" }, eventFolder)
	local cf = CFrame.new(position)
	local hull = make("Part", {
		Name = "Hull",
		Anchored = true,
		CanCollide = false,
		Size = Vector3.new(16, 9, 50),
		CFrame = cf,
		Color = Color3.fromRGB(45, 40, 50),
		Material = Enum.Material.Metal,
	}, model)
	model.PrimaryPart = hull
	-- Blender alien ship (random design); falls back to the block airship below
	local alienId = forceId or Config.AlienShips[math.random(1, #Config.AlienShips)]
	local prefix = "Alien_" .. alienId .. "_"
	local alien = assembleModel({ prefix .. "Hull", prefix .. "Trim", prefix .. "Dark", prefix .. "Glow" }, cf, nil, "center")
	if alien then
		local glow = Config.AlienGlow[alienId]
		local hive = Config.AlienFaction[alienId] == "Hive"
		paintBySuffix(alien, {
			Hull = { Config.AlienHull[alienId], hive and Enum.Material.Glass or Enum.Material.Metal },
			Trim = { Config.AlienTrim[alienId] or Color3.fromRGB(120, 115, 135), hive and Enum.Material.Foil or Enum.Material.Metal },
			Dark = { Config.AlienDark[alienId] or Color3.fromRGB(25, 24, 30), Enum.Material.Metal },
			Glow = { glow, Enum.Material.Neon },
		})
		L.animateGlow(alien, glow, hive and 1.1 or 0.55, hive)
		hull.Transparency = 1
		weldModel(alien, hull)
		for _, part in ipairs(alien:GetDescendants()) do
			if part:IsA("BasePart") then
				part.CanQuery = true -- so guns can hit it
			end
		end
		make("PointLight", { Color = glow, Range = 50, Brightness = 3 }, hull)
		local cannon = make("Part", { Size = Vector3.new(1, 1, 1), Transparency = 1, CFrame = cf * CFrame.new(0, -4, -20) }, model)
		weldTo(hull, cannon)
		local gui = make("BillboardGui", { Size = UDim2.fromScale(forceId and 40 or 24, forceId and 5 or 3.5), StudsOffset = Vector3.new(0, forceId and 26 or 18, 0), AlwaysOnTop = true, MaxDistance = 3000 }, hull)
		make("TextLabel", {
			Size = UDim2.fromScale(1, 0.5),
			BackgroundTransparency = 1,
			Font = Enum.Font.GothamBlack,
			TextScaled = true,
			TextColor3 = glow,
			TextStrokeTransparency = 0.3,
			Text = forceId and "☠ BOSS: HARBINGER" or "ALIEN SHIP",
		}, gui)
		local back = make("Frame", { Position = UDim2.fromScale(0, 0.6), Size = UDim2.fromScale(1, 0.35), BackgroundColor3 = Color3.fromRGB(40, 0, 0) }, gui)
		local bar = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = glow, BorderSizePixel = 0 }, back)
		return model, hull, bar, nil, cannon
	end
	local function piece(size, offset, color, material, shape)
		local part = make("Part", { Size = size, CFrame = cf * offset, Color = color, Material = material or Enum.Material.Metal, Shape = shape or Enum.PartType.Block }, model)
		weldTo(hull, part)
		part.CanQuery = true
		return part
	end
	piece(Vector3.new(22, 16, 44), CFrame.new(0, 13, 0), Color3.fromRGB(70, 20, 25), Enum.Material.Fabric)
	piece(Vector3.new(16.4, 1, 50.4), CFrame.new(0, 1, 0), Color3.fromRGB(255, 40, 40), Enum.Material.Neon)
	piece(Vector3.new(30, 1.5, 8), CFrame.new(0, 0, 10), Color3.fromRGB(60, 55, 65))
	for _, x in ipairs({ -15, 15 }) do
		local engine = piece(Vector3.new(6, 4, 4), CFrame.new(x, 0, 18) * CFrame.Angles(0, math.rad(90), 0), Color3.fromRGB(50, 50, 55), Enum.Material.Metal, Enum.PartType.Cylinder)
		make("Fire", { Size = 5, Heat = 0, Color = Color3.fromRGB(255, 90, 40) }, engine)
	end
	local cannon = piece(Vector3.new(2, 2, 10), CFrame.new(0, -5, -14), Color3.fromRGB(30, 30, 30))
	make("PointLight", { Color = Color3.fromRGB(255, 40, 40), Range = 40, Brightness = 3 }, hull)
	local gui = make("BillboardGui", { Size = UDim2.fromScale(24, 3.5), StudsOffset = Vector3.new(0, 26, 0), AlwaysOnTop = true, MaxDistance = 3000 }, hull)
	make("TextLabel", {
		Size = UDim2.fromScale(1, 0.5),
		BackgroundTransparency = 1,
		Font = Enum.Font.GothamBlack,
		TextScaled = true,
		TextColor3 = Color3.fromRGB(255, 90, 80),
		TextStrokeTransparency = 0.3,
		Text = "ENEMY AIRSHIP",
	}, gui)
	local back = make("Frame", { Position = UDim2.fromScale(0, 0.6), Size = UDim2.fromScale(1, 0.35), BackgroundColor3 = Color3.fromRGB(40, 0, 0) }, gui)
	local bar = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(255, 60, 60), BorderSizePixel = 0 }, back)
	return model, hull, bar, nil, cannon
end

local function removeShip(ship)
	for i, other in ipairs(airships) do
		if other == ship then
			table.remove(airships, i)
			break
		end
	end
	ship.Gone = true
	for part, owner in pairs(shipByPart) do
		if owner == ship then
			shipByPart[part] = nil
		end
	end
	if ship.Model.Parent then
		ship.Model:Destroy()
	end
	updateEventState()
end

local function destroyShip(ship)
	if ship.Gone then
		return
	end
	bigBlast(ship.Hull.Position, 50, true, Config.RocketSkins.Inferno)
	local total = 0
	for _, amount in pairs(ship.Damage) do
		total += amount
	end
	for player, amount in pairs(ship.Damage) do
		local data = playerData[player]
		if data and player.Parent and total > 0 then
			local share = amount / total
			local bonus = ship.Boss and Config.Airship.BossRewardMultiplier or 1
			local cash = math.max(1, math.floor(payoutFor(player) * Config.Airship.RewardPayouts * bonus * math.min(1, share * 2)))
			local uranium = math.max(20, math.floor(Config.Airship.RewardUranium * bonus * math.min(1, share * 2)))
			data.Cash += cash
			data.Uranium += uranium
			data.ShipsDowned += 1
			progressQuest(player, "Ships")
			addXP(player, math.floor(Config.Airship.XP * math.min(1, share * 2)))
			fire(R.Notify, player, string.format("Airship down! +$%s, +%s uranium.", Config.Format(cash), Config.Format(uranium)))
			refresh(player)
		end
	end
	removeShip(ship)
	if #airships == 0 then
		R.Notify:FireAllClients("All enemy airships destroyed!")
	end
end

damageShip = function(ship, player, amount)
	if ship.Gone or ship.HP <= 0 then
		return
	end
	ship.HP -= amount
	if player then
		ship.Damage[player] = (ship.Damage[player] or 0) + amount
	end
	ship.Bar.Size = UDim2.fromScale(math.max(ship.HP, 0) / ship.MaxHP, 1)
	updateEventState()
	if ship.HP <= 0 then
		destroyShip(ship)
	end
end

local function randomRingPoint()
	local angle = math.random() * math.pi * 2
	local radius = math.random() * Config.RingRadius * 0.95
	return Vector3.new(math.cos(angle) * radius, 110 + math.random(0, 50), math.sin(angle) * radius)
end

local lastClick = {}
local nextShipId = 0
local function spawnShip(index, count, playerCount)
	local boss = index == 1 -- the first ship of every attack is the boss
	local maxHp = (Config.Airship.BaseHP + Config.Airship.HPPerPlayer * playerCount) * (boss and Config.Airship.BossHPMultiplier or 1)
	local angle = (index / count) * math.pi * 2
	local start = Vector3.new(math.cos(angle) * Config.RingRadius * 0.4, boss and 160 or 130, math.sin(angle) * Config.RingRadius * 0.4)
	local model, hull, bar, click, cannon = buildAirship(start, boss and "Harbinger" or nil)
	local ship = { Model = model, Hull = hull, Bar = bar, Cannon = cannon, HP = maxHp, MaxHP = maxHp, Damage = {}, Ends = os.clock() + Config.Airship.Lifetime, Boss = boss }
	table.insert(airships, ship)

	nextShipId += 1
	ship.Id = nextShipId
	for _, part in ipairs(model:GetDescendants()) do
		if part:IsA("BasePart") then
			shipByPart[part] = ship
		end
	end

	task.spawn(function()
		local waypoint = randomRingPoint()
		local hoverUntil = 0
		local nextBomb = os.clock() + Config.Airship.BombEvery + math.random() * 2
		local nextVolley = os.clock() + 1
		while not ship.Gone do
			local dt = RunService.Heartbeat:Wait()
			if os.clock() > ship.Ends then
				removeShip(ship)
				if #airships == 0 then
					R.Notify:FireAllClients("The enemy airships flew away...")
				end
				break
			end
			-- hover in the ring, drifting from spot to spot
			local pos = hull.Position
			local direction = waypoint - pos
			if direction.Magnitude < 8 then
				if hoverUntil == 0 then
					hoverUntil = os.clock() + 3 + math.random() * 4
				elseif os.clock() > hoverUntil then
					hoverUntil = 0
					-- head for a base half the time, otherwise anywhere in the ring
					local plots = {}
					for _, plot in pairs(playerPlot) do
						table.insert(plots, plot)
					end
					if #plots > 0 and math.random() < 0.6 then
						local pick = plots[math.random(1, #plots)]
						waypoint = pick.Origin + Vector3.new(math.random(-50, 50), 110 + math.random(0, 40), math.random(-50, 50))
					else
						waypoint = randomRingPoint()
					end
				end
				local bob = Vector3.new(0, math.sin(os.clock() * 1.5) * 0.05, 0)
				hull.CFrame = hull.CFrame + bob
			else
				local newPos = pos + direction.Unit * math.min(direction.Magnitude, 40 * dt)
				local flat = Vector3.new(direction.X, 0, direction.Z)
				if flat.Magnitude > 0.5 then
					hull.CFrame = CFrame.lookAt(newPos, newPos + flat)
				else
					hull.CFrame = CFrame.new(newPos) * hull.CFrame.Rotation
				end
			end
			local shipPos = hull.Position

			-- bomb the base below
			if os.clock() >= nextBomb then
				nextBomb = os.clock() + Config.Airship.BombEvery
				local closest, best = nil, math.huge
				for _, plot in pairs(playerPlot) do
					local d = (Vector3.new(plot.Origin.X, 0, plot.Origin.Z) - Vector3.new(shipPos.X, 0, shipPos.Z)).Magnitude
					if d < best then
						closest, best = plot, d
					end
				end
				if closest and best < 160 then
					local target = closest.Origin + randomOffset(50)
					task.spawn(function()
						local hit = flyArc({ From = ship.Cannon.Position, To = target, Height = 10, Duration = 1.4, Skin = Config.RocketSkins.Inferno })
						if hit and closest.Folder.Parent then
							bigBlast(target, 18, false, Config.RocketSkins.Inferno)
							if closest.ShieldUntil <= now() then
								damageRandomBuilding(closest, Config.Airship.BombDamage)
								refresh(closest.Owner)
							end
						end
					end)
				end
			end

			-- anti-air turrets shoot back
			if os.clock() >= nextVolley then
				nextVolley = os.clock() + 1
				for owner, plot in pairs(playerPlot) do
					local data = playerData[owner]
					if data and data.Upgrades.AATurrets > 0 and isWorking(plot, "AirDefense") and (plot.Origin - shipPos).Magnitude < 320 then
						turretFire(plot, shipPos)
						damageShip(ship, owner, Config.Airship.TurretDamage * data.Upgrades.AATurrets * (1 + 0.05 * (data.Upgrades.TurretPower or 0)))
						if ship.Gone then
							break
						end
					end
				end
			end
		end
	end)
end

local function spawnFleet()
	local playerCount = #Players:GetPlayers()
	if playerCount == 0 or #airships > 0 then
		return
	end
	for i = 1, Config.Airship.Count do
		spawnShip(i, Config.Airship.Count, playerCount)
	end
	updateEventState()
	R.Notify:FireAllClients(string.format("⚠ %d ENEMY AIRSHIPS are attacking! Nuke them from LAUNCH or arm your gun (Q) for cash!", Config.Airship.Count))
end

task.spawn(function()
	task.wait(Config.Airship.FirstAfter)
	while true do
		spawnFleet()
		while #airships > 0 do
			task.wait(1)
		end
		task.wait(Config.Airship.Every)
	end
end)

Players.PlayerRemoving:Connect(function(player)
	lastClick[tostring(player.UserId)] = nil
	for _, ship in ipairs(airships) do
		ship.Damage[player] = nil
	end
end)

---------------------------------------------------------------------------
-- Autosave: a crash or shutdown never loses more than a minute
---------------------------------------------------------------------------
task.spawn(function()
	while true do
		task.wait(Config.AutoSaveEvery)
		for player in pairs(playerData) do
			if player.Parent and not noSave[player] then
				task.spawn(saveData, player)
			end
		end
	end
end)

---------------------------------------------------------------------------
-- Main loop: mine, reactor -> bank, auto-launch, pad lights, shields
---------------------------------------------------------------------------
task.spawn(function()
	while true do
		local dt = task.wait(1)
		local t = now()
		for player, data in pairs(playerData) do
			local plot = playerPlot[player]
			if plot then
				if isWorking(plot, "Reactor") then
					data.BankStored = math.min(Config.BankCapacity(data), data.BankStored + Config.ReactorPerSecond(data) * dt)
				end
				if data.Skills.AutoLaunch >= 1 and not riding[player] then
					launch(player)
				end
				local ready = t >= plot.NextLaunch and isWorking(plot, "Launch")
				for i, pad in ipairs(plot.Pads) do
					pad.Light.Color = ready and Color3.fromRGB(80, 255, 90) or Color3.fromRGB(255, 60, 60)
					-- put the rocket back on its pad once reloaded
					if t >= plot.NextLaunch then
						local spot = L.at(plot, "Launch", L.PAD_SPOTS[i]) + Vector3.new(0, 1.5, 0)
						local pivot = pad.Rocket:GetPivot()
						if (pivot.Position - spot).Magnitude > 20 then
							pad.Rocket:PivotTo(pivot + Vector3.new(0, 30, 0))
						end
					end
				end
				plot.Shield.Transparency = plot.ShieldUntil > t and 0.2 or 1
				refresh(player)
			end
		end
	end
end)

-- (A second autosave loop on Config.AutosaveInterval used to run here. It saved the same
-- players on the same 60 s timer without the player.Parent check, doubling DataStore
-- writes and racing the leave save. The loop above is the only autosave now.)

-- Studio-only test hook: ServerStorage.DevHook:Invoke(userId, "Cash", amount) etc.
if RunService:IsStudio() then
	local hook = Instance.new("BindableFunction")
	hook.Name = "DevHook"
	hook.OnInvoke = function(userId, kind, value)
		local player = Players:GetPlayerByUserId(userId)
		local data = player and playerData[player]
		if not data then
			return "no player"
		end
		if kind == "Cash" then
			data.Cash += value
		elseif kind == "Uranium" then
			data.Uranium += value
		elseif kind == "Special" then
			data.Specials[value] = (data.Specials[value] or 0) + 5
		end
		refresh(player)
		return "ok"
	end
	hook.Parent = game:GetService("ServerStorage")
end

---------------------------------------------------------------------------
-- Studio demo: fill the other plots with bot countries so you can see
-- how 10 islands fit together and test weapons on them.
-- Only runs inside Roblox Studio, never in the live game.
---------------------------------------------------------------------------
if Config.StudioDemoBots and RunService:IsStudio() then
	task.delay(3, function()
		local skins = Config.CountrySkinOrder
		for i = 1, Config.MaxPlots - 1 do
			local bot = { Name = "Bot" .. i, DisplayName = "Bot " .. i, UserId = -i, Parent = game }
			local index = claimPlot(bot)
			if not index then
				break
			end
			bots[bot.UserId] = bot
			noSave[bot] = true
			local data = Config.DefaultData()
			data.Upgrades.CountrySize = math.random(0, 9)
			data.Rank = math.random(2, 15)
			data.Upgrades.Drills = math.random(0, 11)
			data.Upgrades.AATurrets = math.random(2, 8)
			data.Upgrades.TurretPower = math.random(0, 50)
			data.Upgrades.Reactor = math.random(1, 100)
			data.Upgrades.Boat = math.random(0, 50)
			local turretIds = Config.TurretTypeOrder
			data.EquippedTurret = turretIds[math.random(1, #turretIds)]
			data.TurretTypes[data.EquippedTurret] = true
			data.Upgrades.TroopTurrets = math.random(0, 6)
			data.Upgrades.Soldiers = math.random(0, 12)
			data.Upgrades.Expansion = math.random(0, 3)
			data.Skills.Salvo = math.random(0, 4)
			local skin = skins[math.random(1, #skins)]
			data.CountrySkins[skin] = true
			data.EquippedCountry = skin
			playerData[bot] = data
			local plot = buildPlot(bot, index, data)
			plot.ShieldUntil = 0
			playerPlot[bot] = plot
		end
		refreshAll()
	end)
end
