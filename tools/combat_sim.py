"""Shield + faction damage-type combat simulator (PROPOSAL MODEL, 2026-12-12).

Run:  python tools/combat_sim.py   -> writes tools/combat_sim_out.md
Nothing here is read by the game. It models the proposed regenerating shield layer and the
owner's provisional faction damage multipliers so the balance can be judged before any code.

Model (shot by shot, expected values):
  - Hit chance from the server's real spread code: each axis is off by a uniform amount in
    [-spread, +spread] (GameServer ~4270), so at distance d the miss box is +-spread*d studs.
    Target body = 2 studs wide x 5 tall (half 1.0 x 2.5). p = min(1, 1/(s*d)) * min(1, 2.5/(s*d)).
  - Recoil becomes server-side "bloom" (proposed): each shot adds Bloom to heat, heat decays
    BLOOM_DECAY per second, capped at BLOOM_CAP; real spread = spread * (1 + heat).
  - Magazine and reload included; the shield never regenerates mid-fight (delay > longest reload,
    and every hit resets it).
  - Damage to a player: shield first (raw x shield multiplier); overflow raw carries into health
    x health multiplier. Sniper body shots: health damage capped at 90% of max health (approved
    Coherence Limit). Splash: direct-hit chance; misses inside the blast deal 60% (the PvP rule).
  - Practical DPS = expected damage over a whole magazine (hit chance with bloom, shot by shot)
    / (magazine time + reload). Layer rates: shield = DPS x shield mult, health = DPS x health mult;
    a fresh target takes S/(DPS x ms) + H/(DPS x mh).
  - Every faction weapon is solved so its practical rate against a fresh target (full shield +
    health) at its role's reference range is 1.15x the TD counterpart's (the same "+15% over the
    Terran baseline" power level as before). Identities then show up everywhere else.
  - Kill times in whole shots (breakpoints) are shown separately in R.6.
"""
import math, os

# ---------------------------------------------------------------- proposed shield config
SHIELD_RATIO = 0.60          # shield capacity = 60% of the player's max health (100 + armour)
SHIELD_MIN = 60              # never below 60 (an unarmoured player: 60 shield + 100 health)
SHIELD_DELAY = 5.0           # seconds without taking any hit before regeneration starts
SHIELD_REGEN = 0.40          # fraction of max shield regained per second (full in 2.5 s)
BLOOM_DECAY, BLOOM_CAP = 1.0, 1.5
HALF_W, HALF_H = 1.0, 2.5

# ---------------------------------------------------------------- damage types (effective totals)
# Owner's provisional targets. Veydran's existing +10% faction damage bonus is INSIDE these totals:
# the stored type multiplier = total / 1.10, so the bonus is not stacked on top.
TOTAL = {
    "Ballistic": (0.90, 1.10),   # Terran
    "Scrap": (0.75, 1.25),       # Kethar
    "Plasma": (1.30, 0.85),      # Veydran
    "Crystal": (1.15, 0.95),     # Veydran crystal weapons (proposed: their own type)
    "HardLight": (1.05, 1.05),   # Axiom
    "Neutral": (1.00, 1.00),     # TD Breacher, NPC defenders, the TD baseline
}
FACTION_BONUS = {"Veydran": 1.10}
FACTION_TYPE = {"Terran": "Ballistic", "Kethar": "Scrap", "Veydran": "Plasma", "Axiom": "HardLight"}

# ---------------------------------------------------------------- faction handling identities
# spread x, bloom per shot, magazine x, reload x, fire interval x (lower = faster)
IDENT = {
    "Terran": dict(spread=0.75, bloom=0.04, mag=1.30, reload=0.90, int=0.90),
    "Axiom": dict(spread=0.85, bloom=0.06, mag=0.75, reload=0.95, int=1.00),
    "Veydran": dict(spread=0.90, bloom=0.12, mag=1.00, reload=1.00, int=0.85),
    "Kethar": dict(spread=1.35, bloom=0.18, mag=0.90, reload=1.10, int=1.25),
}

