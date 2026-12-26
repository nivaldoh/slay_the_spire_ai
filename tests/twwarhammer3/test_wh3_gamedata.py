"""The readers of the installed game's texts and battle map hills, on small made-up files in the
same layouts. test_wh3_db.py covers its database tables."""

import struct

import pytest

from twwarhammer3.engine import gamedata, relief


def test_texts_are_read_by_key():
    def pair(key, value):
        return b"".join(struct.pack("<H", len(part)) + part.encode("utf-16-le")
                        for part in (key, value)) + b"\0"

    data = (b"\xff\xfeLOC\0" + struct.pack("<II", 1, 2) + pair("units_name_a", "Orc Boyz")
            + pair("units_name_b", "Ça va"))
    assert gamedata.texts(data) == {"units_name_a": "Orc Boyz", "units_name_b": "Ça va"}
    with pytest.raises(ValueError, match="1 bytes left over"):
        gamedata.texts(data + b"\0")


def packed(values, bits):
    return sum(value << bits * index for index, value in enumerate(values)).to_bytes(
        32 * bits, "little")


def test_every_kind_of_height_block_gives_its_256_values():
    ramp = [index % 7 for index in range(256)]
    assert relief.block(b"\0" + struct.pack("<H", 900)) == [900] * 256
    assert relief.block(b"\1" + struct.pack("<256H", *range(256))) == list(range(256))
    assert relief.block(bytes([0x80 | 2]) + struct.pack("<H", 500) + packed(ramp, 3)) == [
        500 + value for value in ramp]
    palette = [10, 70, 30, 40, 90]
    picks = [index % 5 for index in range(256)]
    assert relief.block(bytes([4]) + struct.pack("<5H", *palette) + packed(picks, 3)) == [
        palette[pick] for pick in picks]


def height_map(columns, rows, lowest, span, raw):
    """A height map of flat blocks: raw(column, row) gives a block's stored value."""
    blocks = [b"\0" + struct.pack("<H", raw(column, row))
              for row in range(rows) for column in range(columns)]
    starts = [3 * index for index in range(len(blocks))]
    kind = b"height"
    return (b"FASTBIN0" + struct.pack("<H4I", 1, columns * 16, rows * 16, 16, 16)
            + struct.pack("<6f", 0, lowest, 0, 0, span, 0) + struct.pack("<H", len(kind)) + kind
            + struct.pack(f"<I{len(blocks)}I", len(blocks), *starts)
            + struct.pack(f"<I{len(blocks)}H", len(blocks), *[3] * len(blocks))
            + struct.pack("<I", 3 * len(blocks)) + b"".join(blocks))


def test_a_window_of_heights_crosses_blocks_and_uses_the_files_range():
    data = height_map(3, 2, 100.0, 65535.0, lambda column, row: 10 * row + column)
    window = relief.heights(data, 14, 15, 20, 2)
    assert [[round(value) for value in row] for row in window] == [
        [100] * 2 + [101] * 16 + [102] * 2, [110] * 2 + [111] * 16 + [112] * 2]
    with pytest.raises(ValueError, match="outside a 48x32"):
        relief.heights(data, 30, 0, 20, 2)


class Files:
    """A made-up map: a 1,024 m tile whose west half is 60 m higher than its east half."""

    def __init__(self, catchment=True):
        area = b"\x03\0" + struct.pack("<4f", 100, 200, 900, 1000) + b"\1\0\0"
        tile = b"terrain/tiles/battle/hill/"
        self.files = {
            "terrain\\battles\\demo\\tile_list.bin": struct.pack("<H", len(tile)) + tile,
            f"{relief.TILES}hill\\{relief.HEIGHTS}": height_map(
                48, 48, 0.0, 65535.0, lambda column, row: 60 if column < 24 else 0),
            f"{relief.TILES}hill\\bmd_data.bin": b"start" + area + b"end"}
        if catchment:
            self.files[f"{relief.TILES}hill\\north_layer_bmd_data.bin"] = area

    def index(self, group):
        return self.files

    def read(self, group, name):
        return self.files[name]


def bounds(place):
    return [place.bounds[key] for key in ("min_x", "min_z", "max_x", "max_z")]


def test_battle_coordinates_start_where_the_map_or_a_recorded_battle_says():
    battle = {"specification": "terrain/battles/demo/", "catchment_name": "north",
              "type": "classic"}
    place = relief.find(Files(), battle)
    assert bounds(place) == [-400, -400, 400, 400] and place.sure
    # Without a file of its own the start is a guess: the tile's middle, or a town's.
    guess = relief.find(Files(catchment=False), battle)
    assert bounds(guess) == [-412, -312, 388, 488] and not guess.sure
    town = relief.find(Files(catchment=False), {**battle, "type": "unfortified_settlement"})
    assert bounds(town) == [-400, -400, 400, 400] and not town.sure
    # A recorded edge settles it, unless it is the edge of a field of another size.
    edge = {"min_x": -300, "min_z": -500, "max_x": 500, "max_z": 300}
    seen = relief.find(Files(catchment=False), battle, edge)
    assert bounds(seen) == [-300, -500, 500, 300] and seen.sure
    assert relief.find(Files(catchment=False), battle, {**edge, "max_x": 700}) == guess
    assert relief.find(Files(), {**battle, "specification": "terrain/battles/none"}) is None

    hills = relief.Relief(Files(), place)
    # The step is at 24 blocks of 32 m, less the 256 m margin: 512 m, and the middle is 500 m.
    assert (hills.height(-1, 0), hills.height(13, 0)) == (60, 0)
    assert hills.slope(12, 0) > relief.STEEP and hills.slope(-100, 0) == 0
    assert hills.height(5000, 0) is None
    assert hills.png()[:8] == b"\x89PNG\r\n\x1a\n"
