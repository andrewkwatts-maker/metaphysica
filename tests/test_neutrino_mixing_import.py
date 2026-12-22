"""The neutrino module imports on every path; its definitions are checked here, not at import."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

from metaphysica.simulations.PM.particle.neutrino_mixing import NeutrinoMixingSimulation

SRC = str(Path(__file__).resolve().parents[1] / "src")


def test_formulas_and_output_definitions_exist():
    pytest.importorskip("eml_math")
    sim = NeutrinoMixingSimulation()
    assert len(sim.get_formulas()) >= 5
    assert len(sim.get_output_param_definitions()) >= 4


@pytest.mark.parametrize("fork,option", [("B3_SEED", "seed_7_joyce"),
                                         ("N_GEN_SOURCE", "b3_over_dim_O")])
def test_import_survives_a_path_the_engine_refuses(fork, option):
    env = dict(os.environ, PYTHONPATH=SRC, **{"METAPHYSICA_VARIANT_" + fork: option})
    out = subprocess.run([sys.executable, "-c",
                          "import metaphysica.simulations.PM.particle.neutrino_mixing"],
                         env=env, capture_output=True, text=True)
    assert out.returncode == 0, out.stderr[-600:]
