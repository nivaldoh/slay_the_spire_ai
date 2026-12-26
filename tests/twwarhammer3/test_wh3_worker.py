"""The native multiplayer worker and coordinator command: a real Coordinator on
127.0.0.1, the worker on a thread, and a fake game thread that publishes observation.json into a
temporary bridge and answers orders.json as the battle Lua does (it deletes the request, drops
another job's or battle's, and acknowledges in the next observation's ``orders``, which later
observations repeat). Followed:
PySC2 0df53d38c153972f1e368572ba65b1442a0fd41f ``pysc2/tests/multi_player_test.py``: separate
clients with explicit identities against one host, closed after each test."""

import contextlib
import hashlib
import json
import os
import queue
import stat
import sys
import threading
import time

import pytest
from wh3_fixtures import bridge_observation, fake_install

from twwarhammer3.__main__ import main
from twwarhammer3.battle import setup
from twwarhammer3.engine import runtime
from twwarhammer3.multiplayer import worker
from twwarhammer3.multiplayer.link import Coordinator, LinkRefused, WorkerLink, token_sha256

TOKEN = "token-for-a-5e1f0c"
MOVE = {"unit": "f1", "type": "move", "x": 10.0, "z": 20.0}
EVALUATION = {"enemy": {"men": 90, "men0": 90}}


# The worker's heartbeat, which is also the time limit of its first request: 0.05 s was too short
# on a busy CI machine (2026-12-26).
HEARTBEAT_S = 0.4


def wait_for(condition, timeout=5.0):
    limit = time.monotonic() + timeout
    while not (value := condition()):
        assert time.monotonic() < limit, "timed out"
        time.sleep(0.01)
    return value


def records(coordinator, kind):
    lines = (coordinator.directory / "match.jsonl").read_text().splitlines()
    return [row for row in map(json.loads, lines) if row["kind"] == kind]


def events(coordinator, kind, count=0):
    """The data of client A's events of ``kind``, once there are at least ``count``."""
    def read():
        path = coordinator.directory / "events-A.jsonl"
        rows = path.read_text().splitlines() if path.exists() else []
        return [row["data"] for row in (json.loads(line)["event"] for line in rows)
                if row["kind"] == kind]
    return wait_for(lambda: len(rows := read()) >= count and rows) if count else read()


def status(coordinator, seq):
    return wait_for(lambda: [row["status"] for row in records(coordinator, "status")
                             if row["seq"] == seq])[0]


class FakeGame:
    """Publishes ``job``'s observations; answers each request for its battle like the Lua, whose
    every later observation repeats the last acknowledgement (``orders = state.applied``)."""

    def __init__(self, bridge, job):
        self.bridge, self.job, self.ack = bridge, job, True
        self.battle, self.seq, self.requests, self.written = "b1", 0, [], {}
        self.applied = None
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._serve, daemon=True)
        self._thread.start()

    def publish(self, seq, battle="b1"):
        self.battle, self.seq = battle, seq
        path = self.bridge / "observation.json"
        observation = {**bridge_observation(seq, 1000 * seq, battle=battle), "job": self.job,
                       "orders": self.applied, "evaluation": EVALUATION}
        path.with_suffix(".tmp").write_text(json.dumps(observation))
        os.replace(path.with_suffix(".tmp"), path)
        self.written.setdefault((battle, seq), path.stat().st_mtime_ns)

    def close(self):
        self._stop.set()
        self._thread.join()

    def _serve(self):
        path = self.bridge / "orders.json"
        while not self._stop.wait(0.01):
            try:
                message = json.loads(path.read_text())
            except FileNotFoundError:
                continue
            path.unlink()
            if (message["job"], message["battle"]) != (self.job, self.battle):
                continue
            self.requests.append(message)
            if self.ack:
                results = ([{"index": 1, "control": message["control"], "ok": True}]
                           if "control" in message else
                           [{"index": index, "unit": order["unit"], "ok": True}
                            for index, order in enumerate(message["orders"], 1)])
                self.applied = {"request": message["request"],
                                "based_on": message.get("based_on"),
                                "applied_ms": 1000 * self.seq, "results": results}
            self.publish(self.seq + 1, self.battle)  # without an ack, the last one again


@pytest.fixture
def install(tmp_path, monkeypatch):
    """A fake game install whose executable matches the pins, and runs/ under tmp_path."""
    root = fake_install(tmp_path / "install", monkeypatch)
    monkeypatch.setitem(runtime.PINS, "Warhammer3.exe",
                        hashlib.sha256(b"not the game").hexdigest())
    monkeypatch.setattr(worker, "ROOT", tmp_path / "runs")
    return root


def serve(tmp_path, ttl_s=2, **expected):
    """Give worker operations time for loopback I/O. The link tests exercise lease deadlines."""
    manifest = {"match": "m1", "attempt": "a1",
                "expected": {**worker.expected_manifest(), **expected},
                "clients": {"A": {"token_sha256": token_sha256(TOKEN)}}}
    return Coordinator(manifest, tmp_path / "a1", ttl_s=ttl_s, poll_s=0.3)


