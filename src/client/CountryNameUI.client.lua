-- CountryNameUI (LocalScript in StarterPlayer > StarterPlayerScripts)
-- Name your country: type a name, check it, confirm it. Opens once by itself for anyone
-- whose country has no name (after the faction picker is out of the way), and from the
-- NAME YOUR COUNTRY link in the top-left list. The server checks and filters every name;
-- the checks here only explain problems while you type.
-- Kept out of ClientUI, which is at Luau's 200-local limit.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage:WaitForChild("Config"))
local Remotes = ReplicatedStorage:WaitForChild("Remotes")
local StateUpdate = Remotes:WaitForChild("StateUpdate")
local CountryNameRemote = Remotes:WaitForChild("CountryName")

local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")

local PANEL = Color3.fromRGB(20, 22, 30)
local ROW = Color3.fromRGB(36, 39, 52)
local GOLD = Color3.fromRGB(255, 200, 60)
local GREEN = Color3.fromRGB(110, 255, 120)
local RED = Color3.fromRGB(255, 95, 95)
local GREY = Color3.fromRGB(80, 82, 92)
local SOFT = Color3.fromRGB(200, 200, 210)
local WHITE = Color3.new(1, 1, 1)
local RAW_LIMIT = Config.CountryNameMax + 10 -- typing room for spaces that get tidied away

local own = nil -- state.OwnCountry from the server
local tierText = ""
local firstStateAt = nil
local autoOpened = false
local step = "edit" -- "edit", "busy", "confirm"
local checkedName = nil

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

local function label(props, parent)
	local defaults = { BackgroundTransparency = 1, Font = Enum.Font.GothamBold, TextScaled = true, TextColor3 = WHITE, Text = "" }
	for key, value in pairs(props) do
		defaults[key] = value
	end
	return make("TextLabel", defaults, parent)
end

local function button(props, parent)
	local defaults = { Font = Enum.Font.GothamBlack, TextScaled = true, TextColor3 = PANEL, AutoButtonColor = true, Text = "" }
	for key, value in pairs(props) do
		defaults[key] = value
	end
	local b = make("TextButton", defaults, parent)
	corner(b, 10)
	make("UIPadding", { PaddingTop = UDim.new(0, 8), PaddingBottom = UDim.new(0, 8), PaddingLeft = UDim.new(0, 10), PaddingRight = UDim.new(0, 10) }, b)
	return b
end

---------------------------------------------------------------------------
-- Window
---------------------------------------------------------------------------
local gui = make("ScreenGui", { Name = "CountryNamer", ResetOnSpawn = false, DisplayOrder = 10, Enabled = false }, playerGui)
local window = make("Frame", {
	AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.fromOffset(580, 360),
	BackgroundColor3 = PANEL,
	BackgroundTransparency = 0.04,
}, gui)
corner(window, 16)
make("UIStroke", { Color = GOLD, Thickness = 3, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, window)
local scale = make("UIScale", {}, window)
local function fit()
	local camera = workspace.CurrentCamera
	local size = camera and camera.ViewportSize or Vector2.new(1280, 720)
	scale.Scale = math.clamp(math.min((size.X - 24) / 580, (size.Y - 24) / 360), 0.3, 1)
end
fit()
if workspace.CurrentCamera then
	workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(fit)
end

label({ Position = UDim2.fromOffset(24, 16), Size = UDim2.new(1, -90, 0, 38), Text = "NAME YOUR COUNTRY", TextColor3 = GOLD, Font = Enum.Font.GothamBlack, TextXAlignment = Enum.TextXAlignment.Left }, window)
local subtitle = label({ Position = UDim2.fromOffset(24, 58), Size = UDim2.new(1, -48, 0, 40), Font = Enum.Font.Gotham, TextScaled = false, TextSize = 16, TextWrapped = true, TextColor3 = SOFT, TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Top }, window)
local tierLabel = label({ Position = UDim2.fromOffset(24, 100), Size = UDim2.new(1, -48, 0, 20), Font = Enum.Font.Gotham, TextColor3 = Color3.fromRGB(150, 150, 160), TextXAlignment = Enum.TextXAlignment.Left }, window)

local close = button({ AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -12, 0, 12), Size = UDim2.fromOffset(44, 44), BackgroundColor3 = Color3.fromRGB(210, 45, 45), TextColor3 = WHITE, Text = "X" }, window)

