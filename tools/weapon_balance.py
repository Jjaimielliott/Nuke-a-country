"""Faction arsenal balance calculator (Terran = Human Union models, Kethar, Veydran; Axiom stat sheet).

Run:  python tools/weapon_balance.py            -> writes tools/weapon_balance_out.md
Same rules as the approved Axiom plan (WEAPONS_PLAN.md section 4):
  - sustained DPS = damage x pellets x burst x mag / (mag x interval + reload); melee = damage / interval
  - Lv 0 = 10-25% above the Terran counterpart's Lv 0
  - Lv 9 (free max) between Terran Lv 9 (x2.08) and Lv 10 (x2.20): target x2.14
  - Lv 16 (premium max) = Terran Lv 20 x 1.05 = x3.57
  - damage steps are % of base damage, added (like the Axiom tables); free steps at Lv 1,4,6,8,
    premium steps at Lv 10,12,15,16; their size is solved so Lv 9 and Lv 16 hit the targets
  - upgrade cost = the game's Config.WeaponUpgradeCost: max(price, 2000) x 0.5 x 1.6^(N-1)
"Terran counterpart" = the current TD gun's stats, kept as the balance baseline even though the
Human Union models replace the TD guns (owner, 2026-12-12).
Faction bonuses (Veydran +10% damage, Terran -10% prices) are left out of the DPS checks; the
Terran price discount is shown in the price table.
Each faction's pistol is free to unlock and the faction default (owner, 2026-12-12); its upgrades
are still priced as a $15K weapon (UpgradeBase), otherwise max(0, 2000) would make them ~7x cheaper.
"""
import math, os

# Terran counterparts, level 0 (Config.lua; mags/reloads from Config.ClassAmmo)
def dps(d):
    if d.get("melee"):
        return d["dmg"] / d["int"]
    shot = d["dmg"] * d.get("pellets", 1) * d.get("burst", 1)
    return shot * d["mag"] / (d["mag"] * d["int"] + d["reload"])

TERRAN = {
    "Breach": dict(dmg=14, int=0.11, mag=32, reload=1.6),
    "Raptor": dict(dmg=8, int=0.06, mag=40, reload=1.4),
    "Vanguard": dict(dmg=46, int=0.55, mag=8, reload=1.8),
    "Hammer": dict(dmg=11, pellets=8, int=0.8, mag=6, reload=2.2),
    "Longshot": dict(dmg=95, int=1.3, mag=5, reload=2.4),
    "Bastion": dict(dmg=160, int=2.2, mag=2, reload=2.8),
    "Breacher": dict(dmg=40, int=0.5, melee=True),
}
T0 = {k: dps(v) for k, v in TERRAN.items()}
LV9, LV10, LV16 = 2.08, 2.20, 3.40 * 1.05
TARGET9 = 2.14

# role -> (cash price, Robux unlock)
PRICE = {
    "handcannon": (0, 149), "rifle": (40000, 199), "smg": (50000, 199), "shotgun": (100000, 299),
    "sniper": (200000, 399), "special": (250000, 399), "lmg": (250000, 399), "heavy": (1000000, 499),
    "rocket": (1250000, 499), "melee": (1000000, 499),
}

UPGRADE_BASE = {"handcannon": 15000}  # free pistols: upgrades priced as a $15K weapon


def upcost(role, n, mod=1.0):
    """the game's Config.WeaponUpgradeCost for the step to level n (UpgradeBase overrides the price)"""
    base = max(UPGRADE_BASE.get(role, PRICE[role][0]), 2000)
    return math.floor(base * 0.5 * 1.6 ** (n - 1) * mod)


