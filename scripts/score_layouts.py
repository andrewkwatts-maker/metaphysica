"""Score every layout of round 1 on the records of a D-028 scan and write the report.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from metaphysica.modelspace import layout, score, score_report


def read_records(path: Path) -> list:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("records", type=Path, help="one JSON record per line")
    parser.add_argument("--expected", type=int, required=True, help="number of records")
    parser.add_argument("--json", type=Path, required=True, dest="json_path")
    parser.add_argument("--md", type=Path, required=True, dest="md_path")
    parser.add_argument("--procs", type=int, default=1)
    args = parser.parse_args(argv)
    fixed = (layout.build_l0(), layout.build_l1(), layout.build_l2())
    result = score.score_layouts(fixed, read_records(args.records), args.expected, args.procs)
    text = json.dumps(score_report.as_json(result), indent=1, sort_keys=True)
    args.json_path.write_text(text + "\n", encoding="utf-8", newline="\n")
    args.md_path.write_text(score_report.as_markdown(result), encoding="utf-8", newline="\n")
    print(score_report.headline(result))


if __name__ == "__main__":
    main()
