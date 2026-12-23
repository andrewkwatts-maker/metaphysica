"""Round 3 of the closure search: the chirality rule at flat codimension-7 points."""
import numpy as np
import pytest

from metaphysica.modelspace import codim7_points as c7
from metaphysica.simulations.PM.geometry import orbifold_gauge_scan as o

I2, Z2 = np.eye(2, dtype=np.int64), np.zeros((2, 2), dtype=np.int64)
R = np.array([[0, -1], [1, -1]], dtype=np.int64)          # order 3
GEN = np.block([[R, Z2], [Z2, R @ R]])                    # Z_3 in SU(2)
J = np.block([[Z2, -I2], [I2, Z2]])                       # inverts it, det +1


def _seven(plane, normal):
    out = np.zeros((7, 7), dtype=np.int64)
    out[:3, :3], out[3:, 3:] = plane, normal
    return out


Z3_GROUP = [_seven(np.eye(3), np.linalg.matrix_power(GEN, j)) for j in range(3)]


def test_reflection_conjugates_the_gauge_field():
    assert c7.sphere_sign(-np.eye(4, dtype=np.int64), GEN) == 1
    assert c7.gauge_field_sign(-np.eye(4, dtype=np.int64), GEN, flips_c=True) == -1


def test_control_a_map_that_inverts_the_group_leaves_the_gauge_field():
    """The map of the known chiral cones: the rule must not fail them."""
    assert round(np.linalg.det(J)) == 1 and c7.sphere_sign(J, GEN) == -1
    assert c7.gauge_field_sign(J, GEN, flips_c=True) == 1
    s = _seven(-np.eye(3), J)
    assert c7.judge_point(Z3_GROUP, s)["verdict"] == "OPEN"
    assert c7.judge_point(Z3_GROUP)["verdict"] == "FAIL"


def test_control_an_orientation_preserving_map_proves_nothing():
    assert c7.judge_point(Z3_GROUP, np.eye(7, dtype=np.int64))["verdict"] == "OPEN"


def test_control_a_map_outside_the_normaliser_proves_nothing():
    s = -np.eye(7, dtype=np.int64)
    s[3, 4] = 1
    assert c7.judge_point(Z3_GROUP, s)["verdict"] == "OPEN"


def test_folding_is_seen():
    flip = np.diag([1, -1, -1])
    H = [_seven(np.linalg.matrix_power(flip, i), np.linalg.matrix_power(J, i)
                @ np.linalg.matrix_power(GEN, j) * (1 if a == 0 else -1))
         for i in range(2) for j in range(3) for a in range(2)]
    three = [x for x in c7.a_loci_at(H)["a"] if x["k"] % 3 == 0]
    assert three and all(x["folded"] and x["moves_plane"] for x in three)


@pytest.fixture(scope="module")
def order_56():
    """(Z2)^3 of sign changes with an order-7 permutation, no shifts."""
    lat, phi = o.z7_lattice(), o.joyce_phi0()
    signs = [np.diag([-1.0 if i in f else 1.0 for i in range(1, 8)])
             for f in ({4, 5, 6, 7}, {2, 3, 6, 7}, {1, 3, 5, 7})]
    seven = next(A for A in o.signed_perms_in_g2(phi)
                 if c7._order(np.rint(A).astype(np.int64)) == 7)
    elems = o.close_group([o.from_euclid(A, np.zeros(7), lat, phi)
                           for A in (*signs, seven)], backend="python")
    return elems, lat, phi


def test_the_points_of_the_order_56_group(order_56):
    """The 2^7 half-integer points: 2 fixed by everything, the other 126 in orbits of 7."""
    record = {"codim7": [{"orbit_size": 1, "stabiliser_order": 56}] * 2
              + [{"orbit_size": 7, "stabiliser_order": 8}] * 18}
    got = c7.analyse_class(*order_56, record)
    assert len(got["points"]) == 20 and got["result"] == "FAIL"
    assert all(p["loci"] == [[2, False, True]] * 7 for p in got["points"])


def test_a_record_that_does_not_match_is_refused():
    lat = o.z7_lattice()
    A1 = [o.identity(), o.Iso(np.diag([1, 1, 1, -1, -1, -1, -1]), np.zeros(7))]
    with pytest.raises(c7.Codim7Error, match="differ from the record"):
        c7.analyse_class(A1, lat, o.joyce_phi0(), {"codim7": [
            {"orbit_size": 1, "stabiliser_order": 4}]})