# Axiom base stats (section 4 table A), for the all-faction stat sheet only
AXIOM = [
    ("A-22 Laser Pistol", "Primary", "Hand Cannon", dict(dmg=24, int=0.24, mag=15, reload=1.4, range=450, spread=0.006)),
    ("A-71 Particle Rifle", "Primary", "Auto Rifle", dict(dmg=17, int=0.12, mag=36, reload=2.0, range=500, spread=0.01)),
    ("A-91 Convergence SMG", "Primary", "SMG", dict(dmg=11, int=0.075, mag=48, reload=2.0, range=230, spread=0.03)),
    ("A-63 Rupture Shotgun", "Special", "Shotgun", dict(dmg=12, pellets=9, int=0.85, mag=6, reload=2.4, range=150, spread=0.055)),
    ("A-150 Coherence Sniper", "Special", "Sniper Rifle", dict(dmg=120, int=1.45, mag=5, reload=2.8, range=1600, spread=0.0, sniper=True)),
    ("A-54 Disruptor", "Special", "Pulse Rifle", dict(dmg=60, splash=6, int=0.55, mag=12, reload=2.4, range=400, spread=0.008)),
    ("A-180 Annihilator RPG", "Heavy", "Rocket Launcher", dict(dmg=220, splash=26, int=2.5, mag=2, reload=3.4, range=900, spread=0.0)),
    ("A-80 Solstice Blade", "Melee", "Hard-Light Blade", dict(dmg=85, int=0.85, range=12, melee=True)),
]


def accuracy(spread):
    return max(0, min(100, round(100 - spread * 800)))


def ttk(b):
    """time to kill a 100-health player with no armour, body shots, every pellet hitting, no reload"""
    per = b["dmg"] * b.get("pellets", 1)
    if b.get("sniper"):
        per = min(per, 90)  # Coherence Limit: never kills from full health
    if b.get("melee"):
        n = math.ceil(100 / per)
        return (n - 1) * b["int"], n
    burst = b.get("burst", 1)
    shots = math.ceil(100 / per)
    pulls = math.ceil(shots / burst)
    t = (pulls - 1) * b["int"] + (shots - 1 - (pulls - 1) * burst) * 0.07
    return t, shots