# ---------------------------------------------------------------- role norms (before identity)
ROLE = {
    "pistol": dict(int=0.30, mag=12, reload=1.5, spread=0.005, ref=40, cp="Vanguard"),
    "rifle": dict(int=0.12, mag=32, reload=1.7, spread=0.012, ref=50, cp="Breach"),
    "burst": dict(int=0.36, mag=12, reload=1.8, spread=0.007, burst=3, ref=60, cp="Breach"),
    "smg": dict(int=0.065, mag=44, reload=1.5, spread=0.03, ref=20, cp="Raptor"),
    "shotgun": dict(int=0.85, mag=6, reload=2.3, spread=0.06, pellets=8, ref=8, cp="Hammer"),
    "sniper": dict(int=1.4, mag=4, reload=2.4, spread=0.0, ref=150, cp="Longshot", sniper=True),
    "lmg": dict(int=0.09, mag=90, reload=3.6, spread=0.028, ref=40, cp="Breach"),
    "drum": dict(int=0.8, mag=5, reload=2.6, spread=0.0, splash=14, ref=40, cp="Bastion"),
    "rocket": dict(int=2.4, mag=2, reload=3.0, spread=0.0, splash=24, ref=40, cp="Bastion"),
    "beam": dict(int=0.04, mag=90, reload=2.2, spread=0.003, ref=60, cp="Breach"),
    "pulse": dict(int=0.55, mag=12, reload=2.4, spread=0.008, splash=6, ref=40, cp="Breach"),
    "melee": dict(int=0.75, range=11, ref=0, cp="Breacher", melee=True),
}
# TD baseline (current Config.Weapons, neutral damage type, no bloom)
TD = {
    "Breach": dict(dmg=14, int=0.11, mag=32, reload=1.6, spread=0.012),
    "Raptor": dict(dmg=8, int=0.06, mag=40, reload=1.4, spread=0.03),
    "Vanguard": dict(dmg=46, int=0.55, mag=8, reload=1.8, spread=0.004),
    "Hammer": dict(dmg=11, pellets=8, int=0.8, mag=6, reload=2.2, spread=0.06),
    "Longshot": dict(dmg=95, int=1.3, mag=5, reload=2.4, spread=0.0, sniper=True),
    "Bastion": dict(dmg=160, int=2.2, mag=2, reload=2.8, spread=0.0, splash=25),
    "Breacher": dict(dmg=40, int=0.5, melee=True),
}
CP_SCALE = {"drum": 0.9, "pulse": 0.95}  # launchers / Disruptor measured against a share of their counterpart

# ---------------------------------------------------------------- weapons: (faction, name, role, quirks)
# quirks override role norms BEFORE the faction identity is applied (they keep each gun distinct)
W = [
    ("Axiom", "A-22 Laser Pistol", "pistol", {}),
    ("Axiom", "A-71 Particle Rifle", "rifle", {}),
    ("Axiom", "A-91 Convergence SMG", "smg", {}),
    ("Axiom", "A-63 Rupture Shotgun", "shotgun", dict(pellets=9)),
    ("Axiom", "A-150 Coherence Sniper", "sniper", {}),
    ("Axiom", "A-54 Disruptor", "pulse", {}),
    ("Axiom", "A-180 Annihilator RPG", "rocket", dict(splash=26)),
    ("Axiom", "A-80 Solstice Blade", "melee", dict(int=0.85, range=12)),
    ("Terran", "HU-6 Sidearm", "pistol", {}),
    ("Terran", "HU-7 SMG", "smg", {}),
    ("Terran", "HU-MASC Battle Rifle", "burst", {}),
    ("Terran", "HU-90 Shotgun", "shotgun", dict(pellets=10)),
    ("Terran", "HU-99 Anti-Materiel Rifle", "sniper", {}),
    ("Terran", "HU-39 Squad LMG", "lmg", {}),
    ("Terran", "HU-16 Grenade Launcher", "drum", dict(mag=4)),
    ("Terran", "HU-41 Rocket Launcher", "rocket", dict(splash=26)),
    ("Kethar", "Rupture SMG", "smg", {}),
    ("Kethar", "Dominion Repeater", "rifle", {}),
    ("Kethar", "Hellforged Plasma", "pistol", dict(int=0.40, mag=8, spread=0.009)),
    ("Kethar", "Ravager Shotgun", "shotgun", dict(pellets=7)),
    ("Kethar", "Bloodspike Sniper", "sniper", dict(spread=0.0035)),
    ("Kethar", "Scrapfire LMG", "lmg", dict(spread=0.022)),
    ("Kethar", "Scourge Launcher", "drum", dict(mag=6, splash=12)),
    ("Kethar", "Crimson Annihilator", "rocket", dict(splash=22)),
    ("Kethar", "Energy Mace", "melee", {}),
    ("Veydran", "Plasma Pistol", "pistol", {}),
    ("Veydran", "Plasma SMG", "smg", {}),
    ("Veydran", "Plasma Rifle", "rifle", {}),
    ("Veydran", "Crystal Rifle", "burst", dict(type="Crystal")),
    ("Veydran", "Trace Rifle", "beam", {}),
    ("Veydran", "Crystal Shotgun", "shotgun", dict(type="Crystal", spread=0.05)),
    ("Veydran", "Beam Sniper", "sniper", {}),
    ("Veydran", "Plasma Launcher", "drum", dict(mag=4, splash=16)),
    ("Veydran", "Gravity Hammer", "melee", dict(int=1.05, range=13)),
    ("Veydran", "Energy Blade", "melee", dict(int=0.6)),
]

