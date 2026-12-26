import base64
import gzip
import io
import json
import re
import sys
from copy import deepcopy

import pytest
from make_wh3_report_demo import demo_report, pair_jobs
from PIL import Image
from wh3_fixtures import configured_job, embedded, make_job

from twwarhammer3.battle import setup
from twwarhammer3.results import replay, report, report_html


@pytest.mark.parametrize("model,label", [("z-ai/glm-5.3", "GLM-5.3"),
    ("moonshotai/kimi-k3", "Kimi K3"), ("stepfun/step-5-preview", "Step 5 Preview")])
def test_openrouter_display_names_preserve_model_identity(model, label):
    who = report_html.commander({"policy": f"llm_rules@{model}/low"}, {"provider": "openrouter"})
    assert who["name"] == label and who["family"] == model
    assert "via OpenRouter" in who["detail"]


def test_gateway_and_routing_settings_are_preserved_without_pooling(tmp_path):
    jobs = [configured_job(tmp_path, name) for name in ("direct", "router", "router-other-route")]
    for index, job in enumerate(jobs[1:]):
        path = job / "manifest.json"
        manifest = json.loads(path.read_text())
        manifest["config"].update(provider="openrouter", model_routing={"model-a": {
            "provider": {"max_price": {"prompt": index + 1}}}})
        path.write_text(json.dumps(manifest))
    source = report.collect(jobs)
    assert len(source["groups"]) == 3
    assert {g["definition"]["provider"] for g in source["groups"]} == {"openai", "openrouter"}
    data = report_html.display_data(source)
    rows = data["scenarios"][0]["rows"]
    assert len(rows) == 2 and sum("via OpenRouter" in row["detail"] for row in rows) == 1
    assert source["groups"][1]["definition"]["model_routing"] != source[
        "groups"][2]["definition"]["model_routing"]


def test_unnamed_historical_modes_use_saved_config_and_readable_armies(tmp_path):
    jobs = []
    for mode in ("siege", "survival"):
        job = configured_job(tmp_path, mode, scenario={"battle_type": mode,
            "player": {"faction": "wh_main_dwf_dwarfs", "units": ["lord", "infantry"]},
            "enemy": None})
        path = job / "manifest.json"
        manifest = json.loads(path.read_text())
        manifest["config"]["scenario"] = f"{mode}-pilot"
        path.write_text(json.dumps(manifest))
        jobs.append(job)
    data = report_html.display_data(report.collect(jobs))
    assert [scenario["name"] for scenario in data["scenarios"]] == ["siege-pilot", "survival-pilot"]
    survival = data["scenarios"][1]
    assert survival["battle_type"] == "survival"
    assert survival["armies"] == {"friendly": "2 Dwarf units", "enemy": "endless waves",
                                  "line": "2 Dwarf units defending against endless waves"}
    # Game modes order the page; a siege without a declared attacker is the player defending.
    assert [scenario["mode"] for scenario in data["scenarios"]] == ["siege_defence", "survival"]
    # The declaration is evidence: do not write a synthetic name into it.
    assert "name" not in data["report"]["groups"][0]["definition"]["scenario"]


def test_one_row_per_commander_and_the_collector_groups_stay_intact(tmp_path):
    jobs = [configured_job(tmp_path, "a"), configured_job(tmp_path, "b", model="model-b"),
            configured_job(tmp_path, "c", effort="high")]
    source = report.collect(jobs)
    original = deepcopy(source)
    data = embedded(report_html.render(source))
    assert source == original
    (scenario,) = data["scenarios"]
    assert [(row["name"], row["detail"], row["battles"], row["harnesses"])
            for row in scenario["rows"]] == [
        ("model-a", "high reasoning, rules-only prompt", ["g2-t0"], 1),
        ("model-a", "low reasoning, rules-only prompt", ["g0-t0"], 1),
        ("model-b", "low reasoning, rules-only prompt", ["g1-t0"], 1)]
    assert len(data["report"]["groups"]) == 3
    assert all(not group["paired"] for group in data["report"]["groups"])
    assert [group["controllers"] for group in data["report"]["groups"]] == [
        group["controllers"] for group in source["groups"]]


@pytest.mark.parametrize("field,value", [
    ("source", "other"), ("game", {"steam_build_id": "different", "sha256": "different"}),
    ("track", "other-interface"), ("observe_ms", 2000), ("tick_ms", 500),
    ("interval_ms", 1000), ("scenario", {"name": "frozen", "map": "other"}), ("source", None),
    ("recorder", {"version": 1, "enabled": True}), ("imagery", {"enabled": True}),
])
def test_the_harness_changes_with_anything_that_shapes_play(tmp_path, field, value):
    source = report.collect([configured_job(tmp_path, "a"),
                             configured_job(tmp_path, "b", model="model-b")])
    source["groups"][1]["definition"][field] = value
    jobs = {job["instance"]: job for job in source["jobs"]}
    first, second = (report_html.harness(group["definition"], jobs[group["trials"][0]["instance"]])
                     for group in source["groups"])
    assert first != second