-- edit step
local editFrame = make("Frame", { Position = UDim2.fromOffset(0, 130), Size = UDim2.new(1, 0, 1, -130), BackgroundTransparency = 1 }, window)
local box = make("TextBox", {
	Position = UDim2.fromOffset(24, 0),
	Size = UDim2.new(1, -48, 0, 56),
	BackgroundColor3 = ROW,
	ClearTextOnFocus = false,
	Font = Enum.Font.GothamBold,
	TextSize = 28,
	TextColor3 = WHITE,
	PlaceholderText = "e.g. New Avalon",
	PlaceholderColor3 = Color3.fromRGB(120, 120, 130),
	Text = "",
	TextXAlignment = Enum.TextXAlignment.Left,
}, editFrame)
corner(box, 10)
make("UIPadding", { PaddingLeft = UDim.new(0, 14), PaddingRight = UDim.new(0, 70) }, box)
local counter = label({ AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -34, 0, 28), Size = UDim2.fromOffset(64, 26), TextColor3 = SOFT, TextXAlignment = Enum.TextXAlignment.Right }, editFrame)
local hint = label({ Position = UDim2.fromOffset(24, 64), Size = UDim2.new(1, -48, 0, 40), Font = Enum.Font.Gotham, TextScaled = false, TextSize = 15, TextWrapped = true, TextColor3 = SOFT, TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Top }, editFrame)
local checkButton = button({ AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -24, 1, -20), Size = UDim2.fromOffset(240, 56), BackgroundColor3 = GREY, Text = "CHECK NAME" }, editFrame)

-- confirm step
local confirmFrame = make("Frame", { Position = UDim2.fromOffset(0, 130), Size = UDim2.new(1, 0, 1, -130), BackgroundTransparency = 1, Visible = false }, window)
local confirmText = label({ Position = UDim2.fromOffset(24, 0), Size = UDim2.new(1, -48, 0, 56), Font = Enum.Font.GothamBlack, TextColor3 = GOLD }, confirmFrame)
label({ Position = UDim2.fromOffset(24, 62), Size = UDim2.new(1, -48, 0, 40), Font = Enum.Font.Gotham, TextScaled = false, TextSize = 15, TextWrapped = true, TextColor3 = SOFT, Text = "Everyone will see this name above your island, in target lists and on leaderboards. You can only name your country once." }, confirmFrame)
local backButton = button({ AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 24, 1, -20), Size = UDim2.fromOffset(160, 56), BackgroundColor3 = GREY, TextColor3 = WHITE, Text = "BACK" }, confirmFrame)
local confirmButton = button({ AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -24, 1, -20), Size = UDim2.fromOffset(260, 56), BackgroundColor3 = GREEN, Text = "CONFIRM NAME" }, confirmFrame)

---------------------------------------------------------------------------
-- Logic
---------------------------------------------------------------------------
local function setHint(text, color)
	hint.Text = text or ""
	hint.TextColor3 = color or SOFT
end