def start(coordinator, bridge, *, mode="control", attach=True, ack_s=2.0, menu=False):
    result = []

    def run():
        result.append(worker.run(coordinator.url, TOKEN, match="m1", attempt="a1", client="A",
                                 mode=mode, attach=attach, bridge=bridge, max_s=30, ack_s=ack_s,
                                 menu=menu, heartbeat_s=HEARTBEAT_S, poll_s=1.0))

    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    return thread, result


def end(coordinator, thread):
    """Fail the attempt while the coordinator still answers, so the worker stops at its next
    heartbeat. Closing the coordinator first would leave it waiting out its lease."""
    with coordinator._cond:
        coordinator._fail("the test is over")
    thread.join(5)


def borrowed_bridge(tmp_path, mode="control"):
    """A running game's bridge; mode None is a single-player session (no multiplayer)."""
    bridge = tmp_path / "bridge"
    bridge.mkdir()
    session = {"schema": 1, "job": "live", "enabled": True,
               **({"multiplayer": mode} if mode else {})}
    (bridge / "session.json").write_text(json.dumps(session))
    (bridge / "mod.log").write_text("[0] earlier job\n")
    return bridge


def refuse_to_launch(monkeypatch):
    def launch(*args, **kwargs):
        raise AssertionError("the worker locked, prepared or launched")

    for name in ("RuntimeLock", "prepare_runtime", "OwnedGame"):
        monkeypatch.setattr(runtime, name, launch)


def interrupted():
    raise KeyboardInterrupt
    yield


def test_the_coordinator_command_prints_token_paths_only_and_submits_stdin_commands(
        tmp_path, install, monkeypatch, capsys):
    lines = queue.Queue()
    monkeypatch.setattr(sys, "stdin", iter(lines.get, None))
    command = ["wh3", "coordinator", "--match", "m1", "--attempt", "a1", "--clients", "A,B"]
    monkeypatch.setattr(sys, "argv", command)
    returned = []
    thread = threading.Thread(target=lambda: returned.append(main()), daemon=True)
    thread.start()
    output = []

    def printed(text):
        captured = capsys.readouterr()
        output.append(captured.out + captured.err)
        return text in "".join(output)

    wait_for(lambda: printed("serving http://127.0.0.1:"))
    started = "".join(output)
    root = tmp_path / "runs"
    paths = {client: root / "tokens" / f"m1-a1-{client}.token" for client in "AB"}
    assert all(f"token for {client}: {path}\n" in started for client, path in paths.items())
    assert {stat.S_IMODE(path.stat().st_mode) for path in paths.values()} == {0o600}
    tokens = [path.read_text().strip() for path in paths.values()]
    url = started.split("serving ")[1].strip()
    manifest = json.loads((root / "m1/a1/match.jsonl").read_text().splitlines()[0])["manifest"]
    assert manifest["expected"] == worker.expected_manifest()
    WorkerLink(url, tokens[0], match="m1", attempt="a1", client="A",
               manifest=worker.host_manifest(), stop=lambda: None).hello()
    for line in ('{"client": "A", "body": {"based_on": 1, "orders": []}}', "not json",
                 '{"client": "B", "body": {}}'):
        lines.put(line + "\n")
    lines.put(None)
    thread.join(5)
    printed("")
    text = "".join(output)
    assert returned == [0]
    assert not [path for path in paths.values() if path.exists()]  # revoked at close
    assert "queued command 1 for A" in text and "refused: client B holds no lease" in text
    assert text.count("refused: ") == 2 and text.endswith("closed\n")
    evidence = "".join(path.read_text() for path in (root / "m1/a1").iterdir())
    assert token_sha256(tokens[0]) in evidence
    assert not [token for token in tokens if token in evidence + text]
    assert not runtime.RUNTIME_DIR.exists()  # the expected pack was built in memory only
    monkeypatch.setattr(sys, "stdin", iter([]))
    with pytest.raises(SystemExit):  # an earlier record of this attempt
        main()
    monkeypatch.setattr(sys, "stdin", interrupted())
    monkeypatch.setattr(sys, "argv", [*command[:5], "a2", *command[6:]])
    assert main() == 0  # Ctrl-C closes the attempt
    assert json.loads((root / "m1/a2/match.jsonl").read_text().splitlines()[-1])["kind"] == "closed"
    assert not list((root / "tokens").iterdir())


@pytest.mark.parametrize("match,attempt", [("..", "a1"), ("m1", "../../a1")])
def test_a_match_or_attempt_name_that_leaves_the_runs_folder_is_refused(
        tmp_path, install, monkeypatch, match, attempt):
    # Both name folders under ROOT (runs/ here); ".." would put the record beside it.
    monkeypatch.setattr(sys, "stdin", iter([]))
    with pytest.raises(ValueError, match="match and attempt names are letters"):
        worker.serve(match, attempt, ["A"])
    assert not (tmp_path / "a1").exists() and not (tmp_path / "runs").exists()


