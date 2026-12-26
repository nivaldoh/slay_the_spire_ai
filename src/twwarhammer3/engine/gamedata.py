"""Read the installed game's own files: database tables, texts, pictures and hill heights.

Read-only, and never on the path of a battle: the battle editor (``battle/editor.py``) and
scenario design use it. What it reads is the game's property, so results are kept only in the
ignored ``CACHE``, one folder per Steam build, and never enter the repository.

Database rows need RPFM's description of each table version (``SCHEMA_URL``, a pinned revision
of rpfm-schemas). ``schema`` downloads it once and checks its hash. When a game update brings a
table version the file does not know, ``rows`` refuses it: move ``SCHEMA_REVISION`` and
``SCHEMA_SHA256`` to a newer revision.
"""

import functools
import hashlib
import re
import struct
import urllib.request
from pathlib import Path

from gameai.provenance import REPO_ROOT
from twwarhammer3.engine import pack, runtime

CACHE = REPO_ROOT / "runs/wh3-gamedata"
SCHEMA_REVISION = "42290ba010661ce3ac426a307fd8d6b3ea0f2c5b"
SCHEMA_SHA256 = "3766315e79dee4f1997dbe001fbb5a523f70cc250f8df4841ebd8a1d14ec132e"
SCHEMA_URL = ("https://raw.githubusercontent.com/Frodo45127/rpfm-schemas/"
              f"{SCHEMA_REVISION}/schema_wh3.ron")
SCHEMA_FILE = f"schema_wh3-{SCHEMA_REVISION[:12]}.ron"
FIXED = {"Boolean": "<?", "F32": "<f", "F64": "<d", "I16": "<h", "I32": "<i", "I64": "<q",
         "ColourRGB": "<i"}


def fields(schema: str, table: str, version: int) -> list[tuple[str, str]]:
    """The stored fields of one table version; localised fields live in .loc files."""
    start = schema.index("[", schema.index(f'"{table}": ['))
    depth = 0
    for end in range(start, len(schema)):
        depth += {"[": 1, "]": -1}.get(schema[end], 0)
        if depth == 0:
            break
    for part in re.split(r"\(\s*version: ", schema[start:end])[1:]:
        if int(part.split(",", 1)[0]) == version:
            stored = part.split("localised_fields:")[0]
            return re.findall(r'name: "([^"]+)",\s*field_type: ([A-Za-z0-9_]+)', stored)
    raise ValueError(f"the schema has no {table} version {version}")


def rows(data: bytes, schema: str, table: str) -> list[dict]:
    """Every row of a binary database table, or a refusal when its layout does not fit."""
    offset, version = 0, 0
    if data[:4] == b"\xfd\xfe\xfc\xff":  # GUID
        offset = 6 + 2 * struct.unpack_from("<H", data, 4)[0]
    if data[offset:offset + 4] == b"\xfc\xfd\xfe\xff":
        version = struct.unpack_from("<I", data, offset + 4)[0]
        offset += 8
    count = struct.unpack_from("<I", data, offset + 1)[0]
    offset += 5
    layout, output = fields(schema, table, version), []
    for _ in range(count):
        row = {}
        for name, kind in layout:
            if kind in FIXED:
                row[name] = struct.unpack_from(FIXED[kind], data, offset)[0]
                offset += struct.calcsize(FIXED[kind])
                continue
            if kind.startswith("Optional"):
                offset += 1
                if not data[offset - 1]:
                    row[name] = None
                    continue
                kind = kind.removeprefix("Optional")
            if kind not in ("StringU8", "StringU16"):
                raise ValueError(f"{table}: field type {kind} is not supported")
            width = 1 if kind == "StringU8" else 2
            size = struct.unpack_from("<H", data, offset)[0] * width
            text = data[offset + 2:offset + 2 + size]
            row[name] = text.decode("utf-8" if width == 1 else "utf-16-le")
            offset += 2 + size
        output.append(row)
    if offset != len(data):
        raise ValueError(f"{table} version {version}: {len(data) - offset} bytes left over")
    return output


def texts(data: bytes) -> dict[str, str]:
    """A ``.loc`` file: display text by key (UTF-16 pairs, each followed by a flag byte)."""
    if data[2:5] != b"LOC":
        raise ValueError("not a .loc file")
    count, offset, found = struct.unpack_from("<I", data, 10)[0], 14, {}
    for _ in range(count):
        pair = []
        for _ in range(2):
            size = 2 * struct.unpack_from("<H", data, offset)[0]
            pair.append(data[offset + 2:offset + 2 + size].decode("utf-16-le"))
            offset += 2 + size
        found[pair[0]] = pair[1]
        offset += 1
    if offset != len(data):
        raise ValueError(f".loc file: {len(data) - offset} bytes left over")
    return found


def schema(cache: Path = CACHE) -> str:
    """RPFM's table descriptions, downloaded once and checked against the pinned hash."""
    path = cache / SCHEMA_FILE
    if not path.is_file():
        with urllib.request.urlopen(SCHEMA_URL, timeout=60) as reply:
            data = reply.read()
        if hashlib.sha256(data).hexdigest() != SCHEMA_SHA256:
            raise ValueError(f"{SCHEMA_URL} does not match its pinned hash")
        cache.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return path.read_text()


class GameFiles:
    """Files of the installed packs by lower-case backslash path; an index is read on first use
    of a group of packs, since all of them together take several seconds."""

    GROUPS = {"db": ("db.pack",), "text": ("local_en.pack",), "ui": ("ui*.pack",),
              "terrain": ("terrain*.pack", "tile*.pack")}

    def __init__(self, data: Path | None = None):
        self.data = data or runtime.GAME_DIR / "data"
        if not self.data.is_dir():
            raise FileNotFoundError(f"the game is not installed at {self.data.parent}")
        self._indexes: dict[str, dict] = {}

    def index(self, group: str) -> dict[str, tuple[Path, int, int, bool]]:
        if group not in self._indexes:
            paths = sorted({path for pattern in self.GROUPS[group]
                            for path in self.data.glob(pattern)})
            self._indexes[group] = {
                name.lower(): (path, offset, size, compressed) for path in paths
                for name, offset, size, compressed in pack.read_index(path)}
        return self._indexes[group]

    def read(self, group: str, name: str) -> bytes:
        path, offset, size, compressed = self.index(group)[name.lower().replace("/", "\\")]
        with path.open("rb") as file:
            file.seek(offset)
            data = file.read(size)
        return pack.decompress(data) if compressed else data

    def table(self, name: str) -> list[dict]:
        return rows(self.read("db", f"db\\{name}\\data__"), _schema(), name)

    def text(self, table: str) -> dict[str, str]:
        return texts(self.read("text", f"text\\db\\{table}__.loc"))


@functools.cache
def _schema() -> str:
    return schema()
