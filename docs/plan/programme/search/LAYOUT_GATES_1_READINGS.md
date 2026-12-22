# Layout gates, round 1: how the wording is read

Written 2026-12-23, after `LAYOUT_GATES_1.md` was committed (`b7094d5`) and before any layout was scored.
The gates file is unchanged. This file settles wording that its first implementer found ambiguous. It is hashed and pinned with the gates file, and neither is edited after the first score.

The D-028 scan was already writing records when this was written. Its log had been read (class numbers and timings). No record's contents had been.

Where two readings were possible, the literal one was taken, even where it is harder to pass.

1. **Each layout is judged on its own 4D action.** That is the action obtained by reducing its own bulk fields on its own internal space. No layout borrows the default ladder's 4D action. Where the reduction is not built, the gates that need it are NOT_EVALUABLE with cause "missing code".
2. **G1.2, "every step down follows from the action".** This includes the step to 4D. If the 4D field content is not the zero-mode content of the layout's bulk fields, G1 is a FAIL. Removing the second time by assumption is also a FAIL.
3. **Declared terms are kept apart.** The Standard Model terms and scalar potentials of D-031 and D-032 can be added to any layout. They are inputs, so they cannot produce a PASS, and leaving them out cannot cause a FAIL. A layout that meets G2 only with a declared mass is HOLDS_BY_INPUT.
4. **Open terms.** If a term of the layout's own action is open and the gate depends on it, the result is NOT_EVALUABLE, unless another part already gives FAIL.
5. **"No massless scalar that Cassini excludes".** The measurement is gamma - 1 = (2.1 +/- 2.3)e-5 (Bertotti, Iess and Tortora 2003). A value more than two standard deviations from the centre is excluded. The central value 2.1e-5 is not itself a bound.
6. **"Flat away from its loci" (G1.1).** A flat orbifold is accepted for `L3` as well as `L4`, as the gate says. That `L3` has no membranes to source its loci is handled at G3.3.
7. **"Declared inputs" (selection rule 3).** The count is every value or assumption supplied to the layout and not computed from it. An assumed removal of the second time counts as one.
8. **"Order of Gamma" for `L1` and `L2`.** The order of the group whose quotient is resolved to give Y_7, computed by the code.
9. **A tie left after rule 3.** `L0` stays, and the tie is reported.
10. **A gate that errors.** An error is not a result. No default changes until it is fixed.