def test_presentation_files_model_and_prose_leave_the_harness_alone(tmp_path):
    code = {"src/twwarhammer3/controllers/llm.py": "a", "src/twwarhammer3/results/report.py": "a",
            "configs/twwarhammer3/report_notes.json": "a",
            "configs/twwarhammer3/benchmark_jobs.json": "a"}
    definition = {"source": "r1", "track": "t", "model": "m", "evaluator_version": 1,
                  "scenario": {"name": "s", "brief": "old", "status": "draft"}}
    job = {"provenance": {"source_files": code}}
    base = report_html.harness(definition, job)
    assert base == report_html.harness(
        {**definition, "source": "r2", "model": "other", "evaluator_version": 2,
         "scenario": {"name": "s", "brief": "new", "status": "admitted"}},
        {"provenance": {"source_files": {**code, "src/twwarhammer3/results/report.py": "b",
                                         "configs/twwarhammer3/report_notes.json": "b",
                                         "configs/twwarhammer3/benchmark_jobs.json": "b"}}})
    assert base != report_html.harness(definition, {"provenance": {"source_files": {
        **code, "src/twwarhammer3/controllers/llm.py": "b"}}})
    # Without file hashes the revision stands in for the code.
    assert report_html.harness(definition, None) != report_html.harness(
        {**definition, "source": "r2"}, None)


def test_a_changed_or_new_scenario_file_leaves_the_harness_alone():
    """The declaration is compared itself, so another entry's edit in a family file (since
    2026-11-15 configs/twwarhammer3/scenarios/) must not start a new test setup. Wrong version:
    the directory left out of PRESENTATION."""
    code = {"src/twwarhammer3/controllers/llm.py": "a",
            "configs/twwarhammer3/scenarios/camp.json": "a",
            "configs/twwarhammer3/scenarios.json": "a"}
    definition = {"source": "r1", "scenario": {"name": "s", "map": "m"}}
    base = report_html.harness(definition, {"provenance": {"source_files": code}})
    assert base == report_html.harness(definition, {"provenance": {"source_files": {
        "src/twwarhammer3/controllers/llm.py": "a", "configs/twwarhammer3/scenarios/camp.json": "b",
        "configs/twwarhammer3/scenarios/new_family.json": "a"}}})
    assert base != report_html.harness({**definition, "scenario": {"name": "s", "map": "n"}},
                                       {"provenance": {"source_files": code}})


def test_a_row_keeps_battles_from_several_harnesses_and_counts_them(tmp_path):
    jobs = [configured_job(tmp_path, "a"), configured_job(tmp_path, "b", source_revision="r2")]
    data = report_html.display_data(report.collect(jobs))
    (row,) = data["scenarios"][0]["rows"]
    assert row["battles"] == ["g0-t0", "g1-t0"] and row["harnesses"] == 2
    assert data["battles"]["g0-t0"]["harness"] != data["battles"]["g1-t0"]["harness"]


def test_progress_is_the_enemy_share_dead_or_out_of_the_fight(tmp_path):
    job = make_job(tmp_path, "progress", [("hold", 0, "lost"), ("hold", 0, "won"),
                                          ("hold", 0, "lost")])
    for name, final in (("episode-0000", {"friendly": {"men0": 200, "men": 50},
                                          "enemy": {"men0": 500, "men": 300, "active_men": 125}}),
                        ("episode-0001", {"friendly": {"men0": 200}, "enemy": {"men0": 500}}),
                        ("episode-0002", {"friendly": {"men0": 200, "men": 50},
                                          "enemy": {"men0": 500, "men": 300}})):
        path = job / name / "result.json"
        path.write_text(json.dumps({**json.loads(path.read_text()), "final": final}))
    battles = report_html.display_data(report.collect([job]))["battles"]
    assert (battles["g0-t0"]["progress"], battles["g0-t0"]["own_left"]) == (.75, .25)
    assert battles["g0-t0"]["progress_basis"] is None
    # Unknown is not zero: nothing recorded leaves both unknown.
    assert (battles["g0-t1"]["progress"], battles["g0-t1"]["own_left"]) == (None, None)
    # Casualties without the count still fighting (older pilots): the dead alone, labelled so
    # (a lost battle would otherwise drop out while every win scores 100).
    assert (battles["g0-t2"]["progress"], battles["g0-t2"]["progress_basis"]) == (.4, "killed")


def test_commanders_get_readable_names_kinds_and_families():
    def name(policy, **trial):
        return report_html.commander({"policy": policy, **trial},
                                     {"model": "gpt-6-sol", "effort": "low"})

    assert name("llm_rules") == {"kind": "model", "family": "gpt-6-sol", "name": "gpt-6-sol",
                                 "detail": "low reasoning, rules-only prompt",
                                 "short": "low reasoning", "prompt": "rules-only prompt"}
    assert name("llm_rules@gpt-6-luna/medium")["detail"] == "medium reasoning, rules-only prompt"
    assert name("commander", card={"kind": "hybrid", "model": "gpt-6-luna"})["family"] == (
        "gpt-6-luna")
    assert name("rush_nearest", delay_ms=6000) == {
        "kind": "scripted", "family": "Scripted", "name": "Charge nearest",
        "detail": "scripted: every unit runs at the nearest visible enemy, "
                  "+6 s added observation age",
        "short": "+6 s added observation age"}
    assert name("terrain_probe:TerrainProbe") == {
        "kind": "diagnostic", "family": None, "name": "Diagnostic probe",
        "detail": "TerrainProbe", "short": ""}


