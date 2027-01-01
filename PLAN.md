# Plan

The goal, in Santhosh's words: "the fastest browser", which "opens in 5ms, uses 1mb ram, and easily 100 tabs" in "less than 5mb", and "purely written only in blood. every core part."

## Where we start

Hemoglobin 0.7.3 (`37f513d38`), built here, next to Chrome for Testing 159.0.8154.112. Real windows on a private X server of 1920 x 1080, on a cloud computer with 4 cores of 2.3 GHz and 16 GB, on 30 December 2026. Middle of the runs, with the least and the most. Memory is PSS over all processes. `window` is the old bloodbrowser from the branch `old-main`, which opens an empty window and nothing else: what Blood can do at the very least.

| | bloodbrowser today | Chrome | `window` |
|---|--:|--:|--:|
| Page on the screen, later start | **42 ms** (30 to 52) | 247 ms (225 to 271) | |
| Page on the screen, first start ever | 41 ms (35 to 47) | 344 ms (317 to 676) | |
| Page on the screen, nothing in the disk cache | 72 ms (61 to 83) | 541 ms (481 to 612) | |
| Empty tab with its toolbar, later start | 55 ms (50 to 76) | 224 ms (192 to 248) | |
| First pixel of the window, later start with a page | 13 ms (11 to 17) | 170 ms (157 to 195) | 6.5 ms (6.2 to 7.3) |
| No window: start, read a page, end | 14 ms (13 to 15) | 252 ms (219 to 268) | |
| Memory, empty tab | 68 MB | 495 MB | 9 MB |
| Memory, one page | **71 MB** | 452 MB | |
| 100 tabs, all awake | **1,068 MB** | 1,584 MB | |
| 100 tabs, 99 asleep | **76 MB** | 1,508 MB (1) | |
| 100 tabs, until all have loaded | 1.8 s | 1.5 s | |
| Speedometer 3.1, 5 rounds, more is better | 11.8 | 24.2 | |
| On the disk | 37 MB | 433 MB | |

1. Chrome said that it had discarded 99 tabs, but kept their processes for at least the 8 seconds that we waited. Real websites are larger than our test page of 30 KB, and there Chrome gives back more.

15 runs for each start, 5 with an empty disk cache, 3 for memory, one for 100 tabs and for Speedometer. Those last two can be off by some percent. A cloud computer isn't a laptop: do it again on yours, and compare columns, not computers. Chrome for Testing is Google's own build of Chrome without its updates. It has a line about that below its toolbar.

    sudo python3 bench/race.py --user $USER --cold --out bench/results/laptop hemo=./hemo chrome=/usr/bin/google-chrome

`bench/results/` has the raw numbers, the commands and pictures of what was timed.

### With 0.10.0

Raced on the same computer, the numbers are in `README.md` and `bench/results/latest`. New in the race is a page with 24 photos of 1600 by 1200 pixels, six in a row. It is open and still after 57 ms, Chrome's after 79, and takes 51 MB, Chrome 438. With 0.9.0 such a page took 229 MB, as each photo was kept with all of its pixels.

A film in full HD without a graphics card, in milliseconds of work each second: 325 in VP9 (Chrome 348) and 446 in AV1 (Chrome 298). AV1 was at 453 to 648 before, by how fast the computer was in that hour, and side by side it takes a fifth less now. Neither browser loses a picture.

The computer was quicker than on the day of 0.9.0: Speedometer gave us 12.5 and Chrome 25.3. The memory of one page has two states, 8 and 12 MB of its own, by whether a second picture of the window has been given back yet. The median fell on the other side this time, and 0.9.0 does the same when raced again.

