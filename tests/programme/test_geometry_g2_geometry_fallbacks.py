"""L2-05: g2_geometry lets EML, lattice and construction failures surface."""
import ast
import inspect

import pytest

from metaphysica.simulations.core import eml_integration
from metaphysica.simulations.PM.algebra import lattice_bridge
from metaphysica.simulations.PM.geometry import g2_geometry, joyce_resolution
from metaphysica.simulations.PM.geometry.g2_geometry import G2GeometryV16

TOUCHED = {"run", "run_eml", "_betti_gate", "verify_lattice_consistency"}


class Forced(RuntimeError):
    pass


def _boom(*args, **kwargs):
    raise Forced()


def test_eml_metric_failure_raises(monkeypatch):
    monkeypatch.setattr(eml_integration, "eml_g2_metric", _boom)
    with pytest.raises(Forced):
        G2GeometryV16().run_eml(None)


@pytest.mark.parametrize("route", ["run", "run_eml"])
def test_lattice_failure_raises(monkeypatch, route):
    monkeypatch.setattr(lattice_bridge, "LatticeBridgeConnector", _boom)
    with pytest.raises(Forced):
        getattr(G2GeometryV16(), route)(None)


def test_construction_failure_is_not_turned_into_a_gate_row(monkeypatch):
    monkeypatch.setattr(joyce_resolution, "resolution_report", _boom)
    with pytest.raises(Forced):
        G2GeometryV16()._betti_gate()


def test_eml_holonomy_validity_comes_from_the_closure_report(monkeypatch):
    monkeypatch.setattr(G2GeometryV16, "holonomy_validation_report",
                        lambda self: {"verdict": "NOT_ESTABLISHED"})
    assert G2GeometryV16().run_eml(None)["_holonomy_valid"] is False


def test_no_catch_all_and_no_discarded_leech_block():
    source = inspect.getsource(g2_geometry)
    tree = ast.parse(source)
    found = {n.name: n for n in ast.walk(tree)
             if isinstance(n, ast.FunctionDef) and n.name in TOUCHED}
    assert set(found) == TOUCHED
    for scope in [*found.values(), *tree.body]:
        for node in ast.walk(scope):
            if isinstance(node, ast.ExceptHandler):
                assert node.type is not None
                assert ast.unparse(node.type) != "Exception"
    assert "eml_leech_points" not in source
