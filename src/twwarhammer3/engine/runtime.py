"""Where the game and the harness live on Windows, and how a launch is prepared.

A launch builds the mod pack from ``src/twwarhammer3/mod`` into ``C:/wh3-agent/mods``,
writes a mod list into the game folder, copies the supervisor and stills script, and starts
``Warhammer3.exe <mod list>;`` the way third-party mod managers do. The in-game
scripts stay inert unless ``C:/wh3-agent/bridge/session.json`` enables them.
Preparation also installs a separate startup movie pack and disables the profile's
startup cinematic; those changes persist for ordinary Steam launches.
"""

import functools
import hashlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from gameai import windows
from gameai.provenance import sha256
from gameai.windows_game import conflicting_games
from twwarhammer3.engine import pack, startup

# Drive C as this Python spells it: C:/ on a native Windows worker, /mnt/c under WSL.
DRIVE_C = Path("C:/") if windows.NATIVE else Path("/mnt/c")
GAME_DIR = DRIVE_C / "Program Files (x86)/Steam/steamapps/common/Total War WARHAMMER III"
WINDOWS_GAME_DIR = r"C:\Program Files (x86)\Steam\steamapps\common\Total War WARHAMMER III"
STEAM_MANIFEST = GAME_DIR.parent.parent / "appmanifest_1142710.acf"
RUNTIME_DIR = DRIVE_C / "wh3-agent"
BRIDGE_DIR = RUNTIME_DIR / "bridge"
MOD_SOURCE = Path(__file__).resolve().parents[1] / "mod"
PACK_NAME = "twwarhammer3.pack"
MOD_LIST = "twwarhammer3_mods.txt"
# Patch 9.0.5, pinned 2026-11-03. The only copy of the current pin; to move it, follow "When
# Steam updates the game" in docs/twwarhammer3/integration.md.
PINS = {
    "steam_build_id": "26403568",
    "Warhammer3.exe": "d2a8a58288bf8bd86768f21ff6be036cebb1916f9c312999c60afc1abe13789f",
}
CONFLICTS = {"names": ["Warhammer3.exe"]}
PREFERENCE_KEYS = (
    "gfx_fullscreen", "x_res", "y_res", "gfx_unit_size", "battle_ai_stats_modifier",
    "battle_realism_mode", "multithreaded_model_enabled", startup.PREFERENCE,
)


def steam_build_id() -> str | None:
    if not STEAM_MANIFEST.is_file():
        return None
    match = re.search(r'"buildid"\s+"(\d+)"', STEAM_MANIFEST.read_text())
    return match.group(1) if match else None


@functools.cache
def user_dir() -> Path:
    """The game's roaming user folder under %APPDATA%, read through Windows Python under WSL."""
    if windows.NATIVE:
        if "APPDATA" not in os.environ:
            raise OSError("APPDATA is not set, so the game's user folder is unknown")
        return Path(os.environ["APPDATA"]) / "The Creative Assembly/Warhammer3"
    output = subprocess.check_output(
        [str(windows.WINDOWS_PYTHON), "-c", "import os; print(os.environ['APPDATA'])"],
        text=True, timeout=30,
    ).strip()
    local = subprocess.check_output(["wslpath", "-u", output], text=True).strip()
    return Path(local) / "The Creative Assembly/Warhammer3"


def preferences_path() -> Path:
    return user_dir() / "scripts/preferences.script.txt"


def preferences(path: Path | None = None) -> dict:
    """The gameplay-relevant lines of ``preferences.script.txt`` (``key value; # comment``)."""
    path = path or preferences_path()
    values = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        match = re.match(r"\s*(\w+)\s+(.*?);", line)
        if match and match.group(1) in PREFERENCE_KEYS:
            values[match.group(1)] = match.group(2).strip().strip('"')
    return values


def running_pids() -> str:
    """The process ids of a running game, comma-separated; empty when it is stopped."""
    games = conflicting_games(Path(WINDOWS_GAME_DIR), CONFLICTS)
    return ", ".join(str(process["ProcessId"]) for process in games)


def mod_files() -> dict[str, bytes]:
    return pack.files_in(MOD_SOURCE)


def pack_sha256() -> str:
    """The hash of the pack this checkout's mod source builds, the one prepare_runtime would
    install now; built in memory, nothing is installed."""
    return hashlib.sha256(pack.pack_bytes(mod_files())).hexdigest()


def mod_list_text(working_directory: str) -> str:
    return f'add_working_directory "{working_directory}";\nmod "{PACK_NAME}";\n'


def prepare_runtime() -> dict:
    """While stopped and locked, install the mod, startup skip, supervisor and capture
    script. Steam may update the game (owner, 2026-10-18): an unpinned build warns and is
    recorded, and the owner decides whether to re-pin it."""
    build = steam_build_id()
    if build != PINS["steam_build_id"]:
        print(f"WARNING: Steam build {build} is not the pinned {PINS['steam_build_id']}; the"
              " game was updated and results may not compare with earlier builds",
              file=sys.stderr, flush=True)
    pids = running_pids()
    if pids:
        raise RuntimeError(f"The game is already running (PIDs {pids}); cannot prepare runtime")
    startup_record = startup.install(GAME_DIR, preferences_path())
    mods = RUNTIME_DIR / "mods"
    mods.mkdir(parents=True, exist_ok=True)
    BRIDGE_DIR.mkdir(exist_ok=True)
    files = mod_files()
    pack.write_pack(mods / PACK_NAME, files)
    (GAME_DIR / MOD_LIST).write_text(mod_list_text(windows.windows_path(mods)), encoding="ascii")
    supervisor = Path(windows.__file__).with_name("windows_game.py")
    shutil.copy2(supervisor, RUNTIME_DIR / "windows_game.py")
    shutil.copy2(Path(__file__).with_name("windows_capture.py"), RUNTIME_DIR / "windows_capture.py")
    return {
        "steam_build_id": build,
        "steam_build_pinned": build == PINS["steam_build_id"],
        "startup": startup_record,
        "pack": {"path": str(mods / PACK_NAME), "sha256": sha256(mods / PACK_NAME),
                 "files": sorted(files)},
        "mod_list": str(GAME_DIR / MOD_LIST),
        "runtime": str(RUNTIME_DIR),
    }


class RuntimeLock(windows.RuntimeLock):
    def __init__(self):
        super().__init__(RUNTIME_DIR)


class OwnedGame(windows.OwnedGame):
    """``Warhammer3.exe`` with the mod list, under the Windows supervisor."""

    def __init__(self, log_path: Path, *, timeout: float):
        super().__init__(
            log_path, runtime_dir=RUNTIME_DIR, game_dir=WINDOWS_GAME_DIR,
            command=[WINDOWS_GAME_DIR + r"\Warhammer3.exe", MOD_LIST + ";"],
            rules=CONFLICTS, timeout=timeout,
        )