def test_a_worker_never_prints_or_records_its_token(tmp_path, install, monkeypatch, capfd):
    bridge = borrowed_bridge(tmp_path)
    game = FakeGame(bridge, "live")
    game.publish(1)
    token_file = tmp_path / "token"
    token_file.write_text(TOKEN + "\n")
    with serve(tmp_path, ttl_s=15) as coordinator:
        monkeypatch.setattr(sys, "argv", [
            "wh3", "worker", "--coordinator", coordinator.url, "--token-file", str(token_file),
            "--match", "m1", "--attempt", "a1", "--client", "A", "--mode", "control",
            "--attach", "--bridge", str(bridge), "--max-minutes", "0.01"])
        assert main() == 0
        assert events(coordinator, "observation", 1)  # it ran and sent evidence
    game.close()
    out, err = capfd.readouterr()
    assert "worker: run bound reached" in err and TOKEN not in out + err
    files = [path for path in tmp_path.rglob("*") if path.is_file() and path != token_file]
    assert not [path for path in files if TOKEN.encode() in path.read_bytes()]


@pytest.mark.parametrize("attach", [False, True])
def test_a_refused_worker_reported_its_host_and_touched_neither_game_nor_bridge(
        tmp_path, install, monkeypatch, attach):
    # With --attach, a bridge that does not exist: reading its session.json would raise.
    refuse_to_launch(monkeypatch)
    expected = worker.expected_manifest()  # from the pins, as the coordinator command has it
    runtime.STEAM_MANIFEST.write_text('"buildid"\t\t"26000001"\n')  # Steam updated the game
    (runtime.GAME_DIR / "Warhammer3.exe").write_bytes(b"an updated game")
    with serve(tmp_path) as coordinator:
        with pytest.raises(LinkRefused, match="manifest differs: steam_build_id, exe_sha256"):
            worker.run(coordinator.url, TOKEN, match="m1", attempt="a1", client="A",
                       mode="control", attach=attach, bridge=runtime.BRIDGE_DIR, max_s=30)
        reported = records(coordinator, "hello_refused")[0]["reported"]
    assert set(reported) == {*expected, "platform", "python", "native"}
    assert {field: reported[field] for field in expected} == {
        **expected, "steam_build_id": "26000001",
        "exe_sha256": hashlib.sha256(b"an updated game").hexdigest()}
    assert not (install / "mnt").exists()  # no runtime folder, lock or bridge


@pytest.mark.parametrize("attach", [False, True])
def test_a_worker_whose_hello_grants_no_actuation_touches_neither_game_nor_bridge(
        tmp_path, install, monkeypatch, attach):
    refuse_to_launch(monkeypatch)
    with serve(tmp_path) as coordinator:
        WorkerLink(coordinator.url, TOKEN, match="m1", attempt="a1", client="A",  # an earlier
                   manifest=worker.host_manifest(), stop=lambda: None).hello()  # worker of A
        assert worker.run(coordinator.url, TOKEN, match="m1", attempt="a1", client="A",
                          mode="control", attach=attach, bridge=runtime.BRIDGE_DIR,
                          max_s=30) == 1
        assert [row["actuation"] for row in records(coordinator, "hello")] == [True, False]
    assert not (install / "mnt").exists()


def test_run_refuses_a_mode_other_than_observe_or_control_before_hello(
        tmp_path, install, monkeypatch):
    # The command line's choices stop it there; past hello, an owned run would launch the game.
    refuse_to_launch(monkeypatch)
    with serve(tmp_path) as coordinator:
        with pytest.raises(ValueError, match="mode is one of"):
            worker.run(coordinator.url, TOKEN, match="m1", attempt="a1", client="A",
                       mode="spectate", attach=False, bridge=runtime.BRIDGE_DIR, max_s=30)
        assert records(coordinator, "hello") == []


@pytest.mark.parametrize("live", [None, "observe"])
def test_an_attached_worker_writes_no_orders_into_a_session_of_another_mode(
        tmp_path, install, monkeypatch, live):
    # None is a single-player play session: its Lua would apply the orders.
    refuse_to_launch(monkeypatch)
    bridge = borrowed_bridge(tmp_path, live)
    game = FakeGame(bridge, "live")
    game.publish(1)
    errors = []

    def attach():
        try:
            worker.run(coordinator.url, TOKEN, match="m1", attempt="a1", client="A",
                       mode="control", attach=True, bridge=bridge, max_s=2,
                       heartbeat_s=HEARTBEAT_S, poll_s=1.0)
        except RuntimeError as error:
            errors.append(str(error))

    with serve(tmp_path) as coordinator:
        thread = threading.Thread(target=attach, daemon=True)
        thread.start()
        wait_for(lambda: not thread.is_alive() or events(coordinator, "observation"))
        with contextlib.suppress(LinkRefused):
            coordinator.submit("A", {"based_on": 1, "orders": [MOVE]})
        thread.join(5)
    game.close()
    assert errors == [f"the running session's multiplayer is {live!r}, not 'control'"]
    assert game.requests == []


