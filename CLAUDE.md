# Nuke a Country: instructions for Claude

Before doing anything, read `PLAN.md` (rules, current state, what's in progress) and
`README.md` (code layout, Rojo, model naming).

The rules that matter most:
- Never replace or regenerate the map or models, never rewrite scripts wholesale, never
  remove systems.
- Never change the DataStore name or save key, and never reset player data.
- Never add a top-level `local` to `GameServer.server.lua` or `ClientUI.client.lua`. Both are at
  Luau's 200-local limit, so use the `L.*` / `R.*` tables.
- Don't change prices, weapon stats, faction bonuses or progression without asking.
- Never work on `main` directly. Don't merge or push unless asked.
- Keep `PLAN.md` up to date when you finish or start something significant.
