-- ClientUI (LocalScript in StarterPlayer > StarterPlayerScripts)
-- HUD, target picker, shop (upgrades / weapons / arsenal / packs / skins / clan / codes),
-- daily rewards + quests, leaderboards, war mode and the new-player tutorial,
-- spin wheel, incoming-nuke alerts with shoot-down, revenge popup and rocket camera.
-- It never changes money itself; it only asks the server.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local MarketplaceService = game:GetService("MarketplaceService")

local Config = require(ReplicatedStorage:WaitForChild("Config"))
local Remotes = ReplicatedStorage:WaitForChild("Remotes")
local function remote(name)
	return Remotes:WaitForChild(name)
end
local R = {} -- all RemoteEvents/RemoteFunctions (keeps the script under the 200-local limit)
R.StateUpdate = remote("StateUpdate")
R.Notify = remote("Notify")
R.Boom = remote("Boom")
R.IncomingRemote = remote("Incoming")
R.NukedByRemote = remote("NukedBy")
R.RocketCamRemote = remote("RocketCam")
R.LaunchRemote = remote("Launch")
R.SetTargetRemote = remote("SetTarget")
R.SetAimRemote = remote("SetAim")
R.TargetInfoRemote = remote("TargetInfo")
R.ShootDownRemote = remote("ShootDown")
R.LockRemote = remote("Lock")
R.BuyRemote = remote("Buy")
R.UseSpecialRemote = remote("UseSpecial")
R.RedeemRemote = remote("Redeem")
R.RebirthRemote = remote("Rebirth")
R.HelloRemote = remote("Hello")
R.GroundRaidRemote = remote("GroundRaid")
R.SpinRemote = remote("Spin")
R.EquipSkinRemote = remote("EquipSkin")
R.BuySkinRemote = remote("BuySkin")
R.ClanCreateRemote = remote("ClanCreate")
R.ClanInviteRemote = remote("ClanInvite")
R.ClanAcceptRemote = remote("ClanAccept")
R.ClanLeaveRemote = remote("ClanLeave")
R.BuySkillRemote = remote("BuySkill")
R.RideRemote = remote("Ride")
R.OpenPickerRemote = remote("OpenPicker")
R.RobuxUpgradeRemote = remote("RobuxUpgrade")
R.LaunchAtRemote = remote("LaunchAt")
R.WeaponRemote = remote("Weapon")
R.TurretTypeRemote = remote("TurretType")

local player = Players.LocalPlayer
local state = nil
local shownUranium = 0
local clockOffset = 0 -- server os.time() minus local os.time()

local URANIUM = "☢"
local GEM = "💎"
local GOLD = Color3.fromRGB(255, 200, 60)
local PANEL = Color3.fromRGB(20, 22, 30)
local ROW = Color3.fromRGB(36, 39, 52)
local GREEN = Color3.fromRGB(110, 255, 120)
local LIME = Color3.fromRGB(190, 255, 90)
local RED = Color3.fromRGB(210, 45, 45)
local GREY = Color3.fromRGB(80, 82, 92)
local BLUE = Color3.fromRGB(90, 170, 255)
local PURPLE = Color3.fromRGB(170, 90, 255)
local ROBUX = Color3.fromRGB(60, 200, 120)
local WHITE = Color3.new(1, 1, 1)

---------------------------------------------------------------------------
-- UI helpers
---------------------------------------------------------------------------
local function make(className, props, parent)
	local inst = Instance.new(className)
	for key, value in pairs(props) do
		inst[key] = value
	end
	inst.Parent = parent
	return inst
end

local function corner(parent, radius)
	make("UICorner", { CornerRadius = UDim.new(0, radius or 10) }, parent)
end

local function outline(parent, color, thickness)
	return make("UIStroke", {
		Color = color or Color3.new(0, 0, 0),
		Thickness = thickness or 2,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
	}, parent)
end

local function pad(parent, px)
	make("UIPadding", {
		PaddingTop = UDim.new(0, px),
		PaddingBottom = UDim.new(0, px),
		PaddingLeft = UDim.new(0, px),
		PaddingRight = UDim.new(0, px),
	}, parent)
end

local function text(props, parent)
	local defaults = {
		BackgroundTransparency = 1,
		Font = Enum.Font.GothamBold,
		TextScaled = true,
		TextColor3 = WHITE,
		Text = "",
	}
	for key, value in pairs(props) do
		defaults[key] = value
	end
	return make("TextLabel", defaults, parent)
end

local function button(props, parent)
	local defaults = {
		Font = Enum.Font.GothamBlack,
		TextScaled = true,
		TextColor3 = PANEL,
		AutoButtonColor = true,
		Text = "",
	}
	for key, value in pairs(props) do
		defaults[key] = value
	end
	local b = make("TextButton", defaults, parent)
	corner(b, 10)
	pad(b, 7)
	return b
end

local scalers = {}
local function scaled(guiObject)
	table.insert(scalers, make("UIScale", {}, guiObject))
end

local function clock(seconds)
	seconds = math.max(0, math.ceil(seconds))
	if seconds >= 3600 then
		return string.format("%d:%02d:%02d", math.floor(seconds / 3600), math.floor(seconds % 3600 / 60), seconds % 60)
	end
	return string.format("%d:%02d", math.floor(seconds / 60), seconds % 60)
end

local function serverOsTime()
	return os.time() + clockOffset
end

local function list(parent, position, size)
	local frame = make("ScrollingFrame", {
		Position = position,
		Size = size,
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		ScrollBarThickness = 6,
		CanvasSize = UDim2.new(),
		AutomaticCanvasSize = Enum.AutomaticSize.Y,
	}, parent)
	make("UIListLayout", { Padding = UDim.new(0, 8), SortOrder = Enum.SortOrder.LayoutOrder }, frame)
	return frame
end

local function clearList(frame)
	for _, child in ipairs(frame:GetChildren()) do
		if child:IsA("GuiObject") then
			child:Destroy()
		end
	end
end

-- Row: title + description on the left, up to two buttons on the right.
local function makeRow(parent, order, buttonCount)
	local row = make("Frame", { LayoutOrder = order, Size = UDim2.new(1, -10, 0, 72), BackgroundColor3 = ROW }, parent)
	corner(row, 10)
	local rightSpace = buttonCount == 2 and 270 or (buttonCount == 1 and 160 or 20)
	local title = text({
		Position = UDim2.fromOffset(12, 6),
		Size = UDim2.new(1, -rightSpace, 0, 28),
		Font = Enum.Font.GothamBlack,
		TextXAlignment = Enum.TextXAlignment.Left,
	}, row)
	local desc = text({
		Position = UDim2.fromOffset(12, 38),
		Size = UDim2.new(1, -rightSpace, 0, 26),
		Font = Enum.Font.Gotham,
		TextXAlignment = Enum.TextXAlignment.Left,
		TextWrapped = true,
		TextColor3 = Color3.fromRGB(190, 192, 205),
	}, row)
	local buttons = {}
	for i = 1, buttonCount or 0 do
		buttons[i] = button({
			AnchorPoint = Vector2.new(1, 0.5),
			Position = UDim2.new(1, -10 - (i - 1) * 128, 0.5, 0),
			Size = UDim2.fromOffset(buttonCount == 2 and 120 or 140, 50),
			BackgroundColor3 = GREEN,
		}, row)
	end
	return row, title, desc, buttons[1], buttons[2]
end

-- A small 3D preview of a Blender model inside a shop row (weapons, turrets, skins).
-- names = mesh names in ReplicatedStorage > Models; looks = { Suffix = { Color, Material } }
local function addPreview(row, title, desc, names, looks, rightOffset)
	local folder = ReplicatedStorage:FindFirstChild("Models")
	if not folder then
		return
	end
	local model = Instance.new("Model")
	for _, name in ipairs(names) do
		local template = folder:FindFirstChild(name, true)
		if template and template:IsA("BasePart") then
			local part = template:Clone()
			local suffix = string.match(name, "_([%a]+)%d*$")
			-- looks.KeepTextures: show the baked SurfaceAppearance instead of repainting (glow stays neon)
			local textured = looks and looks.KeepTextures and suffix ~= "Glow" and part:FindFirstChildOfClass("SurfaceAppearance") ~= nil
			for _, child in ipairs(part:GetChildren()) do
				if child:IsA("SurfaceAppearance") and not textured then
					child:Destroy()
				end
			end
			part.Anchored = true
			local look = not textured and looks and suffix and looks[suffix]
			if look then
				part.Color = look[1]
				part.Material = look[2] or part.Material
			end
			part.Parent = model
		end
	end
	if #model:GetChildren() == 0 then
		model:Destroy()
		return
	end
	local viewport = make("ViewportFrame", {
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.new(1, -rightOffset, 0.5, 0),
		Size = UDim2.fromOffset(110, 66),
		BackgroundColor3 = Color3.fromRGB(26, 28, 38),
		BackgroundTransparency = 0.2,
		Ambient = Color3.fromRGB(170, 170, 185),
		LightColor = Color3.fromRGB(255, 255, 255),
		LightDirection = Vector3.new(-1, -1.5, -0.5),
	}, row)
	corner(viewport, 8)
	model.Parent = viewport
	local cf, size = model:GetBoundingBox()
	local camera = Instance.new("Camera")
	camera.FieldOfView = 30
	camera.Parent = viewport
	viewport.CurrentCamera = camera
	local distance = size.Magnitude * 1.9
	camera.CFrame = CFrame.lookAt(cf.Position + Vector3.new(distance * 0.85, distance * 0.3, -distance * 0.35), cf.Position)
	title.Size = title.Size - UDim2.fromOffset(120, 0)
	desc.Size = desc.Size - UDim2.fromOffset(120, 0)
	-- click the preview to inspect it up close
	local inspect = Instance.new("TextButton")
	inspect.Size = UDim2.fromScale(1, 1)
	inspect.BackgroundTransparency = 1
	inspect.Text = "🔍"
	inspect.TextXAlignment = Enum.TextXAlignment.Right
	inspect.TextYAlignment = Enum.TextYAlignment.Bottom
	inspect.TextSize = 16
	inspect.TextColor3 = Color3.new(1, 1, 1)
	inspect.ZIndex = viewport.ZIndex + 1
	inspect.Parent = viewport
	inspect.Activated:Connect(function()
		if R.Inspect then
			R.Inspect(model, title.Text)
		end
	end)
end

local gui = make("ScreenGui", {
	Name = "NukeHUD",
	ResetOnSpawn = false,
	ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
}, player:WaitForChild("PlayerGui"))

---------------------------------------------------------------------------
-- Toasts
---------------------------------------------------------------------------
local toastFrame = make("Frame", {
	AnchorPoint = Vector2.new(0.5, 0),
	Position = UDim2.new(0.5, 0, 0, 190),
	Size = UDim2.fromOffset(580, 60),
	BackgroundColor3 = PANEL,
	BackgroundTransparency = 0.1,
	Visible = false,
	ZIndex = 20,
}, gui)
corner(toastFrame, 12)
local toastStroke = outline(toastFrame, LIME, 2)
scaled(toastFrame)
local toastLabel = text({ Position = UDim2.fromOffset(12, 6), Size = UDim2.new(1, -24, 1, -12), TextWrapped = true, ZIndex = 21 }, toastFrame)
local toastToken = 0
local function toast(message, duration, color)
	toastToken += 1
	local mine = toastToken
	toastLabel.Text = message
	toastStroke.Color = color or LIME
	toastFrame.Visible = true
	task.delay(duration or 2.5, function()
		if toastToken == mine then
			toastFrame.Visible = false
		end
	end)
end

local function promptRobux(key)
	local product = Config.Products[key]
	if not product or product.Id == 0 then
		toast("Robux purchases aren't set up yet. Add the product IDs in Config.", 4)
		return
	end
	MarketplaceService:PromptProductPurchase(player, product.Id)
end

---------------------------------------------------------------------------
-- Top panel
---------------------------------------------------------------------------
local top = make("Frame", {
	AnchorPoint = Vector2.new(0.5, 0),
	Position = UDim2.new(0.5, 0, 0, 10),
	Size = UDim2.fromOffset(560, 140),
	BackgroundColor3 = PANEL,
	BackgroundTransparency = 0.15,
}, gui)
corner(top, 14)
outline(top, GOLD, 2)
scaled(top)

local cashLabel = text({ Position = UDim2.fromOffset(16, 8), Size = UDim2.new(0.4, -16, 0, 40), Font = Enum.Font.GothamBlack, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = GREEN, Text = "$0" }, top)
local gemLabel = text({ AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 14), Size = UDim2.new(0.28, 0, 0, 28), Font = Enum.Font.GothamBlack, TextColor3 = GREEN, Text = "+$0/s" }, top)
local uraniumLabel = text({ AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -16, 0, 8), Size = UDim2.new(0.33, -16, 0, 40), Font = Enum.Font.GothamBlack, TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = Color3.fromRGB(220, 140, 255), Text = "" }, top) -- shows rebirths now (uranium is gone)
local rateLabel = text({ Position = UDim2.fromOffset(16, 52), Size = UDim2.new(1, -32, 0, 18), TextColor3 = Color3.fromRGB(200, 200, 210) }, top)
local targetLabel = text({ Position = UDim2.fromOffset(16, 74), Size = UDim2.new(1, -32, 0, 22), TextColor3 = GOLD, Text = "Loading..." }, top)
local defenseLabel = text({ Position = UDim2.fromOffset(16, 100), Size = UDim2.new(1, -32, 0, 18), TextColor3 = BLUE }, top)
local rankBack = make("Frame", { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 1, 6), Size = UDim2.new(0.7, 0, 0, 20), BackgroundColor3 = PANEL }, top)
corner(rankBack, 8)
outline(rankBack, GOLD, 1)
local rankFill = make("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = GOLD, BorderSizePixel = 0 }, rankBack)
corner(rankFill, 8)
local rankLabel = text({ Size = UDim2.fromScale(1, 1), TextColor3 = WHITE, TextStrokeTransparency = 0.4, ZIndex = 2 }, rankBack)
local buildingLabel = text({ Position = UDim2.fromOffset(16, 120), Size = UDim2.new(1, -32, 0, 14), TextColor3 = Color3.fromRGB(255, 120, 90), Font = Enum.Font.Gotham }, top)

---------------------------------------------------------------------------
-- Launch button + weapons bar
---------------------------------------------------------------------------
local launchButton = make("TextButton", {
	AnchorPoint = Vector2.new(0.5, 1),
	Position = UDim2.new(0.5, 0, 1, -20),
	Size = UDim2.fromOffset(320, 92),
	BackgroundColor3 = RED,
	AutoButtonColor = true,
	Text = "",
}, gui)
corner(launchButton, 18)
outline(launchButton, Color3.fromRGB(255, 230, 120), 3)
scaled(launchButton)
local launchTitle = text({ Position = UDim2.fromOffset(12, 8), Size = UDim2.new(1, -24, 0.55, -8), Font = Enum.Font.GothamBlack, Text = "LAUNCH NUKE" }, launchButton)
local launchSub = text({ Position = UDim2.new(0, 12, 0.55, 2), Size = UDim2.new(1, -24, 0.45, -12), TextColor3 = Color3.fromRGB(255, 235, 200) }, launchButton)

local weaponBar = make("Frame", {
	AnchorPoint = Vector2.new(0.5, 1),
	Position = UDim2.new(0.5, 0, 1, -122),
	Size = UDim2.fromOffset(640, 54),
	BackgroundTransparency = 1,
}, gui)
scaled(weaponBar)
make("UIListLayout", {
	FillDirection = Enum.FillDirection.Horizontal,
	HorizontalAlignment = Enum.HorizontalAlignment.Center,
	Padding = UDim.new(0, 8),
	SortOrder = Enum.SortOrder.LayoutOrder,
}, weaponBar)
local weaponButtons = {} -- special weapons now live in the Shop and the Weapons Depot
local rideButton = button({ LayoutOrder = 5, Size = UDim2.fromOffset(150, 54), BackgroundColor3 = Color3.fromRGB(230, 120, 40), TextColor3 = WHITE, Text = "🚀 RIDE IT" }, weaponBar)
outline(rideButton, PANEL, 2)
local raidButton = button({ LayoutOrder = 10, Size = UDim2.fromOffset(150, 54), BackgroundColor3 = Color3.fromRGB(40, 120, 200), TextColor3 = WHITE, Text = "⚓ RAID BY BOAT" }, weaponBar)
outline(raidButton, PANEL, 2)

---------------------------------------------------------------------------
-- Side buttons
---------------------------------------------------------------------------
local side = make("Frame", {
	Name = "SideLinks", -- FactionUI adds its link here
	AnchorPoint = Vector2.new(0, 1),
	Position = UDim2.new(0, 14, 1, -16),
	Size = UDim2.fromOffset(150, 330),
	BackgroundTransparency = 1,
}, gui)
scaled(side)
make("UIListLayout", { Padding = UDim.new(0, 10), SortOrder = Enum.SortOrder.LayoutOrder }, side)
local shopButton = button({ LayoutOrder = 1, Size = UDim2.fromOffset(150, 54), BackgroundColor3 = GOLD, Text = "SHOP" }, side)
local spinButton = button({ LayoutOrder = 2, Size = UDim2.fromOffset(150, 54), BackgroundColor3 = PURPLE, TextColor3 = WHITE, Text = "SPIN" }, side)
local skillsButton = button({ LayoutOrder = 3, Size = UDim2.fromOffset(150, 54), BackgroundColor3 = LIME, Text = "☢ SKILLS" }, side)
local targetButton = button({ LayoutOrder = 4, Size = UDim2.fromOffset(150, 54), BackgroundColor3 = Color3.fromRGB(230, 90, 60), TextColor3 = WHITE, Text = "🔫 ARM (Q)" }, side)
local lockButton = button({ LayoutOrder = 5, Size = UDim2.fromOffset(150, 54), BackgroundColor3 = BLUE, Text = "LOCK BASE" }, side)
for _, b in ipairs({ shopButton, spinButton, skillsButton, targetButton, lockButton }) do
	outline(b, PANEL, 2)
end

---------------------------------------------------------------------------
-- Modal windows
---------------------------------------------------------------------------
local windows = {}
local function makeWindow(name, width, height, accent)
	local window = make("Frame", {
		Name = name,
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.52),
		Size = UDim2.fromOffset(width, height),
		BackgroundColor3 = PANEL,
		BackgroundTransparency = 0.04,
		Visible = false,
		ZIndex = 5,
	}, gui)
	corner(window, 16)
	outline(window, accent or GOLD, 3)
	scaled(window)
	local close = button({
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -12, 0, 12),
		Size = UDim2.fromOffset(44, 44),
		BackgroundColor3 = RED,
		TextColor3 = WHITE,
		Text = "X",
	}, window)
	close.Activated:Connect(function()
		window.Visible = false
	end)
	windows[name] = window
	return window
