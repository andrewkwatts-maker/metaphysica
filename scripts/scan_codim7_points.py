"""Round 3 scan: the codimension-7 points of the D-028 orbifold classes (resumable).

Usage (PYTHONPATH=src):

    python scripts/scan_codim7_points.py CLASSES.pkl RECORDS.jsonl OUT.jsonl
        [--workers 12] [--all]

The inputs are the output of scripts/d028_full_scan.py; load only a pickle written by that
script. Without --all only the classes with unfolded SU(3) and SU(2) loci are analysed.
Classes already in OUT.jsonl are skipped. Largest groups run first.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

import os

os.environ["OMP_NUM_THREADS"] = "1"  # before numpy is imported, here and in workers

import argparse
import json
import multiprocessing as mp
import pickle
import time
from collections import Counter

from metaphysica.modelspace import codim7_points as c7
from metaphysica.simulations.PM.geometry import orbifold_gauge_scan as o


def _job(arg):
    (name, L, mats), record = arg
    start = time.time()
    out = {"class": record["class"], "order": record["order"], "target": c7.is_target(record)}
    try:
        out.update(c7.analyse_class([o.Iso(M, c) for M, c in mats], o.Lattice(name, L),
                                    o.phi_active(), record))
    except (c7.Codim7Error, o.ScanError) as exc:
        out.update({"result": "NOT_EVALUABLE", "reason": str(exc), "points": []})
    out["seconds"] = round(time.time() - start, 2)
    return out


def _lines(path: str) -> list:
    if not os.path.exists(path):
        return []
    with open(path) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def summarise(recs: list) -> dict:
    """The counts of the scores file."""
    pts = [p for r in recs for p in r["points"]]
    types = {(p["order"], p["noncyclic"], json.dumps(p["loci"])) for p in pts}
    return {"classes": len(recs), "results": dict(Counter(r["result"] for r in recs)),
            "points": len(pts), "point_verdicts": dict(Counter(p["verdict"] for p in pts)),
            "distinct_types": len(types),
            "orders": dict(sorted(Counter(p["order"] for p in pts).items())),
            "points_with_noncyclic": sum(p["noncyclic"] > 0 for p in pts),
            "points_su3_su2_unfolded": sum(p["su3_su2_unfolded"] for p in pts),
            "classes_su3_su2_unfolded": sum(any(p["su3_su2_unfolded"] for p in r["points"])
                                            for r in recs)}


def main() -> None:
    ap = argparse.ArgumentParser()
    for name in ("classes", "records", "out"):
        ap.add_argument(name)
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    with open(a.classes, "rb") as fh:
        packed, _tally = pickle.load(fh)
    done = {r["class"] for r in _lines(a.out)}
    recs = [r for r in _lines(a.records) if r.get("codim7") and r["class"] not in done
            and (a.all or c7.is_target(r))]
    recs.sort(key=lambda r: -r["order"])
    start = time.time()
    with mp.Pool(a.workers) as pool, open(a.out, "a") as out:
        for rec in pool.imap_unordered(_job, [(packed[r["class"]][:3], r) for r in recs]):
            out.write(json.dumps(rec) + "\n")
            out.flush()
    print("analysed %d in %.0f s" % (len(recs), time.time() - start))
    every = _lines(a.out)
    print("targets", json.dumps(summarise([r for r in every if r["target"]])))
    print("all", json.dumps(summarise(every)))


if __name__ == "__main__":
    main()
