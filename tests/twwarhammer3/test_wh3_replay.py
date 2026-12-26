import base64
import gzip
import json
import re
from copy import deepcopy

import pytest

from gameai.provenance import REPO_ROOT
from twwarhammer3.results import replay, report, report_html

G1 = REPO_ROOT / "runs/twwarhammer3/battle/bench-g1-cavalry-ai10-01-20261014"


def frame(time, friendly=None, enemy=None, **extra):
    return {"time_ms": time, "seq": time, "friendly": friendly or [], "enemy": enemy or [],
            "enemy_roster": [], "source": {"file": "trace.jsonl", "line": time + 1}, **extra}


def unit(uid="f1", states=None, **extra):
    return {"id": uid, "type": "demo_knight", "state": states if states is not None else [],
            "men": 10, "men0": 10, "x": 0, "z": 0, **extra}


def test_public_replay_keeps_siege_readings_without_inventing_missing_flags():
    # mailbox.py's public siege fields: climbing is private and must stay out.
    observation = frame(1000, [unit(on_wall=True, can_climb=True, can_siege=False,
                                     climbing=True), unit("f2")],
                        [unit("e1", on_wall=False)],
                        setup={"private": "SECRET"}, evaluation={"private": "SECRET"})
    recorded = replay.public_frame(observation, {"file": "replay.jsonl", "line": 1})
    own, absent = recorded["friendly"]
    assert own["on_wall"] is True and own["can_climb"] is True and own["can_siege"] is False
    assert recorded["enemy"][0]["on_wall"] is False
    assert not {"on_wall", "can_climb", "can_siege"} & absent.keys()
    assert "climbing" not in own and "SECRET" not in json.dumps(recorded)


@pytest.mark.parametrize("kind,text", [("besiege", "besiege w3"),
                                      ("attack_building", "attack building g1")])
def test_replay_siege_steps_keep_the_target_and_acknowledgement(kind, text):
    target = "w3" if kind == "besiege" else "g1"
    decision = {"orders": [{"order": {"unit": "f1", "type": kind, "target": target},
                            "status": "acknowledged", "ack": {"ok": True}}]}
    step, = replay.order_steps(decision, frame(0, [unit()]), {})
    assert step["target"] == target
    assert step["text"] == text and step["status"] == "acknowledged"
    decision["orders"][0].update(status="rejected", ack={"ok": False, "error": "unreachable"})
    refused, = replay.order_steps(decision, None, {})
    assert refused["target"] == target and refused["status"] == "rejected"
    assert "rejected" in replay.summary_lines([refused], {})[0]["text"]


def test_missing_observation_or_state_never_becomes_death_rally_or_contact():
    frames = [frame(0, [unit(states=["routing"])], [unit("e1")]), frame(1000),
              frame(2000, [unit(states=["melee"])], [unit("e1", men=0)])]
    assert replay.state_events(frames, []) == []
    frames[1]["friendly"] = [{"id": "f1", "error": "no data"}]
    assert replay.state_events(frames, []) == []


def test_visible_transitions_objectives_timer_and_confirmed_roster_death():
    a = frame(0, [unit(commander=True)], [unit("e1", commander=True)], remaining_ms=65000,
              mode={"capture_points": [{"id": "p1", "holder": "enemy"}]})
    b = frame(1000, [unit(states=["melee", "routing"], commander=True,
                          morale={"effect": "Attacked in the rear"})],
              remaining_ms=59000, mode={"capture_points": [{"id": "p1", "holder": "friendly"}]})
    c = frame(2000, [unit()], enemy_roster=[{"id": "e1", "type": "general", "dead": True}])
    d = frame(3000, [unit(men=0, commander=True)])
    events = replay.state_events([a, b, c, d], ["demo_knight"])
    assert {e["kind"] for e in events} == {"contact", "rout", "rally", "death", "objective",
                                           "timer"}
    rout = next(e for e in events if e["kind"] == "rout")
    assert "general" in rout["caption"] and "protected" in rout["caption"]
    assert "Attacked in the rear" in rout["caption"]
    assert sum(e["kind"] == "death" for e in events) == 2
    assert "general" in next(e["caption"] for e in events if e["unit"] == "e1")
    assert all(e["source"] for e in events)


def test_order_lapsed_requires_a_live_visible_target_and_no_superseding_order():
    decision = {"time_ms": 0, "applied_ms": 1000, "orders": [
        {"order": {"unit": "f1", "type": "attack", "target": "e1"}, "ack": {"ok": True}}]}
    snapshot = frame(2000, [unit(states=["idle"])], [unit("e1")])
    assert replay.order_events([decision], [snapshot])[0]["kind"] == "lapsed"
    for bad in [frame(2000, [unit(states=["idle"])]),
                frame(6001, [unit(states=["idle"])], [unit("e1")]),
                frame(2000, [{"id": "f1", "men": 10}], [unit("e1")])]:
        assert replay.order_events([decision], [bad]) == []
    queued = deepcopy(decision)
    queued["orders"][0]["ack"]["queued"] = True
    assert replay.order_events([queued], [snapshot]) == []
    superseded = deepcopy(decision)
    superseded.update(time_ms=1500, applied_ms=1800)
    superseded["orders"][0]["order"]["type"] = "move"
    assert replay.order_events([decision, superseded], [snapshot]) == []