# ---------------------------------------------------------------- targets
def shield_for(max_health):
    return max(SHIELD_MIN, SHIELD_RATIO * max_health)

PROFILES = {  # name: (shield, health)
    "Fresh": (shield_for(100), 100),        # full shield + health, no armour
    "Exposed": (0, 100),                     # shield already broken
    "ShieldOnly": (shield_for(100), 1e-9),  # time to break a full shield (health ignored)
}


def hitp(spread, d):
    if spread <= 0 or d <= 0:
        return 1.0
    a = spread * d
    return min(1.0, HALF_W / a) * min(1.0, HALF_H / a)


def mults(w):
    s, h = TOTAL[w["type"]]
    return s, h


def ttk(w, shield, health, d, limit=40.0):
    """expected time to kill (s) and shots fired; inf if not within limit"""
    ms, mh = mults(w)
    shield_only = health < 1e-6
    if shield_only:
        health = 1e9  # run until the shield breaks
    S, H, Hmax = shield, health, health
    dmg = w["dmg"]
    dead = lambda S, H: (S <= 1e-6) if shield_only else (H <= 1e-6)
    if w.get("melee"):
        if d > w.get("range", 11):
            return math.inf, 0
        t, n = 0.0, 0
        while t <= limit:
            n += 1
            S, H = apply(S, H, dmg, ms, mh, w, Hmax)
            if dead(S, H):
                return t, n
            t += w["int"]
        return math.inf, n
    t, heat, last, n = 0.0, 0.0, 0.0, 0
    mag = w["mag"]
    left = mag
    burst, pellets = w.get("burst", 1), w.get("pellets", 1)
    while t <= limit:
        for b in range(burst):
            ts = t + b * 0.07
            heat = max(0.0, heat - BLOOM_DECAY * (ts - last)); last = ts
            p = hitp(w["spread"] * (1 + heat), d)
            if w.get("splash"):
                near = min(1.0, hitp(w["spread"] * (1 + heat), max(d - w["splash"], 0.01)))
                exp = dmg * (p + 0.6 * max(0.0, near - p))
                S, H = apply(S, H, exp, ms, mh, w, Hmax)
            else:
                for _ in range(pellets):
                    S, H = apply(S, H, dmg * p, ms, mh, w, Hmax)
            heat = min(BLOOM_CAP, heat + w["bloom"])
            n += 1
            if dead(S, H):
                return ts, n
        left -= 1
        if left <= 0:
            t += w["int"] + w["reload"]; left = mag
        else:
            t += w["int"]
    return math.inf, n


def apply(S, H, raw, ms, mh, w, Hmax):
    if S > 0:
        sd = raw * ms
        if sd <= S:
            return S - sd, H
        raw -= S / ms
        S = 0.0
    hd = raw * mh
    if w.get("sniper"):
        hd = min(hd, 0.9 * Hmax)
    return S, H - hd


