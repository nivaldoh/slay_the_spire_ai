"""Making battles without the game: the checks, the saved file, the import of a played start and
the editor's server. The catalogue here is made up; nothing reads the installed game."""

import http.client
import json
import os
import threading
from http.server import ThreadingHTTPServer

import pytest
from wh3_fixtures import FakeMailbox

from twwarhammer3 import __main__ as cli
from twwarhammer3.battle import authoring, editor, play, setup

MAP = "battle_preset_field"


def unit(name, cost, men=120, **more):
    return {"name": name, "cost": cost, "men": men, "caste": "melee_infantry", "group": "foot",
            "class": "inf_mel", "card": None, "engines": 0, "ranks": 4, "range": 0, "speed": 3.0,
            "spacing": [1.5, 1.5], "mount": None, **more}


CATALOGUE = {
    "build": "1", "groups": {"foot": "Foot"},
    "units": {"general": unit("General", 600, 1, caste="lord"),
              "general_horse": unit("General on a horse", 800, 1, caste="lord"),
              "swords": unit("Swordsmen", 400), "guns": unit("Handgunners", 550, range=140),
              "boss": unit("Warboss", 700, 1, caste="lord"), "boyz": unit("Orc Boyz", 450)},
    "mounts": {"general": ["general_horse"]},
    "races": {"empire": {"name": "The Empire", "factions": {"reikland": "Reikland"}},
              "orcs": {"name": "Greenskins", "factions": {"grimgor": "Grimgor"}}},
    "rosters": {"reikland": {"general": {"lord": True}, "swords": {}, "guns": {}},
                "grimgor": {"boss": {"lord": True}, "boyz": {}}},
    "maps": {MAP: {"name": "Open Field", "type": "classic"},
             "battle_preset_ford": {"name": "The Ford", "type": "river_crossing_battle"}},
}


def place(kind, x, z, bearing=0, width=40):
    return {"type": kind, "x": x, "z": z, "bearing": bearing, "width": width}


def battle(**more):
    return {
        "battle_type": "classic", "attacker": "player", "map": MAP,
        "expect": dict(authoring.EXPECT), "behaviour_defaults": True,
        "player": {"subculture": "empire", "faction": "reikland",
                   "units": ["general", "swords", "guns"], "mounts": {"0": "general_horse"},
                   "experience": {"1": 3}},
        "enemy": {"subculture": "orcs", "faction": "grimgor", "units": ["boyz", "boyz"],
                  "lord": False},
        "deployment": {
            "friendly": [place("general_horse", 0, -200, width=10), place("swords", -30, -150),
                         place("guns", 30, -150)],
            "enemy": [place("boyz", -30, 100, 180), place("boyz", 30, 100, 180)]}, **more}


def texts(scenario, ground=None):
    return [(row["level"], row.get("side"), row.get("unit"), row["text"])
            for row in authoring.problems(scenario, CATALOGUE, ground)]


@pytest.fixture
def scenarios(tmp_path, monkeypatch):
    folder = tmp_path / "scenarios"
    folder.mkdir()
    monkeypatch.setattr(setup, "SCENARIOS_PATH", folder)
    monkeypatch.setattr(setup, "REPO_ROOT", tmp_path)
    return folder


def test_a_sound_battle_has_no_problems_and_the_launch_checks_take_it():
    assert texts(battle()) == []


@pytest.mark.parametrize("edit, expected", [
    (lambda b: b["player"]["units"].__setitem__(1, "boyz"), "not in this faction's"),
    (lambda b: b["player"]["units"].reverse(), "lord must be the first unit"),
    (lambda b: b["enemy"].pop("lord"), "no lord"),
    (lambda b: b["player"]["mounts"].update({"0": "dragon"}), "dragon is not a mount"),
    (lambda b: b["expect"].update(funds_amount=1000), "costs 1,750 and the battle gives 1,000"),
    (lambda b: b.update(map="battle_preset_ford"), "The Ford is a river_crossing_battle map"),
    (lambda b: b.update(map="battle_preset_gone"), "no map battle_preset_gone"),
    (lambda b: b["deployment"]["friendly"].pop(), "launch checks refuse"),
    # Slots 7 and 8 of a version 1 reserve are Swordsmen; this enemy has two units.
    (lambda b: b.update(reserve={"version": 1, "slots": [7, 8]}), "this list no longer fits"),
    (lambda b: b.update(communication={"version": 1, "arm": "structured"}),
     "name 9 placed units and your army has 3"),
    (lambda b: b.update(siege_equipment={"emp_battering_ram": 1}), "another race"),
])
def test_what_the_lobby_would_refuse_is_an_error(edit, expected):
    scenario = battle()
    edit(scenario)
    assert any(level == "error" and expected in text for level, _, _, text in texts(scenario))


