"""`testground rank`: order the finished paths, consistency first, fit last.

Owner direction (2026-10-28): the path is selected from the best output. The
order is lexicographic:

  1. internally consistent (a measurement-free verdict);
  2. fewest failing master-action ladder checks;
  3. fewest failing gates among those that apply to the path;
  4. lowest chi-squared against measured anchors (the tie-break only).

A fitted choice is disclosed as one: the file names the selected path and how
many paths were searched. When no ranked path is consistent the ``verdict``
says "no consistent path" and the selected path is the adopted ruling, not a
ranking result. Each option of each fork carries its measured
``output_effect`` (`rank_effects`); runs that depart on a policy or narrative
fork are listed under ``unranked``, never ordered with the paths. The theory declares how a run is read
(`Theory.ranking`); this module is theory-agnostic. A tier a run did not publish
is None and listed under `missing`; it sorts after every known value and is
never filled in.

Tier 4 is each path's own-row chi-squared. Beside it every row shows
`chi2_common` over the rows all computed paths scored, and `rows_lost` against
the selected path; `changes` lists what moved since the file at `--out`
(`rank_compare`). Neither changes the order.

Output: `path_ranking.json`, schema `path_ranking/1`
(docs/plan/paths/track_s_selection.md).

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

from metaphysica.testground.rank_compare import (ALIGNMENT_KEYS,
                                                 CHANGE_KEYS, alignment,
                                                 changes_between,
                                                 nogo_paths)
from metaphysica.testground.results.path_ids import context_for
from metaphysica.testground.sweep.selections import sweep_forks
from metaphysica.testground.rank_effects import (option_effects,
                                                 off_path_reason,
                                                 validate_effects)
from metaphysica.testground.results.run_records import DONE_STATUSES, read_run
from metaphysica.testground.theory import RunReading, Theory

__all__ = ["SCHEMA", "RULE", "REASONABLE_RULE", "REASONABLE_DELTA_CHI2",
           "RankEntry", "rank_entries", "load_entries", "validate_ranking",
           "add_parsers", "cmd_rank"]

SCHEMA = "path_ranking/1"
RULE = "lexicographic: consistent, ladder_failed, gates_failed, chi2"
#: A path is reasonable when it is consistent, fails no more ladder checks than
#: the selected path, and its chi-squared exceeds the selected path's by no more
#: than this.
REASONABLE_DELTA_CHI2 = 4.0
REASONABLE_RULE = ("consistent, ladder_failed <= selected, delta_chi2 <= %g"
                   % REASONABLE_DELTA_CHI2)
_ROW_KEYS = ("path_id", "selection", "rank", "consistent", "ladder_failed",
             "ladder_total", "gates_failed", "gates_applicable", "chi2", "dof",
             "delta_chi2", "reasonable", "missing") + ALIGNMENT_KEYS


@dataclass(frozen=True)
class RankEntry:
    path_id: str
    selection: Mapping[str, str]
    reading: RunReading
    #: ids of the run's scored rows that have their own id; None = unreadable.
    row_ids: Optional[Tuple[str, ...]] = None
    #: scored rows whose id is only their list index (never matched).
    rows_unkeyed: int = 0
    #: the sigma of each of ``row_ids``, in the same order.
    row_sigmas: Tuple[float, ...] = ()
    #: all rows the run reported, scored or not; None = unreadable.
    rows_total: Optional[int] = None

    def __post_init__(self) -> None:
        if len(self.row_sigmas) != len(self.row_ids or ()):
            raise ValueError("%s: %d row ids but %d sigmas" % (
                self.path_id, len(self.row_ids or ()), len(self.row_sigmas)))


def _sort_key(r: RunReading) -> Tuple[float, float, float, float]:
    """Smaller is better; an unknown tier sorts after every known value."""
    inf = math.inf
    return (0.0 if r.consistent else (1.0 if r.consistent is False else 2.0),
            inf if r.ladder_failed is None else r.ladder_failed,
            inf if r.gates_failed is None else r.gates_failed,
            inf if r.chi2 is None else r.chi2)


def _delta(chi2: Optional[float], base: Optional[float]) -> Optional[float]:
    return None if chi2 is None or base is None else round(chi2 - base, 9)


def _reasonable(r: RunReading, delta: Optional[float],
                chosen: RunReading) -> bool:
    if r.consistent is not True:
        return False
    if r.ladder_failed is None or chosen.ladder_failed is None:
        return False
    return (r.ladder_failed <= chosen.ladder_failed and delta is not None
            and delta <= REASONABLE_DELTA_CHI2)


def _row(e: RankEntry, rank: int, chosen: RunReading) -> Dict[str, Any]:
    r = e.reading
    delta = _delta(r.chi2, chosen.chi2)
    return {"path_id": e.path_id, "selection": dict(e.selection), "rank": rank,
            "consistent": r.consistent, "ladder_failed": r.ladder_failed,
            "ladder_total": r.ladder_total, "gates_failed": r.gates_failed,
            "gates_applicable": r.gates_applicable, "chi2": r.chi2,
            "dof": r.dof, "delta_chi2": delta,
            "reasonable": _reasonable(r, delta, chosen),
            "missing": sorted(r.missing)}


NO_CONSISTENT_PATH = ("no consistent path: every ranked path fails the "
                      "consistency check, so the selected path is the adopted "
                      "ruling, not a ranking result")


def _verdict(rows: Sequence[Mapping[str, Any]]) -> str:
    n = sum(1 for r in rows if r["consistent"] is True)
    return NO_CONSISTENT_PATH if n == 0 else "%d consistent path(s)" % n


def rank_entries(entries: Sequence[RankEntry], selected: str,
                 forks: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    """The ranking document; ``selected`` is the path id the build adopts now.

    ``forks`` (fork id -> Fork) gives every option its measured output effect
    and keeps runs that depart on a non-physics fork out of the order.
    """
    forks = forks or {}
    by_id = {e.path_id: e for e in entries}
    if len(by_id) != len(entries):
        raise ValueError("duplicate path ids in the runs to rank")
    if selected not in by_id:
        raise ValueError("the selected path %r is not among the %d finished "
                         "runs" % (selected, len(entries)))
    reasons = {e.path_id: off_path_reason(e.selection, forks) for e in entries}
    if reasons[selected]:
        raise ValueError("the selected path %r %s" % (selected, reasons[selected]))
    chosen = by_id[selected].reading
    ranked = [e for e in entries if not reasons[e.path_id]]
    ordered = sorted(ranked, key=lambda e: (_sort_key(e.reading), e.path_id))
    beside = alignment(entries, selected)
    rows: List[Dict[str, Any]] = []
    for i, e in enumerate(ordered):
        tied = i > 0 and _sort_key(e.reading) == _sort_key(ordered[i - 1].reading)
        row = _row(e, rows[-1]["rank"] if tied else i + 1, chosen)
        rows.append({**row, **beside[e.path_id]})
    unranked = [{"path_id": e.path_id, "selection": dict(e.selection),
                 "reason": reasons[e.path_id]}
                for e in sorted(entries, key=lambda e: e.path_id)
                if reasons[e.path_id]]
    not_evaluated = [r["path_id"] for r in rows if r["missing"]]
    return {"schema": SCHEMA, "rule": RULE, "reasonable_rule": REASONABLE_RULE,
            "searched": len(rows), "selected": selected,
            "verdict": _verdict(rows),
            "n_not_evaluated": len(not_evaluated), "not_evaluated": not_evaluated,
            "rows": rows, "unranked": unranked, "changes": [],
            "option_effects": option_effects(entries, selected, forks)}


def validate_ranking(doc: Mapping[str, Any]) -> List[str]:
    """Problems against the contract; an empty list means it validates."""
    bad: List[str] = []
    if doc.get("schema") != SCHEMA:
        bad.append("schema is not %s" % SCHEMA)
    for key in ("rule", "reasonable_rule", "selected", "verdict"):
        if not isinstance(doc.get(key), str):
            bad.append("%s is not a string" % key)
    rows = doc.get("rows")
    if not isinstance(rows, list):
        return bad + ["rows is not a list"]
    if doc.get("searched") != len(rows):
        bad.append("searched != number of rows")
    ids = [r.get("path_id") for r in rows]
    if len(set(ids)) != len(ids):
        bad.append("duplicate path_id")
    if doc.get("selected") not in ids:
        bad.append("selected is not a row")
    if not isinstance(doc.get("unranked"), list):
        bad.append("unranked is not a list")
    changes = doc.get("changes")
    if not isinstance(changes, list):
        bad.append("changes is not a list")
    elif any(not isinstance(c, dict) or set(c) != set(CHANGE_KEYS)
             for c in changes):
        bad.append("a changes row does not hold %s" % ",".join(CHANGE_KEYS))
    missing = [r.get("path_id") for r in rows if r.get("missing")]
    if doc.get("not_evaluated") != missing or doc.get("n_not_evaluated") != len(missing):
        bad.append("not_evaluated does not list the rows with missing parts")
    bad += validate_effects(doc.get("option_effects"))
    for r in rows:
        absent = [k for k in _ROW_KEYS if k not in r]
        if absent:
            bad.append("%s lacks %s" % (r.get("path_id"), ",".join(absent)))
    return bad


# ----------------------------------------------------------------- loading


def _finished(root: Path) -> Optional[Dict[str, Any]]:
    """The run's stamp when it finished with rows, else None."""
    run = read_run(root)
    return run[0] if run and run[1].get("status") in DONE_STATUSES else None