end

local function openWindow(name)
	for windowName, window in pairs(windows) do
		window.Visible = windowName == name
	end
end

---------------------------------------------------------------------------
-- Shop
---------------------------------------------------------------------------
local shop = makeWindow("Shop", 730, 560)
local tabs, pages = {}, {}
local TAB_NAMES = { "UPGRADES", "WEAPONS", "ARMOR", "TURRETS", "ARSENAL", "DECOR", "PACKS", "SKINS", "CLAN", "CODES" }
local function setTab(name)
	for tabName, page in pairs(pages) do
		page.Visible = tabName == name
		tabs[tabName].BackgroundColor3 = tabName == name and GOLD or GREY
	end
end
for i, name in ipairs(TAB_NAMES) do
	tabs[name] = button({ Position = UDim2.fromOffset(10 + (i - 1) * 65, 12), Size = UDim2.fromOffset(62, 44), BackgroundColor3 = GREY, Text = name }, shop)
	tabs[name].Activated:Connect(function()
		setTab(name)
	end)
	pages[name] = make("Frame", { Position = UDim2.fromOffset(0, 66), Size = UDim2.new(1, 0, 1, -66), BackgroundTransparency = 1, Visible = false }, shop)
end
local function openShop(tab)
	openWindow("Shop")
	setTab(tab or "UPGRADES")
end

-- UPGRADES
local upgradeList = list(pages.UPGRADES, UDim2.fromOffset(14, 0), UDim2.new(1, -28, 1, -104))
local upgradeRows = {}
for order, id in ipairs(Config.UpgradeOrder) do
	local _, title, desc, cashButton, gemButton = makeRow(upgradeList, order, 2)
	desc.Text = Config.Upgrades[id].Desc
	gemButton.BackgroundColor3 = ROBUX
	upgradeRows[id] = { Title = title, Cash = cashButton, Gem = gemButton }
	cashButton.Activated:Connect(function()
		local ok, message = R.BuyRemote:InvokeServer(id, "Cash")
		if not ok and message then
			toast(message)
		end
	end)
	gemButton.Activated:Connect(function()
		local ok, message = R.RobuxUpgradeRemote:InvokeServer("Upgrade", id)
		if not ok and message then
			toast(message, 3)
		end
	end)
end
local rebirthRow, rebirthTitle, rebirthDesc, rebirthButton, safeRebirthButton = makeRow(pages.UPGRADES, 0, 2)
rebirthRow.AnchorPoint = Vector2.new(0.5, 1)
rebirthRow.Position = UDim2.new(0.5, 0, 1, -14)
rebirthRow.Size = UDim2.new(1, -28, 0, 80)
rebirthRow.BackgroundColor3 = Color3.fromRGB(70, 30, 90)
outline(rebirthRow, Color3.fromRGB(220, 140, 255), 2)
rebirthButton.BackgroundColor3 = Color3.fromRGB(220, 140, 255)
rebirthDesc.Text = string.format(
	"+%d%% cash forever and +%d max levels. Resets stats; keeps everything you bought. SAFE keeps it all.",
	math.floor(Config.RebirthBonus * 100),
	Config.RebirthExtraLevels
)
rebirthButton.Activated:Connect(function()
	local ok, message = R.RebirthRemote:InvokeServer()
	if ok then
		toast("REBIRTH! Your payouts are permanently boosted.", 4, Color3.fromRGB(220, 140, 255))
	elseif message then
		toast(message)
	end
end)
safeRebirthButton.BackgroundColor3 = ROBUX
safeRebirthButton.Text = "SAFE R$" .. Config.Products.SafeRebirth.Price
safeRebirthButton.Activated:Connect(function()
	local ok, message = R.RebirthRemote:InvokeServer(true)
	if ok and message ~= "prompted" then
		toast("SAFE REBIRTH! Boosted, and you kept everything.", 4, Color3.fromRGB(220, 140, 255))
	elseif not ok and message then
		toast(message)
	end
end)

-- WEAPONS (your guns: shoot airships any time, fight in raids)
local weaponsList = list(pages.WEAPONS, UDim2.fromOffset(14, 0), UDim2.new(1, -28, 1, -14))
local weaponRows = {}
for order, id in ipairs(Config.WeaponOrder) do
	local weapon = Config.Weapons[id]
	local weaponRow, title, desc, actionButton, slotButton = makeRow(weaponsList, order, 2)
	addPreview(weaponRow, title, desc, Config.WeaponMeshNames(id, ReplicatedStorage:FindFirstChild("Models")), {
		Body = { weapon.Body, Enum.Material.Metal },
		Trim = { weapon.Trim, Enum.Material.Metal },
		Dark = { weapon.Dark, Enum.Material.Metal },
		Glow = { weapon.Glow, Enum.Material.Neon },
		KeepTextures = weapon.Textured,
	}, 275)
	weaponRows[id] = { Title = title, Desc = desc, Action = actionButton, Slot = slotButton, Row = weaponRow }
	actionButton.Activated:Connect(function()
		local owned = state and state.Weapons and state.Weapons[id]
		local ok, message = R.WeaponRemote:InvokeServer(owned and "Upgrade" or "Buy", id)
		if ok then
			toast(owned and (weapon.Name .. " upgraded!") or ("Bought the " .. weapon.Name .. "!"), 2)
		elseif message then
			toast(message)
		end
	end)
	title.TextColor3 = weapon.Glow
	slotButton.Activated:Connect(function()
		local slot = Config.WeaponSlotIndex(id)
		local ok, message = R.WeaponRemote:InvokeServer("Equip", id)
		if ok then
			toast(string.format("%s equipped as your %s (press %s)", weapon.Name, weapon.Slot, Config.WeaponSlotKeys[slot]), 2)
		elseif message then
			toast(message)
		end
	end)
end

-- TURRETS (anti-air turret types: buy with cash, equip one for all your turrets)
local turretList = list(pages.TURRETS, UDim2.fromOffset(14, 0), UDim2.new(1, -28, 1, -14))
local turretRows = {}
for order, id in ipairs(Config.TurretTypeOrder) do
	local info = Config.TurretTypes[id]
	local row, title, desc, actionButton = makeRow(turretList, order, 1)
	local tp = id .. "_T1_"
	addPreview(row, title, desc, info.Mesh and { info.Mesh } or { tp .. "Base", tp .. "BaseTrim", tp .. "BaseGlow", tp .. "Head", tp .. "HeadTrim", tp .. "Gun", tp .. "Glow" }, info.Mesh and { KeepTextures = true } or {
		Base = { info.Armor, Enum.Material.Metal },
		Head = { info.Armor, Enum.Material.Metal },
		BaseTrim = { Config.TierTrim[1], Enum.Material.Metal },
		HeadTrim = { Config.TierTrim[1], Enum.Material.Metal },
		Gun = { Color3.fromRGB(35, 36, 40), Enum.Material.Metal },
		Glow = { info.Glow, Enum.Material.Neon },
		BaseGlow = { info.Glow, Enum.Material.Neon },
	}, 165)
	title.Text = info.Name
	title.TextColor3 = info.Glow
	desc.Text = string.format("%s  +%d%% shoot-down", info.Desc, math.floor(info.Intercept * 100 + 0.5))
	turretRows[id] = { Row = row, Action = actionButton }
	actionButton.Activated:Connect(function()
		local owned = state and state.TurretTypes and state.TurretTypes[id]
		local ok, message = R.TurretTypeRemote:InvokeServer(owned and "Equip" or "Buy", id)
		if message then
			toast(message, 3, ok and info.Glow or nil)
		end
	end)
end

-- ARSENAL (Robux only)
local openPickerLater -- set once the picker exists
local arsenalList = list(pages.ARSENAL, UDim2.fromOffset(14, 0), UDim2.new(1, -28, 1, -14))
local arsenalRows = {}
-- you can fire it if you have a charge, or (Airstrike) your Air Wing is recharged
R.hasSpecial = function(id)
	if not state then
		return false
	end
	if (state.Specials[id] or 0) > 0 then
		return true
	end
	return id == "Airstrike" and (state.Upgrades.AirWing or 0) > 0 and workspace:GetServerTimeNow() >= (state.AirWingReadyAt or 0)
end
R.DEPOT_IDS = { Airstrike = true, Barrage = true, Hannibal = true }
for order, id in ipairs(Config.SpecialOrder) do
	local spec = Config.Specials[id]
	local product = Config.Products[id]
	local _, title, desc, robuxButton, useButton = makeRow(arsenalList, order, 2)
	desc.Text = spec.Desc .. (R.DEPOT_IDS[id] and " Also fire it from your Weapons Depot." or "")
	robuxButton.BackgroundColor3 = ROBUX
	robuxButton.Text = "R$ " .. product.Price
	useButton.BackgroundColor3 = Color3.fromRGB(230, 90, 60)
	useButton.TextColor3 = WHITE
	useButton.Text = "USE"
	arsenalRows[id] = title
	robuxButton.Activated:Connect(function()
		promptRobux(id)
	end)
	useButton.Activated:Connect(function()
		if not R.hasSpecial(id) then
			toast(id == "Airstrike" and (state.Upgrades.AirWing or 0) > 0 and "Air Wing is recharging..." or "You don't have any. Buy some first!", 2)
		elseif id == "Hannibal" then
			local ok, message = R.UseSpecialRemote:InvokeServer(id, nil)
			toast(ok and "HANNIBAL DIRECTIVE launched!" or (message or "Couldn't fire."), 3, Color3.fromRGB(200, 90, 255))
		else
			openPickerLater(id)
		end
	end)
end


-- Close-up inspection of shop items: drag to turn it, scroll (or pinch) to zoom
do
	local overlay = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.35, Visible = false, ZIndex = 50, Active = true }, gui)
	local panel = make("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.72, 0.78), BackgroundColor3 = Color3.fromRGB(18, 20, 28), ZIndex = 51 }, overlay)
	corner(panel, 16)
	outline(panel, GOLD, 3)
	local heading = text({ Position = UDim2.fromOffset(20, 10), Size = UDim2.new(1, -90, 0, 40), Font = Enum.Font.GothamBlack, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = GOLD, ZIndex = 52 }, panel)
	local hint = text({ AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -8), Size = UDim2.new(1, -40, 0, 22), Font = Enum.Font.Gotham, TextColor3 = Color3.fromRGB(180, 185, 200), Text = "Drag to turn  •  Scroll to zoom  •  Esc / X to close", ZIndex = 52 }, panel)
	local _ = hint
	local view = make("ViewportFrame", {
		Position = UDim2.fromOffset(14, 56),
		Size = UDim2.new(1, -28, 1, -92),
		BackgroundColor3 = Color3.fromRGB(30, 33, 44),
		Ambient = Color3.fromRGB(165, 165, 180),
		LightColor = Color3.new(1, 1, 1),
		LightDirection = Vector3.new(-1, -1.3, -0.6),
		ZIndex = 52,
	}, panel)
	corner(view, 12)
	local closeButton = button({ AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -10, 0, 10), Size = UDim2.fromOffset(40, 40), BackgroundColor3 = RED, TextColor3 = WHITE, Text = "X", ZIndex = 53 }, panel)
	local camera = Instance.new("Camera")
	camera.FieldOfView = 35
	camera.Parent = view
	view.CurrentCamera = camera
	local current, centre, radius = nil, Vector3.zero, 5
	local yaw, pitch, zoom = math.rad(40), math.rad(15), 1
	local dragging, lastPos = false, nil
	local spin = nil
	local function place()
		local distance = radius * 2.3 / zoom
		local offset = CFrame.Angles(0, yaw, 0) * CFrame.Angles(-pitch, 0, 0) * Vector3.new(0, 0, distance)
		camera.CFrame = CFrame.lookAt(centre + offset, centre)
	end
	local function close()
		overlay.Visible = false
		if current then
			current:Destroy()
			current = nil
		end
		if spin then
			spin:Disconnect()
			spin = nil
		end
	end
	R.Inspect = function(model, titleText)
		close()
		current = model:Clone()
		current.Parent = view
		local cf, size = current:GetBoundingBox()
		centre, radius = cf.Position, math.max(size.Magnitude / 2, 0.5)
		yaw, pitch, zoom = math.rad(40), math.rad(15), 1
		heading.Text = titleText or "Inspect"
		overlay.Visible = true
		place()
		-- turn slowly on its own until you grab it
		spin = RunService.RenderStepped:Connect(function(dt)
			if not dragging then
				yaw += dt * 0.35
				place()
			end
		end)
	end
	closeButton.Activated:Connect(close)
	view.InputBegan:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
			dragging, lastPos = true, input.Position
		end
	end)
	UserInputService.InputChanged:Connect(function(input)
		if not overlay.Visible then
			return
		end
		if dragging and (input.UserInputType == Enum.UserInputType.MouseMovement or input.UserInputType == Enum.UserInputType.Touch) and lastPos then
			local delta = input.Position - lastPos
			lastPos = input.Position
			yaw -= delta.X * 0.01
			pitch = math.clamp(pitch + delta.Y * 0.01, -1.3, 1.3)
			place()
		elseif input.UserInputType == Enum.UserInputType.MouseWheel then
			zoom = math.clamp(zoom * (input.Position.Z > 0 and 1.15 or 1 / 1.15), 0.5, 4)
			place()
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
			dragging = false
		end
	end)
	UserInputService.InputBegan:Connect(function(input)
		if overlay.Visible and input.KeyCode == Enum.KeyCode.Escape then
			close()
		end
	end)
	-- pinch to zoom on phones
	UserInputService.TouchPinch:Connect(function(_, scale)
		if overlay.Visible then
			zoom = math.clamp(zoom * (scale > 1 and 1.03 or 0.97), 0.5, 4)
			place()
		end
	end)
