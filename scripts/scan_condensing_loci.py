"""S3 scan: condensing loci of every D-028 orbifold class (resumable).

Usage (PYTHONPATH=src):

    python scripts/scan_condensing_loci.py CLASSES.pkl RECORDS.jsonl OUT.jsonl
        [--workers 6] [--limit N]

CLASSES.pkl and RECORDS.jsonl are the output of scripts/d028_full_scan.py;
load only a pickle written by that script. Classes already in OUT.jsonl are
skipped. Smallest groups run first.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

import os

os.environ["OMP_NUM_THREADS"] = "1"  # before numpy is imported, here and in workers

import argparse
import collections
import json
import multiprocessing as mp
import pickle
import time

from metaphysica.modelspace import condensing_loci as cl
from metaphysica.simulations.PM.geometry import orbifold_gauge_scan as o

MAX_WORKERS = 6


def _job(arg):
    packed, record = arg
    name, L, mats = packed[:3]
    start = time.time()
    out = {"class": record["class"], "order": record["order"],
           "family": record["family"], "lattice": record["lattice"]}
    try:
        out.update(cl.analyse_class([o.Iso(M, c) for M, c in mats],
                                    o.Lattice(name, L), o.phi_active(), record))
    except (cl.CondensingError, o.ScanError) as exc:
        out.update({"result": "NOT_EVALUABLE", "reason": str(exc)})
    out["seconds"] = round(time.time() - start, 2)
    return out


def _lines(path: str) -> list:
    if not os.path.exists(path):
        return []
    with open(path) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def _jobs(classes: str, records: str, done: set) -> list:
    with open(classes, "rb") as fh:
        packed, _tally = pickle.load(fh)
    recs = {r["class"]: r for r in _lines(records)}
    if sorted(recs) != list(range(len(packed))):
        raise SystemExit("records do not match the classes one to one")
    order = sorted(recs, key=lambda i: (recs[i]["order"], i))
    return [(packed[i], recs[i]) for i in order if i not in done]


def _strict(rec) -> bool:
    """A racetrack pair with SU(3) and SU(2) besides, none with monodromy."""
    bad = {a["orbit"] for a in rec["a_orbits"] if a["monodromy"]}
    for pair in rec["pairs"]:
        if bad & set(pair["orbits"]):
            continue
        rest = {a["k"] for a in rec["a_orbits"]
                if a["orbit"] not in pair["orbits"] and a["orbit"] not in bad}
        if {2, 3} <= rest:
            return True
    return False


def summarise(recs: list) -> dict:
    """The counts reported for S3."""
    done = [r for r in recs if "rank" in r]
    count = collections.Counter
    pairs = [r for r in done if r["pairs"]]
    by_k = count(k for r in pairs for k in {tuple(p["k"]) for p in r["pairs"]})
    return {
        "classes": len(recs),
        "results": dict(count(r["result"] for r in recs)),
        "rank_of_b3": {"%d/%d" % k: n for k, n in sorted(
            count((r["rank"], r["b3"]) for r in done).items())},
        "span_ok": sum(r["span"]["ok"] for r in done),
        "structures": len({r["span"]["structure"] for r in done}),
        "racetrack_classes": len(pairs),
        "racetrack_k": {"%d,%d" % k: n for k, n in sorted(by_k.items())},
        "racetrack_with_su3_su2": sum(r["su3_su2_besides"] for r in pairs),
        "racetrack_with_su3_su2_no_monodromy": sum(map(_strict, pairs)),
        "span_and_racetrack": sum(r["span"]["ok"] for r in pairs),
        "codim7_classes": sum(r["codim7"] > 0 for r in done),
        "crossing_free_pair": sum(r["crossing_free_pair"] for r in pairs),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    for name in ("classes", "records", "out"):
        ap.add_argument(name)
    ap.add_argument("--workers", type=int, default=MAX_WORKERS)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    if not 1 <= a.workers <= MAX_WORKERS:
        raise SystemExit("workers must be 1..%d" % MAX_WORKERS)
    done = {r["class"] for r in _lines(a.out)}
    todo = _jobs(a.classes, a.records, done)
    todo = todo[:a.limit] if a.limit else todo
    print("to analyse", len(todo), "already", len(done), flush=True)
    start = time.time()
    with mp.Pool(a.workers) as pool, open(a.out, "a") as out:
        for n, rec in enumerate(pool.imap_unordered(_job, todo, chunksize=1), 1):
            out.write(json.dumps(rec) + "\n")
            out.flush()
            print("%d/%d class %d order %d %s %.1fs (elapsed %.0fs)" % (
                n, len(todo), rec["class"], rec["order"], rec["result"],
                rec["seconds"], time.time() - start), flush=True)
    print(json.dumps(summarise(_lines(a.out)), indent=1))


if __name__ == "__main__":
    main()
