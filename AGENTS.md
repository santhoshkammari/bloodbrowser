# Working on bloodbrowser

A web browser for Linux in [Blood](https://github.com/anomalyco/blood) 0.0.22 (pinned in `package.blood`). It speaks X11 over the socket and draws into shared memory: no toolkit, no GPU, no other libraries. Pages run in `bloodengine`, one process per tab, when that program is there; else in the small engine in `src`. Everything is Blood: no JavaScript of ours, no web page as user interface. `goal.html` holds the goal, the pass rules and how agents work. `STATE.md` holds what is done and what is next.

## Commands
- Fast set, for every change: `./check.sh` (check, lint, unit tests, build, parser, window, pairs and harm tests; about 40 seconds today, 60 at most)
- Full set, before every merge: `./check.sh full` (adds the start time and the layout tests; 5 minutes at most). It needs a clone of web-platform-tests in `$WPT`, or beside this folder
- Start time: `python3 bench/start.py ./bloodbrowser`; `--gap 0.15` for an idle CPU, `--display :0` for a real desktop

Needs Blood 0.0.22, Clang 16 or newer, Python 3 and Xvfb. No Python packages.

- The page engine: `engine/build.sh` makes `./bloodengine` once (minutes, up to 21 GB of memory, so better on a big machine; Blood 0.0.21 comes by itself). `BLOODBROWSER_ENGINE=PATH` takes another one, and `BLOODBROWSER_ENGINE=` none

## Where things are
- `src/shell`: the window over `bloodengine`. `shell` (tabs, and what engines say), `engine` (one engine: start, messages, end), `keys` (keys as the engine wants them), `bars` (drawing), `act` (keys, pointer, menus), `main` (start and loop)
- `engine`: what we add to github.com/context-dot-dev/blood-browser: `engine.patch`, and the new files under `pkg`. `pkg/app/desktop.blood` holds the other end of the messages. A length, a kind and a window number, then JSON, over a socket pair; pictures go through shared memory, one at a time
- `src/main.blood`: start, event loop, and the loaders that fetch beside it
- `src/x11.blood`: the window, its events and showing a frame. `src/input.blood`: keys, pointer, clipboard. `src/os.blood`: the libc calls
- `src/html`: the parser. `token` (the tokenizer), `dom` (the document), `build` (the tree builder's state and shared steps) and its rules in `head`, `body`, `format` (`<b>`, `<a>`), `table`, `foreign` (SVG, MathML, framesets). `entity_table` is made by `tools/entities.py`, do not edit it
- `src/css`: `token`, `length`, `color`, `select` and `match` (selectors), `media`, `sheet`, `style` (what a box looks like, and what is inherited), `apply`, `boxes`, `back`, `grid`, `count` (one declaration into a style), `hints` (old attributes), `own` (the browser's own sheet), `cascade` (which rule wins), `paints` (inside drawings)
- `src/layout`: `tree` makes boxes from elements, `mend` adds those that the page left out, `flow` stacks blocks, `lines`, `pieces` and `row` set text, `floats`, `flex`, `grid` and `place`, `table`, `cells` and `share` (shared borders), `loose` (absolute boxes), `measure` (how wide things want to be), `text` (find and copy), `hit` (what is under the pointer)
- `src/draw`: `gfx` (the canvas), `raster` and `outline` (letters), `font`, `woff`, `picture`, and painting a page: `brush`, `back`, `border`, `paint`
- `src/web`: `url`, `get` (one fetch), `charset` (`letters` is made by `tools/charsets.py`), `load` (a page with its sheets), `drawing` (`<svg>` in a page)
- `src/app`: `app` (tabs, history, loads), `view` (one page), `act` (keys and pointer), `top` (the bars), `pick` (selection and find), `edit` (a line that is typed in)
- `src/dump.blood` and `src/shoot.blood`: programs for the tests. `dump` writes what the parser makes of small pages; `shoot` draws a page into a PNG, or compares two
- `tests/html.py`: the public parser tests (`html.py build/dump NAME` shows what fails in one file; data in `tests/data`). `tests/layout.py`: the public layout tests, from a clone of web-platform-tests; `tests/data/layout-wrong.txt` lists those known to be wrong, and `--keep` rewrites it. `tests/pairs.py`: small pages that must look like simpler ones. `tests/harm.py`: pages made to hurt. `tests/window.py`: the real program with the small engine on private X servers, with `tests/x.py` as the X client. `tests/shell.py`: the same with `bloodengine`
- `tools/save.py`: saves a web page to a folder, to open it without the web

## Rules
- The rules in `goal.html` under "What agents may not do" and "Limits and stopping" hold for every change
- Write the test with the code, and see it fail once before trusting it
- Blood unit tests go next to the code. How a page looks goes in `tests/pairs.py`, what a person does in `tests/window.py`, and a page that hangs or crashes in `tests/harm.py`
- Never print to standard output: `BLOODBROWSER_ONCE=1` prints `shown` there after the first frame, and the benchmark waits for it
- Start-up is counted in microseconds. Run `bench/start.py` before and after touching `main`, `x11`, `gfx` or `font`
- Bytes from the web may say anything. Every loop over them needs an end, every list a limit, and every index a check: a Blood trap closes the whole browser
- No file may be read for a page from the web (`web.may_read`). In the shell only `Shell.go` starts an engine that may read files: never hand it an address that a page chose without looking at its scheme

## Learned
One line for each bug that reached main, or that a reviewer had to find, on how to avoid it.
- A place in a text (a byte) is only good for the very same text: after a new layout, compare the texts, not their number
- Searching backwards through ancestors inside a search through ancestors is exponential. Return how far a failure holds
- A limit on one table, picture or glyph is no limit when a page has 400 of them: count for the page
- Read a whole declaration before changing the style; one part that is not understood spoils all of it
- A test must stand on both sides of a limit: with 4 loaders, a test with 3 slow pages shows nothing
- A picture of an error page also has a size and a speed: look at the page before writing down a number about it
