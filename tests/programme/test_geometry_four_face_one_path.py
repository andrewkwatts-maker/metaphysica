"""L2-19: four_face_structure takes b3 and k_gimel from one path."""

import json
import math
from pathlib import Path

from metaphysica.simulations.PM.geometry import four_face_structure as ffs
from metaphysica.simulations.PM.geometry.b3_path import resolve_path, seed_values


class _Registry:
    """The rows run() reads, set for the b3 path in force."""

    def __init__(self):
        b3 = seed_values(resolve_path())[0]
        self.rows = {
            "topology.elder_kads": b3,
            "topology.k_gimel": b3 / 2.0 + 1.0 / math.pi,
            "geometry.k_gimel": 24 / 2.0 + 1.0 / math.pi,  # off-path row
            "geometry.h11": 4,
            "topology.mephorash_chi": 144,
            "susy.m_3_2_GeV": 1000.0,
        }
        self.written = {}

    def get_param(self, path):
        return self.rows[path]

    get = get_param

    def has_param(self, path):
        return path in self.written

    def set_param(self, path, value, **_):
        self.written[path] = value


def _all_text():
    sim = ffs.FourFaceG2Structure()
    parts = [sim.get_certificates(), sim.validate_self(), sim.get_gate_checks(),
             sim.get_proofs(), sim.get_discoveries()]
    for f in sim.get_formulas():
        parts.append([f.plain_text, f.latex, f.description, f.derivation, f.terms])
    parts += [p.description for p in sim.get_output_param_definitions()]
    return json.dumps(parts, default=str)


def test_alpha_leak_and_moduli_use_the_path_b3_and_one_k_gimel_row():
    reg = _Registry()
    b3, k = reg.rows["topology.elder_kads"], reg.rows["topology.k_gimel"]
    out = ffs.FourFaceG2Structure().run(reg)
    assert math.isclose(out["geometry.alpha_leak"], (144 / b3) ** -0.5)
    for i in range(1, 5):
        assert math.isclose(out[f"geometry.face_moduli_T{i}"],
                            b3 * k / (i * math.pi))
    assert math.isclose(out["geometry.kahler_modulus_mass_GeV"], 2 * k * 1000.0)


def test_text_gives_the_computed_values():
    b3 = seed_values(resolve_path())[0]
    alpha = (144 / b3) ** -0.5
    text = _all_text()
    source = Path(ffs.__file__).read_text(encoding="utf-8")
    assert "3.3 for the adopted b3 = 24" not in " ".join(
        source.replace('"', "").replace("#", "").split())
    assert f"alpha_leak = 1/sqrt(chi_eff/b3) = {alpha:.4f}" in text
    if b3 != 24:
        assert "alpha_leak = 1/sqrt(6)" not in text
        assert "T_1 = 94" not in text


def test_alpha_leak_b3_term_reads_the_path():
    b3 = seed_values(resolve_path())[0]
    formula = next(f for f in ffs.FourFaceG2Structure().get_formulas()
                   if f.id == "alpha-leak-coupling")
    term = formula.terms[r"b_3"]
    assert term["value"] == b3
    assert f"(= {b3})" in term["description"]
