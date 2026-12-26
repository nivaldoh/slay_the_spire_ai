"""Custom battle setup from a scenario: loading, lobby steps and the benchmark checks.

Setup data never enters policy inputs. The entries are in configs/twwarhammer3/scenarios/, one
file per family (``entries``). The fields of an entry, and what reads them:

- ``base``: another entry this one copies. Dicts merge key by key; lists and other values
  replace (``scenarios``).
- ``player`` and ``enemy``: the armies. ``enemy`` is one army, a list of them
  (free-for-all) or null (survival, whose waves the game brings) (``sides``). Each army
  has: ``subculture`` (the race); ``faction`` (pins banner and recruitment cards; required
  with explicit ``units``, else the game picks one); ``units`` (recruitment cards, the lord
  first, or null for the Autogenerate army button); ``lord`` (false: a lordless roster
  whose first card is an ordinary unit; it relies on the profile's "allow no lord" lobby
  setting); ``mounts`` (zero-based recruitment index to mounted unit key, selected and
  verified in the lobby); ``experience`` (zero-based recruitment index to rank 0–9; omitted
  ranks are zero); ``recruitment_faction`` (card namespace when it differs from the
  selected banner); ``reinforcements`` (null for autogeneration, or an explicit list of
  non-lord unit cards, selected and read back in the lobby).
- ``map``: without it the lobby keeps the last map of the battle type.
- ``battle_type``: the lobby battle type, classic by default; when set, the first
  observation must show its engine type (``expected_mode``).
- ``attacker``: ``"player"`` or ``"enemy"``; the lobby swaps the teams to match, and the
  first observation must show the player's role.
- ``siege_equipment``: in a two-sided siege that names its ``attacker``, the attacking
  slot's equipment as {vehicle key: count}, each key and cap from the game's custom-battle
  table (``SIEGE_EQUIPMENT_CAPS``); {} means none. Just before Start the single-player lobby
  (``scenario_steps``) removes every piece that slot holds, adds the declared ones and reads
  back the total and each key's count (``siege_equipment_steps``); a hosted multiplayer lobby
  (``configure_steps``) refuses the field. Without the field the lobby keeps whatever
  equipment it had. The field needs ``private_record``: the battle's first observations
  carry its siege vehicles in ``setup.assault_equipment``, and ``check_battle`` requires their
  keys to be the declared pieces.
- ``private_record``: true in a two-sided battle turns on the evaluator-only all-unit record
  (``record_private`` in the battle Lua), one frame per engine second in its own file, which
  the episode copies to ``private.jsonl`` (fields in ``capture.copy_private_record``). No
  policy input, observation or replay frame carries it.
- ``siege_assault``: true in a two-sided siege the player attacks turns on the siege-attack
  interface: ``mode.fortifications`` (gates g1.., wall pieces w1.., towers t1.., with health and
  a tower's owner), ``mode.vehicles`` (our siege vehicles and their crews),
  ``mode.enemy_structures`` (enemy-built towers and barricades, finished ones only), ``on_wall``
  on our units and visible enemies, ``can_climb`` and ``can_siege`` on ours, and the
  ``besiege`` and ``attack_building`` orders (``protocol.validate_orders``). The battle's
  ``setup.siege_assault`` must read ok (``check_battle``). Without it a siege reads as before.
- ``reserve``: a scripted opponent profile (``battle/reserve.py``): B's versions 1-2, or the
  version 3 ``waves`` profile that holds groups of enemy deployment slots and releases them.
- ``withheld``: words (lower case) that no controller may read. The observation's ``job``
  field reaches every controller, so ``play`` and the owner's recorder refuse a job whose
  name holds one (``check_job``); a scenario's boundary test checks its rendered inputs.
- ``random``: ``load_scenario`` draws a map and each side's race and autogenerates the
  armies. Such an entry may set ``battle_type``, ``attacker``, ``enemies`` (AI sides, 1 by
  default) and ``reinforcements`` (true: every side gets a reinforcing army).
- ``expect``: declares a benchmark, which must pin its map, factions and rosters
  (``validate_declaration``). The lobby sets ``funds``, ``funds_amount`` (with
  funds_custom), ``time_limit_s`` (1200, 2400 or 3600; null, with ``timer_enabled`` false,
  for survival/domination, whose hidden lobby timer is not a battle deadline),
  ``ai_stats_modifier``, ``difficulty``, ``unit_scale`` and ``realism`` (``menu_checks``),
  and reads them back with the lobby ``battle_type``; ``expect.battle_type`` must be that
  mode's engine type (``ENGINE_TYPES``). These lobby settings can persist into ordinary
  play. The battle independently checks ``unit_scale``, ``realism``, ``player_defends``,
  every army's ``ai_stats_modifier`` and, for a null ``time_limit_s``, that no countdown
  runs (``check_battle``).
- ``behaviour_defaults``: apply the existing friendly benchmark toggles and read both
  armies back, without selecting a benchmark scorer or restricting controllers.
- ``protected``: unit types whose survival the report and replay measure.
- ``scoring``: ``"contact"`` for a card that counts only contact wins; the play loop adds
  it to the controller's ``mode`` and the model prompt says a timer win does not count.
- ``custom``: the versioned battery-evacuation rules, asset ids, extraction zone and
  deadline; optional ``deployment`` maps friendly/enemy ids to authored positions.
  Only public rules/progress enter ``mode.custom``; deployment remains private setup.
- ``deployment``: authored positions for a plain battle ({"friendly": [{"type", "x", "z",
  "bearing", "width"}], "enemy": [...]}), the whole roster by type: the engine numbers units
  in its own order, so an id says nothing about a unit's type. ``check_battle`` reads them back.
- ``communication``: C's versioned local-command arm; ``local_team`` and ``configured``
  enforce its member interface. It changes Python sensing/channels, not Lua's opponent.
- ``name``, ``family``, ``brief``, ``split``, ``status``: report labels (the HTML report
  shows only scenarios with started trials; its reader text is in report_notes.json);
  ``export.py`` also groups rows by ``family`` and holds out rows whose ``split`` is
  held_out.
- ``status``, ``split`` and ``scenario_version`` describe one entry's review state and are
  never taken from ``base`` (``OWN``; owner, 2026-11-15): each entry writes its own status and
  split, and its own version if it has one. A declared entry (one with ``expect``) has a
  ``status`` from ``STATUSES``: ``current`` (part of a
  benchmark definition in force), ``candidate`` (under development or waiting for review),
  ``held_out`` (reserved from tuning; that its ``split`` is held_out too rests on JUDGEMENT?
  tests/twwarhammer3/test_wh3_scenario_status.py Held-out tie) or ``retired`` (of a
  superseded design and still in the file, usually because a test, a live check or another
  entry's ``base`` names it). An entry without ``expect`` is a harness scenario and has no status.
- ``content``, ``frozen_from``, ``substitutions``, ``calibration_change``, ``loadouts``,
  ``scenario_version``: provenance; ``scenario_version`` also shows in a benchmark scenario's
  report title, and the rest reaches reports through the manifest's scenario.
"""

import hashlib
import json
import math
import random
import re
import secrets
from collections import Counter

from gameai.provenance import REPO_ROOT
from twwarhammer3.protocol import ProtocolError