@pytest.mark.parametrize("ending", ["lease", "game exit"])
@pytest.mark.parametrize("menu", [False, True])
def test_an_owned_worker_runs_its_game_with_its_session_and_closes_both_when_lease_or_game_ends(
        tmp_path, install, monkeypatch, ending, menu):
    bridge = runtime.BRIDGE_DIR
    bridge.mkdir(parents=True)
    (bridge / "mod.log").write_text("[0] earlier job\n")
    calls, returncode = [], []

    def prepare():
        calls.append(("prepare", (runtime.RUNTIME_DIR / "owner.lock").exists()))
        return {"pack": "prepared"}

    class Game:
        def __init__(self, log_path, *, timeout):
            calls.append(("game", log_path, timeout))
            self.info, self.process = {"pid": 7}, self

        def __enter__(self):
            return self

        def __exit__(self, *_):
            calls.append(("closed", (bridge / "session.json").exists()))

        def poll(self):
            return returncode[0] if returncode else None

    monkeypatch.setattr(runtime, "prepare_runtime", prepare)
    monkeypatch.setattr(runtime, "OwnedGame", Game)
    with serve(tmp_path) as coordinator:
        thread, result = start(coordinator, bridge, mode="observe", attach=False, menu=menu)
        session = wait_for(lambda: (bridge / "session.json").exists()
                           and json.loads((bridge / "session.json").read_text()))
        assert session == {"schema": 1, "job": "m1.a1.A", "enabled": True,
                           "multiplayer": "observe", "observe_ms": 1000, "tick_ms": 250,
                           "record_replay": False, **({"menu": True} if menu else {})}
        assert not (bridge / "mod.log").exists()  # reset
        game = FakeGame(bridge, "m1.a1.A")
        game.publish(1)
        events(coordinator, "observation", 1)
        assert events(coordinator, "session") == [{"owned": True, "session": {
            key: value for key, value in session.items() if key not in ("schema", "job")}}]
        assert events(coordinator, "game") == [{"pid": 7}]
        if ending == "game exit":
            returncode.append(3)
            thread.join(5)
            assert events(coordinator, "game_exited", 1) == [{"returncode": 3}]
        else:
            assert thread.is_alive() and (bridge / "session.json").is_file()
    thread.join(5)
    game.close()
    assert records(coordinator, "closed")[0]["failed"] is None
    assert result == [1]
    assert calls == [("prepare", True),
                     ("game", tmp_path / "runs/m1/a1/worker-A/game.log", 30),
                     ("closed", True)]
    assert not (bridge / "session.json").exists()


def test_an_attached_worker_sends_each_new_observation_and_leaves_the_borrowed_game(
        tmp_path, install, monkeypatch):
    refuse_to_launch(monkeypatch)
    bridge = borrowed_bridge(tmp_path, "observe")
    before = {path.name: path.read_text() for path in bridge.iterdir()}
    game = FakeGame(bridge, "live")
    with serve(tmp_path) as coordinator:
        thread, result = start(coordinator, bridge, mode="observe")
        for seq, battle, total in ((0, "b1", 1), (1, "b1", 2), (1, "b1", 2), (1, "b2", 3)):
            game.publish(seq, battle)
            events(coordinator, "observation", total)
            time.sleep(0.15)  # longer than the worker's mailbox poll
        sent = events(coordinator, "observation")
        end(coordinator, thread)
    game.close()
    assert result == [1]
    keys = [(row["observation"]["battle"], row["observation"]["seq"]) for row in sent]
    assert keys == [("b1", 0), ("b1", 1), ("b2", 1)]
    assert [row["written_ns"] for row in sent] == [game.written[key] for key in keys]
    assert sent[0]["observation"]["evaluation"] == EVALUATION  # evidence for the coordinator
    assert {path.name: path.read_text() for path in bridge.iterdir()
            if path.name != "observation.json"} == before


def test_a_move_before_the_first_observation_is_rejected_without_touching_the_bridge(tmp_path):
    reports = []

    class Link:
        def event(self, kind, data):
            reports.append((kind, data))

    bridge = borrowed_bridge(tmp_path)
    before = {path.name: path.read_bytes() for path in bridge.iterdir()}
    mailbox = worker.Mailbox(bridge, job="live")
    game = worker.Worker(Link(), mailbox, "control")
    game.watch()
    assert game.latest is None
    assert game.on_command({"seq": 1, "body": {"based_on": 1, "orders": [MOVE]}}) == "rejected"
    assert [(kind, data["seq"], data["status"]) for kind, data in reports] == [
        ("command", 1, "rejected")]
    assert reports[0][1]["reason"]
    assert mailbox.requests == 0
    assert {path.name: path.read_bytes() for path in bridge.iterdir()} == before