end

-- ARMOR (cash: buy, upgrade, equip; extra health in raids)
do
	R.ArmorRemote = remote("Armor")
	local armorList = list(pages.ARMOR, UDim2.fromOffset(14, 0), UDim2.new(1, -28, 1, -14))
	local armorRows = {}
	for order, id in ipairs(Config.ArmorOrder) do
		local armor = Config.Armors[id]
		local row, title, desc, actionButton, equipButton = makeRow(armorList, order, 2)
		local looks = {}
		local names = {}
		for _, piece in ipairs({ "Helmet", "Chest", "ArmL", "ArmR", "LegL", "LegR", "BootL", "BootR" }) do
			for _, role in ipairs({ "Main", "Trim", "Visor" }) do
				table.insert(names, "Armor_" .. id .. "_" .. piece .. role)
				looks[piece .. role] = { role == "Main" and armor.Main or (role == "Trim" and armor.Trim or armor.Visor), role == "Visor" and Enum.Material.SmoothPlastic or (armor.Material or Enum.Material.Metal) }
			end
		end
		addPreview(row, title, desc, names, looks, 275)
		local rarity = Config.ArmorRarity[id]
		title.TextColor3 = rarity[2]
		row.BackgroundColor3 = rarity[2]:Lerp(Color3.fromRGB(30, 32, 40), 0.78)
		armorRows[id] = { Title = title, Desc = desc, Action = actionButton, Equip = equipButton }
		actionButton.Activated:Connect(function()
			local owned = state and state.Armors and state.Armors[id]
			local ok, message = R.ArmorRemote:InvokeServer(owned and "Upgrade" or "Buy", id)
			if message then
				toast(message, 2, ok and armor.Visor or nil)
			end
		end)
		equipButton.Activated:Connect(function()
			local ok, message = R.ArmorRemote:InvokeServer("Equip", id)
			if message then
				toast(message, 2, ok and armor.Visor or nil)
			end
		end)
	end
	R.refreshArmor = function()
		for id, row in pairs(armorRows) do
			local armor = Config.Armors[id]
			local level = state.Armors and state.Armors[id]
			local shield = Config.ArmorShield(id, level or 0)
			row.Desc.Text = string.format("%s  •  +%d armour in raids%s", string.upper(Config.ArmorRarity[id][1]), shield, level and "" or ("  •  $" .. Config.Format(Config.ArmorPrice(id, state))))
			if level then
				row.Title.Text = string.format("%s  (Lv %d/%d)", armor.Name, level, Config.ArmorMaxLevel)
				if level >= Config.ArmorMaxLevel then
					row.Action.Text = "MAX"
					row.Action.BackgroundColor3 = GREY
				else
					local cost = Config.ArmorUpgradeCost(id, level, state)
					row.Action.Text = "UP $" .. Config.Format(cost)
					row.Action.BackgroundColor3 = state.Cash >= cost and GREEN or GREY
				end
				local equipped = state.EquippedArmor == id
				row.Equip.Text = equipped and "WEARING" or "WEAR"
				row.Equip.BackgroundColor3 = equipped and GOLD or Color3.fromRGB(80, 160, 230)
				row.Equip.Visible = true
			else
				row.Title.Text = armor.Name
				row.Action.Text = "BUY $" .. Config.Format(Config.ArmorPrice(id, state))
				row.Action.BackgroundColor3 = state.Cash >= Config.ArmorPrice(id, state) and GREEN or GREY
				row.Equip.Visible = false
			end
		end
	end
end

-- DECOR (uranium: pick one, then click on your base to place it; hold G on it to pick it up)
do
	local decorList = list(pages.DECOR, UDim2.fromOffset(14, 40), UDim2.new(1, -28, 1, -54))
	local decorCount = text({ Position = UDim2.fromOffset(24, 4), Size = UDim2.new(1, -48, 0, 30), Font = Enum.Font.GothamBold, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = LIME }, pages.DECOR)
	local folder = ReplicatedStorage:FindFirstChild("Models")
	local decorButtons = {}
	for order, id in ipairs(Config.DecorOrder) do
		local info = Config.Decorations[id]
		local row, title, desc, placeButton = makeRow(decorList, order, 1)
		local names = {}
		local prefix = "Decor_" .. id .. "_"
		for _, item in ipairs(folder and folder:GetDescendants() or {}) do
			if item:IsA("BasePart") and string.sub(item.Name, 1, #prefix) == prefix then
				table.insert(names, item.Name)
			end
		end
		addPreview(row, title, desc, names, {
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
		}, 165)
		title.Text = info.Name
		desc.Text = "☢ " .. Config.Format(info.Uranium) .. "  •  click to place, R to turn"
		decorButtons[id] = placeButton
		placeButton.Text = "PLACE"
		placeButton.Activated:Connect(function()
			if (state.Uranium or 0) < info.Uranium then
				toast("Not enough uranium.", 2)
				return
			end
			shop.Visible = false
			if R.StartDecorPlace then
				R.StartDecorPlace(id)
			end
		end)
	end
	R.refreshDecor = function()
		decorCount.Text = string.format("Decorations: %d / %d   •   Hold G on one to pick it up (full refund)", #(state.Decor or {}), Config.MaxDecorations)
		for id, b in pairs(decorButtons) do
			b.BackgroundColor3 = (state.Uranium or 0) >= Config.Decorations[id].Uranium and GREEN or GREY
		end
	end
end

-- GEMS (Robux packs, spins)
local gemsList = list(pages.PACKS, UDim2.fromOffset(14, 0), UDim2.new(1, -28, 1, -14))
local packKeys = table.clone(Config.CashPackOrder)
table.insert(packKeys, 1, "ExtraSilo")
table.insert(packKeys, "Spins3")
table.insert(packKeys, "Spins10")
for order, key in ipairs(packKeys) do
	local product = Config.Products[key]
	local _, title, desc, robuxButton = makeRow(gemsList, order, 1)
	title.Text = product.Cash and (product.Name .. " cash") or product.Name
	title.TextColor3 = product.Cash and GREEN or title.TextColor3
	desc.Text = product.Cash and ("Instantly adds " .. product.Name .. " to your cash.") or product.CashPayouts and ("Cash worth " .. product.CashPayouts .. " of your nukes. Grows as you level.") or (product.Spins and "Extra spins for the wheel." or product.Desc)
	robuxButton.BackgroundColor3 = ROBUX
	robuxButton.Text = "R$ " .. product.Price
	robuxButton.Activated:Connect(function()
		promptRobux(key)
	end)
end

-- SKINS
local skinsList = list(pages.SKINS, UDim2.fromOffset(14, 0), UDim2.new(1, -28, 1, -14))
local skinRows = {}
local function addSkinRows(kind, order, skins, startOrder)
	for i, id in ipairs(order) do
		local skin = skins[id]
		local row, title, desc, actionButton = makeRow(skinsList, startOrder + i, 1)
		if kind == "Rocket" and skin.Shape then
			local rp = "RocketSkin_" .. skin.Shape .. "_"
			addPreview(row, title, desc, { rp .. "Body", rp .. "Accent", rp .. "Dark", rp .. "Glow" }, {
				Body = { skin.Body, Enum.Material.Metal },
				Accent = { skin.Trail, Enum.Material.Metal },
				Dark = { Color3.fromRGB(30, 30, 34), Enum.Material.Metal },
				Glow = { skin.Trail, Enum.Material.Neon },
			}, 210)
		elseif kind == "Jet" and id ~= "Classic" then
			local jp = "Jet_" .. id .. "_"
			addPreview(row, title, desc, { jp .. "Body", jp .. "Trim", jp .. "Dark", jp .. "Glow" }, {
				Body = { skin.Body, Enum.Material.Metal },
				Trim = { skin.Trail, Enum.Material.Metal },
				Dark = { Color3.fromRGB(25, 26, 30), Enum.Material.Glass },
				Glow = { skin.Glow, Enum.Material.Neon },
			}, 210)
		end
		local swatch = make("Frame", {
			AnchorPoint = Vector2.new(1, 0.5),
			Position = UDim2.new(1, -160, 0.5, 0),
			Size = UDim2.fromOffset(40, 40),
			BackgroundColor3 = skin.Body or skin.Ground,
		}, row)
		corner(swatch, 20)
		outline(swatch, skin.Trail or (skin.Buildings and skin.Buildings[1]) or WHITE, 4)
		title.Text = skin.Name .. (kind == "Rocket" and " Rocket" or (kind == "Jet" and " Jet" or " Country"))
		title.TextColor3 = Config.Rarities[skin.Rarity]
		skinRows[kind .. id] = { Kind = kind, Id = id, Skin = skin, Desc = desc, Button = actionButton }
		actionButton.Activated:Connect(function()
			local owned = kind == "Rocket" and state.RocketSkins[id] or (kind == "Country" and state.CountrySkins[id]) or (kind == "Jet" and state.JetSkins and state.JetSkins[id])
			local ok, message
			if owned then
				ok, message = R.EquipSkinRemote:InvokeServer(kind, id)
			else
				ok, message = R.BuySkinRemote:InvokeServer(kind, id)
			end
			if ok then
				toast(owned and (skin.Name .. " equipped!") or ("Unlocked " .. skin.Name .. "!"), 2)
			elseif message then
				toast(message)
			end
		end)
	end
end
addSkinRows("Rocket", Config.RocketSkinOrder, Config.RocketSkins, 0)
addSkinRows("Country", Config.CountrySkinOrder, Config.CountrySkins, 100)
addSkinRows("Jet", Config.JetSkinOrder, Config.JetSkins, 200)

-- FLOORS: the ground of your island. Uranium or Robux.
local floorRows = {}
for i, id in ipairs(Config.FloorOrder) do
	local floor = Config.Floors[id]
	local row, title, desc, uraniumButton, robuxButton = makeRow(skinsList, 300 + i, 2)
	title.Text = floor.Name .. " Floor"
	title.TextColor3 = Config.Rarities[floor.Rarity] or WHITE
	if floor.Ground then
		local swatch = make("Frame", { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -270, 0.5, 0), Size = UDim2.fromOffset(40, 40), BackgroundColor3 = floor.Ground }, row)
		corner(swatch, 8)
	end
	robuxButton.BackgroundColor3 = ROBUX
	floorRows[id] = { Desc = desc, Uranium = uraniumButton, Robux = robuxButton }
	uraniumButton.Activated:Connect(function()
		local owned = state.Floors and state.Floors[id]
		local ok, message
		if owned then
			ok, message = R.EquipSkinRemote:InvokeServer("Floor", id)
		else
			ok, message = R.BuySkinRemote:InvokeServer("Floor", id)
		end
		if ok then
			toast(owned and (floor.Name .. " floor equipped!") or ("Unlocked the " .. floor.Name .. " floor!"), 2)
		elseif message then
			toast(message)
		end
	end)
	robuxButton.Activated:Connect(function()
		if state.Floors and state.Floors[id] then
			return
		end
		local ok, message = R.BuySkinRemote:InvokeServer("FloorRobux", id)
		if not ok and message then
			toast(message)
		end
	end)
end

-- CLAN
local clanStatus = text({ Position = UDim2.fromOffset(24, 6), Size = UDim2.new(1, -48, 0, 30), Font = Enum.Font.GothamBlack, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = GOLD }, pages.CLAN)
local clanInfo = text({ Position = UDim2.fromOffset(24, 40), Size = UDim2.new(1, -48, 0, 22), Font = Enum.Font.Gotham, TextXAlignment = Enum.TextXAlignment.Left, TextWrapped = true, TextColor3 = Color3.fromRGB(190, 192, 205) }, pages.CLAN)
local clanNameBox = make("TextBox", {
	Position = UDim2.fromOffset(24, 72),
	Size = UDim2.new(1, -240, 0, 50),
	BackgroundColor3 = ROW,
	Font = Enum.Font.GothamBold,
	TextScaled = true,
	TextColor3 = WHITE,
	PlaceholderText = "Clan name (3-16 letters)",
	Text = "",
	ClearTextOnFocus = false,
}, pages.CLAN)
corner(clanNameBox, 10)
pad(clanNameBox, 10)
local clanCreate = button({ AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -24, 0, 72), Size = UDim2.fromOffset(190, 50), BackgroundColor3 = GREEN, Text = "CREATE $" .. Config.Format(Config.ClanCost) }, pages.CLAN)
local clanLeave = button({ AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -24, 0, 72), Size = UDim2.fromOffset(190, 50), BackgroundColor3 = RED, TextColor3 = WHITE, Text = "LEAVE CLAN", Visible = false }, pages.CLAN)
local clanList = list(pages.CLAN, UDim2.fromOffset(14, 134), UDim2.new(1, -28, 1, -148))
clanCreate.Activated:Connect(function()
	local ok, message = R.ClanCreateRemote:InvokeServer(clanNameBox.Text)
	if ok then
		toast("Clan created! Invite players from this tab.", 3)
		clanNameBox.Text = ""
	elseif message then
		toast(message)
	end
end)
clanLeave.Activated:Connect(function()
	local ok, message = R.ClanLeaveRemote:InvokeServer()
	if ok then
		toast("You left your clan.", 2)
	elseif message then
		toast(message)
	end
end)
local clanListKey = ""
local function rebuildClanList()
	local parts = { state.Clan }
	for _, invite in ipairs(state.Invites or {}) do
		table.insert(parts, invite.Clan .. "/" .. invite.From)
	end
	for _, target in ipairs(state.Targets or {}) do
		table.insert(parts, target.UserId .. "/" .. tostring(target.Ally))
	end
	local key = table.concat(parts, "|")
	if key == clanListKey then
		return
	end
	clanListKey = key
	clearList(clanList)
	if state.Clan == "" then
		for i, invite in ipairs(state.Invites or {}) do
			local _, title, desc, accept = makeRow(clanList, i, 1)
			title.Text = "Invite to [" .. invite.Clan .. "]"
			desc.Text = "From " .. invite.From
			accept.Text = "ACCEPT"
			accept.Activated:Connect(function()
				local ok, message = R.ClanAcceptRemote:InvokeServer(invite.Clan)
				if ok then
					toast("Welcome to [" .. invite.Clan .. "]!", 3)
				elseif message then
					toast(message)
				end
			end)
		end
	else
		for i, target in ipairs(state.Targets or {}) do
			if not target.Ally then
				local _, title, desc, invite = makeRow(clanList, i, 1)
				title.Text = target.Name
				desc.Text = "Not in your clan"
				invite.Text = "INVITE"
				invite.BackgroundColor3 = BLUE
				invite.Activated:Connect(function()
					local ok, message = R.ClanInviteRemote:InvokeServer(target.UserId)
					if ok then
						toast("Invite sent!", 2)
					elseif message then
						toast(message)
					end
				end)
			end
		end
	end
end

-- CODES
local codeBox = make("TextBox", {
	Position = UDim2.fromOffset(24, 20),
	Size = UDim2.new(1, -200, 0, 56),
	BackgroundColor3 = ROW,
	Font = Enum.Font.GothamBold,
	TextScaled = true,
	TextColor3 = WHITE,
	PlaceholderText = "Enter code...",
	Text = "",
	ClearTextOnFocus = false,
}, pages.CODES)
corner(codeBox, 10)
pad(codeBox, 10)
local redeemButton = button({ AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -24, 0, 20), Size = UDim2.fromOffset(150, 56), BackgroundColor3 = GREEN, Text = "REDEEM" }, pages.CODES)
redeemButton.Activated:Connect(function()
	local ok, message = R.RedeemRemote:InvokeServer(codeBox.Text)
	if ok then
		toast("Code redeemed!", 2.5)
		codeBox.Text = ""
	elseif message then
		toast(message)
	end
end)
setTab("UPGRADES")

