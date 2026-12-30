# Plan

DRAFT: the column "today" waits for our own measurements. Until then it has what others measured, and says who.

The goal, in Santhosh's words: "the fastest browser", which "opens in 5ms, uses 1mb ram, and easily 100 tabs" in "less than 5mb", and "purely written only in blood. every core part."

## The three targets, and what physics says

| Target | Today | Can it hold as worded? | The closest that can, and how we measure it |
|---|---|---|---|
| Opens in 5 ms | to be measured. Old bloodbrowser: 6 to 9 ms for an empty window (its STATE.md) | For the window yes, for a page from the network no: one answer from a server takes 10 to 100 ms | The window with its toolbar on the screen in 5 ms, `window` and `drawn` in `bench/race.py`. A page from this computer in 30 ms, `page` |
| 1 MB of memory | to be measured. Hemoglobin's makers: 43 MiB with one page, without a window | No, with a window: a picture of 1920 x 1080 with 4 bytes a pixel is 8 MB by itself, 1280 x 860 is 4.4 MB | 1 MB of its own while no window is open, and 8 MB plus the picture with an empty tab. PSS over all processes |
| 100 tabs in 5 MB | to be measured | Not with all awake: that is 50 KB for each, less than the text and styles of most pages. Asleep, yes | 99 tabs asleep cost 5 MB together, 50 KB each: address, title, icon, place on the page, what was typed. The one in front costs what its page needs |

## Where the time and the memory go

Read in the code, not measured yet:

- **The toolbar is a website.** `ui/interface.blood` is 266 KB of HTML, CSS and JavaScript in one text. Each window starts a page process for it, which reads all that, runs its scripts and lays it out before the first toolbar shows.
- **Three processes and more for one tab.** The browser, the toolbar, the page, and a spare page that waits for the next tab (`keep_spare` in `browser/browser.blood`).
- **Page processes trade memory for speed.** Theirs comes in pieces of 2 MB (`LARGE_PAGES` in `processes/process.blood`).
- **Tabs fall asleep only when the computer runs out of memory**, and only after ten minutes (`browser/room.blood`). The way to sleep and wake is there already.

## Stages

Each is a pull request or a few, and none is done before `bench/race.py` shows its number on the same computer as before. A stage that makes another number worse by more than 5% says so and why.

| | Stage | What | Number to hit |
|---|---|---|---|
| 1 | Ours | It no longer offers Hemoglobin's releases as updates: `RELEASES` and `RELEASE_KEYS` in `browser/newer.blood`, off until bloodbrowser has releases of its own. Its own name in the window | No request to GitHub at the start |
| 2 | Tabs that sleep | Tabs out of sight sleep after a short while and beyond a number, not only when memory is short. What is left of one is packed, its picture goes | 100 tabs, 99 asleep: 5 MB more than one tab |
| 3 | Nothing in advance | No spare page, no D-Bus, no fonts and no settings read before the first picture, unless that picture needs them | `drawn` halved |
| 4 | A toolbar in Blood | Tabs, address bar and menu drawn by Blood code in the browser process. No page process for them. The rarer sheets, such as settings, may stay pages that start when opened | `drawn` in 10 ms, one process less |
| 5 | The first picture | The window with its last shape is on the screen before anything else begins, as in the old bloodbrowser | `window` in 5 ms |
| 6 | Pages that start ready | A page process is a copy of one that has set itself up already and shares its memory. 2 MB pieces only for pages that grow large | A page in 30 ms, an awake simple page in 5 MB |
| 7 | Always there | A small process without a window waits and opens one at once. The user can switch it off | 1 MB of its own while it waits, `drawn` in 5 ms |
| 8 | Scripts | The interpreter, where Speedometer spends its time. Chrome has a JIT and Hemoglobin has none on purpose: no memory is ever both written by a page and run as code. That stays | Speedometer 3.1: 30 |

## Only Blood

| Not Blood today | Where | What to do |
|---|---|---|
| HTML, CSS and JavaScript of the toolbar, menus and settings | `ui/interface.blood`, `ui/tools.blood` | Stage 4 |
| `stack.c`, two lines for the linker of Windows | `package.blood`, Windows only | Not in the Linux program. Goes when Blood has words for it, or with Windows |
| The C library of the system, called by name | the list `ffi` in `package.blood` | It stays the door to Linux. Those that only copy memory or start threads can go. Whether Blood can do without it entirely is still to be looked up |
| Scripts for making tables, packing and testing: Python, shell, JavaScript, Swift | `tools/`, `.github/`, `bench/` | Not part of the program. Port those that we use |