@pytest.mark.parametrize("rejection,text", [("unreachable", "destination unreachable"),
                                            ("unit_routing", "unit is fleeing")])
def test_replay_public_boundary_identity_and_exact_text(tmp_path, rejection, text):
    episode = tmp_path / "episode-0000"
    episode.mkdir()
    prompt = "</script> literal prompt & unicode ☃"
    a = frame(1000, [unit()], [unit("e1")], evaluation={
        "hidden": "SECRET", "version": 2, "enemy": {"units": {"destroyed": 15}}},
              setup={"private": "SECRET"}, final={"hidden": "SECRET"})
    b = frame(6000, [unit(x=3, z=4)], [], enemy_roster=[{"id": "e1", "type": "demo"}])
    records = [
        {"kind": "observation", "observation": a},
        {"kind": "decision", "seq": 1000, "time_ms": 1000, "request": "r1",
         "orders": [{"unit": "f1", "type": "move", "x": 4, "z": 5},
                    {"unit": "f1", "type": "move", "x": 6, "z": 7}],
         "behavior": {"prompt": prompt, "reason": "Quote me", "notes": "Notes", "attempts": [
             {"text": prompt, "seconds": 3, "provider_processing_ms": 2500, "usd": 0.1}]}},
        {"kind": "ack", "request": "r1", "latency": {"think_s": 3.1, "roundtrip_s": 3.5},
         "ack": {"applied_ms": 4500, "results": [
             {"index": 2, "unit": "f1", "ok": False, "error": rejection},
             {"index": 1, "unit": "f1", "ok": True, "queued": True}]}},
        {"kind": "observation", "observation": b},
        {"kind": "decision", "seq": 6000, "time_ms": 6000, "request": "r2",
         "orders": [{"unit": "f1", "type": "halt"}]},
    ]
    (episode / "trace.jsonl").write_text("\n".join(map(json.dumps, records)) + '\n{"kind":')
    data = replay.build(episode, {"config": {}, "scenario": {}})
    assert "SECRET" not in json.dumps(data)
    assert all("evaluation" not in f and "final" not in f for f in data["frames"])
    assert [f["time_ms"] for f in data["frames"]] == [1000, 6000]
    decision = data["decisions"][0]
    assert decision["prompt"] == prompt == decision["attempts"][0]["text"]
    assert decision["after_frame"] == 1 and decision["displacements"][0]["metres"] == 5
    assert [o["status"] for o in decision["orders"]] == ["queued", "rejected"]
    assert next(e["caption"] for e in data["events"] if e["kind"] == "rejected") == (
        f"Order rejected: Demo Knight: walk 10 m north-east ({text})")
    assert data["summary"]["unacknowledged_orders"] == 1
    assert len(data["warnings"]) == 1
    assert not any(e["kind"] == "death" for e in data["events"])
    assert decision["latency_parts"]["transport_residual_s"] == 0.5
    assert decision["latency_parts"]["harness_roundtrip_residual_s"] == pytest.approx(0.4)


def test_recorder_gaps_terminal_frames_and_visibility_keep_stable_ids(tmp_path):
    episode = tmp_path / "episode-0000"
    episode.mkdir()
    base = {"job": "j", "battle": "b", "recorder": 1, "time_ms": 0,
            "friendly": [{"id": "f1", "x": 1, "z": 2}], "enemy": [{"id": "e1", "x": 3, "z": 4}],
            "enemy_roster": [{"id": "e1"}]}
    records = [base, {**base, "time_ms": 1000, "enemy": []}, {**base, "time_ms": 4000},
               {**base, "time_ms": 4300, "terminal": True, "result": "won"},
               {**base, "time_ms": 5000, "battle": "wrong"}]
    (episode / "trace.jsonl").write_text(
        json.dumps({"kind": "battle", "observation": {**base, "seq": 0}}))
    (episode / "replay.jsonl").write_text("\n".join(map(json.dumps, records)) + "\n{")
    payload = replay.build(episode, {"config": {}, "scenario": {}})
    frames = [f for f in payload["frames"] if f["source"]["file"] == "replay.jsonl"]
    assert [f["time_ms"] for f in frames] == [0, 1000, 4000, 4300]
    assert frames[1]["enemy"] == []
    assert frames[0]["enemy"][0]["id"] == frames[2]["enemy"][0]["id"] == "e1"
    assert frames[-1]["result"] == "won"
    assert len(payload["warnings"]) == 2
    assert not any(e["kind"] == "death" for e in payload["events"])


