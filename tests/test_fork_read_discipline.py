"""A module learns which option is in force only through ``resolve``.

``resolve`` counts the read, and the read audit (P9) calls a path inert when
no step read its forks. A module that looks at the selection any other way
makes that audit wrong. The scan is static, so it covers code no build runs.
"""
import ast
from pathlib import Path

import pytest

import metaphysica

PACKAGE = Path(metaphysica.__file__).parent
SCANNED = ("simulations", "generators", "datasheets", "theories/pm")
OWNER = "simulations/core/variants/"

#: Names of the variants package that show the selection without counting.
UNCOUNTED = {"active_selection", "off_table_selections", "selected_status",
             "is_explicit", "untracked", "_env_selection", "_FORCED"}
ENV_PREFIXES = ("METAPHYSICA_VARIANT_", "METAPHYSICA_SELECTION")

#: (file, name) -> why this uncounted look is not a hidden read.
ALLOWED = {
    ("generators/generate_path_status.py", "active_selection"):
        "lists the whole selection to label the path",
    ("generators/generate_path_status.py", "untracked"):
        "lists the whole selection to label the path",
    ("simulations/PM/geometry/b3_path.py", "is_explicit"):
        "asks whether n_gen_source was chosen; the option comes from resolve",
    ("simulations/PM/paper/appendices/gate_paths.py", "active_selection"):
        "path label; the forks a gate needs are resolved beside it",
    ("simulations/PM/paper/core_text.py", "untracked"):
        "names the departures in the sentence that labels the path",
    ("simulations/core/seed_blindness.py", "METAPHYSICA_VARIANT_B3_SEED"):
        "sets the variable for a child process; does not read it",
    ("theories/pm/__init__.py", "active_selection"):
        "the testground adapter hands the selection over",
    ("theories/pm/results.py", "active_selection"):
        "records the selection beside a run's results",
}


def _from_variants(node):
    return isinstance(node, ast.ImportFrom) and "variants" in (node.module or "")


def _docstrings(tree):
    """Ids of the string nodes that stand alone as statements."""
    return {id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Expr)}


def uncounted_looks(source):
    """Names in *source* that show the selection without a counted read."""
    tree = ast.parse(source)
    skip, found = _docstrings(tree), set()
    for node in ast.walk(tree):
        if _from_variants(node):
            found |= {a.name for a in node.names
                      if a.name in UNCOUNTED or a.name == "_resolve"}
        elif isinstance(node, ast.Attribute) and node.attr in UNCOUNTED:
            found.add(node.attr)
        elif (isinstance(node, ast.Constant) and isinstance(node.value, str)
              and id(node) not in skip
              and node.value.startswith(ENV_PREFIXES)):
            found.add(node.value)
    return found


def _scan():
    for top in SCANNED:
        for path in sorted((PACKAGE / top).rglob("*.py")):
            rel = path.relative_to(PACKAGE).as_posix()
            if not rel.startswith(OWNER):
                for name in uncounted_looks(path.read_text(encoding="utf-8-sig")):
                    yield rel, name


def test_no_module_reads_an_option_except_through_resolve():
    found = set(_scan())
    assert found - set(ALLOWED) == set(), "use variants.resolve"
    assert set(ALLOWED) - found == set(), "delete these ALLOWED entries"


@pytest.mark.parametrize("source", [
    "from metaphysica.simulations.core.variants import active_selection\n"
    "x = active_selection()['b3_seed']",
    "from metaphysica.simulations.core import variants as V\n"
    "x = V.active_selection()['b3_seed']",
    "from metaphysica.simulations.core.variants.selection import _resolve",
    "import os\nx = os.environ.get('METAPHYSICA_VARIANT_B3_SEED')",
])
def test_the_scan_sees_a_direct_read(source):
    assert uncounted_looks(source)


def test_the_scan_accepts_resolve_and_prose():
    assert not uncounted_looks(
        '"""METAPHYSICA_VARIANT_B3_SEED=seed_24 selects the seed."""\n'
        "from metaphysica.simulations.core.variants import resolve\n"
        "x = resolve('b3_seed')")


def test_a_gate_premise_is_a_counted_read():
    from metaphysica.simulations.core import variants as V
    from metaphysica.simulations.PM.paper.appendices import gate_paths
    V.reset_reads()
    assert gate_paths.resolve_selection({}) == V.active_selection()
    assert set(V.reads()) == {"b3_seed"}
