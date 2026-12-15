-- CombatController (LocalScript in StarterPlayer > StarterPlayerScripts)
-- When the server marks you as raiding or defending (the "Combat" attribute),
-- this switches to first person, gives you a gun, and turns on fast arena-shooter
-- movement: sprint (Shift), slide (C / Ctrl) and slide-jumping to keep momentum.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Config = require(ReplicatedStorage:WaitForChild("Config"))
local Remotes = ReplicatedStorage:WaitForChild("Remotes")
local FireRemote = Remotes:WaitForChild("Fire")
local HitMarker = Remotes:WaitForChild("HitMarker")
local ReturnHomeRemote = Remotes:WaitForChild("ReturnHome")
local StateUpdate = Remotes:WaitForChild("StateUpdate")
local SlotRemote = Remotes:WaitForChild("Slot")
local PoseRemote = Remotes:WaitForChild("Pose")

local loadout = { "TerranBreach", "", "", "" } -- Primary, Special, Heavy, Melee
local weaponLevels = { TerranBreach = 0 }
local faction = { FactionId = "" } -- for Config.WeaponAllowed (matches the server's choice of gun)
local slot = 1
local function currentWeapon()
	local id = loadout[slot]
	if not id or id == "" or not weaponLevels[id] or not Config.Weapons[id] or not Config.WeaponAllowed(id, faction) then
		local primary = loadout[1]
		id = (primary ~= "" and weaponLevels[primary] and Config.Weapons[primary] and Config.WeaponAllowed(primary, faction)) and primary or Config.DefaultWeapon(faction)
	end
	return id, Config.WeaponStats(id, weaponLevels[id] or 0) -- stats at your upgrade level
end
local onWeaponChanged -- defined below: rebuilds the gun in your hands
StateUpdate.OnClientEvent:Connect(function(state)
	local before = currentWeapon()
	if state.Loadout then
		loadout = state.Loadout
	end
	if state.Weapons then
		weaponLevels = state.Weapons
	end
	if type(state.FactionId) == "string" then
		faction.FactionId = state.FactionId
	end
	if onWeaponChanged and currentWeapon() ~= before then
		onWeaponChanged()
	end
end)

local player = Players.LocalPlayer

local combat = nil -- "Raid", "Defend" or nil
local firing = false
local lastShot = 0
local sprinting = true -- RIVALS-style: you run fast by default (Shift / SPRINT toggles walking)
local feel -- RIVALS feel: speed lines, FOV, double jump, sway (defined below)
local sliding = false
local slideStart = 0
local slideDir = Vector3.zero
local slideSpeed = 0
local slideReadyAt = 0
local momentum = nil -- horizontal velocity kept after a slide-jump
local momentumStart = 0
local recoil = 0
local swing = 0 -- melee swing animation, 1 = mid-swing
local ammo = {} -- [weaponId] = rounds left in the magazine
local reloadStart, reloadEnd, reloadWeapon = 0, 0, nil -- current reload (R, or when the mag runs dry)
local viewmodel = nil
local muzzleFlash = nil
local ads = { Held = false, Amount = 0, Sent = false } -- aim down sights: right mouse / L2 / AIM button
local refreshArmed -- defined below

---------------------------------------------------------------------------
-- HUD
---------------------------------------------------------------------------
local function make(className, props, parent)
	local inst = Instance.new(className)
	for key, value in pairs(props) do
		inst[key] = value
	end
	inst.Parent = parent
	return inst
end

local gui = make("ScreenGui", {
	Name = "CombatHUD",
	ResetOnSpawn = false,
	IgnoreGuiInset = true,
	Enabled = false,
	DisplayOrder = 5,
}, player:WaitForChild("PlayerGui"))

-- Crosshair: four small bars around the centre. Hidden by default - the
-- viewmodel does the aiming, so a reticle in the middle just clutters the view.
local crosshair = make("Frame", {
	AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.fromOffset(40, 40),
	BackgroundTransparency = 1,
	Visible = false,
}, gui)
local bars = {}
for _, info in ipairs({
	{ Vector2.new(0.5, 1), UDim2.new(0.5, 0, 0.5, -5), UDim2.fromOffset(2, 9) },
	{ Vector2.new(0.5, 0), UDim2.new(0.5, 0, 0.5, 5), UDim2.fromOffset(2, 9) },
	{ Vector2.new(1, 0.5), UDim2.new(0.5, -5, 0.5, 0), UDim2.fromOffset(9, 2) },
	{ Vector2.new(0, 0.5), UDim2.new(0.5, 5, 0.5, 0), UDim2.fromOffset(9, 2) },
}) do
	local bar = make("Frame", {
		AnchorPoint = info[1],
		Position = info[2],
		Size = info[3],
		BackgroundColor3 = Color3.new(1, 1, 1),
		BorderSizePixel = 0,
	}, crosshair)
	make("UIStroke", { Thickness = 1, Color = Color3.new(0, 0, 0), Transparency = 0.4 }, bar)
	table.insert(bars, { Bar = bar, Base = info[2] })
end

local hitMark = make("TextLabel", {
	AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.fromOffset(40, 40),
	BackgroundTransparency = 1,
	Font = Enum.Font.GothamBlack,
	TextSize = 34,
	TextColor3 = Color3.fromRGB(255, 255, 255),
	Text = "×",
	TextTransparency = 1,
}, gui)

-- Aiming down sights: a red dot in the middle, or for scoped guns (snipers) in first
-- person, a full scope - everything black except a circle with fine crosshairs.
local adsDot = make("Frame", {
	AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.fromOffset(6, 6),
	BackgroundColor3 = Color3.fromRGB(255, 50, 50),
	BorderSizePixel = 0,
	Visible = false,
}, gui)
make("UICorner", { CornerRadius = UDim.new(0.5, 0) }, adsDot)
make("UIStroke", { Thickness = 1, Color = Color3.new(0, 0, 0), Transparency = 0.5 }, adsDot)
local scope = make("Frame", {
	AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.fromScale(0.86, 0.86),
	SizeConstraint = Enum.SizeConstraint.RelativeYY,
	BackgroundTransparency = 1,
	Visible = false,
}, gui)
make("UICorner", { CornerRadius = UDim.new(0.5, 0) }, scope)
make("UIStroke", { Thickness = 2000, Color = Color3.new(0, 0, 0) }, scope) -- blacks out around the lens
for _, side in ipairs({ 0, 1 }) do
	-- belt and braces for very wide screens
	make("Frame", { AnchorPoint = Vector2.new(1 - side, 0.5), Position = UDim2.fromScale(side, 0.5), Size = UDim2.new(0, 4000, 4, 0), BackgroundColor3 = Color3.new(0, 0, 0), BorderSizePixel = 0 }, scope)
end
make("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, 0, 0, 2), BackgroundColor3 = Color3.new(0, 0, 0), BorderSizePixel = 0 }, scope)
make("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(0, 2, 1, 0), BackgroundColor3 = Color3.new(0, 0, 0), BorderSizePixel = 0 }, scope)
make("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(4, 4), BackgroundColor3 = Color3.fromRGB(255, 50, 50), BorderSizePixel = 0 }, scope)

local banner = make("TextLabel", {
	AnchorPoint = Vector2.new(0.5, 0),
	Position = UDim2.new(0.5, 0, 0, 230),
	Size = UDim2.fromOffset(560, 36),
	BackgroundColor3 = Color3.fromRGB(150, 30, 30),
	BackgroundTransparency = 0.2,
	Font = Enum.Font.GothamBlack,
	TextScaled = true,
	TextColor3 = Color3.new(1, 1, 1),
	Text = "",
}, gui)
make("UICorner", { CornerRadius = UDim.new(0, 10) }, banner)
make("UIPadding", { PaddingTop = UDim.new(0, 6), PaddingBottom = UDim.new(0, 6) }, banner)

local hint = make("TextLabel", {
	AnchorPoint = Vector2.new(0.5, 1),
	Position = UDim2.new(0.5, 0, 1, -16),
	Size = UDim2.fromOffset(620, 22),
	BackgroundTransparency = 1,
	Font = Enum.Font.GothamBold,
	TextScaled = true,
	TextColor3 = Color3.fromRGB(230, 230, 230),
	TextStrokeTransparency = 0.4,
	Text = "Click: shoot  •  1-4: weapons (V / F melee)  •  Shift: walk/run  •  Space x2: double jump  •  C / Ctrl: slide  •  R: reload  •  H: return home",
}, gui)

local weaponLabel = make("TextLabel", {
	AnchorPoint = Vector2.new(1, 1),
	Position = UDim2.new(1, -20, 1, -40),
	Size = UDim2.fromOffset(300, 30),
	BackgroundTransparency = 1,
	Font = Enum.Font.GothamBlack,
	TextScaled = true,
	TextXAlignment = Enum.TextXAlignment.Right,
	TextColor3 = Color3.fromRGB(255, 220, 120),
	TextStrokeTransparency = 0.3,
	Text = "",
}, gui)

-- Bars (section R): SHIELD = the regenerating Personal Shield (only in raids / PvP), ARMOUR = health
-- above 100 from your armour (this bar used to be labelled SHIELD), HEALTH = the first 100.
do
	local holder = make("Frame", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -24), Size = UDim2.fromOffset(320, 60), BackgroundTransparency = 1 }, gui)
	local function bar(y, color)
		local back = make("Frame", { Position = UDim2.fromOffset(0, y), Size = UDim2.new(1, 0, 0, 16), BackgroundColor3 = Color3.fromRGB(20, 22, 30), BackgroundTransparency = 0.3, BorderSizePixel = 0 }, holder)
		make("UICorner", { CornerRadius = UDim.new(0, 4) }, back)
		local fill = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = color, BorderSizePixel = 0 }, back)
		make("UICorner", { CornerRadius = UDim.new(0, 4) }, fill)
		local label = make("TextLabel", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Font = Enum.Font.GothamBlack, TextScaled = true, TextColor3 = Color3.new(1, 1, 1), TextStrokeTransparency = 0.4, ZIndex = 2 }, back)
		return back, fill, label
	end
	local TweenService = game:GetService("TweenService")
	local shieldColor = Color3.fromRGB(150, 235, 255)
	local pshieldBack, pshieldFill, pshieldText = bar(0, shieldColor)
	local armourBack, armourFill, armourText = bar(20, Color3.fromRGB(130, 150, 175))
	local _, healthFill, healthText = bar(40, Color3.fromRGB(90, 220, 90))
	-- shield break: cyan flash at the screen edges + "SHIELD DOWN"
	local breakFlash = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 0 }, gui)
	local breakStroke = make("UIStroke", { Thickness = 26, Color = Color3.fromRGB(110, 225, 255), Transparency = 1 }, breakFlash)
	local breakText = make("TextLabel", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -92), Size = UDim2.fromOffset(240, 26), BackgroundTransparency = 1, Font = Enum.Font.GothamBlack, TextScaled = true, TextColor3 = shieldColor, TextStrokeTransparency = 0.3, TextTransparency = 1, Text = "SHIELD DOWN" }, gui)
	local lastShield, shake = nil, 0
	RunService.Heartbeat:Connect(function(dt)
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if not humanoid then
			return
		end
		local maxArmour = math.max(humanoid.MaxHealth - 100, 0)
		local health = math.clamp(humanoid.Health, 0, 100)
		local armour = math.clamp(humanoid.Health - 100, 0, maxArmour)
		healthFill.Size = UDim2.fromScale(health / 100, 1)
		healthText.Text = math.floor(health + 0.5) .. " HP"
		armourBack.Visible = maxArmour > 0
		armourFill.Size = UDim2.fromScale(maxArmour > 0 and armour / maxArmour or 0, 1)
		armourText.Text = math.floor(armour + 0.5) .. " ARMOUR"
		local pshield = character:GetAttribute("PShield")
		local pmax = character:GetAttribute("PShieldMax")
		pshieldBack.Visible = pshield ~= nil and pmax ~= nil and pmax > 0
		if pshieldBack.Visible then
			pshieldFill.Size = UDim2.fromScale(math.clamp(pshield / pmax, 0, 1), 1)
			pshieldText.Text = math.floor(pshield + 0.5) .. " SHIELD"
			-- recharging: the bar pulses while it fills
			pshieldFill.BackgroundTransparency = character:GetAttribute("PShieldRegen") and (0.25 + 0.25 * math.sin(os.clock() * 12)) or 0
			if lastShield and lastShield > 0 and pshield <= 0 then
				shake = 0.35
				breakStroke.Transparency = 0.15
				breakText.TextTransparency = 0
				TweenService:Create(breakStroke, TweenInfo.new(0.5), { Transparency = 1 }):Play()
				TweenService:Create(breakText, TweenInfo.new(0.9, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { TextTransparency = 1 }):Play()
			end
		end
		lastShield = pshieldBack.Visible and pshield or nil
		shake = math.max(shake - dt, 0)
		pshieldBack.Position = UDim2.fromOffset(shake > 0 and math.random(-4, 4) or 0, 0)
	end)
end

local damageFlash = make("Frame", {
	Size = UDim2.fromScale(1, 1),
	BackgroundColor3 = Color3.fromRGB(200, 0, 0),
	BackgroundTransparency = 1,
	BorderSizePixel = 0,
	ZIndex = 0,
}, gui)

-- Touch buttons for phones and tablets
local touchButtons = {}
if UserInputService.TouchEnabled then
	hint.Visible = false
	local function touchButton(textValue, position, color)
		local b = make("TextButton", {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = position,
			Size = UDim2.fromOffset(84, 84),
			BackgroundColor3 = color,
			BackgroundTransparency = 0.2,
			Font = Enum.Font.GothamBlack,
			TextScaled = true,
			TextColor3 = Color3.new(1, 1, 1),
			Text = textValue,
		}, gui)
		make("UICorner", { CornerRadius = UDim.new(1, 0) }, b)
		make("UIPadding", { PaddingLeft = UDim.new(0, 12), PaddingRight = UDim.new(0, 12) }, b)
		return b
	end
	touchButtons.Fire = touchButton("FIRE", UDim2.new(1, -170, 1, -230), Color3.fromRGB(200, 50, 50))
	touchButtons.Slide = touchButton("SLIDE", UDim2.new(1, -270, 1, -150), Color3.fromRGB(60, 120, 200))
	touchButtons.Sprint = touchButton("RUN", UDim2.new(1, -270, 1, -250), Color3.fromRGB(60, 160, 90))
	touchButtons.Home = touchButton("HOME", UDim2.new(1, -170, 1, -330), Color3.fromRGB(200, 160, 40))
	touchButtons.Swap = touchButton("SWAP", UDim2.new(1, -70, 1, -330), Color3.fromRGB(120, 80, 200))
end

---------------------------------------------------------------------------
-- Gun viewmodel (only you see it)
---------------------------------------------------------------------------
local VIEWMODEL_SCALE = 0.82
-- The meshes come out of Blender barrel-along +Z, but a Roblox camera looks down
-- -Z, so the whole gun has to be spun to face the way you are aiming.
local VIEWMODEL_FACE = CFrame.Angles(0, math.pi, 0)
local function buildViewmodel()
	local id, weapon = currentWeapon()
	local model = make("Model", { Name = "Viewmodel" }, workspace.CurrentCamera)
	local parts = {}
	local folder = ReplicatedStorage:FindFirstChild("Models")
	local looks = {
		Body = { weapon.Body, Enum.Material.Metal },
		Trim = { weapon.Trim, Enum.Material.Metal },
		Dark = { weapon.Dark, Enum.Material.Metal },
		Glow = { weapon.Glow, Enum.Material.Neon },
	}
	-- moving parts (mag, bolt, pump...) are extra meshes Weapon_<Id>_<Tag>_<Group>; the reload animates them
	local rig = Config.WeaponRig(id, folder)
	local meshes = {}
	local bodyPosition = nil
	for _, name in ipairs(Config.WeaponMeshNames(id, folder)) do -- stand-in mesh until its own exists
		local template = folder and folder:FindFirstChild(name, true)
		local tag, suffix = string.match(name, "^Weapon_[%w]+_(%a+)_(%a+)$")
		suffix = suffix or string.match(name, "_(%a+)$")
		if template and template:IsA("BasePart") and looks[suffix] then
			local part = template:Clone()
			-- textured weapons keep their baked SurfaceAppearance (glow parts are always plain neon)
			local keepTextures = weapon.Textured and suffix ~= "Glow" and part:FindFirstChildOfClass("SurfaceAppearance") ~= nil
			for _, child in ipairs(part:GetChildren()) do
				if child:IsA("SurfaceAppearance") and not keepTextures then
					child:Destroy()
				end
			end
			part.Anchored = true
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
			part.CastShadow = false
			if not keepTextures then
				part.Color = looks[suffix][1]
				part.Material = looks[suffix][2]
			end
			part.Size *= VIEWMODEL_SCALE
			part.Parent = model
			table.insert(meshes, { part, template.Position, tag })
			if not tag and suffix == "Body" then
				bodyPosition = template.Position
			end
		end
	end
	local front = -0.9
	if #meshes > 0 then
		-- keep the Blender layout: offsets from the meshes' shared centre, scaled down
		local centre = Vector3.zero
		local minZ = math.huge
		for _, entry in ipairs(meshes) do
			centre += entry[2]
		end
		centre /= #meshes
		for _, entry in ipairs(meshes) do
			local offset = (entry[2] - centre) * VIEWMODEL_SCALE
			-- spin the whole assembly so the barrel points away from the camera
			local placed = VIEWMODEL_FACE * CFrame.new(offset)
			table.insert(parts, { entry[1], placed, entry[3], entry[1].Transparency })
			minZ = math.min(minZ, placed.Position.Z - entry[1].Size.Z / 2)
		end
		front = minZ
		if rig and rig.Tracks and bodyPosition then
			-- rig keys live in the Blender layout; Ref is where the Body centre sits in it
			rig = { Data = rig, Shift = bodyPosition - rig.Ref - centre }
		else
			rig = nil
		end
	else
		-- block gun until the Blender models are imported
		local function piece(size, offset, color, material)
			local part = make("Part", {
				Anchored = true,
				CanCollide = false,
				CanQuery = false,
				CanTouch = false,
				CastShadow = false,
				Size = size,
				Color = color,
				Material = material or Enum.Material.Metal,
			}, model)
			table.insert(parts, { part, offset })
		end
		if weapon.Melee then
			piece(Vector3.new(0.2, 0.2, 0.7), CFrame.new(0, 0, 0.3), weapon.Dark)
			piece(Vector3.new(0.12, 0.25, weapon.Range * 0.15), CFrame.new(0, 0, -weapon.Range * 0.075), weapon.Glow, Enum.Material.Neon)
		else
			piece(Vector3.new(0.35, 0.45, 1.6), CFrame.new(), weapon.Body)
			piece(Vector3.new(0.15, 0.15, 1.1), CFrame.new(0, 0.08, -1.3), weapon.Dark)
			piece(Vector3.new(0.25, 0.6, 0.3), CFrame.new(0, -0.45, 0.35), weapon.Trim)
			piece(Vector3.new(0.12, 0.12, 0.4), CFrame.new(0, 0.3, -0.2), weapon.Glow, Enum.Material.Neon)
			front = -1.85
		end
	end
	if not weapon.Melee then
		local flash = make("Part", {
			Anchored = true,
			CanCollide = false,
			CanQuery = false,
			CanTouch = false,
			CastShadow = false,
			Shape = Enum.PartType.Ball,
			Size = Vector3.new(0.4, 0.4, 0.4),
			Color = weapon.Glow,
			Material = Enum.Material.Neon,
			Transparency = 1,
		}, model)
		table.insert(parts, { flash, CFrame.new(0, 0.05, front - 0.1) })
		muzzleFlash = flash
	else
		muzzleFlash = nil
	end
	return { Model = model, Parts = parts, Melee = weapon.Melee, Rig = (#meshes > 0) and rig or nil }
end

---------------------------------------------------------------------------
-- Entering / leaving first person
---------------------------------------------------------------------------
local function getCharacter()
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart")
	return character, humanoid, root
end

-- zoomed all the way in (Roblox hides your own character, so the gun needs a viewmodel).
-- The camera also ends up close to your head when the ground or a wall pushes it in
-- (looking up from low down): that isn't first person, so check nothing is right behind it.
local function firstPersonView()
	if combat ~= nil then
		return true
	end
	local camera = workspace.CurrentCamera
	if not camera or (camera.CFrame.Position - camera.Focus.Position).Magnitude >= 1.2 then
		return false
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { player.Character, camera }
	return workspace:Raycast(camera.Focus.Position, -camera.CFrame.LookVector * 2.5, params) == nil
end

local function endSlide()
	if sliding then
		PoseRemote:FireServer("Slide", false)
	end
	sliding = false
	slideReadyAt = os.clock() + 0.6
end

-- Reloading
local function roundsLeft(id)
	local mag = Config.WeaponAmmo(id, weaponLevels[id] or 0)
	if not mag then
		return nil
	end
	if ammo[id] == nil then
		ammo[id] = mag
	end
	return ammo[id], mag
end
local function reloading()
	return reloadWeapon ~= nil and os.clock() < reloadEnd
end
local function startReload()
	local id = currentWeapon()
	local left, mag = roundsLeft(id)
	if not left or left >= mag or reloading() then
		return
	end
	local _, time = Config.WeaponAmmo(id, weaponLevels[id] or 0)
	reloadWeapon = id
	reloadStart = os.clock()
	reloadEnd = reloadStart + time
	PoseRemote:FireServer("Reload", time)
	task.delay(time, function()
		if reloadWeapon == id and os.clock() >= reloadEnd - 0.05 then
			ammo[id] = mag
			reloadWeapon = nil
		end
	end)
end

local function enterCombat(mode)
	combat = mode
	player.CameraMode = Enum.CameraMode.LockFirstPerson
	UserInputService.MouseIconEnabled = false
	gui.Enabled = true
	banner.Visible = true
	banner.BackgroundColor3 = mode == "Raid" and Color3.fromRGB(150, 30, 30) or Color3.fromRGB(30, 80, 160)
	if viewmodel then
		viewmodel.Model:Destroy()
	end
	viewmodel = buildViewmodel()
	SlotRemote:FireServer(slot, true)
	-- face the way the server pointed us (towards the vault)
	task.delay(0.3, function()
		local _, _, root = getCharacter()
		local camera = workspace.CurrentCamera
		if combat and root and camera then
			local from = camera.CFrame.Position
			camera.CFrame = CFrame.lookAt(from, from + root.CFrame.LookVector)
		end
	end)
end

local function exitCombat()
	combat = nil
	firing = false
	momentum = nil
	endSlide()
	player.CameraMode = Enum.CameraMode.Classic
	refreshArmed()
	-- push the camera back out to third person
	player.CameraMinZoomDistance = 12
	task.delay(0.1, function()
		player.CameraMinZoomDistance = 0.5
	end)
	local _, humanoid = getCharacter()
	if humanoid then
		humanoid.WalkSpeed = Config.CombatWalkSpeed
		humanoid.CameraOffset = Vector3.zero
	end
	if viewmodel then
		viewmodel.Model:Destroy()
		viewmodel = nil
	end
end

local function onCombatChanged()
	local mode = player:GetAttribute("Combat")
	if mode then
		enterCombat(mode)
	elseif combat then
		exitCombat()
	end
end
player:GetAttributeChangedSignal("Combat"):Connect(onCombatChanged)
onCombatChanged()

---------------------------------------------------------------------------
-- Shooting
---------------------------------------------------------------------------
-- where the barrel of the gun in your hand ends (the far corner along your aim)
local function muzzlePoint(aim)
	local character = player.Character
	local held = character and character:FindFirstChild("HeldWeapon")
	if not held then
		return nil
	end
	local best, point = -math.huge, nil
	local from = character:FindFirstChild("Head") and character.Head.Position or held:GetPivot().Position
	for _, part in ipairs(held:GetDescendants()) do
		if part:IsA("BasePart") then
			local h = part.Size / 2
			for _, c in ipairs({ Vector3.new(h.X, h.Y, h.Z), Vector3.new(-h.X, h.Y, h.Z), Vector3.new(h.X, -h.Y, h.Z), Vector3.new(h.X, h.Y, -h.Z), Vector3.new(-h.X, -h.Y, h.Z), Vector3.new(-h.X, h.Y, -h.Z), Vector3.new(h.X, -h.Y, -h.Z), Vector3.new(-h.X, -h.Y, -h.Z) }) do
				local p = part.CFrame:PointToWorldSpace(c)
				local d = (p - from):Dot(aim)
				if d > best then
					best, point = d, p
				end
			end
		end
	end
	return point
end

local function shoot()
	local camera = workspace.CurrentCamera
	local weaponId, weapon = currentWeapon()
	if not weapon.Melee then
		local left = roundsLeft(weaponId)
		if reloading() then
			return
		end
		if left and left <= 0 then
			startReload()
			return
		end
		if left then
			ammo[weaponId] = left - 1
			if left - 1 <= 0 then
				task.delay(weapon.FireRate, startReload) -- auto-reload once the mag is empty
			end
		end
	end
	if weapon.Melee then
		-- lunge where you're looking, then swing
		local _, humanoid, root = getCharacter()
		if root and humanoid and humanoid.Health > 0 then
			local look = camera.CFrame.LookVector
			local flat = Vector3.new(look.X, 0, look.Z)
			if flat.Magnitude > 0.05 then
				local v = root.AssemblyLinearVelocity
				local push = flat.Unit * (weapon.Lunge or 30)
				root.AssemblyLinearVelocity = Vector3.new(push.X, math.max(v.Y, 0), push.Z)
			end
		end
		swing = 1
	end
	if combat then
		local ray = camera:ViewportPointToRay(camera.ViewportSize.X / 2, camera.ViewportSize.Y / 2)
		FireRemote:FireServer(ray.Origin, ray.Direction, muzzlePoint(ray.Direction.Unit))
	else
		-- armed outside a raid: shoot where the mouse points
		local character = player.Character
		local head = character and character:FindFirstChild("Head")
		if not head then
			return
		end
		local ray = camera:ViewportPointToRay(camera.ViewportSize.X / 2, camera.ViewportSize.Y / 2) -- the crosshair
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = { character }
		local result = workspace:Raycast(ray.Origin, ray.Direction * 2000, params)
		local point = result and result.Position or (ray.Origin + ray.Direction * 2000)
		FireRemote:FireServer(head.Position, point - head.Position, muzzlePoint((point - head.Position).Unit))
	end
	if not weapon.Melee then
		recoil = math.min(recoil + (weapon.Splash and 0.9 or 0.35) + (weapon.Bloom or 0) * 2, 1) -- heavier bloom kicks the crosshair wider
	end
	if viewmodel and muzzleFlash and not weapon.Melee then
		-- first person: draw the tracers here, straight out of the barrel you can see (the
		-- server's copy starts at the gun in your character's hand and arrives a moment late)
		local function volley()
			local flash = muzzleFlash
			if not flash or not viewmodel then
				return
			end
			local params = RaycastParams.new()
			params.FilterType = Enum.RaycastFilterType.Exclude
			params.FilterDescendantsInstances = { player.Character, camera }
			local ray = camera:ViewportPointToRay(camera.ViewportSize.X / 2, camera.ViewportSize.Y / 2)
			for _ = 1, weapon.Pellets or 1 do
				local spread = Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * (weapon.Spread or 0) * 2
				local unit = (ray.Direction.Unit + spread).Unit
				local result = workspace:Raycast(ray.Origin, unit * weapon.Range, params)
				local to = result and result.Position or (ray.Origin + unit * weapon.Range)
				local from = flash.Position
				local distance = (to - from).Magnitude
				if distance > 0.5 then
					local beam = make("Part", {
						Anchored = true,
						CanCollide = false,
						CanQuery = false,
						CanTouch = false,
						CastShadow = false,
						Size = Vector3.new(0.12, 0.12, distance),
						CFrame = CFrame.lookAt(from, to) * CFrame.new(0, 0, -distance / 2),
						Color = weapon.Tracer or weapon.Glow,
						Material = Enum.Material.Neon,
					}, camera)
					task.delay(0.08, beam.Destroy, beam)
				end
			end
		end
		volley()
		for i = 2, weapon.Burst or 1 do
			task.delay(0.07 * (i - 1), volley)
		end
	end
	if muzzleFlash then
		muzzleFlash.Transparency = 0
		task.delay(0.04, function()
			if muzzleFlash then
				muzzleFlash.Transparency = 1
			end
		end)
	end
end

-- in first person your own tracers / muzzle flash come from the gun you see (shoot()),
-- so drop the server's copies of them
task.spawn(function()
	local world = workspace:WaitForChild("World", 60)
	if world then
		local function mine(child)
			if child:GetAttribute("Shooter") == player.UserId then
				return true
			end
			-- fallback: a tracer beam (0.18 thick) or flash that starts at your own character
			local head = player.Character and player.Character:FindFirstChild("Head")
			if not head or not child:IsA("Part") or child.Material ~= Enum.Material.Neon then
				return false
			end
			local start = child.Position
			if child.Size.X < 0.25 and child.Size.Y < 0.25 then
				start = child.CFrame:PointToWorldSpace(Vector3.new(0, 0, child.Size.Z / 2))
			elseif child.Shape ~= Enum.PartType.Ball then
				return false
			end
			return (start - head.Position).Magnitude < 8
		end
		world.ChildAdded:Connect(function(child)
			if viewmodel and mine(child) then
				-- after this frame: destroying it mid-ChildAdded spams Output with
				-- "Something unexpectedly tried to set the parent of Part to NULL"
				task.defer(child.Destroy, child)
			end
		end)
	end
end)

HitMarker.OnClientEvent:Connect(function(killed, kind)
	-- section R: red = kill, cyan = on a shield, bright cyan = you broke a shield, white = health
	hitMark.TextColor3 = killed and Color3.fromRGB(255, 70, 70)
		or kind == "break" and Color3.fromRGB(90, 255, 255)
		or kind == "shield" and Color3.fromRGB(140, 210, 255)
		or Color3.new(1, 1, 1)
	hitMark.TextSize = kind == "break" and 46 or 34
	hitMark.TextTransparency = 0
	task.delay(0.12, function()
		hitMark.TextTransparency = 1
	end)
end)

---------------------------------------------------------------------------
-- Movement
---------------------------------------------------------------------------
local function trySlide()
	local _, humanoid, root = getCharacter()
	if sliding or not humanoid or not root then
		return
	end
	if os.clock() < slideReadyAt or humanoid.FloorMaterial == Enum.Material.Air then
		return
	end
	if humanoid.MoveDirection.Magnitude < 0.1 then
		return
	end
	sliding = true
	PoseRemote:FireServer("Slide", true)
	slideStart = os.clock()
	slideDir = humanoid.MoveDirection.Unit
	slideSpeed = Config.SlideSpeed
end

local function hookHumanoid(character)
	local humanoid = character:WaitForChild("Humanoid", 10)
	if not humanoid then
		return
	end
	humanoid.StateChanged:Connect(function(_, newState)
		if newState == Enum.HumanoidStateType.Jumping and sliding then
			-- slide-jump: carry the slide speed into the air
			momentum = slideDir * slideSpeed * 1.05
			momentumStart = os.clock()
			endSlide()
		end
	end)
	-- put your weapon back in your hand after respawning
	task.delay(1, function()
		if onWeaponChanged then
			onWeaponChanged()
		end
	end)
	local lastHealth = humanoid.Health
	humanoid.HealthChanged:Connect(function(health)
		if combat and health < lastHealth then
			damageFlash.BackgroundTransparency = 0.6
			task.delay(0.1, function()
				damageFlash.BackgroundTransparency = 1
			end)
		end
		lastHealth = health
	end)
end
player.CharacterAdded:Connect(hookHumanoid)
if player.Character then
	task.spawn(hookHumanoid, player.Character)
end

local function armed()
	return combat ~= nil or player:GetAttribute("Armed") == true
end

local function setSlot(newSlot)
	slot = newSlot
	reloadWeapon = nil -- swapping cancels a reload
	SlotRemote:FireServer(slot, armed())
	if onWeaponChanged then
		onWeaponChanged()
	end
end

-- swap the gun in first person when the slot or loadout changes
onWeaponChanged = function()
	if viewmodel then
		viewmodel.Model:Destroy()
		viewmodel = buildViewmodel()
	end
	SlotRemote:FireServer(slot, armed())
end

refreshArmed = function()
	local on = armed()
	gui.Enabled = on
	banner.Visible = combat ~= nil
	hint.Visible = combat ~= nil and not UserInputService.TouchEnabled
	if not combat then
		UserInputService.MouseIconEnabled = not on
	end
end
player:GetAttributeChangedSignal("Armed"):Connect(refreshArmed)

UserInputService.InputBegan:Connect(function(input, processed)
	-- aim down sights while held: right mouse button, or L2 on a controller
	if not processed and (input.UserInputType == Enum.UserInputType.MouseButton2 or input.KeyCode == Enum.KeyCode.ButtonL2) then
		ads.Held = true
	end
	if not processed and input.KeyCode == Enum.KeyCode.Q then
		player:SetAttribute("Armed", not player:GetAttribute("Armed"))
		SlotRemote:FireServer(slot, armed())
		return
	end
	-- V is melee; F also works in combat (outside combat F launches nukes)
	local slotKeys = { [Enum.KeyCode.One] = 1, [Enum.KeyCode.Two] = 2, [Enum.KeyCode.Three] = 3, [Enum.KeyCode.Four] = 4, [Enum.KeyCode.V] = 4 }
	if combat then
		slotKeys[Enum.KeyCode.F] = 4
	end
	if not processed and slotKeys[input.KeyCode] and armed() then
		setSlot(slotKeys[input.KeyCode])
		return
	end
	-- RIVALS-style movement everywhere: Shift sprints, C / Ctrl slides,
	-- jump out of a slide to keep the speed
	if not processed and input.KeyCode == Enum.KeyCode.LeftShift then
		sprinting = not sprinting
		return
	elseif not processed and (input.KeyCode == Enum.KeyCode.C or input.KeyCode == Enum.KeyCode.LeftControl) then
		trySlide()
		return
	elseif not processed and input.KeyCode == Enum.KeyCode.R and armed() then
		startReload()
		return
	end
	if not combat then
		if input.UserInputType == Enum.UserInputType.MouseButton1 and not processed and armed() then
			firing = true
		end
		return
	end
	if input.UserInputType == Enum.UserInputType.MouseButton1 and not processed then
		firing = true
	elseif input.KeyCode == Enum.KeyCode.H and combat == "Raid" and not processed then
		ReturnHomeRemote:InvokeServer()
	end
end)

UserInputService.InputEnded:Connect(function(input)
	if input.UserInputType == Enum.UserInputType.MouseButton1 then
		firing = false
	end
	if input.UserInputType == Enum.UserInputType.MouseButton2 or input.KeyCode == Enum.KeyCode.ButtonL2 then
		ads.Held = false
	end
end)

-- Slide + sprint buttons, always on screen (RIVALS-style movement)
do
	local moveGui = make("ScreenGui", { Name = "MoveButtons", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 4 }, player:WaitForChild("PlayerGui"))
	local function moveButton(label, position, color)
		local b = make("TextButton", {
			AnchorPoint = Vector2.new(1, 1),
			Position = position,
			Size = UDim2.fromOffset(110, 44),
			BackgroundColor3 = color,
			BackgroundTransparency = 0.25,
			Font = Enum.Font.GothamBlack,
			TextScaled = true,
			TextColor3 = Color3.new(1, 1, 1),
			Text = label,
		}, moveGui)
		make("UICorner", { CornerRadius = UDim.new(0, 10) }, b)
		make("UIPadding", { PaddingLeft = UDim.new(0, 8), PaddingRight = UDim.new(0, 8), PaddingTop = UDim.new(0, 6), PaddingBottom = UDim.new(0, 6) }, b)
		return b
	end
	local slideButton = moveButton("SLIDE (C)", UDim2.new(1, -16, 1, -134), Color3.fromRGB(60, 120, 200))
	local sprintButton = moveButton("SPRINT (⇧)", UDim2.new(1, -16, 1, -84), Color3.fromRGB(60, 160, 90))
	sprintButton.BackgroundTransparency = 0
	slideButton.Activated:Connect(trySlide)
	local reloadButton = moveButton("RELOAD (R)", UDim2.new(1, -16, 1, -184), Color3.fromRGB(200, 140, 40))
	reloadButton.Activated:Connect(startReload)
	-- phones / tablets: tap AIM to aim down sights, tap again to stop (mouse: hold right click)
	local aimButton = moveButton("AIM", UDim2.new(1, -16, 1, -234), Color3.fromRGB(150, 70, 200))
	aimButton.Visible = false
	aimButton.Activated:Connect(function()
		ads.Held = not ads.Held
	end)
	RunService.Heartbeat:Connect(function()
		reloadButton.Visible = armed() and Config.WeaponAmmo((currentWeapon())) ~= nil
		local _, held = currentWeapon()
		aimButton.Visible = UserInputService.TouchEnabled and armed() and not held.Melee
		aimButton.BackgroundTransparency = ads.Held and 0 or 0.25
	end)
	sprintButton.Activated:Connect(function()
		sprinting = not sprinting
		sprintButton.BackgroundTransparency = sprinting and 0 or 0.25
	end)
	-- hide them in raids on phones (the raid HUD has its own big buttons)
	RunService.RenderStepped:Connect(function()
		moveGui.Enabled = not (combat and UserInputService.TouchEnabled)
	end)
end

if touchButtons.Fire then
	touchButtons.Fire.MouseButton1Down:Connect(function()
		firing = true
	end)
	touchButtons.Fire.MouseButton1Up:Connect(function()
		firing = false
	end)
	touchButtons.Fire.MouseLeave:Connect(function()
		firing = false
	end)
	touchButtons.Slide.Activated:Connect(trySlide)
	touchButtons.Swap.Activated:Connect(function()
		-- next slot that has a weapon in it
		for step = 1, 4 do
			local nextSlot = (slot + step - 1) % 4 + 1
			local id = loadout[nextSlot]
			if id and id ~= "" and weaponLevels[id] then
				setSlot(nextSlot)
				break
			end
		end
	end)
	touchButtons.Home.Activated:Connect(function()
		if combat == "Raid" then
			ReturnHomeRemote:InvokeServer()
		end
	end)
	touchButtons.Sprint.Activated:Connect(function()
		sprinting = not sprinting
		touchButtons.Sprint.BackgroundTransparency = sprinting and 0 or 0.2
	end)
end

---------------------------------------------------------------------------
-- Poses vs. the default walk/run animation: the animation would pull the arms
-- back down and keep the legs running. After it runs each frame, clear it from
-- the arm joints of anyone holding a gun, and from the leg joints while sliding,
-- so the raised-gun and slide poses show (for every player, on every screen).
---------------------------------------------------------------------------
do
	local ARMS = { { "RightUpperArm", "RightShoulder" }, { "LeftUpperArm", "LeftShoulder" }, { "RightLowerArm", "RightElbow" }, { "LeftLowerArm", "LeftElbow" }, { "RightHand", "RightWrist" }, { "LeftHand", "LeftWrist" } }
	local LEGS = { { "LowerTorso", "Root" }, { "RightUpperLeg", "RightHip" }, { "LeftUpperLeg", "LeftHip" }, { "RightLowerLeg", "RightKnee" }, { "LeftLowerLeg", "LeftKnee" }, { "RightFoot", "RightAnkle" }, { "LeftFoot", "LeftAnkle" }, { "UpperTorso", "Waist" } }
	local function clear(character, list)
		for _, pair in ipairs(list) do
			local part = character:FindFirstChild(pair[1])
			local j = part and part:FindFirstChild(pair[2])
			if j and (j:IsA("Motor6D") or j:IsA("AnimationConstraint")) then
				j.Transform = CFrame.identity
			end
		end
	end
	RunService.Stepped:Connect(function()
		for _, other in ipairs(Players:GetPlayers()) do
			local character = other.Character
			if character then
				if character:GetAttribute("HoldingGun") then
					clear(character, ARMS)
				end
				-- Sliding holds the time the slide ends; once it passes, the legs go
				-- back to the normal walk / run animation by themselves.
				local slideUntil = character:GetAttribute("Sliding")
				if type(slideUntil) == "number" and workspace:GetServerTimeNow() < slideUntil then
					clear(character, LEGS)
				end
			end
		end
	end)
end

---------------------------------------------------------------------------
-- Aiming: when your gun is out, your character turns to face where you aim
-- and the arms tilt up / down with it (everyone sees it).
---------------------------------------------------------------------------
do
	local lastSent, lastPitch = 0, 0
	local autoRotateOff = false
	local mouseLocked = false
	RunService.RenderStepped:Connect(function(dt)
		local character, humanoid, root = getCharacter()
		if not humanoid or not root or humanoid.Health <= 0 then
			return
		end
		local _, weapon = currentWeapon()
		-- Halo-style whenever a gun is out: the mouse turns the camera (cursor locked to the
		-- centre), the body faces where the camera looks, the gun points at the crosshair.
		local aiming = armed() and not weapon.Melee
		if not aiming then
			if autoRotateOff then
				autoRotateOff = false
				humanoid.AutoRotate = true
			end
			if mouseLocked then
				mouseLocked = false
				UserInputService.MouseBehavior = Enum.MouseBehavior.Default
			end
			return
		end
		local camera = workspace.CurrentCamera
		-- Halo-style: body and arms follow the CAMERA's direction, not the point the
		-- crosshair lands on (looking down, that point can be between the camera and you,
		-- which used to spin the character round to face the camera)
		local look = camera.CFrame.LookVector
		if not combat then
			UserInputService.MouseBehavior = Enum.MouseBehavior.LockCenter
			mouseLocked = true
			-- turn the body to face where the camera looks (not while sliding, the slide steers you)
			if not sliding then
				humanoid.AutoRotate = false
				autoRotateOff = true
				local flat = Vector3.new(look.X, 0, look.Z)
				if flat.Magnitude > 0.05 then
					local goal = CFrame.lookAt(root.Position, root.Position + flat)
					root.CFrame = root.CFrame:Lerp(goal, math.min(dt * 18, 1))
				end
			end
		end
		-- arms tilt with the view, but never up over the head or down into the body
		local pitch = math.clamp(math.asin(math.clamp(look.Y, -1, 1)), -Config.AimPitchLimit, Config.AimPitchLimit)
		local t = os.clock()
		if t - lastSent > 0.1 and math.abs(pitch - lastPitch) > 0.03 then
			lastSent = t
			lastPitch = pitch
			PoseRemote:FireServer("Aim", pitch)
		end
	end)
end

---------------------------------------------------------------------------
-- RIVALS feel: speed lines, FOV kick, double jump, camera roll, gun sway,
-- and the movement icons (slide + jump feathers) bottom-left.
---------------------------------------------------------------------------
do
	feel = { Sway = CFrame.new() }
	local AIR_JUMPS = 1
	local airJumps = AIR_JUMPS
	local lastJump = 0
	local fov = 70
	local roll = 0
	local swayYaw, swayPitch = 0, 0
	local lastLook = nil

	local feelGui = make("ScreenGui", { Name = "MoveFeel", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 3 }, player:WaitForChild("PlayerGui"))

	-- speed lines: thin white streaks that shoot in from the screen edges
	local lines = {}
	for i = 1, 18 do
		lines[i] = make("Frame", {
			AnchorPoint = Vector2.new(0.5, 0.5),
			BackgroundColor3 = Color3.new(1, 1, 1),
			BorderSizePixel = 0,
			BackgroundTransparency = 1,
			Size = UDim2.fromOffset(160, 3),
		}, feelGui)
		lines[i]:SetAttribute("Life", math.random())
	end
	local function respawnLine(line)
		local angle = math.random() * math.pi * 2
		local dist = 0.42 + math.random() * 0.12
		line.Position = UDim2.fromScale(0.5 + math.cos(angle) * dist, 0.5 + math.sin(angle) * dist * 0.9)
		line.Rotation = math.deg(angle)
		line.Size = UDim2.fromOffset(90 + math.random() * 160, math.random(2, 4))
		line:SetAttribute("Life", 0)
		line:SetAttribute("Angle", angle)
		line:SetAttribute("Dist", dist)
	end

	-- movement icons: slide (with cooldown) and air-jump feathers
	local icons = make("Frame", { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 16, 1, -70), Size = UDim2.fromOffset(170, 48), BackgroundTransparency = 1 }, feelGui)
	local function icon(x, glyph)
		local label = make("TextLabel", {
			Position = UDim2.fromOffset(x, 0),
			Size = UDim2.fromOffset(48, 48),
			BackgroundColor3 = Color3.fromRGB(20, 24, 34),
			BackgroundTransparency = 0.35,
			Font = Enum.Font.GothamBlack,
			TextScaled = true,
			TextColor3 = Color3.new(1, 1, 1),
			Text = glyph,
		}, icons)
		make("UICorner", { CornerRadius = UDim.new(0, 10) }, label)
		make("UIPadding", { PaddingTop = UDim.new(0, 6), PaddingBottom = UDim.new(0, 6), PaddingLeft = UDim.new(0, 6), PaddingRight = UDim.new(0, 6) }, label)
		local cooldown = make("Frame", { AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.fromScale(1, 0), BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.45, BorderSizePixel = 0, ZIndex = 2 }, label)
		make("UICorner", { CornerRadius = UDim.new(0, 10) }, cooldown)
		return label, cooldown
	end
	local slideIcon, slideCooldown = icon(0, "⤵")
	local featherIcons = {}
	for i = 1, AIR_JUMPS + 1 do
		featherIcons[i] = icon(56 * i, "🪶")
	end

	-- double jump: jump again in mid-air
	local function airJump()
		local _, humanoid, root = getCharacter()
		if not humanoid or not root or humanoid.Health <= 0 then
			return
		end
		local t = os.clock()
		if humanoid.FloorMaterial ~= Enum.Material.Air or t - lastJump < 0.2 or airJumps <= 0 then
			return
		end
		airJumps -= 1
		lastJump = t
		local v = root.AssemblyLinearVelocity
		local push = humanoid.MoveDirection * math.max(Vector3.new(v.X, 0, v.Z).Magnitude, Config.CombatSprintSpeed)
		root.AssemblyLinearVelocity = Vector3.new(push.X, humanoid.JumpPower > 0 and humanoid.JumpPower or 50, push.Z)
		humanoid:ChangeState(Enum.HumanoidStateType.Jumping)
	end
	-- keyboard: a fresh Space press in mid-air; phones: the jump button (JumpRequest)
	UserInputService.InputBegan:Connect(function(input, processed)
		if not processed and input.KeyCode == Enum.KeyCode.Space then
			airJump()
		end
	end)
	UserInputService.JumpRequest:Connect(function()
		if UserInputService.KeyboardEnabled then
			return
		end
		local _, humanoid = getCharacter()
		if humanoid and humanoid.FloorMaterial == Enum.Material.Air then
			airJump()
		end
	end)

	-- the camera rolls into strafes and slides (first person only)
	RunService:BindToRenderStep("RivalsCameraRoll", Enum.RenderPriority.Camera.Value + 1, function()
		if combat and math.abs(roll) > 0.001 then
			local camera = workspace.CurrentCamera
			camera.CFrame = camera.CFrame * CFrame.Angles(0, 0, roll)
		end
	end)

	RunService.RenderStepped:Connect(function(dt)
		local camera = workspace.CurrentCamera
		local _, humanoid, root = getCharacter()
		if not camera or not humanoid or not root then
			return
		end
		local velocity = root.AssemblyLinearVelocity
		local flat = Vector3.new(velocity.X, 0, velocity.Z)
		local speed = flat.Magnitude
		local t = os.clock()
		if humanoid.FloorMaterial ~= Enum.Material.Air then
			airJumps = AIR_JUMPS
		end

		-- FOV opens up the faster you go
		local fast = math.clamp((speed - 18) / 32, 0, 1)
		local targetFov = 70 + fast * 14 + (sliding and 6 or 0)
		fov += (targetFov - fov) * math.min(dt * 8, 1)
		local _, held = currentWeapon()
		camera.FieldOfView = fov * (1 - ads.Amount * Config.AimZoomFor(held))

		-- speed lines
		local strength = math.clamp((speed - 24) / 26, 0, 1)
		for _, line in ipairs(lines) do
			local life = line:GetAttribute("Life") + dt * (2.2 + strength * 2)
			if life >= 1 then
				respawnLine(line)
				life = 0
			end
			line:SetAttribute("Life", life)
			local angle = line:GetAttribute("Angle") or 0
			local dist = (line:GetAttribute("Dist") or 0.45) + life * 0.12
			line.Position = UDim2.fromScale(0.5 + math.cos(angle) * dist, 0.5 + math.sin(angle) * dist * 0.9)
			line.BackgroundTransparency = 1 - strength * 0.55 * math.sin(life * math.pi)
		end

		-- camera roll: lean into strafes, more when sliding
		local side = camera.CFrame.RightVector:Dot(flat) / math.max(Config.CombatSprintSpeed, 1)
		local targetRoll = math.rad(-2.5) * math.clamp(side, -1, 1) + (sliding and math.rad(-5) or 0)
		roll += (targetRoll - roll) * math.min(dt * 10, 1)

		-- gun sway: the gun lags behind your aim and tilts as you strafe
		local look = camera.CFrame.LookVector
		if lastLook then
			local yawDelta = math.atan2(look.X, look.Z) - math.atan2(lastLook.X, lastLook.Z)
			if yawDelta > math.pi then
				yawDelta -= math.pi * 2
			elseif yawDelta < -math.pi then
				yawDelta += math.pi * 2
			end
			local pitchDelta = math.asin(math.clamp(look.Y, -1, 1)) - math.asin(math.clamp(lastLook.Y, -1, 1))
			swayYaw = math.clamp(swayYaw + yawDelta * 0.6, -0.25, 0.25)
			swayPitch = math.clamp(swayPitch + pitchDelta * 0.6, -0.2, 0.2)
		end
		lastLook = look
		swayYaw -= swayYaw * math.min(dt * 9, 1)
		swayPitch -= swayPitch * math.min(dt * 9, 1)
		-- running: the gun lowers and turns in a little (like RIVALS)
		local run = (sprinting and not sliding) and fast or 0
		feel.Sway = CFrame.new(-swayYaw * 0.8 - run * 0.12, -swayPitch * 0.6 - run * 0.18, run * 0.1)
			* CFrame.Angles(swayPitch * 0.8 - run * math.rad(6), swayYaw * 0.9 + run * math.rad(12), side * math.rad(-6) + swayYaw * 0.6)

		-- icons
		local cooldownLeft = math.clamp((slideReadyAt - t) / 0.6, 0, 1)
		slideCooldown.Size = UDim2.fromScale(1, cooldownLeft)
		slideIcon.BackgroundColor3 = sliding and Color3.fromRGB(60, 140, 255) or Color3.fromRGB(20, 24, 34)
		local grounded = humanoid.FloorMaterial ~= Enum.Material.Air
		for i, label in ipairs(featherIcons) do
			-- feather 1 = your normal jump, the rest = air jumps left
			local available = (i == 1 and grounded) or (i > 1 and airJumps >= i - 1)
			label.TextTransparency = available and 0 or 0.65
		end
		icons.Visible = armed() or combat ~= nil
	end)
end

---------------------------------------------------------------------------
-- Every frame
---------------------------------------------------------------------------
-- Movement (sprint, slide, slide-jump momentum, camera dip). Runs in and out of combat.
local function moveStep(dt, t, humanoid, root)
	local velocity = root.AssemblyLinearVelocity
	if sliding then
		local a = (t - slideStart) / Config.SlideTime
		if a >= 1 then
			endSlide()
		else
			slideSpeed = Config.SlideSpeed + (Config.CombatWalkSpeed - Config.SlideSpeed) * a
			root.AssemblyLinearVelocity = Vector3.new(slideDir.X * slideSpeed, velocity.Y, slideDir.Z * slideSpeed)
		end
	else
		humanoid.WalkSpeed = sprinting and Config.CombatSprintSpeed or Config.CombatWalkSpeed
	end

	if momentum then
		local airborne = humanoid.FloorMaterial == Enum.Material.Air
		if (not airborne and t - momentumStart > 0.2) or t - momentumStart > 1.2 then
			momentum = nil
		else
			local horizontal = Vector3.new(velocity.X, 0, velocity.Z)
			local steer = humanoid.MoveDirection
			local direction = momentum.Unit
			if steer.Magnitude > 0.1 then
				local blended = direction:Lerp(steer.Unit, 0.12)
				if blended.Magnitude > 0.01 then
					direction = blended.Unit
				end
			end
			momentum = direction * momentum.Magnitude * 0.995
			if horizontal.Magnitude < momentum.Magnitude then
				root.AssemblyLinearVelocity = Vector3.new(momentum.X, velocity.Y, momentum.Z)
			end
		end
	end

	-- Camera dips while sliding
	local targetOffset = Vector3.zero
	if sliding then
		targetOffset = Vector3.new(0, -2.4, 0)
	elseif not combat and armed() and not firstPersonView() then
		-- armed at home, third person: camera over the right shoulder (closer when aiming)
		targetOffset = Config.AimShoulder + Config.AimShoulderADS * ads.Amount
	end
	humanoid.CameraOffset = humanoid.CameraOffset:Lerp(targetOffset, math.min(dt * 12, 1))

	return velocity
end

-- Crosshair while hip-firing; aiming in swaps it for a red dot, or a full scope (first
-- person, scoped guns) which also hides the gun so you look straight down the lens
local function updateReticle(weapon, firstPerson)
	local gun = armed() and not weapon.Melee
	local scoped = gun and firstPerson and Config.AimScoped(weapon) and ads.Amount > 0.85
	scope.Visible = scoped
	adsDot.Visible = gun and not scoped and ads.Amount > 0.6
	crosshair.Visible = gun and not scoped and ads.Amount <= 0.6
	crosshair.Position = UDim2.fromScale(0.5, 0.5)
	hitMark.Position = UDim2.fromScale(0.5, 0.5)
	if viewmodel then
		for _, entry in ipairs(viewmodel.Parts) do
			entry[1].LocalTransparencyModifier = scoped and 1 or 0
		end
	end
end

-- Viewmodel follows the camera with a little bob and recoil; aiming down sights
-- (ads.Amount 0..1) slides it from the hip to the middle of the view and steadies it
local function placeViewmodel(t, velocity)
	if not viewmodel then
		return
	end
	local camera = workspace.CurrentCamera
	local speed = Vector3.new(velocity.X, 0, velocity.Z).Magnitude
	local steady = 1 - ads.Amount * 0.75
	local bob = math.sin(t * (sprinting and 14 or 10)) * math.min(speed / 30, 1) * 0.06 * steady
	local hip = CFrame.new(0.95, -0.82 + bob, -1.75 + recoil * 0.25) * CFrame.Angles(math.rad(recoil * 6), math.rad(-3), math.rad(2))
	local sights = CFrame.new(0, Config.AimSightHeight + bob, -1.5 + recoil * 0.15) * CFrame.Angles(math.rad(recoil * 3), 0, 0)
	local anchor = camera.CFrame * hip:Lerp(sights, ads.Amount)

	local rigPose = nil
	if reloading() then
		-- reload: the gun dips and rolls over to swap the mag, then snaps back up
		local p = math.clamp((t - reloadStart) / math.max(reloadEnd - reloadStart, 0.1), 0, 1)
		local dip = math.sin(p * math.pi)
		if viewmodel.Rig then
			-- modelled weapon: play its own reload (mag out, bolt, pump...) and only dip a little
			rigPose = Config.WeaponRigPose(viewmodel.Rig.Data, p)
			anchor = anchor * CFrame.new(-0.1 * dip, -0.25 * dip, 0.1 * dip)
		else
			local kick = p > 0.6 and math.sin((p - 0.6) / 0.4 * math.pi) * 0.25 or 0
			anchor = anchor * CFrame.new(-0.25 * dip, -0.55 * dip + kick * 0.3, 0.3 * dip) * CFrame.Angles(math.rad(-25 * dip + kick * 20), math.rad(20 * dip), math.rad(35 * dip))
		end
	end
	if sliding then
		anchor = anchor * CFrame.Angles(0, 0, math.rad(14)) * CFrame.new(-0.15, 0.1, 0)
	end
	if feel then
		anchor = anchor * feel.Sway:Lerp(CFrame.new(), ads.Amount * 0.7) -- steadier when aiming
	end
	if viewmodel.Melee then
		-- blade held up and to the right, sweeps across on a swing
		local s = math.sin(swing * math.pi)
		anchor = camera.CFrame
			* CFrame.new(1.0 - s * 1.6, -0.8 + bob, -1.8 - s * 0.6)
			* CFrame.Angles(math.rad(25 - s * 50), math.rad(10 + s * 40), math.rad(-20 + s * 60))
	end
	-- a rig key (Blender layout, studs) -> the same motion in viewmodel space (centred, scaled, spun)
	local function toViewmodel(key)
		local shifted = CFrame.new(viewmodel.Rig.Shift) * key * CFrame.new(-viewmodel.Rig.Shift)
		return VIEWMODEL_FACE * (CFrame.new(shifted.Position * VIEWMODEL_SCALE) * shifted.Rotation) * VIEWMODEL_FACE:Inverse()
	end
	local gunMove = rigPose and rigPose.Gun and toViewmodel(rigPose.Gun[1]) or CFrame.identity
	for _, entry in ipairs(viewmodel.Parts) do
		local move = gunMove
		local track = rigPose and entry[3] and rigPose[entry[3]]
		if track then
			move = move * toViewmodel(track[1])
		end
		if entry[4] then -- moving parts hide while "off the gun" (the old mag falling away, etc.)
			entry[1].Transparency = (track and not track[2]) and 1 or entry[4]
		end
		entry[1].CFrame = anchor * move * entry[2]
	end
end

RunService.RenderStepped:Connect(function(dt)
	local weaponId, weapon = currentWeapon()
	local left, mag = roundsLeft(weaponId)
	local ammoText = ""
	if left then
		ammoText = reloading() and "   RELOADING..." or string.format("   %d / %d", left, mag)
	end
	weaponLabel.Text = string.format("%s Lv %d  [%d %s]%s", weapon.Name, weaponLevels[weaponId] or 0, slot, Config.WeaponSlots[slot] or "", ammoText)
	weaponLabel.TextColor3 = weapon.Glow
	swing = math.max(swing - dt * 5, 0)
	-- aim down sights: eases in / out; others see the gun raised to eye level
	local aimingIn = ads.Held and armed() and not weapon.Melee and not reloading() and not sliding
	ads.Amount += ((aimingIn and 1 or 0) - ads.Amount) * math.min(dt * 14, 1)
	if aimingIn ~= ads.Sent then
		ads.Sent = aimingIn
		PoseRemote:FireServer("ADS", aimingIn)
	end
	if not combat then
		local firstPerson = firstPersonView()
		-- Halo-style: the crosshair stays in the middle of the screen
		updateReticle(weapon, firstPerson)
		if armed() then
			local t = os.clock()
			if firing and t - lastShot >= weapon.FireRate then
				lastShot = t
				shoot()
			end
			recoil = math.max(recoil - dt * 4, 0)
		end
		local _, humanoid, root = getCharacter()
		local alive = humanoid and root and humanoid.Health > 0
		-- zoomed into first person at home: Roblox hides your character (and the gun in
		-- its hand), so show the first-person gun instead
		local wantViewmodel = alive and armed() and firstPerson
		if wantViewmodel and not viewmodel then
			viewmodel = buildViewmodel()
		elseif not wantViewmodel and viewmodel then
			viewmodel.Model:Destroy()
			viewmodel = nil
			muzzleFlash = nil
		end
		if alive then
			local velocity = moveStep(dt, os.clock(), humanoid, root)
			placeViewmodel(os.clock(), velocity)
		end
		return
	end
	updateReticle(weapon, true)
	local _, humanoid, root = getCharacter()
	if not humanoid or not root or humanoid.Health <= 0 then
		return
	end
	local t = os.clock()

	-- Banner
	if combat == "Raid" then
		local left = (player:GetAttribute("RaidEndsAt") or 0) - workspace:GetServerTimeNow()
		banner.Text = string.format("RAIDING  •  %ds  •  PLUNDER buildings (hold E)  •  H = Return Home", math.max(0, math.ceil(left)))
	else
		banner.Text = "DEFEND YOUR BASE! Stop the raider before they crack your vault"
	end

	-- Shooting
	if firing and t - lastShot >= weapon.FireRate then
		lastShot = t
		shoot()
	end
	recoil = math.max(recoil - dt * 4, 0)
	local spread = 5 + recoil * 10 + (sliding and 4 or 0)
	for _, info in ipairs(bars) do
		local base = info.Base
		local sx = base.X.Offset == 0 and 0 or (base.X.Offset > 0 and spread or -spread)
		local sy = base.Y.Offset == 0 and 0 or (base.Y.Offset > 0 and spread or -spread)
		info.Bar.Position = UDim2.new(0.5, sx, 0.5, sy)
	end

	local velocity = moveStep(dt, t, humanoid, root)

	placeViewmodel(t, velocity)
end)