def test_sample_interval_is_the_recorders_or_the_observed_spacing_without_it(tmp_path):
    # A trace-only run claimed config observe_ms (1000) while its frames were ~5 s apart.
    trace = tmp_path / "trace-only" / "episode-0000"
    trace.mkdir(parents=True)
    observations = [{"kind": "observation", "observation": frame(t, [unit()])}
                    for t in (0, 5000, 10100, 14900, 20000)]
    (trace / "trace.jsonl").write_text("\n".join(map(json.dumps, observations)))
    manifest = {"config": {"observe_ms": 1000}, "scenario": {}}
    assert replay.build(trace, manifest)["sample_interval_ms"] == 5000
    recorder = tmp_path / "recorder" / "episode-0000"
    recorder.mkdir(parents=True)
    base = {"job": "j", "battle": "b", "recorder": 1, "friendly": [{"id": "f1", "x": 1, "z": 2}],
            "enemy": [], "enemy_roster": []}
    (recorder / "trace.jsonl").write_text(
        json.dumps({"kind": "battle", "observation": {**base, "time_ms": 0, "seq": 0}}))
    (recorder / "replay.jsonl").write_text(
        "\n".join(json.dumps({**base, "time_ms": t}) for t in (0, 500, 1000)))
    manifest = {**manifest, "recorder": {"enabled": True, "interval_ms": 500}}
    assert replay.build(recorder, manifest)["sample_interval_ms"] == 500


@pytest.mark.skipif(not G1.exists(), reason="local original-engine evidence absent")
def test_g1_matches_trace_and_never_invents_general_death():
    payloads = [replay.build(p) for p in sorted(G1.glob("episode-*"))]
    sol = payloads[2]
    assert sol["summary"] == {"decisions": 96, "orders": 441, "acknowledged_orders": 436,
                              "unacknowledged_orders": 5, "rejections": 29, "orders_batches": 87,
                              "empty_decisions": 9, "notes_changes": 29}
    assert sum(o.get("ack", {}).get("error") == "unreachable"
               for d in sol["decisions"] for o in d["orders"]) == 23
    assert any(e["kind"] == "rout" and e["unit"] == "e1" for e in sol["events"])
    assert not any(e["kind"] == "death" and e["unit"] == "e1" for e in sol["events"])
    assert [len(p["frames"]) for p in payloads] == [423, 302, 98]
    assert all(len(gzip.compress(json.dumps(p).encode())) < 500_000 for p in payloads)
    collected = report.collect([G1])
    trial = collected["groups"][0]["trials"][2]
    assert trial["llm"]["usd"] == pytest.approx(0.793363)
    # The verdict's information age is the collector's: non-empty batches only.
    assert trial["metrics"]["order_age_s"]["p50"] == 5.25
    html = report_html.render(collected)
    # Nine trials of this scale, including base64 expansion, fit well below 20 MiB.
    assert len(html.encode()) * 3 < 20 * 1024 * 1024
    embedded = json.loads(
        re.search(r'id="report-data" type="application/json">(.*?)</script>', html, re.S)[1])
    # The page embeds the fields it draws, rounded (report_html.compact), and its route outline.
    assert json.loads(gzip.decompress(base64.b64decode(embedded["replays"]["g0-t2"]))) == {
        **report_html.compact(sol), "highlights": []}
    # 87 batches of orders, one never acknowledged: its age is unknown, not zero.
    timing = embedded["battles"]["g0-t2"]["timing"]
    assert len(timing["ages"]) == 86
    assert len(embedded["prompts"]) == 1


KNIGHTS = {"name": "Knights of the Realm", "short": "KR", "role": "Lance cavalry",
           "about": "Charge cavalry.", "glyph": "cavalry"}
NOTES = {"units": {"wh_main_brt_cav_knights_of_the_realm": KNIGHTS,
                   "wh_main_brt_cha_lord_4": {"name": "Lord", "short": "Lord",
                                              "role": "Mounted lord", "glyph": "general"}}}