# One JSON file per family since 2026-11-15 (owner: "Split the scenario file"); it was the single
# file configs/twwarhammer3/scenarios.json, which entries() still reads when given one.
SCENARIOS_PATH = REPO_ROOT / "configs/twwarhammer3/scenarios"
# Owner, 2026-11-15: "Your four suggested scenario statuses are fine." and, on which entry gets
# which, "Approve this mapping (Recommended)". The values and OWN are explained in the docstring.
STATUSES = ("current", "held_out", "candidate", "retired")
OWN = ("status", "split", "scenario_version")
CATALOGUE_PATH = SCENARIOS_PATH.with_name("custom_battle.json")
# Lobby expressions that guard menu steps ("when") and read or change settings.
LOBBY = "CustomBattleLobbyContext."
PLAYER_ATTACKS = LOBBY + "LocalPlayerSlotContext.TeamContext.IsAttacker"
SETTINGS = LOBBY + "SettingsContext."
PRESETS = LOBBY + "ArmyPresetFileHandlerContext."
NOT_STARTED = "the battle did not start"
# The battle's BattleTypeState for each lobby battle type, as the 2026-10-14 smoke battles
# reported them; classic was checked in b1 acceptance and free-for-all shares land_normal.
ENGINE_TYPES = {
    "classic": "land_normal",
    "conquest": "conquest", "domination": "domination", "free_for_all": "land_normal",
    "ambush": "land_ambush", "river_crossing_battle": "land_bridge",
    "underground_intercept": "underground_intercept",
    "unfortified_settlement": "settlement_unfortified", "siege": "settlement_standard",
    "survival": "survival",
}
DEPLOYMENT_TOLERANCE_M = 25  # re-forming is 5-13 m; native starts are 42 m or more away
TIMERS = {1200: "time_limit_short", 2400: "time_limit_medium", 3600: "time_limit_long"}
UNIT_SCALES = {.25: "unit_scale_small", .5: "unit_scale_normal",
               .75: "unit_scale_large", 1: "unit_scale_ultra"}
LOBBY_FIELDS = {
    "battle_type": "BattleTypeRecordContext.Key",
    "difficulty": "DifficultyLevelSettingContext.Key",
    "funds": "FundTypeSettingContext.Key",
    "time_limit_s": "TimeLimitSeconds",
    "ai_stats_modifier": "BattleAiStatsModifier",
    "unit_scale": "UnitScaleSettingContext.Key",
    "realism": "IsRealismMode",
}
# The keys of the game's battlefield_siege_vehicles_custom_battles_tables, build 26403568, read
# with scripts/wh3_db.py on 2026-11-08: each race below has <race>_battering_ram (cap 2) and
# <race>_siege_tower_15m (cap 10). A slot may hold fewer pieces in all: NumSiegeVehiclesAvailable
# read 3 on Helmgart and 2 on battle_preset_major_a_emp (runs/twwarhammer3/siege-905-20261103).
SIEGE_RACES = ("brt", "bst", "chd", "chs", "cst", "cth", "def", "dwf", "emp", "grn", "hef",
               "kho", "ksl", "lzd", "nag", "nor", "nur", "skv", "sla", "tmb", "tze", "vmp", "wef")
SIEGE_EQUIPMENT_CAPS = {f"{race}_{piece}": cap for race in SIEGE_RACES
                        for piece, cap in (("battering_ram", 2), ("siege_tower_15m", 10))}
# Guarded removals before the empty readback: one race's ram and tower caps. A slot holding
# more fails that readback instead of starting with leftovers.
SIEGE_CLEAR_LIMIT = 12


def entries() -> dict:
    """Every entry as it is written: the ``*.json`` files of the scenarios directory itself, in
    name order, or one file. An entry may name a ``base`` in another file. A name written twice,
    in two files or in one, is refused, and so is a field written twice in an entry, since the
    second would silently replace the first."""
    paths = sorted(SCENARIOS_PATH.glob("*.json")) if SCENARIOS_PATH.is_dir() else [SCENARIOS_PATH]
    written = {}
    for path in paths:
        def once(pairs: list, path=path) -> dict:  # json.loads alone keeps the last of two
            keys = [key for key, _ in pairs]
            twice = sorted({key for key in keys if keys.count(key) > 1})
            if twice:
                raise ValueError(f"{path.name} writes {', '.join(twice)} twice in one object")
            return dict(pairs)

        for name, entry in json.loads(path.read_text(), object_pairs_hook=once).items():
            if name in written:
                raise ValueError(f"scenario {name} is declared twice (again in {path.name})")
            written[name] = entry
    return written


def scenarios() -> dict:
    """Every entry, with its ``base`` chain resolved. An entry takes its battle from its base,
    never its review state (``OWN``)."""
    written = entries()

    def resolve(name: str) -> dict:
        entry = dict(written[name])
        base = entry.pop("base", None)
        if not base:
            return entry
        inherited = {key: value for key, value in resolve(base).items() if key not in OWN}
        return merge(inherited, entry)

    return {name: resolve(name) for name in written}


def merge(base: dict, override: dict) -> dict:
    merged = dict(base)
    for key, value in override.items():
        both = isinstance(value, dict) and isinstance(base.get(key), dict)
        merged[key] = merge(base[key], value) if both else value
    return merged


def load_scenario(config: dict) -> dict:
    """The named scenario, or for a ``random`` entry a fresh draw: a map of the entry's
    battle type (classic by default) and each side's race from the catalogue, every army
    autogenerated, the faction (banner colours) left to the game. The seed (drawn when the
    job has none) is stored in the config, so a draw can be repeated; classic draws are the
    same as before battle types existed."""
    scenario = scenarios()[config["scenario"]]
    if not scenario.get("random"):
        return scenario
    if config.get("seed") is None:
        config["seed"] = secrets.randbelow(2**31)
    catalogue = json.loads(CATALOGUE_PATH.read_text())
    rng = random.Random(config["seed"])
    kind = scenario.get("battle_type")
    draw = {"map": rng.choice(catalogue["battle_type_maps"][kind] if kind else catalogue["maps"])}
    armies = [{"subculture": rng.choice(catalogue["races"]), "units": None}
              for _ in range(1 + scenario.get("enemies", 1))]
    if scenario.get("reinforcements"):
        for army in armies:
            army["reinforcements"] = None
    draw["player"], enemies = armies[0], armies[1:]
    draw["enemy"] = enemies[0] if len(enemies) == 1 else enemies or None
    if kind:
        draw["battle_type"] = kind
    if scenario.get("attacker"):
        draw["attacker"] = scenario["attacker"]
    return draw


def sides(scenario: dict) -> list[dict]:
    """The player, then each AI side in slot order."""
    enemy = scenario.get("enemy")
    return [scenario["player"], *(enemy if isinstance(enemy, list) else [enemy] if enemy else [])]


def expected_mode(scenario: dict) -> dict:
    """What the battle's first observation must show for the setup to count: the engine's
    type for a scenario that names its battle type, and the player's role when it names the
    attacker."""
    expect = {}
    if scenario.get("battle_type") in ENGINE_TYPES:
        expect["type"] = ENGINE_TYPES[scenario["battle_type"]]
    if scenario.get("attacker"):
        expect["role"] = "attacker" if scenario["attacker"] == "player" else "defender"
    return expect


def map_steps(scenario: dict) -> list[dict]:
    """Lobby steps selecting the scenario's battle type and, if it names one, its map."""
    steps = [
        {"find": ["tab_buttons", "button_tab_maps"], "click": True, "timeout_ms": 30000},
        {"wait_ms": 2000},
        {"find": ["map_type_list", "CcoBattleTypeRecord" + scenario.get("battle_type", "classic")],
         "click": True, "timeout_ms": 15000},
        {"wait_ms": 1500},
    ]
    if scenario.get("map"):
        steps += [
            # Entries scrolled out of the list never read as visible, so this does not wait.
            {"find": ["map_listview", "CcoCustomBattleMap" + scenario["map"]], "click": True},
            {"wait_ms": 2500},
            {"dump": "map_list.txt", "depth": 1, "find": ["map_listview", "list_box"]},
        ]
    return steps