def _scored_rows(theory: Theory, root: Path) -> Dict[str, Any]:
    """The row fields of a `RankEntry`; empty when the run has no readable rows.

    A readable report that is malformed (ValueError) raises.
    """
    if theory.anchors is None:
        return {}
    try:
        rows = theory.anchors.scored_rows(root)
    except OSError:
        return {}
    scored = [(str(i), r) for i, r in enumerate(rows) if r.sigma is not None]
    keyed = [r for i, r in scored if r.id != i]
    return {"row_ids": tuple(r.id for r in keyed),
            "row_sigmas": tuple(float(r.sigma) for r in keyed),
            "rows_unkeyed": len(scored) - len(keyed),
            "rows_total": len(rows)}


def load_entries(theory: Theory, fp_dir: Path) -> List[RankEntry]:
    """Read every finished run under ``<runs>/<theory>/<fingerprint>``."""
    if theory.ranking is None:
        raise ValueError("theory %r declares no ranking reader" % theory.id)
    context = context_for(theory.id, sweep_forks(theory),
                          list(theory.switches.constraints()))
    out: List[RankEntry] = []
    for root in sorted(p for p in Path(fp_dir).iterdir() if p.is_dir()):
        stamp = _finished(root)
        if stamp is None:
            continue
        sel = {str(k): str(v) for k, v in stamp["selection"].items()}
        pid = context.id_of(sel)
        out.append(RankEntry(pid, sel, theory.ranking.read(root, sel),
                             **_scored_rows(theory, root)))
    return out


