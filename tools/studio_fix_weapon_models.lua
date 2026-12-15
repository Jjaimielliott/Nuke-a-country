-- Paste ALL of this into Studio's Command Bar (View > Command Bar) and press Enter. Edit mode, not Play.
-- For every weapon in the shop it checks that Weapon_<Id>_Body is inside ReplicatedStorage > Models.
-- Any imported weapon found elsewhere (Workspace etc.) is MOVED (not copied, nothing deleted) into
-- ReplicatedStorage > Models > <Faction>. Ctrl+Z undoes it. Then File > Save.
local RS = game:GetService("ReplicatedStorage")
local CH = game:GetService("ChangeHistoryService")
local Config = require(RS.Config)
local models = RS:FindFirstChild("Models")
if not models then
	models = Instance.new("Folder")
	models.Name = "Models"
	models.Parent = RS
end
local places = { workspace, game:GetService("ServerStorage"), RS, game:GetService("Lighting"), game:GetService("StarterPack") }
local function findAnywhere(name)
	for _, root in ipairs(places) do
		local hit = root:FindFirstChild(name, true)
		if hit and not hit:IsDescendantOf(models) then
			return hit
		end
	end
	return nil
end
CH:SetWaypoint("Before moving weapon models")
local ok, moved, missing = 0, 0, {}
for _, id in ipairs(Config.WeaponOrder) do
	local name = "Weapon_" .. id .. "_Body"
	if models:FindFirstChild(name, true) then
		ok += 1
	else
		local part = findAnywhere(name)
		if part then
			-- move the whole imported model (the top-most Model holding the part, below its service)
			local top = part
			while top.Parent and top.Parent:IsA("Model") do
				top = top.Parent
			end
			local faction = Config.Weapons[id].Faction or "Shared"
			local folder = models:FindFirstChild(faction) or Instance.new("Folder")
			folder.Name = faction
			folder.Parent = models
			print("MOVED", top:GetFullName(), "->", folder:GetFullName())
			top.Parent = folder
			moved += 1
		else
			table.insert(missing, id)
		end
	end
end
CH:SetWaypoint("Moved weapon models")
print(string.format("Weapon models: %d already in place, %d moved, %d not in the game at all", ok, moved, #missing))
for _, id in ipairs(missing) do
	print("  NOT FOUND: Weapon_" .. id .. "_Body  (import blender/faction_meshy/game_import/ALL/" .. id .. "_GAME.fbx)")
end
