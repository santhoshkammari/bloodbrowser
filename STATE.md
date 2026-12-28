# State

Updated 2026-12-28. Agents rewrite this file; `goal.html` says how they work.

**Agent loop: off.** It starts only when the user says so, on the GPU4 OpenCode server.

## The desktop browser (branch `desktop`, 2026-12-28)
The user's word: a browser to use every day in place of Chrome, with Chrome's feel, very fast, and only Blood. The window (`src/shell`) is ours; pages run in `bloodengine`, the engine of context-dot-dev/blood-browser at a6a2956 with our addition in `engine/`.
- Works: tabs (open, close, drag, reopen, middle click), address bar with suggestions, back and forward, find, zoom, menus, forms, lists, clipboard, downloads, cookies shared by the tabs, a page that stopped leaves the others alone. `tests/shell.py`, 15 tests
- Measured from key to pixels on a private X server, medians: new tab 3.7 ms, close 2.4, switch 2.0, wheel 7.4, a letter in a page 7.9. The window is there 6.3 to 7.0 ms after the start (`main` before: 6.5 to 6.7), and 6.7 ms on a real GNOME desktop (15 runs). One Wikipedia article takes 152 MB in all: window 18, page 121, the engine kept ready 13
- Seen by eye, once each: BBC, DuckDuckGo, GitHub, Google, Hacker News, MDN, Wikipedia, YouTube's front page. No run over many sites. The layout tests were not run again: nothing under `src/layout`, `src/css` or `src/draw` changed
- Six sites loaded again and again with a cold name cache: 1 of 156 failed (python.org, cause not found). Before the fix to the engine's name lookup, 3 of 36: it gave up on IPv4 when the IPv6 answer came first
- Not there: video and sound, choosing a file to upload, `alert` and `confirm` boxes, real site icons (letters stand in), history and cookies kept after closing, printing. A letter added in find goes to the next match
- **Its TLS is unaudited too**: no passwords or payments

The rest of this file is about the small engine in `src`, which runs when `bloodengine` is not there.

## v0.1 pass rules
| Rule | State |
|---|---|
| Window under 10 ms | 7 to 9 ms on a private X server (cloud machine). Not measured on a real GNOME desktop |
| Parses right | 7042 of 7042 tokenizer tests; 3902 of 3902 tree tests that need no scripts |
| Looks right | Not measured: the 20 pages are not chosen, and there is no Chrome here to compare with. 6470 of 8732 public layout tests come out right (CSS2, flexbox, grid, tables; `tests/layout.py`). About 40 saved pages look right to the eye |
| Page speed, Memory | Not measured against Chrome. Saved pages take 10 to 70 ms from file to pixels. An empty window takes 10 MB, one with a page 21 to 50 MB |
| Holds up | 65 pages made to hurt end in 3 s and 2 GB (`tests/harm.py`), damaged HTML too. No run of 500 pages, and no one process per tab yet |
| Safe | Pages from the web cannot read files. A site with a bad certificate is refused by Blood's TLS, but we have no test of our own for that |
| Released | No. A public release waits for the user's yes |

## Done
- HTML parser; styles (cascade, layers, variables, nesting); block, inline, float, position, flexbox, grid and table layout; pictures, gradients, SVG, web fonts; HTTP and HTTPS; tabs, address bar, find, selection, clipboard

## Not done
- Known gaps, in the order in which people would notice: JavaScript, forms, Chinese and Japanese characters (the engine reads TrueType outlines only), joined scripts such as Telugu and Hindi, right-to-left text, `position: sticky`, scrolling inside a box, different roundness for each corner, more than one background picture, `outline`, animations, `@container`, subgrid
- `!important` inside `@layer`, `display: revert`, tab stops, `safe` alignment; opacity counts for each box and not for the group
- One process per tab, locked down; a memory cache; TLS 1.2 (sites with only that do not open)

## Where the work stands (2026-12-28)
- The cut stack (cuts 2 to 7, PRs 36 to 41) merged into `main` after the full checks: draw, layout, web, app, tests, docs. Start time 7 ms median on a private X server; 7042/7042 tokenizer, 3902/3902 tree, 21 window, 39/39 pairs, 65/65 harm
- `main` is now the whole browser: window, parser, css, layout, draw, web (HTTP, HTTPS, file, data), tabs, address bar, find, selection, clipboard
- The `layout` branch still holds the gap and fix PRs (#16 to #34: forms, animations, sticky, scrolling, rtl, CJK fallback, web cache, and more, minus subgrid which was reverted); they are not in `main` yet. PR 29 (one process per tab) is open and needs a cache that crosses processes

## Next, in the order of `goal.html`
1. Merge the `layout` branch's gap and fix PRs into `main`
2. The 20 pages, the side-by-side checker, and Chrome's numbers at every tab count
3. One process per tab
4. Tests of our own for refused certificates; 500 pages; benchmarks

## Choices made on the way
- Search goes to DuckDuckGo's page for browsers without JavaScript
- Pages over plain HTTP and on private addresses are allowed; anything typed without `http://` is tried with HTTPS, except on this machine
- Blood's own http, tls, image, svg and brotli packages are in use, with the user's yes. **The TLS code is unaudited**, so nothing here may ask anyone to sign in
- Grid layout is in, though `goal.html` puts it in v0.2: most sites of today use it
- Agents merge reviewed PRs themselves; the user said so on 2026-12-25

## For the user to decide
- The list of 20 pages, Telugu and Hindi text in v0.1 or v0.2, and a read-only agent mode in v0.1
- `goal.html` still names html5lib for the parser tests. The tree tests moved to web-platform-tests in June 2026, under `html/syntax/parsing/resources`
