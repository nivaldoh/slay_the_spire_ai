"""Shaded hills behind the replay's map, computed from the installed game's height data.

A report builds without the game; its maps then show the recorded grid alone. The pictures are
derived from game files: they live in reports under the ignored ``runs/`` and never in git."""

import base64
import io
import sys

from twwarhammer3.battle import authoring, catalogue
from twwarhammer3.engine import gamedata, relief

QUALITY = 60  # 7 to 25 KB for each of the seven maps with a recorded battle, 2026-12-26


def behind(battles: dict[str, tuple[str, dict]]) -> tuple[dict[str, dict], set[str]]:
    """``battles`` maps a battle to its map's key and its recorded terrain. Returns one picture
    per map, with its place in battle metres, and the battles whose own terrain it fits."""
    pictures, fitting = {}, set()
    if not battles:
        return pictures, fitting
    try:
        files = gamedata.GameFiles()
        if not (gamedata.CACHE / gamedata.SCHEMA_FILE).is_file():  # a report downloads nothing
            raise FileNotFoundError("its table layout is missing: run `scenario edit` once")
        maps, grounds = catalogue.load(files)["maps"], {}
        for battle, (key, terrain) in battles.items():
            if key not in grounds:
                grounds[key] = authoring.found_ground(files, maps.get(key), terrain).hills
            hills = grounds[key]
            # Gentle ground has no steep cells to compare: its matching edge is enough.
            if not hills or not hills.sure or authoring.same_ground(hills, terrain) is False:
                continue
            fitting.add(battle)
            if key not in pictures:
                pictures[key] = {"image": webp(hills.png()), "x": hills.x0, "z": hills.z0,
                                 "width": len(hills.rows[0]) * relief.STEP_M,
                                 "height": len(hills.rows) * relief.STEP_M}
    # The hills are decoration: no game, files cut short by an update, no zstd program and any
    # other failure leave a report without them, and never without its results.
    except Exception as error:
        print(f"The report's maps have no hills: {type(error).__name__}: {error}", file=sys.stderr)
        return {}, set()
    return pictures, fitting


def webp(png: bytes) -> str:
    from PIL import Image
    buffer = io.BytesIO()
    Image.open(io.BytesIO(png)).save(buffer, "WEBP", quality=QUALITY, method=6)
    return "data:image/webp;base64," + base64.b64encode(buffer.getvalue()).decode()