def test_compact_timing_and_route_keep_only_what_the_page_draws():
    def unit(uid, x, **extra):
        return {"id": uid, "x": x, "z": 0.123456, "men": 10, "men0": 10, "hp": 0.99999,
                "abilities": [{"key": "a"}], "morale": {"fraction": 1}, "state": ["idle"],
                **extra}
    frames = [{"time_ms": t * 1000, "seq": t, "phase": "Deployed", "magic": {"current": 1},
               "mode": {"role": "attacker", "objectives": "long text"}, "enemy_roster": [],
               "friendly": [unit("f1", x)], "enemy": [unit("e1", 500.0)]}
              for t, x in enumerate((0.0, 2.0, 7.0, 20.0, 21.0))]
    frames[-1]["friendly"][0].update(men=0)
    move = {"unit": "f1", "side": "friendly", "from": [0.04, 0.0], "to": [20.0, 0.0],
            "metres": 20.0004}
    output = [{"type": "reasoning", "summary": [{"text": "a thought"}, {"text": "another"}]},
              {"type": "reasoning", "content": [{"text": "a third"}]},
              {"type": "message", "content": [{"text": "the reply"}]}]
    decisions = [
        {"orders": [{"unit": "f1"}], "age_s": 4.25, "plan_age_s": None, "after_frame": 3,
         "time_ms": 1000, "applied_ms": 5250, "displacements": [move], "prompt": "a long prompt",
         "notes_before": None, "attempts": [{"text": "the reply", "request": {"input": "a long "
                                             "prompt"}, "output": output,
                                             "usd": 0.1, "seconds": 2}]},
        # Kept orders; a commander's plan is older than the executor's observation.
        {"orders": [], "age_s": 3.0, "after_frame": 3, "time_ms": 6000, "applied_ms": 9000,
         "plan_age_s": 2.0, "displacements": []},
        {"orders": [{"unit": "f1"}], "age_s": None, "time_ms": 9000,
         "displacements": []},  # unacknowledged
    ]
    payload = {"frames": frames, "decisions": decisions, "recorder_version": 1,
               "roster": [{"id": "f1", "glyph": "cavalry"}, {"id": "e1", "glyph": "infantry"}],
               "summary": {"rejections": 2}}
    original = deepcopy(payload)
    compacted = report_html.compact(payload)
    assert payload == original  # the build output is not modified
    assert compacted["frames"][0]["friendly"][0] == {
        "id": "f1", "x": 0.0, "z": 0.1, "men": 10, "men0": 10, "hp": 1.0, "state": ["idle"]}
    assert compacted["frames"][0]["mode"] == {"role": "attacker"}
    assert "magic" not in compacted["frames"][0]
    # The prompt and the reply are stored once, the reasoning a provider returned stays, and the
    # page works out movement and earlier notes.
    first = compacted["decisions"][0]
    assert first["prompt"] == "a long prompt"
    assert first["attempts"] == [{"text": "the reply", "seconds": 2, "usd": 0.1,
                                  "reasoning": ["a thought", "another", "a third"]}]
    assert not {"displacements", "notes_before"} & set(first)
    # Ages of acknowledged batches with orders; a commander's plans keep their own age.
    assert report_html.timing(compacted) == {"ages": [4.2], "plans": [2.0]}
    # The army track: one centroid per 5 s of battle time, units still fighting only.
    spaced = {**compacted, "frames": [{**frame, "time_ms": frame["time_ms"] * 3}
                                      for frame in compacted["frames"]]}
    assert report_html.route(spaced) == {"track": [[0, 0, 0], [5, 7, 0]],
                                         "enemy": [{"at": [500, 0]}]}


def test_an_ordered_width_travels_when_it_changes_and_no_enemy_gets_one(tmp_path):
    """The map draws a friendly unit's front as long as its last ordered width; the 1 Hz recorder
    has no widths and the bridge never reports an enemy's."""
    own, enemy = {"id": "f1", "x": 0, "z": 0}, {"id": "e1", "x": 9, "z": 9}
    rows = [{"kind": "observation", "observation": {
        "battle": "b", "job": "j", "seq": seq, "time_ms": 1000 * seq,
        "friendly": [{**own, **({"width": width} if width else {})}], "enemy": [enemy]}}
        for seq, width in enumerate((34.44, 34.44, None, 20.0, 34.44), 1)]
    episode = tmp_path / "episode-0000"
    episode.mkdir()
    (episode / "trace.jsonl").write_text("\n".join(map(json.dumps, rows)))
    frames = report_html.compact(replay.build(episode, {"config": {}, "scenario": {}}))["frames"]
    assert [frame["friendly"][0].get("width") for frame in frames] == [34.4, None, None, 20, 34.4]
    assert not any("width" in frame["enemy"][0] for frame in frames)


def test_every_unit_symbol_the_replay_names_is_one_the_battle_editor_draws(tmp_path):
    units, replay_js = report_html.SCRIPTS[0].read_text(), report_html.SCRIPTS[1].read_text()
    signs = set(re.findall(r"^  (\w+): \"M", units, re.M))
    same = dict(re.findall(r"(\w+): \"(\w+)\"", re.search(r"SIGN_OF = {(.*?)}", replay_js)[1]))
    notes = json.loads((report_html.ASSETS / "report_notes.json").read_text())["units"]
    named = {glyph for _, glyph in replay.CLASS_ROLES.values()} | {
        note["glyph"] for note in notes.values()}
    assert {"infantry", "lord", "flyer"} <= signs
    assert not {same.get(glyph, glyph) for glyph in named} - signs
    # Drawn from the editor's own file, before the scripts that use it.
    page = report_html.render(demo_report(tmp_path))
    assert page.index("const UNIT_SIGNS") < page.index("const Viewer")