@pytest.mark.parametrize("mode", ["control", "observe"])
def test_only_valid_moves_are_written_and_reported_submitted_on_the_games_acknowledgement(
        tmp_path, install, monkeypatch, mode):
    refuse_to_launch(monkeypatch)
    bridge = borrowed_bridge(tmp_path, mode)
    game = FakeGame(bridge, "live")
    game.publish(1)
    commands = [{"based_on": 1, "orders": [MOVE]},
                {"based_on": 1, "orders": [{"unit": "f1", "type": "attack", "target": "e1"}]},
                {"based_on": 1, "orders": [MOVE, {**MOVE, "queue": True}]},
                {"based_on": 1, "orders": [{**MOVE, "unit": "f9"}]},
                {"based_on": 1, "orders": [MOVE], "say": "hello"}]
    with serve(tmp_path) as coordinator:
        thread, result = start(coordinator, bridge, mode=mode)
        events(coordinator, "observation", 1)
        statuses = []
        for seq, body in enumerate(commands, 1):
            coordinator.submit("A", body)
            statuses.append(status(coordinator, seq))
        reports = events(coordinator, "command", 6 if mode == "control" else 5)
        end(coordinator, thread)
    game.close()
    assert result == [1]
    if mode == "observe":
        assert statuses == ["rejected"] * 5 and game.requests == []
        assert {row["reason"] for row in reports} == {"observe mode takes no commands"}
        return
    assert statuses == ["submitted"] + ["rejected"] * 4
    assert [(row["status"], row.get("reason")) for row in reports[2:]] == [
        ("rejected", "multiplayer control takes unqueued move orders only"),
        ("rejected", "multiplayer control takes unqueued move orders only"),
        ("rejected", "unknown friendly unit 'f9'"),
        ("rejected", 'a command is {"based_on", "orders"}')]
    [request] = game.requests
    assert (request["job"], request["battle"], request["based_on"], request["orders"]) == (
        "live", "b1", 1, [MOVE])
    assert [row["status"] for row in reports[:2]] == ["written", "submitted"]
    assert reports[0]["request"] == reports[1]["ack"]["request"] == request["request"]


@pytest.mark.filterwarnings("ignore::pytest.PytestUnhandledThreadExceptionWarning")
def test_a_request_the_game_takes_but_never_acknowledges_is_unknown_and_stops_the_worker(
        tmp_path, install, monkeypatch):
    refuse_to_launch(monkeypatch)
    bridge = borrowed_bridge(tmp_path)
    game = FakeGame(bridge, "live")
    game.publish(1)
    with serve(tmp_path) as coordinator:
        thread, result = start(coordinator, bridge, ack_s=1.0)
        events(coordinator, "observation", 1)
        coordinator.submit("A", {"based_on": 1, "orders": [MOVE]})
        assert status(coordinator, 1) == "submitted"
        game.ack = False  # it takes the next request; its next observation repeats the first ack
        coordinator.submit("A", {"based_on": 2, "orders": [MOVE]})
        assert status(coordinator, 2) == "unknown"
        thread.join(5)
        assert result == [1] and len(game.requests) == 2
        sent = events(coordinator, "observation", 3)
        assert [row["observation"]["orders"]["request"] for row in sent[1:]] == [
            game.requests[0]["request"]] * 2
        assert [row["status"] for row in events(coordinator, "command", 3)] == [
            "written", "submitted", "written"]
    game.close()


def test_a_name_with_a_path_after_valid_letters_is_refused():
    # Refusal-sweep review 2026-10-31: a prefix match (re.match) passed every test, since both
    # parameters above start with "."; this name would put the attempt outside ROOT/m1.
    with pytest.raises(ValueError, match="match and attempt names are letters"):
        worker.check_names("m1", "a1/../../outside")


def test_the_acknowledgement_deadline_runs_from_the_write_not_from_each_new_observation():
    # A game that keeps publishing observations without acknowledging the request must make
    # it unknown after ack_s; a planted wait that restarted on every observation never did.
    class Link:
        def event(self, kind, data):
            pass

    class Bridge:
        written_ns, seq = 0, 0

        def read_observation(self):
            self.seq += 1
            return bridge_observation(self.seq, 200 * self.seq)

        def write_orders(self, battle, based_on, orders, timeout):
            return "never-acknowledged"

    game = worker.Worker(Link(), Bridge(), "control", ack_s=0.5)
    game.watch()
    stop, outcome = threading.Event(), []

    def publish():
        while not stop.wait(0.1):
            game.watch()

    def command():
        try:
            game.on_command({"seq": 1, "body": {"based_on": 1, "orders": [MOVE]}})
        except TimeoutError as error:
            outcome.append(error)

    threads = [threading.Thread(target=publish, daemon=True),
               threading.Thread(target=command, daemon=True)]
    try:
        for thread in threads:
            thread.start()
        threads[1].join(3)
        assert not threads[1].is_alive() and "not acknowledged in 0.5 s" in str(outcome[0])
    finally:
        # PySC2 multi_player_test.py also closes owned resources when its check fails.
        stop.set()
        for thread in threads:
            if thread.ident is not None:  # A failed start must not mask the original error.
                thread.join(3)


