# Working on bloodbrowser

A web browser for Linux with its own engine, in [Blood](https://github.com/anomalyco/blood) 0.0.22 (pinned in `package.blood`). It speaks X11 over the socket and draws into shared memory: no toolkit, no GPU, no other libraries. `goal.html` holds the goal, the pass rules and how agents work. `STATE.md` holds what is done and what is next.

## Commands
- Fast set, for every change: `./check.sh` (check, lint, unit tests, build, window tests; about 2 seconds today, 60 at most)
- Full set, before every merge: `./check.sh full` (adds the start time; 5 minutes at most)
- Start time: `python3 bench/start.py ./bloodbrowser`; `--gap 0.15` for an idle CPU, `--display :0` for a real desktop

Needs Blood 0.0.22, Clang 16 or newer, Python 3 and Xvfb. No Python packages.

## Where things are
- `src/main.blood`: start and event loop
- `src/x11.blood`: the window, its events and showing a frame. `src/os.blood`: the libc calls
- `src/gfx.blood`: the canvas that everything is drawn on
- `src/html/token.blood`: the HTML tokenizer. `src/html/entity.blood`: character references; its table is made by `tools/entities.py`, do not edit it
- `src/html`: `dom` (the document), `build` (the tree builder's state and shared steps), and its rules in `head`, `body`, `format` (`<b>`, `<a>`), `table`, `foreign` (SVG, MathML, framesets)
- `src/dump.blood`: a second program for the tests; it writes what the engine makes of many small pages
- `tests/html.py`: runs the public HTML tests through it. `html.py build/dump NAME` shows what fails in one file. `tests/data` holds the tests, copied from html5lib-tests (`tokenizer`) and web-platform-tests (`tree`, without the tests that run scripts)
- `tests/window.py`: runs the real program on private X servers. `tests/x.py`: the X client it looks with

## Rules
- The rules in `goal.html` under "What agents may not do" and "Limits and stopping" hold for every change
- Write the test with the code, and see it fail once before trusting it
- Blood unit tests go next to the code. What a person would see goes in `tests/window.py`
- Never print to standard output: `BLOODBROWSER_ONCE=1` prints `shown` there after the first frame, and the benchmark waits for it
- Start-up is counted in microseconds. Run `bench/start.py` before and after touching `main`, `x11` or `gfx`
- bloodsheet (github.com/santhoshkammari/bloodsheet) already has fonts, text, keys, pointer and clipboard in `src/`. Bring a part over when a task needs it, not before

## Learned
One line for each bug that reached main, on how to avoid it. None yet.
