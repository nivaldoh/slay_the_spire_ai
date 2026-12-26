"""Make, check and save custom battle scenarios without starting the game.

``problems`` finds what would stop a declared scenario at its launch checks, or make it a
different battle from the drawn one; ``save`` writes one into the scenario files;
``from_battle`` turns a recorded or hand-placed battle into a scenario. The browser editor
(``battle/editor.py``) and ``scenario`` commands use them; the owner's guide is
docs/twwarhammer3/battle-editor.md. A battle that passes here is still untested in the game.
"""

import csv
import json
import math
import re
import threading
from collections import Counter
from pathlib import Path

from twwarhammer3.battle import catalogue as lobby
from twwarhammer3.battle import reserve, setup
from twwarhammer3.controllers import local_command
from twwarhammer3.engine import relief
from twwarhammer3.engine.gamedata import GameFiles
from twwarhammer3.results.register import JOBS_ROOT

FILE = "custom.json"  # the scenario file for battles made here
NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
LOBBY_LIMIT = 20  # units a side
# JUDGEMENT?: New battle settings — Claude, 2026-12-26: a new battle starts from the settings most
# candidate scenarios of 2026-11 declare (normal AI, 20,000 funds, 20 minutes, large units, stat
# modifier 1.0). The editor shows each one and the owner changes them per battle.
EXPECT = {"battle_type": "land_normal", "difficulty": "ai_level_normal", "funds": "funds_custom",
          "funds_amount": 20000, "time_limit_s": 1200, "ai_stats_modifier": 1.0,
          "unit_scale": 0.75, "realism": False, "player_defends": False}
DIFFICULTIES = {"ai_level_easy": "Easy", "ai_level_normal": "Normal", "ai_level_hard": "Hard",
                "ai_level_very_hard": "Very hard"}
SIDES = {"player": "friendly", "enemy": "enemy"}


def problems(scenario: dict, catalogue: dict, ground=None) -> list[dict]:
    """What is wrong with a two-sided scenario: ``{"level": "error" | "warning", "text", "side"?,
    "unit"? (index in that side's list)}``. An error is a refusal by the lobby or by ``play``'s
    checks of a scenario; a warning is something to look at. What depends on the job (its name,
    controller and committed files) is left to ``play``. ``ground`` is a ``Ground`` for the map."""
    found: list[dict] = []

    def add(level: str, text: str, side: str | None = None, unit: int | None = None) -> None:
        found.append({"level": level, "text": text, **({"side": side} if side else {}),
                      **({"unit": unit} if unit is not None else {})})

    kind = scenario.get("battle_type", "classic")
    chosen = catalogue["maps"].get(scenario.get("map"))
    if not chosen:
        add("error", "Pick a map." if not scenario.get("map")
            else f"The game has no map {scenario['map']}.")
    elif chosen["type"] != kind:
        add("error", f"{chosen['name']} is a {chosen['type']} map; this battle is {kind}.")
    if isinstance(scenario.get("enemy"), dict):
        for side in SIDES:
            army_problems(scenario, side, catalogue, add)
            place_problems(scenario, side, catalogue, ground, add)
        rule_problems(scenario, add)
    if any(row["level"] == "error" for row in found):
        return found  # the launch checks would only repeat these in their own words
    config = {"episode_timeout": None, "run_timeout": None, "start_timeout": 900, "episodes": 1}
    try:
        setup.fill_timeouts(scenario, config)
        setup.validate_declaration(scenario, config)
        setup.menu_checks(scenario)
    except (KeyError, TypeError, ValueError) as error:
        reason = f"missing {error}" if isinstance(error, KeyError) else str(error)
        add("error", f"The launch checks refuse this battle: {reason}")
    return found