@pytest.mark.parametrize("mode", ["observe", "control"])
def test_ready_is_written_as_a_control_and_submitted_on_the_games_acknowledgement(
        tmp_path, install, monkeypatch, mode):
    # mp-next-steps.md decision 1: a control client presses its own Start Battle; the battle Lua
    # decides when that is allowed and acknowledges it like a move.
    refuse_to_launch(monkeypatch)
    bridge = borrowed_bridge(tmp_path, mode)
    game = FakeGame(bridge, "live")
    game.publish(1)
    with serve(tmp_path) as coordinator:
        thread, result = start(coordinator, bridge, mode=mode)
        events(coordinator, "observation", 1)
        statuses = []
        for seq, body in enumerate([worker.READY, {"control": "start"}], 1):
            coordinator.submit("A", body)  # one command in flight at a time
            statuses.append(status(coordinator, seq))
        end(coordinator, thread)
    game.close()
    if mode == "observe":
        assert statuses == ["rejected", "rejected"] and game.requests == []
        return
    assert statuses == ["submitted", "rejected"]
    [request] = game.requests
    assert (request["job"], request["battle"], request["control"]) == ("live", "b1", "ready")
    assert "orders" not in request


def test_an_attached_worker_refuses_menu_before_hello(tmp_path, install, monkeypatch):
    refuse_to_launch(monkeypatch)
    with serve(tmp_path) as coordinator:
        with pytest.raises(ValueError, match="--menu applies to an owned session"):
            worker.run(coordinator.url, TOKEN, match="m1", attempt="a1", client="A",
                       mode="control", attach=True, bridge=borrowed_bridge(tmp_path),
                       max_s=30, menu=True)
        assert records(coordinator, "hello") == []


class RecordingLink:
    def __init__(self):
        self.events = []

    def event(self, kind, data):
        self.events.append(data)


class FakeAdapter:
    def __init__(self, outcome):
        self.outcome, self.requests = outcome, []

    def poll(self):
        pass

    def rows_from(self, index):
        return []

    def request(self, operation):
        self.requests.append(operation)
        return f"r{len(self.requests)}"

    def result(self, request, statuses, seconds):
        assert seconds >= worker.REQUEST_S, "the agent can hold a request this long"
        return {"status": self.outcome, "request": request} if self.outcome else None


@pytest.mark.parametrize("outcome,expected", [("submitted", "submitted"),
                                              ("refused", "rejected"), ("expired", "rejected")])
def test_a_direct_operation_reports_the_adapters_outcome(tmp_path, outcome, expected):
    link = RecordingLink()
    client = worker.Worker(link, None, "control")
    client.adapter = FakeAdapter(outcome)
    assert client.on_command({"seq": 1, "body": worker.READY_DEPLOYMENT}) == expected
    assert client.adapter.requests == ["ready_deployment"]
    assert [event["status"] for event in link.events] == ["written", expected]


@pytest.mark.parametrize("outcome", ["unknown", None])
def test_a_direct_operation_with_no_clear_outcome_stays_unknown(outcome):
    client = worker.Worker(RecordingLink(), None, "control")
    client.adapter = FakeAdapter(outcome)
    with pytest.raises(TimeoutError, match="unknown effect"):
        client.on_command({"seq": 1, "body": worker.READY_DEPLOYMENT})


def test_a_worker_without_an_adapter_rejects_the_operation_and_observe_rejects_all():
    link = RecordingLink()
    assert worker.Worker(link, None, "control").on_command(
        {"seq": 1, "body": worker.READY_DEPLOYMENT}) == "rejected"
    observe = worker.Worker(link, None, "observe")
    observe.adapter = FakeAdapter("submitted")
    assert observe.on_command({"seq": 2, "body": worker.READY_DEPLOYMENT}) == "rejected"
    assert observe.adapter.requests == []


def test_leave_is_a_control_written_and_acknowledged_like_ready(tmp_path, install, monkeypatch):
    refuse_to_launch(monkeypatch)
    bridge = borrowed_bridge(tmp_path)
    game = FakeGame(bridge, "live")
    game.publish(1)
    with serve(tmp_path) as coordinator:
        thread, _ = start(coordinator, bridge)
        events(coordinator, "observation", 1)
        coordinator.submit("A", worker.LEAVE)
        assert status(coordinator, 1) == "submitted"
        end(coordinator, thread)
    game.close()
    assert [request["control"] for request in game.requests] == ["leave"]


@pytest.mark.parametrize("attach,mode", [(True, "control"), (False, "observe")])
def test_the_native_adapter_needs_an_owned_control_session(attach, mode):
    with pytest.raises(ValueError, match="owned control"):
        worker.run("http://x", TOKEN, match="m", attempt="a", client="A", mode=mode, attach=attach,
                   bridge=None, max_s=1, native=True)