def army_steps(scenario: dict, side: dict, slot: int, *,
                build_id: str | None = None) -> list[dict]:
    """Steps that set lobby slot ``slot`` to army ``side``: race, faction, then recruits or a
    saved preset (see ``scenario_steps``). A multiplayer host and joiner each run these for
    their own slot (docs/twwarhammer3/mp-next-steps.md, step 1)."""
    steps = []
    ranks = experience_ranks(side)
    steps += [
        {"find": ["teams_parent", f"CcoCustomBattlePlayerSlotslot{slot}"], "click": True,
         "timeout_ms": 30000},
    ]
    context = f"{LOBBY}PlayerSlotList.At({slot})."
    steps += [{"context": "CcoFrontendRoot", "command": context +
               f"SetSubculture({context}AvailableSubcultureList.FirstContext(Key == "
               + json.dumps(side["subculture"]) + "))", "required": True},
              {"context": "CcoFrontendRoot", "expression": context + "SubcultureContext.Key",
               "expect": side["subculture"], "timeout_ms": 15000, "required": True}]
    if side.get("faction"):
        steps += [{"context": "CcoFrontendRoot", "command": context +
                   f"SetFaction({context}AvailableFactionsForCurrentSubcultureList."
                   "FirstContext(Key == "
                   + json.dumps(side["faction"]) + "))", "required": True},
                  {"context": "CcoFrontendRoot", "expression":
                   context + "FactionRecordContext.Key",
                   "expect": side["faction"], "timeout_ms": 15000, "required": True}]
    army_start = len(steps)
    steps += [
        {"context": "CcoFrontendRoot", "command": context + "ClearMainArmy()",
         "required": True},
        {"context": "CcoFrontendRoot", "command": context + "ClearReinforcements()",
         "required": True},
        {"context": "CcoFrontendRoot", "command":
         context + "SetIsRecruitingReinforcements(false)", "required": True},
    ]
    if side["units"] is None:
        steps += [{"find": ["clear_autogen_parent", "button_autogen"], "click": True,
                   "timeout_ms": 15000},
                  {"wait_ms": 3000}]
    if "reinforcements" in side and side["reinforcements"] is None:
        # Domination and survival will not start without a reinforcing army.
        steps += [{"find": ["clear_autogen_reinforcement_parent",
                            "button_clear_reinforcements"], "click": True},
                  {"wait_ms": 800},
                  {"find": ["clear_autogen_reinforcement_parent",
                            "button_autogen_reinforcements"], "click": True,
                   "timeout_ms": 15000},
                  {"wait_ms": 3000}]
    for index, unit in enumerate(side["units"] or []):
        faction = side.get("recruitment_faction", side["faction"])
        mounted = (side.get("mounts") or {}).get(str(index))
        steps.append({"recruit": unit, "faction": faction, "slot": slot, "required": True,
                      **({"mount": mounted} if mounted else {})})
    if side.get("experience"):
        steps.append({"experience": [{"type": unit, "rank": rank} for unit, rank in
                                     zip(battle_units(side), ranks, strict=True)],
                      "slot": slot, "required": True})
    if isinstance(side.get("reinforcements"), list):
        steps += [
            {"context": "CcoFrontendRoot", "command":
             context + "SetIsRecruitingReinforcements(true)"},
        ]
        for unit in side["reinforcements"]:
            faction = side.get("recruitment_faction", side["faction"])
            steps.append({"recruit": unit, "faction": faction, "slot": slot,
                          "reinforcements": True, "required": True})
        steps += [
            {"context": "CcoFrontendRoot", "expression": context +
             'ReinforcingUnitList.JoinString(UnitRecordContext.Key, ";")',
             "required": True},
            {"context": "CcoFrontendRoot", "command":
             context + "SetIsRecruitingReinforcements(false)"},
        ]
    preset = army_preset_name(scenario, side, build_id)
    if preset:
        exists = PRESETS + f"ArmyPresetExists({json.dumps(preset)})"
        fresh = [{**step, "when": "!" + exists} for step in steps[army_start:]]
        steps[army_start:] = [
            {"context": "CcoFrontendRoot", "command": PRESETS +
             f"ArmyPresetList(0).FirstContext(Name == {json.dumps(preset)})."
             f"LoadForPlayerSlot({LOBBY}PlayerSlotList.At({slot}))",
             "when": exists, "required": True},
            *fresh,
        ]
    if side["units"]:
        steps += army_checks(side, slot)
    if preset:
        steps += [{"context": "CcoFrontendRoot", "command": PRESETS +
                   f"SaveArmyPresetForPlayerSlot({json.dumps(preset)}, "
                   f"{LOBBY}PlayerSlotList.At({slot}))", "when": "!" + exists,
                   "required": True},
                  {"context": "CcoFrontendRoot", "expression": exists,
                   "expect": True, "required": True}]
    return steps


def scenario_steps(scenario: dict, *, build_id: str | None = None) -> list[dict]:
    """Menu steps from the main menu to the start of a custom battle.

    The lobby keeps the last battle type, map and slots between battles (a survival battle
    removes the AI slot), so every scenario selects its battle type, and AI slots are added
    or removed until there is one per side, each step guarded by a ``when`` expression.
    Each side picks its race and faction, then recruits or loads a saved army. Supplying
    the installed build id enables presets for fixed rosters; their names fingerprint the
    army, lobby settings and build. Random armies are always regenerated.
    """
    steps = [{"log": "custom battle; waiting for the main menu"},
             {"find": ["buttons_holder", "button_battle"], "click": True, "timeout_ms": 240000},
             {"find": ["battle_frame", "button_practice_battle"], "click": True,
              "timeout_ms": 20000}]
    steps += map_steps(scenario)
    steps += [{"find": ["tab_buttons", "button_tab_armies"], "click": True, "timeout_ms": 15000},
              {"wait_ms": 2000}]
    if scenario.get("expect"):
        # Apply the declared budget before recruiting or selecting paid mounts.
        steps += menu_checks(scenario)
    armies = sides(scenario)
    for count in range(2, len(armies) + 1):
        steps += [{"find": ["bottom_team_parent", "button_add_ai"], "click": True,
                   "timeout_ms": 15000, "when": f"{LOBBY}PlayerSlotList.Size < {count}"},
                  {"wait_ms": 1500}]
    for slot in range(7, len(armies) - 1, -1):
        steps += [{"find": [f"CcoCustomBattlePlayerSlotslot{slot}", "button_remove"],
                   "click": True, "when": f"{LOBBY}PlayerSlotList.Size > {slot}"}]
    if scenario.get("attacker"):
        swap = PLAYER_ATTACKS if scenario["attacker"] == "enemy" else "!" + PLAYER_ATTACKS
        steps += [{"find": ["team_spacer", "button_swap_attacker_defender"], "click": True,
                   "timeout_ms": 15000, "when": swap},
                  {"wait_ms": 1500}]
    for slot, side in enumerate(armies):
        steps += army_steps(scenario, side, slot, build_id=build_id)
    steps += [
        {"find": ["teams_parent", "CcoCustomBattlePlayerSlotslot0"], "click": True,
         "timeout_ms": 30000},
        {"wait_ms": 1500},
        {"dump": "army_player.txt", "depth": 1, "find": ["recruited_army_parent", "unit_list"]},
    ]
    if scenario.get("expect"):
        steps += menu_checks(scenario)
        steps = [{**step, "required": True} for step in steps]
    if "siege_equipment" in scenario:
        steps += siege_equipment_steps(scenario)
    return steps + [
        {"find": ["start_button_frame", "button_start_battle"], "click": True, "timeout_ms": 15000},
        # The frontend unloads when the battle loads; still running, it says why not.
        {"wait_ms": 20000},
        {"context": "CcoFrontendRoot", "id": "", "expression": LOBBY + "ReadyStatusText"},
        {"log": NOT_STARTED},
    ]


