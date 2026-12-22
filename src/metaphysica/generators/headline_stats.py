"""One source for the site's headline statistics.

Reads ``statistical_rigor_report.json`` and ``GATES_CERTIFICATES.json`` and
returns chi2, rows, dof, p, verdict and the gate tally (``pre_rigor_headline``
reads the certificates only and marks the fit keys not available). Every page binding
(index, certificates, sections, parameters, falsification, appendix F) reads
the values this emits; none may carry a fallback literal.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from metaphysica.generators.generate_improvement_scorecard import (
    AXIOM, _bucket_certificate)

#: Shown when an artifact lacks a value; the build log carries the reason.
NOT_AVAILABLE = "not available in this build"
NOT_APPLICABLE_STATUS = "NOT_APPLICABLE"


def _read(path: Path) -> Dict[str, Any]:
    """Load a JSON artifact, failing early with the missing path."""
    if not path.exists():
        raise FileNotFoundError(f"headline_stats: missing artifact {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def tally_gates(certs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Count gates, executed and declarative apart, skipping not-applicable ones.

    ``locked`` and ``open`` count only gates with an executed evaluation. A
    gate that never ran, whatever its declarative status says, is ``not_run``.
    """
    ids: Dict[str, List[str]] = {"locked": [], "open": [], "axiom": [],
                                 "other": [], "not_run": []}
    n_pass = n_fail = n_exec_axiom = 0
    for cert in certs:
        ev = str(cert.get("evaluation_status") or "").upper()
        if ev == NOT_APPLICABLE_STATUS:
            continue
        bucket = _bucket_certificate(cert)
        executed = ev.startswith("COMPUTED")
        if not executed and bucket in ("locked", "open"):
            bucket = "not_run"
        ids[bucket].append(str(cert.get("gate_id")))
        n_pass += ev == "COMPUTED_PASS"
        n_fail += ev == "COMPUTED_FAIL"
        n_exec_axiom += executed and bucket == "axiom"
    total = sum(len(v) for v in ids.values())
    n_testable = total - len(ids["axiom"])
    return {
        "total": total, "locked": len(ids["locked"]), "open": len(ids["open"]),
        "not_run": len(ids["not_run"]), "other": len(ids["other"]),
        "axiom": len(ids["axiom"]), "testable": n_testable,
        "locked_ids": ids["locked"], "open_ids": ids["open"],
        "computed_pass": n_pass, "computed_fail": n_fail,
        "executed_axiom": n_exec_axiom,
        "declarative": n_testable - (n_pass + n_fail - n_exec_axiom),
    }


def gate_formula(g: Dict[str, Any]) -> str:
    """The gate arithmetic as text, every number taken from the tally ``g``.

    testable = total - axiom; executed testable = executed pass + executed
    fail - executed axiom; declarative = testable - executed testable.
    """
    executed = g["computed_pass"] + g["computed_fail"] - g["executed_axiom"]
    return (f"testable = total - axiom = {g['total']} - {g['axiom']} = "
            f"{g['testable']}; executed = executed_pass + executed_fail - "
            f"executed_axiom = {g['computed_pass']} + {g['computed_fail']} - "
            f"{g['executed_axiom']} = {executed}; declarative = testable - "
            f"executed = {g['testable']} - {executed} = {g['declarative']}")