# id, display name, faction (game faction id), slot, class, role, counterpart (name, scale), base stats, special text
W = [
    # HUMAN UNION -> Terran faction arsenal (display names renamed away from Halo designations)
    ("HumanM6CSidearm", "HU-6 Sidearm", "Terran", "Primary", "Hand Cannon", "handcannon", ("Vanguard", 1),
     dict(dmg=30, int=0.32, mag=12, reload=1.3, range=450, spread=0.005, recoil=0.3), "Semi-auto service pistol; quick reload."),
    ("HumanM7SMG", "HU-7 SMG", "Terran", "Primary", "SMG", "smg", ("Raptor", 1),
     dict(dmg=9, int=0.06, mag=60, reload=1.6, range=240, spread=0.03, recoil=0.35), "Compact SMG with a 60-round magazine."),
    ("HumanMASCBattleRifle", "HU-MASC Battle Rifle", "Terran", "Primary", "Pulse Rifle", "rifle", ("Breach", 1),
     dict(dmg=17, burst=3, int=0.36, mag=12, reload=1.8, range=550, spread=0.006, recoil=0.4), "3-round burst, accurate at range. Magazine counts bursts."),
    ("HumanM90Shotgun", "HU-90 Shotgun", "Terran", "Special", "Shotgun", "shotgun", ("Hammer", 1),
     dict(dmg=10, pellets=10, int=0.85, mag=8, reload=2.6, range=160, spread=0.06, recoil=0.9), "10-pellet pump shotgun, 8 shells."),
    ("HumanSRS99Sniper", "HU-99 Anti-Materiel Rifle", "Terran", "Special", "Sniper Rifle", "sniper", ("Longshot", 1),
     dict(dmg=125, int=1.5, mag=4, reload=2.2, range=1700, spread=0.0, recoil=0.9, sniper=True), "Heavy anti-materiel sniper. Sniper lethality rules (Coherence Limit) apply."),
    ("HumanM739LMG", "HU-39 Squad LMG", "Terran", "Heavy", "Machine Gun", "lmg", ("Breach", 1),
     dict(dmg=12, int=0.085, mag=100, reload=3.6, range=450, spread=0.025, recoil=0.4), "100-round belt; long reload."),
    ("HumanM16GrenadeLauncher", "HU-16 Grenade Launcher", "Terran", "Special", "Grenade Launcher", "special", ("Bastion", 0.85),
     dict(dmg=65, splash=14, int=0.9, mag=4, reload=2.6, range=500, spread=0.0, recoil=0.9), "4-round drum of grenades (14-stud blast). Players take 60% as splash."),
    ("HumanM41RocketLauncher", "HU-41 Rocket Launcher", "Terran", "Heavy", "Rocket Launcher", "rocket", ("Bastion", 1),
     dict(dmg=190, splash=26, int=2.4, mag=2, reload=3.0, range=900, spread=0.0, recoil=0.9), "Twin-tube rocket launcher (26-stud blast)."),
    # KETHAR DOMINION: brutal, heavy hits, looser spread
    ("KetharRuptureSMG", "Rupture SMG", "Kethar", "Primary", "SMG", "smg", ("Raptor", 1),
     dict(dmg=12, int=0.075, mag=36, reload=1.6, range=220, spread=0.04, recoil=0.4), "Hard-hitting, wild SMG."),
    ("KetharDominionRepeater", "Dominion Repeater", "Kethar", "Primary", "Auto Rifle", "rifle", ("Breach", 1),
     dict(dmg=22, int=0.15, mag=28, reload=1.9, range=450, spread=0.016, recoil=0.45), "Slow, heavy-calibre auto rifle."),
    ("KetharHellforgedPlasma", "Hellforged Plasma", "Kethar", "Primary", "Hand Cannon", "handcannon", ("Vanguard", 1),
     dict(dmg=48, int=0.46, mag=8, reload=1.8, range=450, spread=0.006, recoil=0.5), "Eight heavy plasma bolts per cell."),
    ("KetharRavagerShotgun", "Ravager Shotgun", "Kethar", "Special", "Shotgun", "shotgun", ("Hammer", 1),
     dict(dmg=17, pellets=7, int=0.9, mag=5, reload=2.4, range=140, spread=0.07, recoil=0.9), "7 jagged slugs; brutal up close."),
    ("KetharBloodspikeSniper", "Bloodspike Sniper", "Kethar", "Special", "Sniper Rifle", "sniper", ("Longshot", 1),
     dict(dmg=145, int=1.7, mag=4, reload=2.8, range=1500, spread=0.0, recoil=0.9, sniper=True), "Spike-throwing sniper. Sniper lethality rules apply."),
    ("KetharScrapfireLMG", "Scrapfire LMG", "Kethar", "Heavy", "Machine Gun", "lmg", ("Breach", 1),
     dict(dmg=15, int=0.1, mag=80, reload=3.8, range=400, spread=0.035, recoil=0.45), "Scrap-fed LMG, 80 rounds."),
    ("KetharScourgeLauncher", "Scourge Launcher", "Kethar", "Heavy", "Drum Launcher", "heavy", ("Bastion", 0.9),
     dict(dmg=52, splash=12, int=0.7, mag=6, reload=2.8, range=600, spread=0.0, recoil=0.9), "6-shot drum of bio-charges (12-stud blast)."),
    ("KetharCrimsonAnnihilator", "Crimson Annihilator", "Kethar", "Heavy", "Rocket Launcher", "rocket", ("Bastion", 1),
     dict(dmg=210, splash=22, int=2.8, mag=2, reload=2.8, range=900, spread=0.0, recoil=0.9), "Bigger hit, tighter blast (22 studs) than a rocket."),
    ("KetharEnergyMace", "Energy Mace", "Kethar", "Melee", "Energy Mace", "melee", ("Breacher", 1),
     dict(dmg=70, int=0.75, range=11, lunge=28, melee=True), "Heavy swings that hit everything in a short cone."),
    # VEYDRAN ASCENDANCY: plasma, accurate (faction +10% damage bonus on top)
    ("VeydranPlasmaPistol", "Plasma Pistol", "Veydran", "Primary", "Hand Cannon", "handcannon", ("Vanguard", 1),
     dict(dmg=26, int=0.28, mag=14, reload=1.5, range=450, spread=0.004, recoil=0.3), "Rapid, precise plasma sidearm."),
    ("VeydranPlasmaSMG", "Plasma SMG", "Veydran", "Primary", "SMG", "smg", ("Raptor", 1),
     dict(dmg=10, int=0.07, mag=44, reload=1.5, range=240, spread=0.025, recoil=0.35), "Plasma SMG; tighter than most."),
    ("VeydranPlasmaRifle", "Plasma Rifle", "Veydran", "Primary", "Auto Rifle", "rifle", ("Breach", 1),
     dict(dmg=17, int=0.12, mag=36, reload=1.7, range=480, spread=0.01, recoil=0.35), "Steady plasma auto rifle."),
    ("VeydranCrystalRifle", "Crystal Rifle", "Veydran", "Primary", "Pulse Rifle", "rifle", ("Breach", 1),
     dict(dmg=16, burst=3, int=0.34, mag=14, reload=1.9, range=550, spread=0.006, recoil=0.4), "3-shard burst. Magazine counts bursts."),
    ("VeydranTraceRifle", "Trace Rifle", "Veydran", "Special", "Auto Rifle", "special", ("Breach", 1),
     dict(dmg=6.5, int=0.04, mag=90, reload=2.2, range=600, spread=0.002, recoil=0.15), "Continuous beam: very fast, pin-point, long range."),
    ("VeydranCrystalShotgun", "Crystal Shotgun", "Veydran", "Special", "Shotgun", "shotgun", ("Hammer", 1),
     dict(dmg=13, pellets=8, int=0.85, mag=6, reload=2.3, range=170, spread=0.05, recoil=0.9), "8 crystal shards, tighter spread."),
    ("VeydranBeamSniper", "Beam Sniper", "Veydran", "Special", "Sniper Rifle", "sniper", ("Longshot", 1),
     dict(dmg=115, int=1.3, mag=4, reload=2.4, range=1700, spread=0.0, recoil=0.8, sniper=True), "Fast-cycling beam sniper. Sniper lethality rules apply."),
    ("VeydranPlasmaLauncher", "Plasma Launcher", "Veydran", "Heavy", "Drum Launcher", "heavy", ("Bastion", 1),
     dict(dmg=78, splash=16, int=0.9, mag=4, reload=2.6, range=700, spread=0.0, recoil=0.9), "4 plasma orbs per charge (16-stud blast)."),
    ("VeydranGravityHammer", "Gravity Hammer", "Veydran", "Melee", "Gravity Hammer", "melee", ("Breacher", 1),
     dict(dmg=95, int=1.05, range=13, lunge=22, melee=True), "Slow, crushing swings with longer reach."),
    ("VeydranEnergyBlade", "Energy Blade", "Veydran", "Melee", "Energy Blade", "melee", ("Breacher", 1),
     dict(dmg=55, int=0.6, range=11, lunge=40, melee=True), "Fast cuts and the longest lunge."),
]