def rate(w, prof, d):
    """practical damage rate = effective health of the profile / time to kill (incl. first shot)"""
    S, H = PROFILES[prof]
    t, n = ttk(w, S, H, d)
    return t


def build(fac, name, role, q):
    r = dict(ROLE[role]); r.update({k: v for k, v in q.items() if k != "type"})
    idn = IDENT[fac]
    w = dict(fac=fac, name=name, role=role, type=q.get("type", FACTION_TYPE[fac]))
    w["melee"] = r.get("melee", False)
    w["sniper"] = r.get("sniper", False)
    w["int"] = r["int"] * (idn["int"] if not w["melee"] else 1.0)
    if w["melee"]:
        w["range"] = r["range"]
    else:
        w["mag"] = max(1, round(r["mag"] * idn["mag"]))
        w["reload"] = round(r["reload"] * idn["reload"], 2)
        w["spread"] = r["spread"] * idn["spread"] if role != "sniper" or "spread" in q else 0.0
        w["bloom"] = idn["bloom"] if role not in ("shotgun", "sniper", "drum", "rocket") else 0.0
        for k in ("burst", "pellets", "splash"):
            if k in r:
                w[k] = r[k]
    w["ref"] = r["ref"]; w["cp"] = r["cp"]
    return w


def practical_dps(w, d, dmg=None):
    """expected raw damage per second at distance d over a full magazine + reload (melee: per swing)"""
    dmg = w["dmg"] if dmg is None else dmg
    if w.get("melee"):
        return dmg / w["int"] if d <= w.get("range", 11) else 0.0
    burst, pellets = w.get("burst", 1), w.get("pellets", 1)
    heat, last, total, t = 0.0, 0.0, 0.0, 0.0
    for i in range(w["mag"]):
        for b in range(burst):
            ts = t + b * 0.07
            heat = max(0.0, heat - BLOOM_DECAY * (ts - last)); last = ts
            p = hitp(w["spread"] * (1 + heat), d)
            if w.get("splash"):
                near = min(1.0, hitp(w["spread"] * (1 + heat), max(d - w["splash"], 0.01)))
                total += dmg * (p + 0.6 * max(0.0, near - p))
            else:
                total += dmg * pellets * p
            heat = min(BLOOM_CAP, heat + w.get("bloom", 0.0))
        t += w["int"]
    return total / (w["mag"] * w["int"] + w["reload"])


def layer_rate(w, prof, d):
    """practical rate against a profile: (shield + health) / time to strip both"""
    D = practical_dps(w, d)
    if D <= 0:
        return 0.0
    ms, mh = mults(w)
    S, H = PROFILES[prof]
    H = 0 if H < 1e-6 else H
    return (S + H) / (S / (D * ms) + H / (D * mh))


BLEND = (("close", 0.30), ("mid", 0.45), ("long", 0.25))


def dist(w, rng):
    if w.get("melee"):
        return 0
    if rng == "close":
        return 5 if w["role"] == "shotgun" else 10
    if rng == "mid":
        return w["ref"]
    return 15 if w["role"] == "shotgun" else w["ref"] * 2.5


def blend(w, prof="Fresh"):
    return sum(k * layer_rate(w, prof, dist(w, r)) for r, k in BLEND)


def solve(w):
    """damage so the range-blended practical rate on a fresh target = 1.15 x the TD counterpart's"""
    td = dict(TD[w["cp"]]); td.update(type="Neutral", bloom=0.0, range=10, role=w["role"], ref=w["ref"])
    w["dmg"] = 1.0
    target = blend(td) * 1.15 * CP_SCALE.get(w["role"], 1.0)
    unit = blend(w)
    w["dmg"] = round(target / unit, 1)
    w["floor"] = ""
    if w["role"] == "shotgun":
        # approved: point blank, every pellet hitting, kills an unarmoured player whose shield is down
        ms, mh = mults(w)
        need = math.ceil(100 / mh / w["pellets"] * 10 + 1e-9) / 10
        if need > w["dmg"]:
            w["floor"] = "+%.0f%% over budget to keep the point-blank kill" % ((need / w["dmg"] - 1) * 100)
            w["dmg"] = need
    return w


