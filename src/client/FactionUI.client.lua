-- FactionUI (LocalScript in StarterPlayer > StarterPlayerScripts)
-- The faction picker: four cards, pick one, confirm. Opens once by itself for anyone
-- who hasn't chosen yet (new and existing players), and from the FACTION link in the
-- top-left list any time. It only asks the server; the server decides.
-- Kept out of ClientUI, which is at Luau's 200-local limit.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local STUDIO_SWITCH = false -- testing: Studio or the game's owner may switch faction (set below)

local Factions = require(ReplicatedStorage:WaitForChild("Factions"))
local Remotes = ReplicatedStorage:WaitForChild("Remotes")
local StateUpdate = Remotes:WaitForChild("StateUpdate")
local FactionRemote = Remotes:WaitForChild("Faction")

local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")

local PANEL = Color3.fromRGB(20, 22, 30)
local ROW = Color3.fromRGB(36, 39, 52)
local GOLD = Color3.fromRGB(255, 200, 60)
local GREEN = Color3.fromRGB(110, 255, 120)
local RED = Color3.fromRGB(255, 95, 95)
local GREY = Color3.fromRGB(80, 82, 92)
local WHITE = Color3.new(1, 1, 1)

local current = Factions.None -- the server's word on our faction
local known = false -- had a state with faction info yet
local pending = nil -- card picked but not confirmed
local busy = false
local autoOpened = false

task.spawn(function()
	STUDIO_SWITCH = Factions.CanTestSwitch(player)
end)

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