def test_timer_missing_metrics_repeats_and_setup_only_interruption_are_preserved(tmp_path):
    job = make_job(tmp_path, "repeat", [("hold", .2, "won"), ("hold", -.1, "won")])
    path = job / "episode-0001/result.json"
    result = json.loads(path.read_text())
    result.update(ended_by="time_limit")
    result.pop("final")
    path.write_text(json.dumps(result))
    interrupted = make_job(tmp_path, "interrupted", [])
    path = interrupted / "manifest.json"
    manifest = json.loads(path.read_text())
    manifest.update(status="interrupted", error="KeyboardInterrupt", wall_seconds=64.48)
    manifest["scenario"] = {"name": "historical", "brief": "Historical brief"}
    path.write_text(json.dumps(manifest))
    source = report.collect([job, interrupted])
    data = embedded(report_html.render(source))
    group = data["report"]["groups"][0]
    summary = group["controllers"][0]
    assert summary == source["groups"][0]["controllers"][0]
    assert summary["win_rate"] == .5 and summary["win_ci95"] is None
    assert summary["time_limit_engine_outcomes"] == {"won": 1}
    assert group["trials"][1]["metrics"]["margin"] is None
    assert data["battles"]["g0-t1"]["progress"] is None
    assert data["report"]["jobs"][1]["error"] == "KeyboardInterrupt"
    assert data["report"]["throughput"]["started_trials"] == 2
    # No placeholders for unrun catalogue scenarios; the stopped launch is counted, off the page.
    assert [scenario["name"] for scenario in data["scenarios"]] == ["frozen"]
    assert data["omitted"] == {"battles": [], "setup_only": [1]}


def test_safe_embedding_portable_ids_and_no_remote_dependencies(tmp_path):
    hostile = '</script><script>alert("x")</script>&<img src=x onerror=alert(1)>@@STYLE@@\u2028'
    source = report.collect([configured_job(tmp_path, "job", scenario={"name": hostile})])
    source["groups"][0]["trials"][0]["error"] = hostile
    html = report_html.render(source)
    data = embedded(html)
    assert data["report"]["groups"][0]["definition"]["scenario"]["name"] == hostile
    assert data["report"]["groups"][0]["trials"][0]["error"] == hostile
    assert hostile not in html and "\\u003c/script\\u003e" in html
    assert str(tmp_path) not in html
    assert data["report"]["groups"][0]["trials"][0]["instance"] == "job"
    assert 'default-src \'none\'' in html
    assert not re.search(r'<(?:script|link|img)\b[^>]*(?:src|href)=', html)
    script = (report_html.ASSETS / "report.js").read_text()
    assert "innerHTML" not in script and "fetch(" not in script


def test_duplicate_job_basenames_keep_pair_identifiers_distinct(tmp_path):
    jobs = []
    for name in ("a", "b"):
        root = tmp_path / name
        root.mkdir()
        jobs.append(make_job(root, "same", [("hold", 0, "lost"), ("skills", .3, "won")]))
    data = report_html.display_data(report.collect(jobs))
    group = data["report"]["groups"][0]
    keys = group["paired"][0]["differences_by_instance"]
    assert len(keys) == 2 and all(key.startswith("same-") for key in keys)
    assert set(keys) == {job["instance"] for job in data["report"]["jobs"]}


def test_demo_is_explicit_and_cannot_mix_with_recorded_evidence(tmp_path):
    demo = demo_report(tmp_path / "demo")
    data = embedded(report_html.render(demo))
    assert data["evidence_kind"] == "synthetic"
    # One row per demo controller and added age, each holding both launches.
    rows = data["scenarios"][0]["rows"]
    assert len(rows) == 9 and {row["name"] for row in rows} == {
        "Demo controller A", "Demo controller B", "Demo controller C"}
    assert {group["definition"]["model"] for group in data["report"]["groups"]} == {
        "Demo controller A", "Demo controller B", "Demo controller C"}
    assert {trial["delay_ms"] for group in demo["groups"] for trial in group["trials"]} == {
        0, 6000, 10000}
    assert len(data["report"]["jobs"]) == 7 and data["report"]["throughput"]["valid_trials"] == 18
    assert json.loads(gzip.decompress(base64.b64decode(data["replays"]["g0-t0"])))[
        "evidence_kind"] == "synthetic"
    recorded = report.collect([configured_job(tmp_path, "real")])
    recorded["groups"].append(demo["groups"][0])
    with pytest.raises(ValueError, match="separate reports"):
        report_html.render(recorded)
    demo["jobs"][0].pop("evidence_kind")
    with pytest.raises(ValueError, match="separate reports"):
        report_html.render(demo)


def test_a_report_names_one_of_the_two_evidence_kinds_and_labels_each_synthetic_replay(tmp_path):
    """Wrong versions (2026-11-13 refusal sweep): without the refusals a report of a third kind
    is rendered as if it were recorded, and a replay without the synthetic label is shown inside
    a synthetic report."""
    demo = demo_report(tmp_path / "demo")
    other = json.loads(json.dumps(demo))
    for item in [other, *other["groups"], *other["jobs"]]:
        item["evidence_kind"] = "simulated"
    with pytest.raises(ValueError, match="unknown evidence kind"):
        report_html.render(other)
    demo["replays"]["g0-t0"].pop("evidence_kind")
    with pytest.raises(ValueError, match="synthetic replay must carry its evidence label"):
        report_html.render(demo)


