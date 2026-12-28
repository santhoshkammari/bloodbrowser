# State

Updated 2026-12-28. Agents rewrite this file; `goal.html` says how they work.

**Agent loop: off.** It starts only when the user says so, on the GPU4 OpenCode server.

## v0.1 pass rules
| Rule | State |
|---|---|
| Window under 10 ms | 7 to 9 ms on a private X server (cloud machine). Not measured on a real GNOME desktop |
| Parses right | 7042 of 7042 tokenizer tests; 3902 of 3902 tree tests that need no scripts |
| Looks right | Not measured: the 20 pages are not chosen, and there is no Chrome here to compare with. 6466 of 8732 public layout tests come out right (CSS2, flexbox, grid, tables; `tests/layout.py`). About 40 saved pages look right to the eye |
| Page speed, Memory | Not measured against Chrome. Saved pages take 10 to 70 ms from file to pixels. An empty window takes 10 MB, one with a page 21 to 50 MB |
| Holds up | 65 pages made to hurt end in 3 s and 2 GB (`tests/harm.py`), damaged HTML too. No run of 500 pages, and no one process per tab yet |
| Safe | Pages from the web cannot read files. A site with a bad certificate is refused by Blood's TLS, and `tests/cert.py` checks that the engine refuses it, and that the check fails when a page does load |
| Released | No. A public release waits for the user's yes |

## Done
- HTML parser; styles (cascade, layers, variables, nesting, `@container` width queries, `outline`); block, inline, float, position, flexbox, grid and table layout; pictures, gradients, SVG, web fonts; system Droid Sans Fallback for Chinese and Japanese glyphs; HTTP and HTTPS; tabs, address bar, find, selection, clipboard; basic form controls (text fields, checkboxes, radios, textareas) with a caret and selection; tab stops, stacked background images, `position: sticky`, scrolling inside a box, `safe` alignment, CSS `@keyframes` animations, opacity as a group, `direction: rtl`; a 64 MB memory cache keyed by address

## Not done
- Known gaps, in the order in which people would notice: JavaScript, full form semantics, joined scripts such as Telugu and Hindi, subgrid (PR 18 was merged and then reverted: it made 10 public grid-subgrid tests come out wrong; the support has to be fixed, not reverted, before it goes in again)
- One process per tab (PR 29 is open and not merged: it gives every page a loader process of its own, and the memory cache cannot reach across processes yet — the cache has to move out of the process first); TLS 1.2 (sites with only that do not open; cannot be fixed here, Blood's `tls` package is TLS 1.3 only — see `TLS12-FINDINGS.md`)

## Where the work stands (sweep of 2026-12-28)
- `main` holds the window, the HTML parser and the tree builder (PRs 1 to 9) and the css engine (PR 35). The cuts 2 to 7 (draw, layout, web, app, tests, docs) are merged on the `cut/*` stack (#36 to #41), not in `main` yet
- The gap and fix PRs are merged into this branch (#16 to #34, except #29); `layout` is the branch with the window's styles, layout, web and app work

## Next, in the order of `goal.html`
1. The 20 pages, the side-by-side checker, and Chrome's numbers at every tab count
2. One process per tab
3. 500 pages; benchmarks

## Choices made on the way
- Search goes to DuckDuckGo's page for browsers without JavaScript
- Pages over plain HTTP and on private addresses are allowed; anything typed without `http://` is tried with HTTPS, except on this machine
- Blood's own http, tls, image, svg and brotli packages are in use, with the user's yes. **The TLS code is unaudited**, so nothing here may ask anyone to sign in
- Grid layout is in, though `goal.html` puts it in v0.2: most sites of today use it
- Agents merge reviewed PRs themselves; the user said so on 2026-12-25

## For the user to decide
- The list of 20 pages, Telugu and Hindi text in v0.1 or v0.2, and a read-only agent mode in v0.1
- `goal.html` still names html5lib for the parser tests. The tree tests moved to web-platform-tests in June 2026, under `html/syntax/parsing/resources`
