"""Every key the path publisher writes is named in docs/plan/paths/contracts.md."""
import ast
from pathlib import Path

import pytest

from metaphysica.testground.graph.ranking import SUMMARY_FIELDS, published_fields
from metaphysica.testground.results import changes, index, patch2
from metaphysica.testground.results.summary import ALIGNMENT

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src" / "metaphysica"
TEXT = (ROOT / "docs" / "plan" / "paths" / "contracts.md").read_text("utf-8")
WRITERS = ("testground/results/index.py", "testground/results/patch2.py",
           "testground/results/summary.py", "testground/results/changes.py",
           "testground/results/publish.py", "theories/pm/results.py",
           "theories/pm/path_compare.py")
# Not published: a key of the ranking document, and the publisher's run records.
READ_ONLY = {"unranked", "dir", "error"}


def written_keys(source):
    """String keys of the dict literals inside functions."""
    functions = [n for n in ast.walk(ast.parse(source))
                 if isinstance(n, ast.FunctionDef)]
    return {k.value for f in functions for d in ast.walk(f)
            if isinstance(d, ast.Dict) for k in d.keys
            if isinstance(k, ast.Constant) and isinstance(k.value, str)}


def unnamed(keys, text=TEXT):
    return sorted(k for k in keys
                  if '"%s"' % k not in text and "`%s`" % k not in text)


@pytest.mark.parametrize("name", WRITERS)
def test_every_written_key_is_in_the_contract(name):
    keys = written_keys((SRC / name).read_text("utf-8"))
    assert keys
    assert unnamed(keys - READ_ONLY) == []


def test_ranking_keys_and_schemas_are_in_the_contract():
    keys = set(published_fields(None, ())("main")) | set(SUMMARY_FIELDS)
    assert unnamed(keys | set(ALIGNMENT)) == []
    assert unnamed({index.SCHEMA, patch2.SCHEMA, changes.SCHEMA,
                    patch2.DIFFERS, changes.AUDIT}) == []


def test_an_undocumented_key_is_found():
    keys = written_keys("def f():\n    return {'not_a_contract_key': 1}\n")
    assert unnamed(keys) == ["not_a_contract_key"]
