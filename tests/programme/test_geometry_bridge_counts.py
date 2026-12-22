"""L2-20: bridge counts follow the n_gen fork (4 n_gen, 2 n_gen), not b3//8."""

import json
import math
from pathlib import Path

import pytest

from metaphysica.simulations.core.FormulasRegistry import get_registry
from metaphysica.simulations.PM.geometry import four_face_structure as ffs
from metaphysica.simulations.PM.geometry.b3_path import resolve_path, seed_values


class _Registry:
    """The rows run() reads, set for the b3 path in force."""

    def __init__(self):
        b3 = seed_values(resolve_path())[0]
        self.rows = {
            "topology.elder_kads": b3,
            "topology.k_gimel": b3 / 2.0 + 1.0 / math.pi,
            "geometry.h11": 4,
            "topology.mephorash_chi": 144,
            "susy.m_3_2_GeV": 1000.0,
        }

    def get_param(self, path):
        return self.rows[path]

    get = get_param

    def has_param(self, path):
        return False

    def set_param(self, path, value, **_):
        pass


def _bridge_rows():
    sim = ffs.FourFaceG2Structure()
    formula = next(f for f in sim.get_formulas()
                   if f.id == "bridge-pair-decomposition")
    row = next(p for p in sim.get_output_param_definitions()
               if p.path == "geometry.n_aligned_pairs")
    return formula, row


def test_counts_on_the_path_in_force():
    n_gen = get_registry().n_gen
    v = ffs.path_values()
    assert (v.n_bridges, v.n_aligned) == (4 * n_gen, 2 * n_gen)
    out = ffs.FourFaceG2Structure().run(_Registry())
    assert out["geometry.n_aligned_pairs"] == 2 * n_gen


@pytest.mark.parametrize("n_gen", [3, 5])
def test_run_and_text_follow_the_n_gen_fork(monkeypatch, n_gen):
    monkeypatch.setattr(type(get_registry()), "n_gen",
                        property(lambda self: n_gen))
    out = ffs.FourFaceG2Structure().run(_Registry())
    assert out["geometry.n_aligned_pairs"] == 2 * n_gen
    formula, row = _bridge_rows()
    assert formula.value == 4 * n_gen
    assert f"n_pairs = 4 n_gen = {4 * n_gen}" in formula.plain_text
    assert f"n_aligned = 2 n_gen = {2 * n_gen}" in row.description


def test_no_floor_division_of_b3_and_no_b3_derivation_in_the_rows():
    source = Path(ffs.__file__).read_text(encoding="utf-8")
    assert "int(b3) // 8" not in source
    formula, row = _bridge_rows()
    assert "elder_kads" not in row.eml_description
    assert "topology.n_gen" in row.eml_description
    assert "topology.n_gen" in formula.eml_description


def test_the_two_alpha_leak_routes_still_disagree_off_the_retired_seed():
    v = ffs.path_values()
    if v.b3 == 24:
        pytest.skip("the routes coincide at the retired seed")
    result = ffs.FourFaceG2Structure().validate_self()
    check = next(c for c in result["checks"]
                 if c["name"] == "alpha_leak agrees with the bridge-pair route")
    assert not check["passed"] and not result["passed"]
    section = json.dumps(ffs.FourFaceG2Structure().get_section_content(),
                         default=lambda o: getattr(o, "__dict__", str(o)),
                         ensure_ascii=False)
    assert ffs.pair_route_sentence(v) in section