SCENARIO = {"player": {"subculture": "s", "faction": "f", "units": []},
            "enemy": {"subculture": "s", "faction": "f", "units": None}, "map": "m1"}


class FakeMenuMailbox:
    poll = 0.01

    def __init__(self, tail):
        self.tail, self.written = tail, []

    def log_offset(self, name):
        return 0

    def write_menu(self, steps):
        self.written.append(steps)
        return "req"

    def log_since(self, offset, name):
        return self.tail


@pytest.mark.parametrize("tail,expected", [("step 1: ok\nmenu req: done\n", "submitted"),
                                           ("step 1: failed\nmenu req: failed\n", "rejected")])
def test_a_frontend_operation_ends_on_the_menu_logs_line_for_this_request(tail, expected):
    link, mailbox = RecordingLink(), FakeMenuMailbox(tail)
    client = worker.Worker(link, mailbox, "control", menu=True)
    assert client.on_command({"seq": 1, "body": {"operation": "set_lobby_ready",
                                                 "ready": True}}) == expected
    assert mailbox.written == [setup.lobby_ready_steps(True)]
    assert link.events[-1]["log"] == tail.splitlines()


def test_a_frontend_operation_with_no_log_line_stays_unknown_and_another_requests_line_is_not_it():
    mailbox = FakeMenuMailbox("menu other: done\n")
    client = worker.Worker(RecordingLink(), mailbox, "control", menu=True, frontend_s=0.05)
    with pytest.raises(TimeoutError, match="unknown effect"):
        client.on_command({"seq": 1, "body": {"operation": "set_lobby_ready", "ready": False}})


@pytest.mark.parametrize("body", [
    {"operation": "set_lobby_ready"}, {"operation": "set_lobby_ready", "ready": "yes"},
    {"operation": "create_lobby", "scenario": SCENARIO},
    {"operation": "configure", "scenario": "m1", "open_slot": False},
    {"operation": "write_memory"}, {"operation": "menu", "steps": []},
])
def test_only_the_fixed_frontend_operations_pass_and_nothing_reaches_the_game_otherwise(body):
    mailbox = FakeMenuMailbox("")
    assert worker.Worker(RecordingLink(), mailbox, "control", menu=True).on_command(
        {"seq": 1, "body": body}) == "rejected"
    assert mailbox.written == []


@pytest.mark.parametrize("side,value", [("player", None), ("enemy", None), ("enemy", "x")])
def test_a_scenario_side_that_is_not_an_object_is_rejected_and_nothing_reaches_the_game(side,
                                                                                        value):
    mailbox = FakeMenuMailbox("")
    body = {"operation": "configure", "scenario": {**SCENARIO, side: value}, "open_slot": False}
    assert worker.Worker(RecordingLink(), mailbox, "control", menu=True).on_command(
        {"seq": 1, "body": body}) == "rejected"
    assert mailbox.written == []


def test_frontend_operations_need_a_menu_session_and_status_only_reports():
    link, mailbox = RecordingLink(), FakeMenuMailbox("")
    body = {"operation": "create_lobby", "scenario": SCENARIO, "open_slot": False}
    plain = worker.Worker(link, mailbox, "control")
    assert plain.on_command({"seq": 1, "body": body}) == "rejected"
    assert mailbox.written == []
    assert worker.Worker(link, mailbox, "control", menu=True).on_command(
        {"seq": 2, "body": worker.STATUS}) == "submitted"
    assert link.events[-1] == {"seq": 2, "latest": None, "menu": True, "adapter": False}
    assert mailbox.written == []


def test_readiness_that_starts_the_battle_counts_without_the_frontends_last_line():
    link, mailbox = RecordingLink(), FakeMenuMailbox("step 3: command\n")
    client = worker.Worker(link, mailbox, "control", menu=True, frontend_s=5)
    client.latest = {"battle": "old"}
    thread = threading.Timer(0.05, lambda: setattr(client, "latest", {"battle": "new"}))
    thread.start()
    assert client.on_command({"seq": 1, "body": {"operation": "set_lobby_ready",
                                                 "ready": True}}) == "submitted"
    thread.join()
    assert link.events[-1]["battle_started"] == "new"


def test_a_new_battle_does_not_prove_an_unready():
    client = worker.Worker(RecordingLink(), FakeMenuMailbox(""), "control", menu=True,
                           frontend_s=0.1)
    client.latest = {"battle": "old"}
    threading.Timer(0.02, lambda: setattr(client, "latest", {"battle": "new"})).start()
    with pytest.raises(TimeoutError, match="unknown effect"):
        client.on_command({"seq": 1, "body": {"operation": "set_lobby_ready", "ready": False}})