def test_prepooled_different_controller_cards_are_refused(tmp_path):
    job = make_job(tmp_path, "mixed", [("llm", .1, "won"), ("llm", .2, "won")])
    source = report.collect([job])
    for index, trial in enumerate(source["groups"][0]["trials"]):
        trial["card"] = {"kind": "model", "model": f"different-{index}"}
    with pytest.raises(ValueError, match="mixed controller identities"):
        report_html.render(source)


def test_a_controller_that_failed_to_build_keeps_the_report(tmp_path):
    job = make_job(tmp_path, "failed", [("llm", .1, "won"), ("llm", .2, "won")])
    source = report.collect([job])
    first, failed = source["groups"][0]["trials"]
    first["card"] = {"kind": "model", "model": "gpt-6-sol"}
    failed.update(card=None, valid=False, outcome="policy_failure",
                  error="controller construction")
    data = embedded(report_html.render(source))
    assert data["report"]["groups"][0]["trials"][1]["error"] == "controller construction"


def test_recorded_stills_embed_once_per_controller_and_keep_failure_metadata(tmp_path,
                                                                            monkeypatch):
    job = make_job(tmp_path, "pictured", [("hold", .1, "won"), ("hold", .2, "won")])
    for name in ("episode-0000", "episode-0001"):
        episode = job / name
        (episode / "trace.jsonl").write_text(json.dumps({"kind": "observation", "observation": {
            "seq": 0, "time_ms": 0, "friendly": [{"id": "f1", "type": "demo"}], "enemy": []}}))
        Image.new("RGB", (20, 10), "blue").save(episode / "opening.png")
        (episode / "stills.json").write_text(json.dumps([
            {"file": "opening.png", "time_ms": 0, "trigger": "opening", "visibility": "unverified"},
            {"status": "capture_failed", "error": "unsupported API"}]))
        (episode / "unit_names.json").write_text(json.dumps({"f1": "Localised name"}))
    data = embedded(report_html.render(report.collect([job])))
    payloads = [json.loads(gzip.decompress(base64.b64decode(data["replays"][f"g0-t{i}"])))
                for i in range(2)]
    assert payloads[0]["stills"][0]["image"].startswith("data:image/webp;base64,")
    assert payloads[0]["stills"][0]["policy_input"] is False
    assert payloads[0]["stills"][1]["status"] == "capture_failed"
    assert payloads[1]["stills"][0]["status"] == "metadata_only_nonfeatured_trial"
    assert "image" not in payloads[1]["stills"][0]
    assert payloads[0]["roster"][0]["name"] == "Localised name"
    # Without Pillow the report refuses to drop the images silently.
    monkeypatch.setitem(sys.modules, "PIL", None)
    with pytest.raises(RuntimeError, match="needs Pillow"):
        report_html.render(report.collect([job]))


def test_stills_resize_preserve_provenance_and_report_failures(tmp_path):
    Image.new("RGB", (2000, 1500), "blue").save(tmp_path / "opening.tga")
    entries = [{"file": "opening.tga", "time_ms": 1000, "visibility": "unverified"},
               {"file": "missing.tga", "time_ms": 2000},
               {"status": "capture_failed", "error": "unsupported API"}]
    output = report_html.stills(tmp_path, entries, embed=True)
    assert output[0]["original_size"] == [2000, 1500]
    assert output[0]["size"] == [800, 600]
    assert output[0]["time_ms"] == 1000 and output[0]["policy_input"] is False
    assert output[0]["visibility"] == "unverified"
    data = base64.b64decode(output[0]["image"].split(",")[1])
    with Image.open(io.BytesIO(data)) as decoded:
        assert decoded.format == "WEBP"
    assert output[1]["status"] == "error"
    assert output[2]["status"] == "capture_failed"
    assert "image" not in report_html.stills(tmp_path, entries, embed=False)[0]


def test_featured_trial_is_earliest_completed_model_even_when_it_loses(tmp_path):
    jobs = [configured_job(tmp_path, "later-win"), configured_job(tmp_path, "earlier-loss")]
    for index, job in enumerate(jobs):
        path = job / "manifest.json"
        manifest = json.loads(path.read_text())
        manifest["created_at"] = "2026-10-15T12:00:00Z" if index == 0 else "2026-10-14T12:00:00Z"
        path.write_text(json.dumps(manifest))
        episode = job / "episode-0000"
        (episode / "trace.jsonl").write_text(json.dumps({"kind": "observation", "observation": {
            "seq": 0, "time_ms": 0, "friendly": [], "enemy": []}}))
        path = episode / "result.json"
        result = json.loads(path.read_text())
        result["status"] = "won" if index == 0 else "lost"
        path.write_text(json.dumps(result))
    data = embedded(report_html.render(report.collect(jobs)))
    assert data["scenarios"][0]["featured"] == "g0-t1"
    assert data["scenarios"][0]["featured_reason"] == "first_model_run"