---------------------------------------------------------------------------
-- Spin wheel
---------------------------------------------------------------------------
local spinWindow = makeWindow("Spin", 520, 470, PURPLE)
text({ Position = UDim2.fromOffset(20, 14), Size = UDim2.new(1, -90, 0, 38), Font = Enum.Font.GothamBlack, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = PURPLE, Text = "SPIN THE WHEEL" }, spinWindow)
local reel = make("Frame", { Position = UDim2.fromOffset(30, 70), Size = UDim2.new(1, -60, 0, 150), BackgroundColor3 = ROW }, spinWindow)
corner(reel, 14)
local reelStroke = outline(reel, GREY, 4)
local reelName = text({ Position = UDim2.fromOffset(16, 24), Size = UDim2.new(1, -32, 0, 60), Font = Enum.Font.GothamBlack, Text = "?" }, reel)
local reelRarity = text({ Position = UDim2.fromOffset(16, 92), Size = UDim2.new(1, -32, 0, 34), Text = "Rocket skins, country skins, cash, uranium and specials" }, reel)
local spinGo = button({ Position = UDim2.fromOffset(30, 240), Size = UDim2.new(1, -60, 0, 70), BackgroundColor3 = PURPLE, TextColor3 = WHITE, Text = "SPIN" }, spinWindow)
local buySpins3 = button({ Position = UDim2.fromOffset(30, 326), Size = UDim2.new(0.5, -38, 0, 54), BackgroundColor3 = ROBUX, Text = "3 SPINS  R$" .. Config.Products.Spins3.Price }, spinWindow)
local buySpins10 = button({ AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -30, 0, 326), Size = UDim2.new(0.5, -38, 0, 54), BackgroundColor3 = ROBUX, Text = "10 SPINS  R$" .. Config.Products.Spins10.Price }, spinWindow)
text({ Position = UDim2.fromOffset(30, 396), Size = UDim2.new(1, -60, 0, 40), Font = Enum.Font.Gotham, TextWrapped = true, TextColor3 = Color3.fromRGB(190, 192, 205), Text = "1 free spin every 12 hours. Duplicate skins turn into cash." }, spinWindow)
buySpins3.Activated:Connect(function()
	promptRobux("Spins3")
end)
buySpins10.Activated:Connect(function()
	promptRobux("Spins10")
end)

local spinning = false
local prizeNames = {}
for _, prize in ipairs(Config.WheelPrizes) do
	local name
	if prize.Kind == "RocketSkin" then
		name = Config.RocketSkins[prize.Id].Name .. " Rocket"
	elseif prize.Kind == "CountrySkin" then
		name = Config.CountrySkins[prize.Id].Name .. " Country"
	elseif prize.Kind == "JetSkin" then
		name = Config.JetSkins[prize.Id].Name .. " Jet"
	elseif prize.Kind == "Special" then
		name = Config.Specials[prize.Id].Name
	elseif prize.Kind == "Uranium" then
		name = "Uranium"
	else
		name = "Cash"
	end
	table.insert(prizeNames, name)
end

spinGo.Activated:Connect(function()
	if spinning then
		return
	end
	spinning = true
	local result, message = R.SpinRemote:InvokeServer()
	if not result then
		spinning = false
		toast(message or "Couldn't spin.")
		return
	end
	-- fake reel: cycle through prizes, slowing down, then land on the real one
	local delayTime = 0.04
	for _ = 1, 22 do
		reelName.Text = prizeNames[math.random(1, #prizeNames)]
		reelRarity.Text = "Opening..."
		reelStroke.Color = GREY
		task.wait(delayTime)
		delayTime *= 1.12
	end
	local color = Config.Rarities[result.Rarity] or WHITE
	reelName.Text = result.Name
	reelName.TextColor3 = color
	reelStroke.Color = color
	reelRarity.Text = string.upper(result.Rarity) .. (result.Duplicate and ("  (duplicate: +$" .. Config.Format(result.DuplicateCash) .. ")") or "")
	reelRarity.TextColor3 = color
	toast("You won: " .. result.Name .. "!", 3, color)
	task.delay(0.5, function()
		reelName.TextColor3 = WHITE
		spinning = false
	end)
end)

---------------------------------------------------------------------------
-- Target picker (nuke target, special weapons, boat raids)
---------------------------------------------------------------------------
local picker = makeWindow("Picker", 500, 460, Color3.fromRGB(230, 120, 40))
local pickerTitle = text({ Position = UDim2.fromOffset(18, 14), Size = UDim2.new(1, -90, 0, 36), Font = Enum.Font.GothamBlack, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = Color3.fromRGB(255, 170, 90) }, picker)
local pickerList = list(picker, UDim2.fromOffset(14, 66), UDim2.new(1, -28, 1, -80))

local function openPicker(mode)
	clearList(pickerList)
	local titles = { Target = "Choose your nuke target", Raid = "Raid a base by boat" }
	pickerTitle.Text = titles[mode] or ("Target for " .. Config.Specials[mode].Name)

	if mode ~= "Raid" then
		local own = button({
			LayoutOrder = 0,
			Size = UDim2.new(1, -10, 0, 60),
			BackgroundColor3 = GREEN,
			Text = "Practice Island",
		}, pickerList)
		own.Activated:Connect(function()
			windows.Picker.Visible = false
			if mode == "Target" then
				R.SetTargetRemote:InvokeServer(0)
				toast("Target: Practice Island.", 2)
			else
				local ok, message = R.UseSpecialRemote:InvokeServer(mode, nil)
				toast(ok and (Config.Specials[mode].Name .. " launched!") or (message or "Couldn't fire."), 2)
			end
		end)
	end

	for i, target in ipairs(state.Targets or {}) do
		local blocked = target.Ally or target.Shielded or (mode == "Raid" and target.BeingRaided)
		local label
		if target.Ally then
			label = target.Name .. "  (CLANMATE)"
		elseif target.Shielded then
			label = target.Name .. "  (SHIELDED)"
		elseif mode == "Raid" and target.BeingRaided then
			label = target.Name .. "  (UNDER ATTACK)"
		else
			label = string.format("%s  -  %s (Tier %d)  -  AA %d%%", target.Name, target.Country, target.Tier, math.floor(target.Intercept * 100))
		end
		local b = button({
			LayoutOrder = i,
			Size = UDim2.new(1, -10, 0, 60),
			BackgroundColor3 = blocked and GREY or Color3.fromRGB(230, 90, 60),
			TextColor3 = WHITE,
			Text = label,
		}, pickerList)
		b.Activated:Connect(function()
			windows.Picker.Visible = false
			local ok, message
			if mode == "Target" then
				ok, message = R.SetTargetRemote:InvokeServer(target.UserId)
				if ok then
					toast("Target locked: " .. target.Name, 2, Color3.fromRGB(255, 150, 90))
				end
			elseif mode == "Raid" then
				ok, message = R.GroundRaidRemote:InvokeServer(target.UserId)
			else
				ok, message = R.UseSpecialRemote:InvokeServer(mode, target.UserId)
				if ok then
					toast(Config.Specials[mode].Name .. " launched!", 2, Color3.fromRGB(255, 150, 90))
				end
			end
			if not ok and message then
				toast(message)
			end
		end)
	end
	if #(state.Targets or {}) == 0 then
		text({ LayoutOrder = 99, Size = UDim2.new(1, -10, 0, 40), Font = Enum.Font.Gotham, TextWrapped = true, TextColor3 = Color3.fromRGB(190, 192, 205), Text = "No other players on this server yet. Practice on your own country!" }, pickerList)
	end
	openWindow("Picker")
end

openPickerLater = function(mode)
	openPicker(mode)
end

---------------------------------------------------------------------------
-- Incoming nuke alert (shoot it down!) and revenge popup
---------------------------------------------------------------------------
local incoming = make("Frame", {
	AnchorPoint = Vector2.new(0.5, 1),
	Position = UDim2.new(0.5, 0, 1, -190),
	Size = UDim2.fromOffset(420, 70),
	BackgroundColor3 = Color3.fromRGB(120, 20, 20),
	Visible = false,
	ZIndex = 15,
}, gui)
corner(incoming, 12)
outline(incoming, Color3.fromRGB(255, 80, 60), 3)
scaled(incoming)
local incomingLabel = text({ Position = UDim2.fromOffset(12, 6), Size = UDim2.new(0.55, -12, 1, -12), TextWrapped = true, ZIndex = 16 }, incoming)
local shootButton = button({ AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -10, 0.5, 0), Size = UDim2.new(0.45, -10, 1, -16), BackgroundColor3 = Color3.fromRGB(255, 200, 60), Text = "SHOOT IT DOWN!", ZIndex = 16 }, incoming)
local incomingQueue = {}
local function showIncoming()
	local t = os.clock()
	for i = #incomingQueue, 1, -1 do
		if incomingQueue[i].Until < t then
			table.remove(incomingQueue, i)
		end
	end
	local current = incomingQueue[#incomingQueue]
	incoming.Visible = current ~= nil and player:GetAttribute("Combat") == nil
	if current then
		incomingLabel.Text = string.format("INCOMING from %s  %.1fs", current.From, current.Until - t)
	end
	return current
end
shootButton.Activated:Connect(function()
	local current = showIncoming()
	if not current then
		return
	end
	table.remove(incomingQueue, #incomingQueue)
	local ok, message = R.ShootDownRemote:InvokeServer(current.Id)
	if not ok and message then
		toast(message, 1.5)
	end
	showIncoming()
end)
R.IncomingRemote.OnClientEvent:Connect(function(id, from, window)
	table.insert(incomingQueue, { Id = id, From = from, Until = os.clock() + window })
end)

local revenge = make("Frame", {
	AnchorPoint = Vector2.new(0.5, 1),
	Position = UDim2.new(0.5, 0, 1, -270),
	Size = UDim2.fromOffset(460, 66),
	BackgroundColor3 = PANEL,
	Visible = false,
	ZIndex = 14,
}, gui)
corner(revenge, 12)
outline(revenge, RED, 3)
scaled(revenge)
local revengeLabel = text({ Position = UDim2.fromOffset(12, 6), Size = UDim2.new(0.55, -12, 1, -12), TextWrapped = true, ZIndex = 15 }, revenge)
local revengeButton = button({ AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -10, 0.5, 0), Size = UDim2.new(0.45, -10, 1, -16), BackgroundColor3 = RED, TextColor3 = WHITE, Text = "REVENGE  R$" .. Config.Products.Revenge.Price, ZIndex = 15 }, revenge)
revengeButton.Activated:Connect(function()
	revenge.Visible = false
	promptRobux("Revenge")
end)
local revengeToken = 0
R.NukedByRemote.OnClientEvent:Connect(function(name)
	revengeToken += 1
	local mine = revengeToken
	revengeLabel.Text = name .. " NUKED YOU!"
	revenge.Visible = player:GetAttribute("Combat") == nil
	task.delay(8, function()
		if revengeToken == mine then
			revenge.Visible = false
		end
	end)
end)

---------------------------------------------------------------------------
-- Rocket camera (follow your nuke, with a Skip button)
---------------------------------------------------------------------------
local skipButton = button({
	AnchorPoint = Vector2.new(1, 1),
	Position = UDim2.new(1, -20, 1, -20),
	Size = UDim2.fromOffset(140, 50),
	BackgroundColor3 = WHITE,
	Text = "SKIP >>",
	Visible = false,
	ZIndex = 30,
}, gui)
local camToken = 0
local function endRocketCam()
	camToken += 1
	skipButton.Visible = false
	local camera = workspace.CurrentCamera
	if camera.CameraType == Enum.CameraType.Scriptable then
		camera.CameraType = Enum.CameraType.Custom
	end
end
skipButton.Activated:Connect(endRocketCam)
-- Following your nuke is opt-in: a WATCH button shows while it flies.
local function followRocket(missile, duration)
	camToken += 1
	local mine = camToken
	local camera = workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Scriptable
	skipButton.Visible = true
	local lastCFrame = camera.CFrame
	local started = os.clock()
	local connection
	connection = RunService.RenderStepped:Connect(function()
		if camToken ~= mine then
			connection:Disconnect()
			return
		end
		local elapsed = os.clock() - started
		if missile.Parent then
			local behind = missile.Position - missile.CFrame.LookVector * 35 + Vector3.new(0, 10, 0)
			lastCFrame = CFrame.lookAt(behind, missile.Position)
			camera.CFrame = camera.CFrame:Lerp(lastCFrame, 0.25)
		elseif elapsed > 0.5 then
			-- missile landed: hang back for a moment to watch the blast
			camera.CFrame = lastCFrame * CFrame.new(0, 0, 4 * math.clamp(elapsed - duration, 0, 3))
		end
		if elapsed > duration + 2.5 then
			connection:Disconnect()
			if camToken == mine then
				endRocketCam()
			end
		end
	end)
end

do -- WATCH button (block keeps these locals out of the 200-local limit)
local watchButton = button({
	AnchorPoint = Vector2.new(1, 1),
	Position = UDim2.new(1, -20, 1, -80),
	Size = UDim2.fromOffset(180, 50),
	BackgroundColor3 = Color3.fromRGB(230, 120, 40),
	TextColor3 = WHITE,
	Text = "🎥 WATCH NUKE",
	Visible = false,
	ZIndex = 30,
}, gui)
local watchToken = 0
local watched = nil -- { Missile, Duration, Start }
R.RocketCamRemote.OnClientEvent:Connect(function(missile, duration)
	if player:GetAttribute("Combat") or typeof(missile) ~= "Instance" then
		return
	end
	watchToken += 1
	local mine = watchToken
	watched = { Missile = missile, Duration = duration, Start = os.clock() }
	watchButton.Visible = true
	task.delay(duration, function()
		if watchToken == mine then
			watchButton.Visible = false
		end
	end)
end)
watchButton.Activated:Connect(function()
	watchButton.Visible = false
	if watched and watched.Missile.Parent then
		followRocket(watched.Missile, math.max(0.5, watched.Duration - (os.clock() - watched.Start)))
	end
end)
end

---------------------------------------------------------------------------
-- Nuke Skill Tree
---------------------------------------------------------------------------
local skillWindow = makeWindow("Skills", 720, 560, LIME)
text({ Position = UDim2.fromOffset(20, 14), Size = UDim2.new(1, -90, 0, 36), Font = Enum.Font.GothamBlack, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = LIME, Text = "NUKE SKILL TREE" }, skillWindow)
local skillUranium = text({ Position = UDim2.fromOffset(300, 18), Size = UDim2.fromOffset(330, 30), TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = LIME }, skillWindow)
local tree = make("Frame", { Position = UDim2.fromOffset(20, 64), Size = UDim2.new(1, -40, 1, -80), BackgroundTransparency = 1 }, skillWindow)
local NODE_W, NODE_H = 210, 104
local function nodeCenter(grid)
	return Vector2.new(15 + (grid.X - 1) * 230 + NODE_W / 2, (grid.Y - 1) * 118 + NODE_H / 2)
end
-- connector lines first, so nodes draw on top
for _, id in ipairs(Config.SkillOrder) do
	local skill = Config.Skills[id]
	for _, need in ipairs(skill.Requires) do
		local a = nodeCenter(Config.Skills[need[1]].Grid)
		local b = nodeCenter(skill.Grid)
		local mid = (a + b) / 2
		local length = (b - a).Magnitude
		make("Frame", {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromOffset(mid.X, mid.Y),
			Size = UDim2.fromOffset(length, 4),
			Rotation = math.deg(math.atan2(b.Y - a.Y, b.X - a.X)),
			BackgroundColor3 = Color3.fromRGB(90, 110, 70),
			BorderSizePixel = 0,
		}, tree)
	end
end
local skillNodes = {}
for _, id in ipairs(Config.SkillOrder) do
	local skill = Config.Skills[id]
	local center = nodeCenter(skill.Grid)
	local node = make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromOffset(center.X, center.Y),
		Size = UDim2.fromOffset(NODE_W, NODE_H),
		BackgroundColor3 = ROW,
	}, tree)
	corner(node, 12)
	local stroke = outline(node, LIME, 2)
	local title = text({ Position = UDim2.fromOffset(8, 4), Size = UDim2.new(1, -16, 0, 22), Font = Enum.Font.GothamBlack }, node)
	local desc = text({ Position = UDim2.fromOffset(8, 28), Size = UDim2.new(1, -16, 0, 28), Font = Enum.Font.Gotham, TextWrapped = true, TextColor3 = Color3.fromRGB(190, 192, 205) }, node)
	local uraniumBuy = button({ Position = UDim2.fromOffset(8, 60), Size = UDim2.new(0.55, -10, 0, 36), BackgroundColor3 = LIME }, node)
	local gemBuy = button({ AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -8, 0, 60), Size = UDim2.new(0.45, -6, 0, 36), BackgroundColor3 = ROBUX }, node)
	skillNodes[id] = { Title = title, Desc = desc, Uranium = uraniumBuy, Gem = gemBuy, Stroke = stroke, Frame = node }
	uraniumBuy.Activated:Connect(function()
		local ok, message = R.BuySkillRemote:InvokeServer(id, "Cash")
		if not ok and message then
			toast(message)
		end
	end)
	gemBuy.Activated:Connect(function()
		local ok, message = R.RobuxUpgradeRemote:InvokeServer("Skill", id)
		if not ok and message then
			toast(message, 3)
		end
	end)
