"""The `sweep` and `audit` commands: parsers and handlers.

Handlers raise ValueError for refusals (the CLI maps it to a refusal exit).

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

from metaphysica.testground.audit import to_markdown
from metaphysica.testground.results.path_ids import SweepContext, context_for
from metaphysica.testground.runner.fingerprint import engine_fingerprint
from metaphysica.testground.sweep.auditing import build_report, has_findings
from metaphysica.testground.sweep.execute import check_jobs, run_selections
from metaphysica.testground.sweep.loading import load_runs
from metaphysica.testground.sweep.selections import (BASELINE, canon, sweep_forks, compatible_fn, dedupe,
                                                     constrained_singles, joint_selections, label,
                                                     parse_only, SinglesPlan, sampled_selections,
                                                     single_selections)
from metaphysica.testground.audit import footprints

__all__ = ["EXIT_FINDINGS", "add_parsers", "cmd_sweep", "cmd_audit", "plan"]

EXIT_FINDINGS = 3


def _common(p: argparse.ArgumentParser) -> None:
    p.add_argument("--theory", help="theory name, or module:ATTRIBUTE")
    p.add_argument("--runs-dir", required=True, help="base directory of run roots")
    p.add_argument("--fingerprint-root", action="append", default=[],
                   help="source root hashed into the engine fingerprint (repeatable)")


def add_parsers(sub: Any) -> None:
    p = sub.add_parser("sweep", help="run single deviations, joint sets or a "
                                     "seeded sample, resumably")
    _common(p)
    p.add_argument("--singles", action="store_true",
                   help="every option of every fork, one deviation from the default")
    p.add_argument("--named", action="store_true",
                   help="also run the owner-named paths (theories/<t>/named_paths.json)")
    p.add_argument("--include-refused", action="store_true",
                   help="with --singles: also run, as they are, the singles the "
                        "constraints refuse (labelled no-go downstream)")
    p.add_argument("--only", nargs="+", metavar="FORK[=OPT]",
                   help="restrict --singles to these forks or options")
    p.add_argument("--joint", type=int, metavar="K",
                   help="overlapping option sets of size 2..K (K <= 3) from finished singles")
    p.add_argument("--sample", type=int, metavar="N", help="N seeded random full paths")
    p.add_argument("--seed", type=int, default=0, help="sample seed (default 0)")
    p.add_argument("--dry-run", action="store_true", help="print the ids; run nothing")
    p.add_argument("--jobs", type=int, default=1, help="parallel runs (default 1)")
    p.add_argument("--timeout", type=float, help="per-stage timeout, seconds")
    p = sub.add_parser("audit", help="classes, no-ops, interactions, reads and "
                                     "failures over a runs directory")
    _common(p)
    p.add_argument("--out", help="write the JSON report here")
    p.add_argument("--md", help="write the markdown report here")
    p.add_argument("--k", type=int, default=3, help="largest interaction set (2..3)")


def _fingerprint(args: argparse.Namespace) -> str:
    return engine_fingerprint([Path(p) for p in args.fingerprint_root])


def _joint(theory: Any, args: argparse.Namespace, fingerprint: str) -> List[Dict[str, str]]:
    forks = sweep_forks(theory)
    loaded = load_runs(Path(args.runs_dir), theory.id, fingerprint)
    usable = {r.id: r for r in loaded.runs.values() if r.rows is not None}
    if BASELINE not in usable:
        raise ValueError("--joint needs finished single runs (including the "
                         "default) in %s; run --singles first" % args.runs_dir)
    base = usable[BASELINE].rows
    singles = {}
    for sel in single_selections(forks):
        run = usable.get(label(sel))
        if run is not None:
            singles.update({next(iter(sel.items())): run.rows})
    return joint_selections(forks, footprints(base, singles), args.joint,
                            compatible_fn(theory))


def plan_notes(theory: Any, args: argparse.Namespace, fingerprint: str
               ) -> Tuple[List[Dict[str, str]], SinglesPlan]:
    """The deviation selections requested, and the singles' repairs and refusals."""
    forks = sweep_forks(theory)
    if not (args.singles or args.joint or args.sample or args.named):
        raise ValueError("choose at least one of --singles, --joint K, --sample N, "
                         "--named")
    if args.include_refused and not args.singles:
        raise ValueError("--include-refused needs --singles")
    sels: List[Dict[str, str]] = []
    notes = SinglesPlan()
    if args.singles:
        singles = single_selections(forks, parse_only(args.only, forks))
        notes = constrained_singles(forks, singles,
                                    list(theory.switches.constraints()))
        sels += notes.selections
        if args.include_refused:
            sels += _refused(singles, notes)
    if args.named:
        sels += _named(theory, forks)
    if args.joint:
        sels += _joint(theory, args, fingerprint)
    if args.sample:
        sels += sampled_selections(forks, args.sample, args.seed, compatible_fn(theory))
    return dedupe(forks, sels), notes