def test_diagnostic_probes_stay_in_the_data_but_off_the_page(tmp_path):
    job = make_job(tmp_path, "probe", [("hold", 0, "lost"), ("terrain_probe:Probe", 0, "lost")])
    data = report_html.display_data(report.collect([job]))
    (scenario,) = data["scenarios"]
    assert scenario["battles"] == ["g0-t0"] and data["omitted"]["battles"] == ["g0-t1"]
    assert [row["name"] for row in scenario["rows"]] == ["Hold position"]
    assert data["battles"]["g0-t1"]["commander"]["kind"] == "diagnostic"
    only = make_job(tmp_path, "only-probe", [("terrain_probe:Probe", 0, "lost")])
    assert report_html.display_data(report.collect([only]))["scenarios"] == []


def test_named_calibration_policies_are_disclosed_scripted_comparisons(tmp_path):
    policies = [f"twwarhammer3.controllers.calibration:{name}"
                for name in ("CentralDefence", "CoordinatedRush", "CasterSkirmish",
                             "FeintFlank", "CrossKite", "Bodyguard", "Crossfire", "SpellWindow",
                             "HammerAnvil", "CornerHold", "FocusFire", "MonsterTarget",
                             "CounterBattery")]
    job = make_job(tmp_path, "calibration", [(name, 0, "lost") for name in policies])
    data = report_html.display_data(report.collect([job]))
    assert len(data["scenarios"][0]["battles"]) == len(policies)
    for battle in data["battles"].values():
        assert battle["commander"]["kind"] == "scripted"
        assert "scenario diagnostic" in battle["commander"]["detail"]


def test_a_controlled_set_needs_the_same_commanders_in_several_launches_of_one_harness(
        tmp_path):
    shared = [make_job(tmp_path, f"shared-{n}", [("hold", 0, "lost"), ("skills", 0, "won")])
              for n in range(3)]
    alone = make_job(tmp_path, "alone", [("hold", 0, "lost")])
    other = make_job(tmp_path, "other", [("hold", 0, "lost"), ("skills", 0, "won")],
                     revision="r2")
    data = report_html.display_data(report.collect([*shared, alone, other]))
    controlled = data["scenarios"][0]["controlled"]
    assert controlled["launches"] == 3 and controlled["once"]
    assert {data["report"]["groups"][int(key[1])]["trials"][int(key.split("t")[1])]["instance"]
            for key in controlled["battles"]} == {"shared-0", "shared-1", "shared-2"}
    extras = [make_job(tmp_path, f"extra-{n}", [("hold", 0, "lost"), ("skills", 0, "won"),
                                                    (extra, 0, "lost")])
              for n, extra in enumerate(("attack_nearest", "rush_nearest"))]
    core = report_html.display_data(report.collect(extras))["scenarios"][0]["controlled"]
    assert core["launches"] == 2 and len(core["battles"]) == 4  # hold and skills in both
    single = report_html.display_data(report.collect([shared[0], alone]))
    assert single["scenarios"][0]["controlled"] is None  # one launch is an example, not a set


def traced_job(tmp_path, name, created_at, **changes):
    """A configured job whose one battle has a trace and a model controller card."""
    job = configured_job(tmp_path, name, created_at=created_at, **changes)
    episode = job / "episode-0000"
    (episode / "trace.jsonl").write_text(json.dumps({"kind": "observation", "observation": {
        "seq": 0, "time_ms": 0, "friendly": [], "enemy": []}}))
    path = episode / "result.json"
    path.write_text(json.dumps({**json.loads(path.read_text()),
                                "card": {"kind": "model", "source_sha256": "code"}}))
    return job


def test_scenarios_feature_the_selected_run_and_follow_the_notes_order(tmp_path):
    later = traced_job(tmp_path, "later", "2026-10-15T00:00:00Z")
    earlier = traced_job(tmp_path, "earlier", "2026-10-14T00:00:00Z")
    elsewhere = traced_job(tmp_path, "elsewhere", "2026-10-13T00:00:00Z",
                           scenario={"name": "elsewhere"})
    stopped = make_job(tmp_path, "stopped", [])
    source = report.collect([later, earlier, elsewhere, stopped])
    highlight = {"time_ms": 0, "title": "Opening", "units": ["f1"]}
    notes = {"scenarios": {"elsewhere": {"title": "Elsewhere"},
                           "frozen": {"title": "Frozen pass", "footnote": "Frozen ground.",
                                      "heading": "A frozen pass", "challenge": "Cross."}},
             "runs": {"later/episode-0000": {"selected": True, "highlights": [highlight]}}}
    data = embedded(report_html.render(source, notes))
    assert [scenario["name"] for scenario in data["scenarios"]] == ["elsewhere", "frozen"]
    frozen = data["scenarios"][1]
    assert {key: frozen[key] for key in ("title", "short", "heading", "challenge", "footnote",
                                         "mode", "featured", "featured_reason")} == {
        "title": "Frozen pass", "short": "Frozen pass", "heading": "A frozen pass",
        "challenge": "Cross.", "footnote": "Frozen ground.", "mode": "land", "featured": "g0-t0",
        "featured_reason": "selected"}
    assert data["omitted"]["setup_only"] == [3]
    # The two launches share one collector group; battles go by job start, never by outcome.
    assert frozen["battles"] == ["g0-t1", "g0-t0"]
    payloads = [json.loads(gzip.decompress(base64.b64decode(data["replays"][key])))
                for key in ("g0-t0", "g0-t1")]
    assert payloads[0]["highlights"] == [highlight] and payloads[1]["highlights"] == []
    scenario = report_html.display_data(source)["scenarios"][1]  # without notes
    assert (scenario["featured"], scenario["featured_reason"]) == ("g0-t1", "first_model_run")
    assert (scenario["title"], scenario["heading"]) == ("frozen", None)