end

local function refreshSkills()
	if not state or not state.Skills then
		return
	end
	skillUranium.Text = "$" .. Config.Format(state.Cash)
	for id, node in pairs(skillNodes) do
		local skill = Config.Skills[id]
		local level = state.Skills[id] or 0
		local unlocked = Config.SkillUnlocked({ Skills = state.Skills }, id)
		node.Title.Text = string.format("%s  %d/%d", skill.Name, level, skill.Max)
		if level >= skill.Max then
			node.Desc.Text = skill.Desc
			node.Uranium.Text = "MAX"
			node.Gem.Text = "MAX"
			node.Uranium.BackgroundColor3 = GREY
			node.Gem.BackgroundColor3 = GREY
			node.Stroke.Color = GOLD
		elseif false then
			node.Desc.Text = "🔒 Reach Rank " .. ((level + 1) * 5) .. " for another station"
			node.Uranium.Text = "RANK " .. ((level + 1) * 5)
			node.Gem.Text = "-"
			node.Uranium.BackgroundColor3 = GREY
			node.Gem.BackgroundColor3 = GREY
			node.Stroke.Color = GREY
		elseif not unlocked then
			local needs = {}
			for _, need in ipairs(skill.Requires) do
				table.insert(needs, Config.Skills[need[1]].Name .. " " .. need[2])
			end
			node.Desc.Text = "🔒 Needs " .. table.concat(needs, ", ")
			node.Uranium.Text = "LOCKED"
			node.Gem.Text = "-"
			node.Uranium.BackgroundColor3 = GREY
			node.Gem.BackgroundColor3 = GREY
			node.Stroke.Color = GREY
		else
			local cost = Config.SkillCost(id, level, state)
			node.Desc.Text = skill.Desc
			node.Uranium.Text = "$" .. Config.Format(cost)
			node.Gem.Text = "R$ " .. Config.RobuxUpgradePrice("Skill", id, level)
			node.Uranium.BackgroundColor3 = state.Cash >= cost and LIME or GREY
			node.Gem.BackgroundColor3 = ROBUX
			node.Stroke.Color = LIME
			if skill.RobuxOnly then
				node.Uranium.Text = "ROBUX ONLY"
				node.Uranium.BackgroundColor3 = GREY
				node.Stroke.Color = ROBUX
			end
		end
	end
end

---------------------------------------------------------------------------
-- Airship event banner
---------------------------------------------------------------------------
local eventBanner = make("Frame", {
	AnchorPoint = Vector2.new(0.5, 0),
	Position = UDim2.new(0.5, 0, 0, 258),
	Size = UDim2.fromOffset(460, 44),
	BackgroundColor3 = Color3.fromRGB(90, 15, 15),
	Visible = false,
}, gui)
corner(eventBanner, 10)
outline(eventBanner, Color3.fromRGB(255, 80, 60), 2)
scaled(eventBanner)
local eventFill = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(200, 40, 40), BorderSizePixel = 0 }, eventBanner)
corner(eventFill, 10)
local eventText = text({ Position = UDim2.fromOffset(10, 6), Size = UDim2.new(1, -20, 1, -12), Text = "ENEMY AIRSHIPS!" }, eventBanner)
local function refreshEvent()
	local active = ReplicatedStorage:GetAttribute("EventActive") == true
	eventBanner.Visible = active and player:GetAttribute("Combat") == nil
	if active then
		local hp = ReplicatedStorage:GetAttribute("EventHP") or 0
		local maxHp = ReplicatedStorage:GetAttribute("EventMaxHP") or 1
		eventFill.Size = UDim2.fromScale(math.clamp(hp / maxHp, 0, 1), 1)
		eventText.Text = string.format("%d ENEMY AIRSHIP%s! Nuke them (LAUNCH) or shoot them (Q)", ReplicatedStorage:GetAttribute("EventShips") or 0, (ReplicatedStorage:GetAttribute("EventShips") or 0) == 1 and "" or "S")
	end
end
for _, name in ipairs({ "EventActive", "EventHP", "EventMaxHP", "EventShips" }) do
	ReplicatedStorage:GetAttributeChangedSignal(name):Connect(refreshEvent)
end
refreshEvent()

R.OpenPickerRemote.OnClientEvent:Connect(function(mode)
	if not state then
		return
	end
	if mode == "Skills" then
		openWindow("Skills")
		refreshSkills()
	elseif mode == "Launch" then
		if R.OpenLaunchMenu then
			R.OpenLaunchMenu()
		end
	else
		openPicker(mode)
	end
end)

---------------------------------------------------------------------------
-- CHOOSE TARGET menu: pick who (or what) to nuke
---------------------------------------------------------------------------
local launchMenu = makeWindow("Launch", 560, 520, RED)
text({ Position = UDim2.fromOffset(18, 14), Size = UDim2.new(1, -90, 0, 36), Font = Enum.Font.GothamBlack, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = Color3.fromRGB(255, 110, 90), Text = "CHOOSE TARGET" }, launchMenu)
local launchList = list(launchMenu, UDim2.fromOffset(14, 66), UDim2.new(1, -28, 1, -80))

local function doLaunch(kind, id)
	windows.Launch.Visible = false
	local ok, message = R.LaunchAtRemote:InvokeServer(kind, id)
	if not ok and message then
		toast(message)
	end
end

local openAimScreen -- set in the block below
do
-- AIM SCREEN (like Nuke a Planet): after picking a target you look down on their
-- island, switch targets with < >, and click exactly where the nuke lands.
-- The yellow ring is your blast radius; labels show their buildings' HP.
local aimGui = make("ScreenGui", { Name = "AimScreen", ResetOnSpawn = false, Enabled = false, DisplayOrder = 20 }, player:WaitForChild("PlayerGui"))
local header = make("Frame", { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 16), Size = UDim2.fromOffset(520, 74), BackgroundColor3 = PANEL, BackgroundTransparency = 0.15 }, aimGui)
corner(header, 14)
outline(header, Color3.fromRGB(255, 120, 60), 2)
local nameLabel = text({ Position = UDim2.fromOffset(70, 6), Size = UDim2.new(1, -140, 0, 36), Font = Enum.Font.GothamBlack, TextColor3 = Color3.fromRGB(255, 140, 70) }, header)
local subLabel = text({ Position = UDim2.fromOffset(70, 44), Size = UDim2.new(1, -140, 0, 22), Font = Enum.Font.GothamBold, TextColor3 = Color3.fromRGB(200, 200, 210) }, header)
local prevButton = button({ Position = UDim2.fromOffset(10, 12), Size = UDim2.fromOffset(50, 50), BackgroundColor3 = ROW, TextColor3 = WHITE, Text = "◀" }, header)
local nextButton = button({ AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -10, 0, 12), Size = UDim2.fromOffset(50, 50), BackgroundColor3 = ROW, TextColor3 = WHITE, Text = "▶" }, header)
local infoLabel = text({ AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -76), Size = UDim2.fromOffset(640, 26), Font = Enum.Font.GothamBold, TextColor3 = WHITE, TextStrokeTransparency = 0.3 }, aimGui)
local cancelButton = button({ AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -20), Size = UDim2.fromOffset(180, 48), BackgroundColor3 = GREY, TextColor3 = WHITE, Text = "CANCEL" }, aimGui)

local function ringPart(name, color, transparency)
	return make("Part", {
		Name = name,
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		CastShadow = false,
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(0.3, 1, 1),
		Color = color,
		Material = Enum.Material.Neon,
		Transparency = 1,
	}, workspace)
end
local ring = ringPart("AimRing", Color3.fromRGB(255, 215, 60))
local dot = ringPart("AimDot", Color3.fromRGB(255, 120, 40))
local labelFolder = make("Folder", { Name = "AimLabels" }, workspace)

local targets = {} -- { Kind, Id, Blocked, Note }
local index = 1
local info = nil -- TargetInfo from the server
local aimAt = nil
local connection = nil

local function closeAim()
	aimGui.Enabled = false
	ring.Transparency = 1
	dot.Transparency = 1
	labelFolder:ClearAllChildren()
	if connection then
		connection:Disconnect()
		connection = nil
	end
	info = nil
	workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
end

local function showTarget()
	local t = targets[index]
	if not t then
		closeAim()
		return
	end
	info = R.TargetInfoRemote:InvokeServer(t.Kind == "Practice" and 0 or t.Id)
	if not info then
		toast("That target isn't here any more.")
		closeAim()
		return
	end
	nameLabel.Text = string.upper(info.Name)
	subLabel.Text = t.Note or ""
	subLabel.TextColor3 = t.Blocked and RED or Color3.fromRGB(200, 200, 210)
	local camera = workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Scriptable
	camera.CFrame = CFrame.lookAt(info.Origin + Vector3.new(0, info.Size * 1.1, info.Size * 0.3), info.Origin)
	local diameter = info.BlastRadius * 2
	ring.Size = Vector3.new(0.3, diameter, diameter)
	ring.Transparency = 0.55
	dot.Size = Vector3.new(0.4, 3, 3)
	dot.Transparency = 0.1
	labelFolder:ClearAllChildren()
	for _, b in ipairs(info.Buildings) do
		local anchor = make("Part", { Anchored = true, CanCollide = false, CanQuery = false, Transparency = 1, Size = Vector3.one, Position = b.Position }, labelFolder)
		local gui = make("BillboardGui", { Size = UDim2.fromOffset(150, 34), AlwaysOnTop = true, MaxDistance = 5000 }, anchor)
		text({
			Size = UDim2.fromScale(1, 1),
			BackgroundTransparency = 0.3,
			BackgroundColor3 = Color3.fromRGB(20, 20, 26),
			Font = Enum.Font.GothamBold,
			TextColor3 = b.Wrecked and RED or WHITE,
			Text = b.Wrecked and (b.Name .. "  WRECKED") or string.format("%s  %d/%d HP", b.Name, b.HP, b.MaxHP),
		}, gui)
	end
end

local function updateReticle()
	if not info then
		return
	end
	local camera = workspace.CurrentCamera
	local mouse = UserInputService:GetMouseLocation()
	local ray = camera:ViewportPointToRay(mouse.X, mouse.Y)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { player.Character, ring, dot, labelFolder }
	local result = workspace:Raycast(ray.Origin, ray.Direction * 3000, params)
	local half = info.Size / 2
	local spot = nil
	if result then
		local offset = result.Position - info.Origin
		if math.abs(offset.X) <= half and math.abs(offset.Z) <= half then
			spot = Vector3.new(result.Position.X, info.Origin.Y, result.Position.Z)
		end
	end
	aimAt = spot
	if not spot then
		ring.Transparency = 1
		dot.Transparency = 1
		infoLabel.Text = "Point at their island"
		return
	end
	local flat = CFrame.new(spot + Vector3.new(0, 0.4, 0)) * CFrame.Angles(0, 0, math.rad(90))
	ring.CFrame = flat
	dot.CFrame = flat
	ring.Transparency = 0.55
	dot.Transparency = 0.1
	local nearest, nearestDistance = nil, math.huge
	for _, b in ipairs(info.Buildings) do
		local distance = (Vector3.new(b.Position.X, spot.Y, b.Position.Z) - spot).Magnitude
		if distance < nearestDistance then
			nearest, nearestDistance = b, distance
		end
	end
	local fromCentre = math.floor((spot - info.Origin).Magnitude)
	if nearest then
		local inBlast = nearestDistance <= info.BlastRadius
		infoLabel.Text = string.format("nearest: %s, %d studs away%s  •  %d studs from centre  •  CLICK TO FIRE", nearest.Name, math.floor(nearestDistance), inBlast and " (IN BLAST)" or "", fromCentre)
	else
		infoLabel.Text = string.format("%d studs from centre  •  CLICK TO FIRE", fromCentre)
	end
end

local function fireAt(position)
	local t = targets[index]
	if not t or not position then
		return
	end
	if t.Blocked then
		toast(t.Note or "You can't hit them right now.")
		return
	end
	local userId = t.Kind == "Practice" and 0 or t.Id
	local ok, message = R.SetAimRemote:InvokeServer(userId, position)
	if not ok then
		toast(message or "Couldn't aim there.")
		return
	end
	local launched, why = R.LaunchAtRemote:InvokeServer(t.Kind, t.Id)
	if not launched then
		toast(why or "Couldn't launch.") -- e.g. still reloading: stay on the aim screen
		return
	end
	closeAim()
end

openAimScreen = function(kind, id)
	if not state then
		return
	end
	windows.Launch.Visible = false
	targets = { { Kind = "Practice", Note = "Safe target in the middle of the ring" } }
	index = 1
	for _, target in ipairs(state.Targets or {}) do
		local blocked = target.Ally or target.Shielded
		table.insert(targets, {
			Kind = "Player",
			Id = target.UserId,
			Blocked = blocked,
			Note = target.Ally and "CLANMATE" or (target.Shielded and "SHIELDED" or string.format("%s  •  Tier %d  •  AA %d%%", target.Country, target.Tier, math.floor(target.Intercept * 100))),
		})
		if kind == "Player" and target.UserId == id then
			index = #targets
		end
	end
	aimGui.Enabled = true
	showTarget()
	if connection then
		connection:Disconnect()
	end
	connection = RunService.RenderStepped:Connect(updateReticle)
end

prevButton.Activated:Connect(function()
	index = (index - 2) % #targets + 1
	showTarget()
end)
nextButton.Activated:Connect(function()
	index = index % #targets + 1
	showTarget()
end)
cancelButton.Activated:Connect(closeAim)

UserInputService.InputBegan:Connect(function(input, processed)
	if not aimGui.Enabled or processed then
		return
	end
	if input.KeyCode == Enum.KeyCode.Escape or input.UserInputType == Enum.UserInputType.MouseButton2 then
		closeAim()
	elseif input.KeyCode == Enum.KeyCode.Left or input.KeyCode == Enum.KeyCode.A then
		index = (index - 2) % #targets + 1
		showTarget()
	elseif input.KeyCode == Enum.KeyCode.Right or input.KeyCode == Enum.KeyCode.D then
		index = index % #targets + 1
		showTarget()
	elseif input.UserInputType == Enum.UserInputType.MouseButton1 then
		updateReticle()
		fireAt(aimAt)
	elseif input.UserInputType == Enum.UserInputType.Touch then
		-- phones: tap the island to fire there
		local camera = workspace.CurrentCamera
		local ray = camera:ViewportPointToRay(input.Position.X, input.Position.Y)
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = { player.Character, ring, dot, labelFolder }
		local result = info and workspace:Raycast(ray.Origin, ray.Direction * 3000, params)
		if result then
			local offset = result.Position - info.Origin
			if math.abs(offset.X) <= info.Size / 2 and math.abs(offset.Z) <= info.Size / 2 then
				fireAt(Vector3.new(result.Position.X, info.Origin.Y, result.Position.Z))
			end
		end
	end
end)
end

