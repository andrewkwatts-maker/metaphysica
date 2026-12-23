# P9 W4 brief: path switcher, no-go bar, unknown-path notice

Parent design: `P9_PATH_BUILDS.md` sections 5 and 7 (W4). File formats: `docs/plan/paths/contracts.md`
sections 3, 5 and 7. The `/2` loader itself (T3) landed with W0; do not rewrite it.

## Files
- New `src/metaphysica/website/js/pm-path-switcher.js`: classic script, pure core plus browser part,
  same shape as `pm-path-context.js` (`module.exports` when `module` exists, else `window.PMPathSwitcher`).
- `src/metaphysica/website/js/pm-path-context.js`: bar, notice, loading of the switcher script.
- `src/metaphysica/website/js/pm-header.js`: the slot and one event.
- `tests/js/path_context.test.mjs` (T5 js, T8), new `tests/js/path_switcher.test.mjs` (T17),
  `tests/test_paths_site.py` (add the new file to `PATH_JS`).
- `docs/plan/paths/contracts.md` section 7.

Nothing else. Another session owns the paper text modules.

## 1. Bar (`pm-path-context.js`)
- On every non-main path the bar begins: "Speculative, unvalidated model; a rank compares paths and
  validates none." The existing "Viewing path ..." sentence follows it.
- When `entry.nogo.is`: `data-nogo="true"` on the bar, dark red background (`#6b1220`, white text, border
  `#ff6b6b`), and the text "No-go path: <first reason> (<certainty>). It is still run and checked. Nothing
  here is a prediction." Leave out "(<certainty>)" when it is null; with no reasons, say "no reason recorded".
- The "Why" link keeps pointing at `paths.html#<id>`.
- Print: the bar must appear in print, static rather than sticky, with its text readable without
  background colours. Inline styles cannot express this, so inject one `<style>` element. The chip and the
  switcher are hidden in print.
- The text of the bar comes from a pure function `barText(entry, id)` returning
  `{speculative, viewing, nogo}` (`nogo` null when it is not one), exported for the tests.

## 2. Unknown path (T8)
- When `?path=` or the stored id is not in a loaded index, or `?path=` does not match `ID_RE`, the page
  shows main and a notice with `role="status"`: "Path <id> is not in this build; showing main". If the id is
  in `index.retired`, add ". Its option is now the default." Cut the shown id to 80 characters; use
  `textContent` only.
- A malformed `?path=` shows main even if a valid id is stored. `chooseId` keeps its present results
  (existing tests); handle this in `start`.
- If the index itself failed to load, nothing changes: the path stays selected and its files are withheld.

## 3. Switcher (`pm-path-switcher.js`)
Pure functions:
- `groups(index)` returns ordered `[{key, label, items: [{id, text, title, disabled}]}]`. Every entry of
  `paths`, `not_computed` and `inactive` appears exactly once. First match wins:
  1. `main`: "Main".
  2. `nogo`, for any entry with `nogo.is`, whatever its kind: "No-go (still run)".
  3. `named`: "Named paths".
  4. `single` and `repair`: one group per `deviation.fork`, labelled "Change one: <fork>", forks sorted.
  5. `combo`, and anything unrecognised: "Other combinations".
  6. `not_computed`: "Not computed", disabled, title = the reason.
  7. `inactive`: "No effect at the default selection", disabled, title = the reason.
  Display order: 1, 3, 4, 5, 2, 6, 7. Empty groups are left out.
- `optionText(entry)`: label, then "rank R" or "not ranked", then "n of N rows" when both numbers exist,
  then "no-go" when it applies. Separator " · ". Never print `null` or `undefined`.
- `forkOptions(index)`: `{fork: [options]}`, from the main entry's `selection`, every entry's
  `departures`, and the `fork`/`option` of `not_computed` and `inactive`. Sorted, no duplicates.
- `changeOne(index, currentId, fork, option)`: take the current entry's `selection`, set the fork, and
  return the entry whose whole `selection` is equal, as `{id}`. Compare selections; do not compute
  `selection_id` in JS, since it needs the engine's gate rules. Otherwise return `{id: null, text, offer}`:
  - starting from main, a `repair` entry requested for that fork and option: "This option cannot run alone;
    it was built together with <g = o, ...>", `offer` = its id;
  - starting from main, listed in `not_computed` or `inactive`: that reason;
  - anything else: "This combination is not built; the owner can name it in named_paths.json".

Browser part, `mount(container, api)`:
- One labelled native `<select>` with optgroups, the current path selected; a change calls `api.select(id)`
  (main calls `api.returnToMain()`).
- A native optgroup cannot collapse. So the no-go group is left out of the select until a checkbox "Show
  no-go paths (N)" is ticked. If the current path is no-go, it starts ticked. N keeps them from being
  hidden silently.
- "Change one fork": a `<details>` holding a fork select, an option select, a "Go" button and an
  `aria-live="polite"` line for the text and the offer button.
- One line: "Only combinations that were built can be shown." Link to `paths.html`, "All paths".
- No index: the select is replaced by "Path list unavailable" and the link.
- Build with DOM calls; no `innerHTML` (a test checks it).

## 4. Mounting
- `createHeaderHTML` adds `<div class="pm-path-slot"></div>` as the first child of `.header-controls`.
  `injectHeader` dispatches `document` event `pm-header-ready` after inserting the header.
- `pm-path-context.js` appends a `<script>` for `pm-path-switcher.js` (URL from `scriptUrl`) once the
  document is ready, then mounts into `.pm-path-slot`, on load or on `pm-header-ready`, whichever is later.
  If no slot exists at window `load`, it mounts in the path bar off main, and beside the chip on main
  (`geometric-framework.html` and `mismatches.html` have no header). If the header arrives after that, move
  the switcher into the slot. It mounts exactly once.
- `window.PMPath` keeps its present members.

## 5. Look
- The site is dark. Give every control explicit text and background colours so that it is also readable
  when the browser prefers light. Text contrast at least 4.5:1.
- At 375 px: the select has `max-width: 100%`, nothing scrolls sideways, and the mobile menu button stays
  visible and usable.

## Acceptance
1. `node --test tests/js/*.test.mjs` and `python -E -P D:/ClaudeScratch/metaphysica/r3/here.py pytest
   tests/test_paths_site.py tests/testground/test_paths_contract.py -q --basetemp D:/ClaudeTemp/w4`
   both pass.
2. New tests: T5 (js): bar text for a normal and a no-go entry, and `data-nogo`. T8: unknown, retired and
   malformed ids. T17: each entry is in exactly one group; choosing one navigates to `?path=<id>`;
   `changeOne` for a match, a repair, not computed, inactive and not built.
3. Each new test was seen to fail with the feature removed or broken.
4. Functions of 60 lines or fewer.

W4 must not reach the live site before W10 republishes the paths. Committing here does not publish it: do
not run a site build into, or copy files to, `../PrincipiaMetaphysica`.