def rule_problems(scenario: dict, add) -> None:
    """Settings that go with one battle type or with one army list."""
    kind = scenario.get("battle_type", "classic")
    if kind in ("domination", "survival") and not all(
            scenario[side].get("reinforcements") for side in SIDES):
        add("error", f"A {kind} battle does not start without reinforcements on both sides, which"
                     " the editor cannot add.")
    if kind == "siege" and "siege_equipment" not in scenario:
        add("warning", "The attacker keeps the rams and towers the lobby held last, because this"
                       " battle does not say which it brings.")
    pieces = [key for key, number in (scenario.get("siege_equipment") or {}).items() if number]
    attacker = scenario.get(scenario.get("attacker")) or {}
    race = siege_race(attacker.get("subculture") or "")
    if any(not race or not key.startswith(f"{race}_") for key in pieces):
        add("error", "The siege equipment belongs to another race than the attacker's.")
    if scenario.get("reserve"):
        try:
            reserve.materialize(scenario)
        except (IndexError, KeyError, TypeError, ValueError) as error:
            add("error", "The held-back units are named by their place in the enemy's list, and"
                         f" this list no longer fits: {error}", "enemy")
    if scenario.get("communication"):
        slots = sum(map(len, local_command.GROUP_SLOTS.values()))
        placed = len((scenario.get("deployment") or {}).get("friendly") or [])
        if placed != slots:
            add("error", f"The captains' groups name {slots} placed units and your army has"
                         f" {placed}.", "player")


def siege_race(subculture: str) -> str | None:
    """The race's prefix in the game's siege vehicle keys, if it has any."""
    code = re.search(r"_sc_([a-z]{3})_", subculture)
    return code[1] if code and code[1] in setup.SIEGE_RACES else None


def army_problems(scenario: dict, side: str, catalogue: dict, add) -> None:
    army = scenario[side]
    cards = army.get("units") or []
    faction = army.get("recruitment_faction", army.get("faction"))
    race = catalogue["races"].get(army.get("subculture"))
    if not race or army.get("faction") not in race["factions"]:
        add("error", "Pick a race and a faction of that race.", side)
        return
    if not cards:
        add("error", "This army has no units.", side)
        return
    if len(cards) > LOBBY_LIMIT:
        add("error", f"{len(cards)} units; the lobby takes {LOBBY_LIMIT}.", side)
    roster = catalogue["rosters"].get(faction, {})
    for index, unit in enumerate(cards):
        if unit not in roster:
            name = catalogue["units"].get(unit, {}).get("name", unit)
            add("error", f"{name} is not in this faction's custom battle roster.", side, index)
        elif roster[unit].get("lord") and index:
            add("error", "The lord must be the first unit of the army.", side, index)
    for index, mounted in (army.get("mounts") or {}).items():
        if int(index) < len(cards) and mounted not in catalogue["mounts"].get(cards[int(index)],
                                                                             []):
            add("error", f"{mounted} is not a mount of that character.", side, int(index))
    has_lord = bool(roster.get(cards[0], {}).get("lord"))
    if has_lord == (army.get("lord") is False):
        add("error", "The army starts with a lord but is marked as having none." if has_lord else
            "The army has no lord: mark it as lordless, or put a lord first.", side)
    try:
        cost = army_cost(army, catalogue)
    except ValueError:
        return  # already refused by the launch checks
    funds = (scenario.get("expect") or {}).get("funds_amount")
    if (scenario.get("expect") or {}).get("funds") == "funds_custom" and funds and cost > funds:
        add("error", f"This army costs {cost:,} and the battle gives {funds:,}.", side)


def army_cost(army: dict, catalogue: dict) -> int:
    """Unit prices only: what the lobby adds for experience ranks is not in the tables read."""
    return sum(catalogue["units"].get(unit, {}).get("cost", 0) for unit in setup.battle_units(army))