local function openLaunchMenu()
	if not state then
		return
	end
	clearList(launchList)
	local order = 0
	for _, ship in ipairs(state.Ships or {}) do
		order += 1
		local row, title, desc, fireButton = makeRow(launchList, order, 1)
		row.BackgroundColor3 = Color3.fromRGB(70, 20, 20)
		title.Text = "✈ Enemy Airship #" .. ship.Id
		title.TextColor3 = Color3.fromRGB(255, 120, 100)
		desc.Text = string.format("HP %d / %d  •  cash reward", ship.HP, ship.MaxHP)
		fireButton.Text = "NUKE IT"
		fireButton.BackgroundColor3 = RED
		fireButton.TextColor3 = WHITE
		fireButton.Activated:Connect(function()
			doLaunch("Ship", ship.Id)
		end)
	end
	for _, target in ipairs(state.Targets or {}) do
		order += 1
		local blocked = target.Ally or target.Shielded
		local _, title, desc, fireButton, rideButtonRow = makeRow(launchList, order, 2)
		title.Text = target.Name
		desc.Text = target.Ally and "Clanmate" or (target.Shielded and "Shielded" or string.format("%s  •  Tier %d  •  AA %d%%", target.Country, target.Tier, math.floor(target.Intercept * 100)))
		fireButton.Text = "LAUNCH"
		fireButton.BackgroundColor3 = blocked and GREY or RED
		fireButton.TextColor3 = WHITE
		rideButtonRow.Text = "RIDE IT"
		rideButtonRow.BackgroundColor3 = blocked and GREY or Color3.fromRGB(230, 120, 40)
		rideButtonRow.TextColor3 = WHITE
		fireButton.Activated:Connect(function()
			openAimScreen("Player", target.UserId) -- pick the spot, then it fires
		end)
		rideButtonRow.Activated:Connect(function()
			windows.Launch.Visible = false
			R.SetTargetRemote:InvokeServer(target.UserId)
			local ok, message = R.RideRemote:InvokeServer()
			toast(ok and "Hold on tight!" or (message or "Can't ride right now."), 3)
		end)
	end
	order += 1
	local _, title, desc, practiceButton = makeRow(launchList, order, 1)
	title.Text = "Practice Island"
	desc.Text = "Safe target in the middle of the ring"
	practiceButton.Text = "LAUNCH"
	practiceButton.BackgroundColor3 = GREEN
	practiceButton.Activated:Connect(function()
		openAimScreen("Practice")
	end)
	openWindow("Launch")
end

---------------------------------------------------------------------------
-- Buttons
---------------------------------------------------------------------------
shopButton.Activated:Connect(function()
	if windows.Shop.Visible then
		windows.Shop.Visible = false
	else
		openShop("UPGRADES")
	end
end)
spinButton.Activated:Connect(function()
	openWindow(windows.Spin.Visible and "" or "Spin")
end)
skillsButton.Activated:Connect(function()
	openWindow(windows.Skills.Visible and "" or "Skills")
	refreshSkills()
end)
rideButton.Activated:Connect(function()
	openLaunchMenu()
end)
targetButton.Activated:Connect(function()
	player:SetAttribute("Armed", not player:GetAttribute("Armed"))
end)
player:GetAttributeChangedSignal("Armed"):Connect(function()
	local armed = player:GetAttribute("Armed")
	targetButton.Text = armed and "🔫 ARMED (Q)" or "🔫 ARM (Q)"
	targetButton.BackgroundColor3 = armed and Color3.fromRGB(255, 200, 60) or Color3.fromRGB(230, 90, 60)
end)
raidButton.Activated:Connect(function()
	if state then
		openPicker("Raid")
	end
end)
for id, b in pairs(weaponButtons) do
	b.Activated:Connect(function()
		if not state then
			return
		end
		if not R.hasSpecial(id) then
			promptRobux(id)
		elseif id == "Hannibal" then
			local ok, message = R.UseSpecialRemote:InvokeServer(id, nil)
			toast(ok and "HANNIBAL DIRECTIVE launched!" or (message or "Couldn't fire."), 3, Color3.fromRGB(200, 90, 255))
		else
			openPicker(id)
		end
	end)
end
lockButton.Activated:Connect(function()
	local ok, message = R.LockRemote:InvokeServer()
	if ok then
		toast("Base locked! Nobody can hit you for " .. Config.LockDuration .. "s.", 3, BLUE)
	elseif message then
		toast(message)
	end
end)

local function onCombatChanged()
	local fighting = player:GetAttribute("Combat") ~= nil
	launchButton.Visible = not fighting
	weaponBar.Visible = not fighting
	side.Visible = not fighting
	if fighting then
		for _, window in pairs(windows) do
			window.Visible = false
		end
		incoming.Visible = false
		revenge.Visible = false
		endRocketCam()
	end
end
player:GetAttributeChangedSignal("Combat"):Connect(onCombatChanged)
onCombatChanged()

---------------------------------------------------------------------------
-- Updating the screen
---------------------------------------------------------------------------
local function formatRate(n)
	if n < 1000 then
		return string.format("%.1f", n)
	end
	return Config.Format(n)
end

local function refresh()
	if not state then
		return
	end
	cashLabel.Text = "$" .. Config.Format(state.Cash)
	rankFill.Size = UDim2.fromScale(math.clamp(state.XP / math.max(state.XPToNext, 1), 0, 1), 1)
	rankLabel.Text = string.format("Lv %d   %s / %s XP", state.Rank, Config.Format(state.XP), Config.Format(state.XPToNext))
	gemLabel.Text = "+$" .. Config.Format(state.ReactorPS) .. "/s"
	rateLabel.Text = string.format(
		"Reactor $%s / $%s  •  x%.1f cash",
		Config.Format(state.BankStored),
		Config.Format(state.BankCapacity),
		state.Multiplier
	)
	targetLabel.Text = string.format("$%s per nuke (+25%% vs players)  •  %d per launch", Config.Format(state.Payout), state.Silos)

	local wrecked = {}
	for id, info in pairs(state.Buildings or {}) do
		if info.Wrecked then
			table.insert(wrecked, Config.BuildingNames[id] or id)
		end
	end
	buildingLabel.Text = #wrecked > 0 and ("WRECKED: " .. table.concat(wrecked, ", ") .. "  (hold E on them to repair)") or ""

	for id, row in pairs(upgradeRows) do
		local info = Config.Upgrades[id]
		local level = state.Upgrades[id] or 0
		local max = Config.UpgradeMax(id, state)
		row.Title.Text = max == 1 and (info.Name .. (level >= 1 and "  (OWNED)" or "")) or string.format("%s  (Lv %d/%d)", info.Name, level, max)
		if level >= max then
			row.Cash.Text = "MAX"
			row.Gem.Text = "MAX"
			row.Cash.BackgroundColor3 = GREY
			row.Gem.BackgroundColor3 = GREY
		elseif id == "AATurrets" and level >= state.MaxAA then
			row.Cash.Text = "RANK " .. (level * 3)
			row.Gem.Text = "LOCKED"
			row.Cash.BackgroundColor3 = GREY
			row.Gem.BackgroundColor3 = GREY
		else
			local cost = Config.UpgradeCost(id, level, state)
			row.Cash.Text = "$" .. Config.Format(cost)
			row.Gem.Text = "R$ " .. Config.RobuxUpgradePrice("Upgrade", id, level)
			row.Cash.BackgroundColor3 = state.Cash >= cost and GREEN or GREY
			row.Gem.BackgroundColor3 = ROBUX
		end
	end

	if R.refreshArmor then
		R.refreshArmor()
	end
	if R.refreshDecor then
		R.refreshDecor()
	end
	for id, row in pairs(weaponRows) do
		local weapon = Config.Weapons[id]
		local level = state.Weapons and state.Weapons[id]
		local dmg = math.floor(Config.WeaponDamage(id, level or 0, state))
		local stats = Config.WeaponStats(id, level or 0)
		local maxLevel = Config.WeaponMaxLevelFor(id)
		local levels = Config.WeaponLevelData(id)
		local nextUp = levels and level and levels[level + 1] -- 16-level weapons: what the next level gives
		local mag = Config.WeaponAmmo(id, level or 0)
		row.Desc.Text = string.format(
			"%s %s  •  %d dmg%s  •  %.2fs%s  •  range %d%s",
			string.upper(weapon.Slot),
			weapon.Class,
			dmg,
			stats.Pellets > 1 and (" x" .. stats.Pellets) or (stats.Burst and (" x" .. stats.Burst) or ""),
			stats.FireRate,
			mag and ("  •  mag " .. mag) or "",
			stats.Range,
			nextUp and ("\nNEXT: " .. nextUp.Name .. " (" .. nextUp.Benefit .. ")") or ""
		)
		local premiumLocked = levels and level and level >= levels.FreeLevels and level < maxLevel
			and not (state.WeaponPremium and state.WeaponPremium[id])
		if level then
			row.Title.Text = string.format("%s  (Lv %d/%d)", weapon.Name, level, maxLevel)
			if level >= maxLevel then
				row.Action.Text = "MAX"
				row.Action.BackgroundColor3 = GREY
			elseif premiumLocked then
				-- levels 10-16 need the premium unlock (the server prompts the pass when there is one)
				row.Action.Text = "PREMIUM R$ " .. levels.Robux
				row.Action.BackgroundColor3 = GOLD
			else
				local cost = Config.WeaponUpgradeCost(id, level, state)
				row.Action.Text = "UP $" .. Config.Format(cost)
				row.Action.BackgroundColor3 = state.Cash >= cost and GREEN or GREY
			end
			local inSlot = state.Loadout[Config.WeaponSlotIndex(id)] == id
			row.Slot.Text = inSlot and "EQUIPPED" or "EQUIP"
			row.Slot.BackgroundColor3 = inSlot and GOLD or BLUE
			row.Slot.Visible = true
		else
			row.Title.Text = weapon.Name
			row.Action.Text = weapon.Cash > 0 and ("$" .. Config.Format(Config.WeaponPrice(id, state))) or "FREE"
			row.Action.BackgroundColor3 = state.Cash >= Config.WeaponPrice(id, state) and GREEN or GREY
			row.Slot.Visible = false
		end
		-- once you're in a faction, only your own arsenal (+ shared weapons) is listed
		row.Row.Visible = Config.WeaponAllowed(id, state) or not Config.FactionDefaultWeapon[state.FactionId or ""]
		if not Config.WeaponAllowed(id, state) then
			-- another faction's signature weapon (the server refuses it too)
			row.Title.Text = weapon.Name .. "  🔒"
			row.Action.Text = string.upper(Config.WeaponFactionName(id) or "FACTION") .. " ONLY"
			row.Action.BackgroundColor3 = GREY
			row.Slot.Visible = false
		end
	end
	for id, row in pairs(turretRows) do
		local info = Config.TurretTypes[id]
		local owned = state.TurretTypes and state.TurretTypes[id]
		local equipped = state.EquippedTurret == id
		-- turrets are faction-exclusive: your faction's only; with no faction turrets yet, all shown locked
		local allowed = Config.TurretAllowed(id, state)
		row.Row.Visible = allowed or not Config.FactionDefaultTurret[state.FactionId or ""]
		if not allowed then
			row.Action.Text = string.upper(info.Faction or "FACTION") .. " ONLY"
			row.Action.BackgroundColor3 = GREY
		elseif equipped then
			row.Action.Text = "EQUIPPED"
			row.Action.BackgroundColor3 = GOLD
		elseif owned then
			row.Action.Text = "EQUIP"
			row.Action.BackgroundColor3 = BLUE
		else
			row.Action.Text = info.Price > 0 and ("$" .. Config.Format(info.Price)) or "FREE"
			row.Action.BackgroundColor3 = state.Cash >= info.Price and GREEN or GREY
		end
	end
	for id, title in pairs(arsenalRows) do
		local spec = Config.Specials[id]
		title.Text = string.format("%s %s  (x%d)", spec.Icon, spec.Name, state.Specials[id] or 0)
		local wing = state.Upgrades.AirWing or 0
		if id == "Airstrike" and wing > 0 then
			local wait = (state.AirWingReadyAt or 0) - workspace:GetServerTimeNow()
			title.Text ..= wait <= 0 and "  •  FREE (Air Wing)" or string.format("  •  free in %ds", math.ceil(wait))
		end
	end

	for id, row in pairs(floorRows) do
		local floor = Config.Floors[id]
		local owned = state.Floors and state.Floors[id]
		local equipped = (state.EquippedFloor or "Default") == id
		row.Desc.Text = floor.Rarity .. (owned and "  •  owned" or "")
		row.Robux.Visible = not owned and floor.RobuxTier ~= nil
		row.Robux.Text = floor.RobuxTier and ("R$ " .. Config.Products["Floor" .. floor.RobuxTier].Price) or ""
		if equipped then
			row.Uranium.Text = "EQUIPPED"
			row.Uranium.BackgroundColor3 = GREY
		elseif owned then
			row.Uranium.Text = "EQUIP"
			row.Uranium.BackgroundColor3 = GREEN
		else
			row.Uranium.Text = URANIUM .. " " .. Config.Format(floor.Uranium)
			row.Uranium.BackgroundColor3 = (state.Uranium or 0) >= floor.Uranium and LIME or GREY
		end
	end
	for _, row in pairs(skinRows) do
		local owned = row.Kind == "Rocket" and state.RocketSkins[row.Id] or (row.Kind == "Country" and state.CountrySkins[row.Id]) or (row.Kind == "Jet" and state.JetSkins and state.JetSkins[row.Id])
		local equipped = (row.Kind == "Rocket" and state.EquippedRocket or (row.Kind == "Jet" and state.EquippedJet or state.EquippedCountry)) == row.Id
		row.Desc.Text = row.Skin.Rarity .. (owned and "  •  owned" or (row.Skin.CashPrice and "" or "  •  wheel only"))
		if equipped then
			row.Button.Text = "EQUIPPED"
			row.Button.BackgroundColor3 = GREY
		elseif owned then
			row.Button.Text = "EQUIP"
			row.Button.BackgroundColor3 = GREEN
		elseif row.Skin.CashPrice then
			row.Button.Text = "$" .. Config.Format(row.Skin.CashPrice)
			row.Button.BackgroundColor3 = state.Cash >= row.Skin.CashPrice and GREEN or GREY
		else
			row.Button.Text = "SPIN"
			row.Button.BackgroundColor3 = GREY
		end
	end

	if state.Clan ~= "" then
		clanStatus.Text = "Clan: [" .. state.Clan .. "]"
		local online = #state.ClanOnline > 0 and table.concat(state.ClanOnline, ", ") or "nobody else"
		clanInfo.Text = string.format("Online: %s  •  +%d%% cash bonus", online, math.floor(state.ClanBonus * 100))
	else
		clanStatus.Text = "No clan"
		clanInfo.Text = "Clanmates can't attack each other and earn +10% cash per clanmate online."
	end
	clanNameBox.Visible = state.Clan == ""
	clanCreate.Visible = state.Clan == ""
	clanLeave.Visible = state.Clan ~= ""
	rebuildClanList()

	rebirthTitle.Text = string.format("REBIRTH  (#%d)", state.Rebirths + 1)
	rebirthButton.Text = "$" .. Config.Format(state.RebirthCost)
	if windows.Skills.Visible then
		refreshSkills()
	end
end

local function applyState(newState)
	state = newState
	shownUranium = newState.Uranium
	if newState.ServerOsTime then
		clockOffset = newState.ServerOsTime - os.time()
	end
	refresh()
