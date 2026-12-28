# bloodbrowser

A web browser for Linux with its own engine, written from zero in [Blood](https://github.com/anomalyco/blood).

It opens web pages: text, pictures, web fonts, tables, flexbox and grid. It has tabs, an address bar that also searches, back and forward, reload, zoom, find on the page, and selecting and copying text. It has no JavaScript, forms cannot be used, and nobody can sign in anywhere. `goal.html` holds the goal, the pass rules and the plan, and `STATE.md` what is done and measured.

**It is not safe for private things.** The code for HTTPS is Blood's own, and its authors call it unaudited. Use it to read public pages.

## Build

Needs 64-bit Linux with X11 (or XWayland), Blood 0.0.22 and Clang 16 or newer.

```sh
blood build --opt 3 -o bloodbrowser
./bloodbrowser                 # an empty tab
./bloodbrowser example.org     # or an address, a file, or words to search for
```

| Keys | |
|---|---|
| Ctrl+L, Ctrl+F | address, find on the page |
| Ctrl+T, Ctrl+W, Ctrl+Tab | new tab, close it, next one |
| Alt+Left, Alt+Right, Ctrl+R | back, forward, load again |
| Ctrl++, Ctrl+-, Ctrl+0 | larger, smaller, as it was |
| Ctrl+A, Ctrl+C | select all, copy |

A middle click on a link opens it in a tab behind this one. `./check.sh` runs the tests (needs Python 3 and Xvfb).