def place_problems(scenario: dict, side: str, catalogue: dict, ground, add) -> None:
    places = (scenario.get("deployment") or {}).get(SIDES[side]) or []
    scale = (scenario.get("expect") or {}).get("unit_scale") or 1
    boxes = []
    for index, place in enumerate(places):
        unit = catalogue["units"].get(place.get("type"))
        if not unit or not all(isinstance(place.get(key), (int, float))
                               for key in ("x", "z", "bearing", "width")):
            continue
        box = corners(place, lobby.footprint(unit, scale, place["width"]))
        boxes.append((index, unit["name"], box))
        if ground:
            state = ground.at(box)
            if state == "outside":
                add("error" if ground.sure else "warning",
                    f"{unit['name']} stands outside the battlefield.", side, index)
            elif state:
                add("warning", f"{unit['name']} stands on {state} ground.", side, index)
    for position, (index, name, box) in enumerate(boxes):
        for _, other, second in boxes[position + 1:]:
            if overlap(box, second):
                add("warning", f"{name} overlaps {other}.", side, index)
                break


def corners(place: dict, depth: float) -> list[tuple[float, float]]:
    """A unit's rectangle: its place is the middle, its width runs across its facing."""
    angle = math.radians(place["bearing"])
    ahead, right = (math.sin(angle), math.cos(angle)), (math.cos(angle), -math.sin(angle))
    half, deep = place["width"] / 2, depth / 2
    return [(place["x"] + right[0] * half * a + ahead[0] * deep * b,
             place["z"] + right[1] * half * a + ahead[1] * deep * b)
            for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]


def overlap(first: list, second: list) -> bool:
    """Whether two rectangles share more than an edge (separating axes)."""
    for box in (first, second):
        for index in range(2):
            axis = (box[index + 1][0] - box[index][0], box[index + 1][1] - box[index][1])
            size = math.hypot(*axis) or 1
            spans = [[(x * axis[0] + z * axis[1]) / size for x, z in shape]
                     for shape in (first, second)]
            if (min(max(spans[0]), max(spans[1])) - max(min(spans[0]), min(spans[1]))) < 1:
                return False
    return True


