"""D-018 SP13: appendix H's SO(n) reads n = the bulk's space directions."""
from __future__ import annotations

from unittest.mock import PropertyMock, patch

from metaphysica.simulations.core.FormulasRegistry import FormulasRegistry
from metaphysica.simulations.PM.paper.appendices import appendix_h_288_roots as h


class _Registry:
    def __init__(self, b3):
        self._values = {"topology.elder_kads": b3, "registry.node_count": 125}

    def get(self, path, default=None):
        return self._values.get(path, default)


def _run(b3):
    return h.AppendixH288Roots().run(_Registry(b3))


def test_rows_are_so24_and_ignore_b3():
    for b3 in (24, 43):
        out = _run(b3)
        assert out["topology.so24_generators"] == 276
        assert out["topology.ancestral_roots"] == 288


def test_control_rows_follow_d_space():
    with patch.object(FormulasRegistry, "D_space_24",
                      new_callable=PropertyMock, return_value=10):
        out = _run(43)
    assert out["topology.so24_generators"] == 45
    assert out["topology.ancestral_roots"] == 57
    assert out["validation.so24_reading_holds"] is False