def test_roster_names_numbers_describes_and_reads_base_stats(tmp_path):
    episode = tmp_path / "episode-0000"
    episode.mkdir()
    knights = {"type": "wh_main_brt_cav_knights_of_the_realm", "class": "cavalry"}
    friendly = [{"id": "f10", "type": "wh_main_brt_cav_grail_knights", "class": "cavalry"},
                {"id": "f2", **knights}, {"id": "f1", **knights},
                {"id": "f3", "type": "wh_main_brt_cha_lord_4", "class": "lord"},
                {"id": "f4", "type": "wh3_main_kho_inf_chaos_warriors_0", "class": "infantry"},
                {"id": "f11", "type": "wh_main_chs_mon_trolls", "class": "infantry"},
                {"id": "f12", "type": "wh_main_emp_cav_luminark", "class": "missile_chariot"}]
    (episode / "trace.jsonl").write_text(json.dumps({"kind": "observation", "observation": {
        "seq": 0, "time_ms": 0, "friendly": friendly, "enemy": [
            {"id": "e1", **knights}, {"id": "e3", "type": "wh_main_emp_inf_handgunners"},
            *({"id": uid, "type": "wh_main_emp_inf_halberdiers"} for uid in ("e2", "e4"))]}}))
    (episode / "unit_names.json").write_text(json.dumps({"f3": "Recorded lord",
                                                         "f10": "Grail Knights"}))
    (episode / "result.json").write_text(json.dumps({"setup": {"unit_base_stats": (
        "wh_main_brt_bretonnia@wh_main_brt_cav_knights_of_the_realm:stat_armour=100.00/"
        "scalar_speed=84.00/stat_melee_attack=32.50/stat_unrecorded=1.00;"
        "wh_main_brt_cha_lord_4:stat_armour=110.00@@wh_main_emp_empire@"
        "wh_main_emp_inf_handgunners:stat_ammo=22.00/scalar_missile_range=145.00")}}))
    roster = replay.build(episode, {"config": {}, "scenario": {}}, NOTES)["roster"]
    assert [(u["id"], u["display"], u["short"], u["role"], u["glyph"]) for u in roster] == [
        ("f1", "Knights of the Realm 1", "KR1", "Lance cavalry", "cavalry"),
        ("f2", "Knights of the Realm 2", "KR2", "Lance cavalry", "cavalry"),
        ("f3", "Lord", "Lord", "Mounted lord", "general"),  # notes win over unit_names.json
        ("f4", "Chaos Warriors", "CW", "Infantry", "infantry"),  # type key, asset number gone
        ("f10", "Grail Knights", "GK", "Cavalry", "cavalry"),
        ("f11", "Trolls", "T", "Monsters or beasts", "monster"),  # recorded as infantry
        ("f12", "Luminark", "Lum", "Missile chariot", "chariot"),
        ("e1", "enemy Knights of the Realm", "KR", "Lance cavalry", "cavalry"),
        # bench-g1 without notes labelled both "H1": shared initials take three letters
        ("e2", "Halberdiers 1", "Hal1", "Unit", "unknown"),
        ("e3", "Handgunners", "Han", "Unit", "unknown"),
        ("e4", "Halberdiers 2", "Hal2", "Unit", "unknown")]
    assert roster[0]["about"] == "Charge cavalry." and roster[3]["about"] is None
    assert roster[0]["stats"] == {"armour": 100, "speed": 84, "melee_attack": 32.5}
    assert roster[0]["stats_source"] == "result.json setup.unit_base_stats"
    assert roster[3]["stats"] is None
    assert replay.base_stats("x@a:stat_ammo=22.00/scalar_missile_range=145.00") == {
        "a": {"ammo": 22, "range_m": 145}}


def test_a_team_replay_keeps_owners_and_every_message_with_its_recorded_fate(tmp_path):
    """The bridge records a send with its acknowledgement and each arrival; a refusal, a muted
    link and a receiver without units left must not read as a delivered message."""
    def send(n, sender, message, accepted=True, reason=None):
        return {"kind": "team", "event": "communication", "record": {
            "event": "send", "sender": sender, "message": message,
            "ack": {"send": n, "accepted": accepted, "reason": reason, "time_ms": 1000 * n}}}

    def arrival(n, sender, recipient, **fate):
        return {"kind": "team", "event": "communication", "record": {
            "event": "arrival", "recipient": recipient, **fate,
            "record": {"send": n, "sender": sender, "arrived_ms": 1000 * n + 300}}}

    def text(to, words):
        return {"channel": "text", "to": to, "text": words}
    episode = tmp_path / "episode-0000"
    episode.mkdir()
    (episode / "trace.jsonl").write_text("\n".join(map(json.dumps, [
        {"kind": "team", "event": "partition", "ownership": {"left": ["f1", "f3"],
                                                             "right": ["f2"]}},
        send(1, "left", text("right", "Hold f2.")),
        send(1, "right", text("left", "Coming.")),  # each captain counts its own sends
        arrival(1, "left", "right", delivered=True),
        arrival(1, "right", "left", delivered=False),
        send(2, "left", text("right", "Go."), accepted=False, reason="anchor"),
        send(3, "left", {"channel": "signal", "code": "READY"}),
        arrival(3, "left", "right", delivered=True),
        arrival(3, "left", "commander", delivered=True),
        send(4, "right", text("left", "f2 broken.")),
        arrival(4, "right", "left", delivered=False, reason="muted")])))
    data = replay.build(episode, {"config": {}, "scenario": {}})
    assert data["owners"] == {"f1": "left", "f3": "left", "f2": "right"}
    assert data["messages"] == [
        {"time_ms": 1000, "from": "left", "to": "right", "text": "Hold f2.",
         "arrived": ["right"], "arrived_ms": 1300},
        {"time_ms": 1000, "from": "right", "to": "left", "text": "Coming.", "arrived": [],
         "arrived_ms": 1300, "lost": "lost"},
        {"time_ms": 2000, "from": "left", "to": "right", "text": "Go.", "arrived": [],
         "refused": "anchor"},
        {"time_ms": 3000, "from": "left", "to": None, "text": "READY",
         "arrived": ["right", "commander"], "arrived_ms": 3300},
        {"time_ms": 4000, "from": "right", "to": "left", "text": "f2 broken.", "arrived": [],
         "arrived_ms": 4300, "lost": "muted"}]


