"""Does a discrete ansatz freeze a metric-dependent parameter? Measured: no.

RE-MEASURED 2026-12-22. An edge now needs a module that READS the source and
OUTPUTS the target (``row_data_flow``); naming both in one file is not enough.

  * no candidate edge of either mechanism is traced, ``tightening`` is 0 and
    ``demonstrated_freezings`` is empty.

Under the co-mention rule the same tree gave 32 DISCRETE_CHOICE edges and as
many anchor ones. The DISCRETE_CHOICE pairs were read one by one: no value of
a target uses its source. The shared files define rows
(geometric_anchors.py), quote them (conclusions.py, results.py,
observables.py) or map them to names (generate_js_constants.py). The anchor
edges of the earlier pins below were of the same kind.

The rows calibrated on a path that is not in force (OFF_PATH_CALIBRATED) and
the rows fitted with no data (NON_GEOMETRIC_CALIBRATED) are layers of their
own and are in none of the counts above; tests/test_closure_ledger.py pins
them by name.

History of the pins (both directions of the transient were measured):

2026-09-22, b3_seed adoption. ``cosmology.wa_thawing`` used to be REMOVED by
free_set's own check -- it matched -4/sqrt(b_3) exactly at b_3 = 24 -- and
against an artifact that still carried b_3 = 24 it survived as a 39th free
row, classified METRIC_DEPENDENT. The continuous count was then 23 (8 + 13 +
2), up from 22, and 29 candidate edges were traced where 20 were before. Two
of them were DISCRETE_CHOICE -> METRIC_DEPENDENT, from
``algebra.freudenthal_quartic`` and ``yukawa.best_scaling``, both pointing at
``cosmology.wa_thawing``. The single module they shared was
``simulations/core/free_set.py``, the free-set BOOKKEEPING module, which names
those rows in its removal checks: the ledger listing its own candidates, not
a physics module computing a modulus from a discrete choice. The other 27
edges ran from EXPERIMENTAL anchors (25 to METRIC_DEPENDENT, 2 to
FLUX_DEPENDENT).

2026-09-27, artifact rebuilt on the adopted seed. wa_thawing left the free
set again: the count returned to 22 (7 + 13 + 2), the two ansatz edges went
with their target, and 20 anchor edges remained.

2026-10-26. ``cosmology.eta_baryon_geometric`` became CALIBRATED under D-015
and is METRIC_DEPENDENT: 23 (8 + 13 + 2) and 23 anchor edges.

A measured null is worth as much as a reduction, and this one comes with the
condition that would change it.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

import pytest

from metaphysica.simulations.core import ansatz_dependency_graph as adg


def test_the_layers_are_read_live_not_tabulated():
    rows = adg.rows_by_layer()
    assert rows.get("METRIC_DEPENDENT")
    assert rows.get("DISCRETE_CHOICE")
    assert rows.get("EXPERIMENTAL")
    assert "UNCLASSIFIED" not in rows, (
        "an unclassified row has appeared, so the graph's source and target "
        "sets no longer cover the free set"
    )


def test_the_continuous_count_is_twenty_four():
    """MEASURED 2026-11-11 (PT-02): 24 = 9 + 13 + 2, and 22 non-knobs.

    History. HEALED 2026-09-27, exactly as the transient predicted: 23 -> 22.

    That 23 was a TRANSIENT of a half-built tree. cosmology.wa_thawing
    stopped being removable when -4/sqrt(b_3) was checked against a
    pre-adoption artifact still carrying b_3 = 24 while the fork said 43,
    so it survived into the free set and pushed METRIC_DEPENDENT to 8.
    Once the artifact was rebuilt on the adopted seed the identity
    reproduces again, the row is removed, the layer returns to 7, and the
    two DISCRETE_CHOICE -> METRIC_DEPENDENT bookkeeping co-occurrences
    that rode on it disappear with it (see the edge test below).

    Both directions were recorded when the transient was first pinned, so
    this is the predicted return rather than a new measurement.
    """
    # 2026-10-26, 22 -> 23: cosmology.eta_baryon_geometric became CALIBRATED
    # under D-015 (2026-10-01) and is METRIC_DEPENDENT; this pin was not moved
    # then. n_non_knobs 16 -> 17: +2 when gauge.qcd_cycle_type and gauge.weak_cycle_type became ANSATZ (C4),
    # -1 when algebra.freudenthal_quartic verified under its true identity
    # (81/4)(b_3/27)^4 and left the free set (free_set.py).
    #
    # 2026-11-11 (PT-02), 23 -> 24 and n_non_knobs 17 -> 22. Measured with
    # adg.dependency_report() on the source tree at c595db1, values from the
    # fast build of 249f362 (METAPHYSICA_OUT set to that build). Cause: 7af0d85,
    # 38a9339 and 6bad1bd relabelled rows of PM/algebra, portals and
    # consciousness CALIBRATED or ANSATZ, so they entered the free set, and
    # closure_ledger classifies each since PT-01 (66a3a55) and PT-03 (bed94cc).
    #   METRIC_DEPENDENT 8 -> 9: algebra.gaugino_racetrack_T_min (CALIBRATED),
    #     by the racetrack rule of closure_ledger. It stays a row of its own;
    #     it is a probable duplicate of cosmology.racetrack_Re_T, for wave B.
    #   FLAVOUR 13 -> 13: algebra.gaugino_lambda_eff is OFF_PATH_CALIBRATED
    #     since PT-03, not FLAVOUR.
    #   n_non_knobs 17 -> 22 = 13 DISCRETE_CHOICE + 9 EXPERIMENTAL: five ANSATZ
    #     rows joined DISCRETE_CHOICE (algebra.e7_alp_mass_gev,
    #     algebra.e7_alpha_leak, algebra.e8_portal_coupling,
    #     consciousness.dice_branches, consciousness.dice_entropy).
    # The OFF_PATH_CALIBRATED and NON_GEOMETRIC_CALIBRATED rows are in neither
    # number: a quantity calibrated on another path is not counted on this one.
    #
    # 2026-12-22, n_non_knobs 22 -> 34 = 23 DISCRETE_CHOICE + 11 EXPERIMENTAL:
    # the label corrections of 69bca7b, 68da26f, 77f7c2b, 1065088, 1c43e95,
    # ca6e7af and 3f51117, less the duplicates of ee92214, plus Lambda_obs
    # (ab42081). The continuous count is 24 again: ee92214 counts
    # electromagnetic.alpha_inv once with geometry.alpha_inverse.
    report = adg.dependency_report()
    assert report["continuous_count"] == 24
    assert report["continuous_breakdown"] == {
        "METRIC_DEPENDENT": 9, "FLAVOUR": 13, "FLUX_DEPENDENT": 2}
    assert report["n_non_knobs"] == 34


def test_row_names_are_matched_whole():
    """`geometry.theta_1` must not match `geometry.theta_13`.

    A prefix match would invent edges, and inventing edges in a module whose
    output is a null result would turn the null into a false positive.
    """
    texts = {"a.py": "geometry.theta_13 = 8.54",
             "b.py": "geometry.theta_1 = 1.0"}
    assert adg.modules_mentioning("geometry.theta_13", texts) == ["a.py"]
    assert adg.modules_mentioning("geometry.theta_1", texts) == ["b.py"]


def test_the_tracer_finds_co_occurrence_when_it_is_there():
    """The detector must be able to report an edge, or the null is empty."""
    texts = {"m.py": "yukawa.best_scaling and cosmology.racetrack_Re_T"}
    assert adg.modules_mentioning("yukawa.best_scaling", texts) == ["m.py"]
    assert adg.modules_mentioning("cosmology.racetrack_Re_T", texts) == ["m.py"]


def test_every_row_is_mentioned_somewhere_in_the_tree():
    """A row no module mentions cannot be traced, so it must be reported."""
    graph = adg.candidate_edges()
    assert graph["rows_no_module_mentions"] == [], (
        "these free-set rows appear in no module, so no edge involving them "
        "could ever be traced: %s" % graph["rows_no_module_mentions"]
    )


def test_no_discrete_ansatz_reaches_a_metric_dependent_row():
    """The measured null, and the headline of this file.

    MEASURED 2026-11-11 (PT-02): no candidate edge, from 13 DISCRETE_CHOICE
    rows to 9 METRIC_DEPENDENT rows. Any edge fails here and gets the reading
    it is owed; one whose shared module is not the free-set bookkeeping
    module fails a second time.

    History. On 2026-09-22 (b3_seed adoption) exactly two candidate edges
    existed, both into cosmology.wa_thawing, both sharing only
    simulations/core/free_set.py -- the free-set bookkeeping module, whose
    removal checks name the discrete rows and the metric row a few lines
    apart. They went on 2026-09-27 with their target (comment below).
    """
    report = adg.dependency_report()
    edges = report["ansatz_to_metric_edges"]
    # 2026-11-11 (PT-02): the pinned set stays EMPTY, re-measured on the
    # source tree at c595db1 with the values of the fast build of 249f362.
    # Five rows joined DISCRETE_CHOICE (algebra.e7_alp_mass_gev,
    # algebra.e7_alpha_leak, algebra.e8_portal_coupling,
    # consciousness.dice_branches, consciousness.dice_entropy) and one joined
    # METRIC_DEPENDENT (algebra.gaugino_racetrack_T_min); no module names one
    # of the 13 sources together with one of the 9 targets.
    # HEALED 2026-09-27, and the reading the old message demanded is this:
    # both candidate edges pointed INTO cosmology.wa_thawing, and that row
    # left the free set when the artifact was rebuilt on the adopted seed
    # (its -4/sqrt(b_3) identity reproduces again). With the target gone the
    # co-occurrences are gone, so the honest count is ZERO -- and the null
    # is stronger than the two it replaces: there is now no candidate edge
    # from a discrete ansatz to a metric row at all, which was the original
    # question this module was built to answer.
    assert {(e["source"], e["target"]) for e in edges} == set(), (
        "a DISCRETE_CHOICE -> METRIC_DEPENDENT candidate edge reappeared: "
        "%s. That is a claim that choosing an ansatz freezes a metric "
        "parameter, and it needs a reading rather than a passing test."
        % edges
    )
    for edge in edges:
        assert edge["shared_modules"] == ["simulations/core/free_set.py"], (
            "%s -> %s is now co-read in %s, which is not the free-set "
            "ledger; a discrete ansatz sharing a COMPUTING module with a "
            "modulus is the candidate tightening this file exists to catch"
            % (edge["source"], edge["target"], edge["shared_modules"])
        )
        assert edge["strength"] == "CANDIDATE"
    assert report["metric_rows_with_a_candidate_ansatz_edge"] == [], (
        "a metric row acquired a candidate ansatz edge: %s. The measured "
        "state since the seed-consistent rebuild is NONE."
        % report["metric_rows_with_a_candidate_ansatz_edge"]
    )
    assert report["demonstrated_freezings"] == []
    assert report["tightening"] == 0


_ROOT_MODULE = """
_OUTPUT_PARAMS = ["geometry.n_s", "cosmology.racetrack_Re_T"]
QUOTED = [("Re(T)", "cosmology.racetrack_Re_T"), ("n_s", "geometry.n_s")]
"""

_COMPUTING_MODULE = """
def run(registry):
    n_s = registry.get_param("geometry.n_s")
    return {"cosmology.racetrack_Re_T": 2 * n_s}