local function stroke(parent, color, thickness)
	return make("UIStroke", { Color = color, Thickness = thickness or 2, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, parent)
end

local function label(props, parent)
	local defaults = { BackgroundTransparency = 1, Font = Enum.Font.GothamBold, TextScaled = true, TextColor3 = WHITE, Text = "" }
	for key, value in pairs(props) do
		defaults[key] = value
	end
	return make("TextLabel", defaults, parent)
end

---------------------------------------------------------------------------
-- Window
---------------------------------------------------------------------------
local gui = make("ScreenGui", { Name = "FactionPicker", ResetOnSpawn = false, DisplayOrder = 10, Enabled = false }, playerGui)
local window = make("Frame", {
	AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.fromScale(0.5, 0.52),
	Size = UDim2.fromOffset(860, 520),
	BackgroundColor3 = PANEL,
	BackgroundTransparency = 0.04,
}, gui)
corner(window, 16)
stroke(window, GOLD, 3)
local scale = make("UIScale", {}, window)
local function fit()
	local camera = workspace.CurrentCamera
	local size = camera and camera.ViewportSize or Vector2.new(1280, 720)
	scale.Scale = math.clamp(math.min((size.X - 24) / 860, (size.Y - 24) / 520), 0.3, 1)
end
fit()
workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(fit)
if workspace.CurrentCamera then
	workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(fit)
end

label({ Position = UDim2.fromOffset(24, 14), Size = UDim2.new(1, -100, 0, 40), Text = "CHOOSE YOUR FACTION", TextColor3 = GOLD, Font = Enum.Font.GothamBlack, TextXAlignment = Enum.TextXAlignment.Left }, window)
local subtitle = label({ Position = UDim2.fromOffset(24, 54), Size = UDim2.new(1, -100, 0, 22), TextColor3 = Color3.fromRGB(200, 200, 210), TextXAlignment = Enum.TextXAlignment.Left, Font = Enum.Font.Gotham }, window)

local close = make("TextButton", {
	AnchorPoint = Vector2.new(1, 0),
	Position = UDim2.new(1, -12, 0, 12),
	Size = UDim2.fromOffset(44, 44),
	BackgroundColor3 = Color3.fromRGB(210, 45, 45),
	Font = Enum.Font.GothamBlack,
	TextScaled = true,
	TextColor3 = WHITE,
	Text = "X",
}, window)
corner(close, 10)

local cardsFrame = make("Frame", { Position = UDim2.fromOffset(20, 88), Size = UDim2.new(1, -40, 0, 340), BackgroundTransparency = 1 }, window)
make("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 12), SortOrder = Enum.SortOrder.LayoutOrder }, cardsFrame)

local status = label({ Position = UDim2.new(0, 24, 1, -78), Size = UDim2.new(1, -330, 0, 24), Font = Enum.Font.Gotham, TextColor3 = Color3.fromRGB(200, 200, 210), TextXAlignment = Enum.TextXAlignment.Left }, window)
label({ Position = UDim2.new(0, 24, 1, -50), Size = UDim2.new(1, -330, 0, 20), Font = Enum.Font.Gotham, TextColor3 = Color3.fromRGB(150, 150, 160), TextXAlignment = Enum.TextXAlignment.Left, Text = "Choose carefully: switching factions isn't available yet. Your progress is never reset." }, window)

local confirm = make("TextButton", {
	AnchorPoint = Vector2.new(1, 1),
	Position = UDim2.new(1, -20, 1, -18),
	Size = UDim2.fromOffset(290, 58),
	BackgroundColor3 = GREY,
	Font = Enum.Font.GothamBlack,
	TextScaled = true,
	TextColor3 = PANEL,
	Text = "PICK A FACTION",
}, window)
corner(confirm, 12)
make("UIPadding", { PaddingTop = UDim.new(0, 8), PaddingBottom = UDim.new(0, 8), PaddingLeft = UDim.new(0, 10), PaddingRight = UDim.new(0, 10) }, confirm)

---------------------------------------------------------------------------
-- Cards
---------------------------------------------------------------------------
local cards = {} -- [id] = { Frame, Stroke, Badge }

for order, id in ipairs(Factions.Order) do
	local faction = Factions.List[id]
	local colors = faction.Colors
	local card = make("TextButton", {
		LayoutOrder = order,
		Size = UDim2.new(0.25, -9, 1, 0),
		BackgroundColor3 = ROW,
		AutoButtonColor = true,
		Text = "",
	}, cardsFrame)
	corner(card, 12)
	local outline = stroke(card, colors.Secondary, 2)
	-- colour band: primary, secondary and glow so each identity reads at a glance
	local band = make("Frame", { Size = UDim2.new(1, 0, 0, 54), BackgroundColor3 = colors.Primary, BorderSizePixel = 0 }, card)
	corner(band, 12)
	make("UIGradient", { Color = ColorSequence.new(colors.Primary, colors.Secondary), Rotation = 20 }, band)
	make("Frame", { Position = UDim2.new(0, 0, 0, 52), Size = UDim2.new(1, 0, 0, 4), BackgroundColor3 = colors.Glow, BorderSizePixel = 0 }, card)
	label({ Position = UDim2.fromOffset(10, 6), Size = UDim2.new(1, -20, 0, 26), Text = faction.Name, Font = Enum.Font.GothamBlack, TextStrokeTransparency = 0.3 }, band)
	label({ Position = UDim2.fromOffset(10, 32), Size = UDim2.new(1, -20, 0, 16), Text = faction.Tagline, Font = Enum.Font.Gotham, TextColor3 = colors.Glow, TextStrokeTransparency = 0.5 }, band)
	label({
		Position = UDim2.fromOffset(10, 64),
		Size = UDim2.new(1, -20, 0, 76),
		Text = faction.Desc,
		Font = Enum.Font.Gotham,
		TextScaled = false,
		TextSize = 13,
		TextWrapped = true,
		TextColor3 = Color3.fromRGB(215, 215, 225),
		TextXAlignment = Enum.TextXAlignment.Left,
		TextYAlignment = Enum.TextYAlignment.Top,
	}, card)
	label({ Position = UDim2.fromOffset(10, 142), Size = UDim2.new(1, -20, 0, 18), Text = "BONUSES", TextColor3 = GOLD, TextXAlignment = Enum.TextXAlignment.Left }, card)
	for i, bonus in ipairs(faction.Bonuses) do
		local y = 162 + (i - 1) * 44
		label({
			Position = UDim2.fromOffset(10, y),
			Size = UDim2.new(1, -20, 0, 16),
			Text = (bonus.Good and "▲ " or "▼ ") .. bonus.Text,
			Font = Enum.Font.GothamBold,
			TextScaled = false,
			TextSize = 13,
			TextWrapped = true,
			TextColor3 = bonus.Good and GREEN or RED,
			TextXAlignment = Enum.TextXAlignment.Left,
		}, card)
		-- what it does in game (bonus.Text is the faction's flavour name for it)
		label({
			Position = UDim2.fromOffset(22, y + 17),
			Size = UDim2.new(1, -32, 0, 26),
			Text = bonus.Effect or "",
			Font = Enum.Font.Gotham,
			TextScaled = false,
			TextSize = 11,
			TextWrapped = true,
			TextColor3 = Color3.fromRGB(185, 185, 195),
			TextXAlignment = Enum.TextXAlignment.Left,
			TextYAlignment = Enum.TextYAlignment.Top,
		}, card)
	end
	label({ Position = UDim2.fromOffset(10, 254), Size = UDim2.new(1, -20, 0, 18), Text = "SIGNATURE WEAPON", TextColor3 = GOLD, TextXAlignment = Enum.TextXAlignment.Left }, card)
	label({ Position = UDim2.fromOffset(10, 272), Size = UDim2.new(1, -20, 0, 18), Text = faction.SignatureWeapon.Name, TextColor3 = colors.Glow, TextXAlignment = Enum.TextXAlignment.Left }, card)
	label({ Position = UDim2.fromOffset(10, 291), Size = UDim2.new(1, -20, 0, 14), Text = faction.SignatureWeapon.Status == "Live" and "Members only: Shop > WEAPONS" or "coming in a future update", Font = Enum.Font.Gotham, TextColor3 = Color3.fromRGB(140, 140, 150), TextXAlignment = Enum.TextXAlignment.Left }, card)
	local badge = label({ AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -8), Size = UDim2.new(1, -20, 0, 24), Text = "", Font = Enum.Font.GothamBlack, TextColor3 = colors.Glow }, card)
	cards[id] = { Frame = card, Stroke = outline, Badge = badge, Colors = colors }

	card.Activated:Connect(function()
		if (current ~= Factions.None and not STUDIO_SWITCH) or busy or id == current then
			return
		end
		pending = id
		status.Text = ""
		-- redraw (defined below)
		gui:SetAttribute("Redraw", os.clock())
	end)
end

local function redraw()
	local chosen = current ~= Factions.None
	for id, card in pairs(cards) do
		local mine = id == current
		local picked = id == pending and id ~= current
		card.Stroke.Color = (mine or picked) and card.Colors.Glow or card.Colors.Secondary
		card.Stroke.Thickness = (mine or picked) and 4 or 2
		card.Frame.BackgroundColor3 = (mine or picked) and Color3.fromRGB(48, 52, 70) or ROW
		card.Badge.Text = mine and "★ YOUR FACTION" or (picked and "SELECTED" or "")
		card.Frame.AutoButtonColor = not chosen or STUDIO_SWITCH
	end
	local faction = Factions.Get(current)
	if chosen and faction and pending and pending ~= current and Factions.Get(pending) then
		subtitle.Text = "Studio test: switch from the " .. faction.Name .. "?"
		confirm.Text = busy and "SWITCHING..." or ("SWITCH TO " .. string.upper(Factions.List[pending].Name))
		confirm.BackgroundColor3 = busy and GREY or GREEN
	elseif chosen and faction then
		subtitle.Text = "You belong to the " .. faction.Name .. "."
		confirm.Text = "MEMBER"
		confirm.BackgroundColor3 = GREY
	elseif pending and Factions.Get(pending) then
		subtitle.Text = "Your faction shapes your empire. Pick one, then confirm."
		confirm.Text = busy and "JOINING..." or ("JOIN " .. string.upper(Factions.List[pending].Name))
		confirm.BackgroundColor3 = busy and GREY or GREEN
	else
		subtitle.Text = "Your faction shapes your empire. Pick one, then confirm."
		confirm.Text = "PICK A FACTION"
		confirm.BackgroundColor3 = GREY
	end
end
gui:GetAttributeChangedSignal("Redraw"):Connect(redraw)

local function open()
	redraw()
	gui.Enabled = true
end

close.Activated:Connect(function()
	gui.Enabled = false
end)

confirm.Activated:Connect(function()
	if busy or not pending or pending == current or (current ~= Factions.None and not STUDIO_SWITCH) then
		return
	end
	busy = true
	redraw()
	-- remember the choice: while we wait, the server's state update can arrive first
	-- and clear `pending`
	local choice = pending
	local ok, result, message = pcall(function()
		return FactionRemote:InvokeServer("Select", choice)
	end)
	busy = false
	if ok and result then
		status.TextColor3 = GREEN
		status.Text = message or "Faction joined!"
		current = choice
		pending = nil
		redraw()
		task.delay(2, function()
			gui.Enabled = false
		end)
	else
		status.TextColor3 = RED
		status.Text = (ok and message) or "Couldn't reach the server. Try again."
		redraw()
	end
end)

---------------------------------------------------------------------------
-- HUD link (joins the list of links in the top-left)
---------------------------------------------------------------------------
local link = nil
local function updateLink()
	if not link then
		return
	end
	local faction = Factions.Get(current)
	local color = faction and faction.Colors.Glow or GOLD
	link.Text = faction and ("⚑ " .. string.upper(faction.Name)) or "⚑ CHOOSE FACTION"
	link.TextColor3 = color
	link.BackgroundColor3 = color -- ClientUI's HUD restyle reads this as the text colour
	link.Visible = known
end

task.spawn(function()
	local hud = playerGui:WaitForChild("NukeHUD", 30)
	local side = hud and hud:WaitForChild("SideLinks", 30)
	if not side then
		return -- no HUD: the picker still opens by itself
	end
	link = make("TextButton", {
		Name = "FactionLink",
		LayoutOrder = 9,
		Size = UDim2.fromOffset(220, 30),
		BackgroundTransparency = 1,
		Font = Enum.Font.GothamBlack,
		TextScaled = true,
		TextStrokeTransparency = 0.2,
		TextXAlignment = Enum.TextXAlignment.Left,
		Text = "",
		Visible = false,
	}, side)
	make("UIPadding", { PaddingTop = UDim.new(0, 7), PaddingBottom = UDim.new(0, 7), PaddingLeft = UDim.new(0, 7), PaddingRight = UDim.new(0, 7) }, link)
	link.Activated:Connect(function()
		if gui.Enabled then
			gui.Enabled = false
		else
			open()
		end
	end)
	updateLink()
end)

---------------------------------------------------------------------------
-- State from the server (sent every second by GameServer)
---------------------------------------------------------------------------
StateUpdate.OnClientEvent:Connect(function(state)
	local info = type(state) == "table" and state.Faction
	if type(info) ~= "table" then
		return
	end
	known = true
	local id = Factions.Normalize(info.Id)
	if id ~= current then
		current = id
		if current ~= Factions.None then
			pending = nil
		end
		if gui.Enabled then
			redraw()
		end
	end
	updateLink()
	-- open once per session for anyone without a faction, when they're not mid-fight
	if not autoOpened and current == Factions.None and player:GetAttribute("Combat") == nil then
		autoOpened = true
		task.delay(2.5, function()
			if current == Factions.None and player:GetAttribute("Combat") == nil then
				open()
			end
		end)
	end
end)