def gate_summary(certs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """The one gate summary: counts from the gate registry and their formula text.

    ``formula`` is built by ``gate_formula`` from the same tally, so the text
    quotes the counts this summary publishes.
    """
    g = tally_gates(certs)
    return {"total": g["total"], "axiom": g["axiom"], "testable": g["testable"],
            "executed_pass": g["computed_pass"], "executed_fail": g["computed_fail"],
            "declarative": g["declarative"], "open": g["open"],
            "formula": gate_formula(g)}


def _fit(rigor: Dict[str, Any]) -> Dict[str, Any]:
    """Pull the global-fit numbers from the rigor report; a missing key raises.

    ``rows`` is N, the number of scored predictions the chi-squared is over;
    ``dof`` and ``dof_is_ansatz`` are ``summary.dof`` and
    ``summary.dof_is_ansatz``, and a ``summary.dof`` that differs from N
    raises. ``p_value`` is ``summary.p_value_n_dof``, the row-count p-value
    the verdict ``summary.status`` is taken from. The EDOF ansatz is not read.
    """
    rows = rigor["chi_squared_from_rows"]["all_scoring_rows"]
    summary = rigor["summary"]
    if summary["dof"] != rows["n"]:
        raise ValueError(
            f"rigor report summary.dof = {summary['dof']} differs from the "
            f"all_scoring_rows count n = {rows['n']} the p-value is over")
    return {
        "chi_squared": rows["chi_squared"], "rows": rows["n"],
        "dof": summary["dof"], "dof_is_ansatz": summary["dof_is_ansatz"],
        "p_value": summary["p_value_n_dof"],
        "verdict": summary["status"],
    }


def _formulas_ok(certs_doc: Dict[str, Any]) -> Optional[int]:
    """Formulas-checked-OK count, only if a build artifact records it."""
    value = (certs_doc.get("summary") or {}).get("formulas_checked_ok")
    return int(value) if value is not None else None


#: The keys ``_fit`` reads from the rigor report.
FIT_KEYS = ("chi_squared", "rows", "dof", "dof_is_ansatz", "p_value", "verdict")


def _assemble(fit: Dict[str, Any], certs_doc: Dict[str, Any]) -> Dict[str, Any]:
    """Join the fit numbers with the gate tally of the certificates document."""
    certs = certs_doc.get("certificates") or []
    gates = tally_gates(certs)
    out = {**fit, **{f"gates_{k}": v for k, v in gates.items()
                     if not k.endswith("_ids")},
           "gate_summary": gate_summary(certs),
           "gates_locked_ids": gates["locked_ids"],
           "gates_open_ids": gates["open_ids"],
           "formulas_checked_ok": _formulas_ok(certs_doc)}
    out["missing"] = sorted(k for k, v in out.items() if v is None)
    return out


def headline_statistics(rigor_path: Path, certs_path: Path) -> Dict[str, Any]:
    """Return the single dict every headline binding reads."""
    rigor, certs_doc = _read(Path(rigor_path)), _read(Path(certs_path))
    return _assemble(_fit(rigor), certs_doc)


def pre_rigor_headline(certs_path: Path) -> Dict[str, Any]:
    """Gate counts only, for the statistics pass that runs before the rigor validator.

    Every fit key carries ``NOT_AVAILABLE``. No rigor report is opened, even
    when one is present: before the validator runs, a report on disk belongs
    to a previous build.
    """
    fit = {key: NOT_AVAILABLE for key in FIT_KEYS}
    return _assemble(fit, _read(Path(certs_path)))


def display_value(value: Any) -> Any:
    """Return the value, or the standard 'not available' text when None."""
    return NOT_AVAILABLE if value is None else value


def _headline_dirs() -> List[Path]:
    """The build's output dir when METAPHYSICA_OUT is set, else every candidate."""
    if os.environ.get("METAPHYSICA_OUT"):
        from metaphysica.generators._common import autogen_dir
        return [autogen_dir()]
    from metaphysica.simulations.core.parameter_artifact import candidate_paths
    return [p.parent for p in candidate_paths()]


def find_headline() -> Optional[Dict[str, Any]]:
    """Headline dict from the newest artifact dir holding both sources, or None.

    With ``METAPHYSICA_OUT`` set (a build), only that build's ``autogen_dir()``
    is read, so another checkout's numbers are never published; None until it
    holds both files.
    """
    pairs = [(d / "statistical_rigor_report.json",
              d / "GATES_CERTIFICATES.json") for d in _headline_dirs()]
    found = [(r, c) for r, c in pairs if r.is_file() and c.is_file()]
    if not found:
        return None
    rigor, certs = max(found, key=lambda rc: rc[0].stat().st_mtime)
    return headline_statistics(rigor, certs)


def fmt(value: Any, spec: str = "{}") -> str:
    """Format a headline value, or the standard unavailable text for None."""
    return NOT_AVAILABLE if value is None else spec.format(value)