DMG_FREE, DMG_PREM = (1, 4, 6, 8), (10, 12, 15, 16)
# faction flavour for upgrade names: (damage, accuracy, capacity, rate, reload, headshot/precision, capstone)
NAMES = {
    "Terran": ("Match-grade rounds", "Stabiliser", "Extended magazine", "Tuned action", "Quick-change kit", "Marksman optic", "CAPSTONE Veteran's edge"),
    "Kethar": ("Serrated rounds", "Clamped barrel", "Scavenged mag", "Blood-forged action", "Raider's grip", "Hunter's eye", "CAPSTONE Dominion's wrath"),
    "Veydran": ("Plasma intensifier", "Focusing lens", "Expanded cell", "Pulse accelerator", "Rapid recharge", "Ascendant sight", "CAPSTONE Ascendancy"),
}
MELEE_NAMES = {
    "Kethar": ("Brutal edge", "Charge stride", "Long haft", "Frenzy", "CAPSTONE Dominion's wrath"),
    "Veydran": ("Field amplifier", "Phase stride", "Extended field", "Harmonic swing", "CAPSTONE Ascendancy"),
}
ROMAN = ["", " II", " III", " IV"]
PREMIUM_DMG = {"Terran": "Armour-piercing rounds", "Kethar": "Hellfire rounds", "Veydran": "Ascendant core"}
PREMIUM_MELEE = {"Kethar": "Molten edge", "Veydran": "Singularity field"}