On 1,011 pages of [web-platform-tests](https://github.com/web-platform-tests/wpt), picked at random from those that need neither https nor a driver, we pass 20,029 of the 20,322 checks that Chrome passes, 98.6 %. What is missing is spread thin: new proposals such as `Observable`, and corners of old standards. After the release four times as many went through both: of 4,910 pages, 142,735 of 143,944, 99.2 %. Its 2,288 pages that once brought some browser down leave ours standing. So what is still slow counts for more now than what is missing.

### With 0.9.0

Raced on the same computer, the numbers are in `README.md` and `bench/results/latest`. New in the race is what somebody does all day. A new tab is open and still after 21 ms, Chrome's after 627, as it moves in and has more to show. Another tab shows after 22 ms, Chrome's after 24, and going back takes 10 ms, Chrome's 39. With two tabs open that do nothing the browser works 0.1 ms in each second, Chrome 2.7. Page Down is the other way round: our page glides for 263 ms, Chrome's for 163, though ours begins after 3 ms and Chrome's after 13.

The two browsers waited with their 100 tabs side by side this time, each on a screen of its own. 100 tabs take 297 MB, before 278: 0.8.0 took 292 on the same day, so that is the computer, or when each tab gets around to tidying up.

The computer was slow that day: Speedometer gave Chrome 19.5, before 20.6 and in the night before 25.3, and us 9.7.

### With 0.8.0

Raced on the same computer, the numbers are in `README.md` and `bench/results/latest`. New are Google's results 18 ms after Enter, before 42, and 100 tabs that take 82 MB ten minutes later. A page at the start comes after 26 ms as before, but the computer had less time that hour: Chrome took 302 ms for it, before 244, and has 20.6 in Speedometer, before 25.3. In turns with 0.7.0 the page came after 23 ms in place of 26. One of those that sleep shows again 36 ms after somebody goes there: its picture is still here, and the page loads behind it.

The race itself was mended. Its own server had to wait up to 5 ms for the loop that looks at the screen, again and again, which held up pages in both browsers. So the times for a page are not quite those of the races before.

Of the 35 MB that one page takes, about 26 MB are the program itself, as far as it is in memory.

### With 0.7.0

Raced on the same computer, the numbers are in `README.md` and `bench/results/latest`. New is a window from the process that waits after the last one was closed, 10 ms, and what waits for that has 1.6 MB of its own. One page takes 36 MB, before 37, and an empty tab 33, before 35. The page of the first start is there sooner, too.

Where the mouse rests over a page, that is painted one view ahead for the wheel, 4 MB. Whether the page hears of a mouse that never moved depends on which of the two is there first, so the memory of one page can differ by that much from race to race. It goes after 5 seconds now, before after a minute.

Speedometer again, each of its 20 parts by itself: scripts take 51% of our time, and the interpreter's own loop is half of that. Styles take 14%, layout 10%, painting 9%, copying memory 6%. No single place is slow, so small repairs won't close the gap to Chrome. A profile of our own for the build, made from those parts in place of Hemoglobin's, gave 0 to 5%, as much as the runs differ by themselves, and is left out.

### With 0.6.0

Raced on the same computer, the numbers are in `README.md` and `bench/results/latest`. New are the memory of 100 tabs, 301 MB, before 451, and a page in a new tab after 27 ms, before 33. The rest is as in 0.5.0.

### With 0.5.0

Raced on the same computer, the numbers are in `README.md` and `bench/results/latest`. New is the memory of 100 tabs, 451 MB, before 814. The rest is as in 0.4.0. Speedometer went from 11.7 to 13.0, but Chrome's from 21.6 to 26.4 as well: so that is mostly the computer, which had more time that night.

### With 0.4.0

Raced on the same computer, the numbers are in `README.md` and `bench/results/latest`. New are the memory of one page, 37 MB, before 46, and results after Enter as it is installed, 42 ms, before 186.

### With 0.3.0

The window is drawn in Blood. The same computer on the same evening, the middle of 12 starts (8 beside Chrome), 3 runs for memory, one for the tabs and for Speedometer: `bench/results/0.3.0`.

| | 0.3.0 | 0.2.0 | Chrome |
|---|--:|--:|--:|
| Empty tab with its bar, later start | **17 ms** | 63 ms | 337 ms |
| Page on the screen, later start | **37 ms** | 43 ms | 332 ms |
| First pixel of the window, later start with a page | 13 ms | 14 ms | 233 ms |
| Memory, empty tab | **45 MB** | 58 MB | 454 MB |
| Memory, one page | **46 MB** | 62 MB | 419 MB |
| 100 tabs, all awake | **831 MB** | 1,047 MB | 1,482 MB |
| 100 tabs, 99 asleep | **53 MB** | 68 MB | 1,488 MB |
| Speedometer 3.1, 5 rounds, more is better | 10.8 | 10.7 | not run again |

## Google first

"get to the chores of how chrome aka chromium all rednre up the google faster. ( we for now support google only defaut enginer). build deeply core level blood to that ." So this comes before the stages 2 to 8 below.

### How Chrome does it

From its design documents, its blog and the comments in its source. We read how it works and write our own: no line of it comes here.

| | What Chrome does | Do we have it? |
|---|---|---|
| Connected already | It opens a connection to the search engine about 5 seconds after the start and again when that closes, so a search doesn't pay for DNS, TCP and TLS [(source)](https://chromium.googlesource.com/chromium/src/+/HEAD/chrome/browser/navigation_predictor/search_engine_preconnector.cc) | Since 0.1.0 |
| Asked already | While you type, Google's suggestions say which search is likely. Chrome fetches those results, or builds the whole page unseen, and shows it at Enter [(design)](https://www.chromium.org/developers/design-documents/omnibox-prefetch-for-default-search-engines/) | Since 0.2.0, results but not yet the whole page |
| Less to send | One results page is the dictionary that packs the next one: 107 KB become 60 KB in Google's example, and 23% less on average [(blog)](https://developer.chrome.com/blog/search-compression-dictionaries?hl=en) | No |
| The first results fetched ahead | Google's page asks for that with speculation rules, about 60 ms less until the website you pick is there [(blog)](https://developer.chrome.com/blog/search-speculation-rules?hl=en) | No |
| Looks ahead in the HTML | Scripts, styles and pictures are asked for before the parser gets there | Yes, `Page.look_ahead` |
| A process that waits | The next page doesn't wait for a new process | Yes, `keep_spare` |
| Paints while it loads | The top of the results shows before the end of the HTML is there | Partly. To be measured |

### Where we are

Simulated: the cloud computer that we measure on has no way to Google, so `bench/searchlike.mjs` plays www.google.com for both browsers. 40 ms there and back is our assumption for a home line in India to the nearest Google, and 100 ms for the search itself; its first lines say why. A results page has 486 KB of HTML (106 KB packed) and scripts of 247 KB packed. Chrome takes it for Google and does all that it does only there: it connects early, asks before Enter and takes older pages as dictionaries.

From Enter until the results have painted, typed at 90 ms for each key with 300 ms before Enter. Middle of 8 runs, with the least and the most:

| | 0.1.0 | 0.2.0 | 0.2.0, "Offer words while I type" on | Chrome |
|---|--:|--:|--:|--:|
| First search, from an empty tab | 204 ms (193 to 213) | like 0.1.0, not raced | **51 ms** (48 to 77) | 93 ms (87 to 115) |
| Another search | 193 ms (187 to 219) | like 0.1.0, not raced | **44 ms** (38 to 46) | 73 ms (69 to 78) |
| Start with Google's front page | 187 ms (179 to 200) | like 0.1.0, not raced | | 489 ms (471 to 516) |

With that setting off, Google hears nothing before Enter, and 140 of the 204 ms are waiting for its answer. It is on from the start since 0.4.0, as in Chrome. An earlier race had Chrome slower, as the page it got then wasn't Google to it.

On your computer, with the real one:

    sudo python3 bench/race.py --user $USER --only search --settle 6 --out bench/results/laptop hemo=./hemo chrome=/usr/bin/google-chrome

### Stages

| | What | Number to hit, on the stand-in |
|---|---|---|
| G1 (done) | Google is the search engine, and the only one | |
| G2 (done) | Connected already: when the window shows, when you come back to it and when you type. Never in a private window | A first search as quick as another one |
| G3 (done) | Asked already: when Google offers just what you typed, or you are at one of its offers, the results are fetched before Enter. Goes by "Offer words while I type" | Under 60 ms: it is 51 |
| G4 (done, 0.4.0) | Less to send: older results as the dictionary for the next (RFC 9842) | A second search with a third fewer bytes: 71 KB, before 106 KB. On the simulated line, which is as fast for few bytes as for many, it shows 43 ms after Enter, before 45 ms |
| G5 (done, 0.8.0) | Read already: a page reads, runs and paints those results before Enter, behind the one that shows, and what it wants of the world waits until then: `browser/ahead.blood`. All letters share one connection for the words that Google offers | Under 25 ms: it is 16, with 0.3 s between the last letter and Enter, before 50 |
| G6 (begun) | Connected to a result already when somebody clicks it, as the mouse rested on it: `profile/searching.blood`. To come: the first results fetched ahead, when the page asks for it | A click on a new website 85 ms sooner on the simulated line: 211 ms, before 296 |

## The three targets, and what physics says

| Target | Today | Can it hold as worded? | The closest that can, and how we measure it |
|---|---|---|---|
| Opens in 5 ms | 13 ms to the first pixel, 17 ms to an empty tab, 37 ms to a page | The window yes, or nearly: an empty one takes 6.5 ms. A page from the internet no, as one answer from a server takes 10 to 100 ms | The window with its toolbar in 8 ms, and in 5 ms with stage 7. A page from this computer in 20 ms. `window`, `drawn` and `page` in `bench/race.py` |
| 1 MB of memory | 37 MB | Not with a window: a picture of 1280 x 860 with 4 bytes a pixel is 4.4 MB by itself, and 1920 x 1080 is 8.3 MB. Even the empty `window` takes 9 MB, nearly all of it two such pictures | 1 MB of its own while no window is open. With an empty tab 10 MB, pictures included |
| 100 tabs in 5 MB | 831 MB awake. Asleep the 99 others cost **4.7 MB together** | Awake no: that would be 50 KB for each, less than the text and styles of most pages. Asleep **yes**: after a new start, and since 0.8.0 while it runs | Any 99 tabs that nobody looks at cost 5 MB together. The one in front costs what its page needs |

## Where the time and the memory go

- **Three processes for one tab:** the browser with about 20 MB, the page, and a spare one for the next tab (`keep_spare` in `browser/browser.blood`). An empty tab has a page process too, though the browser draws it.
- **Tabs behind the front one keep their picture** as it is for 30 seconds, and the last ones up to 74 MB together, so that going back to them takes no time. After that it is packed: `browser/packed.blood`.
- **Tabs fall asleep only when the computer runs out of memory**, and only after ten minutes (`browser/room.blood`). The way to sleep and wake is there already.

## Stages

Each is a pull request or a few. None goes into `main` before it builds, the tests pass and `bench/race.py` shows no loss on the same computer.

| | Stage | What | Number to hit |
|---|---|---|---|
| 1 (done) | Ours | It never offers Hemoglobin's releases as updates, and asks nobody until bloodbrowser has releases of its own | No request to GitHub at the start |
| 2 (done, 0.3.0) | The first picture in Blood | The toolbar is on the screen at once, drawn by Blood code in the browser process, while the rest starts behind it | `drawn` from 42 to 15 ms |
| 3 (done, 0.8.0) | Tabs that sleep | Hidden tabs give back their picture right away. Since 0.6.0 that is packed after 10 seconds and takes 100 KB, before 630, and the page gives back its stack. Since 0.8.0 they sleep after an hour, and after 10 minutes beyond the tenth, not only when memory is short: `browser/room.blood` | 100 tabs awake: under 750 MB. After they sleep: 5 MB more than one tab. It is 278 MB awake, and 82 MB with 89 asleep |
| 3b (done, 0.5.0) | Fonts once | Each page had a copy of the font files of the system that it shows, 1.5 MB on a simple page. The browser puts them once into memory that all pages may read and none may write: `processes/shelf.blood`. Fonts of websites stay with their page | 100 tabs awake: 100 MB less. It is 127 MB: 671, before 798 |
| 4 (done, 0.3.0) | The whole toolbar in Blood | Tabs, address bar, menus and the empty tab without HTML and JavaScript, piece by piece. The rarer sheets, such as settings, may stay pages that start when opened | One process less: 68 to 45 MB with an empty tab |
| 5 (begun, 0.8.0) | Nothing in advance | No spare page until there was time for it, and nothing read or asked before the first picture that it doesn't need. The process of the first page starts while the window is made, and the scripts for mouse and focus wait until there is something to point at: a page after 23 ms, before 26 | `window` in 8 ms, an empty tab in 25 MB |
| 6 (begun, 0.5.0) | Pages that start ready | From the second page on, a page process is a copy of one that has set itself up already and does nothing else: `processes/ready.blood`. All of them share that memory until they write to it, 2 MB each today. The copy locks itself in as before, before it reads anything. What is weaker: memory lies at the same addresses in all of them, as in Chrome on Linux and Android, so whoever has broken into one page knows where things are in another. Since 0.6.0 she has also read the browser's own style sheets and compiled the built-in scripts that every page or most websites need, 26 of them: `Page.warm`. To come: the first page as well, and what the fonts become | 100 tabs awake: 505 MB, before 694, and 455 since a tab in the back gives back the end of its heap. With 0.6.0 301 MB, and a page in a new tab after 27 ms, before 33. A page in 20 ms, a simple awake one in 5 MB: it is 3 MB |
| 7 (done, 0.7.0) | Always there | A small process without a window waits and opens one at once. The user can switch it off. It starts anew when the last window is closed, so that nothing of the last session is in it: `browser/waiting.blood` | 1 MB of its own while it waits, `drawn` in 5 ms. It is 1.6 MB, and 10 ms, before 14. What is left is mostly the picture itself: 4 MB that are drawn and copied once |
| 8 | Scripts | The interpreter, where Chrome is twice as fast. Hemoglobin has no JIT on purpose: no memory is ever both written by a page and run as code. That stays unless a way with machine code is judged no less safe | Speedometer 3.1: 20 |
| 9 (looked at, 0.3.0) | Others' Blood code | "chekc for blood based anyone did for us". See below: no engine comes in. The time goes to other places than the loop that they make faster | |
| 10 (done, 0.3.0) | YouTube without ads | "have youtube runs without adblock". The list that leaves out ads and trackers learns to do it for the films of YouTube, as Brave does without an extension. A switch for each website | No ad on stand-in pages that work like YouTube's, and none on the real one on Santhosh's laptop (31 December 2026) |
| 11 | Only what everyday browsing needs | Features that nobody misses leave, those first that cost start time or memory. Gone with 0.3.0: the toolbar as a website, the developer tools | Numbers with each version in `CHANGELOG.md` |
| 13 (done, 0.10.0) | Photos as large as they show | A large picture is kept with an eighth, a quarter or half of its pixels on each side if that is enough for where it shows, and one in JPEG is read like that to begin with: `Bitmap.small` in `engine/paint/canvas.blood`. Whoever needs the others gets them from the file: zooming in, scripts, paper, dark pictures | A page with 24 photos of 1600 by 1200: 229 to 65 MB, Chrome 483 |
| 14 (done, 0.11.0) | What every day needs | Bookmarks with a star, folders, a bar and import: `profile/bookmarks.blood`. Tab groups, which are Hemoglobin's spaces without a side: `profile/spaces.blood`, from "Groups without a side" on. Sizes and fonts of the window and of websites: `profile/looks.blood`. A size for the window alone goes through `Display.enlarge`, and `Browser.plain_view` takes it back for pages | A window with nothing chosen starts as fast as in 0.10.0 |
| 15 (done, 0.12.0) | The window as everybody wants it | `profile/layout.blood` has what the user can say, as words in a file, and whatever such a file says a window with an address and a menu comes out. `ui/frame.blood` turns that into places for the bars, and everything else asks it. A new bar or button belongs there, and into the test that goes through all layouts | A window with the usual layout starts as fast as in 0.11.0 |
| 16 (done, 0.13.0) | Themes, and sign-ins that last | `profile/themes.blood`: a theme is eight colours, and one more is one more line there. Icons for bookmarks: `browser/icons.blood`. Sign-ins of Microsoft's websites: `home_of` in `net/site.blood`. The lock on what websites keep: `profile/locked.blood`. Not in it: what caches keep, and the files that websites make for themselves, aren't locked | Every theme passes the test for words that can be read. A start takes as long as in 0.12.0 |
| 17 (done, 0.14.0) | Agents in the user's browser, and extensions | `hemo mcp` works in hidden tabs as the user, who is asked once for each website: `agent/`. Extensions of Firefox and Chrome: `extension/`, `engine/web/script/extension.blood`. Not in it: `declarativeNetRequest`, `debugger`, native messages, and a process of its own for what extensions have in a page | OpenCode's own Browse extension runs. Without extensions a start takes as long as in 0.13.0 |
| 12 (after the memory work of 0.4.0) | Faster paths for scripts | From [pull request 826 of blood-browser](https://github.com/context-dot-dev/blood-browser/pull/826), another browser in Blood. See "Faster paths for scripts" below | Speedometer 3.1: more than 11.7, with each path measured by itself |

## Script engines in Blood by others

Looked at on 30 December 2026. Times are over the 28 small programs that bloodjs brings along, next to ours on the same computer, less is better. `bench/results/scripts-2026-12-30`.

| | License | Time, ours = 1 | What it says of itself |
|---|---|--:|---|
| Ours, an interpreter | GPL-3.0 | **1.00** | |
| [bloodjs](https://github.com/bona-sh/bloodjs) `b97ce149`, interpreter | MIT | 0.97 | 74.6% of Test262. "Use the portable VM for untrusted code" |
| bloodjs, machine code | MIT | **0.15** | Its makers don't want it to run scripts that nobody trusts |
| [v8-blood](https://github.com/yvescomputer/v8-blood) `4ea6687`, machine code | BSD-3-Clause | not measured here | A port of V8, on a level with Node in small programs, 1.5 to 2 times slower in real libraries. No `Intl`, no WebAssembly. "Don't give it code you don't trust" |
| [ichor](https://github.com/terror/ichor) `7e2d45b`, machine code | CC0-1.0 | not measured here | All of Test262. For Blood 0.0.19 |
| Node 24 | | 0.21 | |
| Node 24 without machine code | | 1.16 | |

**None of them comes in.**

- As an interpreter ours is as fast as theirs, and as fast as V8's.
- Machine code would need what the kernel forbids to a page today: memory that is written and then runs. `processes/sandbox.blood` ends a page that asks for it. To allow that is less safe than now, and the makers of bloodjs and v8-blood themselves say not to give it scripts that nobody trusts.
- It would help less than it seems. In Speedometer 3.1 the loop of the interpreter takes 28% of the time, everything of the script engine together 51%, memory 12%, styles 7%, painting 6% and layout 6%. If that loop took no time at all the score would go from 10.8 to 15. Six times as fast makes it 14.

**So the time is better spent on the other 72%:** memory for short-lived objects, the collector, and the copies of whole pages when a script goes from one frame to another (`turn_to`, 2.4%).

## Faster paths for scripts

Santhosh sent [pull request 826 of blood-browser](https://github.com/context-dot-dev/blood-browser/pull/826): "Might help. Keep in plan". It was read, commit `e00b25f`, and not run yet. It is under the MIT License, which lets its parts come in with credit.

1. **First what needs no machine code**, as that leaves the sandbox of a page as it is: its paths for JSON, regular expressions and chains of array methods, for the width of an inline box in CSS, and for reads of `offsetWidth`. Each is measured on Speedometer and on scripts of real pages, and only what wins comes in. Its commits also mend wrong results in these paths, so its tests come along.
2. **Then its machine code**, against the reason why bloodjs stayed out: `processes/sandbox.blood` ends a page that asks for memory which can run. This one is narrower. Only hot loops with numbers and callbacks of arrays are compiled, from a fixed list of at most 56 operations that is checked first, and memory is written once and then only read and run. Its own notes say that this "does not make untrusted content safe".
   - If it needs the sandbox loosened, it stays out, and the reason is written here.
   - One way to look at: another process, as locked in as the page, makes the code, and the page only gets it to read and run. The kernel would have to let a page map such memory, but still never write to it. What that costs in memory and start time is to be measured, and Santhosh hears of it before it ships.
   - The part that writes the machine code is 1,860 lines of C there. Here it would be written in Blood.

Measured on 31 December 2026, 0.4.0 beside Chrome 159 on the same computer. How many times as long ours takes for the same work:

| JSON.parse | JSON.stringify | Find all in a long text | Many short tests of a pattern | filter, map, reduce | Loop with numbers | Text from single letters | Building a list of elements |
|--:|--:|--:|--:|--:|--:|--:|--:|
| 1.5 | 1.2 | 1.5 | 5 | 2.3 | 19 | 5 | 1 |

- **The paths without machine code have little left to give.** JSON, patterns and callbacks already run in native code or by the shortest way that the interpreter has. A callback of `map` takes 14 ns, and a test of a pattern on a short text 125 ns.
- **Loops with numbers are the gap, and only machine code closes it.** One turn of that loop is about four instructions of the interpreter, 13 ns, and in Chrome less than 1 ns.
- **A way that leaves the lock of a page as it is:** when a page is born, before it locks itself in, it gets a piece of shared memory that it can read and run, and never write. A helper of its own, locked in as well, has the same memory to write, but not to run. The page sends it the instructions of a hot loop, the helper checks them, writes the machine code, and answers. No page may ask the kernel for anything that it may not ask for today. What stays as a risk is a mistake in the part that writes the code. That is why it takes only numbers and its own registers, no addresses, and checks every bound.
- **What it costs:** one more small process for each page that has a hot loop, which goes again after some seconds, and about 2,000 lines of Blood. Pages without such loops, which is most of them, pay nothing. It would help games, charts, pictures and films in scripts, and Speedometer probably by a few percent only. Nothing of this is built yet.
- Santhosh hears of it before a version with it comes out.

## Only Blood

| Not Blood today | Where | What to do |
|---|---|---|
| `stack.c`, two lines for the linker of Windows | `package.blood`, Windows only | Not in the Linux program. Goes when Blood has words for it, or with Windows |
| The C library of the system, called by name | the list `ffi` in `package.blood` | It stays the door to Linux. Those that only copy memory or start threads can go. Whether Blood can do without it entirely is still to be looked up |
| Scripts for making tables, packing and testing: Python, shell, JavaScript, Swift | `tools/`, `.github/`, `bench/` | Not part of the program. Port those that we use |
