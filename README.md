# Nuke a Country

An AFK nuke tycoon for Roblox: 10 islands in a ring, free 30-second nuke launches,
a uranium skill tree, airship events, raids, clans, daily quests, leaderboards and war mode.

## How the code is laid out

| File | Goes into | What it does |
|---|---|---|
| `src/shared/Config.lua` | ReplicatedStorage › Config | Every number in the game: prices, rewards, timers, skins, quests |
| `src/server/GameServer.server.lua` | ServerScriptService › GameServer | All the game logic, saving, islands, nukes, raids, war |
| `src/client/ClientUI.client.lua` | StarterPlayerScripts › ClientUI | HUD, shop, menus, daily/top/war windows, tutorial |
| `src/client/CombatController.client.lua` | StarterPlayerScripts › CombatController | First-person raids, guns, sprint/slide |

## Working with Rojo (live sync into Studio)

1. Install the **Rojo** plugin in Roblox Studio (Creator Store → Plugins → "Rojo" by Rojo).
2. Install the Rojo tool: either the **Rojo** extension in VS Code, or `aftman install` in this folder.
3. In this folder run `rojo serve` (or VS Code: *Rojo: Open menu → Start server*).
4. In Studio, open a place (or a blank Baseplate), click **Rojo → Connect**. The scripts sync in live;
   every file change appears in Studio straight away.

Build a place file without Studio: `rojo build -o NukeACountry.rbxlx`

## Undoing a bad change

Every change is a git commit. To see history: `git log --oneline`.
To throw away uncommitted edits to a file: `git checkout -- path/to/file`.
To go back to an older version of everything: `git revert <commit>` (keeps history) — Rojo pushes the
restored files into Studio automatically.

## Before publishing

- Create the Developer Products on the Creator Dashboard and paste their IDs into `Config.Products`.
- Game Settings → Security → turn on **Enable Studio Access to API Services** (saving, leaderboards).
- Set Max Players to 10.