def test_a_mirror_battle_says_which_side_a_unit_is_on(tmp_path):
    """Wrong version (until 2026-12-26): "Empire Knights 1: attack Empire Knights 1"."""
    knights = {"type": "wh_main_emp_cav_empire_knights", "men": 45, "men0": 45, "state": []}
    seen = {"battle": "b", "job": "j", "friendly": [{"id": "f1", **knights}],
            "enemy": [{"id": "e1", **knights}, {"id": "e2", **knights}]}
    fled = {**seen, "enemy": [{"id": "e1", **knights, "state": ["routing"]}, seen["enemy"][1]]}
    order = {"unit": "f1", "type": "attack", "target": "e1", "mode": "melee"}
    episode = tmp_path / "episode-0000"
    episode.mkdir()
    (episode / "trace.jsonl").write_text("\n".join(map(json.dumps, [
        {"kind": "observation", "observation": {**seen, "seq": 1, "time_ms": 1000}},
        {"kind": "decision", "request": "r1", "seq": 1, "time_ms": 1000, "orders": [order]},
        {"kind": "ack", "request": "r1", "ack": {"applied_ms": 1500, "results": [
            {"index": 1, "ok": True}]}},
        {"kind": "observation", "observation": {**fled, "seq": 2, "time_ms": 3000}}])))
    data = replay.build(episode, {"config": {}, "scenario": {}})
    assert [unit["display"] for unit in data["roster"]] == [
        "Empire Knights", "enemy Empire Knights 1", "enemy Empire Knights 2"]
    (decision,) = data["decisions"]
    assert decision["summary"][0]["text"] == (
        "Empire Knights: attack enemy Empire Knights 1 in melee")
    assert decision["next"][-1]["text"] == "Enemy Empire Knights 1 began fleeing at 0:03"
    assert "Enemy Empire Knights 1 began fleeing" in [e["caption"] for e in data["events"]]


def item(order, ok=True, error=None, queued=False):
    if ok is None:
        return {"order": order, "status": "issued; acknowledgement missing"}
    return {"order": order, "ack": {"ok": ok, "error": error, "queued": queued},
            "status": "rejected" if not ok else "queued" if queued else "acknowledged"}


LABELS = {"f1": "Knights 1", "f2": "Lord", "f3": "Archers", "f4": "Guard", "f5": "Knights 2",
          "e1": "Cannon", "e2": "Gunners"}


def test_orders_read_as_one_line_per_unit_with_distances_and_compass_points():
    basis = frame(0, [unit("f1"), unit("f3", x=10, z=10)])
    decision = {"orders": [
        item({"unit": "f1", "type": "move", "x": 0, "z": 100, "run": True}),
        item({"unit": "f2", "type": "ability",
              "ability": "wh_main_character_abilities_foe_seeker"}),
        item({"unit": "f1", "type": "move", "x": 100, "z": 100, "run": True, "queue": True},
             queued=True),
        item({"unit": "f1", "type": "attack", "target": "e1", "mode": "melee", "queue": True},
             queued=True),
        item({"unit": "f3", "type": "move", "x": -90, "z": -90}, ok=False, error="unreachable"),
        item({"unit": "f3", "type": "attack", "target": "e1", "mode": "ranged", "queue": True},
             ok=False, error="queue_predecessor_failed_or_missing"),
        item({"unit": "f4", "type": "behaviour", "behaviour": "fire_at_will", "enabled": False},
             ok=None),
        item({"unit": "army", "type": "ability", "ability": "wh3_main_army_abilities_blood_rite"}),
    ]}
    steps = replay.order_steps(decision, basis, LABELS)
    assert [(s["kind"], s["queued"], s["status"]) for s in steps[:4]] == [
        ("move", False, "acknowledged"), ("ability", False, "acknowledged"),
        ("move", True, "queued"), ("attack", True, "queued")]
    assert steps[4]["error_text"] == "destination unreachable" and steps[4]["x"] == -90
    assert replay.summary_lines(steps, LABELS) == [
        {"unit": "f1", "status": "ok", "text": "Knights 1: run 100 m north, then run 100 m east, "
                                               "then attack Cannon in melee"},
        {"unit": "f2", "status": "ok", "text": "Lord: use Foe Seeker"},
        {"unit": "f3", "status": "rejected",
         "text": "Archers: walk 140 m south-west (rejected: destination unreachable), then shoot "
                 "at Cannon (rejected: the step before it failed or was missing)"},
        {"unit": "f4", "status": "unacknowledged", "text": "Guard: turn fire at will off"},
        {"unit": None, "status": "ok", "text": "Army: use Blood Rite"}]
    assert replay.summary_lines([], LABELS) == []
    # A spell is named without its lore; a build names the option and slot in words.
    assert replay.ability_name("wh3_main_spell_tzeentch_blue_fire_of_tzeentch") == (
        "Blue Fire of Tzeentch")
    assert replay.step_text({"type": "build", "option": "tower_magic_3", "slot": "s1"}, None,
                            {}) == "build magic tower 3 on slot 1"


