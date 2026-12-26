"""What the installed game lets a custom battle use: maps, races, factions, units and mounts.

Read from the game's database (``engine/gamedata.py``) and kept in the ignored cache per Steam
build, so a game update rebuilds it. Names, costs, sizes and cards are the lobby's own; no
policy, benchmark or battle reads them. ``blocked`` adds the ground each recorded map reported
as blocked, from this computer's battle records.
"""

import json
import math
import os
import re
from pathlib import Path

from twwarhammer3.engine import runtime
from twwarhammer3.engine.gamedata import CACHE, GameFiles

VERSION = 3  # raise when the stored shape changes
PRESET = "battle_preset_"  # the lobby's key for a battles_tables map
CARD = "ui\\units\\icons\\{}.png"
EXTENDED = "campaign_exclusives"
GROUND = "recorded-ground.json"


def cache_dir() -> Path:
    return CACHE / (runtime.steam_build_id() or "unknown-build")


def load(files: GameFiles | None = None, rebuild: bool = False) -> dict:
    """The catalogue of the installed build, built on first use (a few seconds)."""
    path = cache_dir() / f"catalogue-{VERSION}.json"
    if path.is_file() and not rebuild:
        return json.loads(path.read_text())
    found = build(files or GameFiles())
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(found, ensure_ascii=False))
    return found


def clean(text: str) -> str:
    """Display text without the game's colour and image marks."""
    return re.sub(r"\[\[.*?\]\]|\{\{.*?\}\}", "", text).strip()


def build(files: GameFiles) -> dict:
    names = {table: files.text(table) for table in
             ("land_units", "battles", "factions", "cultures_subcultures", "ui_unit_group_parents")}

    def name(table: str, prefix: str, key: str) -> str:
        return clean(names[table].get(f"{prefix}_{key}", "")) or key

    factions = {row["key"]: row for row in files.table("factions_tables")}
    races: dict[str, dict] = {}
    for row in files.table("custom_battle_factions_tables"):
        faction = factions.get(row["faction_key"])
        if faction:
            race = races.setdefault(faction["subculture"], {
                "name": name("cultures_subcultures", "cultures_subcultures_name",
                             faction["subculture"]), "factions": {}})
            race["factions"][faction["key"]] = name("factions", "factions_screen_name",
                                                    faction["key"])
    offered = {faction for race in races.values() for faction in race["factions"]}
    rosters: dict[str, dict] = {faction: {} for faction in sorted(offered)}
    portraits = {}
    for row in files.table("units_custom_battle_permissions_tables"):
        if row["general_portrait"]:
            portraits.setdefault(row["unit"], row["general_portrait"])
        if row["faction"] in offered:
            rosters[row["faction"]][row["unit"]] = {
                **({"lord": True} if row["general_unit"] else {}),
                **({"extended": True} if row["campaign_exclusive"] else {})}
    used = {unit for roster in rosters.values() for unit in roster}
    return {"version": VERSION, "build": runtime.steam_build_id(), "races": races,
            "rosters": rosters, "units": units(files, used, portraits, name),
            "groups": groups(files, name), "mounts": mounts(files, used), "maps": maps(files, name)}


def groups(files: GameFiles, name) -> dict:
    """The lobby's unit headings in its order."""
    parents = sorted(files.table("ui_unit_group_parents_tables"), key=lambda row: row["order"])
    return {row["key"]: name("ui_unit_group_parents", "ui_unit_group_parents_onscreen_name",
                             row["key"]) for row in parents}


def mounts(files: GameFiles, used: set) -> dict:
    found: dict[str, list] = {}
    for row in files.table("units_custom_battle_mounts_tables"):
        if {row["base_unit"], row["mounted_unit"]} <= used:
            found.setdefault(row["base_unit"], []).append(row["mounted_unit"])
    return found


def units(files: GameFiles, used: set, portraits: dict, name) -> dict:
    parent = {row["key"]: row["parent_group"] for row in files.table("ui_unit_groupings_tables")}
    spacings = {row["key"]: row for row in files.table("unit_spacings_tables")}
    land = {row["key"]: row for row in files.table("land_units_tables")}
    reach, pace = ranges(files), speeds(files)
    cards: dict[str, str] = {}
    for row in files.table("unit_variants_tables"):
        if row["unit_card"] and (not row["faction"] or row["unit"] not in cards):
            cards[row["unit"]] = row["unit_card"]
    found = {}
    for row in files.table("main_units_tables"):
        if row["unit"] not in used:
            continue
        body = land[row["land_unit"]]
        spacing = spacings.get(body["spacing"]) or {}
        found[row["unit"]] = {
            "name": name("land_units", "land_units_onscreen_name", row["land_unit"]),
            "cost": row["multiplayer_cost"], "men": row["num_men"], "caste": row["caste"],
            "group": parent.get(row["ui_unit_group_land"]), "class": body["class"],
            "card": picture(files, cards.get(row["unit"]), portraits.get(row["unit"])),
            "renown": row["is_renown"],
            "mount": row["mount"], "engines": body["num_engines"], "ranks": body["rank_depth"],
            "range": reach(body), "speed": pace(body),
            "spacing": [round(spacing.get(f"close_formation_spacing_{axis}", 0), 2)
                        for axis in ("horizontal", "vertical")]}
    return found