class Ground:
    """A map's battlefield edge and bad ground, from the game's hills and from a recorded battle."""

    def __init__(self, hills: relief.Relief | None = None, recorded: dict | None = None):
        self.hills, self.recorded = hills, recorded
        self.bounds = (recorded or {}).get("bounds") or (hills.bounds if hills else None)
        self.sure = bool(recorded) or hills is None or hills.sure

    def at(self, box: list[tuple[float, float]]) -> str | None:
        """'outside', 'blocked' (the engine said so in a recorded battle), 'steep' or None."""
        middle = (sum(x for x, _ in box) / len(box), sum(z for _, z in box) / len(box))
        if self.bounds and not (self.bounds["min_x"] <= middle[0] <= self.bounds["max_x"]
                                and self.bounds["min_z"] <= middle[1] <= self.bounds["max_z"]):
            return "outside"
        points = [middle, *(((x + middle[0]) / 2, (z + middle[1]) / 2) for x, z in box)]
        if self.recorded and any(self.blocked(*point) for point in points):
            return "blocked"
        if self.hills and any(self.hills.slope(*point) > relief.STEEP for point in points):
            return "steep"
        return None

    def blocked(self, x: float, z: float) -> bool:
        grid = self.recorded
        half = grid["cell_m"] / 2
        column = int((x - grid["x0"] + half) // grid["cell_m"])
        row = int((z - grid["z0"] + half) // grid["cell_m"])
        rows = grid["rows"]
        return 0 <= row < len(rows) and 0 <= column < len(rows[row]) and rows[row][column] == "#"


def found_ground(files: GameFiles, chosen: dict | None, recorded: dict | None) -> Ground:
    place = relief.find(files, chosen, (recorded or {}).get("bounds")) if chosen else None
    return Ground(relief.Relief(files, place) if place else None, recorded)


def steep_grid(hills: relief.Relief, cell_m: int = 16) -> dict:
    """Steep ground over a map in the shape of a recorded terrain grid."""
    edge = hills.bounds
    x0, z0 = edge["min_x"] + cell_m / 2, edge["min_z"] + cell_m / 2
    columns = int((edge["max_x"] - edge["min_x"]) // cell_m)
    lines = int((edge["max_z"] - edge["min_z"]) // cell_m)
    return {"x0": x0, "z0": z0, "cell_m": cell_m, "rows": [
        "".join("#" if hills.slope(x0 + column * cell_m, z0 + line * cell_m) > relief.STEEP
                else "." for column in range(columns)) for line in range(lines)]}


class Maps:
    """Hills and recorded ground per map, read once each."""

    def __init__(self, files: GameFiles, catalogue: dict, jobs: Path):
        self.files, self.catalogue = files, catalogue
        self.recorded = lobby.recorded(jobs)
        self._found: dict[str, Ground] = {}
        self._lock = threading.Lock()

    def ground(self, key: str) -> Ground:
        with self._lock:
            if key not in self._found:
                chosen = self.catalogue["maps"].get(key)
                self._found[key] = found_ground(self.files, chosen, self.recorded.get(key))
            return self._found[key]

    def describe(self, key: str) -> dict:
        """What the page draws for a map: its edge, bad ground and where the hills picture lies."""
        ground = self.ground(key)
        hills = ground.hills
        answer = {"bounds": ground.bounds, "hills": None, "blocked": None, "recorded": False,
                  "sure": ground.sure}
        if hills:
            step = relief.STEP_M
            answer["hills"] = {"x": hills.x0, "z": hills.z0, "width": len(hills.rows[0]) * step,
                               "height": len(hills.rows) * step,
                               "ground": [[round(value) for value in row[::8]]
                                          for row in hills.rows[::8]], "ground_m": 8 * step}
        if ground.recorded:
            answer.update(recorded=True, blocked={key: ground.recorded[key]
                                                  for key in ("x0", "z0", "cell_m", "rows")})
        elif hills:
            answer["blocked"] = steep_grid(hills)
        return answer

    def picture(self, key: str) -> bytes:
        path = lobby.cache_dir() / "hills" / f"{key}.png"
        if not path.is_file():
            hills = self.ground(key).hills
            if not hills:
                raise KeyError(key)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(hills.png())
        return path.read_bytes()


# What says how an entry is judged and recorded, and not how the battle is set up. A battle made
# from another one leaves these behind, so a copy never counts as part of a benchmark suite.
RECORD = ("benchmark", "scoring", "construction_profile", "calibration_change", "content",
          "loadouts", "protected", "name", *setup.OWN)


def copied(entry: dict) -> dict:
    """The battle in ``entry`` as the start of a new one."""
    scenario = {key: value for key, value in entry.items() if key not in RECORD}
    if entry.get("benchmark"):
        scenario["behaviour_defaults"] = True  # a suite battle starts with the same stances
    return scenario


def written(name: str) -> Path | None:
    """The scenario file that holds an entry of this name."""
    for path in sorted(setup.SCENARIOS_PATH.glob("*.json")):
        if name in json.loads(path.read_text()):
            return path
    return None


def played(name: str, results: Path) -> int:
    """Battles of this scenario in the results register."""
    if not results.is_file():
        return 0
    with results.open(newline="") as file:
        return sum(row.get("scenario") == name for row in csv.DictReader(file))


def save(name: str, scenario: dict, results: Path, replace: bool = False) -> Path:
    """Write ``scenario`` as entry ``name`` of ``custom.json`` with status ``candidate``. A name in
    another file, or one with battles in the register, is refused, declared or not: its results
    would stop describing the battle its name stands for. So is an entry past ``candidate``."""
    if not NAME.fullmatch(name):
        raise ValueError("Use lower-case letters, digits and hyphens for the name.")
    path = setup.SCENARIOS_PATH / FILE
    home = written(name)
    if home and home.name != FILE:
        raise ValueError(f"{name} is already in {home.name}. Save under a new name.")
    if played(name, results):
        raise ValueError(f"{name} already has recorded battles. Save under a new name, so those"
                         " results keep their battle.")
    entries = json.loads(path.read_text()) if path.is_file() else {}
    if home and not open_to_change(entries[name]):
        raise ValueError(f"{name} is no longer an open candidate. Save under a new name.")
    if home and not replace:
        raise FileExistsError(f"{name} already exists.")
    entry = {key: value for key, value in scenario.items() if key not in setup.OWN}
    entry.update(name=name, status="candidate", split="development")
    entries[name] = ordered(entry)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(pretty(entries) + "\n")
    temporary.replace(path)
    return path


def open_to_change(entry: dict) -> bool:
    """Whether an entry of ``custom.json`` is still in the state ``save`` wrote it in: nobody has
    reviewed, numbered or reserved it."""
    return {key: entry[key] for key in setup.OWN if key in entry} == {
        "status": "candidate", "split": "development"}


ORDER = ("name", "family", "tests", "brief", "status", "split", "battle_type", "attacker", "map",
         "expect", "player", "enemy", "deployment")


def ordered(entry: dict) -> dict:
    return {key: entry[key] for key in (*(k for k in ORDER if k in entry),
                                       *(k for k in entry if k not in ORDER))}


def pretty(value, indent: int = 0) -> str:
    """JSON with one unit or place to a line, so a change to one shows as one line in Git."""
    flat = json.dumps(value, ensure_ascii=False)
    if not isinstance(value, (dict, list)) or not value or len(flat) + indent <= 96:
        return flat
    pad = " " * (indent + 1)
    if isinstance(value, dict):
        lines = [f"{pad}{json.dumps(key, ensure_ascii=False)}: {pretty(item, indent + 1)}"
                 for key, item in value.items()]
        return "{\n" + ",\n".join(lines) + "\n" + " " * indent + "}"
    return ("[\n" + ",\n".join(pad + pretty(item, indent + 1) for item in value)
            + "\n" + " " * indent + "]")


def from_battle(observation: dict, map_key: str, catalogue: dict) -> dict:
    """A scenario that repeats a battle's start, from its first observation.

    Every unit's place comes from ``setup.deployment_reading``, which the mod publishes for a
    declared deployment and in a ``launch --watch`` session. Funds, time limit and AI difficulty
    are not in an observation and take the new-battle settings, with more funds if an army costs
    more. A siege keeps its type but not its rams and towers: name them in the editor."""
    reading = (observation.get("setup") or {}).get("deployment_reading") or {}
    if reading.get("error") or not reading.get("friendly") or not reading.get("enemy"):
        raise ValueError("This battle has no reading of every unit's place. Record it with"
                         " 'launch --watch', or use a battle that declared its deployment.")
    chosen = catalogue["maps"].get(map_key)
    if not chosen:
        raise ValueError(f"the game has no map {map_key}")
    settings = observation["setup"]
    kind = setup.ENGINE_TYPES.get(chosen["type"])
    seen = (observation.get("mode") or {}).get("type")
    if not kind or seen and seen != kind:
        raise ValueError(f"{chosen['name']} is a {chosen['type']} map and the battle was"
                         f" {seen or 'of a type the lobby cannot start'}")
    expect = {**EXPECT, "battle_type": kind}
    for key in ("unit_scale", "realism", "player_defends"):
        if settings.get(key) is not None:
            expect[key] = settings[key]
    modifiers = set(settings.get("army_ai_stats_modifiers") or [])
    if len(modifiers) == 1:
        expect["ai_stats_modifier"] = round(modifiers.pop(), 3)
    scenario = {"battle_type": chosen["type"], "map": map_key,
                "attacker": "enemy" if expect["player_defends"] else "player", "expect": expect,
                "behaviour_defaults": True, "deployment": {}}
    ranks = settings.get("unit_experience") or {}
    for side, group in SIDES.items():
        faction = observation["armies"][side]["faction"]
        scenario[side], order = army_of(reading[group], faction, ranks.get(group) or [], catalogue)
        scenario["deployment"][group] = [
            {"type": unit["type"], **{key: tidy(unit[key]) for key in
                                      ("x", "z", "bearing", "width")}} for unit in order]
    dearest = max(army_cost(scenario[side], catalogue) for side in SIDES)
    expect["funds_amount"] = max(expect["funds_amount"], math.ceil(dearest / 500) * 500)
    return scenario


def tidy(value: float) -> float | int:
    rounded = round(value, 1)
    return int(rounded) if rounded == int(rounded) else rounded


def army_of(units: list[dict], faction: str, ranks: list[dict],
            catalogue: dict) -> tuple[dict, list[dict]]:
    """The army declaration behind the units seen in battle, and those units in its order."""
    subculture = next((race for race, entry in catalogue["races"].items()
                       if faction in entry["factions"]), None)
    if not subculture:
        raise ValueError(f"{faction} is not a custom battle faction")
    if any(unit.get(key) is None for unit in units for key in ("type", "x", "z", "bearing",
                                                               "width")):
        raise ValueError("a unit's place, facing or width is missing from this recording"
                         " (battles recorded before 2026-11-05 have no facing or width)")
    roster = catalogue["rosters"][faction]
    riders = {mounted: base for base, options in catalogue["mounts"].items()
              for mounted in options if base in roster}
    cards = [(riders.get(unit["type"], unit["type"]), unit) for unit in units]
    # A stable sort: the lord first, everything else as the engine listed it.
    cards.sort(key=lambda pair: not roster.get(pair[0], {}).get("lord"))
    army = {"subculture": subculture, "faction": faction, "units": [card for card, _ in cards]}
    if not roster.get(cards[0][0], {}).get("lord"):
        army["lord"] = False
    mounts = {str(index): unit["type"] for index, (card, unit) in enumerate(cards)
              if card != unit["type"]}
    if mounts:
        army["mounts"] = mounts
    left = Counter((row.get("type"), row.get("rank")) for row in ranks)
    experience = {}
    for index, (_, unit) in enumerate(cards):
        rank = max((rank for (kind, rank), count in left.items()
                    if kind == unit["type"] and count), default=0)
        left[unit["type"], rank] -= 1
        if rank:
            experience[str(index)] = rank
    if experience:
        army["experience"] = experience
    return army, [unit for _, unit in cards]


def first_observation(path: Path) -> tuple[dict, str | None]:
    """An episode's first observation with every unit's place, and its scenario's map."""
    manifest = path.parent / "manifest.json"
    scenario = json.loads(manifest.read_text()).get("scenario") or {} if manifest.is_file() else {}
    with (path / "trace.jsonl").open() as trace:
        for line in trace:
            observation = json.loads(line).get("observation") or {}
            if (observation.get("setup") or {}).get("deployment_reading"):
                return observation, scenario.get("map")
    raise ValueError(f"{path} has no reading of every unit's place")


def find_map(wanted: str, catalogue: dict) -> str:
    """A map's lobby key from its key or part of its name."""
    maps = catalogue["maps"]
    if wanted in maps:
        return wanted
    words = wanted.lower().split()
    named = [key for key, entry in maps.items()
             if all(word in entry["name"].lower() for word in words)]
    exact = [key for key in named if maps[key]["name"].lower() == wanted.lower()]
    found = exact if len(exact) == 1 else named
    if len(found) == 1:
        return found[0]
    listed = "".join(f"\n  {key}  {maps[key]['name']} ({maps[key]['type']})" for key in found[:20])
    raise ValueError(f"{len(found)} maps match {wanted!r}{':' if found else ''}{listed}")


def same_ground(hills: relief.Relief | None, terrain: dict) -> bool | None:
    """Whether a battle's own terrain reading fits a map's hills: the same edge, and the steep
    cells mostly blocked in the battle. None when that cannot tell: a map without hills, or with
    fewer than 10 steep cells (many maps share one size)."""
    if not hills:
        return None
    seen = Ground(recorded=terrain)
    if any(abs(hills.bounds[key] - seen.bounds[key]) > 2 for key in seen.bounds):
        return False
    cells = [(terrain["x0"] + column * terrain["cell_m"], terrain["z0"] + row * terrain["cell_m"])
             for row, line in enumerate(terrain["rows"]) for column in range(len(line))]
    steep = [cell for cell in cells if hills.slope(*cell) > relief.STEEP]
    if len(steep) < 10:
        return None
    return sum(seen.blocked(*cell) for cell in steep) >= 0.7 * len(steep)


def import_battle(name: str, start: Path, map_name: str | None, results: Path) -> tuple[Path, str]:
    """``scenario import``: save the start of an episode, or of a watched battle, as ``name``. An
    episode's manifest names its map; a watched start's map is the owner's word, held against the
    ground the game reported and kept for the map only when that ground confirms it."""
    files = GameFiles()
    catalogue = lobby.load(files)
    if start.is_dir():
        observation, key = first_observation(start)
    else:
        observation, key = json.loads(start.read_text()), None
    if map_name:
        wanted = find_map(map_name, catalogue)
        if key and wanted != key:
            raise ValueError(f"this episode was played on {map_title(catalogue, key)},"
                             f" not {map_title(catalogue, wanted)}")
        confirmed, key = bool(key), wanted
    else:
        confirmed = True
    if not key:
        raise ValueError("name the battle's map with --map 'MAP NAME'")
    scenario = from_battle(observation, key, catalogue)
    terrain = lobby.usable(observation.get("terrain") or {})
    ground = found_ground(files, catalogue["maps"][key], terrain)
    same = same_ground(ground.hills, terrain) if terrain else None
    if same is False:
        raise ValueError(f"the battle's ground does not look like {map_title(catalogue, key)}")
    found = problems(scenario, catalogue, ground)
    if any(row["level"] == "error" for row in found):
        raise ValueError(f"nothing saved\n{describe(name, found)}")
    path = save(name, scenario, results)
    if terrain and (confirmed or same):
        lobby.remember(key, terrain, str(start))
        return path, describe(name, found)
    return path, (describe(name, found) + f"\nThe recording cannot confirm that the map was "
                  f"{map_title(catalogue, key)}. Look at it in the editor.")


def map_title(catalogue: dict, key: str) -> str:
    return catalogue["maps"].get(key, {}).get("name", key)


def describe(name: str, found: list[dict]) -> str:
    if not found:
        return f"{name}: ready to try in the game"
    return "\n".join(f"{name}: {row['level']}: "
                     + (f"{row['side']}: " if row.get("side") else "") + row["text"]
                     for row in found)


def check_report(names: list[str]) -> tuple[str, int]:
    """``scenario check``: every named battle's problems, and how many are errors."""
    declared = {name: entry for name, entry in setup.scenarios().items() if entry.get("expect")}
    unknown = sorted(set(names) - set(declared))
    if unknown:
        raise ValueError(f"no declared battle named {', '.join(unknown)}")
    files = GameFiles()
    catalogue = lobby.load(files)
    maps, lines, errors = Maps(files, catalogue, JOBS_ROOT), [], 0
    for name in names or [name for name, entry in declared.items()
                          if entry["status"] != "retired"]:
        entry = declared[name]
        found = problems(entry, catalogue, maps.ground(entry["map"]))
        errors += sum(row["level"] == "error" for row in found)
        lines.append(describe(name, found))
    return "\n".join(lines), errors


def listing(retired: bool = False) -> str:
    """``scenario list``: one line a battle, by file."""
    catalogue = lobby.load()
    lines = []
    declared = setup.scenarios()
    for path in sorted(setup.SCENARIOS_PATH.glob("*.json")):
        rows = [(name, declared[name]) for name in json.loads(path.read_text())
                if declared[name].get("expect")
                and (retired or declared[name]["status"] != "retired")]
        if rows:
            lines.append(path.name)
        for name, entry in rows:
            armies = " against ".join(
                f"{len(army['units'])} {catalogue['races'][army['subculture']]['name']}"
                f" ({army_cost(army, catalogue):,})" for army in setup.sides(entry)
                if army.get("units"))
            lines.append(f"  {name:38} {entry['status']:9} {armies}, "
                         f"{catalogue['maps'].get(entry['map'], {}).get('name', entry['map'])}")
    return "\n".join(lines)
