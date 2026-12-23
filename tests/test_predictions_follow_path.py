"""Section 6 states the predictions of the selection in force.

FOUND: the section typed the b_3 = 24 results on every path, and numbers this
build does not give: two proton lifetimes (3.9e34 and 8.15e34), mixing angles
"within 0.24 sigma", Delta N_eff 0.08-0.16 where its formula gives 0.32, a
phase of 1e-10 rad where its formula gives 4e8, two vacuum-noise fractions, and
certificates and gates typed as PASS.
"""
import dataclasses
import json
import math
import re
from pathlib import Path

import pytest

from metaphysica.simulations.core.variants import FORKS, forced
from metaphysica.simulations.PM.geometry.b3_path import PATHS
from metaphysica.simulations.PM.geometry.geometry_narration import (
    generation_route)
from metaphysica.simulations.PM.paper import (
    core_text, predictions_aggregator as pa, predictions_text as text,
    results_text)

DEFAULT = FORKS["b3_seed"].default()
CASES = {seed: {"b3_seed": seed} for seed in PATHS}
CASES["all_plus_one"] = {"g2_form_convention": "all_plus_one"}
CASES["mep_11_13"] = {"dark_energy_mechanism": "mep_11_13"}
CASES["b3_live"] = {"dark_energy_betti": "b3_live"}
METHODS = ("get_section_content", "get_formulas",
           "get_output_param_definitions", "get_certificates",
           "get_learning_materials", "validate_self", "get_gate_checks")
SPAN = re.compile(r'data-pm-value="([^"]+)"')
ROW = re.compile(r"CG\.\d+")
BUILD = Path(pa.__file__).resolve().parents[3] / "data" / "parameters.json"
#: Emitted by the abstract module since the tracked snapshot was written.
NEWER = {"dimensions.D_observable"}
RETIRED = ("3.9 × 10³⁴", "8.15 × 10³⁴", "64.2%", "35.6%", "45.75°", "278.4°",
           "0.00–0.24σ", "2.828028", "2.42 ± 0.02", "6.9 × 10⁻⁸", "SO(10) →",
           "SO(3,1) × SO(10)", "3 + 10⁹", "3.06 × 10⁻⁵", "2.118 × 10¹⁶",
           "3.4σ away", "f_a > 10¹² GeV", "(from α<sub>T</sub> = 2.7)")


def _plain(obj):
    return vars(obj) if dataclasses.is_dataclass(obj) else str(obj)


@pytest.fixture(scope="module", params=sorted(CASES))
def case(request):
    with forced(CASES[request.param]):
        sim = pa.PredictionsAggregatorV16()
        parts = {m: json.dumps(getattr(sim, m)(), ensure_ascii=False,
                               default=_plain) for m in METHODS}
        return {"seed": CASES[request.param].get("b3_seed", DEFAULT),
                "name": request.param, "parts": parts,
                "text": "".join(parts.values()),
                "section": parts["get_section_content"],
                "b3": results_text.live_b3(), "chi": results_text.chi_eff(),
                "n_gen": generation_route()["n_gen"],
                "w0": results_text.w0_value(),
                "status": results_text.w0_status(),
                "gates": {g["gate_id"]: g for g in sim.get_gate_checks()}}


def test_w0_is_the_published_one_with_its_status(case):
    assert '["w₀", "%s", "NOT DERIVED; %s"' % (
        case["w0"], case["status"]) in case["section"]
    assert case["w0"] in json.loads(case["section"])["abstract"]


def test_the_generation_count_is_the_live_one(case):
    three = case["n_gen"] == 3
    assert ("this path is EXCLUDED" in case["section"]) is not three
    assert case["gates"]["G17"]["result"] is three


def test_the_normalisation_is_called_chi_eff_only_where_equal(case):
    equal = "it equals χ<sub>eff</sub> on this path" in case["section"]
    assert equal is (case["chi"] == 144)


