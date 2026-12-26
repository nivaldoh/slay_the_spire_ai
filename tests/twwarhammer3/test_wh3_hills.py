"""Hills behind the report's maps: placed from the recorded edge, and absent without the game."""

import base64
import gzip
import io
import json
import math
import struct
import subprocess
from array import array
from types import SimpleNamespace

import pytest
from make_wh3_report_demo import demo_report
from PIL import Image
from wh3_fixtures import embedded, make_job

from twwarhammer3.battle import authoring, catalogue
from twwarhammer3.engine import gamedata, relief
from twwarhammer3.results import hills, report, report_html


def terrain(min_x=-200, blocked=()):
    """A recorded grid of 16 m cells over 400 x 400 m, as an observation carries it."""
    return {"x0": min_x + 8, "z0": -192, "cell_m": 16, "bounds": {
        "min_x": min_x, "min_z": -200, "max_x": min_x + 400, "max_z": 200},
        "rows": ["".join("#" if (row, column) in blocked else "." for column in range(25))
                 for row in range(25)]}


def shape(edge):
    """The part of relief.Relief the report uses: a 40 m ridge along x = 0, 16 m past the edge."""
    x0, z0 = edge["min_x"] - 16, edge["min_z"] - 16
    size = round(edge["max_x"] - edge["min_x"] + 32) // relief.STEP_M + 1
    row = array("f", (max(0, 40 - abs(x0 + 2 * at)) for at in range(size)))
    made = SimpleNamespace(rows=[row] * size, x0=x0, z0=z0, bounds=edge, sure=True,
                           slope=lambda x, z: float(abs(x) < 40))
    made.png = lambda: relief.Relief.png(made)
    return made


RIDGE = {(row, column) for row in range(25) for column in range(25)
         if abs(-192 + column * 16) < 40}


@pytest.fixture
def game(monkeypatch, tmp_path):
    """A stand-in for the installed game: one map, whose hills take the first battle's edge."""
    monkeypatch.setattr(gamedata, "GameFiles", lambda: "files")
    monkeypatch.setattr(gamedata, "CACHE", tmp_path)
    monkeypatch.setattr(catalogue, "load", lambda files: {"maps": {"ridge": {"key": "ridge"}}})
    monkeypatch.setattr(authoring, "found_ground", lambda files, chosen, recorded: (
        SimpleNamespace(hills=shape(recorded["bounds"]) if chosen else None)))
    (tmp_path / gamedata.SCHEMA_FILE).write_text("layout")
    return tmp_path


def test_a_map_has_one_picture_placed_in_battle_metres_for_the_battles_it_fits(game):
    pictures, fitting = hills.behind({
        "first": ("ridge", terrain(blocked=RIDGE)), "again": ("ridge", terrain(blocked=RIDGE)),
        "moved": ("ridge", terrain(min_x=-150, blocked=RIDGE)),  # another build's edge
        "open": ("ridge", terrain()),  # its steep ground was walkable: other hills
        "unknown": ("elsewhere", terrain(blocked=RIDGE))})
    assert fitting == {"first", "again"} and set(pictures) == {"ridge"}
    picture = pictures["ridge"]
    image = Image.open(io.BytesIO(base64.b64decode(picture["image"].split(",")[1])))
    assert image.format == "WEBP"
    # One pixel per 2 m of the stretch drawn, so the ridge at x = 0 is brighter at its foot in
    # the west (lit from the north-west) than the same height in the east.
    assert (picture["x"], picture["z"]) == (-216, -216)
    assert picture["width"] == image.width * 2 and picture["height"] == image.height * 2
    column = lambda x: math.floor((x - picture["x"]) / 2)  # noqa: E731
    grey = image.convert("L")
    assert grey.getpixel((column(-20), 100)) > grey.getpixel((column(20), 100)) + 40


def test_a_report_builds_without_the_game_or_its_table_layout_and_downloads_nothing(
        game, monkeypatch, capsys):
    battles = {"first": ("ridge", terrain(blocked=RIDGE))}
    (game / gamedata.SCHEMA_FILE).unlink()
    monkeypatch.setattr(catalogue, "load", lambda files: pytest.fail("would download the layout"))
    assert hills.behind(battles) == ({}, set())
    assert "scenario edit" in capsys.readouterr().err

    def missing():
        raise FileNotFoundError("the game is not installed at /games")
    monkeypatch.setattr(gamedata, "GameFiles", missing)
    assert hills.behind(battles) == ({}, set())
    assert "not installed" in capsys.readouterr().err


def test_gentle_ground_keeps_its_hills_and_another_edge_does_not(game, monkeypatch):
    """A map without steep cells has nothing to hold against the battle but its edge."""
    def gentle(files, chosen, recorded):
        made = shape(recorded["bounds"])
        made.slope = lambda x, z: 0.4
        return SimpleNamespace(hills=made)
    monkeypatch.setattr(authoring, "found_ground", gentle)
    pictures, fitting = hills.behind({"first": ("ridge", terrain()),
                                      "moved": ("ridge", terrain(min_x=-150))})
    assert set(pictures) == {"ridge"} and fitting == {"first"}


@pytest.mark.parametrize("failure", [
    struct.error("unpack requires a buffer of 28 bytes"),  # packs cut short by an update
    RuntimeError("zstd is needed to read compressed pack entries"),
    subprocess.CalledProcessError(1, "zstd"), IndexError("list index out of range")])
def test_unreadable_game_files_leave_the_report_without_hills(game, monkeypatch, capsys, failure):
    def broken(files, chosen, recorded):
        raise failure
    monkeypatch.setattr(authoring, "found_ground", broken)
    assert hills.behind({"first": ("ridge", terrain(blocked=RIDGE))}) == ({}, set())
    assert str(failure) in capsys.readouterr().err


def test_a_recorded_battle_names_its_picture_and_a_synthetic_page_has_none(tmp_path):
    def behind(battles):
        assert all(key == "ridge" and ground["bounds"] for key, ground in battles.values())
        return {"ridge": {"image": "data:image/webp;base64,AAAA"}}, {*list(battles)[:1]}

    def replays(page):
        return [json.loads(gzip.decompress(base64.b64decode(packed)))
                for packed in page["replays"].values()]
    job = make_job(tmp_path, "played", [("hold", 1, "won"), ("hold", 1, "won")])
    path = job / "manifest.json"
    manifest = json.loads(path.read_text())
    path.write_text(json.dumps({**manifest, "scenario": {"name": "ridge-a", "map": "ridge"}}))
    unit = {"id": "f1", "type": "wh_main_emp_inf_swordsmen", "x": 0, "z": 0, "men": 9, "men0": 9}
    for episode in sorted(job.glob("episode-*")):
        (episode / "trace.jsonl").write_text(json.dumps({"kind": "observation", "observation": {
            "battle": "b", "job": "j", "seq": 1, "time_ms": 0, "friendly": [unit], "enemy": [],
            "terrain": terrain()}}))
    source = report.collect([job])
    page = embedded(report_html.render(source, hills_behind=behind))
    assert list(page["hills"]) == ["ridge"]
    assert [payload.get("hills") for payload in replays(page)] == ["ridge", None]
    plain = embedded(report_html.render(source))
    assert plain["hills"] == {} and not any("hills" in payload for payload in replays(plain))
    demo = embedded(report_html.render(demo_report(tmp_path / "demo"), hills_behind=behind))
    assert demo["hills"] == {} and not any("hills" in payload for payload in replays(demo))
