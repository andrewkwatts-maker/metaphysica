"""The parameter ledger classes NOT_EVALUABLE and never scores such a row.

CI's "Parameter ledger" step raised ``UnknownLabel: no class for status label
'NOT_EVALUABLE'``. The two writers give different empty values: the statistics
rows keep the not-available text, the canonical entries carry None.
"""
import pytest

from metaphysica.generators import parameter_ledger as pl
from metaphysica.generators.generate_statistics import NOT_AVAILABLE, _registered
from metaphysica.simulations.core.canonical_values import _unevaluated

WRITERS = {"statistics": _registered(NOT_AVAILABLE),
           "canonical": _unevaluated("x", "no artifact")}


def test_not_evaluable_is_a_convention():
    assert pl.label_class("NOT_EVALUABLE") == pl.CONVENTION


@pytest.mark.parametrize("writer", sorted(WRITERS))
@pytest.mark.parametrize("verdict", ["PASS", "MARGINAL", "TENSION", "FAIL",
                                     pl.CALIBRATION_CHECK])
def test_not_evaluable_row_is_never_scored(writer, verdict):
    row = dict(WRITERS[writer], experimental_value=1.5, experimental_source="datum",
               validation_status=verdict)
    ledger = pl.build_ledger({"a.row": row}, {}, {"rows": []}, {})
    out = ledger["rows"]["a.row"]
    assert out["class"] == pl.CONVENTION
    assert out["falsifiability"] == {"state": "NOT_OBSERVABLE",
                                     "reason": "convention/bookkeeping"}
    assert out["circular"] == []
    assert ledger["counts"]["by_state"] == {"NOT_OBSERVABLE": 1}
    assert pl.calibration_check_names({"a.row": row}, {}) == []


def test_not_evaluable_leaf_grounds_no_chain():
    assert pl.leaf_class(dict(WRITERS["statistics"])) is None
