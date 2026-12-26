"""A battle map's hills from the installed game, for drawing only.

The game stores a map as tiles of ground heights, one height every 2 m, and a "playable area"
rectangle. ``find`` locates both for a map, ``heights`` decodes the tile, ``Relief`` puts them in
the battle's own coordinates (metres, x east, z north, as in every observation) and shades them.

File layouts were worked out from the files on 2026-12-26 (build 27229048); no public reference
was found:

- ``tile_height_map.compressed_map``: ``FASTBIN0``, u16 version, u32 width and height, u32 block
  width and height (16), six floats (the second is the lowest height and the fifth the range), a
  type name, then u32 block offsets, u16 block sizes and the blocks. A block is one value; 256 raw
  u16; a u16 base with packed differences (first byte >= 0x80, bits per value in its low part plus
  one); or a small palette with packed indices.
- ``*bmd_data.bin``: the playable area is the four floats (min x, min z, max x, max z, metres from
  the tile's corner) after a version-3 marker (``PLAYABLE``). The heights extend 256 m past the
  tile's corner on every side.

Battle coordinates start at one point of that tile, and no file read so far names it for every map
(``Place.sure``). A map with a recorded battle has it from the recorded edge. A map with its own
battle-area file (``<catchment>_layer_bmd_data.bin``) starts at that area's middle, as the three
recorded ones do. For any other map it is a guess: the area's middle for a minor settlement and
the tile's middle otherwise, which fits the one and the three recorded maps of each kind.
docs/twwarhammer3/battle-editor.md lists them.
"""

import math
import re
import struct
import zlib
from array import array
from dataclasses import dataclass

STEP_M = 2  # metres between heights
MARGIN_M = 256  # heights past the tile's corner
TILES = "terrain\\tiles\\battle\\"
HEIGHTS = "tile_height_map.compressed_map"
PLAYABLE = re.compile(rb"\x03\x00(.{16})\x01[\x00\x01][\x00\x01]", re.S)
# JUDGEMENT?: Steep ground — Claude, 2026-12-26: the battle editor marks slopes over this as steep.
# On the seven maps with a recorded grid, all 452 cells it marks are cells the game reported as
# blocked; the game also blocks water and buildings, which a slope misses. The editor only warns;
# no benchmark or check reads this.
STEEP = 0.5


@dataclass
class Place:
    """Where a map's heights are, and its playable rectangle in metres on that tile."""

    tile: str
    playable: tuple[float, float, float, float]
    origin: tuple[float, float]
    sure: bool = True  # whether the origin is known, not guessed

    @property
    def bounds(self) -> dict[str, float]:
        x0, z0, x1, z1 = self.playable
        ox, oz = self.origin
        return {"min_x": x0 - ox, "min_z": z0 - oz, "max_x": x1 - ox, "max_z": z1 - oz}


def playable_area(data: bytes) -> tuple[float, float, float, float] | None:
    for match in PLAYABLE.finditer(data):
        area = struct.unpack("<4f", match[1])
        # Battle areas are some hundred metres to 3 km a side; other matches are chance bytes.
        if (all(-1000 <= value <= 7000 for value in area)
                and 300 <= area[2] - area[0] <= 3200 and 300 <= area[3] - area[1] <= 3200):
            return area
    return None


def map_tiles(files, specification: str) -> list[str]:
    """The tile folders a map is laid out from, in the order its own list names them."""
    folder = specification.replace("/", "\\").lower().strip("\\")
    for name in ("tile_map.tiles", "tile_list.bin"):
        if f"{folder}\\{name}" in files.index("terrain"):
            data = files.read("terrain", f"{folder}\\{name}")
            break
    else:
        return []
    found = []
    for match in re.finditer(rb"terrain[\\/]tiles[\\/]battle[\\/]", data):
        size = int.from_bytes(data[match.start() - 2:match.start()], "little")
        path = data[match.start():match.start() + size].decode("latin-1").lower()
        found.append(path.replace("/", "\\").rstrip("\\"))
    return list(dict.fromkeys(found))