def test_a_job_without_a_recorded_scenario_still_gets_a_readable_title(tmp_path):
    # Older random-battle jobs (runs/twwarhammer3/battle/attack-*) record no scenario.
    random_battle = configured_job(tmp_path, "random", scenario=None)
    stopped = make_job(tmp_path, "stopped", [])
    path = stopped / "manifest.json"
    path.write_text(json.dumps({**json.loads(path.read_text()), "scenario": None}))
    data = report_html.display_data(report.collect([random_battle]))
    assert data["scenarios"][0]["title"] == "No scenario recorded"
    data = report_html.display_data(report.collect([stopped]))
    assert data["scenarios"] == [] and data["omitted"]["setup_only"] == [0]


def test_two_models_of_one_policy_are_two_controllers_paired_within_each_launch(tmp_path):
    # check_wh3_report_browser.cjs reads the page's names of these controllers.
    jobs = pair_jobs(tmp_path)
    source = report.collect(jobs)
    pooled, high = source["groups"]  # pair-c ran on --effort high
    assert [row["controller"] for row in pooled["controllers"]] == [
        "llm_rules / +0s", "llm_rules@gpt-6-luna/medium / +0s"]
    (paired,) = pooled["paired"]
    assert paired["n"] == 2 and paired["mean"] == pytest.approx(.1)
    assert paired["unpaired_instances"] == []
    assert {trial["instance"] for trial in high["trials"]} == {str(jobs[2])}
    data = embedded(report_html.render(source))
    assert data["scenarios"][0]["featured_reason"] == "first_model_run"
    assert [(trial["policy"], *[(trial["card"] or {}).get(key) for key in ("model", "effort")])
            for group in data["report"]["groups"] for trial in group["trials"]] == [
        ("llm_rules", "gpt-6-sol", "low"), ("llm_rules@gpt-6-luna/medium", "gpt-6-luna", "medium"),
    ] * 2 + [("llm_rules", "gpt-6-sol", "high"), ("llm_rules@gpt-6-luna/medium", None, None)]
    # The page finds the prompt and the readable name by the base policy name.
    assert data["prompts"]["pair-a"] == {"llm_rules_prompt.md": "Invented rules-only prompt."}
    assert {battle["commander"]["kind"] for battle in data["battles"].values()} == {"model"}


def test_modes_follow_the_lobby_type_and_a_siege_splits_by_role():
    assert report_html.mode_of({}) == "land"  # classic is the lobby default
    assert report_html.mode_of({"battle_type": "river_crossing_battle"}) == "chokepoint"
    assert report_html.mode_of({"battle_type": "siege", "attacker": "player"}) == "siege_attack"
    assert report_html.mode_of({"battle_type": "siege", "attacker": "enemy"}) == "siege_defence"
    keys = [key for key, _, _ in report_html.MODES]
    # Every lobby type the setup supports has a section, even before any battle of it ran.
    assert {report_html.mode_of({"battle_type": kind}) for kind in setup.ENGINE_TYPES} <= set(keys)
    assert len(keys) == len(set(keys))


@pytest.mark.parametrize('kind, result, expected, basis', [
    ('conquest', {'objectives': {'tickets': {'us': 250, 'enemy': 900}, 'tickets_goal': 1000}},
     .25, 'tickets'),
    ('conquest', {'objectives': {'tickets': {'us': 250, 'enemy': 900}}}, None, 'tickets'),
    ('siege', {'objectives': {'points': {'c1': {'held_ms': 3000, 'observed_ms': 10000}}}},
     .3, 'objective_time'),
    # A siege defence scores the enemy broken, like a land battle; ownership stays a measure.
    ('siege_defence', {'objectives': {'points': {'c1': {'held_ms': 9900, 'observed_ms': 10000}}}},
     1.0, None),
    ('survival', {}, None, 'duration'),
])
def test_mode_progress_never_substitutes_casualties_for_an_objective(
        tmp_path, kind, result, expected, basis):
    scenario = {'name': 'objective', 'battle_type': kind,
                'attacker': {'siege': 'player', 'siege_defence': 'enemy'}.get(kind)}
    if kind == 'siege_defence':
        scenario['battle_type'] = 'siege'
    job = configured_job(tmp_path, 'objective', scenario=scenario)
    path = job / 'episode-0000/result.json'
    saved = json.loads(path.read_text())
    saved.update(final={'enemy': {'men0': 1000, 'men': 0, 'active_men': 0}}, **result)
    path.write_text(json.dumps(saved))
    battle = report_html.display_data(report.collect([job]))['battles']['g0-t0']
    assert battle['progress'] == expected
    assert battle['progress_basis'] == basis