def test_the_dispersion_coupling_uses_the_live_seed(case):
    eta = math.exp(1 / math.sqrt(6)) / case["b3"]
    assert "η = exp(|T<sub>ω</sub>|)/b₃ = %.3f" % eta in case["section"]


def test_no_retired_number_is_left(case):
    assert [r for r in RETIRED if r in case["text"]] == []


def test_the_seed_24_is_off_path_only_elsewhere(case):
    assert ("off-path seed" in case["text"]) is (case["b3"] != 24)


def test_every_bound_value_and_reference_is_in_the_build(case):
    known = json.loads(BUILD.read_text(encoding="utf-8"))["parameters"]
    refs = json.loads(case["section"])["param_refs"]
    assert set(SPAN.findall(case["section"].replace('\\"', '"'))) <= set(refs)
    assert [r for r in refs if r not in known and r not in NEWER] == []


def test_only_holding_certificate_rows_are_cited(case):
    with forced(CASES[case["name"]]):
        holds = {k.strip("()"): v["holds"]
                 for k, v in core_text._cert().items()}
    cited = set(ROW.findall(case["text"]))
    assert cited
    assert {row for row in cited if not holds[row]} == set()


def test_the_formulas_give_the_numbers_quoted():
    assert text.delta_neff() == pytest.approx(3 * 0.57 ** 4)
    assert text.delta_neff(text.ratio_for(0.06)) == pytest.approx(0.06)
    assert text.leak_probability() == pytest.approx(math.exp(-12) / 144)
    assert text.phase(1.0, 1e-9) == pytest.approx(4.08e8, rel=1e-2)
    assert text.axion_fa_floor() == pytest.approx(1.16e9, rel=1e-2)
    m1, m2, m3 = text.normal_masses()
    assert m2 ** 2 - m1 ** 2 == pytest.approx(74.2)
    assert m3 ** 2 - m1 ** 2 == pytest.approx(2515)


class _Registry:
    def __init__(self, values):
        self.values = values

    def has_param(self, path):
        return path in self.values

    def get_param(self, path):
        return self.values[path]


def _after(values):
    sim = pa.PredictionsAggregatorV16()
    sim.run(_Registry(values))
    return ({c["id"]: c["status"] for c in sim.get_certificates()},
            {g["gate_id"]: g["result"] for g in sim.get_gate_checks()})


def test_ordering_and_lifetime_checks_read_the_run():
    both = {"spectral.hierarchy": "normal", "proton_decay.tau_p_years": 5e34}
    certs, gates = _after({**both, "neutrino.ordering": "INVERTED"})
    assert certs["cert-predictions-self-consistent"] == "FAIL"
    assert gates["G23"] is True
    certs, _ = _after({**both, "neutrino.ordering": "NORMAL"})
    assert certs["cert-predictions-self-consistent"] == "PASS"
    certs, gates = _after({"proton_decay.tau_p_years": 1e34})
    assert certs["cert-predictions-self-consistent"] == "FAIL"
    assert gates["G23"] is False


def test_an_ordering_written_after_the_run_is_seen():
    registry = _Registry({"neutrino.ordering": "NORMAL",
                          "proton_decay.tau_p_years": 5e34})
    sim = pa.PredictionsAggregatorV16()
    sim.run(registry)
    status = lambda: {c["id"]: c["status"] for c in sim.get_certificates()}[
        "cert-predictions-self-consistent"]
    assert status() == "FAIL"
    registry.values["spectral.hierarchy"] = "normal"
    assert status() == "PASS"


def test_nothing_is_reported_before_a_run():
    gate = {g["gate_id"]: g for g in
            pa.PredictionsAggregatorV16().get_gate_checks()}["G23"]
    assert gate["result"] is False and "not evaluated" in gate["assertion"]


def test_no_registry_is_cached_at_import():
    assert not hasattr(pa, "_reg")
