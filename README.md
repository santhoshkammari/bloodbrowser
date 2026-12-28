# bloodbrowser

A fast web browser for Linux, all of it in [Blood](https://github.com/anomalyco/blood).

The window is our own: tabs, an address bar that also searches, history while it is open, find, zoom, menus, downloads. Each tab's page runs in a program of its own, `bloodengine`: the engine of [blood-browser](https://github.com/context-dot-dev/blood-browser) (MIT), with JavaScript, forms and cookies, and a small addition of ours in `engine/`. Without `bloodengine` the window uses the small engine in `src`, which only reads pages. `goal.html` holds the goal, the pass rules and the plan, and `STATE.md` what is done and measured.

Not there yet: video and sound, choosing a file to upload, `alert` and `confirm` boxes, printing, extensions, and keeping history or cookies after the window closes.

**It is not safe for private things.** The code for HTTPS is Blood's own, and nobody has audited it. Do not type passwords or card numbers.

## Build

Needs 64-bit Linux with X11 (or XWayland), Blood 0.0.22 and Clang 16 or newer.

```sh
blood build --opt 3 -o bloodbrowser
engine/build.sh                # makes ./bloodengine; takes minutes and up to 21 GB of memory, once
./bloodbrowser                 # an empty tab
./bloodbrowser example.org     # or an address, a file, or words to search for
```

| Keys | |
|---|---|
| Ctrl+L, Ctrl+F | address, find on the page |
| Ctrl+T, Ctrl+W, Ctrl+Tab | new tab, close it, next one |
| Ctrl+Shift+T, Ctrl+1 to Ctrl+9 | the tab closed last, a tab by its place |
| Alt+Left, Alt+Right, Ctrl+R | back, forward, load again |
| Ctrl++, Ctrl+-, Ctrl+0 | larger, smaller, as it was |
| Ctrl+A, Ctrl+C | select all, copy |

A middle click on a link opens it in a tab behind this one. `./check.sh` runs the tests (needs Python 3 and Xvfb).