-- live counter + format help (the server checks again, and filters)
local function onTyped()
	if #box.Text > RAW_LIMIT then
		box.Text = box.Text:sub(1, RAW_LIMIT)
		return -- changing Text fires this again
	end
	local name, problem = Config.CleanCountryName(box.Text)
	counter.Text = #name .. "/" .. Config.CountryNameMax
	counter.TextColor3 = (#name < Config.CountryNameMin or #name > Config.CountryNameMax) and RED or GREEN
	if step == "edit" then
		local empty = #name == 0
		setHint(empty and "" or problem, problem and RED or SOFT)
		checkButton.BackgroundColor3 = (problem or empty) and GREY or GREEN
	end
end
box:GetPropertyChangedSignal("Text"):Connect(onTyped)

local function showStep(name)
	step = name
	editFrame.Visible = name ~= "confirm"
	confirmFrame.Visible = name == "confirm"
	box.TextEditable = name == "edit"
	checkButton.Text = name == "busy" and "CHECKING..." or "CHECK NAME"
	confirmButton.Text = name == "busy" and "SAVING..." or "CONFIRM NAME"
	if name == "edit" then
		onTyped()
	end
end

local function refreshText()
	if own and own.Rejected then
		subtitle.Text = "Your country's name didn't pass Roblox's text filter, so it's hidden. Choose a new name (free)."
	else
		subtitle.Text = "Every nation needs a name. Choose carefully: you can only name your country once."
	end
	tierLabel.Text = tierText
end

local function open()
	refreshText()
	showStep("edit")
	gui.Enabled = true
end

close.Activated:Connect(function()
	if step ~= "busy" then
		gui.Enabled = false
	end
end)

local function ask(action, text)
	local ok, result, message = pcall(function()
		return CountryNameRemote:InvokeServer(action, text)
	end)
	if not ok then
		return false, "Couldn't reach the server. Try again."
	end
	return result, message
end

checkButton.Activated:Connect(function()
	if step ~= "edit" then
		return
	end
	local name, problem = Config.CleanCountryName(box.Text)
	if problem then
		setHint(problem, RED)
		return
	end
	showStep("busy")
	local ok, result = ask("Check", name)
	if ok then
		checkedName = result -- the server's tidied version
		confirmText.Text = "Name your country \"" .. tostring(result) .. "\"?"
		showStep("confirm")
	else
		showStep("edit")
		setHint(result, RED)
	end
end)

backButton.Activated:Connect(function()
	if step == "confirm" then
		showStep("edit")
	end
end)

confirmButton.Activated:Connect(function()
	if step ~= "confirm" or not checkedName then
		return
	end
	local name = checkedName
	showStep("busy")
	editFrame.Visible, confirmFrame.Visible = false, true
	local ok, message = ask("Set", name)
	if ok then
		confirmText.Text = tostring(message or ("Welcome to " .. name .. "!"))
		confirmText.TextColor3 = GREEN
		backButton.Visible, confirmButton.Visible = false, false
		task.delay(2.5, function()
			gui.Enabled = false
			confirmText.TextColor3 = GOLD
			backButton.Visible, confirmButton.Visible = true, true
			showStep("edit")
		end)
	else
		showStep("edit")
		setHint(message, RED)
	end
end)

---------------------------------------------------------------------------
-- HUD link (top-left list, under the faction link)
---------------------------------------------------------------------------
local link = nil
local function updateLink()
	if link then
		link.Visible = own ~= nil and own.CanName == true
	end
end

task.spawn(function()
	local hud = playerGui:WaitForChild("NukeHUD", 30)
	local side = hud and hud:WaitForChild("SideLinks", 30)
	if not side then
		return
	end
	link = make("TextButton", {
		Name = "CountryNameLink",
		LayoutOrder = 10,
		Size = UDim2.fromOffset(220, 30),
		BackgroundTransparency = 1,
		BackgroundColor3 = GOLD, -- ClientUI's HUD restyle reads this as the text colour
		Font = Enum.Font.GothamBlack,
		TextScaled = true,
		TextStrokeTransparency = 0.2,
		TextXAlignment = Enum.TextXAlignment.Left,
		TextColor3 = GOLD,
		Text = "🏳 NAME YOUR COUNTRY",
		Visible = false,
	}, side)
	make("UIPadding", { PaddingTop = UDim.new(0, 7), PaddingBottom = UDim.new(0, 7), PaddingLeft = UDim.new(0, 7), PaddingRight = UDim.new(0, 7) }, link)
	link.Activated:Connect(function()
		if gui.Enabled then
			if step ~= "busy" then
				gui.Enabled = false
			end
		elseif own and own.CanName then
			open()
		end
	end)
	updateLink()
end)

---------------------------------------------------------------------------
-- State from the server (every second)
---------------------------------------------------------------------------
StateUpdate.OnClientEvent:Connect(function(state)
	if type(state) ~= "table" or type(state.OwnCountry) ~= "table" then
		return
	end
	own = state.OwnCountry
	tierText = string.format("Country tier %d: %s", tonumber(state.CountryLevel) or 1, tostring(state.CountryName or ""))
	firstStateAt = firstStateAt or os.clock()
	updateLink()
	if gui.Enabled and step ~= "busy" then
		refreshText()
		if not own.CanName then
			gui.Enabled = false -- named (maybe from another device): nothing to do here
		end
	end
	-- open once per session for an unnamed country: after the faction picker is done
	-- (it opens first), never mid-fight
	if not autoOpened and own.CanName and os.clock() - firstStateAt >= 5 and player:GetAttribute("Combat") == nil then
		local picker = playerGui:FindFirstChild("FactionPicker")
		if not (picker and picker.Enabled) then
			autoOpened = true
			open()
		end
	end
end)

showStep("edit")