def find(files, battle: dict, edge: dict | None = None) -> Place | None:
    """The tile that holds a ``battles_tables`` row's playable area, or None when the map is put
    together from small tiles, which this does not read. ``edge`` is a recorded battle's."""
    index = files.index("terrain")
    catchment = (battle.get("catchment_name") or "").lower()
    for tile in map_tiles(files, battle["specification"]):
        if f"{tile}\\{HEIGHTS}" not in index:
            continue
        own = f"{tile}\\{catchment}_layer_bmd_data.bin"
        area = playable_area(files.read("terrain", own)) if catchment and own in index else None
        named = area is not None
        shared = f"{tile}\\bmd_data.bin"
        if not named and shared in index:
            area = playable_area(files.read("terrain", shared))
        if not area:
            continue
        if edge and all(abs(area[at + 2] - area[at] - edge[f"max_{axis}"] + edge[f"min_{axis}"])
                        < 2 for at, axis in enumerate("xz")):
            return Place(tile, area, (area[0] - edge["min_x"], area[1] - edge["min_z"]))
        width, height = tile_size(files.read("terrain", f"{tile}\\{HEIGHTS}"))
        middle, centre = ((area[0] + area[2]) / 2, (area[1] + area[3]) / 2), (width / 2, height / 2)
        if named or battle.get("type") == "unfortified_settlement":
            return Place(tile, area, middle, named or math.dist(middle, centre) < 2)
        return Place(tile, area, centre, math.dist(middle, centre) < 2)
    return None


def tile_size(data: bytes) -> tuple[float, float]:
    width, height = struct.unpack_from("<2I", data, 10)
    return width * STEP_M - 2 * MARGIN_M, height * STEP_M - 2 * MARGIN_M