def _refused(singles: List[Dict[str, str]], notes: SinglesPlan
             ) -> List[Dict[str, str]]:
    names = {name for name, _ in notes.refused}
    return [s for s in singles if label(s) in names]


def _context(theory: Any) -> SweepContext:
    return context_for(theory.id, sweep_forks(theory),
                       list(theory.switches.constraints()))


def _named(theory: Any, forks: Dict[str, Any]) -> List[Dict[str, str]]:
    named = _context(theory).named
    print("named: %d owner-named paths" % len(named))
    return [canon(forks, sel) for sel in named.values()]


def plan(theory: Any, args: argparse.Namespace, fingerprint: str) -> List[Dict[str, str]]:
    """The deviation selections requested (the default run is added by the caller)."""
    return plan_notes(theory, args, fingerprint)[0]


def _print_notes(notes: SinglesPlan) -> None:
    for rid, why in sorted(notes.repaired.items()):
        print("repaired: %s  <- %s" % (rid, why))
    for opt, why in notes.refused:
        print("refused: %s -- %s" % (opt, why))


def _listing(context: SweepContext, sels: List[Dict[str, str]],
             notes: SinglesPlan) -> List[str]:
    """One line per run: its path id, then why it is not a plain single."""
    refused = {name for name, _ in notes.refused}
    lines = []
    for sel in [{}] + sels:
        pid = context.id_of(sel)
        requested = context.requested_for(sel)
        if requested:
            lines.append("%s  [repair of %s, runs %s]"
                         % (pid, label(requested), label(sel)))
        elif label(sel) in refused:
            lines.append("%s  [refused single, run as it is]" % pid)
        elif pid.startswith(("c_", "x_")):
            lines.append("%s  [%s]" % (pid, label(sel)))
        else:
            lines.append(pid)
    return lines


def cmd_sweep(args: argparse.Namespace, theory: Any) -> int:
    check_jobs(theory, args.jobs)
    fingerprint = _fingerprint(args)
    sels, notes = plan_notes(theory, args, fingerprint)
    _print_notes(notes)
    if args.dry_run:
        lines = _listing(_context(theory), sels, notes)
        print("\n".join(lines))
        print("%d selections (including the default run); nothing run" % len(lines))
        return 0
    return _run(theory, args, sels, fingerprint)


def _run(theory: Any, args: argparse.Namespace, sels: List[Dict[str, str]],
         fingerprint: str) -> int:
    results = run_selections(theory, [{}] + sels, args.runs_dir, fingerprint,
                             jobs=args.jobs, timeout=args.timeout)
    reused = sum(1 for r in results if getattr(r.value, "cached", False))
    partial = [r for r in results if r.status == "COMPLETED_WITH_FAILURES"]
    bad = [r for r in results if r.status not in ("COMPLETED",
                                                  "COMPLETED_WITH_FAILURES")]
    print("%d selections: %d run, %d reused, %d completed with failed steps, "
          "%d not completed"
          % (len(results), len(results) - reused, reused, len(partial), len(bad)))
    return 0


def _write(path: str, text: str) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(text, encoding="utf-8")


def cmd_audit(args: argparse.Namespace, theory: Any) -> int:
    fingerprint = _fingerprint(args)
    loaded = load_runs(Path(args.runs_dir), theory.id, fingerprint)
    if loaded.stale:
        print("skipped stale fingerprints: %s" % ", ".join(sorted(loaded.stale)))
    report = build_report(theory, loaded, k_max=args.k)
    if args.out:
        _write(args.out, json.dumps(report, indent=2, sort_keys=True) + "\n")
    if args.md:
        _write(args.md, to_markdown(report))
    print("audit: %d runs, %d classes, %d no-op options, %d non-additive runs, "
          "%d closed-gate reads" % (report["runs"], len(report["classes"]),
                                    len(report["no_op_options"]), len(report["mismatches"]),
                                    len(report["closed_gate_reads"])))
    return EXIT_FINDINGS if has_findings(report) else 0