def level_plan(w):
    """list of 16 (name, benefit, change dict) excluding damage size (filled later)"""
    wid, name, fac, slot, cls, role, cp, b, sp = w
    if b.get("melee"):
        n = MELEE_NAMES[fac]
        L = {1: "D", 2: ("lunge", n[1]), 3: ("range", n[2]), 4: "D", 5: ("rate", n[3]), 6: "D", 7: ("lunge", n[1]),
             8: "D", 9: ("rate", n[3]), 10: "D", 11: ("rate", n[3]), 12: "D", 13: ("range", n[2]), 14: ("lunge", n[1]),
             15: "D", 16: "CAP"}
        return L
    n = NAMES[fac]
    splash = "splash" in b
    L = {1: "D", 2: ("blast" if splash else "spread", n[1]), 3: ("mag", n[2]), 4: "D", 5: ("rate", n[3]), 6: "D",
         7: ("reload", n[4]), 8: "D", 9: ("rate+mag", n[3]), 10: "D", 11: ("rate", n[3]), 12: "D",
         13: ("blast" if splash else ("head" if not b.get("pellets") else "spread+range"), n[1] if splash else n[5]),
         14: ("mag+reload", n[2]), 15: "D", 16: "CAP"}
    return L


def apply(st, kind):
    st = dict(st)
    txt = []
    def mag_up():
        add = max(1, round(st["mag0"] * 0.1))
        st["mag"] += add
        txt.append("+%d capacity" % add)
    for k in kind.split("+"):
        if k == "spread":
            st["spread"] *= 0.85; txt.append("-15% spread")
        elif k == "range":
            if st.get("melee"):
                st["range"] += 1; txt.append("+1 reach")
            else:
                st["range"] *= 1.1; txt.append("+10% range")
        elif k == "blast":
            st["splash"] *= 1.1; txt.append("+10% blast radius")
        elif k == "mag":
            mag_up()
        elif k == "rate":
            st["int"] /= 1.06; txt.append("+6% fire rate" if not st.get("melee") else "+6% swing speed")
        elif k == "reload":
            st["reload"] *= 0.9; txt.append("-10% reload time")
        elif k == "head":
            st["head"] += 0.1 if st.get("sniper") else 0.25
            txt.append("+%.2gx headshot" % (0.1 if st.get("sniper") else 0.25))
            st["spread"] *= 0.9; txt.append("-10% spread")
        elif k == "lunge":
            st["lunge"] *= 1.15; txt.append("+15% lunge")
    return st, ", ".join(txt)