def test_the_page_shows_core_scenarios_and_only_their_completed_battles(tmp_path):
    core = make_job(tmp_path, "core", [("hold", 0, "lost"), ("skills", 0, "policy_failure"),
                                       ("skills", .2, "won")])
    variant = configured_job(tmp_path, "variant", scenario={"name": "variant"})
    unplayed = make_job(tmp_path, "unplayed", [("hold", 0, "policy_failure")])
    path = unplayed / "manifest.json"
    path.write_text(json.dumps({**json.loads(path.read_text()), "scenario": {"name": "later"}}))
    source = report.collect([core, variant, unplayed])
    notes = {"scenarios": {"frozen": {"core_candidate": True, "short": "Frozen"},
                           "later": {"core_candidate": True}, "variant": {"title": "Variant"}}}
    data = embedded(report_html.render(source, notes))
    # One scenario: the core one with completed battles; the core one without any is absent.
    (scenario,) = data["scenarios"]
    assert (scenario["name"], scenario["short"]) == ("frozen", "Frozen")
    assert scenario["battles"] == ["g0-t0", "g0-t2"]
    assert [row["battles"] for row in scenario["rows"]] == [["g0-t0"], ["g0-t2"]]
    assert sorted(data["omitted"]["battles"]) == ["g0-t1", "g1-t0", "g2-t0"]
    # Battles off the page embed no replay; the collector's groups stay complete.
    assert set(data["replays"]) <= {"g0-t0", "g0-t2"}
    assert data["report"]["groups"] == report_html._portable(source)["groups"]
    # A report without any core scenario (an ad hoc report) shows every scenario.
    names = [entry["name"] for entry in report_html.display_data(source)["scenarios"]]
    assert sorted(names) == ["frozen", "variant"]


def test_development_counts_losses_as_seen_and_accepted_orders_by_kind():
    def unit(uid, men, men0=100):
        return {"id": uid, "x": 0, "z": 0, "men": men, "men0": men0}

    def order(kind, status="acknowledged", unit_id="f1"):
        return {"order": {"unit": unit_id, "type": kind}, "status": status}

    frames = [
        {"time_ms": 0, "friendly": [unit("f1", 100)], "enemy": [], "enemy_roster": []},
        {"time_ms": 4000, "friendly": [unit("f1", 90)], "enemy": [unit("e1", 80)],
         "enemy_roster": []},
        # e1 out of view keeps its last count; e2 never seen is not counted, even dead.
        {"time_ms": 9000, "friendly": [unit("f1", 70)], "enemy": [],
         "enemy_roster": [{"id": "e2", "dead": True}]},
        {"time_ms": 12000, "friendly": [unit("f1", 60)], "enemy": [],
         "enemy_roster": [{"id": "e1", "dead": True}]},
    ]
    decisions = [
        {"applied_ms": 1000, "orders": [order("move"), order("ability")], "steps": [
            {"status": "acknowledged"}, {"status": "queued"}]},
        {"applied_ms": 6000, "orders": [order("attack"), order("move"), order("halt")],
         "steps": [{"status": "rejected"}, {"status": "acknowledged"},
                   {"status": "acknowledged"}]},
        {"applied_ms": None, "orders": [order("move")], "steps": [{"status": "issued"}]},
        {"applied_ms": 11000, "orders": [order("reinforce", unit_id="army")],
         "steps": [{"status": "acknowledged"}]},
    ]
    assert report_html.development({"frames": frames, "decisions": decisions}) == {
        "step_s": 5, "end_s": 12.0, "own": [0, 10, 30, 40], "enemy": [0, 20, 20, 100],
        "orders": {"move": [1, 1, 0, 0], "ability": [1, 0, 0, 0], "other": [0, 1, 0, 0],
                   "reinforce": [0, 0, 1, 0]}}


def test_armies_read_as_races_and_roles():
    siege = {"battle_type": "siege", "attacker": "enemy",
             "player": {"faction": "wh3_dlc23_chd_astragoth", "units": ["a"] * 9},
             "enemy": {"faction": "wh_main_grn_greenskins", "units": ["b"] * 16}}
    assert report_html.armies(siege)["line"] == (
        "9 Chaos Dwarf units defending against 16 Greenskin units")
    attack = {"attacker": "player", "player": {"faction": "wh_main_brt_bretonnia", "units": ["a"]},
              "enemy": {"faction": "wh_main_emp_empire", "units": ["b", "c"]}}
    assert report_html.armies(attack)["line"] == "1 Bretonnian unit attacking 2 Empire units"
    # An unknown race keeps its readable faction name; no role reads "against".
    other = {"player": {"faction": "wh9_main_xyz_new_people", "units": ["a", "b"]},
             "enemy": {"faction": "wh_main_dwf_dwarfs"}}
    assert report_html.armies(other)["line"] == "2 New People units against Dwarf army"


def test_harness_ignores_presentation_files_at_both_layouts_and_tracks_exports():
    definition = {"scenario": {"name": "siege"}}
    for folder in ("battle", "results"):
        src = f"src/twwarhammer3/{folder}/"

        def identity(report_hash, exporter_hash):
            files = {src + "report_html.py": report_hash, src + "export.py": exporter_hash}
            return report_html.harness(definition, {"provenance": {"source_files": files}})

        assert identity("before", "a") == identity("after", "a")
        assert identity("before", "a") != identity("before", "b")


def test_a_historical_reference_policy_keeps_its_display_label():
    old = {"policy": "twwarhammer3.battle.reference:Concentrate"}
    current = {"policy": "twwarhammer3.controllers.reference:Concentrate"}
    assert report_html.commander(old, {}) == report_html.commander(current, {})
    assert report_html.commander(old, {})["name"] == "Concentrate"