def solve_old(w):
    """damage so that the time to kill a Fresh target at the reference range = TD counterpart / 1.15"""
    td = dict(TD[w["cp"]]); td.update(type="Neutral", bloom=0.0, range=10)
    S, H = PROFILES["Fresh"]
    t_td, _ = ttk(td, S, H, w["ref"])
    # practical rate measured as (EHP / (TTK + one interval)) so a 1-shot kill isn't infinite
    eh = S + H
    r_td = eh / (t_td + td["int"])
    target = r_td * 1.15 * CP_SCALE.get(w["role"], 1.0)
    lo, hi = 0.5, 2000.0
    for _ in range(60):
        mid = (lo + hi) / 2
        w["dmg"] = mid
        t, _ = ttk(w, S, H, w["ref"])
        r = eh / (t + w["int"]) if t < math.inf else 0
        if r < target:
            lo = mid
        else:
            hi = mid
    w["dmg"] = round(hi, 1)
    return w


RANGES = [10, 40, 100, 200]


def main():
    ws = [solve(build(*x)) for x in W]
    o = []; P = o.append
    P("<!-- generated by tools/combat_sim.py -->")
    P("#### R.4 Damage types (provisional simulation targets, not final values)\n")
    P("| Damage type | Used by | vs shield (total) | vs health (total) | Stored multiplier (shield / health) |")
    P("|---|---|---:|---:|---|")
    used = {"Ballistic": "Terran (Human Union guns)", "Scrap": "Kethar", "Plasma": "Veydran plasma weapons", "Crystal": "Veydran Crystal Rifle, Crystal Shotgun (proposed)", "HardLight": "Axiom", "Neutral": "TD Breacher, NPC defenders, the TD baseline"}
    for k, (s, h) in TOTAL.items():
        b = 1.10 if k in ("Plasma", "Crystal") else 1.0
        P("| %s | %s | x%.2f | x%.2f | %s |" % (k, used[k], s, h, ("x%.3f / x%.3f (the +10%% Veydran bonus supplies the rest)" % (s / b, h / b)) if b != 1 else "same"))
    P("")
    # proposed stats
    P("#### R.5 Proposed weapon statistics for the simulation (level 0)\n")
    P("Damage is the effective number after faction bonuses; the Config value for Veydran is this / 1.10. Accuracy: 100 = pin-point, each 0.01 of spread costs 8 points.\n")
    P("| Faction | Weapon | Type | Damage | Pellets / burst | Fire interval | Magazine | Reload | Spread (accuracy) | Bloom per shot | Splash | Note |")
    P("|---|---|---|---:|---|---:|---:|---:|---|---:|---:|---|")
    for w in ws:
        if w["melee"]:
            P("| %s | %s | %s | %.1f | melee | %.2fs | - | - | reach %d | - | - | |" % (w["fac"], w["name"], w["type"], w["dmg"], w["int"], w["range"]))
        else:
            pb = ("x%d pellets" % w["pellets"]) if w.get("pellets") else (("burst %d" % w["burst"]) if w.get("burst") else "-")
            P("| %s | %s | %s | %.1f | %s | %.3fs | %d | %.2fs | %.4f (%d) | %.2f | %s | %s |" % (
                w["fac"], w["name"], w["type"], w["dmg"], pb, w["int"], w["mag"], w["reload"], w["spread"],
                max(0, round(100 - w["spread"] * 800)), w["bloom"], w.get("splash", "-"), w.get("floor", "")))
    P("")
    # per-weapon matchup
    P("#### R.6 Time to kill an unarmoured player, by range (seconds; lower is better)\n")
    P("Fresh = full shield (60) + health (100). Exposed = shield already broken (100 health). Shield = time to break a full shield. Each cell: Fresh / Exposed / Shield. `-` = out of reach or more than 40 s.\n")
    P("| Faction | Weapon | Ref range | " + " | ".join("%d studs" % d for d in RANGES) + " |")
    P("|---|---|---:|" + "---|" * len(RANGES))
    f = lambda t: "-" if t == math.inf else "%.2f" % t
    for w in ws:
        cells = []
        for d in RANGES:
            a = ttk(w, *PROFILES["Fresh"], d)[0]; b = ttk(w, *PROFILES["Exposed"], d)[0]; c = ttk(w, *PROFILES["ShieldOnly"], d)[0]
            cells.append("%s / %s / %s" % (f(a), f(b), f(c)))
        P("| %s | %s | %d | %s |" % (w["fac"], w["name"], w["ref"], " | ".join(cells)))
    P("")
    # faction summary by role class
    groups = {"Pistols": ["pistol"], "Rifles (auto, burst, beam)": ["rifle", "burst", "beam"], "LMGs": ["lmg"], "SMGs": ["smg"], "Shotguns": ["shotgun"], "Snipers": ["sniper"], "Grenade / drum launchers": ["drum"], "Rocket launchers": ["rocket"], "Melee": ["melee"]}
    facs = ["Terran", "Kethar", "Veydran", "Axiom"]
    P("#### R.7 Faction matchup summary (practical damage rate, 100 = the average of the four factions)\n")
    P("Practical rate = expected damage per second after hit chance, recoil bloom, magazine and reload, through the damage-type multipliers. Every weapon is tuned to the same power on a fresh target averaged over range (close 30%, mid 45%, long 25%), at 1.15x its TD counterpart; the columns show where each identity wins and loses. The A-54 Disruptor has no counterpart in other factions and is not in these groups.\n")
    P("Average over each faction's weapons in the group. Higher is better. Close = 10 studs (shotguns 5), Mid = the role's reference range, Long = 2.5x the reference (shotguns 15, melee excluded). Bold = best in that column.\n")
    scen = [("Fresh", "close"), ("Fresh", "mid"), ("Fresh", "long"), ("Exposed", "close"), ("Exposed", "mid"), ("Exposed", "long"), ("ShieldOnly", "mid")]
    label = {"Fresh": "Fresh target", "Exposed": "Exposed health", "ShieldOnly": "Shield break"}
    wins = {fc: 0 for fc in facs}; cells_total = 0; overall = {fc: [] for fc in facs}
    for gname, roles in groups.items():
        P("**%s**\n" % gname)
        P("| Faction | " + " | ".join("%s, %s" % (label[p], r) for p, r in scen) + " |")
        P("|---|" + "---:|" * len(scen))
        table = {}
        for fc in facs:
            row = []
            for prof, rng in scen:
                vals = []
                for w in ws:
                    if w["fac"] != fc or w["role"] not in roles:
                        continue
                    if w["melee"] and rng == "long":
                        continue
                    vals.append(layer_rate(w, prof, dist(w, rng)))
                row.append(sum(vals) / len(vals) if vals else None)
            table[fc] = row
        for i in range(len(scen)):
            col = [table[fc][i] for fc in facs if table[fc][i] is not None]
            if not col:
                continue
            avg = sum(col) / len(col)
            for fc in facs:
                if table[fc][i] is not None:
                    table[fc][i] = table[fc][i] / avg * 100 if avg else 0
        for i in range(len(scen)):
            present = [fc for fc in facs if table[fc][i] is not None]
            if len(present) >= 2:
                srt = sorted(present, key=lambda fc: -table[fc][i])
                cells_total += 1
                if table[srt[0]][i] - table[srt[1]][i] >= 3:
                    wins[srt[0]] += 1
        for fc in facs:
            if all(v is None for v in table[fc]):
                continue
            best_cols = []
            out = []
            for i, v in enumerate(table[fc]):
                if v is None:
                    out.append("-"); continue
                present = [x for x in facs if table[x][i] is not None]
                isbest = max(present, key=lambda x: table[x][i]) == fc
                out.append(("**%.0f**" if isbest else "%.0f") % v)
                overall[fc].append(v)
            P("| %s | %s |" % (fc, " | ".join(out)))
        P("")
    P("#### R.8 Who wins where\n")
    P("A column counts as won only with a lead of 3 points or more over the next faction; the rest are ties.\n")
    P("| Faction | Columns won (of %d) | Average across every cell | Lowest cell |" % cells_total)
    P("|---|---:|---:|---:|")
    for fc in facs:
        v = overall[fc]
        P("| %s | %d | %.0f | %.0f |" % (fc, wins[fc], sum(v) / len(v), min(v)))
    P("")
    # R.9 damage pipeline examples and the approved-behaviour checks
    P("#### R.9 Damage pipeline examples and checks (level 0, unarmoured target: 60 shield + 100 health)\n")
    P("| Case | Weapon | Raw damage | Shield taken | Health taken | Result |")
    P("|---|---|---:|---:|---:|---|")
    byname = {w["name"]: w for w in ws}
    def hit(w, raw, S, H, head=False, Hmax=100):
        ms, mh = mults(w)
        # approved 2026-12-12, Halo style: the headshot x2 applies only if the shield is already down
        raw = raw * (2 if head and S <= 0 else 1)
        s0 = S
        if S > 0:
            sd = raw * ms
            if sd <= S:
                return raw, sd, 0.0, S - sd, H
            raw_left = raw - S / ms
            S = 0.0
        else:
            raw_left = raw
        hd = raw_left * mh
        if w.get("sniper") and not head:
            hd = min(hd, 0.9 * Hmax)
        return raw, s0 - S, hd, S, H - hd
    def row(case, w, raw, S, H, head=False, pellets=1, note=""):
        tot_s = tot_h = 0.0; r_all = 0.0
        for _ in range(pellets):
            r, sd, hd, S, H = hit(w, raw, S, H, head)
            tot_s += sd; tot_h += hd; r_all += r
        res = ("dead" if H <= 1e-6 else "alive: %.0f shield, %.0f health" % (S, H)) + (" " + note if note else "")
        P("| %s | %s | %.1f | %.1f | %.1f | %s |" % (case, w["name"], r_all, tot_s, tot_h, res))
    S0 = shield_for(100)
    w = byname["HU-MASC Battle Rifle"]; row("Direct hit (one round)", w, w["dmg"], S0, 100)
    w = byname["Plasma Rifle"]; row("Direct hit, Veydran (bonus inside the total)", w, w["dmg"], S0, 100, note="(Config damage %.1f x 1.10 bonus)" % (w["dmg"] / 1.10))
    w = byname["Ravager Shotgun"]; row("Pellets: point blank, all hit, fresh", w, w["dmg"], S0, 100, pellets=w["pellets"])
    row("Pellets: point blank, all hit, shield already down", w, w["dmg"], 0, 100, pellets=w["pellets"])
    for nm in ("HU-90 Shotgun", "Crystal Shotgun", "A-63 Rupture Shotgun"):
        w = byname[nm]; row("Pellets: point blank, shield down", w, w["dmg"], 0, 100, pellets=w["pellets"])
    w = byname["A-180 Annihilator RPG"]; row("Splash (60% to players, near miss)", w, w["dmg"] * 0.6, S0, 100)
    row("Rocket direct hit", w, w["dmg"], S0, 100)
    for nm in ("HU-99 Anti-Materiel Rifle", "Bloodspike Sniper", "Beam Sniper", "A-150 Coherence Sniper"):
        w = byname[nm]
        row("Sniper body shot, fresh", w, w["dmg"], S0, 100)
        row("Sniper body shot, shield down", w, w["dmg"], 0, 100, note="(Coherence Limit: max 90% of max health)")
    w = byname["HU-99 Anti-Materiel Rifle"]; row("Sniper headshot, fresh (no x2 while shielded)", w, w["dmg"], S0, 100, head=True)
    row("Sniper headshot, shield down (x2)", w, w["dmg"], 0, 100, head=True)
    w = byname["Plasma Pistol"]; row("Headshot, fresh (no x2 while shielded)", w, w["dmg"], S0, 100, head=True)
    row("Headshot, shield down (x2)", w, w["dmg"], 0, 100, head=True)
    P("")
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "combat_sim_out.md")
    open(out, "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
    print("wrote", out)
    for fc in facs:
        v = overall[fc]; print(fc, "wins", wins[fc], "avg %.0f min %.0f" % (sum(v) / len(v), min(v)))


if __name__ == "__main__":
    main()