def test_next_facts_report_recorded_outcomes_within_each_units_window():
    def knight(uid, x=0, z=0, target=None, states=("moving",)):
        return unit(uid, x=x, z=z, target=target, states=list(states))

    first = {"applied_ms": 1000, "orders": [
        item({"unit": "f1", "type": "attack", "target": "e1", "mode": "melee"}),
        item({"unit": "f2", "type": "move", "x": 0, "z": 50}),
        item({"unit": "f3", "type": "attack", "target": "e2", "mode": "melee"}),
        item({"unit": "f4", "type": "move", "x": 900, "z": 0}, ok=False, error="unreachable"),
        item({"unit": "f5", "type": "attack", "target": "e2", "mode": "melee"})]}
    second = {"applied_ms": 5000, "orders": [item({"unit": "f3", "type": "halt"})]}
    frames = [frame(500, [knight("f1"), knight("f2"), knight("f3"), knight("f5")],
                    [unit("e1"), unit("e2")]),
              frame(1000, [knight("f1", target="e1"), knight("f2")], [unit("e1")]),
              frame(2000, [knight("f1", target="e1", states=["melee"]), knight("f2", z=30)],
                    [unit("e1", states=["melee"])]),
              frame(3000, [knight("f2", z=48)], [unit("e1", states=["routing"])]),
              frame(40000)]
    for decision in (first, second):
        decision["steps"] = replay.order_steps(decision, frames[0], LABELS)
    facts = replay.next_facts(0, [first, second], frames, LABELS, replay.state_events(frames, []))
    assert [fact["text"] for fact in facts] == [
        "Guard: rejected by the game (destination unreachable)",
        "Lord moved about 50 m in 2 s; closest to the final waypoint: 2 m at 0:03",
        "No melee between Archers and Gunners recorded before its next order at 0:05",
        "No melee between Knights 2 and Gunners recorded before 30 s later",
        "Knights 1 in melee with Cannon from 0:02",
        "Cannon began fleeing at 0:03"]
    assert facts[-1]["unit"] == "e1" and facts[-1]["time_ms"] == 3000


def test_melee_with_a_target_needs_it_close_by():
    """visual-sol 3:24: Knights of the Realm 2 targeted Handgunners 1 while in melee with the
    general 16 m away, 89 m from the handgunners; that is no melee with the handgunners."""
    first = {"applied_ms": 1000, "orders": [
        item({"unit": "f1", "type": "attack", "target": "e1", "mode": "melee"})]}
    fighting = {"target": "e1", "states": ["melee"]}
    frames = [frame(0, [unit("f1")], [unit("e1", x=89), unit("e2", x=16)]),
              frame(2000, [unit("f1", **fighting)], [unit("e1", x=89), unit("e2", x=16)]),
              frame(3000, [unit("f1", x=50, **fighting)], [unit("e1", x=89), unit("e2", x=16)])]
    first["steps"] = replay.order_steps(first, frames[0], LABELS)
    facts = replay.next_facts(0, [first], frames, LABELS, replay.state_events(frames, []))
    assert [fact["text"] for fact in facts] == ["Knights 1 in melee with Cannon from 0:03"]


def test_next_facts_need_frames_after_the_orders_and_observed_target_transitions():
    """Regressions from real traces: the frame taken at applied_ms shows the battle before
    the orders (bench-g1 episode 0, 0:05); a target is watched while any of the batch's units
    attacks it (visual-sol 6:05, the general's rout at 6:21); an onset across an unobserved
    gap is not a time; no frame after the orders means no facts."""
    def attack(uid, target):
        return item({"unit": uid, "type": "attack", "target": target, "mode": "melee"})

    first = {"applied_ms": 1000, "orders": [attack("f1", "e1"), attack("f2", "e1"),
                                            attack("f3", "e2")]}
    second = {"applied_ms": 3500, "orders": [item({"unit": "f1", "type": "halt"})]}
    last = {"applied_ms": 4000, "orders": [attack("f4", "e1")]}
    fighting = {"target": "e1", "states": ["melee"]}
    frames = [frame(0, [unit("f1"), unit("f2"), unit("f3")], [unit("e1"), unit("e2")]),
              frame(1000, [unit("f1", **fighting), unit("f2"), unit("f3")],
                    [unit("e1"), unit("e2")]),
              frame(3000, [unit("f1"), unit("f2", **fighting), unit("f3")], [unit("e1")]),
              frame(4000, [unit("f1"), unit("f2", **fighting), unit("f3")],
                    [unit("e1", states=["routing"]), unit("e2", states=["routing"])])]
    decisions = [first, second, last]
    for decision in decisions:
        decision["steps"] = replay.order_steps(decision, frames[0], LABELS)
    transitions = replay.state_events(frames, [])
    facts = replay.next_facts(0, decisions, frames, LABELS, transitions)
    assert [(fact["time_ms"], fact["text"]) for fact in facts] == [
        (1000, "Knights 1 already in melee with Cannon at 0:01"),
        (1000, "No melee between Archers and Gunners recorded before the battle ended"),
        (3000, "Lord in melee with Cannon from 0:03"),
        (4000, "Cannon began fleeing at 0:04")]  # Gunners: unseen at 0:03, no onset time
    assert replay.next_facts(2, decisions, frames, LABELS, transitions) == []


def test_key_events_are_first_contact_first_rout_per_side_leaders_and_the_end():
    roster = [{"id": "f1", "side": "friendly"}, {"id": "f2", "side": "friendly", "protected": True},
              {"id": "f3", "side": "friendly"}, {"id": "e1", "side": "enemy", "commander": True},
              {"id": "e2", "side": "enemy"}, {"id": "e3", "side": "enemy"}]
    events = [{"kind": kind, "unit": uid} for kind, uid in (
        ("contact", "f1"), ("rout", "e2"), ("rout", "e3"), ("rout", "e1"), ("rally", "e1"),
        ("rout", "f2"), ("death", "f3"), ("death", "f2"), ("timer", None), ("end", None))]
    replay.mark_key_events(events, roster)
    assert [event["key"] for event in events] == [True, True, False, True, False, True, False,
                                                  True, False, True]