def test_a_new_battle_does_not_finish_any_other_frontend_operation():
    client = worker.Worker(RecordingLink(), FakeMenuMailbox(""), "control", menu=True,
                           frontend_s=0.1)
    client.latest = {"battle": "old"}
    threading.Timer(0.02, lambda: setattr(client, "latest", {"battle": "new"})).start()
    with pytest.raises(TimeoutError, match="unknown effect"):
        client.on_command({"seq": 1, "body": {"operation": "configure", "scenario": SCENARIO,
                                              "open_slot": False}})


class FakeRows:
    """Rows as the Helper keeps them: each new poll may arrive through another thread's call."""

    def __init__(self):
        self.rows = []

    def poll(self):
        pass

    def rows_from(self, index):
        return self.rows[index:]


def test_the_worker_forwards_each_operation_row_once_whoever_polled_it(tmp_path):
    link = RecordingLink()

    class Mailbox:
        def read_observation(self):
            return None

    client = worker.Worker(link, Mailbox(), "control")
    client.adapter = FakeRows()
    client.adapter.rows = [{"event": "adapter_ready"}, {"event": "operation_result", "seq": 1}]
    client.watch()
    client.watch()
    client.adapter.rows.append({"event": "end_deployment_execute", "seq": 2})
    client.watch()
    assert [row["seq"] for row in link.events] == [1, 2]


def test_each_frontend_load_is_reported_once():
    link = RecordingLink()

    class Mailbox:
        text = b"frontend loaded for job j\nstep 1: x\n"

        def read_observation(self):
            return None

        def log_offset(self, name):
            return len(self.text)

        def log_since(self, offset, name):
            return self.text[offset:].decode()

    mailbox = Mailbox()
    client = worker.Worker(link, mailbox, "control", menu=True)
    client.watch()
    client.watch()
    assert link.events == [{"line": "frontend loaded for job j"}]
    mailbox.text += b"frontend loaded for job j\n"
    client.watch()
    assert len(link.events) == 2


def test_a_failed_read_after_toggle_ready_is_unknown_never_rejected():
    tail = ("step 2: command CustomBattleLobbyContext.ToggleReady\n"
            "step 3: failed: flag is false\nmenu req: failed\n")
    client = worker.Worker(RecordingLink(), FakeMenuMailbox(tail), "control", menu=True)
    with pytest.raises(TimeoutError, match="unknown effect"):
        client.on_command({"seq": 1, "body": {"operation": "set_lobby_ready", "ready": True}})


def test_a_new_battle_outranks_a_failed_readiness_read():
    tail = ("step 2: command CustomBattleLobbyContext.ToggleReady\n"
            "step 3: failed: no context\nmenu req: failed\n")
    link = RecordingLink()
    client = worker.Worker(link, FakeMenuMailbox(tail), "control", menu=True)
    client.latest = {"battle": "new"}
    client.mailbox.log_offset = lambda name: setattr(client, "latest", {"battle": "newer"}) or 0
    assert client.on_command({"seq": 1, "body": {"operation": "set_lobby_ready",
                                                 "ready": True}}) == "submitted"


def test_commands_wait_for_the_mailbox_reset_of_an_owned_session(tmp_path, install, monkeypatch):
    order = []
    real_start, real_reset = worker.WorkerLink.start, worker.Mailbox.reset
    monkeypatch.setattr(worker.WorkerLink, "start",
                        lambda self, fn: (order.append("commands"), real_start(self, fn))[1])
    monkeypatch.setattr(worker.Mailbox, "reset",
                        lambda self: (order.append("reset"), real_reset(self))[1])

    class Game:
        info = {"pid": 1}
        process = type("Process", (), {"poll": staticmethod(lambda: 0)})

        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

    monkeypatch.setattr(worker.runtime, "OwnedGame", Game)
    monkeypatch.setattr(worker.runtime, "prepare_runtime", lambda: {})
    monkeypatch.setattr(worker.runtime, "BRIDGE_DIR", tmp_path / "bridge")
    (tmp_path / "bridge").mkdir()
    monkeypatch.setattr(worker.runtime, "RuntimeLock", contextlib.nullcontext)
    with serve(tmp_path) as coordinator:
        thread, result = start(coordinator, tmp_path / "bridge", attach=False)
        thread.join(10)
    assert order[:2] == ["reset", "commands"]


@pytest.mark.parametrize("files", [{}, {"pyproject.toml": "same in different wheels"}])
def test_a_worker_without_the_deployed_source_tree_cannot_claim_a_matching_build(
        monkeypatch, files):
    monkeypatch.setattr(worker, "source_fingerprints", lambda paths: files)
    with pytest.raises(ValueError, match="deployed WH3 source tree"):
        worker.expected_manifest()


def test_a_worker_fingerprints_the_source_tree_it_executes(tmp_path, monkeypatch):
    monkeypatch.setattr(worker, "__file__", str(tmp_path / "site-packages/twwarhammer3/worker.py"))
    with pytest.raises(ValueError, match="deployed WH3 source tree"):
        worker.source_sha256()
