Next step: check `git log` for the three coder lanes started on 2026-12-22 (below), review what they landed, confirm the CI run on `main` gets past the "Parameter ledger" step, then start the next steps of chain S1-02.

State on 2026-12-22
- `main` is the only branch and worktree. The seven upstream commits (Rust splits, pruned docs) are merged. `BOARD.md`, `sprints/` and the P8 design are committed.
- Models (owner, 2026-12-22): Opus 5.6 for design, planning and art; Sonnet 5.6 for coding agents; never Fable; at most 3 agents. The workflow scripts now set `sonnet`.
- The workflows listed as running in the November handoff have ended; nothing needs collecting.
- Preprint review done: `PREPRINT_REVIEW_2026-12.md`. Result: on a Ricci-flat Y_7 the three-term window is 1/4 < AC/B^2 < 9/35, and it is a no-go on the adopted path because Y_7 has one spin structure. Nothing is cited on the site.

Lanes started 2026-12-22 (Sonnet, each commits and pushes to `main` per step)
1. CI ledger label `NOT_EVALUABLE`; `moduli_scaling_screen.py`; one prose-lint overrun (289 against 288).
2. S1-02 geometry: L2-01 to L2-05, XP-11a, L2-10 to L2-16, L2-18 to L2-20.
3. S1-03 theory: P4b-01 to P4b-08.

After them
1. S1-02 remainder: L2-17, L2-23 to L2-29, XP-11c, then L3, L4 and L5 steps. S1-01 (reader levels) and the single-step chains S1-04 onward can run beside it if the files do not overlap.
2. Wave A boundary: clean-clone full build and full pytest with `PM_PUBLISHED_ROOT` set to the clone (rebuild the native extension first).
3. Owner questions for P8: section 10 of `design/P8_MODEL_SEARCH.md`, defaults given there.
4. Release R1 (2.5.0) when the gates of "Release and publish" hold.

Not investigated, seen in CI run 45477289915: "OMEGA HASH FAILED", a missing `GATES_CERTIFICATES.json` warning, one LaTeX parse error and eight rows that did not evaluate.

Notes
- Scratch: `D:\ClaudeScratch\metaphysica`; TEMP and TMP: `D:\ClaudeTemp`. D: had 8 GB free on 2026-12-22, so check before a clean-clone build; H: had 91 GB.
- `test_ansatz_dependency_graph.py` takes about four minutes; run it beside other groups.
- Commits: owner as author and committer, no attribution; `git add -- <paths> && git commit -m ... -- <paths>`.