def siege_equipment_steps(scenario: dict) -> list[dict]:
    """Lobby steps that leave the attacking slot holding exactly ``siege_equipment``.

    They remove every piece the slot holds, whatever its key (a lobby keeps the last battle's
    equipment), read back none, add each declared piece after a CanAddSiegeEquipment read,
    then read back the total and each declared key's count. Reads and adds follow
    tests/wh3_checkpoint/checkpoint_siege/lobby.py; a removal takes the slot's first entry of any
    key, as the panel's remove button takes its own entry (custom_battle.twui.xml). No recorded
    lobby has run a removal yet: the 2026-11-03 lobbies held no equipment. Equipment the battle
    adds by itself is not read here.
    """
    equipment = scenario["siege_equipment"]
    if (scenario.get("battle_type") != "siege" or len(sides(scenario)) != 2
            or scenario.get("attacker") not in ("player", "enemy")):
        raise ValueError("siege_equipment needs a two-sided siege that names its attacker")
    if not isinstance(equipment, dict) or any(
            type(count) is not int or not 0 <= count <= SIEGE_EQUIPMENT_CAPS.get(key, -1)
            for key, count in equipment.items()):
        raise ValueError("siege_equipment must map custom-battle siege vehicle keys to counts "
                         "from 0 to their caps")
    slot = 0 if scenario["attacker"] == "player" else 1
    context = f"{LOBBY}PlayerSlotList.At({slot})."
    held, offered = context + "SiegeEquipmentList.", context + "AvailableSiegeEquipmentList."

    def read(expression, expect=None):
        step = {"context": "CcoFrontendRoot", "expression": expression, "required": True}
        if expect is not None:
            step.update(expect=expect, timeout_ms=15000)
        return step

    def command(expression, **extra):
        return {"context": "CcoFrontendRoot", "command": expression, "required": True, **extra}

    steps = [
        {"log": f"siege equipment: slot {slot}, {json.dumps(equipment, sort_keys=True)}"},
        read(LOBBY + f"PlayerSlotList.Size > {slot}", True),
        read(SETTINGS + "IsSiegeBattleType", True),
        read(context + "TeamContext.IsAttacker", True),
        read(context + "CanModifyUnits", True),
        read(offered + 'JoinString(Key + "|" + RecruitmentCap + "|" + Cost + "|" '
             '+ Uses15mWall + "|" + Uses8mWall, ";")'),
        read(context + "NumSiegeVehiclesAvailable"),
        read(held + 'JoinString(Key, ";")'),
    ]
    steps += [command(context + f'RemoveSiegeEquipment({held}FirstContext(Key != ""))',
                      when=held + "Size > 0") for _ in range(SIEGE_CLEAR_LIMIT)]
    steps.append(read(held + "Size", 0))
    for key, count in equipment.items():
        chosen = offered + f"FirstContext(Key == {json.dumps(key)})"
        if count:
            steps.append(read(offered + f"Count(Key == {json.dumps(key)})", 1))
        for number in range(1, count + 1):
            steps += [read(context + f"CanAddSiegeEquipment({chosen})", True),
                      command(context + f"AddSiegeEquipment({chosen})"),
                      read(held + f"Count(Key == {json.dumps(key)})", number)]
    steps.append(read(held + "Size", sum(equipment.values())))
    steps += [read(held + f"Count(Key == {json.dumps(key)})", count)
              for key, count in equipment.items()]
    return steps + [read(held + 'JoinString(Key, ";")')]


# A host's mp_log.txt (runtime.user_dir() / "logs"): each hosted lobby logs its Steam lobby
# ("ghost lobby") just before the game's own lobby id. The lobby made when the battle starts
# logs no ghost line, so the newest pair is the lobby a joiner sees (2026-11-03 logs).
LOBBY_LINES = re.compile(r"Steam ghost lobby created for \w+: \S+ -> (\d+)"
                         r"|created lobby id (\d+)")


def lobby_ids(text: str) -> dict | None:
    """The newest joinable lobby in a host's mp_log.txt text, as {"lobby", "steam_lobby"}, or
    None (docs/twwarhammer3/mp-next-steps.md, step 1)."""
    found = ghost = None
    for match in LOBBY_LINES.finditer(text):
        if match[1]:
            ghost = match[1]
        elif ghost:
            found, ghost = {"lobby": match[2], "steam_lobby": ghost}, None
    return found


# Multiplayer lobby paths, mapped on the PC on 2026-11-03
# (runs/twwarhammer3/native-multiplayer/lobby-map-20261103/): the lobby is the single-player
# custom battle panel and context; the start button reads "Ready". The host dialog keeps the
# last game name and password; there is no friends-only setting, and "Start without Lord(s)"
# does not cover AI slots.
READY_STEP = {"find": ["start_button_frame", "button_start_battle"], "click": True,
              "timeout_ms": 30000}


def create_lobby_steps(scenario: dict, *, open_slot: bool = True) -> list[dict]:
    """Main menu to a hosted multiplayer lobby with its slots: the host in slot 0, an open
    player slot 1 unless this is the one-human test bed, and the AI slot after them
    (docs/twwarhammer3/mp-next-steps.md, step 1). A temporary UI route: no direct create
    operation is known (docs/twwarhammer3/multiplayer-control-foundation.md)."""
    size = LOBBY + "PlayerSlotList.Size"
    slots = 3 if open_slot else 2
    steps = [{"log": "multiplayer host; waiting for the main menu"},
             {"find": ["buttons_holder", "button_battle"], "timeout_ms": 240000},
             {"find": ["multiplayer", "button_multiplayer"], "click": True, "timeout_ms": 15000},
             {"wait_ms": 2000},
             {"find": ["multiplayer_lobbies", "button_mp_lobbies"], "click": True,
              "timeout_ms": 15000},
             {"wait_ms": 6000},
             {"find": ["buttons_holder_battle", "button_host"], "click": True,
              "timeout_ms": 30000},
             {"wait_ms": 3000},
             {"dump": "host_game.txt", "depth": 1, "find": ["host_game"]},
             {"find": ["host_game", "button_ok"], "click": True, "timeout_ms": 10000},
             {"wait_ms": 8000}]
    steps += map_steps(scenario)
    steps += [{"find": ["tab_buttons", "button_tab_armies"], "click": True, "timeout_ms": 15000},
              {"wait_ms": 2000}]
    if open_slot:
        steps += [{"find": ["top_team_parent", "button_add_mp_player_slot"], "click": True,
                   "timeout_ms": 15000, "when": f"{size} < 2"},
                  {"wait_ms": 1500}]
    steps += [{"find": ["bottom_team_parent", "button_add_ai"], "click": True,
               "timeout_ms": 15000, "when": f"{size} < {slots}"},
              {"wait_ms": 1500},
              {"context": "CcoFrontendRoot", "expression": size, "expect": slots, "required": True}]
    if open_slot:
        steps.append({"context": "CcoFrontendRoot", "expect": False, "required": True,
                      "expression": LOBBY + "PlayerSlotList.At(1).IsAI"})
    return [*steps, {"context": "CcoFrontendRoot",
                     "expression": f"{LOBBY}PlayerSlotList.At({slots - 1}).IsAI",
                     "expect": True, "required": True}]


def configure_steps(scenario: dict, *, open_slot: bool = True,
                    build_id: str | None = None) -> list[dict]:
    """The host's two armies, ``player`` in slot 0 and the AI's ``enemy`` in the last slot;
    each step reads its change back."""
    if "siege_equipment" in scenario:
        raise ValueError("siege_equipment is set only in a single-player lobby (scenario_steps)")
    return [*army_steps(scenario, scenario["player"], 0, build_id=build_id),
            *army_steps(scenario, scenario["enemy"], 2 if open_slot else 1, build_id=build_id)]


