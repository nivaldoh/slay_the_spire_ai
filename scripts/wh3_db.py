"""Print rows of a WH3 database table from the installed game, one JSON object per line.

    uv run python scripts/wh3_db.py main_units_tables [KEY ...]

With KEYs, only rows holding one of them as a field value. Unit costs are in main_units_tables
(multiplayer_cost), attributes in land_units_tables, melee_weapons_tables and
unit_attributes_to_groups_junctions_tables. The reader, and where its table descriptions come
from, is src/twwarhammer3/engine/gamedata.py. Game data stays out of the repository.
"""

import argparse
import json

# The agreed test of the reader (tests/twwarhammer3/test_wh3_db.py) takes rows and fields from here.
from twwarhammer3.engine.gamedata import GameFiles, fields, rows  # noqa: F401


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("table", help="for example main_units_tables")
    parser.add_argument("keys", nargs="*", help="only rows holding one of these values")
    args = parser.parse_args()
    for row in GameFiles().table(args.table):
        if not args.keys or set(args.keys) & set(row.values()):
            print(json.dumps(row, ensure_ascii=False))


if __name__ == "__main__":
    main()
