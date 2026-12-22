"""Every literal Parameter status has a ledger class.

A label absent from LABEL_CLASS raises UnknownLabel and halts the whole build,
so this scan reports it by file:line before a build does.
"""
import ast
from collections import Counter
from pathlib import Path

from metaphysica.generators.parameter_ledger import LABEL_CLASS

SIMULATIONS = Path(__file__).resolve().parents[2] / "src/metaphysica/simulations"
#: bridge_axion_ede.py is not run by run_all, so its rows never reach the ledger.
EXEMPT = frozenset({"PM/cosmology/bridge_axion_ede.py"})
#: (file, label) -> count. Not exported as of 2026-12-22 (801 rows checked);
#: the class is reserved for the owner (UNCLASSED_PRESERVED_LABELS).
BASELINE = Counter({
    ("PM/cosmology/dynamical_lambda.py", "PLAUSIBLE"): 4,
    ("PM/cosmology/dynamical_lambda.py", "TARGET"): 2,
    ("PM/field_dynamics/sampler_entropy_dynamics.py", "PLAUSIBLE"): 2,
    ("PM/paper/appendices/appendix_b_methods.py", "COMPUTATIONAL"): 3,
    ("PM/paper/appendices/appendix_c_derivations.py", "VALIDATED"): 1,
    ("PM/paper/appendices/appendix_d_tables.py", "TABULATED"): 4,
})


def unclassed_statuses(source, name):
    """(file, label, line) for each Parameter(status=<literal>) with no class."""
    found = []
    for node in ast.walk(ast.parse(source, filename=name)):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        if getattr(func, "id", getattr(func, "attr", None)) != "Parameter":
            continue
        for kw in node.keywords:
            value = kw.value
            if (kw.arg == "status" and isinstance(value, ast.Constant)
                    and value.value not in LABEL_CLASS):
                found.append((name, value.value, value.lineno))
    return found


def baseline_drift(found, baseline):
    """A line per (file, label) whose count differs from the baseline."""
    counts = Counter((name, label) for name, label, _ in found)
    drift = []
    for key in sorted(set(counts) | set(baseline)):
        if counts[key] != baseline.get(key, 0):
            at = ", ".join("%s:%d" % (name, line) for name, label, line in found
                           if (name, label) == key)
            drift.append("%s %s: %d, baseline %d (%s)" % (
                key + (counts[key], baseline.get(key, 0), at or "none found")))
    return drift


def test_scan_reports_an_unclassed_label_by_line():
    source = 'a = Parameter(status="MEASURED")\nb = x.Parameter(\n    status="INPUT")\n'
    assert unclassed_statuses(source, "m.py") == [("m.py", "INPUT", 3)]


def test_baseline_drift_is_reported_in_both_directions():
    found = [("m.py", "INPUT", 3)]
    assert "m.py:3" in baseline_drift(found, Counter())[0]
    assert baseline_drift([], Counter({("m.py", "INPUT"): 1}))
    assert not baseline_drift(found, Counter({("m.py", "INPUT"): 1}))


def test_unclassed_labels_match_the_baseline():
    found = []
    for path in sorted(SIMULATIONS.rglob("*.py")):
        name = path.relative_to(SIMULATIONS).as_posix()
        if name not in EXEMPT:
            found += unclassed_statuses(path.read_text(encoding="utf-8-sig"), name)
    drift = baseline_drift(found, BASELINE)
    assert not drift, "unclassed status labels changed:\n" + "\n".join(drift)