def heights(data: bytes, x0: int, z0: int, width: int, height: int) -> list[array]:
    """Ground heights in metres for ``width`` by ``height`` samples from column ``x0`` and row
    ``z0``; rows run north. Only the blocks that window needs are decoded."""
    if data[:8] != b"FASTBIN0":
        raise ValueError("not a compressed height map")
    columns, lines, block_w, block_h = struct.unpack_from("<4I", data, 10)
    numbers = struct.unpack_from("<6f", data, 26)
    lowest, span = numbers[1], numbers[4]
    if (block_w, block_h) != (16, 16) or not (0 <= x0 and x0 + width <= columns
                                              and 0 <= z0 and z0 + height <= lines):
        raise ValueError(f"window outside a {columns}x{lines} height map of {block_w}x{block_h}")
    offset = 52 + struct.unpack_from("<H", data, 50)[0]
    count = struct.unpack_from("<I", data, offset)[0]
    starts = struct.unpack_from(f"<{count}I", data, offset + 4)
    offset += 4 + 4 * count
    if struct.unpack_from("<I", data, offset)[0] != count:
        raise ValueError("height map lists disagree")
    sizes = struct.unpack_from(f"<{count}H", data, offset + 4)
    base = offset + 4 + 2 * count + 4
    output = [array("f", bytes(4 * width)) for _ in range(height)]
    for row in range(z0 // 16, (z0 + height - 1) // 16 + 1):
        for column in range(x0 // 16, (x0 + width - 1) // 16 + 1):
            number = row * (columns // 16) + column
            start = base + starts[number]
            values = block(data[start:start + sizes[number]])
            left, right = max(column * 16, x0), min(column * 16 + 16, x0 + width)
            for line in range(max(row * 16, z0), min(row * 16 + 16, z0 + height)):
                at = (line - row * 16) * 16 + left - column * 16
                output[line - z0][left - x0:right - x0] = array(
                    "f", [lowest + value / 65535 * span
                          for value in values[at:at + right - left]])
    return output


def block(data: bytes) -> list[int]:
    """The 256 raw values of one 16 by 16 block."""
    if len(data) == 3:
        return [struct.unpack_from("<H", data, 1)[0]] * 256
    if len(data) == 513:
        return list(struct.unpack_from("<256H", data, 1))
    if data[0] & 0x80:
        bits, start = (data[0] & 0x7F) + 1, struct.unpack_from("<H", data, 1)[0]
        packed = int.from_bytes(data[3:3 + 32 * bits], "little")
        mask = (1 << bits) - 1
        return [start + (packed >> bits * i & mask) for i in range(256)]
    size = data[0] + 1
    palette = struct.unpack_from(f"<{size}H", data, 1)
    bits = max(1, data[0].bit_length())
    packed = int.from_bytes(data[1 + 2 * size:1 + 2 * size + 32 * bits], "little")
    mask = (1 << bits) - 1
    return [palette[packed >> bits * i & mask] for i in range(256)]


class Relief:
    """One map's heights over its playable area plus ``margin`` metres, shaded as a picture."""

    def __init__(self, files, place: Place, margin: int = 64):
        data = files.read("terrain", f"{place.tile}\\{HEIGHTS}")
        columns, lines = struct.unpack_from("<2I", data, 10)
        x0, z0, x1, z1 = place.playable

        def sample(metres, limit):
            return min(max(round((metres + MARGIN_M) / STEP_M), 0), limit)

        left, right = sample(x0 - margin, columns), sample(x1 + margin, columns)
        low, high = sample(z0 - margin, lines), sample(z1 + margin, lines)
        self.rows = heights(data, left, low, right - left, high - low)
        # The picture's corner in battle coordinates.
        self.x0 = left * STEP_M - MARGIN_M - place.origin[0]
        self.z0 = low * STEP_M - MARGIN_M - place.origin[1]
        self.bounds, self.sure = place.bounds, place.sure

    def height(self, x: float, z: float) -> float | None:
        column, row = int((x - self.x0) // STEP_M), int((z - self.z0) // STEP_M)
        if 0 <= row < len(self.rows) and 0 <= column < len(self.rows[0]):
            return self.rows[row][column]
        return None

    def slope(self, x: float, z: float) -> float:
        """Metres of climb per metre at a place, over 8 m."""
        reach = 4
        west, east = self.height(x - reach, z), self.height(x + reach, z)
        south, north = self.height(x, z - reach), self.height(x, z + reach)
        if None in (west, east, south, north):
            return 0.0
        return ((east - west) ** 2 + (north - south) ** 2) ** 0.5 / (2 * reach)

    def png(self) -> bytes:
        """North up, light from the north-west; height tints valleys green and tops grey."""
        rows = self.rows
        inside = [value for row in rows[::4] for value in row[::4]]
        inside.sort()
        low, high = inside[len(inside) // 50], inside[-len(inside) // 50 - 1]
        spread = max(high - low, 20.0)
        lines = []
        for number in range(len(rows) - 1, -1, -1):
            row = rows[number]
            north, south = rows[min(number + 1, len(rows) - 1)], rows[max(number - 1, 0)]
            line = bytearray(b"\0")
            last = len(row) - 1
            for column, here in enumerate(row):
                east = row[column + 1 if column < last else last] - row[column - 1 if column else 0]
                climb = north[column] - south[column]
                light = min(max(1.0 + (east - climb) * 0.16, 0.38), 1.45)
                t = min(max((here - low) / spread, 0.0), 1.0)
                line += bytes((min(int((96 + 92 * t) * light), 255),
                               min(int((112 + 62 * t) * light), 255),
                               min(int((78 + 78 * t) * light), 255)))
            lines.append(bytes(line))
        return encode_png(len(rows[0]), len(rows), b"".join(lines))


def encode_png(width: int, height: int, filtered: bytes) -> bytes:
    """An 8-bit RGB PNG from rows that already start with their filter byte (0)."""
    def chunk(name: bytes, body: bytes) -> bytes:
        return (struct.pack(">I", len(body)) + name + body
                + struct.pack(">I", zlib.crc32(name + body)))

    header = struct.pack(">2I5B", width, height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(filtered, 9)) + chunk(b"IEND", b""))