# On 2026-12-26 these ranges equalled the engine's own reading for 164 of 169 unit types in
# recorded battles; the other five carry a range bonus. Running speeds matched for 143: some
# Skaven read a tenth slower than the table, and flyers fly. They are hints for placing units.
def ranges(files: GameFiles):
    """A function from a land unit to the range of its main missile weapon, in metres."""
    weapons = {row["key"]: row["default_projectile"]
               for row in files.table("missile_weapons_tables")}
    shots = {row["key"]: row["effective_range"] for row in files.table("projectiles_tables")}
    engines = {row["key"]: row["missile_weapon"]
               for row in files.table("battlefield_engines_tables")}

    def reach(body: dict) -> int:
        weapon = body["primary_missile_weapon"]
        if weapon not in weapons:
            weapon = engines.get(body["engine"])
        return shots.get(weapons.get(weapon), 0)

    return reach


def speeds(files: GameFiles):
    """A function from a land unit to its running or flying speed, in metres a second."""
    bodies = {row["key"]: row for row in files.table("battle_entities_tables")}
    beasts = {row["key"]: row["entity"] for row in files.table("mounts_tables")}
    engines = {row["key"]: row["battle_entity"]
               for row in files.table("battlefield_engines_tables")}

    def pace(body: dict) -> float:
        moves = bodies.get(beasts.get(body["mount"]) or engines.get(body["engine"])
                           or body["man_entity"]) or {}
        return round(max(moves.get("run_speed", 0), moves.get("fly_speed", 0)), 1)

    return pace


def picture(files: GameFiles, card: str | None, portrait: str | None) -> str | None:
    """The lobby's picture of a unit. Characters have a portrait, and often only a placeholder
    among the unit cards."""
    wanted = []
    if portrait:
        portrait = portrait.lower().replace("/", "\\")
        wanted = [portrait.replace("\\portholes\\", "\\units\\"), portrait]
    if card:
        wanted.append(CARD.format(card))
    return next((path for path in wanted if path.lower() in files.index("ui")), None)


def maps(files: GameFiles, name) -> dict:
    """Every map the single-player lobby lists, by lobby key, with its battle type."""
    return {PRESET + row["key"]: {
        "name": name("battles", "battles_localised_name", row["key"]).lstrip("– "),
        "type": row["type"],
        "specification": row["specification"], "catchment_name": row["catchment_name"],
        "picture": row["screenshot_path"], "players": row["team_size_1"] + row["team_size_2"]}
        for row in files.table("battles_tables") if row["release"] and row["singleplayer"]}


def footprint(unit: dict, scale: float, width: float) -> float:
    """About how deep a unit stands at an ordered width, in metres, from its close spacing. For
    drawing and overlap warnings: the engine forms units up itself."""
    across, deep = unit["spacing"]
    men = max(1, round(unit["men"] * scale)) if unit["men"] > 1 else 1
    if men < 8 or unit["engines"] or not across or not deep:
        return 12.0
    return max(math.ceil(men / max(1, int(width / across))) * deep, 3.0)


def usual_width(unit: dict, scale: float) -> int:
    """A starting width for a new unit: the game's own number of ranks, 10 to 60 m."""
    across = unit["spacing"][0] or 1.5
    men = max(1, round(unit["men"] * scale))
    return round(min(max(men / max(unit["ranks"], 1) * across, 10), 60))


def recorded(jobs: Path) -> dict:
    """The terrain grid the engine reported on each map with a recorded battle: what ``remember``
    kept, and one battle per map under ``jobs``, searched again when a job was added."""
    path = CACHE / GROUND
    found = json.loads(path.read_text()) if path.is_file() else {}
    if path.is_file() and (not jobs.is_dir() or jobs.stat().st_mtime < path.stat().st_mtime):
        return found
    for folder, children, names in os.walk(jobs):
        if "manifest.json" not in names:
            continue
        episodes = sorted(child for child in children if child.startswith("episode-"))
        children[:] = []
        try:
            scenario = json.loads(Path(folder, "manifest.json").read_text()).get("scenario") or {}
        except ValueError:
            continue
        key = scenario.get("map")
        if not key or key in found:
            continue
        for episode in episodes:
            grid = first_grid(Path(folder, episode, "trace.jsonl"))
            if grid:
                found[key] = {**grid, "source": f"{Path(folder).name}/{episode}"}
                break
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(found))
    return found


def remember(key: str, terrain: dict, source: str) -> None:
    """Keep the ground of a battle that is not a job, such as a watched one, for its map."""
    path = CACHE / GROUND
    found = json.loads(path.read_text()) if path.is_file() else {}
    grid = usable(terrain)
    if grid and key not in found:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({**found, key: {**grid, "source": source}}))


def usable(terrain: dict) -> dict | None:
    """The parts of an observation's terrain that a map needs, if it has them all."""
    if not terrain.get("rows") or not terrain.get("bounds"):
        return None
    return {key: terrain[key] for key in ("x0", "z0", "cell_m", "rows", "bounds")}


def first_grid(trace: Path, lines: int = 60) -> dict | None:
    try:
        with trace.open() as file:
            for _, line in zip(range(lines), file, strict=False):
                grid = usable((json.loads(line).get("observation") or {}).get("terrain") or {})
                if grid:
                    return grid
    except (OSError, ValueError):
        return None
    return None
