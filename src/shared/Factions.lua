-- Factions (ModuleScript in ReplicatedStorage)
-- Every faction name, colour, bonus and signature weapon lives here, and nowhere else.
-- Shared with the client for display only: the server (FactionService) decides who is in
-- which faction and applies the bonuses.

local Factions = {}

Factions.None = "" -- saved FactionId for a player who hasn't picked yet (no bonuses)
Factions.Order = { "Veydran", "Terran", "Kethar", "Axiom" }

-- Old saved faction ids -> their replacement. Applied by Normalize, which every save goes
-- through on load (FactionService.SanitizeData), so the migration is automatic and keeps
-- FactionJoinedAt. Never remove an entry: an old id that isn't listed here would be read as
-- "no faction" and wiped. (2026-12-09: Zha'Kari became the NPC enemy; its players -> Kethar.)
Factions.Renames = { ZhaKari = "Kethar" }

---------------------------------------------------------------------------
-- Bonus stats. Each faction bonus names one of these.
-- Active = false switches a stat off everywhere (Factions.Modifier returns 1), e.g. to
-- pull a bonus quickly if it turns out unbalanced. System: what it changes in game,
-- and where Config applies it.
---------------------------------------------------------------------------
Factions.Stats = {
	EnergyProduction = { Name = "Energy production", System = "Reactor cash per second (Config.ReactorPerSecond)", Active = true },
	ConventionalManufacturing = { Name = "Conventional manufacturing", System = "Personal weapon damage (Config.WeaponDamage)", Active = true },
	MilitaryManufacturingCost = { Name = "Military manufacturing cost", System = "Weapon / armour prices and upgrades (Config.WeaponPrice etc.)", Active = true },
	ResearchTime = { Name = "Research time", System = "Every Nuke Skill Tree cost (Config.SkillCost); research is instant, so time becomes cost", Active = true },
	BiologicalProduction = { Name = "Biological production", System = "Soldier / anti-troop turret damage and repair speed (Config.DefenderDamageMultiplier, Config.RepairTimeFor)", Active = true },
	AdvancedResearchCost = { Name = "Advanced research cost", System = "Skill Tree nodes past the root (Config.SkillCost)", Active = true },
	AutomatedProduction = { Name = "Automated production", System = "Air Wing recharge and Auto-Launcher reload (Config.AirWingCooldown, Config.Cooldown)", Active = true },
	BuildingCost = { Name = "Building cost", System = "Building upgrade pads (Config.UpgradeCost)", Active = true },
}

local function rgb(r, g, b)
	return Color3.fromRGB(r, g, b)
end

-- Value is added to a multiplier of 1: +0.10 = 10% more, -0.10 = 10% less.
-- Positive = good for the player on production stats; on cost/time stats a
-- positive value is a drawback (Good = false marks it red in the UI).
-- Effect: what it actually does in game, shown under the bonus in the picker.
Factions.List = {
	Veydran = {
		Id = "Veydran",
		Name = "Veydran Ascendancy",
		Tagline = "Advanced alien civilisation",
		Desc = "Organic, curved architecture of violet metal, powered by glowing cyan plasma and energy tech.",
		Colors = { Primary = rgb(112, 58, 178), Secondary = rgb(176, 136, 226), Glow = rgb(70, 225, 255) },
		Bonuses = {
			{ Stat = "EnergyProduction", Value = 0.10, Good = true, Text = "+10% energy production", Effect = "Reactor makes 10% more cash" },
			{ Stat = "ConventionalManufacturing", Value = 0.10, Good = true, Text = "+10% conventional manufacturing", Effect = "Your weapons deal 10% more damage" },
		},
		SignatureWeapon = { Id = "VortexPlasmaCannon", Name = "Vortex Plasma Cannon", Status = "Planned" }, -- old signature gun removed 2026-12-09; a new one is coming
	},
	Terran = {
		Id = "Terran",
		Name = "Terran Directorate",
		Tagline = "Human military civilisation",
		Desc = "Industrial, angular warships in heavy grey armour. Built for war, built to last.",
		Colors = { Primary = rgb(112, 118, 126), Secondary = rgb(62, 66, 72), Glow = rgb(255, 160, 60) },
		Bonuses = {
			{ Stat = "MilitaryManufacturingCost", Value = -0.10, Good = true, Text = "10% cheaper military manufacturing", Effect = "Weapons and armour cost 10% less" },
			{ Stat = "ResearchTime", Value = 0.10, Good = false, Text = "Research takes 10% longer", Effect = "Skill Tree upgrades cost 10% more" },
		},
		SignatureWeapon = { Id = "AegisRailgun", Name = "Aegis Railgun", Status = "Planned" }, -- old signature gun removed 2026-12-09; a new one is coming
	},
	Kethar = {
		Id = "Kethar",
		Name = "Kethar Dominion",
		Tagline = "Brutal biomechanical warhost",
		Desc = "Black and gunmetal biomechanical war machines, red plasma, crimson crystal rounds and jagged spiked weapons.",
		Colors = { Primary = rgb(52, 54, 60), Secondary = rgb(150, 24, 40), Glow = rgb(255, 52, 52) },
		-- same stats and values Zha'Kari had, so migrated players' gameplay doesn't change
		Bonuses = {
			{ Stat = "BiologicalProduction", Value = 0.10, Good = true, Text = "+10% war-forge output", Effect = "Soldiers and turrets hit 10% harder, repairs 10% faster" },
			{ Stat = "AdvancedResearchCost", Value = 0.10, Good = false, Text = "Advanced research costs 10% more", Effect = "Advanced Skill Tree nodes cost 10% more" },
		},
		SignatureWeapon = { Id = "RavagerShardCannon", Name = "Ravager Shard Cannon", Status = "Planned" },
	},
	Axiom = {
		Id = "Axiom",
		Name = "Axiom Collective",
		Tagline = "Advanced robotic civilisation",
		Desc = "White, silver and blue geometric cities run by automated systems and precision engineering.",
		Colors = { Primary = rgb(232, 236, 242), Secondary = rgb(170, 178, 190), Glow = rgb(70, 150, 255) },
		Bonuses = {
			{ Stat = "AutomatedProduction", Value = 0.10, Good = true, Text = "+10% automated production", Effect = "Air Wing and Auto-Launcher recharge 10% faster" },
			{ Stat = "BuildingCost", Value = 0.10, Good = false, Text = "Buildings cost 10% more", Effect = "Building upgrades cost 10% more" },
		},
		SignatureWeapon = { Id = "HeliosParticleLance", Name = "Helios Particle Lance", Status = "Planned" }, -- old signature gun removed 2026-12-09; a new one is coming
	},
}

---------------------------------------------------------------------------
-- NPC enemy factions: hostile to every player, never selectable (not in Order or List,
-- so IsValid / Select reject them). Data only for now; the invasion system will read it.
---------------------------------------------------------------------------
Factions.Enemies = {
	ZhaKari = {
		Id = "ZhaKari",
		Name = "Zha'Kari Swarm",
		Tagline = "Hostile alien swarm",
		Desc = "Organic biomechanical creatures in dark chitin, with bone spikes, green venom and corrosive energy. They regenerate and attack in swarms.",
		Colors = { Primary = rgb(30, 28, 24), Secondary = rgb(70, 92, 40), Glow = rgb(130, 255, 70) },
		Hostile = true,
		-- planned enemy classes (stats come with the invasion system)
		Units = {
			{ Id = "Grunt", Name = "Zha'Kari Grunt", Role = "Basic infantry" },
			{ Id = "Stalker", Name = "Zha'Kari Stalker", Role = "Fast melee attacker" },
			{ Id = "Spitter", Name = "Zha'Kari Spitter", Role = "Ranged corrosive attacker" },
			{ Id = "Brute", Name = "Zha'Kari Brute", Role = "Heavily armoured unit" },
			{ Id = "Broodkeeper", Name = "Zha'Kari Broodkeeper", Role = "Support: heals and regenerates the swarm" },
			{ Id = "HiveBeast", Name = "Zha'Kari Hive Beast", Role = "Boss" },
		},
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

-- A saved value that isn't a real faction becomes "unassigned" (renamed factions are migrated first)
function Factions.Normalize(id)
	if type(id) == "string" and Factions.Renames[id] then
		id = Factions.Renames[id]
	end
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

-- Testing faction content: may this player switch faction? Only in Studio or for the game's owner
-- (works in Team Test, whose server isn't "Studio"). Real switching (cooldown / cost) isn't designed yet.
-- Can yield (group rank lookup), so call it from a thread that may wait.
function Factions.CanTestSwitch(player)
	if game:GetService("RunService"):IsStudio() then
		return true
	end
	if game.CreatorType == Enum.CreatorType.User then
		return player.UserId == game.CreatorId
	end
	local ok, rank = pcall(player.GetRankInGroup, player, game.CreatorId)
	return ok and rank == 255
end

return Factions