def build(w):
    wid, name, fac, slot, cls, role, (cpn, cps), b, sp = w
    base = dict(b); base.setdefault("pellets", 1); base.setdefault("burst", 1)
    base["head"] = 2.0 if not (base.get("melee") or "splash" in base) else 1.0
    base["mag0"] = base.get("mag", 0)
    t0 = T0[cpn] * cps
    plan = level_plan(w)
    # walk levels with unit damage multiplier tracking: m = 1 + sum(steps)
    def walk(f, p):
        st = dict(base); m = 1.0; rows = []
        for lv in range(1, 17):
            k = plan[lv]
            if k in ("D", "CAP"):
                step = f if lv < 10 else p
                m += step
                ben = "+%d%% damage" % round(step * 100)
                nm = None
                if k == "CAP":
                    st, t = apply(st, "rate")
                    ben += ", " + t
            else:
                st, ben = apply(st, k[0])
            st["dmg"] = base["dmg"] * m
            rows.append((lv, k, ben, dict(st), m))
        return rows
    # solve f with p=0 (Lv 9 doesn't depend on p)
    r = walk(0, 0)
    d9_unit = dps(dict(r[8][3], dmg=base["dmg"]))
    m9 = TARGET9 * t0 / d9_unit
    f = round((m9 - 1) / 4, 2)
    r = walk(f, 0)
    d16_unit = dps(dict(r[15][3], dmg=base["dmg"]))
    m16 = LV16 * t0 / d16_unit
    m9r = 1 + 4 * f
    p = round((m16 - m9r) / 4, 2)
    rows = walk(f, p)
    return dict(w=w, base=base, t0=t0, f=f, p=p, rows=rows,
                d0=dps(base), d9=dps(rows[8][3]), d16=dps(rows[15][3]))


def cost(price, n, fac):
    c = math.floor(max(price, 2000) * 0.5 * 1.6 ** (n - 1))
    return c


def money(v):
    for s, u in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if v >= s:
            x = v / s
            return "$%s%s" % (("%.3g" % x), u)
    return "$%d" % v


def names_for(w, rows):
    wid, name, fac, slot, cls, role, cp, b, sp = w
    plan = level_plan(w)
    out = {}
    if b.get("melee"):
        n = MELEE_NAMES[fac]
        dn, cap = n[0], n[4]
    else:
        n = NAMES[fac]
        dn, cap = n[0], n[6]
    counts = {}
    for lv in range(1, 17):
        k = plan[lv]
        if k == "CAP":
            out[lv] = cap; continue
        if k == "D":
            label = dn if lv < 10 else (PREMIUM_MELEE[fac] if b.get("melee") else PREMIUM_DMG[fac])
        else:
            label = k[1]
        if k != "D" and k[0] == "rate+mag":
            label = k[1] + " + mag"
        if k != "D" and k[0] == "mag+reload":
            label = k[1] + " + quick-change"
        i = counts.get(label, 0); counts[label] = i + 1
        out[lv] = label + ROMAN[min(i, 3)]
    return out


