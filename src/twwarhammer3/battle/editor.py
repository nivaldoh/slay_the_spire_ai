"""The battle editor: a page on this computer for building scenarios on the game's real maps.

``scenario edit`` serves it. The page draws the map's hills, both armies at their true width and
facing, and the lobby's own unit cards; ``authoring`` checks and saves what it makes. It never
starts the game. Pictures come out of the installed game as they are asked for and stay on this
computer. The server listens on the loopback address only and refuses requests that did not come
from its own page, since saving writes into the repository.
"""

import json
import re
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

from gameai import windows
from twwarhammer3.battle import authoring, setup
from twwarhammer3.battle import catalogue as lobby
from twwarhammer3.engine.gamedata import GameFiles
from twwarhammer3.results.register import JOBS_ROOT, RESULTS_PATH

ASSETS = Path(__file__).with_name("editor_assets")
PAGES = {"/": ("editor.html", "text/html"), "/editor.css": ("editor.css", "text/css"),
         "/editor.js": ("editor.js", "text/javascript"),
         "/units.js": ("units.js", "text/javascript")}
PORT = 8733
LARGEST_BODY = 2_000_000


class Editor:
    """Everything the page asks for."""

    def __init__(self, jobs: Path = JOBS_ROOT, results: Path = RESULTS_PATH):
        self.files = GameFiles()
        self.catalogue = lobby.load(self.files)
        self.maps = authoring.Maps(self.files, self.catalogue, jobs)
        self.results = results

    def start(self) -> dict:
        """The page's first request: what the lobby offers and the scenarios that exist."""
        maps = {key: {"name": entry["name"], "type": entry["type"]}
                for key, entry in self.catalogue["maps"].items()
                if entry["type"] in setup.ENGINE_TYPES}
        return {**{key: self.catalogue[key] for key in
                   ("build", "races", "rosters", "units", "groups", "mounts")},
                "maps": maps, "engine_types": setup.ENGINE_TYPES, "timers": list(setup.TIMERS),
                "scales": list(setup.UNIT_SCALES), "difficulties": authoring.DIFFICULTIES,
                "expect": authoring.EXPECT, "limit": authoring.LOBBY_LIMIT,
                "siege": {race: authoring.siege_race(race) for race in self.catalogue["races"]},
                "siege_caps": setup.SIEGE_EQUIPMENT_CAPS,
                "scenarios": self.scenarios()}

    def scenarios(self) -> list[dict]:
        """Declared two-sided battles, the ones the editor can open. One it may save again under
        its own name is ``editable``; any other opens as a copy."""
        path = setup.SCENARIOS_PATH / authoring.FILE
        own = json.loads(path.read_text()) if path.is_file() else {}
        rows = []
        for name, entry in setup.scenarios().items():
            if entry.get("expect") and isinstance(entry.get("enemy"), dict):
                editable = (name in own and authoring.open_to_change(own[name])
                            and not authoring.played(name, self.results))
                rows.append({"name": name, "family": entry.get("family"),
                             "status": entry.get("status"), "map": entry.get("map"),
                             "brief": entry.get("tests") or entry.get("brief"),
                             "editable": editable,
                             "scenario": entry if editable else authoring.copied(entry)})
        return rows

    def check(self, body: dict) -> dict:
        scenario = body["scenario"]
        ground = self.maps.ground(scenario["map"]) if scenario.get("map") else None
        return {"problems": authoring.problems(scenario, self.catalogue, ground)}

    def save(self, body: dict) -> dict:
        errors = [row for row in self.check(body)["problems"] if row["level"] == "error"]
        if errors:
            raise ValueError(f"Fix {len(errors)} problem(s) first: {errors[0]['text']}")
        path = authoring.save(body["name"], body["scenario"], self.results,
                              replace=body.get("replace") is True)
        return {"file": path.relative_to(setup.REPO_ROOT).as_posix(), "name": body["name"],
                "scenarios": self.scenarios()}

    def card(self, unit: str) -> bytes:
        return self.files.read("ui", self.catalogue["units"][unit]["card"] or "")

    def map_photo(self, key: str) -> bytes:
        return self.files.read("ui", self.catalogue["maps"][key]["picture"].strip("/\\"))


def handler(editor: Editor, port: int):
    hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}

    class Handler(BaseHTTPRequestHandler):
        def reply(self, status: int, body: bytes, kind: str, keep: bool = False) -> None:
            self.send_response(status)
            self.send_header("Content-Type", kind + ("" if kind.startswith("image")
                                                     else "; charset=utf-8"))
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "max-age=86400" if keep else "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def json(self, value, status: int = 200) -> None:
            self.reply(status, json.dumps(value, ensure_ascii=False).encode(), "application/json")

        def trusted(self) -> bool:
            """This page only: a web page elsewhere cannot send this host with a JSON body."""
            origin = self.headers.get("Origin")
            return self.headers.get("Host") in hosts and (
                origin is None or urlsplit(origin).netloc in hosts)

        def do_GET(self) -> None:
            if not self.trusted():
                return self.json({"error": "wrong host"}, 403)
            url = urlsplit(self.path)
            key = unquote(url.path.rsplit("/", 1)[-1])
            try:
                if url.path in PAGES:
                    name, kind = PAGES[url.path]
                    return self.reply(200, (ASSETS / name).read_bytes(), kind)
                if url.path == "/api/start":
                    return self.json(editor.start())
                if url.path == "/api/map":
                    return self.json(editor.maps.describe(parse_qs(url.query)["key"][0]))
                pictures = {"/card/": editor.card, "/photo/": editor.map_photo,
                            "/hills/": editor.maps.picture}
                for prefix, read in pictures.items():
                    if url.path.startswith(prefix) and re.fullmatch(r"\w+", key):
                        return self.reply(200, read(key), "image/png", keep=True)
            except KeyError:
                pass
            return self.json({"error": "not found"}, 404)

        def do_POST(self) -> None:
            action = {"/api/check": editor.check, "/api/save": editor.save}.get(self.path)
            size = int(self.headers.get("Content-Length") or 0)
            if not self.trusted() or self.headers.get("Content-Type") != "application/json":
                return self.json({"error": "wrong host or content type"}, 403)
            if not action or not 0 < size <= LARGEST_BODY:
                return self.json({"error": "not found"}, 404)
            try:
                return self.json(action(json.loads(self.rfile.read(size))))
            except FileExistsError as error:
                return self.json({"error": str(error), "exists": True}, 409)
            except (KeyError, TypeError, ValueError) as error:
                return self.json({"error": str(error)}, 400)

        def log_message(self, *args) -> None:
            pass

    return Handler


def serve(port: int = PORT, show: bool = True) -> None:
    """Serve the editor until Ctrl-C and open it in the default browser."""
    editor = Editor()
    server = ThreadingHTTPServer(("127.0.0.1", port), None)
    port = server.server_address[1]
    server.RequestHandlerClass = handler(editor, port)
    url = f"http://localhost:{port}/"
    print(f"Battle editor: {url}  (Ctrl-C to stop)", flush=True)
    if show:
        open_browser(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("stopped")
    finally:
        server.server_close()


def open_browser(url: str) -> None:
    """The Windows default browser: ``explorer.exe`` takes a URL from Windows and from WSL. It
    reports failure even when it opens the page, so the printed address is the fallback."""
    try:
        subprocess.Popen(["explorer.exe", url], stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, cwd=None if windows.NATIVE else "/mnt/c")
    except OSError:
        pass