def test_battle_types_say_what_they_need():
    needy = battle(battle_type="domination")
    assert any("without reinforcements" in text for *_, text in texts(needy))
    for side in ("player", "enemy"):
        needy[side]["reinforcements"] = ["swords"]
    assert not any("without reinforcements" in text for *_, text in texts(needy))
    siege = battle(battle_type="siege")
    assert any("rams and towers the lobby held last" in text for *_, text in texts(siege))
    siege["siege_equipment"] = {}
    assert not any("rams" in text for *_, text in texts(siege))


def test_places_are_checked_against_the_field_and_each_other():
    recorded = {"x0": -192, "z0": -192, "cell_m": 32, "rows": ["." * 13] * 12 + ["......#......"],
                "bounds": {"min_x": -208, "max_x": 208, "min_z": -208, "max_z": 208}}
    ground = authoring.Ground(recorded=recorded)
    assert texts(battle(), ground) == []
    scenario = battle()
    scenario["deployment"]["friendly"][1] = place("swords", 10, -150)  # over the guns at x 30
    scenario["deployment"]["enemy"][0] = place("boyz", 0, 190, 180)  # on the blocked cell
    scenario["deployment"]["enemy"][1] = place("boyz", 300, 0, 180)
    assert texts(scenario, ground) == [
        ("warning", "player", 1, "Swordsmen overlaps Handgunners."),
        ("warning", "enemy", 0, "Orc Boyz stands on blocked ground."),
        ("error", "enemy", 1, "Orc Boyz stands outside the battlefield.")]


def test_an_edge_that_is_a_guess_only_warns():
    class Hills:
        bounds, sure = {"min_x": -50, "max_x": 50, "min_z": -250, "max_z": 250}, False

        def slope(self, x, z):
            return 0

    scenario = battle()
    scenario["deployment"]["enemy"][1] = place("boyz", 200, 100, 180)
    assert texts(scenario, authoring.Ground(Hills())) == [
        ("warning", "enemy", 1, "Orc Boyz stands outside the battlefield.")]
    Hills.sure = True
    assert texts(scenario, authoring.Ground(Hills()))[0][0] == "error"


def test_recorded_ground_is_kept_and_new_jobs_are_added(tmp_path, monkeypatch):
    monkeypatch.setattr(authoring.lobby, "CACHE", tmp_path / "cache")
    grid = {"x0": 0, "z0": 0, "cell_m": 32, "rows": ["#."],
            "bounds": {"min_x": -16, "max_x": 48, "min_z": -16, "max_z": 16}}
    jobs = tmp_path / "jobs"

    def job(name, key, *frames):
        episode = jobs / name / "episode-0000"
        episode.mkdir(parents=True)
        (jobs / name / "manifest.json").write_text(json.dumps({"scenario": {"map": key}}))
        (episode / "trace.jsonl").write_text("".join(
            json.dumps({"observation": frame}) + "\n" for frame in frames))

    job("first", "field", {}, {"terrain": {"error": "no read"}}, {"terrain": {**grid, "extra": 1}})
    assert authoring.lobby.recorded(jobs) == {"field": {**grid, "source": "first/episode-0000"}}
    authoring.lobby.remember("ford", {**grid, "rows": [".."]}, "start-1.json")
    authoring.lobby.remember("field", {**grid, "rows": ["##"]}, "start-2.json")
    job("second", "hill", {"terrain": grid})
    os.utime(jobs, (2e9, 2e9))
    found = authoring.lobby.recorded(jobs)
    assert {key: entry["source"] for key, entry in found.items()} == {
        "field": "first/episode-0000", "ford": "start-1.json", "hill": "second/episode-0000"}


def test_a_slanted_line_of_units_has_its_corners_where_the_game_puts_them():
    """Bearing 135 faces south-east, so the right flank is to the south-west."""
    corner = 20 / 2 ** 0.5
    corners = authoring.corners(place("swords", 100, 50, 135, 40), 0)
    assert corners[0] == pytest.approx((100 + corner, 50 + corner))
    assert corners[1] == pytest.approx((100 - corner, 50 - corner))
    scenario = battle()
    step = 42 / 2 ** 0.5
    scenario["deployment"]["enemy"] = [place("boyz", 0, 0, 135),
                                       place("boyz", -step, -step, 135)]
    assert texts(scenario) == []
    scenario["deployment"]["enemy"][1].update(x=-step / 2, z=-step / 2)
    assert [text for *_, text in texts(scenario)] == ["Orc Boyz overlaps Orc Boyz."]