end

local function tryLaunch()
	if not state then
		return
	end
	if state.Buildings and state.Buildings.Launch and state.Buildings.Launch.Wrecked then
		toast("Launch Control is wrecked! Hold E on it to repair.", 2)
	elseif state.NextLaunch - workspace:GetServerTimeNow() > 0 then
		toast("Silo is reloading!", 1.2)
	else
		openLaunchMenu()
	end
end
launchButton.Activated:Connect(tryLaunch)
R.OpenLaunchMenu = tryLaunch -- the silo's prompt opens the same menu
UserInputService.InputBegan:Connect(function(input, processed)
	if not processed and input.KeyCode == Enum.KeyCode.F and not player:GetAttribute("Combat") then
		tryLaunch()
	end
end)

RunService.RenderStepped:Connect(function(dt)
	local camera = workspace.CurrentCamera
	if camera then
		local s = math.clamp(camera.ViewportSize.Y / 880, 0.5, 1.1)
		for _, scaler in ipairs(scalers) do
			scaler.Scale = s
		end
	end
	showIncoming()
	if not state then
		return
	end
	local t = workspace:GetServerTimeNow()
	uraniumLabel.Text = URANIUM .. " " .. Config.Format(state.Uranium or 0) .. ((state.Rebirths or 0) > 0 and string.format("  ★R%d", state.Rebirths) or "")

	local shieldLeft = state.ShieldUntil - t
	defenseLabel.Text = string.format(
		"%s  •  Anti-air %d%%  •  Reactor +$%s/s",
		shieldLeft > 0 and ("🛡 Shielded " .. clock(shieldLeft)) or "⚠ Open to attacks",
		math.floor(state.Intercept * 100),
		formatRate(state.ReactorPS)
	)
	local lockLeft = state.LockReadyAt - t
	if shieldLeft > 0 then
		lockButton.Text = "🛡 " .. clock(shieldLeft)
		lockButton.BackgroundColor3 = BLUE
	elseif lockLeft > 0 then
		lockButton.Text = "LOCK " .. clock(lockLeft)
		lockButton.BackgroundColor3 = GREY
	else
		lockButton.Text = "LOCK BASE"
		lockButton.BackgroundColor3 = BLUE
	end

	local freeIn = state.FreeSpinAt - serverOsTime()
	local spinText
	if freeIn <= 0 then
		spinText = "FREE SPIN!"
	elseif state.Spins > 0 then
		spinText = "SPIN (" .. state.Spins .. ")"
	else
		spinText = "SPIN " .. clock(freeIn)
	end
	spinButton.Text = spinText
	if not spinning then
		spinGo.Text = freeIn <= 0 and "FREE SPIN" or (state.Spins > 0 and ("SPIN  (" .. state.Spins .. " left)") or ("Next free spin in " .. clock(freeIn)))
		spinGo.BackgroundColor3 = (freeIn <= 0 or state.Spins > 0) and PURPLE or GREY
	end

	local raidLeft = (state.RaidReadyAt or 0) - t
	raidButton.Text = raidLeft > 0 and ("⚓ RAID " .. clock(raidLeft)) or "⚓ RAID BY BOAT"

	local auto = (state.Skills and state.Skills.AutoLaunch or 0) >= 1 and "  [AUTO]" or ""
	local remaining = state.NextLaunch - t
	if state.Buildings and state.Buildings.Launch and state.Buildings.Launch.Wrecked then
		launchButton.BackgroundColor3 = GREY
		launchTitle.Text = "WRECKED"
		launchSub.Text = "Repair Launch Control (hold E)"
	elseif remaining > 0 then
		launchButton.BackgroundColor3 = GREY
		launchTitle.Text = "RELOADING " .. clock(remaining)
		launchSub.Text = "Free launch when ready" .. auto
	else
		launchButton.BackgroundColor3 = RED
		launchTitle.Text = state.Silos > 1 and ("LAUNCH x" .. state.Silos) or "LAUNCH NUKE"
		launchSub.Text = "FREE  •  (F)" .. auto
	end
	rideButton.Text = remaining > 0 and ("🚀 RIDE " .. clock(remaining)) or "🚀 RIDE IT"
	if windows.Skills.Visible then
		skillUranium.Text = "$" .. Config.Format(state.Cash)
	end

	local weaponsReady = t >= state.SpecialReadyAt
	for _, b in pairs(weaponButtons) do
		b.TextTransparency = weaponsReady and 0 or 0.5
	end
end)

---------------------------------------------------------------------------
-- Daily rewards + quests, leaderboards, war mode, tutorial
---------------------------------------------------------------------------
local HttpService = game:GetService("HttpService")
R.ProgressRemote = remote("Progress")
R.WarRemote = remote("War")
R.WarInviteRemote = remote("WarInvite")

-- DAILY window --------------------------------------------------------------
local dailyWindow = makeWindow("Daily", 640, 600, GOLD)
text({ Position = UDim2.fromOffset(18, 14), Size = UDim2.new(1, -90, 0, 36), Font = Enum.Font.GothamBlack, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = GOLD, Text = "DAILY REWARDS" }, dailyWindow)
local streakLabel = text({ Position = UDim2.fromOffset(18, 52), Size = UDim2.new(1, -36, 0, 22), Font = Enum.Font.Gotham, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = Color3.fromRGB(200, 200, 210) }, dailyWindow)
local dayTiles = {}
for i = 1, #Config.DailyRewards do
	local tile = make("Frame", { Position = UDim2.fromOffset(18 + (i - 1) * 86, 82), Size = UDim2.fromOffset(80, 100), BackgroundColor3 = ROW }, dailyWindow)
	corner(tile, 10)
	local stroke = outline(tile, GREY, 2)
	text({ Position = UDim2.fromOffset(4, 4), Size = UDim2.new(1, -8, 0, 22), Font = Enum.Font.GothamBlack, Text = "DAY " .. i }, tile)
	local reward = text({ Position = UDim2.fromOffset(4, 30), Size = UDim2.new(1, -8, 1, -34), Font = Enum.Font.Gotham, TextWrapped = true, TextColor3 = GOLD }, tile)
	dayTiles[i] = { Frame = tile, Stroke = stroke, Reward = reward }
end
local claimDailyButton = button({ Position = UDim2.fromOffset(18, 194), Size = UDim2.new(1, -36, 0, 54), BackgroundColor3 = GOLD, Text = "CLAIM" }, dailyWindow)
text({ Position = UDim2.fromOffset(18, 262), Size = UDim2.new(0.6, 0, 0, 32), Font = Enum.Font.GothamBlack, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = LIME, Text = "DAILY QUESTS" }, dailyWindow)
local questReset = text({ Position = UDim2.new(0.5, 0, 0, 266), Size = UDim2.new(0.5, -18, 0, 24), Font = Enum.Font.Gotham, TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = Color3.fromRGB(190, 190, 200) }, dailyWindow)
local questList = list(dailyWindow, UDim2.fromOffset(18, 302), UDim2.new(1, -36, 1, -316))

claimDailyButton.Activated:Connect(function()
	local ok, message = R.ProgressRemote:InvokeServer("ClaimDaily")
	if message then
		toast(message, 3, ok and GOLD or nil)
	end
end)

local function refreshDaily()
	if not state or not state.Daily then
		return
	end
	local daily = state.Daily
	streakLabel.Text = string.format("Streak: %d day%s  •  miss 2 days and it resets", daily.Streak, daily.Streak == 1 and "" or "s")
	for i, tile in ipairs(dayTiles) do
		tile.Reward.Text = daily.Rewards[i] or ""
		local done = i < daily.Day
		tile.Frame.BackgroundColor3 = done and Color3.fromRGB(40, 70, 45) or ROW
		tile.Stroke.Color = i == daily.Day and GOLD or GREY
		tile.Stroke.Thickness = i == daily.Day and 3 or 2
	end
	clearList(questList)
	for i, quest in ipairs(state.Quests or {}) do
		local _, title, desc, claim = makeRow(questList, i, 1)
		title.Text = quest.Text
		desc.Text = string.format("%d / %d   •   Reward: %s", quest.Progress, quest.Goal, quest.Reward)
		if quest.Claimed then
			claim.Text = "DONE ✓"
			claim.BackgroundColor3 = GREY
		elseif quest.Progress >= quest.Goal then
			claim.Text = "CLAIM"
			claim.BackgroundColor3 = GOLD
			claim.Activated:Connect(function()
				local ok, message = R.ProgressRemote:InvokeServer("ClaimQuest", i)
				if message then
					toast(message, 3, ok and GOLD or nil)
				end
			end)
		else
			claim.Text = math.floor(quest.Progress / quest.Goal * 100) .. "%"
			claim.BackgroundColor3 = GREY
			claim.AutoButtonColor = false
		end
	end
end

-- TOP (leaderboards) window -------------------------------------------------
local topWindow = makeWindow("Top", 820, 600, Color3.fromRGB(255, 215, 80))
text({ Position = UDim2.fromOffset(18, 14), Size = UDim2.new(1, -90, 0, 36), Font = Enum.Font.GothamBlack, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = GOLD, Text = "🏆 LEADERBOARDS (ALL SERVERS)" }, topWindow)
local boardOrder = { "Nukes", "Cash", "Rank", "Clans" }
local boardFrames = {}
for i, id in ipairs(boardOrder) do
	local column, rowIndex = (i - 1) % 2, math.floor((i - 1) / 2)
	local frame = make("Frame", { Position = UDim2.new(column * 0.5, 18 - column * 9, 0, 62 + rowIndex * 264), Size = UDim2.new(0.5, -27, 0, 254), BackgroundColor3 = ROW }, topWindow)
	corner(frame, 10)
	local title = text({ Position = UDim2.fromOffset(10, 6), Size = UDim2.new(1, -20, 0, 28), Font = Enum.Font.GothamBlack, TextColor3 = GOLD }, frame)
	local lines = {}
	for r = 1, Config.LeaderboardSize do
		lines[r] = text({ Position = UDim2.fromOffset(12, 38 + (r - 1) * 21), Size = UDim2.new(1, -24, 0, 19), Font = r == 1 and Enum.Font.GothamBlack or Enum.Font.Gotham, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = r == 1 and GOLD or WHITE }, frame)
	end
	boardFrames[id] = { Title = title, Lines = lines }
end

local function refreshTop()
	local raw = ReplicatedStorage:GetAttribute("Leaderboards")
	local ok, boards = pcall(function()
		return HttpService:JSONDecode(raw or "{}")
	end)
	if not ok or type(boards) ~= "table" then
		return
	end
	for id, frame in pairs(boardFrames) do
		local board = boards[id]
		frame.Title.Text = board and board.Title or id
		for r, line in ipairs(frame.Lines) do
			line.Text = board and board.Rows[r] or (r == 1 and "Loading..." or "")
		end
	end
end
ReplicatedStorage:GetAttributeChangedSignal("Leaderboards"):Connect(refreshTop)

-- WAR window ------------------------------------------------------------------
local warWindow = makeWindow("War", 560, 520, RED)
text({ Position = UDim2.fromOffset(18, 14), Size = UDim2.new(1, -90, 0, 36), Font = Enum.Font.GothamBlack, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = Color3.fromRGB(255, 110, 90), Text = "⚔ DECLARE WAR" }, warWindow)
text({
	Position = UDim2.fromOffset(18, 54),
	Size = UDim2.new(1, -36, 0, 44),
	Font = Enum.Font.Gotham,
	TextWrapped = true,
	TextXAlignment = Enum.TextXAlignment.Left,
	TextColor3 = Color3.fromRGB(200, 200, 210),
	Text = string.format("%d-minute war. Shields don't protect you, nukes pay x%d. Most points wins a big prize. Both need Rank %d+.", Config.War.Duration / 60, Config.War.PayoutMultiplier, Config.War.MinRank),
}, warWindow)
local warList = list(warWindow, UDim2.fromOffset(18, 108), UDim2.new(1, -36, 1, -122))

local function refreshWarList()
	if not state then
		return
	end
	clearList(warList)
	if state.War then
		local _, title, desc = makeRow(warList, 0, 0)
		title.Text = "At war with " .. state.War.Enemy
		title.TextColor3 = RED
		desc.Text = string.format("Score %d - %d", state.War.Mine, state.War.Theirs)
		return
	end
	for i, target in ipairs(state.Targets or {}) do
		local _, title, desc, declare = makeRow(warList, i, 1)
		title.Text = target.Name
		desc.Text = target.Ally and "Clanmate" or string.format("%s  •  Tier %d", target.Country, target.Tier)
		declare.Text = "DECLARE"
		declare.BackgroundColor3 = target.Ally and GREY or RED
		declare.TextColor3 = WHITE
		declare.Activated:Connect(function()
			if target.Ally then
				return
			end
			local ok, message = R.WarRemote:InvokeServer("Declare", target.UserId)
			if message then
				toast(message, 3, ok and RED or nil)
			end
			warWindow.Visible = false
		end)
	end
	if #(state.Targets or {}) == 0 then
		local _, title = makeRow(warList, 1, 0)
		title.Text = "Nobody else is on this server yet."
	end
end

-- War HUD (score + timer)
local warHud = make("Frame", {
	AnchorPoint = Vector2.new(1, 0),
	Position = UDim2.new(1, -14, 0, 120),
	Size = UDim2.fromOffset(300, 84),
	BackgroundColor3 = Color3.fromRGB(60, 12, 12),
	BackgroundTransparency = 0.1,
	Visible = false,
}, gui)
corner(warHud, 12)
outline(warHud, RED, 3)
scaled(warHud)
local warTitle = text({ Position = UDim2.fromOffset(10, 6), Size = UDim2.new(1, -20, 0, 26), Font = Enum.Font.GothamBlack, TextColor3 = Color3.fromRGB(255, 120, 100) }, warHud)
local warScoreLabel = text({ Position = UDim2.fromOffset(10, 34), Size = UDim2.new(1, -20, 0, 42), Font = Enum.Font.GothamBlack }, warHud)

-- War invite popup
local warInvite = make("Frame", {
	AnchorPoint = Vector2.new(0.5, 1),
	Position = UDim2.new(0.5, 0, 1, -200),
	Size = UDim2.fromOffset(560, 90),
	BackgroundColor3 = PANEL,
	Visible = false,
	ZIndex = 14,
}, gui)
corner(warInvite, 12)
outline(warInvite, RED, 3)
scaled(warInvite)
local warInviteLabel = text({ Position = UDim2.fromOffset(12, 6), Size = UDim2.new(0.5, -12, 1, -12), TextWrapped = true, ZIndex = 15 }, warInvite)
local acceptWar = button({ AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -140, 0.5, 0), Size = UDim2.fromOffset(130, 60), BackgroundColor3 = RED, TextColor3 = WHITE, Text = "⚔ FIGHT", ZIndex = 15 }, warInvite)
local refuseWar = button({ AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -10, 0.5, 0), Size = UDim2.fromOffset(120, 60), BackgroundColor3 = GREY, TextColor3 = WHITE, Text = "REFUSE", ZIndex = 15 }, warInvite)
local inviteToken = 0
acceptWar.Activated:Connect(function()
	warInvite.Visible = false
	local ok, message = R.WarRemote:InvokeServer("Accept")
	if not ok and message then
		toast(message)
	end
end)
refuseWar.Activated:Connect(function()
	warInvite.Visible = false
	R.WarRemote:InvokeServer("Refuse")
end)
R.WarInviteRemote.OnClientEvent:Connect(function(_, name, timeout)
	inviteToken += 1
	local mine = inviteToken
	warInviteLabel.Text = "⚔ " .. name .. " DECLARED WAR ON YOU!"
	warInvite.Visible = true
	task.delay(timeout or 30, function()
		if inviteToken == mine then
			warInvite.Visible = false
		end
	end)
end)

