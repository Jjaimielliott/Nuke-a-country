"""Writes the faction arsenal Config.Weapons entries from the approved section R model.

Run:  python tools/gen_weapon_config.py   -> tools/weapon_config_out.lua (pasted into Config.lua
between the FACTION ARSENALS markers). Base (level 0) stats come from tools/combat_sim.py; prices,
slots, ranges and descriptions from the approved plan (WEAPONS_PLAN.md sections 4 and 5.C).
Veydran Config damage = the simulated effective damage / 1.10 (its faction bonus adds the rest).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import combat_sim as cs

# sim name -> id, slot, class, range, cash, extra fields, description
META = {
    "A-22 Laser Pistol": ("AxiomLaserPistol", "Primary", "Hand Cannon", 450, 0, dict(UpgradeBase=15000), "Precise hard-light sidearm. Axiom's free default weapon."),
    "A-71 Particle Rifle": ("AxiomParticleRifle", "Primary", "Auto Rifle", 500, 40000, {}, "Accurate, steady particle rifle."),
    "A-91 Convergence SMG": ("AxiomConvergenceSMG", "Primary", "SMG", 230, 50000, {}, "Controlled close-range SMG."),
    "A-63 Rupture Shotgun": ("AxiomRuptureShotgun", "Special", "Shotgun", 150, 100000, {}, "9-pellet hard-light shotgun."),
    "A-150 Coherence Sniper": ("AxiomCoherenceSniper", "Special", "Sniper Rifle", 1600, 200000, {}, "Coherent-beam sniper. Body shots never kill from full health."),
    "A-54 Disruptor": ("AxiomDisruptor", "Special", "Pulse Rifle", 400, 250000, dict(Headshot=1), "Energy pulses with a small blast."),
    "A-180 Annihilator RPG": ("AxiomAnnihilator", "Heavy", "Rocket Launcher", 900, 1250000, dict(Headshot=1), "Twin hard-light rockets, huge blast."),
    "A-80 Solstice Blade": ("AxiomSolsticeBlade", "Melee", "Hard-Light Blade", 12, 1000000, dict(Lunge=29), "Hard-light blade: hits everything in a short cone, lunges forward."),
    "HU-6 Sidearm": ("HumanM6CSidearm", "Primary", "Hand Cannon", 450, 0, dict(UpgradeBase=15000), "Semi-auto service pistol. Terran's free default weapon."),
    "HU-7 SMG": ("HumanM7SMG", "Primary", "SMG", 240, 50000, {}, "Compact SMG with a deep magazine."),
    "HU-MASC Battle Rifle": ("HumanMASCBattleRifle", "Primary", "Pulse Rifle", 550, 40000, {}, "3-round burst, accurate at range. Magazine counts bursts."),
    "HU-90 Shotgun": ("HumanM90Shotgun", "Special", "Shotgun", 160, 100000, {}, "10-pellet pump shotgun."),
    "HU-99 Anti-Materiel Rifle": ("HumanSRS99Sniper", "Special", "Sniper Rifle", 1700, 200000, {}, "Heavy anti-materiel sniper. Body shots never kill from full health."),
    "HU-39 Squad LMG": ("HumanM739LMG", "Heavy", "Machine Gun", 450, 250000, {}, "Belt-fed LMG, the steadiest long-range fire."),
    "HU-16 Grenade Launcher": ("HumanM16GrenadeLauncher", "Special", "Grenade Launcher", 500, 250000, {}, "Drum of grenades (14-stud blast). Players take 60% as splash."),
    "HU-41 Rocket Launcher": ("HumanM41RocketLauncher", "Heavy", "Rocket Launcher", 900, 1250000, {}, "Twin-tube rocket launcher (26-stud blast)."),
    "Rupture SMG": ("KetharRuptureSMG", "Primary", "SMG", 220, 50000, {}, "Hard-hitting, wild SMG."),
    "Dominion Repeater": ("KetharDominionRepeater", "Primary", "Auto Rifle", 450, 40000, {}, "Slow, heavy-calibre auto rifle."),
    "Hellforged Plasma": ("KetharHellforgedPlasma", "Primary", "Hand Cannon", 450, 0, dict(UpgradeBase=15000), "Heavy plasma bolts. Kethar's free default weapon."),
    "Ravager Shotgun": ("KetharRavagerShotgun", "Special", "Shotgun", 140, 100000, {}, "7 jagged slugs; brutal up close."),
    "Bloodspike Sniper": ("KetharBloodspikeSniper", "Special", "Sniper Rifle", 1500, 200000, {}, "Spike-throwing sniper. Body shots never kill from full health."),
    "Scrapfire LMG": ("KetharScrapfireLMG", "Heavy", "Machine Gun", 400, 250000, {}, "Scrap-fed LMG: huge hits, heavy recoil."),
    "Scourge Launcher": ("KetharScourgeLauncher", "Heavy", "Drum Launcher", 600, 1000000, {}, "Drum of bio-charges (12-stud blast)."),
    "Crimson Annihilator": ("KetharCrimsonAnnihilator", "Heavy", "Rocket Launcher", 900, 1250000, {}, "Bigger hit, tighter blast than a rocket."),
    "Energy Mace": ("KetharEnergyMace", "Melee", "Energy Mace", 11, 1000000, dict(Lunge=28), "Heavy swings that hit everything in a short cone."),
    "Plasma Pistol": ("VeydranPlasmaPistol", "Primary", "Hand Cannon", 450, 0, dict(UpgradeBase=15000), "Rapid, precise plasma sidearm. Veydran's free default weapon."),
    "Plasma SMG": ("VeydranPlasmaSMG", "Primary", "SMG", 240, 50000, {}, "Fast-cycling plasma SMG."),
    "Plasma Rifle": ("VeydranPlasmaRifle", "Primary", "Auto Rifle", 480, 40000, {}, "Steady plasma auto rifle; strips shields."),
    "Crystal Rifle": ("VeydranCrystalRifle", "Primary", "Pulse Rifle", 550, 40000, dict(DamageType="Crystal"), "3-shard burst. Magazine counts bursts."),
    "Trace Rifle": ("VeydranTraceRifle", "Special", "Auto Rifle", 600, 250000, {}, "Continuous beam: very fast, pin-point, long range."),
    "Crystal Shotgun": ("VeydranCrystalShotgun", "Special", "Shotgun", 170, 100000, dict(DamageType="Crystal"), "8 crystal shards, tighter spread."),
    "Beam Sniper": ("VeydranBeamSniper", "Special", "Sniper Rifle", 1700, 200000, {}, "Fast-cycling beam sniper. Body shots never kill from full health."),
    "Plasma Launcher": ("VeydranPlasmaLauncher", "Heavy", "Drum Launcher", 700, 1000000, {}, "Plasma orbs (16-stud blast)."),
    "Gravity Hammer": ("VeydranGravityHammer", "Melee", "Gravity Hammer", 13, 1000000, dict(Lunge=22), "Slow, crushing swings with longer reach."),
    "Energy Blade": ("VeydranEnergyBlade", "Melee", "Energy Blade", 11, 1000000, dict(Lunge=40), "Fast cuts and the longest lunge."),
}
# stand-in look (TD meshes) until the faction meshes are in ReplicatedStorage > Models
STAND_IN = {"Primary": "TerranBreach", "Special": "TerranHammer", "Heavy": "TerranBastion", "Melee": "TerranBreacher",
            "Hand Cannon": "TerranVanguard", "SMG": "TerranRaptor", "Sniper Rifle": "TerranLongshot"}
COLOURS = {  # Body, Trim, Dark, Glow, Tracer
    "Terran": ((80, 86, 92), (196, 118, 38), (40, 42, 46), (255, 170, 60), (255, 200, 120)),
    "Kethar": ((70, 40, 36), (170, 40, 30), (30, 22, 20), (255, 70, 40), (255, 110, 70)),
    "Veydran": ((60, 70, 90), (90, 200, 160), (24, 28, 36), (120, 255, 190), (150, 255, 200)),
    "Crystal": ((60, 70, 90), (170, 110, 255), (24, 28, 36), (200, 150, 255), (215, 180, 255)),
    "Axiom": ((210, 214, 220), (60, 200, 255), (40, 44, 52), (90, 220, 255), (150, 235, 255)),
}
ORDER = ["Terran", "Kethar", "Veydran", "Axiom"]
BANNER = {"Terran": "TERRAN DIRECTORATE: Human Union arsenal (Ballistic: accurate, low recoil, big magazines)",
          "Kethar": "KETHAR DOMINION (Scrap: brutal health damage, loose and heavy recoil)",
          "Veydran": "VEYDRAN ASCENDANCY (Plasma: breaks shields, fast cycling; crystal weapons are their own type)",
          "Axiom": "AXIOM COLLECTIVE (Hard-light: versatile, precise, smaller magazines)"}


def num(x):
    s = ("%.4f" % x).rstrip("0").rstrip(".")
    return s


def rgb(c):
    return "rgb(%d, %d, %d)" % c


def main():
    ws = [cs.solve(cs.build(*x)) for x in cs.W]
    out = ["\t-- FACTION ARSENALS (generated by tools/gen_weapon_config.py from the approved section R model,",
           "\t-- 2026-12-12). Each set is exclusive to its faction. Level 0 stats; levels 1-16 are in",
           "\t-- WeaponLevels.lua (tools/weapon_levels.py). Bloom = recoil (section R)."]
    order = {f: [] for f in ORDER}
    for fac in ORDER:
        out.append("\t-- " + BANNER[fac] + " " + "-" * 4)
        for w in ws:
            if w["fac"] != fac:
                continue
            wid, slot, cls, rng, cash, extra, desc = META[w["name"]]
            order[fac].append((slot, wid))
            dmg = w["dmg"] / (1.10 if fac == "Veydran" else 1.0)
            col = COLOURS["Crystal" if extra.get("DamageType") == "Crystal" else fac]
            f = ["Name = %s" % '"%s"' % w["name"], 'Faction = "%s"' % fac, 'Slot = "%s"' % slot, 'Class = "%s"' % cls,
                 'Desc = "%s"' % desc]
            # no TD stand-in (owner, 2026-12-12): a missing model shows the plain block gun instead
            f2 = ["Textured = true"]
            s = ["Damage = %s" % num(round(dmg, 2))]
            if w["melee"]:
                s += ["Pellets = 1", "Spread = 0", "FireRate = %s" % num(w["int"]), "Range = %d" % w["range"], "Melee = true", "Lunge = %d" % extra.get("Lunge", 0)]
            else:
                s += ["Pellets = %d" % w.get("pellets", 1)]
                if w.get("burst"):
                    s += ["Burst = %d" % w["burst"]]
                s += ["Spread = %s" % num(w["spread"]), "Bloom = %s" % num(w["bloom"]), "FireRate = %s" % num(round(w["int"], 3)),
                      "Range = %d" % rng, "Mag = %d" % w["mag"], "ReloadTime = %s" % num(w["reload"])]
                if w.get("splash"):
                    s += ["Splash = %d" % w["splash"]]
            s += ["Cash = %d" % cash]
            if w.get("splash") and "Headshot" not in extra:
                extra = dict(extra, Headshot=1)  # launchers: no headshot bonus (as in the plan's stat tables)
            for k in ("UpgradeBase", "Headshot", "DamageType"):
                if k in extra:
                    v = extra[k]
                    s += ['%s = %s' % (k, ('"%s"' % v) if isinstance(v, str) else v)]
            out.append("\t%s = {" % wid)
            out.append("\t\t" + ", ".join(f) + ",")
            out.append("\t\t" + ", ".join(f2) + ",")
            out.append("\t\t" + ", ".join(s) + ",")
            out.append("\t\tBody = %s, Trim = %s, Dark = %s, Glow = %s, Tracer = %s," % tuple(rgb(c) for c in col))
            out.append("\t},")
    slots = ["Primary", "Special", "Heavy", "Melee"]
    lines = ["Config.WeaponOrder = {",
             "\t-- (2026-12-12: the faction arsenals replace the TD guns, and the owner removed the TD Breacher.",
             "\t-- The old TD guns stay defined below so saves still load, but aren't sold.)"]
    for fac in ORDER:
        ids = [wid for sl in slots for (s2, wid) in order[fac] if s2 == sl]
        lines.append("\t" + ", ".join('"%s"' % i for i in ids) + ", -- " + fac)
    lines.append("}")
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "weapon_config_out.lua")
    open(p, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n\n" + "\n".join(out) + "\n")
    print("wrote", p)


if __name__ == "__main__":
    main()