def lobby_ready_steps(ready: bool) -> list[dict]:
    """Bring this client's lobby readiness to ``ready`` with the context command the Ready
    button binds, no component lookup. The flag follows the command after a delay (false at
    once, true within 3 s in foundation-ref6), hence the retried read; the guard protects a
    repeat only once it has settled. With every player ready the battle starts, and the caller
    may see that first."""
    flag = LOBBY + "IsLocalPlayerReady"
    return [{"context": "CcoFrontendRoot", "expression": LOBBY + "ReadyStatusText"},
            {"context": "CcoFrontendRoot", "command": LOBBY + "ToggleReady",
             "when": ("!" if ready else "") + flag, "required": True},
            {"context": "CcoFrontendRoot", "expression": flag, "expect": ready,
             "timeout_ms": 10000, "required": True}]


def host_steps(scenario: dict, *, build_id: str | None = None) -> list[dict]:
    """Main menu to a hosted multiplayer battle lobby, then Ready: the host's army
    (``player``) in slot 0, one open player slot for the joiner (slot 1) and the AI army
    (``enemy``, which needs a lord or autogeneration) in slot 2
    (docs/twwarhammer3/mp-next-steps.md, step 1)."""
    return [*create_lobby_steps(scenario), *configure_steps(scenario, build_id=build_id),
            {"context": "CcoFrontendRoot", "expression": LOBBY + "ReadyStatusText"}, READY_STEP]


def join_steps(scenario: dict, slot: int, *, build_id: str | None = None) -> list[dict]:
    """In a joined multiplayer lobby: this client's army (``player``) in its own ``slot``,
    then Ready. Reaching the lobby (game list, Steam join link or invite) comes first."""
    return [*army_steps(scenario, scenario["player"], slot, build_id=build_id),
            {"context": "CcoFrontendRoot", "expression": LOBBY + "ReadyStatusText"},
            READY_STEP]


def battle_units(army: dict) -> list[str]:
    """Recruitment cards become their declared mounted variants in battle."""
    units = list(army["units"])
    for index, mounted in (army.get("mounts") or {}).items():
        if (not isinstance(index, str) or not index.isdecimal() or str(int(index)) != index
                or int(index) >= len(units) or not isinstance(mounted, str) or not mounted):
            raise ValueError("mounts must map a zero-based recruitment index to a unit key")
        units[int(index)] = mounted
    return units


def experience_ranks(army: dict) -> list[int]:
    """Ranks follow recruitment indices, like mounts; reject mistakes before launching."""
    ranks = [0] * len(army.get("units") or [])
    experience = army.get("experience", {})
    if not isinstance(experience, dict):
        raise ValueError("experience must map zero-based recruitment indices to ranks 0–9")
    for index, rank in experience.items():
        if (not isinstance(index, str) or not index.isdecimal() or str(int(index)) != index
                or int(index) >= len(ranks) or type(rank) is not int or not 0 <= rank <= 9):
            raise ValueError("experience must map zero-based recruitment indices to ranks 0–9")
        ranks[int(index)] = rank
    return ranks


def army_preset_name(scenario: dict, army: dict, build_id: str | None) -> str | None:
    """Game-owned presets only for fully specified armies, scoped to the installed build."""
    if (not build_id or not army.get("units") or not army.get("faction")
            or ("reinforcements" in army and army["reinforcements"] is None)):
        return None
    spec = [1, build_id, scenario.get("battle_type", "classic"), scenario.get("expect"), army]
    digest = hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()[:20]
    return "gameai-" + digest


def army_checks(army: dict, slot: int) -> list[dict]:
    """Check type/rank multiplicities: loading a preset can reorder its unit list."""
    context = f"{LOBBY}PlayerSlotList.At({slot})."
    roster = Counter(zip(battle_units(army), experience_ranks(army), strict=True))
    checks = [{"context": "CcoFrontendRoot", "expression": context + "UnitList.Size",
               "expect": len(army["units"]), "required": True}]
    for (unit, rank), count in roster.items():
        checks.append({"context": "CcoFrontendRoot", "expression": context +
                       f"UnitList.Count(UnitRecordContext.Key == {json.dumps(unit)} && "
                       f"ExperienceLevel == {rank})", "expect": count, "required": True})
    if isinstance(army.get("reinforcements"), list):
        checks.append({"context": "CcoFrontendRoot", "expression": context +
                       'ReinforcingUnitList.JoinString(UnitRecordContext.Key, ";")',
                       "required": True})
        checks.append({"context": "CcoFrontendRoot", "expression":
                       context + "ReinforcingUnitList.Size",
                       "expect": len(army["reinforcements"]), "required": True})
        for unit, count in Counter(army["reinforcements"]).items():
            checks.append({"context": "CcoFrontendRoot", "expression": context +
                           "ReinforcingUnitList.Count(UnitRecordContext.Key == "
                           f"{json.dumps(unit)})",
                           "expect": count, "required": True})
    return checks


def lobby_fields(scenario: dict) -> dict:
    fields = dict(LOBBY_FIELDS)
    if scenario["expect"].get("time_limit_s") is None:
        fields.pop("time_limit_s")
        fields["timer_enabled"] = "IsTimeLimitUsed"
    if scenario["expect"].get("funds") == "funds_custom":
        fields["funds_amount"] = "CustomBudgetAmount"
    return fields


def lobby_value(scenario: dict, key: str):
    # A fort and a survival map both report land_normal as their map type. Verify the
    # selected lobby mode here; expected_mode separately checks the engine mode in battle.
    if key == "battle_type":
        return scenario.get("battle_type", "classic")
    if key == "unit_scale":
        return UNIT_SCALES[scenario["expect"][key]]
    return scenario["expect"][key]


def fill_timeouts(scenario: dict, config: dict) -> None:
    """An unset episode timeout is a benchmark's game timer plus 120 s (else 3900 s); an
    unset run timeout is 8 h, or longer if setup and every episode plus a 60 s reset need
    it. These are the least ``validate_declaration`` accepts."""
    if config["episode_timeout"] is None:
        timer = (scenario.get("expect") or {}).get("time_limit_s")
        config["episode_timeout"] = timer + 120 if timer else 3900
    if config["run_timeout"] is None:
        config["run_timeout"] = max(8 * 3600, config["start_timeout"] + config["episodes"] * (
            config["episode_timeout"] + 60))


