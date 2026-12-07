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

local loadout = { "Rifle", "" }
local weaponLevels = { Rifle = 0 }
local slot = 1
local function currentWeapon()
	local id = loadout[slot]
	if not id or id == "" or not weaponLevels[id] then
		id = "Rifle"
	end
	return id, Config.Weapons[id]
end
StateUpdate.OnClientEvent:Connect(function(state)
	if state.Loadout then
		loadout = state.Loadout
	end
	if state.Weapons then
		weaponLevels = state.Weapons
	end
end)

local player = Players.LocalPlayer

local combat = nil -- "Raid", "Defend" or nil
local firing = false
local lastShot = 0
local sprinting = false
local sliding = false
local slideStart = 0
local slideDir = Vector3.zero
local slideSpeed = 0
local slideReadyAt = 0
local momentum = nil -- horizontal velocity kept after a slide-jump
local momentumStart = 0
local recoil = 0
local viewmodel = nil
local muzzleFlash = nil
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

-- Crosshair: four small bars around the centre
local crosshair = make("Frame", {
	AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.fromOffset(40, 40),
	BackgroundTransparency = 1,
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
	Text = "Click: shoot  •  Shift: sprint  •  C / Ctrl: slide  •  Jump while sliding to keep speed  •  H: return home",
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
end

---------------------------------------------------------------------------
-- Gun viewmodel (only you see it)
---------------------------------------------------------------------------
local function buildViewmodel()
	local model = make("Model", { Name = "Viewmodel" }, workspace.CurrentCamera)
	local function piece(size, offset, color, material)
		return make("Part", {
			Anchored = true,
			CanCollide = false,
			CanQuery = false,
			CanTouch = false,
			CastShadow = false,
			Size = size,
			Color = color,
			Material = material or Enum.Material.Metal,
			CFrame = CFrame.new(offset),
		}, model)
	end
	local body = piece(Vector3.new(0.35, 0.45, 1.6), Vector3.zero, Color3.fromRGB(45, 48, 52))
	local parts = {
		{ body, CFrame.new() },
		{ piece(Vector3.new(0.15, 0.15, 1.1), Vector3.zero, Color3.fromRGB(25, 25, 25)), CFrame.new(0, 0.08, -1.3) },
		{ piece(Vector3.new(0.25, 0.6, 0.3), Vector3.zero, Color3.fromRGB(60, 50, 40), Enum.Material.Wood), CFrame.new(0, -0.45, 0.35) },
		{ piece(Vector3.new(0.3, 0.35, 0.7), Vector3.zero, Color3.fromRGB(60, 50, 40), Enum.Material.Wood), CFrame.new(0, -0.05, 1.05) },
		{ piece(Vector3.new(0.12, 0.12, 0.4), Vector3.zero, Color3.fromRGB(80, 200, 120), Enum.Material.Neon), CFrame.new(0, 0.3, -0.2) },
	}
	local flash = piece(Vector3.new(0.4, 0.4, 0.4), Vector3.zero, Color3.fromRGB(255, 200, 90), Enum.Material.Neon)
	flash.Shape = Enum.PartType.Ball
	flash.Transparency = 1
	table.insert(parts, { flash, CFrame.new(0, 0.08, -1.95) })
	muzzleFlash = flash
	return { Model = model, Parts = parts }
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

local function endSlide()
	sliding = false
	slideReadyAt = os.clock() + 0.35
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
	sprinting = false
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
		humanoid.WalkSpeed = 16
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
local function shoot()
	local camera = workspace.CurrentCamera
	if combat then
		local ray = camera:ViewportPointToRay(camera.ViewportSize.X / 2, camera.ViewportSize.Y / 2)
		FireRemote:FireServer(ray.Origin, ray.Direction)
	else
		-- armed outside a raid: shoot where the mouse points
		local character = player.Character
		local head = character and character:FindFirstChild("Head")
		if not head then
			return
		end
		local mouse = UserInputService:GetMouseLocation()
		local ray = camera:ViewportPointToRay(mouse.X, mouse.Y)
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = { character }
		local result = workspace:Raycast(ray.Origin, ray.Direction * 2000, params)
		local point = result and result.Position or (ray.Origin + ray.Direction * 2000)
		FireRemote:FireServer(head.Position, point - head.Position)
	end
	recoil = math.min(recoil + 0.35, 1)
	if muzzleFlash then
		muzzleFlash.Transparency = 0
		task.delay(0.04, function()
			if muzzleFlash then
				muzzleFlash.Transparency = 1
			end
		end)
	end
end

HitMarker.OnClientEvent:Connect(function(killed)
	hitMark.TextColor3 = killed and Color3.fromRGB(255, 70, 70) or Color3.new(1, 1, 1)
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
	if not combat or sliding or not humanoid or not root then
		return
	end
	if os.clock() < slideReadyAt or humanoid.FloorMaterial == Enum.Material.Air then
		return
	end
	if humanoid.MoveDirection.Magnitude < 0.1 then
		return
	end
	sliding = true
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
	SlotRemote:FireServer(slot)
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
	if not processed and input.KeyCode == Enum.KeyCode.Q then
		player:SetAttribute("Armed", not player:GetAttribute("Armed"))
		return
	end
	if not processed and (input.KeyCode == Enum.KeyCode.One or input.KeyCode == Enum.KeyCode.Two) and armed() then
		setSlot(input.KeyCode == Enum.KeyCode.One and 1 or 2)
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
	elseif input.KeyCode == Enum.KeyCode.LeftShift then
		sprinting = true
	elseif input.KeyCode == Enum.KeyCode.C or input.KeyCode == Enum.KeyCode.LeftControl then
		trySlide()
	elseif input.KeyCode == Enum.KeyCode.H and combat == "Raid" and not processed then
		ReturnHomeRemote:InvokeServer()
	end
end)

UserInputService.InputEnded:Connect(function(input)
	if input.UserInputType == Enum.UserInputType.MouseButton1 then
		firing = false
	elseif input.KeyCode == Enum.KeyCode.LeftShift then
		sprinting = false
	end
end)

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
-- Every frame
---------------------------------------------------------------------------
RunService.RenderStepped:Connect(function(dt)
	local weaponId, weapon = currentWeapon()
	weaponLabel.Text = string.format("%s Lv %d  [%d]", weapon.Name, weaponLevels[weaponId] or 0, slot)
	if not combat then
		if armed() then
			local mouse = UserInputService:GetMouseLocation()
			crosshair.Position = UDim2.fromOffset(mouse.X, mouse.Y)
			hitMark.Position = UDim2.fromOffset(mouse.X, mouse.Y)
			local t = os.clock()
			if firing and t - lastShot >= weapon.FireRate then
				lastShot = t
				shoot()
			end
			recoil = math.max(recoil - dt * 4, 0)
		end
		return
	end
	crosshair.Position = UDim2.fromScale(0.5, 0.5)
	hitMark.Position = UDim2.fromScale(0.5, 0.5)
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

	-- Movement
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
	local targetOffset = sliding and Vector3.new(0, -1.8, 0) or Vector3.zero
	humanoid.CameraOffset = humanoid.CameraOffset:Lerp(targetOffset, math.min(dt * 12, 1))

	-- Viewmodel follows the camera with a little bob and recoil
	if viewmodel then
		local camera = workspace.CurrentCamera
		local speed = Vector3.new(velocity.X, 0, velocity.Z).Magnitude
		local bob = math.sin(t * (sprinting and 14 or 10)) * math.min(speed / 30, 1) * 0.06
		local anchor = camera.CFrame
			* CFrame.new(1.15, -1.1 + bob, -2.6 + recoil * 0.25)
			* CFrame.Angles(math.rad(recoil * 6), 0, 0)
		for _, entry in ipairs(viewmodel.Parts) do
			entry[1].CFrame = anchor * entry[2]
		end
	end
end)
