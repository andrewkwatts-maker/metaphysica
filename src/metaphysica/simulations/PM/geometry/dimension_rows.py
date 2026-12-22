"""Shared text and status for D_bulk and D_G2.

Each is published twice (geometry.* and dimensions.*); both rows read their
status here so one quantity cannot carry two.
"""

DIMENSION_STATUS = {"D_bulk": "GEOMETRIC", "D_G2": "GEOMETRIC"}

#: Registry "derivation" text of the geometry.* rows. Neither depends on b3.
DIMENSION_DERIVATIONS = {
    "D_bulk": (
        "Total bulk dimension 26 at signature (24,2): a ruled choice (fork "
        "bulk_signature), not derived; D_crit = 26 is withdrawn. Does not "
        "depend on b3."
    ),
    "D_G2": (
        "Dimension 7 of a G2 holonomy manifold, by definition of the "
        "holonomy group. Does not depend on b3."
    ),
}