def validate_declaration(scenario: dict, config: dict) -> None:
    for army in sides(scenario):
        experience_ranks(army)
    if scenario.get("custom"):
        validate_custom(scenario)
    if scenario.get("deployment"):
        validate_deployment(scenario, scenario["deployment"], by_type=True)
    if "withheld" in scenario and not (
            isinstance(scenario["withheld"], list) and scenario["withheld"] and all(
                isinstance(word, str) and word and word == word.lower()
                for word in scenario["withheld"])):
        raise ValueError("withheld must list lower-case words")
    # JUDGEMENT: Siege assault boundary — Claude, 2026-11-08 (Izmail I2-I5, portfolio S10): the
    # siege-attack fields and orders exist only in a scenario that opts in and the player attacks,
    # so every other prompt stays as it was. Fields in every siege would split Haengju's evidence.
    if "siege_assault" in scenario and (
            scenario["siege_assault"] is not True or scenario.get("battle_type") != "siege"
            or scenario.get("attacker") != "player" or len(sides(scenario)) != 2):
        raise ValueError("siege_assault must be true, in a two-sided siege the player attacks")
    if "private_record" in scenario and (scenario["private_record"] is not True
                                         or len(sides(scenario)) != 2):
        raise ValueError("private_record must be true, in a two-sided battle")
    if "siege_equipment" in scenario:
        siege_equipment_steps(scenario)  # refuses an unknown key or a count over its cap
        if not scenario.get("private_record"):
            raise ValueError("siege_equipment needs private_record, whose first reading the "
                             "battle-side equipment check compares")
    if not scenario.get("expect"):
        return
    if not scenario.get("map"):
        raise ValueError("benchmark scenario must pin its map")
    for side in sides(scenario):
        if not side.get("faction") or not side.get("units"):
            raise ValueError("benchmark armies must pin factions and explicit rosters")
        battle_units(side)
        if "reinforcements" in side and not (
                isinstance(side["reinforcements"], list) and side["reinforcements"]
                and all(isinstance(unit, str) and unit for unit in side["reinforcements"])):
            raise ValueError("benchmark reinforcement pools must be explicit nonempty rosters")
    if config.get("attach"):
        raise ValueError("benchmark setup requires its own launch and menu checks")
    expect = scenario["expect"]
    if expect.get("battle_type") != ENGINE_TYPES[scenario.get("battle_type", "classic")]:
        raise ValueError("declared engine battle type does not match the selected lobby mode")
    for key in (*lobby_fields(scenario), "time_limit_s", "unit_scale", "realism", "player_defends"):
        if key not in expect:
            raise ValueError(f"benchmark scenario is missing expect.{key}")
    timer = expect["time_limit_s"]
    if expect["funds"] == "funds_custom" and not (
            isinstance(expect["funds_amount"], int) and expect["funds_amount"] > 0):
        raise ValueError("custom funds must be a positive integer")
    if timer is None and scenario.get("battle_type") in {"survival", "domination"}:
        if expect.get("timer_enabled") is not False:
            raise ValueError("timerless benchmark must declare timer_enabled false")
        if config["episode_timeout"] <= 0:
            raise ValueError("timerless battles require a positive episode wall limit")
    elif timer not in TIMERS or config["episode_timeout"] < timer + 120:
        raise ValueError("benchmark episode timeout must exceed a finite game timer by 120 s")
    if config["run_timeout"] < config["start_timeout"] + config["episodes"] * (
            config["episode_timeout"] + 60):
        raise ValueError("run timeout must cover setup and every episode timeout plus 60 s reset")


def check_job(scenario: dict, job: str) -> None:
    """Refuse a job name that holds one of the scenario's ``withheld`` words, which would reach
    every controller through the observation's ``job`` field (not in HIDDEN_KEYS)."""
    found = [word for word in scenario.get("withheld") or []
             if re.search(r"(?<![a-z0-9])" + re.escape(word), job.lower())]
    if found:
        raise ValueError(f"job {job!r} names {found}: the job reaches the controllers, so a"
                         " withheld word may not appear in it")


def validate_custom(scenario: dict) -> None:
    goal = scenario["custom"]
    if goal.get("kind") != "battery_evacuation" or goal.get("version") != 1:
        raise ValueError("unsupported custom objective or version")
    assets = goal.get("assets") or []
    friendly = {f"f{i + 1}" for i in range(len(scenario["player"]["units"]))}
    if len(assets) != 2 or len(set(assets)) != 2 or not set(assets) <= friendly:
        raise ValueError("evacuation requires two distinct friendly asset ids")
    def finite(value):
        return (isinstance(value, (float, int)) and not isinstance(value, bool)
                and math.isfinite(value))
    zone = goal.get("zone") or {}
    if not all(finite(zone.get(key)) for key in ("x", "z", "radius")) or zone["radius"] <= 0:
        raise ValueError("evacuation zone requires finite coordinates and a positive radius")
    deadline = goal.get("deadline_s")
    timer = (scenario.get("expect") or {}).get("time_limit_s")
    if not finite(deadline) or deadline <= 0 or timer is None or deadline >= timer:
        raise ValueError("evacuation deadline must precede the finite native timer")
    if not isinstance(goal.get("rules"), str) or not goal["rules"].strip():
        raise ValueError("custom objective requires public rules")
    validate_deployment(scenario, goal.get("deployment", {}))


def validate_deployment(scenario: dict, deployment: dict, by_type: bool = False) -> None:
    """Every placement names one unit of its side at finite coordinates: by id for a custom
    objective, by type for a plain battle, whose ids follow the engine's order, not the roster's."""
    def finite(value):
        return (isinstance(value, (float, int)) and not isinstance(value, bool)
                and math.isfinite(value))
    for side, placements in deployment.items():
        if side not in {"friendly", "enemy"}:
            raise ValueError("unknown deployment side")
        army = scenario["player" if side == "friendly" else "enemy"]
        ids = {f"{'f' if side == 'friendly' else 'e'}{i + 1}" for i in range(len(army["units"]))}
        used = set()
        for placement in placements:
            unit = placement.get("id")
            if (not by_type and (unit not in ids or unit in used)) or not all(
                    finite(placement.get(key)) for key in ("x", "z", "bearing", "width")):
                raise ValueError("invalid or repeated authored deployment")
            if placement["width"] <= 0:
                raise ValueError("deployment width must be positive")
            used.add(unit)
        if by_type and Counter(p.get("type") for p in placements) != Counter(battle_units(army)):
            raise ValueError(f"{side}: a plain deployment must place the whole roster by type")


def menu_checks(scenario: dict) -> list[dict]:
    modifier = float(scenario["expect"]["ai_stats_modifier"])
    if not math.isfinite(modifier) or modifier <= 0:
        raise ValueError("AI stats modifier must be finite and positive")
    timer = TIMERS.get(scenario["expect"]["time_limit_s"])
    checks = ([{"context": "CcoFrontendRoot", "command": SETTINGS +
               'SetTimeLimitSettingContext(' + SETTINGS +
               f'TimeLimitSettingList.FirstContext(Key == "{timer}"))', "required": True}]
              if timer else [])
    checks.append({"context": "CcoFrontendRoot", "command": SETTINGS +
                   'SetFundTypeSettingContext(' + SETTINGS +
                   'FundTypeSettingList.FirstContext(Key == ' +
                   json.dumps(scenario["expect"]["funds"]) + '))', "required": True})
    if scenario["expect"]["funds"] == "funds_custom":
        checks.append({"context": "CcoFrontendRoot", "command": SETTINGS +
                       f'SetCustomFundsAmount("{scenario["expect"]["funds_amount"]}")',
                       "required": True})
    for name, key in (("DifficultyLevel", scenario["expect"]["difficulty"]),
                      ("UnitScale", lobby_value(scenario, "unit_scale"))):
        checks.append({"context": "CcoFrontendRoot", "command": SETTINGS +
                       f"Set{name}SettingContext({SETTINGS}{name}SettingList."
                       f"FirstContext(Key == {json.dumps(key)}))", "required": True})
    checks.append({"context": "CcoFrontendRoot", "command": SETTINGS + "ToggleRealismMode()",
                   "when": ("!" if scenario["expect"]["realism"] else "") +
                   SETTINGS + "IsRealismMode", "required": True})
    # Selecting difficulty resets its default modifier (very hard -> 1.1 in the live
    # integration check), so the declaration's explicit modifier must be applied last.
    checks.append({"context": "CcoFrontendRoot", "command":
                   SETTINGS + f"SetBattleAiStatsModifier({modifier:g})", "required": True})
    return checks + [{"context": "CcoFrontendRoot", "expression": SETTINGS + field,
             "expect": modifier if key == "ai_stats_modifier" else lobby_value(scenario, key),
             "required": True}
            for key, field in lobby_fields(scenario).items()]