def test_longest_model_reply_needs_a_model_call_and_shows_once_the_reply_took_effect():
    scripted = {"time_ms": 0, "applied_ms": 300, "orders": [], "attempts": [],
                "latency": {"think_s": 0.004}, "source": {"line": 1}, "ack_source": {"line": 2}}
    assert replay.order_events([scripted], []) == []  # bench-g1 attack_nearest: no model
    model = {**scripted, "time_ms": 1000, "applied_ms": 5300, "attempts": [{"seconds": 4.1}],
             "latency": {"think_s": 4.2}, "ack_source": {"line": 9}}
    assert replay.order_events([scripted, model], []) == [{
        "kind": "longest_think", "time_ms": 5300, "decision": 1, "source": {"line": 9},
        "caption": "Longest model reply: 4.2 s"}]


def test_state_events_report_the_first_contact_once_and_no_rally_without_a_rout():
    # mark_key_events: the first contact is the only one state_events reports.
    # test_visible_transitions_objectives_timer_and_confirmed_roster_death compares only the
    # set of kinds, so a repeated contact or a rally without a rout passed it.
    frames = [frame(0, [unit("f1"), unit("f2")], remaining_ms=60001),
              frame(1000, [unit("f1", ["melee"]), unit("f2")], remaining_ms=60000),
              frame(2000, [unit("f1"), unit("f2", ["melee"])], remaining_ms=59000)]
    assert [(e["kind"], e["unit"], e["time_ms"]) for e in replay.state_events(frames, [])] == [
        ("contact", "f1", 1000), ("timer", None, 1000)]


def test_the_longest_model_reply_is_the_slowest_of_several_calls():
    def call(time_ms, think_s):
        return {"time_ms": time_ms, "applied_ms": time_ms + 500, "orders": [],
                "attempts": [{"seconds": think_s}], "latency": {"think_s": think_s},
                "source": {"line": time_ms}, "ack_source": {"line": time_ms + 1}}

    events = replay.order_events([call(0, 2.0), call(5000, 4.2), call(9000, 3.1)], [])
    assert [(e["kind"], e["decision"], e["caption"]) for e in events] == [
        ("longest_think", 1, "Longest model reply: 4.2 s")]


def test_a_queued_attack_onset_is_the_first_frame_after_its_orders_applied():
    # replay.onset: the frame at applied_ms shows the battle before the orders took effect.
    decision = {"applied_ms": 1000, "orders": [
        item({"unit": "f1", "type": "move", "x": 0, "z": 50}),
        item({"unit": "f1", "type": "attack", "target": "e1", "mode": "melee", "queue": True},
             queued=True)]}
    fighting = {"target": "e1", "states": ["melee"]}
    frames = [frame(0, [unit("f1")], [unit("e1")]),
              frame(1000, [unit("f1", **fighting)], [unit("e1")]),
              frame(2000, [unit("f1", z=20)], [unit("e1")]),
              frame(3000, [unit("f1", z=20, **fighting)], [unit("e1")])]
    decision["steps"] = replay.order_steps(decision, frames[0], LABELS)
    facts = replay.next_facts(0, [decision], frames, LABELS, [])
    assert [fact["text"] for fact in facts if "Cannon" in fact["text"]] == [
        "Knights 1 in melee with Cannon from 0:03"]


def test_build_records_enemy_displacements_and_the_scenarios_protected_units(tmp_path):
    # f2's type is protected by the scenario, so its rout is a key event although f1 routed
    # first on the same side (mark_key_events); f3's later rout is not. At 1 s the mod could
    # not read f3, so that frame has no position for it.
    episode = tmp_path / "episode-0000"
    episode.mkdir()
    general = {"type": "demo_general"}
    frames = [frame(0, [unit("f1"), unit("f2", **general), unit("f3")], [unit("e1")]),
              frame(1000, [unit("f1", ["routing"]), unit("f2", **general),
                           {"id": "f3", "error": "no data"}], [unit("e1", x=6, z=8)]),
              frame(2000, [unit("f1", ["routing"]), unit("f2", ["routing"], **general),
                           unit("f3")]),
              frame(3000, [unit("f1", ["routing"]), unit("f2", ["routing"], **general),
                           unit("f3", ["routing"])])]
    records = [{"kind": "observation", "observation": frames[0]},
               {"kind": "decision", "seq": 0, "time_ms": 0, "request": "r1", "orders": []},
               {"kind": "ack", "request": "r1",
                "latency": {"think_s": 0.004, "roundtrip_s": 0.01, "delay_ms": 1000},
                "ack": {"request": "r1", "based_on": 0, "applied_ms": 1000, "results": []}},
               *({"kind": "observation", "observation": f} for f in frames[1:])]
    (episode / "trace.jsonl").write_text("".join(json.dumps(r) + "\n" for r in records))
    data = replay.build(episode, {"config": {}, "scenario": {"protected": ["demo_general"]}})
    moves = {move["unit"]: move for move in data["decisions"][0]["displacements"]}
    assert sorted(moves) == ["e1", "f1", "f2"]
    assert moves["e1"] == {"unit": "e1", "side": "enemy", "from": [0, 0], "to": [6, 8],
                           "metres": 10.0}
    assert {entry["id"]: entry["protected"] for entry in data["roster"]} == {
        "f1": False, "f2": True, "f3": False, "e1": False}
    assert [(e["unit"], e["key"]) for e in data["events"] if e["kind"] == "rout"] == [
        ("f1", True), ("f2", True), ("f3", False)]