-- Tutorial banner + guide beam ---------------------------------------------------
local tutorialFrame = make("Frame", {
	AnchorPoint = Vector2.new(0.5, 0),
	Position = UDim2.new(0.5, 0, 0, 258),
	Size = UDim2.fromOffset(640, 70),
	BackgroundColor3 = Color3.fromRGB(30, 50, 30),
	BackgroundTransparency = 0.08,
	Visible = false,
}, gui)
corner(tutorialFrame, 12)
outline(tutorialFrame, LIME, 3)
scaled(tutorialFrame)
local tutorialStep = text({ Position = UDim2.fromOffset(10, 6), Size = UDim2.fromOffset(90, 58), Font = Enum.Font.GothamBlack, TextColor3 = LIME }, tutorialFrame)
local tutorialText = text({ Position = UDim2.fromOffset(104, 6), Size = UDim2.new(1, -200, 1, -12), TextWrapped = true, TextXAlignment = Enum.TextXAlignment.Left }, tutorialFrame)
local skipTutorial = button({ AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -10, 0.5, 0), Size = UDim2.fromOffset(76, 44), BackgroundColor3 = GREY, TextColor3 = WHITE, Text = "SKIP" }, tutorialFrame)
skipTutorial.Activated:Connect(function()
	R.ProgressRemote:InvokeServer("SkipTutorial")
end)

local guidePart = make("Part", {
	Name = "TutorialGuide",
	Anchored = true,
	CanCollide = false,
	CanQuery = false,
	CanTouch = false,
	Transparency = 1,
	Size = Vector3.new(1, 1, 1),
})
local guideAttachment = make("Attachment", {}, guidePart)
local guideArrow = make("BillboardGui", { Size = UDim2.fromOffset(90, 90), AlwaysOnTop = true, StudsOffset = Vector3.new(0, 8, 0) }, guidePart)
local guideArrowLabel = text({ Size = UDim2.fromScale(1, 1), Text = "⬇", TextColor3 = LIME, TextStrokeTransparency = 0 }, guideArrow)
local guideBeam = make("Beam", {
	Attachment1 = guideAttachment,
	Color = ColorSequence.new(LIME),
	LightEmission = 1,
	FaceCamera = true,
	Width0 = 0.35,
	Width1 = 0.35,
	Transparency = NumberSequence.new(0.45),
	Segments = 20,
	CurveSize0 = 0,
})
local rootAttachment = nil

local function refreshTutorial()
	local tutorial = state and state.Tutorial
	tutorialFrame.Visible = tutorial ~= nil and player:GetAttribute("Combat") == nil
	if not tutorial then
		guidePart.Parent = nil
		return
	end
	tutorialStep.Text = tutorial.Step .. "/" .. tutorial.Total
	tutorialText.Text = tutorial.Text
	if tutorial.Target then
		guidePart.Position = tutorial.Target
		guidePart.Parent = workspace
	else
		guidePart.Parent = nil
	end
end

-- Side buttons for the new windows
side.Size = UDim2.fromOffset(150, 520)
local dailyButton = button({ LayoutOrder = 6, Size = UDim2.fromOffset(150, 54), BackgroundColor3 = GOLD, Text = "🎁 DAILY" }, side)
local topButton = button({ LayoutOrder = 7, Size = UDim2.fromOffset(150, 54), BackgroundColor3 = Color3.fromRGB(255, 215, 80), Text = "🏆 TOP" }, side)
local warButton = button({ LayoutOrder = 8, Size = UDim2.fromOffset(150, 54), BackgroundColor3 = RED, TextColor3 = WHITE, Text = "⚔ WAR" }, side)
for _, b in ipairs({ dailyButton, topButton, warButton }) do
	outline(b, PANEL, 2)
end
dailyButton.Activated:Connect(function()
	refreshDaily()
	openWindow("Daily")
end)
topButton.Activated:Connect(function()
	refreshTop()
	openWindow("Top")
end)
warButton.Activated:Connect(function()
	refreshWarList()
	openWindow("War")
end)

local function refreshProgression()
	if not state then
		return
	end
	if dailyWindow.Visible then
		refreshDaily()
	end
	if warWindow.Visible then
		refreshWarList()
	end
	refreshTutorial()
end
R.StateUpdate.OnClientEvent:Connect(function()
	task.defer(refreshProgression)
end)

RunService.RenderStepped:Connect(function()
	if not state then
		return
	end
	-- daily button / claim timer
	if state.Daily then
		local wait = state.Daily.ReadyAt - serverOsTime()
		local ready = wait <= 0
		dailyButton.Text = ready and "🎁 DAILY!" or "🎁 DAILY"
		local readyQuests = 0
		for _, quest in ipairs(state.Quests or {}) do
			if not quest.Claimed and quest.Progress >= quest.Goal then
				readyQuests += 1
			end
		end
		if readyQuests > 0 then
			dailyButton.Text = "🎁 DAILY (" .. readyQuests .. ")"
		end
		dailyButton.BackgroundColor3 = (ready or readyQuests > 0) and GOLD or Color3.fromRGB(170, 140, 60)
		if dailyWindow.Visible then
			claimDailyButton.Text = ready and ("CLAIM DAY " .. state.Daily.Day) or ("Next reward in " .. clock(wait))
			claimDailyButton.BackgroundColor3 = ready and GOLD or GREY
			questReset.Text = "New quests in " .. clock(state.QuestsResetIn or 0)
		end
	end
	-- war HUD
	local war = state.War
	if war then
		local left = war.EndsAt - workspace:GetServerTimeNow()
		warHud.Visible = left > 0
		warTitle.Text = "⚔ WAR vs " .. war.Enemy
		warScoreLabel.Text = string.format("%d  -  %d     %s", war.Mine, war.Theirs, clock(left))
		warScoreLabel.TextColor3 = war.Mine > war.Theirs and GREEN or (war.Mine < war.Theirs and RED or WHITE)
		warButton.Text = "⚔ " .. war.Mine .. "-" .. war.Theirs
	else
		warHud.Visible = false
		warButton.Text = "⚔ WAR"
	end
	-- tutorial beam follows your character
	if guidePart.Parent then
		local character = player.Character
		local root = character and character:FindFirstChild("HumanoidRootPart")
		if root then
			if not rootAttachment or rootAttachment.Parent ~= root then
				rootAttachment = make("Attachment", { Name = "TutorialAttach" }, root)
			end
			guideBeam.Attachment0 = rootAttachment
			guideBeam.Parent = guidePart
		end
		guideArrow.StudsOffset = Vector3.new(0, 8 + math.sin(os.clock() * 4) * 1.5, 0)
		guideArrowLabel.Visible = true
	end
end)

---------------------------------------------------------------------------
-- Server events
---------------------------------------------------------------------------
R.StateUpdate.OnClientEvent:Connect(applyState)

R.Notify.OnClientEvent:Connect(function(message)
	local danger = string.find(message, "⚠") or string.find(message, "HANNIBAL") or string.find(message, "WRECKED")
	toast(message, danger and 5 or 3, danger and RED or nil)
end)

R.Boom.OnClientEvent:Connect(function(center, radius)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if not humanoid or not root then
		return
	end
	local distance = (root.Position - center).Magnitude
	local strength = math.clamp(1 - distance / 900, 0, 1) * (0.8 + radius / 100)
	if strength <= 0 then
		return
	end
	local started = os.clock()
	local connection
	connection = RunService.RenderStepped:Connect(function()
		local elapsed = os.clock() - started
		if elapsed > 0.7 then
			humanoid.CameraOffset = Vector3.zero
			connection:Disconnect()
			return
		end
		local s = strength * (1 - elapsed / 0.7)
		humanoid.CameraOffset = Vector3.new((math.random() - 0.5) * s, (math.random() - 0.5) * s, 0)
	end)
end)

---------------------------------------------------------------------------
-- MINIMAL HUD (Nuke a Planet style): text links top-left, money top-right,
-- a small launch button. Restyles the panels built above.
---------------------------------------------------------------------------
do
	local function plain(b, color)
		b.BackgroundTransparency = 1
		b.TextColor3 = color
		b.TextStrokeTransparency = 0.2
		b.TextXAlignment = Enum.TextXAlignment.Left
		for _, child in ipairs(b:GetChildren()) do
			if child:IsA("UIStroke") then
				child.Enabled = false
			end
		end
	end
	-- side buttons become a list of coloured words in the top-left
	side.AnchorPoint = Vector2.new(0, 0)
	side.Position = UDim2.fromOffset(14, 58)
	side.Size = UDim2.fromOffset(220, 330)
	for _, child in ipairs(side:GetChildren()) do
		if child:IsA("UIListLayout") then
			child.Padding = UDim.new(0, 2)
		elseif child:IsA("TextButton") then
			child.Size = UDim2.fromOffset(220, 30)
			local color = child.BackgroundColor3
			if color.R + color.G + color.B < 0.6 then
				color = WHITE
			end
			plain(child, color)
		end
	end
	-- money stack in the top-right
	top.AnchorPoint = Vector2.new(1, 0)
	top.Position = UDim2.new(1, -12, 0, 8)
	top.Size = UDim2.fromOffset(300, 128)
	top.BackgroundTransparency = 1
	for _, child in ipairs(top:GetChildren()) do
		if child:IsA("UIStroke") then
			child.Enabled = false
		end
	end
	cashLabel.AnchorPoint = Vector2.new(1, 0)
	cashLabel.Position = UDim2.new(1, -6, 0, 0)
	cashLabel.Size = UDim2.new(1, -12, 0, 36)
	cashLabel.TextXAlignment = Enum.TextXAlignment.Right
	cashLabel.TextStrokeTransparency = 0.2
	uraniumLabel.AnchorPoint = Vector2.new(1, 0)
	uraniumLabel.Position = UDim2.new(1, -6, 0, 38)
	uraniumLabel.Size = UDim2.new(1, -12, 0, 28)
	uraniumLabel.TextStrokeTransparency = 0.2
	gemLabel.AnchorPoint = Vector2.new(1, 0)
	gemLabel.Position = UDim2.new(1, -6, 0, 68)
	gemLabel.Size = UDim2.new(1, -12, 0, 22)
	gemLabel.TextXAlignment = Enum.TextXAlignment.Right
	gemLabel.TextStrokeTransparency = 0.2
	rateLabel.Visible = false
	-- Roblox's player list covers the money stack; the TOP window has the leaderboards
	pcall(function()
		game:GetService("StarterGui"):SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, false)
	end)
	targetLabel.Visible = false
	defenseLabel.Visible = false
	buildingLabel.AnchorPoint = Vector2.new(1, 0)
	buildingLabel.Position = UDim2.new(1, -6, 0, 94)
	buildingLabel.Size = UDim2.new(1, -12, 0, 16)
	buildingLabel.TextXAlignment = Enum.TextXAlignment.Right
	-- level pill in the top-left, above the links
	rankBack.Parent = gui
	rankBack.AnchorPoint = Vector2.new(0, 0)
	rankBack.Position = UDim2.fromOffset(14, 14)
	rankBack.Size = UDim2.fromOffset(220, 30)
	scaled(rankBack)
	-- smaller launch button and action bar
	launchButton.Size = UDim2.fromOffset(220, 60)
	launchButton.Position = UDim2.new(0.5, 0, 1, -16)
	for _, child in ipairs(launchButton:GetChildren()) do
		if child:IsA("UIStroke") then
			child.Thickness = 1.5
		end
	end
	weaponBar.Position = UDim2.new(0.5, 0, 1, -84)
	weaponBar.Size = UDim2.fromOffset(400, 38)
	for _, child in ipairs(weaponBar:GetChildren()) do
		if child:IsA("TextButton") then
			child.Size = UDim2.fromOffset(120, 38)
		end
	end
end

---------------------------------------------------------------------------
-- MOVE BUILDINGS: press T at one of your buildings, then click a spot on your
-- base or an island you bought. Right-click / Esc cancels.
---------------------------------------------------------------------------
do
	local ghost = make("Part", {
		Name = "MoveGhost",
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		CastShadow = false,
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(0.4, 10, 10),
		Color = Color3.fromRGB(80, 200, 255),
		Material = Enum.Material.Neon,
		Transparency = 1,
	}, workspace)
	local moveBanner = text({
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 90),
		Size = UDim2.fromOffset(600, 40),
		BackgroundTransparency = 0.2,
		BackgroundColor3 = Color3.fromRGB(20, 60, 110),
		Font = Enum.Font.GothamBlack,
		TextColor3 = WHITE,
		Visible = false,
		ZIndex = 40,
	}, gui)
	corner(moveBanner, 10)
	local moving = nil -- { Id, Radius }
	local spot = nil
	local stepper = nil
	local function stopMoving()
		moving = nil
		ghost.Transparency = 1
		moveBanner.Visible = false
		if stepper then
			stepper:Disconnect()
			stepper = nil
		end
	end
	R.MoveModeRemote = remote("MoveMode")
	R.MoveBuildingRemote = remote("MoveBuilding")
	local decorRotation = 0
	local function startMode(id, radius, label, decor)
		moving = { Id = id, Radius = radius, Decor = decor }
		ghost.Size = Vector3.new(0.4, radius * 2, radius * 2)
		ghost.Color = decor and Color3.fromRGB(120, 255, 140) or Color3.fromRGB(80, 160, 255)
		moveBanner.Text = label
		moveBanner.Visible = true
		if stepper then
			stepper:Disconnect()
		end
		stepper = RunService.RenderStepped:Connect(function()
			local camera = workspace.CurrentCamera
			local mouse = UserInputService:GetMouseLocation()
			local ray = camera:ViewportPointToRay(mouse.X, mouse.Y)
			local params = RaycastParams.new()
			params.FilterType = Enum.RaycastFilterType.Exclude
			params.FilterDescendantsInstances = { player.Character, ghost }
			local result = workspace:Raycast(ray.Origin, ray.Direction * 1500, params)
			if result then
				spot = Vector3.new(result.Position.X, 0, result.Position.Z)
				ghost.CFrame = CFrame.new(Vector3.new(spot.X, result.Position.Y + 0.3, spot.Z)) * CFrame.Angles(0, 0, math.rad(90))
				ghost.Transparency = 0.5
			end
		end)
	end
	R.MoveModeRemote.OnClientEvent:Connect(function(id, radius)
		startMode(id, radius, "Click where to put your " .. (Config.BuildingNames[id] or id) .. "  •  Right-click: cancel")
	end)
	R.DecorRemote = remote("Decor")
	R.StartDecorPlace = function(id)
		local info = Config.Decorations[id]
		startMode(id, info.Radius, "Click to place " .. info.Name .. " (☢ " .. Config.Format(info.Uranium) .. ")  •  R: turn  •  Right-click: done", true)
	end
	UserInputService.InputBegan:Connect(function(input, processed)
		if not moving or processed then
			return
		end
		if input.KeyCode == Enum.KeyCode.Escape or input.UserInputType == Enum.UserInputType.MouseButton2 then
			stopMoving()
		elseif moving.Decor and input.KeyCode == Enum.KeyCode.R then
			decorRotation = (decorRotation + 45) % 360
			toast("Turned to " .. decorRotation .. "°", 1)
		elseif moving.Decor and (input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch) and spot then
			-- keep placing until right-click / Esc
			local ok, message = R.DecorRemote:InvokeServer("Place", moving.Id, spot, decorRotation)
			toast(message or (ok and "Placed!" or "Can't put it there."), 1.5)
			if ok and (state.Uranium or 0) < Config.Decorations[moving.Id].Uranium then
				stopMoving()
			end
		elseif (input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch) and spot then
			local id = moving.Id
			local ok, message = R.MoveBuildingRemote:InvokeServer(id, spot)
			if ok then
				toast((Config.BuildingNames[id] or id) .. " moved!", 2)
				stopMoving()
			else
				toast(message or "Can't put it there.")
			end
		end
	end)
end

task.spawn(function()
	local firstState, message = R.HelloRemote:InvokeServer()
	if firstState then
		applyState(firstState)
		refreshProgression()
	end
	if message then
		toast(message, 8)
	else
		toast("LAUNCH to pick a target, Q to arm your gun, E at upgrade stations! Try code NUKE.", 6)
	end
end)