"""


def test_defining_or_quoting_two_rows_is_not_an_edge():
    texts = {"root.py": _ROOT_MODULE}
    assert adg.modules_linking(
        "geometry.n_s", "cosmology.racetrack_Re_T", texts) == []


def test_reading_one_row_and_outputting_another_is_an_edge():
    """The control: the detector must report a dependency that is there."""
    texts = {"root.py": _ROOT_MODULE, "run.py": _COMPUTING_MODULE}
    assert adg.modules_linking(
        "geometry.n_s", "cosmology.racetrack_Re_T", texts) == ["run.py"]
    edges = adg.candidate_edges(texts)["edges"]
    assert [(e["source"], e["target"], e["shared_modules"])
            for e in edges] == [
        ("geometry.n_s", "cosmology.racetrack_Re_T", ["run.py"])]


def test_a_real_dependency_in_the_tree_is_found():
    """eta_baryon is computed from the registered Re(T); neither is a source
    row, so this is asked of the linker directly."""
    texts = adg._source_texts()
    assert adg.modules_linking(
        "cosmology.racetrack_Re_T", "cosmology.eta_baryon_geometric",
        texts) == ["simulations/PM/cosmology/baryon_asymmetry.py"]


def test_the_blind_spots_are_published_with_the_null():
    """An empty graph over rows the reading cannot see is not independence.

    MEASURED 2026-12-22. The three targets below have no output site the
    reading recognises; the verdict must carry the counts.
    """
    report = adg.dependency_report()
    blind = report["graph"]["blind_spots"]
    assert blind["targets_with_no_visible_output"] == [
        "as_weight", "geometry.alpha_R_squared_phenom",
        "geometry.alpha_T_phenomenological"]
    unread = blind["sources_with_no_visible_read"]
    assert "geometry.n_s" in unread and "geometry.H0_early" not in unread
    assert "not proof of independence" in report["verdict"]
    assert "%d of the %d non-knob rows" % (
        len(unread), report["n_non_knobs"]) in report["verdict"]


def test_every_edge_comes_from_an_anchor():
    """MEASURED 2026-12-22: no edge of either mechanism.

    History. The earlier pins (20, then 23 anchor edges) counted modules that
    only named both rows. An empty graph is checked against a broken tracer by
    the two control tests above.
    """
    graph = adg.candidate_edges()
    found = [(e["mechanism"], e["source"], e["target"]) for e in graph["edges"]]
    assert found == [], (
        "a module now reads a non-knob and outputs a modulus or coupling; "
        "read it before pinning it: %s" % found
    )


def test_an_anchor_edge_is_not_counted_as_a_tightening():
    report = adg.dependency_report()
    assert "FIT" in report["the_anchor_edges_are_not_good_news"]
    assert report["tightening"] == 0


def test_the_two_mechanisms_are_kept_distinguishable():
    """Flux freezing and ansatz freezing are different edges into the same rows.

    The METRIC_DEPENDENT rows: 7 when this was written, 9 as measured on
    2026-11-11 (PT-02; see test_the_continuous_count_is_twenty_four).
    """
    report = adg.dependency_report()
    assert "flux" in report["kept_distinct_from_flux"].lower()
    mechanisms = {e["mechanism"] for e in report["graph"]["edges"]}
    assert mechanisms <= {"DISCRETE_ANSATZ", "EXPERIMENTAL_ANCHOR"}


def test_the_null_states_what_would_overturn_it():
    report = adg.dependency_report()
    assert report["how_this_could_change"], (
        "a null without a falsification condition is not a result"
    )
    assert "variants" in report["how_this_could_change"]


def test_an_edge_is_labelled_a_candidate_and_never_a_dependency():
    graph = adg.candidate_edges()
    assert all(e["strength"] == "CANDIDATE" for e in graph["edges"])
    assert "NECESSARY condition" in graph["edge_meaning"]


def test_the_a4_bar_is_stated():
    report = adg.dependency_report()
    assert "LEDGER ENTRIES" in report["a4_bar"]
    assert "CO-OCCURRENCES" in report["a4_bar"]
