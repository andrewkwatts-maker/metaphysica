"""The one published row for k_gimel = b3/2 + 1/pi (topology.k_gimel).

Both registrars (run_all_simulations and g2_geometry) take value, status and
text from here.
"""

import math
from typing import NamedTuple

K_GIMEL_PATH = "topology.k_gimel"


class KGimelRow(NamedTuple):
    value: float
    status: str
    description: str
    eml_description: str


def k_gimel_row(b3: int) -> KGimelRow:
    """The row at the given b3 (the b3 of the path in force)."""
    if b3 is None or b3 <= 0:
        raise ValueError("k_gimel_row needs the b3 of the path, got %r" % (b3,))
    value = b3 / 2 + 1 / math.pi
    return KGimelRow(
        value=value,
        status="CALIBRATED",
        description=(
            "CALIBRATED (D-007): the relation k_gimel = b3/2 + 1/pi was "
            "calibrated at the seed b3 = 24, which is off the path in force; "
            "it is evaluated here at the path's b3 = %d, giving %.4f. No "
            "derivation is claimed and there is no direct experimental "
            "measurement." % (b3, value)
        ),
        eml_description=(
            "EML: ops.add(ops.div(eml_scalar(%.1f), eml_scalar(2.0)), "
            "ops.inv(eml_pi())) \u2014 Gimel constant from b3 and 1/\u03c0" % float(b3)
        ),
    )