def _fingerprint_dir(theory: Theory, runs_dir: Path,
                     fingerprint: Optional[str]) -> Path:
    base = Path(runs_dir) / theory.id
    dirs = sorted(p.name for p in base.iterdir() if p.is_dir()) \
        if base.is_dir() else []
    if fingerprint:
        if fingerprint not in dirs:
            raise ValueError("no fingerprint %s under %s (have: %s)"
                             % (fingerprint, base, ", ".join(dirs) or "none"))
        return base / fingerprint
    if len(dirs) != 1:
        raise ValueError("%s holds %d fingerprints (%s); choose one with "
                         "--fingerprint" % (base, len(dirs), ", ".join(dirs)))
    return base / dirs[0]


def _selected_id(entries: Sequence[RankEntry]) -> str:
    defaults = [e.path_id for e in entries if not e.selection]
    if len(defaults) != 1:
        raise ValueError("expected one finished default run (empty selection),"
                         " found %d" % len(defaults))
    return defaults[0]


# --------------------------------------------------------------------- CLI


def add_parsers(sub: Any) -> None:
    p = sub.add_parser("rank", help="order finished runs: consistency, "
                                    "ladder, gates, then chi-squared")
    p.add_argument("--theory", help="theory name, or module:ATTRIBUTE")
    p.add_argument("--runs-dir", required=True, help="base directory of runs")
    p.add_argument("--fingerprint", help="engine fingerprint directory to "
                                         "read (needed when there are several)")
    p.add_argument("--out", required=True, help="path_ranking.json to write")


def _previous(out: Path) -> Optional[Mapping[str, Any]]:
    """The ranking about to be overwritten, or None when there is none."""
    if not out.is_file():
        return None
    doc = json.loads(out.read_text(encoding="utf-8"))
    if not isinstance(doc, dict) or doc.get("schema") != SCHEMA:
        raise ValueError("%s is not a %s file; not overwriting it"
                         % (out, SCHEMA))
    return doc


def cmd_rank(args: Any, theory: Theory) -> int:
    fp_dir = _fingerprint_dir(theory, Path(args.runs_dir), args.fingerprint)
    entries = load_entries(theory, fp_dir)
    forks = theory.switches.forks()
    doc = rank_entries(entries, _selected_id(entries), forks=forks)
    out = Path(args.out)
    nogo = nogo_paths(entries, forks, list(theory.switches.constraints()))
    doc["changes"] = changes_between(_previous(out), doc, nogo, forks,
                                     "rank")
    problems = validate_ranking(doc)
    if problems:
        raise ValueError("ranking does not validate: " + "; ".join(problems))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n",
                   encoding="utf-8")
    n_ok = sum(1 for r in doc["rows"] if r["reasonable"])
    chosen = next(r for r in doc["rows"] if r["path_id"] == doc["selected"])
    print("rank: %d paths searched, %d reasonable, selected %s is rank %d "
          "(%s common rows), %d changes; %s"
          % (doc["searched"], n_ok, doc["selected"], chosen["rank"],
             chosen["n_common"], len(doc["changes"]), doc["verdict"]))
    return 0
