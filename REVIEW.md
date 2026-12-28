# Review: `bf6926c..origin/layout`

**Overall: NEEDS FIX.** Review covers correctness, edge cases, tests, and repo rules. No source files were changed.

`./check.sh` passed: 28 Blood tests, 7,042 tokenizer tests, 3,902 tree tests, 21 window tests, 33 page pairs, and 65 harm pages. `git diff --check bf6926c..origin/layout` passed. Full checks were not run: the pinned WPT checkout is absent (`../wpt` and `$WPT` are unset). The branch changes 53 files (`+1,269/-604`).

## CSS — NEEDS FIX

- **P2 — Ellipse sizes collapse to circles.** `src/css/back.blood:161` keeps only the first explicit size, and `src/draw/back.blood:44` copies one radius to both axes. Thus `radial-gradient(ellipse 100px 200px at center, red, blue)` on a 400×200 box renders as a 100px circle, and percentage sizes use width for both axes. The renderer already accepts separate `rx` and `ry`. Store a second radius and compute it from the corresponding axis.
- **P2 — Radial sizing keywords are conflated.** `src/css/back.blood:150` maps `closest-corner` to the same `.Near` mode as `closest-side`; `farthest-side` is not handled and keeps the default farthest-corner behavior. Keep sizing mode and shape independent, then compute matching radii.
- **P3 — `@supports (selector(...))` always evaluates false.** `src/css/sheet.blood:130` passes the condition with its parens to `media_one`, which routes `selector(div)` to `knows()` (`src/css/media.blood:30`), a property-name check that returns false. The real selector-parse test (`src/css/media.blood:38`) sits in the non-paren branch and only fires for the invalid paren-less form. A parseable selector is reported unsupported, so the block is skipped; the same routing affects `@import ... supports (...)` (`src/css/sheet.blood:224`). Fails closed, but the feature is dead. Special-case `selector` in the paren branch; note `sheet.blood:130` lowercases the whole query, which would corrupt case-sensitive selectors once fixed. Add a functional `@supports` test — none exists.

## Draw — NEEDS FIX

- **P2 — Radial-gradient geometry does not follow explicit ellipse dimensions or sizing keywords.** `src/draw/back.blood:44-47` uses one radius for both axes and gives `farthest-side` the farthest-corner distance. The CSS side loses the second explicit radius (`src/css/back.blood:161`) and conflates sizing keywords (`src/css/back.blood:150`). Add separate axis sizing and distinct sizing modes; add coverage for two lengths and each keyword.

## Layout — NEEDS FIX

- **P2 — `aspect-ratio` counts padding and borders in the ratio.** `src/layout/flow.blood:89` divides the box width, which includes horizontal edges, by the ratio, then treats that as outer height. Repro: `<div style="width:200px;aspect-ratio:2/1;padding:20px"></div>`. With default `content-box`, expected outer height is 140px (100px content plus 40px padding); this path computes 120px. Apply the ratio to content-box dimensions, then add vertical edges.
- **P2 — Soft hyphen is lost before an inline close.** `src/layout/row.blood:119` inserts a visible hyphen only when the soft-hyphen word is the final piece in the row. A closing-tag piece after the word makes that check false. Repro: `<div style="width:30px;font:16px monospace"><span>ab&shy;</span>cd</div>` when the line breaks at the soft hyphen. Detect whether the word ends the line while ignoring closing-tag pieces.

## Web — NEEDS FIX

- **P2 — Stylesheet URL rewriting changes CSS strings and comments.** `src/web/load.blood:127-139` searches raw text for `url(` without tracking CSS string/comment state. A fetched sheet containing `a{content:"url(icon)"}` has its string content rewritten as a URL. Tokenize or scan CSS states and rewrite only actual URL tokens.
- **P2 — EUC-JP uses the Shift-JIS mapping.** `tools/charsets.py:12` builds `JIS` with `cp932`, and `src/web/charset.blood:16` uses that table for EUC-JP bytes. A comparison against Python's `euc_jp` decoder found 463 differing mappings among 8,836 pairs. Generate a distinct EUC-JP mapping, decode with it, and test mappings that differ.

## App — READY

No high-confidence app-specific defect confirmed in this diff. Loader scheduling changes track individual pending resource loads and discard work for pages no longer shown. The window tests cover more than the loader limit, page switching, stopping, and late responses. Re-run them with the full suite before merge.

## Tests — NEEDS FIX

- **Find test can pass without finding text.** `tests/window.py:129-130` checks only that pixels differ after several queries. The find bar itself changes pixels, so a failed search can pass. Assert the highlight or match result for each query, and include a no-match case.
- **Selection test does not check copied content.** `tests/window.py:192-198` resizes, copies, and checks only clean exit. Assert clipboard text equals the full expected source after the resize sequence.
- **Layout failure baseline is unverified.** `tests/data/layout-wrong.txt` drops 152 old entries and adds 20. The WPT checkout was unavailable, so none of those removals could be checked against the pinned test set. Run `./check.sh full` against the pinned WPT commit; verify every removed entry now passes. Do not regenerate the baseline with `--keep` as a substitute for review.

## Docs — READY, with full-suite caveat

`README.md`, `AGENTS.md`, and `STATE.md` describe the current features, safety warning, test commands, and known gaps. `STATE.md` reports the layout-test totals, but this review could not independently reproduce them without WPT. Confirm those figures after the full run.

## Ordered PR cuts

Each source cut must stay below 300 changed lines; tests do not count toward that cap. Keep the requested area order.

1. **CSS:** three cuts: (a) `sheet` + `select` + `cascade` = 283 changed lines; (b) `media` + `match` + `back` + `boxes` = 278; (c) remaining CSS modules = 99. Include the explicit ellipse-radius fix with its CSS parsing change.
2. **Draw:** two cuts: (a) `back` + `gfx` + `paint` = 258 changed lines; (b) `picture`, `font`, `woff`, `fontdata`, and `brush` = 76. Include the ellipse drawing and sizing-keyword fixes with cut 1.
3. **Layout:** one cut, 208 changed lines; include aspect-ratio and soft-hyphen fixes with regression tests.
4. **Web:** one cut, 186 changed lines; split charset conversion and stylesheet loading into separate commits within the PR; include both fixes and regressions.
5. **App:** one cut, 80 changed lines.
6. **Tests:** one test-only cut, 292 changed lines; strengthen find/selection checks and validate the WPT baseline first.
7. **Docs:** one cut, 96 changed lines; refresh reported layout totals after the pinned full run.
