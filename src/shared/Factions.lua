-- Factions (ModuleScript in ReplicatedStorage)
-- Every faction name, colour, bonus and signature weapon lives here, and nowhere else.
-- Shared with the client for display only: the server (FactionService) decides who is in
-- which faction and applies the bonuses.

local Factions = {}

Factions.None = "" -- saved FactionId for a player who hasn't picked yet (no bonuses)
Factions.Order = { "Veydran", "Terran", "ZhaKari", "Axiom" }

---------------------------------------------------------------------------
-- Bonus stats. Each faction bonus names one of these.
-- Active = false: the stat has no game system yet (or hasn't been approved), so
-- Factions.Modifier ignores it and returns 1. Turn one on only once the system it
-- names exists and reads Factions.Modifier, or the bonus does nothing.
-- System: which existing system it would plug into (nil = needs a future system).
---------------------------------------------------------------------------
Factions.Stats = {
	EnergyProduction = { Name = "Energy production", System = "Reactor cash per second", Active = false },
	ConventionalManufacturing = { Name = "Conventional manufacturing", System = nil, Active = false },
	MilitaryManufacturingCost = { Name = "Military manufacturing cost", System = "Weapon / armour purchases", Active = false },
	ResearchTime = { Name = "Research time", System = nil, Active = false },
	BiologicalProduction = { Name = "Biological production", System = nil, Active = false },
	AdvancedResearchCost = { Name = "Advanced research cost", System = "Nuke Skill Tree costs", Active = false },
	AutomatedProduction = { Name = "Automated production", System = nil, Active = false },
	BuildingCost = { Name = "Building cost", System = "Building upgrade pads", Active = false },
}

local function rgb(r, g, b)
	return Color3.fromRGB(r, g, b)
end

-- Value is added to a multiplier of 1: +0.10 = 10% more, -0.10 = 10% less.
-- Positive = good for the player on production stats; on cost/time stats a
-- positive value is a drawback (Good = false marks it red in the UI).
Factions.List = {
	Veydran = {
		Id = "Veydran",
		Name = "Veydran Ascendancy",
		Tagline = "Advanced alien civilisation",
		Desc = "Organic, curved architecture of violet metal, powered by glowing cyan plasma and energy tech.",
		Colors = { Primary = rgb(112, 58, 178), Secondary = rgb(176, 136, 226), Glow = rgb(70, 225, 255) },
		Bonuses = {
			{ Stat = "EnergyProduction", Value = 0.10, Good = true, Text = "+10% energy production" },
			{ Stat = "ConventionalManufacturing", Value = 0.10, Good = true, Text = "+10% conventional manufacturing" },
		},
		SignatureWeapon = { Id = "VortexPlasmaCannon", Name = "Vortex Plasma Cannon", Status = "Concept" },
	},
	Terran = {
		Id = "Terran",
		Name = "Terran Directorate",
		Tagline = "Human military civilisation",
		Desc = "Industrial, angular warships in heavy grey armour. Built for war, built to last.",
		Colors = { Primary = rgb(112, 118, 126), Secondary = rgb(62, 66, 72), Glow = rgb(255, 160, 60) },
		Bonuses = {
			{ Stat = "MilitaryManufacturingCost", Value = -0.10, Good = true, Text = "10% cheaper military manufacturing" },
			{ Stat = "ResearchTime", Value = 0.10, Good = false, Text = "Research takes 10% longer" },
		},
		SignatureWeapon = { Id = "AegisRailgun", Name = "Aegis Railgun", Status = "Concept" },
	},
	ZhaKari = {
		Id = "ZhaKari",
		Name = "Zha'Kari Swarm",
		Tagline = "Aggressive alien swarm",
		Desc = "Biomechanical hives of black chitin and dark crimson, growing corrosive bio-weapons.",
		Colors = { Primary = rgb(28, 20, 24), Secondary = rgb(130, 20, 34), Glow = rgb(225, 45, 60) },
		Bonuses = {
			{ Stat = "BiologicalProduction", Value = 0.10, Good = true, Text = "+10% biological production" },
			{ Stat = "AdvancedResearchCost", Value = 0.10, Good = false, Text = "Advanced research costs 10% more" },
		},
		SignatureWeapon = { Id = "BioCorrosiveCannon", Name = "Bio-Corrosive Cannon", Status = "Concept" },
	},
	Axiom = {
		Id = "Axiom",
		Name = "Axiom Collective",
		Tagline = "Advanced robotic civilisation",
		Desc = "White, silver and blue geometric cities run by automated systems and precision engineering.",
		Colors = { Primary = rgb(232, 236, 242), Secondary = rgb(170, 178, 190), Glow = rgb(70, 150, 255) },
		Bonuses = {
			{ Stat = "AutomatedProduction", Value = 0.10, Good = true, Text = "+10% automated production" },
			{ Stat = "BuildingCost", Value = 0.10, Good = false, Text = "Buildings cost 10% more" },
		},
		SignatureWeapon = { Id = "HeliosParticleLance", Name = "Helios Particle Lance", Status = "Concept" },
	},
}

---------------------------------------------------------------------------
-- Future faction switching (NOT live: nothing reads this yet).
-- Save data already records FactionJoinedAt and FactionSwitches so a later
-- release can charge a rising cost and enforce a cooldown without a migration.
---------------------------------------------------------------------------
Factions.Switching = { Enabled = false }

---------------------------------------------------------------------------
-- Helpers (pure: safe on server and client)
---------------------------------------------------------------------------
function Factions.IsValid(id)
	return type(id) == "string" and Factions.List[id] ~= nil
end

function Factions.Get(id)
	return Factions.IsValid(id) and Factions.List[id] or nil
end

-- A saved value that isn't a real faction becomes "unassigned"
function Factions.Normalize(id)
	return Factions.IsValid(id) and id or Factions.None
end

-- Multiplier for one stat: 1 for no faction, an unknown stat or an inactive stat.
-- The single place faction bonuses are calculated; multiply it in once, at the
-- point the stat is used, on top of the existing multipliers.
function Factions.Modifier(factionId, stat)
	local info = Factions.Stats[stat]
	local faction = Factions.Get(factionId)
	if not info or not info.Active or not faction then
		return 1
	end
	local m = 1
	for _, bonus in ipairs(faction.Bonuses) do
		if bonus.Stat == stat then
			m += bonus.Value
		end
	end
	return math.max(m, 0)
end

return Factions