def test_a_team_members_orders_act_on_its_own_source_state_not_the_dispatchers_poll(tmp_path):
    # coord-detail--team--1's first batch: the dispatcher polled at 7.6 s, member ranged decided
    # on its state at 5.2 s (behavior source_ms, team.py), the game applied it at 7.9 s. The page
    # said 0.3 s old; the member's feedback delay, report.trial_metrics' order age, is 2.7 s.
    episode = tmp_path / "episode-0000"
    episode.mkdir()
    source, poll = frame(5200, [unit()]), frame(7600, [unit(z=30)])
    source["seq"], poll["seq"] = 1, 9
    move = {"unit": "f1", "type": "move", "x": 0, "z": 100}
    ack = {"applied_ms": 7900, "results": [{"index": 1, "unit": "f1", "ok": True}]}
    records = [{"kind": "observation", "observation": source},
               {"kind": "observation", "observation": poll},
               {"kind": "decision", "seq": 9, "time_ms": 7600, "request": "r1", "orders": [move],
                "behavior": {"member": "m1", "source_seq": 1, "source_ms": 5200}},
               {"kind": "ack", "request": "r1", "ack": ack},
               # A single controller decides on the poll it is given, even a graph whose
               # behavior keeps an older source_ms (graph.py).
               {"kind": "decision", "seq": 9, "time_ms": 7600, "request": "r2", "orders": [move],
                "behavior": {"type": "graph", "source_seq": 1, "source_ms": 5200}},
               {"kind": "ack", "request": "r2", "ack": ack},
               {"kind": "observation", "observation": frame(8000, [unit(z=40)])}]
    (episode / "trace.jsonl").write_text("".join(json.dumps(r) + "\n" for r in records))
    data = replay.build(episode, {"config": {}, "scenario": {}})
    team, single = data["decisions"]
    assert (team["age_s"], team["basis_frame"], team["steps"][0]["text"]) == (
        2.7, 0, "walk 100 m north")
    assert team["displacements"][0]["metres"] == 40
    assert (single["age_s"], single["basis_frame"], single["steps"][0]["text"]) == (
        0.3, 1, "walk 70 m north")
    assert "source_ms" not in single and single["displacements"][0]["metres"] == 10
    assert report_html.timing(data)["ages"] == [2.7, 0.3]


@pytest.mark.parametrize("decisions,expected", [
    # A team page: members' replies only, never the dispatcher's empty polls.
    ([{"applied_ms": 900, "member": "m1"}, {"applied_ms": 1000}, {"member": "m2"}],
     [True, False, False]),
    # A single controller: every applied reply.
    ([{"applied_ms": 900}, {"applied_ms": None}], [True, False]),
    # The asynchronous commander: only its plan adoptions.
    ([{"applied_ms": 900, "plan_age_s": 2.0}, {"applied_ms": 1000}], [True, False]),
], ids=["team", "single", "commander"])
def test_the_view_follows_members_replies_on_a_team_page(decisions, expected):
    """Owner, 2026-11-13: "Count member replies only (Recommended)". Wrong version: the
    dispatcher's polls count, so the band and the outlines read younger than members' views."""
    replay.mark_view_replies(decisions)
    assert [d["view_reply"] for d in decisions] == expected


def test_a_built_team_replay_marks_the_member_batch_and_not_the_poll(tmp_path):
    episode = tmp_path / "episode-0000"
    episode.mkdir()
    source, poll = frame(5200, [unit()]), frame(7600, [unit(z=30)])
    source["seq"], poll["seq"] = 1, 9
    move = {"unit": "f1", "type": "move", "x": 0, "z": 100}
    records = [{"kind": "observation", "observation": source},
               {"kind": "observation", "observation": poll},
               {"kind": "decision", "seq": 9, "time_ms": 7600, "request": "r1", "orders": [move],
                "behavior": {"member": "m1", "source_seq": 1, "source_ms": 5200}},
               {"kind": "ack", "request": "r1", "ack": {"applied_ms": 7900, "results": [
                   {"index": 1, "unit": "f1", "ok": True}]}},
               {"kind": "decision", "seq": 9, "time_ms": 7600, "request": "r2", "orders": []},
               {"kind": "ack", "request": "r2", "ack": {"applied_ms": 7700, "results": []}}]
    (episode / "trace.jsonl").write_text("".join(json.dumps(r) + "\n" for r in records))
    member, polled = replay.build(episode, {"config": {}, "scenario": {}})["decisions"]
    assert (member["member"], member["view_reply"]) == ("m1", True)
    assert "member" not in polled and polled["view_reply"] is False
