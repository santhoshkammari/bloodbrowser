# State

Updated 2026-12-28. Agents rewrite this file; `goal.html` says how they work.

**Agent loop: off.** It starts only when the user says so, on the GPU4 OpenCode server.

## v0.1 pass rules
| Rule | State |
|---|---|
| Window under 10 ms | 6 to 9 ms on a private X server, 8 to 11 ms with an idle CPU (cloud machine). Not measured on a real GNOME desktop |
| Page speed, Memory, Looks right | Not started; the 20 pages are not chosen |
| Parses right | 7042 of 7042 tokenizer tests; 3902 of 3902 tree tests (`tests/html.py`) |
| Holds up, Safe, Released | Not started |

## Done
- Project setup, `check.sh`, start-time benchmark, empty window; HTML tokenizer, character references and the tree builder (PRs 1 to 9); the whole css engine (PR 35)
- PR sweep 2026-12-28: #10 to #15 merged after full checks and the speed gate; #16 to #41 merged by the merge-lead sweep (#18 subgrid reverted there); #29 skipped - red window test `asks_once_for_what_it_has_seen`, the fix needs a cache that crosses processes, and it would pass the 300-code-line cap (283 now)

## Running
- Nothing

## Next, in the order of `goal.html`
1. The cut series 2 to 7 (draw, layout, web, app, tests, docs) is merged on the `cut/*` stack (#36 to #41); land it in `main` when it is reviewed
2. The `layout` branch holds the window's styles, layout, web and app work (#16 to #34 merged there); PR 29 (one process per tab) is open and needs a cache that crosses processes

## For the user to decide
- The tree-construction tests left html5lib-tests in June 2026. They now live in web-platform-tests, under `html/syntax/parsing/resources`. "Parses right" in `goal.html` still names html5lib
- The list of 20 pages, Telugu and Hindi text in v0.1 or v0.2, and a read-only agent mode in v0.1
