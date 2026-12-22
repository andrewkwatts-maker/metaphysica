# Layout gates, round 1 (pre-registration)

Written 2026-12-23 under ruling D-033, before any layout was scored and before the full D-028 scan produced a record.
Do not edit after the first score. A change means a new round with a new file, and round 1 stays on record.

## What was already known when this was written

These gates were not written blind. Known facts that bear on them:
- The smooth Y_7 gives an abelian group only, so the current layout fails G3 (`nonabelian_gauge_source`).
- The current layout's second time is removed by an assumption, not by its action (`owner_item_6` fails).
- An unstabilised volume modulus gives gamma = 0.1, which Cassini excludes.
- In the partial scan, 87 of 194 order-3 classes carry SU(3) and SU(2) loci. 60 of the 87 have codimension-7 points of unclassified type, and 76 have strata with no assigned group.

So a one-time layout with singular loci starts with an advantage on G1 and G3. It follows from the questions the owner set, and it is stated here so that nobody reads the result as a surprise.

## Layouts

A layout is a bulk signature, a split, an internal space, the bulk field content and a gauge source.

| Id | Bulk | Internal space | Bulk fields | Gauge source |
|---|---|---|---|---|
| `L0` (current default) | (24,2) -> two (12,1) | Y_7 (12,43) x T^2 | metric, Weyl spinor | none |
| `L1` | (12,1) | Y_7 (12,43) x T^2 | metric, Dirac spinor | none |
| `L2` | (10,1) | Y_7 (12,43) | 11D supergravity: metric, gravitino, three-form | none |
| `L3:<class>` | (24,2) -> two (12,1) | T^7/Gamma x T^2 | as `L0` | singular loci of Gamma |
| `L4:<class>` | (10,1) | T^7/Gamma | as `L2` | singular loci of Gamma |

`<class>` runs over every class of the completed D-028 scan, hit or not. Loci are computed from Gamma, never typed.

## Gates

Each gate gives PASS, FAIL, PROVISIONAL, NOT_EVALUABLE or HOLDS_BY_INPUT. **Only PASS scores, one point each.** All five gates run on every layout; a failure does not stop the later ones.

**G1. The background solves the equations.** PASS when both hold:
1. The internal space satisfies the field equations of the layout's own action. Accepted evidence: a zero residual on an explicit metric (T^7/Gamma is flat away from its loci), or an existence theorem whose hypotheses the code checks for that space (Joyce, for Y_7).
2. Every step down in dimension follows from the action. A second time removed by assumption is a FAIL.

**G2. 4D gravity is right.** PASS when the reduced action has the Einstein term with the right sign, no ghost, and no massless scalar that Cassini excludes. A scalar mass counts only if the layout's own action produces it. A declared mass is HOLDS_BY_INPUT.

**G3. The geometry supplies a group containing SU(3)xSU(2)xU(1).** PASS when all hold:
1. The group is computed from Gamma's loci, and SU(3) and SU(2) come from different loci or from an explicit embedding found by code.
2. A U(1) is computed: from b_2 of the space with its other loci resolved, or from a locus group.
3. The layout's bulk fields support the mechanism. Gauge fields at a singular locus need the three-form and its membranes, so `L3` is NOT_EVALUABLE here.
4. Every stratum has an assigned type. An unassigned one makes the class NOT_EVALUABLE.

**G4. Matter is chiral and anomaly-free, with a computed generation count.** PASS when each codimension-7 point has a local model on the published list (Atiyah-Witten, Acharya-Witten), the index and charges are computed from it, all anomaly sums vanish, and a net generation count comes out as a number. The number need not be 3: it is reported, not scored. No codimension-7 point is a FAIL. An unclassified one is NOT_EVALUABLE.

**G5. It predicts something beyond its inputs.** PASS when at least one published quantity:
1. is computed from the layout with no ANSATZ, FITTED, CALIBRATED, CIRCULAR, CORRESPONDENCE or declared-input step in its chain;
2. differs from the Standard Model plus general relativity value by at least 3 sigma of a named current or planned measurement;
3. has a numeric threshold that would rule it out.

A prediction that data already excludes still passes G5, because agreement is not scored. The exclusion is printed next to the score.

## Selection

1. The layout with the most PASS results becomes the default.
2. If the best score equals `L0`'s, `L0` stays.
3. If several layouts beat `L0` with the same score, choose the one with the fewest declared inputs, then the smallest order of Gamma, then the class id in dictionary order. Never choose by agreement with data.
4. Every scored layout becomes selectable with its five results. The one that wins changes the default in its own commit, with a table of every published number that moved or became "not built".
5. "No layout beats `L0`" is a valid result and closes the round.

## Reported, never scored

Agreement with measured values, the generation count, the number of extra massless gauge fields and scalars, non-chiral adjoint matter (b_1 of each locus), and every NOT_EVALUABLE with its cause: missing code or physics.

Differences from `design/P8_MODEL_SEARCH.md`: all gates run instead of stopping at the first failure; a checked existence theorem counts as PASS at G1; data agreement (its G6) is not a gate.
