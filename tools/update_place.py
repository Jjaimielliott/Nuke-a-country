"""Copy the scripts from src/ into an existing NukeACountry.rbxlx (keeps models, terrain, everything else).

Usage: python tools/update_place.py path/to/NukeACountry.rbxlx
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = {
    ("ModuleScript", "Config"): ROOT / "src/shared/Config.lua",
    ("Script", "GameServer"): ROOT / "src/server/GameServer.server.lua",
    ("LocalScript", "ClientUI"): ROOT / "src/client/ClientUI.client.lua",
    ("LocalScript", "CombatController"): ROOT / "src/client/CombatController.client.lua",
    # Faction system. This tool only replaces scripts that already exist in the place,
    # so the first time these must come in through Rojo (or be added by hand in Studio).
    ("ModuleScript", "Factions"): ROOT / "src/shared/Factions.lua",
    ("ModuleScript", "FactionService"): ROOT / "src/server/FactionService.lua",
    ("LocalScript", "FactionUI"): ROOT / "src/client/FactionUI.client.lua",
    ("ModuleScript", "CountryNameService"): ROOT / "src/server/CountryNameService.lua",
    ("LocalScript", "CountryNameUI"): ROOT / "src/client/CountryNameUI.client.lua",
}


def cdata(code: str) -> str:
    return "<![CDATA[" + code.replace("]]>", "]]]]><![CDATA[>") + "]]>"


def main(place: Path) -> None:
    xml = place.read_text(encoding="utf-8")
    done = set()

    def swap(match: re.Match) -> str:
        cls, props = match.group(1), match.group(3)
        name = re.search(r'<string name="Name">([^<]*)</string>', props)
        key = (cls, name.group(1) if name else "")
        if key not in SCRIPTS:
            return match.group(0)
        code = SCRIPTS[key].read_text(encoding="utf-8")
        new_props, n = re.subn(
            r'<ProtectedString name="Source">.*?</ProtectedString>',
            lambda _: '<ProtectedString name="Source">' + cdata(code) + "</ProtectedString>",
            props,
            count=1,
            flags=re.S,
        )
        if n:
            done.add(key)
        return match.group(0).replace(props, new_props, 1)

    xml = re.sub(
        r'<Item class="(Script|LocalScript|ModuleScript)" referent="([^"]+)">\s*<Properties>(.*?)</Properties>',
        swap,
        xml,
        flags=re.S,
    )
    missing = set(SCRIPTS) - done
    if missing:
        sys.exit(
            f"Scripts not found in {place}: {sorted(missing)}. Nothing was written. "
            "Sync once with Rojo (or add them in Studio) so every script exists, then run this again."
        )
    place.write_text(xml, encoding="utf-8")
    print(f"Updated {len(done)} scripts in {place}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
