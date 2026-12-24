# bloodbrowser

A web browser for Linux with its own engine, written from zero in [Blood](https://github.com/anomalyco/blood).

Just started: it opens an empty window. `goal.html` holds the goal, the pass rules and the plan, and `STATE.md` what is done.

## Build

Needs 64-bit Linux with X11, Blood 0.0.22 and Clang 16 or newer.

```sh
blood build --opt 3 -o bloodbrowser
./bloodbrowser
```

`./check.sh` runs the tests (needs Python 3 and Xvfb).