def check_menu(scenario: dict, directory) -> dict:
    log = (directory / "menu.log").read_text()
    if re.search(r"not found:|failed:", log):
        raise ProtocolError("setup contains a failed menu step; see menu.log")
    dump = (directory / "map_list.txt").read_text()
    selected = re.findall(r"CcoCustomBattleMap(\S+).*?<selected>", dump)
    if selected != [scenario["map"]]:
        raise ProtocolError(f"setup map is {selected!r}, expected {scenario['map']!r}")
    checks = {"map": selected[0]}
    for key, field in lobby_fields(scenario).items():
        wanted = str(lobby_value(scenario, key)).lower()
        matches = re.findall(re.escape(SETTINGS + field) + r" = ([^\r\n]+)", log)
        actual = matches[-1].lower() if matches else None
        equal = (actual == wanted if key != "ai_stats_modifier" else
                 actual is not None and math.isclose(float(actual), float(wanted), abs_tol=1e-6))
        if not equal:
            raise ProtocolError(f"setup {key}: {matches!r}, expected {wanted!r}")
        checks[key] = lobby_value(scenario, key)
    for slot, army in enumerate(sides(scenario)):
        pool = army.get("reinforcements")
        if isinstance(pool, list):
            expression = (f"{LOBBY}PlayerSlotList.At({slot})."
                          'ReinforcingUnitList.JoinString(UnitRecordContext.Key, ";")')
            values = re.findall(re.escape(expression) + r" = ([^\r\n]*)", log)
            actual = Counter(filter(None, values[-1].split(";"))) if values else Counter()
            if actual != Counter(pool):
                raise ProtocolError(f"setup slot {slot} reinforcement pool: {dict(actual)!r},"
                                    f" expected {pool!r}")
            checks[f"reinforcements_slot{slot}"] = dict(actual)
    return checks


def match_deployment(scenario: dict, observation: dict) -> list[tuple[dict, dict, float]]:
    """Each placed type has a unit of that type near its place, by the private reading:
    (placement, unit, metres apart) for each placement.

    Policies' enemy lists hold only visible units, so the script reads every unit at the first
    observation. Its reading in the teleport's own tick still shows native positions (log,
    2026-10-16), and units re-form 5-13 m behind the spot, so the tolerance allows that and
    still excludes the native start.
    """
    settings = observation.get("setup") or {}
    if settings.get("deployment_error"):
        raise ProtocolError(f"authored deployment failed: {settings['deployment_error']}")
    reading = settings.get("deployment_reading") or {}
    if reading.get("error"):
        raise ProtocolError(f"authored deployment unread: {reading['error']}")
    matches = []
    for side, placements in scenario["deployment"].items():
        left = list(reading.get(side) or [])
        for wanted in placements:
            same = [(math.hypot(unit["x"] - wanted["x"], unit["z"] - wanted["z"]), index)
                    for index, unit in enumerate(left) if unit.get("type") == wanted["type"]
                    and unit.get("x") is not None and unit.get("z") is not None]
            if not same:
                raise ProtocolError(f"authored deployment unread for {side}/{wanted['type']}")
            error, index = min(same)
            if error > DEPLOYMENT_TOLERANCE_M:
                raise ProtocolError(f"authored deployment failed for {side}/{wanted['type']}:"
                                    f" {error:.0f} m from its place")
            matches.append((wanted, left.pop(index), error))
    return matches


def check_deployment(scenario: dict, observation: dict) -> dict:
    """Metres from its place per unit; ``match_deployment`` refuses a missed start."""
    return {unit["id"]: round(error, 1)
            for _, unit, error in match_deployment(scenario, observation)}


# JUDGEMENT?: Formation readback — Claude, 2026-11-05: reads bearing and ordered width at the
# first observation and records them, with no tolerance and no refusal. A pass rule or a
# later reading would change which starts count; "constructed correctly" claims rest on this.
def read_formation(scenario: dict, observation: dict) -> dict:
    """Per unit, its bearing's distance from its placement and its ordered width minus the
    placement's; None for a field the reading lacks. Ordered width is not achieved frontage."""
    formation = {}
    for wanted, unit, _ in match_deployment(scenario, observation):
        bearing, width = unit.get("bearing"), unit.get("width")
        formation[unit["id"]] = {
            "bearing_error_deg": None if bearing is None else round(
                abs((bearing - wanted["bearing"] + 180) % 360 - 180), 1),
            "width_difference_m": None if width is None else round(width - wanted["width"], 1)}
    return formation


