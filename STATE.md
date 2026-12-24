# State

Updated 2026-12-24. Agents rewrite this file; `goal.html` says how they work.

**Agent loop: off.** It starts only when the user says so, on the GPU4 OpenCode server.

## v0.1 pass rules
| Rule | State |
|---|---|
| Window under 10 ms | 6 to 9 ms on a private X server, 8 to 11 ms with an idle CPU (cloud machine). Not measured on a real GNOME desktop |
| Page speed, Memory, Looks right | Not started; the 20 pages are not chosen |
| Parses right | Not started |
| Holds up, Safe, Released | Not started |

## Done
- Project setup, `check.sh`, start-time benchmark, empty window

## Running
- Nothing

## Next, in the order of `goal.html`
1. Spike: fetch one Wikipedia page over HTTPS and draw its plain text
2. Choose and save the 20 pages, build the side-by-side checker, measure Chrome at every tab count
3. HTML parser against the public tests

## For the user to decide
- The tree-construction tests left html5lib-tests in June 2026. They now live in web-platform-tests, under `html/syntax/parsing/resources`. "Parses right" in `goal.html` still names html5lib
- The list of 20 pages, Telugu and Hindi text in v0.1 or v0.2, and a read-only agent mode in v0.1