def main():
    res = [build(w) for w in W]
    o = []
    P = o.append
    fac_title = {"Terran": "Human Union (Terran faction arsenal)", "Kethar": "Kethar Dominion", "Veydran": "Veydran Ascendancy"}
    # A. base table
    P("#### 5.A Base statistics (level 0) and prices\n")
    P("| Weapon | Game id | Faction | Slot / class | Damage | Headshot | Fire interval | Capacity | Reload | Range | Spread | Recoil | Special | Price | Robux unlock |")
    P("|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|")
    for R in res:
        wid, name, fac, slot, cls, role, cp, b, sp = R["w"]; s = R["base"]
        pr, rb = PRICE[role]
        dmg = ("%g" % s["dmg"]) + (" x%d" % s["pellets"] if s["pellets"] > 1 else "") + (" x%d burst" % s["burst"] if s["burst"] > 1 else "") + (" (%d-stud blast)" % s["splash"] if "splash" in s else "")
        prs = "FREE" if pr == 0 else money(pr)
        if s.get("melee"):
            P("| %s | %s | %s | %s / %s | %s | - | %.2fs | - | - | %d | 0 | 0 | %s Lunge %d. | %s | R$ %d |" % (name, wid, fac, slot, cls, dmg, s["int"], s["range"], sp, s["lunge"], prs, rb))
        else:
            P("| %s | %s | %s | %s / %s | %s | %s | %.3gs | %d | %.2gs | %d | %g | %g | %s | %s | R$ %d |" % (
                name, wid, fac, slot, cls, dmg, ("x%g" % s["head"]) if s["head"] > 1 else "-", s["int"], s["mag"], s["reload"],
                s["range"], s["spread"], s["recoil"], sp, prs, rb))
    P("\nHuman Union weapons are the Terran arsenal, so Terran's existing faction bonus (-10% weapon prices) applies to their price and upgrades. Pistols are free to unlock; their upgrades cost the same as a $15K weapon.\n")
    # A2. stat sheet, every faction
    P("### 5.A2 Stat sheet: every faction weapon at level 0\n")
    P("Accuracy: 100 = pin-point (spread 0), each 0.01 of spread costs 8 points. Fire rate in rounds per minute (bursts count every round). Time to kill: a 100-health player with no armour, body shots, every pellet hitting, before any reload (snipers: 2 shots because of the Coherence Limit). Splash weapons: direct hit only. DPS: sustained, reloads included.\n")
    P("| Faction | Weapon | Slot / class | Damage per shot | Accuracy | Fire rate (RPM) | Range (studs) | Magazine | Reload | DPS | Time to kill (shots) |")
    P("|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    def row(fac, name, slot, cls, b):
        b = dict(b); b.setdefault("pellets", 1); b.setdefault("burst", 1)
        dmg = ("%g" % b["dmg"]) + (" x%d" % b["pellets"] if b["pellets"] > 1 else "") + (" (blast %d)" % b["splash"] if "splash" in b else "")
        t, n = ttk(b)
        if b.get("melee"):
            P("| %s | %s | %s / %s | %s | - | %.0f swings | %d (lunge %d) | - | - | %.0f | %.2fs (%d) |" % (fac, name, slot, cls, dmg, 60 / b["int"], b["range"], b.get("lunge", 0), dps(b), t, n))
        else:
            rpm = 60 / b["int"] * b["burst"]
            P("| %s | %s | %s / %s | %s | %d | %.0f%s | %d | %d | %.1fs | %.0f | %.2fs (%d) |" % (
                fac, name, slot, cls, dmg, accuracy(b["spread"]), rpm, " (burst %d)" % b["burst"] if b["burst"] > 1 else "",
                b["range"], b["mag"], b["reload"], dps(b), t, n))
    for nm, sl, cl, b in AXIOM:
        row("Axiom", nm, sl, cl, b)
    for R in res:
        wid, name, fac, slot, cls, role, cp, b, sp = R["w"]
        row({"Terran": "Terran (Human Union)"}.get(fac, fac), name, slot, cls, b)
    row("Terran (shared)", "TD Breacher", "Melee", "Hatchet", dict(dmg=40, int=0.5, range=10, lunge=30, melee=True))
    P("")
    # B. power check
    P("#### 5.B Power check against the Terran set (sustained DPS, reloads included, one target, body shots)\n")
    P("| Weapon | Counterpart | Terran Lv 0 | Lv 0 | vs Terran (target +10..25%) | Lv 9 | Terran Lv 9 / 10 | Lv 16 | Target (x3.57) | Lv 16 vs target | Damage steps (free / premium) |")
    P("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    bad = []
    for R in res:
        wid, name, fac, slot, cls, role, (cpn, cps), b, sp = R["w"]
        t0 = R["t0"]; k = R["d0"] / t0 - 1; e16 = R["d16"] / (t0 * LV16) - 1
        cpl = cpn + ("" if cps == 1 else " x%g" % cps)
        P("| %s | %s | %.0f | %.0f | %+.0f%% | %.0f | %.0f / %.0f | %.0f | %.0f | %+.1f%% | +%d%% / +%d%% |" % (
            name, cpl, t0, R["d0"], k * 100, R["d9"], t0 * LV9, t0 * LV10, R["d16"], t0 * LV16, e16 * 100, round(R["f"] * 100), round(R["p"] * 100)))
        if not (0.095 <= k <= 0.255) or abs(e16) > 0.025 or not (t0 * LV9 * 0.98 <= R["d9"] <= t0 * LV10 * 1.005):
            bad.append(name)
    P("\nCounterparts without a Terran equivalent: LMGs are measured against the TD Breach, the Grenade Launcher against the TD Bastion x0.85, the Scourge Launcher against the Bastion x0.9. Splash, headshots and burst damage before a reload are not in these numbers (as in the Axiom plan).\n")
    # C. prices
    P("#### 5.C Prices, upgrade costs and Robux\n")
    P("| Weapon | Price | Cash to reach Lv 9 | Cash to reach Lv 16 | Robux unlock (Lv 10-16) |")
    P("|---|---:|---:|---:|---:|")
    sums = {}
    for R in res:
        wid, name, fac, slot, cls, role, cp, b, sp = R["w"]
        pr, rb = PRICE[role]
        mod = 0.9 if fac == "Terran" else 1.0
        c9 = sum(upcost(role, n, mod) for n in range(1, 10))
        c16 = c9 + sum(upcost(role, n, mod) for n in range(10, 17))
        ptxt = "FREE (faction default)" if pr == 0 else money(pr * mod) + (" ($%s list)" % money(pr)[1:] if mod != 1 else "")
        P("| %s | %s | %s | %s | R$ %d |" % (name, ptxt, money(c9), money(c16), rb))
        sums.setdefault(fac, []).append(rb)
    P("")
    P("| Faction bundle | Weapons | Separately | Bundle (about 68%, as Axiom) |")
    P("|---|---:|---:|---:|")
    for fac, v in sums.items():
        bundle = int(round(sum(v) * 0.68 / 100.0)) * 100 - 1
        P("| %s Arsenal | %d | R$ %s | R$ %s |" % (fac_title[fac].split(" (")[0], len(v), "{:,}".format(sum(v)), "{:,}".format(bundle)))
    P("")
    # D. progression per weapon
    P("#### 5.D Upgrade progression: all 16 levels\n")
    P("Same structure for every weapon: damage at Lv 1, 4, 6, 8 (free) and 10, 12, 15, 16 (premium); the other levels improve one or two other stats. Level costs are the game's `Config.WeaponUpgradeCost`, unchanged (Human weapons x0.9 from the Terran faction bonus).\n")
    cur = None
    for R in res:
        wid, name, fac, slot, cls, role, cp, b, sp = R["w"]
        pr, rb = PRICE[role]; mod = 0.9 if fac == "Terran" else 1.0
        if fac != cur:
            P("##### %s\n" % fac_title[fac]); cur = fac
        nm = names_for(R["w"], R["rows"])
        melee = b.get("melee")
        P("**%s** (`%s`), premium unlock R$ %d\n" % (name, wid, rb))
        if melee:
            P("| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Swing time | Reach | Lunge |")
            P("|---:|---|---|---|---:|---:|---:|---:|---:|")
        else:
            P("| Lv | Tier | Upgrade | Benefit | Cash cost | Damage after | Fire interval | Capacity | Reload |")
            P("|---:|---|---|---|---:|---:|---:|---:|---:|")
        for lv, k, ben, st, m in R["rows"]:
            c = upcost(role, lv, mod)
            tier = "FREE" if lv <= 9 else "PREMIUM"
            if melee:
                P("| %d | %s | %s | %s | %s | %.1f | %.3fs | %d | %.0f |" % (lv, tier, nm[lv], ben, money(c), st["dmg"], st["int"], st["range"], st["lunge"]))
            else:
                P("| %d | %s | %s | %s | %s | %.1f | %.3fs | %d | %.2fs |" % (lv, tier, nm[lv], ben, money(c), st["dmg"], st["int"], st["mag"], st["reload"]))
        P("")
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "weapon_balance_out.md")
    open(out, "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
    print("wrote", out, "| weapons:", len(res), "| out of range:", bad or "none")


if __name__ == "__main__":
    main()