def check_battle(scenario: dict, observation: dict) -> dict:
    expected = scenario["expect"]
    settings = observation.get("setup") or {}
    checks = {}
    if scenario.get("deployment"):
        checks["deployment_error_m"] = check_deployment(scenario, observation)
        checks["deployment_formation"] = read_formation(scenario, observation)
    # JUDGEMENT: Battle-side equipment check — Claude, 2026-11-08 (portfolio S4): every vehicle the
    # first observation reads counts as the attacker's and its keys must equal the declaration.
    # Pieces the engine adds later go unseen; Haengju's and Izmail's equipment premises rest on it.
    if "siege_equipment" in scenario:
        reading = settings.get("assault_equipment")
        if not isinstance(reading, list):
            raise ProtocolError(f"setup assault equipment unreadable: {reading!r}")
        # An all-unreadable vehicle arrives as [] (an empty Lua table): its key is unknown.
        actual = Counter(vehicle.get("key") if isinstance(vehicle, dict) else None
                         for vehicle in reading)
        wanted = Counter({key: count for key, count in scenario["siege_equipment"].items()
                          if count})
        if actual != wanted:
            raise ProtocolError(f"setup assault equipment: {dict(actual)!r}, "
                                f"expected {dict(wanted)!r}")
        checks["siege_equipment"] = dict(actual)
    if scenario.get("siege_assault"):
        assault = settings.get("siege_assault") or {}
        kinds = Counter(piece.get("kind") for piece in
                        (observation.get("mode") or {}).get("fortifications") or [])
        if assault.get("ok") is not True or not kinds["gate"] or not kinds["wall"]:
            raise ProtocolError(f"setup siege assault: {assault!r}, fortifications {dict(kinds)!r}")
        checks["siege_assault"] = {"lists": assault.get("lists"), "fortifications": dict(kinds)}
    if scenario.get("benchmark") or scenario.get("behaviour_defaults"):
        toggles = settings.get("benchmark_behaviours") or {}
        if toggles.get("error") or settings.get("benchmark_release_pending"):
            raise ProtocolError("setup benchmark behaviour handover failed: "
                                + str(toggles.get("error")))
        for side, roster in (("friendly", observation.get("friendly", [])),
                             ("enemy", observation.get("enemy_roster", []))):
            if len(toggles.get(side, {})) != len(roster):
                raise ProtocolError(f"setup {side}: missing benchmark behaviour readbacks")
            for unit in roster:
                values = toggles[side].get(unit["id"], {})
                for key in values.get("supported", []):
                    if type(values.get(key)) is not bool:
                        raise ProtocolError(f"setup {side}/{unit['id']}: unreadable {key}")
                for key, wanted in (("fire_at_will", True), ("skirmish", False), ("defend", False)):
                    crossbow = "crossbowmen" in unit.get("type", "")
                    ranged = crossbow or "great_cannon" in unit.get("type", "")
                    # The mirror's roster is fixed; a suite army reads what its units support.
                    required = (scenario.get("benchmark") == "mirror-v1"
                                and (key == "defend" or key == "fire_at_will" and ranged
                                     or key == "skirmish" and crossbow))
                    if required and type(values.get(key)) is not bool:
                        raise ProtocolError(f"setup {side}/{unit['id']}: unreadable {key}")
                    if (side == "friendly" and (required or key in values)
                            and values.get(key) is not wanted):
                        raise ProtocolError(f"setup {side}/{unit['id']} {key}: {values.get(key)!r}")
        checks["benchmark_behaviours"] = toggles
    for key in ("unit_scale", "realism", "player_defends"):
        if settings.get(key) != expected[key]:
            raise ProtocolError(f"setup {key}: {settings.get(key)!r}, expected {expected[key]!r}")
        checks[key] = settings[key]
    modifiers = settings.get("army_ai_stats_modifiers") or []
    if not modifiers or any(not math.isclose(value, float(expected["ai_stats_modifier"]),
                                             abs_tol=1e-6) for value in modifiers):
        raise ProtocolError(f"setup army AI modifiers: {modifiers!r}, "
                            f"expected {expected['ai_stats_modifier']!r}")
    checks["army_ai_stats_modifiers"] = modifiers
    enemy_units = [unit for army in sides(scenario)[1:] for unit in battle_units(army)]
    for side, roster, wanted in (
        ("friendly", observation.get("friendly", []), battle_units(scenario["player"])),
        ("enemy", observation.get("enemy_roster", []), enemy_units),
    ):
        if side == "enemy" and scenario.get("battle_type") == "survival":
            continue  # Native waves are not the lobby's starting enemy army.
        actual = Counter(unit.get("type") for unit in roster)
        if actual != Counter(wanted):
            missing, extra = dict(Counter(wanted) - actual), dict(actual - Counter(wanted))
            raise ProtocolError(f"setup {side} roster mismatch: missing {missing}, extra {extra}")
        checks[side + "_roster"] = dict(actual)
    ranks = settings.get("unit_experience")
    if ranks is not None or any(army.get("experience") for army in sides(scenario)):
        for side, armies in (("friendly", [scenario["player"]]),
                             ("enemy", sides(scenario)[1:])):
            if side == "enemy" and scenario.get("battle_type") == "survival":
                continue
            wanted = Counter(pair for army in armies for pair in
                             zip(battle_units(army), experience_ranks(army), strict=True))
            actual = Counter((unit.get("type"), unit.get("rank"))
                             for unit in (ranks or {}).get(side, []))
            if actual != wanted:
                raise ProtocolError(f"setup {side} experience: {dict(actual)!r}, "
                                    f"expected {dict(wanted)!r}")
        checks["unit_experience"] = ranks
    if expected["time_limit_s"] is None:
        if observation.get("remaining_ms") != -1:
            raise ProtocolError("setup: timerless mode reported a finite battle countdown")
        checks["time_limit_s"] = None
    pool = scenario["player"].get("reinforcements")
    if isinstance(pool, list):
        actual = Counter(unit["type"] for unit in
                         (observation.get("mode") or {}).get("reinforcements", []))
        if actual != Counter(pool):
            raise ProtocolError(f"setup reinforcement pool: {dict(actual)!r}, expected {pool!r}")
        checks["reinforcements"] = dict(actual)
    for side in ("player", "enemy"):
        army = scenario.get(side)
        if isinstance(army, dict):
            actual = (observation.get("armies", {}).get(side) or {}).get("faction")
            if actual != army["faction"]:
                raise ProtocolError(f"setup {side} faction: {actual!r}, "
                                    f"expected {army['faction']!r}")
    if not (observation.get("terrain") or {}).get("rows"):
        raise ProtocolError("setup: the declared terrain grid is missing")
    checks["terrain_grid"] = True
    if scenario.get("custom"):
        goal = scenario["custom"]
        if not (settings.get("custom") or {}).get("ok"):
            raise ProtocolError(f"custom setup failed: {settings.get('custom')!r}")
        public = (observation.get("mode") or {}).get("custom") or {}
        if (public.get("kind") != goal["kind"] or public.get("version") != goal["version"]
                or public.get("zone") != goal["zone"]
                or public.get("rules") != goal["rules"]
                or public.get("deadline_ms") != goal["deadline_s"] * 1000
                or [asset["id"] for asset in public.get("assets", [])] != goal["assets"]):
            raise ProtocolError("custom objective does not match its declaration")
        units = {unit["id"]: unit for unit in observation["friendly"]}
        if any(units[unit_id].get("class") != "artillery" for unit_id in goal["assets"]):
            raise ProtocolError("designated batteries are not artillery units")
        measured = settings["custom"].get("deployment") or {}
        for side, placements in goal.get("deployment", {}).items():
            actual = {p["id"]: p for p in measured.get(side, [])}
            for wanted in placements:
                found = actual.get(wanted["id"]) or {}
                if (found.get("x") is None or found.get("z") is None
                        or math.hypot(found["x"] - wanted["x"], found["z"] - wanted["z"]) > 2):
                    raise ProtocolError(f"authored deployment failed for {side}/{wanted['id']}")
        bounds = observation["terrain"].get("bounds") or {}
        if not (bounds.get("min_x", math.inf) < goal["zone"]["x"] < bounds.get("max_x", -math.inf)
                and bounds.get("min_z", math.inf) < goal["zone"]["z"]
                < bounds.get("max_z", -math.inf)):
            raise ProtocolError("extraction zone is outside the battlefield")
        checks["custom"] = {"kind": goal["kind"], "version": goal["version"]}
    return checks


def fingerprint(observation: dict) -> dict:
    fields = ("type", "x", "z", "bearing", "men", "men0", "hp", "ammo", "ammo0", "barrier",
              "can_fly", "flying")
    start = {side: {unit["id"]: {key: unit.get(key) for key in fields}
                    for unit in observation.get(side, [])}
             for side in ("friendly", "enemy")}
    ranks = observation.get("setup", {}).get("unit_experience")
    if ranks is not None:
        start["unit_experience"] = ranks
    for unit in observation.get("friendly", []):
        start["friendly"][unit["id"]]["abilities"] = sorted(
            ({key: ability.get(key) for key in ("key", "target", "mana", "uses", "cooldown_s",
                                               "cast_range", "radius", "duration_s")}
             for ability in unit.get("abilities") or []), key=lambda ability: ability["key"])
    mode = observation.get("mode") or {}
    start["resources"] = {"magic": observation.get("magic"), "supplies": mode.get("supplies"),
                          "tickets": mode.get("tickets")}
    if "reinforcements" in mode:
        start["resources"]["reinforcements"] = mode["reinforcements"]
    if "custom" in mode:
        start["resources"]["custom"] = {key: mode["custom"].get(key)
                                       for key in ("kind", "version", "zone", "deadline_ms")}
        start["resources"]["custom_deployment"] = (
            observation.get("setup", {}).get("custom", {}).get("deployment"))
    return start


def compare_starts(reference: dict, current: dict) -> dict:
    deltas, missing, changes = {}, [], {}
    if reference.get("unit_experience") != current.get("unit_experience"):
        changes["unit_experience"] = {"before": reference.get("unit_experience"),
                                      "after": current.get("unit_experience")}
    if reference.get("resources") != current.get("resources"):
        changes["resources"] = {"before": reference.get("resources"),
                                "after": current.get("resources")}
    for side in ("friendly", "enemy"):
        for unit_id in reference.get(side, {}).keys() | current.get(side, {}).keys():
            before, after = reference.get(side, {}).get(unit_id), current.get(side, {}).get(unit_id)
            key = f"{side}/{unit_id}"
            if before is None or after is None or before["type"] != after["type"]:
                missing.append(key)
                continue
            position = (math.hypot(before["x"] - after["x"], before["z"] - after["z"])
                        if all(v is not None for v in
                               (before["x"], before["z"], after["x"], after["z"])) else None)
            angle = (abs((before["bearing"] - after["bearing"] + 180) % 360 - 180)
                     if before["bearing"] is not None and after["bearing"] is not None else None)
            deltas[key] = {"distance_m": position, "bearing_deg": angle}
            for field in ("men", "men0", "hp", "ammo", "ammo0", "barrier", "abilities",
                          "can_fly", "flying"):
                if before.get(field) != after.get(field):
                    changes[f"{key}/{field}"] = {"before": before.get(field),
                                                "after": after.get(field)}
    flagged = missing or [key for key, delta in deltas.items()
                          if (delta["distance_m"] or 0) > 1 or (delta["bearing_deg"] or 0) > 10]
    return {"flagged": bool(flagged or changes), "missing_or_changed": missing,
            "units": deltas, "resource_or_loadout_changes": changes}