def test_a_saved_battle_is_declared_as_written_and_kept_from_harm(scenarios, tmp_path):
    results = tmp_path / "results.csv"
    (scenarios / "suite.json").write_text(json.dumps({"coord-one": {
        **battle(), "name": "coord-one", "status": "current", "split": "development"}}))
    path = authoring.save("my-battle", battle(benchmark_note="x"), results)
    assert path == scenarios / "custom.json"
    declared = setup.scenarios()["my-battle"]
    assert declared == {**battle(benchmark_note="x"), "name": "my-battle", "status": "candidate",
                        "split": "development"}
    authoring.save("another", battle(), results)
    assert list(json.loads(path.read_text())) == ["my-battle", "another"]

    with pytest.raises(FileExistsError):
        authoring.save("my-battle", battle(), results)
    authoring.save("my-battle", battle(attacker="enemy"), results, replace=True)
    assert setup.scenarios()["my-battle"]["attacker"] == "enemy"
    before = path.read_text()
    # "retired-long-ago" is no longer declared anywhere, and its results still name it.
    results.write_text("scenario,outcome\nmy-battle,won\nretired-long-ago,lost\n")
    for name, reason in (("my-battle", "recorded battles"), ("coord-one", "already in suite.json"),
                         ("retired-long-ago", "recorded battles"), ("../escape", "lower-case")):
        with pytest.raises(ValueError, match=reason):
            authoring.save(name, battle(), results, replace=True)
    assert path.read_text() == before


@pytest.mark.parametrize("state", [{"status": "held_out", "split": "held_out"},
                                   {"split": "held_out"}, {"scenario_version": 2}])
def test_an_entry_the_owner_has_moved_on_is_not_overwritten(scenarios, tmp_path, state):
    results = tmp_path / "results.csv"
    path = authoring.save("my-battle", battle(), results)
    entries = json.loads(path.read_text())
    entries["my-battle"].update(state)
    path.write_text(json.dumps(entries))
    with pytest.raises(ValueError, match="no longer an open candidate"):
        authoring.save("my-battle", battle(), results, replace=True)
    assert json.loads(path.read_text()) == entries


def test_a_copy_of_a_suite_battle_leaves_the_suite():
    entry = {**battle(), "name": "coord-one", "status": "current", "split": "held_out",
             "scenario_version": "4", "benchmark": "suite-v1", "scoring": "contact",
             "calibration_change": "why", "protected": ["swords"], "reserve": {"version": 1}}
    del entry["behaviour_defaults"]
    assert authoring.copied(entry) == {**battle(), "reserve": {"version": 1}}


def observation():
    """A hand-placed battle's first frame: the engine lists units in its own order."""
    def seen(rows):
        return [{"id": f"u{index}", **row} for index, row in enumerate(rows)]

    start = battle()["deployment"]
    friendly = [start["friendly"][index] for index in (1, 0, 2)]
    return {"battle": "b1", "armies": {"player": {"faction": "reikland"},
                                       "enemy": {"faction": "grimgor"}},
            "setup": {"unit_scale": 0.75, "realism": False, "player_defends": False,
                      "army_ai_stats_modifiers": [1.0],
                      "unit_experience": {"friendly": [{"type": "swords", "rank": 3},
                                                       {"type": "guns", "rank": 0}]},
                      "deployment_reading": {"friendly": seen(friendly),
                                             "enemy": seen(start["enemy"])}}}


def test_a_played_start_becomes_the_battle_it_was():
    scenario = authoring.from_battle(observation(), MAP, CATALOGUE)
    assert scenario == battle()
    assert texts(scenario) == []


def test_a_start_without_every_units_place_is_refused():
    for broken in ({}, {"error": "no read"}, {"friendly": [place("swords", 0, 0)], "enemy": []}):
        frame = observation()
        frame["setup"]["deployment_reading"] = broken
        with pytest.raises(ValueError, match="no reading of every unit's place"):
            authoring.from_battle(frame, MAP, CATALOGUE)
    frame = observation()
    del frame["setup"]["deployment_reading"]["enemy"][0]["width"]
    with pytest.raises(ValueError, match="before 2026-11-05"):
        authoring.from_battle(frame, MAP, CATALOGUE)


