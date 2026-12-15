"""16-level upgrade tables for the faction arsenals (section R base stats, 2026-12-12).

Run:  python tools/weapon_levels.py
  -> src/shared/WeaponLevels.lua  (GENERATED game data: every stat at every level, read by
                                    Config.WeaponStats; don't edit by hand, rerun this)
  -> tools/weapon_levels_out.md    (the same tables for WEAPONS_PLAN.md)

Rules (same structure as the approved Axiom / faction plans, sections 4 and 5):
  - 16 levels. Lv 1-9 free (cash), Lv 10-16 premium (a Robux unlock per weapon, then cash).
  - Damage at Lv 1, 4, 6, 8 (free step f) and 10, 12, 15, 16 (premium step p), added as % of base.
    The other levels improve one or two other stats (spread, capacity, fire rate, reload, blast,
    headshot, reach, lunge). Lv 16 is the capstone: damage + fire rate.
  - f and p are solved with the section R model (tools/combat_sim.py): practical damage rate on a
    fresh target (shield + health), range-blended, is 2.14x the TD counterpart's Lv 0 at Lv 9 and
    3.57x at Lv 16 (Lv 0 is 1.15x). Bloom, magazine, reload and accuracy are all included, so the
    non-damage upgrades count.
  - Costs: the game's Config.WeaponUpgradeCost, unchanged.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import combat_sim as cs
from gen_weapon_config import META

LV9, LV16 = 2.14, 3.57
FREE_LEVELS = 9

NAMES = {  # damage, accuracy, capacity, rate, reload, precision, capstone, premium damage
    "Terran": ("Match-grade rounds", "Stabiliser", "Extended magazine", "Tuned action", "Quick-change kit", "Marksman optic", "CAPSTONE Veteran's edge", "Armour-piercing rounds"),
    "Kethar": ("Serrated rounds", "Clamped barrel", "Scavenged mag", "Blood-forged action", "Raider's grip", "Hunter's eye", "CAPSTONE Dominion's wrath", "Hellfire rounds"),
    "Veydran": ("Plasma intensifier", "Focusing lens", "Expanded cell", "Pulse accelerator", "Rapid recharge", "Ascendant sight", "CAPSTONE Ascendancy", "Ascendant core"),
    "Axiom": ("Calibrated emitter", "Precision lens", "Efficient cell", "Rapid cycling", "Quick-swap cell", "Focal array", "CAPSTONE Overcharge", "Hard-light emitter"),
}
MELEE_NAMES = {  # damage, lunge, reach, swing speed, capstone, premium damage
    "Kethar": ("Brutal edge", "Charge stride", "Long haft", "Frenzy", "CAPSTONE Dominion's wrath", "Molten edge"),
    "Veydran": ("Field amplifier", "Phase stride", "Extended field", "Harmonic swing", "CAPSTONE Ascendancy", "Singularity field"),
    "Axiom": ("Edge resonance", "Phase step", "Extended edge", "Swift recovery", "CAPSTONE Overcharge", "Hard-light edge"),
}
ROMAN = ["", " II", " III", " IV", " V"]
ROBUX = {"pistol": 149, "rifle": 199, "burst": 199, "smg": 199, "shotgun": 299, "sniper": 399, "lmg": 399,
         "beam": 399, "pulse": 399, "drum": 499, "rocket": 499, "melee": 499}
ROBUX_ID = {"HumanM16GrenadeLauncher": 399}  # a Special-slot launcher, priced as a special


def plan_for(w):
    if w["melee"]:
        return {1: "D", 2: "lunge", 3: "range", 4: "D", 5: "rate", 6: "D", 7: "lunge", 8: "D", 9: "rate",
                10: "D", 11: "rate", 12: "D", 13: "range", 14: "lunge", 15: "D", 16: "CAP"}
    splash = bool(w.get("splash"))
    precision = "blast" if splash else ("spread+range" if w.get("pellets") else "head")
    return {1: "D", 2: "blast" if splash else "spread", 3: "mag", 4: "D", 5: "rate", 6: "D", 7: "reload",
            8: "D", 9: "rate+mag", 10: "D", 11: "rate", 12: "D", 13: precision, 14: "mag+reload", 15: "D", 16: "CAP"}


def label_for(w, lv, kind):
    fac = w["fac"]
    if w["melee"]:
        n = MELEE_NAMES[fac]
        return {"D": n[0] if lv < 10 else n[5], "lunge": n[1], "range": n[2], "rate": n[3], "CAP": n[4]}[kind]
    n = NAMES[fac]
    return {"D": n[0] if lv < 10 else n[7], "spread": n[1], "blast": n[1], "mag": n[2], "rate": n[3], "reload": n[4],
            "rate+mag": n[3] + " + mag", "head": n[5], "spread+range": n[5], "mag+reload": n[2] + " + quick-change",
            "CAP": n[6]}[kind]


def step(st, kind):
    st = dict(st)
    txt = []
    for k in kind.split("+"):
        if k == "spread":
            st["spread"] *= 0.85; txt.append("-15% spread")
        elif k == "range":
            if st["melee"]:
                st["range"] += 1; txt.append("+1 reach")
            else:
                st["Range"] = round(st["Range"] * 1.1); txt.append("+10% range")
        elif k == "blast":
            st["splash"] = st["splash"] * 1.1; txt.append("+10% blast radius")
        elif k == "mag":
            add = max(1, round(st["mag0"] * 0.1)); st["mag"] += add; txt.append("+%d capacity" % add)
        elif k == "rate":
            st["int"] /= 1.06; txt.append("+6% swing speed" if st["melee"] else "+6% fire rate")
        elif k == "reload":
            st["reload"] *= 0.9; txt.append("-10% reload time")
        elif k == "head":
            add = 0.1 if st["sniper"] else 0.25
            st["head"] += add; st["spread"] *= 0.9; txt.append("+%gx headshot, -10%% spread" % add)
        elif k == "lunge":
            st["lunge"] *= 1.15; txt.append("+15% lunge")
    return st, ", ".join(txt)


def walk(w, base, f, p):
    plan = plan_for(w)
    st = dict(base); m = 1.0; rows = []; seen = {}
    for lv in range(1, 17):
        k = plan[lv]
        if k in ("D", "CAP"):
            inc = f if lv < 10 else p
            if k == "CAP":
                inc = f  # capstone: the free step size, plus fire rate
            m += inc
            ben = "+%d%% damage" % round(inc * 100)
            if k == "CAP":
                st, t = step(st, "rate"); ben += ", " + t
        else:
            st, ben = step(st, k)
        st["dmg"] = base["dmg"] * m
        name = label_for(w, lv, k)
        i = seen.get(name, 0); seen[name] = i + 1
        rows.append(dict(lv=lv, kind=k, name=name + ROMAN[min(i, 4)], benefit=ben, st=dict(st), m=m))
    return rows


def rate(w, st, dmg):
    v = dict(w)
    v.update(dmg=dmg, int=st["int"])
    if not w["melee"]:
        v.update(mag=st["mag"], reload=st["reload"], spread=st["spread"])
        if w.get("splash"):
            v["splash"] = st["splash"]
    return cs.blend(v)


def solve_levels(w):
    meta = META[w["name"]]
    base = dict(dmg=w["dmg"], int=w["int"], melee=w["melee"], sniper=w["sniper"], Range=meta[3])
    if w["melee"]:
        base.update(range=w["range"], lunge=float(meta[5].get("Lunge", 0)))
    else:
        base.update(mag=w["mag"], mag0=w["mag"], reload=w["reload"], spread=w["spread"],
                    splash=float(w.get("splash", 0)), head=1.0 if w.get("splash") else 2.0)
        if meta[5].get("Headshot") == 1:
            base["head"] = 1.0
    td = dict(cs.TD[w["cp"]]); td.update(type="Neutral", bloom=0.0, range=10, role=w["role"], ref=w["ref"])
    td0 = cs.blend(td) * cs.CP_SCALE.get(w["role"], 1.0)
    # rate is linear in damage: solve the damage multiplier needed at Lv 9, then at Lv 16
    rows = walk(w, base, 0.0, 0.0)
    m9 = LV9 * td0 / rate(w, rows[8]["st"], base["dmg"])
    f = round((m9 - 1) / 4, 3)
    rows = walk(w, base, f, 0.0)
    m16 = LV16 * td0 / rate(w, rows[15]["st"], base["dmg"])
    p = round((m16 - (1 + 5 * f)) / 3, 3)  # Lv 10, 12, 15 at p; the capstone (16) adds f
    rows = walk(w, base, f, p)
    return dict(w=w, base=base, rows=rows, f=f, p=p, td0=td0,
                r0=rate(w, base, base["dmg"]), r9=rate(w, rows[8]["st"], rows[8]["st"]["dmg"]),
                r16=rate(w, rows[15]["st"], rows[15]["st"]["dmg"]))


def num(x, nd=4):
    return ("%.*f" % (nd, x)).rstrip("0").rstrip(".")


def lua_str(t):
    return '"' + t.replace('"', '\\"') + '"'


def upcost(meta, n, mod=1.0):
    base = max(meta[5].get("UpgradeBase", meta[4]), 2000)
    return math.floor(base * 0.5 * 1.6 ** (n - 1) * mod)


def money(v):
    for s, u in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if v >= s:
            return "$%s%s" % ("%.3g" % (v / s), u)
    return "$%d" % v


def main():
    ws = [cs.solve(cs.build(*x)) for x in cs.W]
    res = [solve_levels(w) for w in ws]
    here = os.path.dirname(os.path.abspath(__file__))
    # ------------------------------------------------------------ Lua
    L = ["-- GENERATED by tools/weapon_levels.py (section R model, 2026-12-12). Don't edit by hand: change",
         "-- the generator and rerun it. Read by Config.WeaponStats.",
         "--",
         "-- Per weapon id: Robux = premium unlock price (levels 10-16), FreeLevels = 9, then [1..16] = every",
         "-- stat AFTER buying that level (Damage is the Config value: Veydran's +10% faction bonus is applied",
         "-- on top by Config.WeaponDamage). Name / Benefit are shown in the shop.",
         "return {"]
    for R in res:
        w = R["w"]; meta = META[w["name"]]; wid = meta[0]
        div = 1.10 if w["fac"] == "Veydran" else 1.0
        rb = ROBUX_ID.get(wid, ROBUX[w["role"]])
        L.append("\t%s = {" % wid)
        L.append("\t\tRobux = %d, FreeLevels = %d," % (rb, FREE_LEVELS))
        for r in R["rows"]:
            st = r["st"]
            f = ["Name = %s" % lua_str(r["name"]), "Benefit = %s" % lua_str(r["benefit"]),
                 "Damage = %s" % num(round(st["dmg"] / div, 2)), "FireRate = %s" % num(st["int"])]
            if w["melee"]:
                f += ["Range = %d" % st["range"], "Lunge = %s" % num(round(st["lunge"], 1))]
            else:
                f += ["Mag = %d" % st["mag"], "ReloadTime = %s" % num(round(st["reload"], 3)), "Spread = %s" % num(st["spread"], 5),
                      "Range = %d" % st["Range"], "Headshot = %s" % num(st["head"], 2)]
                if w.get("splash"):
                    f += ["Splash = %s" % num(round(st["splash"], 1))]
            L.append("\t\t{ " + ", ".join(f) + " },")
        L.append("\t},")
    L.append("}")
    lua = os.path.join(here, "..", "src", "shared", "WeaponLevels.lua")
    open(lua, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    # ------------------------------------------------------------ markdown
    o = ["<!-- generated by tools/weapon_levels.py -->",
         "### Power check (practical rate on a fresh target, range-blended; 1.00 = the TD counterpart at Lv 0)\n",
         "| Faction | Weapon | Lv 0 | Lv 9 (target 2.14) | Lv 16 (target 3.57) | Damage step free / premium |",
         "|---|---|---:|---:|---:|---|"]
    for R in res:
        w = R["w"]
        o.append("| %s | %s | %.2f | %.2f | %.2f | +%.1f%% / +%.1f%% |" % (w["fac"], w["name"], R["r0"] / R["td0"], R["r9"] / R["td0"], R["r16"] / R["td0"], R["f"] * 100, R["p"] * 100))
    o.append("\nShotguns start above 1.15 because of the point-blank-kill floor; launchers and the Disruptor are measured against a share of their counterpart (as in R.5). Damage below is the effective number (Veydran includes its +10% bonus).\n")
    cur = None
    for R in res:
        w = R["w"]; meta = META[w["name"]]; wid = meta[0]
        mod = 0.9 if w["fac"] == "Terran" else 1.0
        rb = ROBUX_ID.get(wid, ROBUX[w["role"]])
        if w["fac"] != cur:
            o.append("#### %s\n" % w["fac"]); cur = w["fac"]
        o.append("**%s** (`%s`), premium unlock R$ %d\n" % (w["name"], wid, rb))
        if w["melee"]:
            o += ["| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Swing time | Reach | Lunge |", "|---:|---|---|---|---:|---:|---:|---:|---:|"]
        else:
            o += ["| Lv | Tier | Upgrade | Benefit | Cash cost | Damage | Fire interval | Capacity | Reload | Spread |", "|---:|---|---|---|---:|---:|---:|---:|---:|---:|"]
        for r in R["rows"]:
            st = r["st"]; tier = "FREE" if r["lv"] <= FREE_LEVELS else "PREMIUM"
            c = money(upcost(meta, r["lv"], mod))
            if w["melee"]:
                o.append("| %d | %s | %s | %s | %s | %.1f | %.3fs | %d | %.0f |" % (r["lv"], tier, r["name"], r["benefit"], c, st["dmg"], st["int"], st["range"], st["lunge"]))
            else:
                o.append("| %d | %s | %s | %s | %s | %.1f | %.3fs | %d | %.2fs | %.4f |" % (r["lv"], tier, r["name"], r["benefit"], c, st["dmg"], st["int"], st["mag"], st["reload"], st["spread"]))
        o.append("")
    md = os.path.join(here, "weapon_levels_out.md")
    open(md, "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
    print("wrote", os.path.normpath(lua), "and", md)
    for R in res:
        print("%-28s lv0 %.2f lv9 %.2f lv16 %.2f  f %+.3f p %+.3f" % (R["w"]["name"], R["r0"] / R["td0"], R["r9"] / R["td0"], R["r16"] / R["td0"], R["f"], R["p"]))


if __name__ == "__main__":
    main()