def test_an_army_dearer_than_the_usual_funds_brings_its_own():
    frame = observation()
    many = [place("boyz", 40 * index, 100, 180) for index in range(45)]  # 45 at 450
    frame["setup"]["deployment_reading"]["enemy"] = many
    assert authoring.from_battle(frame, MAP, CATALOGUE)["expect"]["funds_amount"] == 20500


EDGE = {"min_x": -208, "max_x": 208, "min_z": -208, "max_z": 208}


class Slopes:
    """Hills whose steep cells are the 13 of the northernmost row."""

    bounds, sure = EDGE, True

    def slope(self, x, z):
        return 1 if z > 180 else 0


def field(north):
    return {"x0": -192, "z0": -192, "cell_m": 32, "bounds": EDGE,
            "rows": ["." * 13] * 12 + [north * 13]}


@pytest.fixture
def importing(scenarios, tmp_path, monkeypatch):
    """``scenario import`` over made-up data: call it with a frame, get the message."""
    monkeypatch.setattr(authoring, "GameFiles", lambda: None)
    monkeypatch.setattr(authoring.lobby, "load", lambda files=None: CATALOGUE)
    monkeypatch.setattr(authoring.lobby, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(authoring.relief, "find", lambda files, chosen, edge: chosen)
    monkeypatch.setattr(authoring.relief, "Relief", lambda files, place: Slopes())

    def run(frame, map_name="Open Field", played_on=None):
        start = tmp_path / "start-1.json"
        start.write_text(json.dumps(frame))
        if played_on:
            start = tmp_path / "job/episode-0000"
            start.mkdir(parents=True, exist_ok=True)
            (start.parent / "manifest.json").write_text(
                json.dumps({"scenario": {"map": played_on}}))
            (start / "trace.jsonl").write_text(json.dumps({"observation": frame}) + "\n")
        return authoring.import_battle("mine", start, map_name, tmp_path / "results.csv")[1]

    run.kept = lambda: (json.loads((tmp_path / "cache" / authoring.lobby.GROUND).read_text())
                        if (tmp_path / "cache").exists() else {})
    return run


def test_an_import_keeps_a_maps_ground_only_when_the_ground_confirms_the_map(importing):
    assert importing({**observation(), "terrain": field("#")}).endswith("ready to try in the game")
    assert importing.kept()[MAP]["rows"][-1] == "#" * 13


def test_an_import_that_cannot_tell_the_map_says_so_and_keeps_no_ground(importing, monkeypatch):
    monkeypatch.setattr(Slopes, "slope", lambda self, x, z: 0)  # a flat map: any could be it
    assert "cannot confirm that the map was Open Field" in importing(
        {**observation(), "terrain": field(".")})
    assert importing.kept() == {}
    # An episode's own manifest is enough.
    setup.SCENARIOS_PATH.joinpath("custom.json").unlink()
    assert "cannot confirm" not in importing({**observation(), "terrain": field(".")},
                                             map_name=None, played_on=MAP)
    assert MAP in importing.kept()


@pytest.mark.parametrize("frame, options, reason", [
    ({"terrain": field(".")}, {}, "does not look like Open Field"),
    ({"mode": {"type": "land_ambush"}}, {}, "is a classic map and the battle was land_ambush"),
    ({}, {"played_on": "battle_preset_ford"}, "played on The Ford, not Open Field"),
    ({"armies": {"player": {"faction": "grimgor"}, "enemy": {"faction": "grimgor"}}}, {},
     "nothing saved"),
])
def test_an_import_that_would_be_another_battle_saves_nothing(importing, scenarios, frame,
                                                              options, reason):
    with pytest.raises(ValueError, match=reason):
        importing({**observation(), **frame}, **options)
    assert not list(scenarios.iterdir()) and importing.kept() == {}


def test_a_map_is_found_by_part_of_its_name_only_when_one_fits():
    assert authoring.find_map("open", CATALOGUE) == MAP
    for wanted in ("e", "castle"):
        with pytest.raises(ValueError, match="maps match"):
            authoring.find_map(wanted, CATALOGUE)


def test_a_watched_battle_keeps_one_start_and_the_mod_stays_an_observer(tmp_path):
    settings = play.watching({"autostart": True, "multiplayer": None, "stills": True, "job": "j"})
    assert settings == {"autostart": False, "multiplayer": "observe", "stills": False,
                        "read_start": True, "job": "j"}
    early = {**observation(), "setup": None}
    second = {**observation(), "battle": "b2"}
    box = FakeMailbox([])
    frames = iter([None, early, observation(), observation(), second])
    box.read_observation = lambda: next(frames)
    saved = set()
    paths = [play.save_start(box, tmp_path, saved) for _ in range(5)]
    assert paths == [None, None, tmp_path / "start-1.json", None, tmp_path / "start-2.json"]
    assert json.loads((tmp_path / "start-1.json").read_text()) == observation()
    # A second session in the same folder adds to it.
    box.read_observation = observation
    assert play.save_start(box, tmp_path, set()) == tmp_path / "start-3.json"


@pytest.fixture
def served(scenarios, tmp_path, monkeypatch):
    """The editor's server on a free port, with made-up game data."""
    monkeypatch.setattr(editor, "GameFiles", lambda: None)
    monkeypatch.setattr(editor.lobby, "load", lambda files: CATALOGUE)
    monkeypatch.setattr(authoring.lobby, "recorded", lambda jobs: {})
    monkeypatch.setattr(authoring.relief, "find", lambda *a: None)
    server = ThreadingHTTPServer(("127.0.0.1", 0), None)
    port = server.server_address[1]
    server.RequestHandlerClass = editor.handler(
        editor.Editor(tmp_path / "jobs", tmp_path / "results.csv"), port)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    def ask(path, body=None, **headers):
        link = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        headers = {"Host": f"localhost:{port}", **{key.replace("_", "-"): value
                                                   for key, value in headers.items()}}
        if body is not None:
            headers.setdefault("Content-Type", "application/json")
        link.request("POST" if body is not None else "GET", path,
                     json.dumps(body) if body is not None else None, headers)
        reply = link.getresponse()
        data = reply.read()
        link.close()
        return reply.status, data

    yield ask
    server.shutdown()
    server.server_close()
    thread.join()


def test_the_editor_checks_saves_and_lists_a_battle(served, scenarios):
    status, page = served("/")
    assert status == 200 and b"/editor.js" in page
    assert served("/units.js")[0] == 200 and served("/../editor.py")[0] == 404
    assert json.loads(served("/api/start")[1])["scenarios"] == []

    status, reply = served("/api/check", {"scenario": battle(map="")})
    assert status == 200 and json.loads(reply)["problems"][0]["text"] == "Pick a map."
    assert served("/api/save", {"name": "bad", "scenario": battle(map="")})[0] == 400
    assert not list(scenarios.iterdir())

    save = {"name": "my-battle", "scenario": battle()}
    status, reply = served("/api/save", save)
    row, = json.loads(reply)["scenarios"]
    assert status == 200 and json.loads(reply)["file"] == "scenarios/custom.json"
    assert row["editable"] and row["scenario"]["deployment"] == battle()["deployment"]
    assert served("/api/save", save)[0] == 409
    assert served("/api/save", {**save, "replace": True})[0] == 200


@pytest.mark.parametrize("headers", [
    {"Host": "evil.example"}, {"Origin": "https://evil.example"},
    {"Content_Type": "text/plain"}])
def test_another_web_page_cannot_write_through_the_editor(served, scenarios, headers):
    assert served("/api/save", {"name": "x", "scenario": battle()}, **headers)[0] == 403
    assert not list(scenarios.iterdir())


def test_scenario_check_fails_on_an_error_and_names_unknown_battles(scenarios, tmp_path,
                                                                    monkeypatch, capsys):
    monkeypatch.setattr(authoring, "GameFiles", lambda: None)
    monkeypatch.setattr(authoring.lobby, "load", lambda files=None: CATALOGUE)
    monkeypatch.setattr(authoring.lobby, "recorded", lambda jobs: {})
    monkeypatch.setattr(authoring.relief, "find", lambda *a: None)
    authoring.save("good", battle(), tmp_path / "results.csv")
    authoring.save("poor", battle(expect={**authoring.EXPECT, "funds_amount": 900}),
                   tmp_path / "results.csv")

    def check(*names):
        monkeypatch.setattr("sys.argv", ["twwarhammer3", "scenario", "check", *names])
        return cli.main()

    assert check("good") == 0
    assert check() == 1
    assert "poor: error: player: This army costs 1,750" in capsys.readouterr().out
    with pytest.raises(SystemExit):
        check("none")
    assert "none" in capsys.readouterr().err
