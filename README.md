# bloodbrowser

<a href="https://github.com/santhoshkammari/bloodbrowser/stargazers"><img src="https://img.shields.io/github/stars/santhoshkammari/bloodbrowser?style=flat" alt="Stars"></a>
<a href="https://hits.sh/github.com/santhoshkammari/bloodbrowser/"><img src="https://hits.sh/github.com/santhoshkammari/bloodbrowser.svg?label=visits&color=dc1f3a" alt="Visits"></a>

**A small, fast browser for everyday use, written in [Blood](https://blood-lang.org).** It opens at once, blocks ads by itself, YouTube's too, and stays out of your way.

<img src="docs/assets/bloodbrowser-light.webp" width="49%" alt="The window by day: one slim bar with the address in the middle, and three tabs below it"> <img src="docs/assets/bloodbrowser-dark.webp" width="49%" alt="The same window by night">

## Beside Chrome

<!-- numbers -->
| | bloodbrowser 0.10.0 | Chrome 159.0.8154.112 |
|---|--:|--:|
| Open the browser, empty tab ready | **16 ms** | 261 ms |
| Open it with a page | **27 ms** | 326 ms |
| Open a window again after the last one was closed (3) | **10 ms** | 249 ms |
| Open a new tab, until nothing moves | **19 ms** | 263 ms |
| Switch tabs, the same way | **17 ms** | 21 ms |
| Go back, the same way | **9 ms** | 34 ms |
| Open a page with 24 photos (7), the same way | **57 ms** | 79 ms |
| Memory, one page | **36 MB** | 421 MB |
| Memory of its own, one page (5) | **12 MB** | 143 MB |
| Memory, a page with 24 photos (7) | **51 MB** | 438 MB |
| Memory, 100 tabs | **299 MB** | 1,465 MB |
| The same 100 tabs, ten minutes later (4) | **85 MB** | 1,471 MB |
| Work while you read, in ms of each second (6) | **0.1** | 2.8 |
| Open it with Google's front page (1) | **181 ms** | 474 ms |
| Google results after Enter (1), words offered as you type (2) | **17 ms** | 94 ms |
| The same with that turned off | 184 ms | **86 ms** |
| Speedometer 3.1, scripts and pages, more is better | 12.5 | **25.3** |
| Size of the program | **38 MB** | 433 MB |

Measured with version 0.10.0 on 2026-12-31 on a cloud computer with Linux, 4 cores (2.30GHz) and 16 GB. Chrome is Chrome for Testing.
<!-- end of numbers -->

1. On a simulated Google with 40 ms there and back and 100 ms for a search, as that computer can't reach the real one.
2. The setting "Offer words while I type". It is on from the start since 0.4.0, as in Chrome: Google then hears what you type before you press Enter. Chrome was measured with it on in both rows.
3. A small process waits after the last window is closed. It has 1.6 MB of memory of its own, 15 MB with what the system keeps of the program, has no page of yours open, and can be turned off in the settings. Chrome ends with its last window.
4. Tabs that nobody looks at sleep after an hour, and after 10 minutes if there are more than 10. They load again when you go there. That can be turned off in the settings. Chrome is as it is after it was installed.
5. The rest of its memory is mostly the program itself, as it is on the disk. The system can take that back whenever another program needs it.
6. Two tabs that do nothing. That is what a browser takes from the battery while you read.
7. Of 1600 by 1200 pixels each, six in a row. A photo is kept with only as many pixels as it shows.

It isn't a small browser that websites break in: on 4,910 pages of the public [web-platform-tests](https://github.com/web-platform-tests/wpt), picked at random, it passes 99.2 % of the checks that Chrome passes. And none of the 2,288 pages there that were made to bring browsers down did so.

Yours will differ: "Measure it yourself" below runs the same on your computer. [`PLAN.md`](PLAN.md) has the goals, and what is still slow.

| | bloodbrowser | Chrome |
|---|---|---|
| Ads and trackers | Blocked from the start, with a switch for each website | Extensions can |
| Ads in YouTube's films | Blocked, without an extension. Shorts may still show some | Extensions can |
| What you type in the address bar | Goes to Google as you type, unless you turn that off | Goes to Google as you type, unless you turn that off |
| Window | One slim bar, tabs below it, everything else behind one button. Light, dark, or dark for all websites | Tabs, toolbar and side panel |
| Your own layout | Tabs on any side or beside the address, the address above or below, bars that hide, your own buttons, colours, spacing and corners. Layouts have names, go from one to the next with a key, and can be given to others as a file | Some buttons |
| Themes | 32 of blood, 34 famous ones, four plain ones, one for the day and one for the night. Takes those of Chrome, Firefox, Visual Studio Code and Base16 from a file | From its store |
| Search | Google | Any engine |
| Bookmarks | A star, folders, and a bar that you can hide | A star, folders, and a bar that you can hide |
| Tab groups | Sets of tabs with a name. The window shows one at a time, as in Safari, or all in a bar at the side | Colours for tabs in one row |
| Size and font | The window and websites, each with a size and fonts of its own | Websites; the window goes by the system |
| Private windows, passwords, passkeys, history, downloads, find, print, PDF | Yes | Yes |
| Bookmarks and passwords from another browser | Can be taken over from a file or another browser | Yes |
| Each website in a locked process of its own | Yes | Yes |
| Cookies encrypted on the disk, with a key in the keyring | Yes, and what websites keep as well | Cookies |
| Machine code made by websites' scripts | Never: safer, but slower for heavy web apps | Yes, faster |
| Extensions | Most of those for Firefox and Chrome that work with pages, tabs, requests and a small window of their own. [Not all](docs/extensions.md) | Its own |
| AI agents, such as OpenCode | In hidden tabs, signed in as you are where you allow it | With an extension |
| Sync between devices, translation | No | Yes |
| Films with copy protection, as on Netflix | No | Yes |
| Updates | By hand, with each new package | By itself |

**Left out on purpose**, as everyday browsing does without: developer tools, pinned tabs, pages side by side.

**It is young.** Many sites work, some don't, and nobody has audited its security. Don't do your banking in it yet.

## Install

For Linux on x86-64 with glibc 2.34 or later and a processor with AVX2. Get the files from the [releases](https://github.com/santhoshkammari/bloodbrowser/releases) while signed in to GitHub, as this repository is private.

**Ubuntu 22.04, Debian 12 and newer**, in the folder with the download:

    sudo apt install ./bloodbrowser_0.14.0_amd64.deb

It is in the menu as "bloodbrowser", and `hemo` in a terminal. The same line with a newer file updates it, and `sudo apt remove bloodbrowser` takes it away. Your profile stays in both cases, in `~/.local/share/hemo`. If you had put 0.1.0 or 0.2.0 into `~/.local`, take that away first, or it goes on starting in place of this one:

    rm ~/.local/bin/hemo ~/.local/share/applications/hemoglobin.desktop

**Any other Linux:** `tar -xzf bloodbrowser-linux-x86_64.tar.gz -C ~/.local`, then `~/.local/bin/hemo`. Or `bloodbrowser-x86_64.AppImage`, one file that runs as it is after `chmod +x`.

[`docs/releasing.md`](docs/releasing.md) says how a version is made and published, and [`CHANGELOG.md`](CHANGELOG.md) what is new.

## Let OpenCode use it

Once, in a terminal:

    opencode mcp add bloodbrowser --global -- hemo mcp

Then ask OpenCode for something on a website. It works in hidden tabs of your window. Where you were before, the window asks whether it may be you there, once for each website. "Settings", "Privacy" lists what you allowed. When it needs you, such as for a sign-in, it shows you the tab, and "Give it back" lets it go on. Claude Code, Cursor and others that take an MCP server work the same way with the command `hemo mcp`.

## Measure it yourself

Next to your Chrome, with searches on the real Google. It needs `xvfb` and `xdotool`:

    sudo apt install xvfb xdotool
    sudo python3 /usr/share/doc/bloodbrowser/race.py --user $USER --only start,search --settle 6 --out race hemo=/usr/bin/hemo chrome=/usr/bin/google-chrome

## Build

Needs 64-bit Linux, Git, `curl`, Clang 16 or newer and [Blood](https://github.com/anomalyco/blood) 0.0.26. Its makers say that a build takes about 9 minutes and 14 GiB of memory with four processors.

    blood pkg fetch
    blood build hemo.main --lto thin -o ./hemo
    ./hemo --once open "data:text/html,Hello"

The last line prints `Hello`. `./hemo` by itself opens a window. Leave out `--lto thin` for a quicker build and a slower browser. Releases are built with `python3 tools/pack.py out`, which needs clang 20, lld 20, `dpkg-dev` and `squashfs-tools`: it goes by a profile of what runs most, so they are faster.

## Where it comes from

It starts from **[Hemoglobin](https://github.com/G-man3207/Hemoglobin) 0.7.3** by Gustaf Ekfeldt, commit `37f513d38859b735dd3e3e11ad94754115b35386` of 30 December 2026. All of its code came in on that day, unchanged. The Git history here says what was changed since. [`HEMOGLOBIN.md`](HEMOGLOBIN.md) is its own README: what it can do, and what it can't yet. The program is still called `hemo`, but counts its versions anew, from 0.1.0 on.

The code that bloodbrowser had before is on the branch `old-main`, and its fuller window, tabs and layout on `desktop` and `layout`.

### Different from Hemoglobin

- The window is drawn by the browser itself, in Blood: `ui/`. Hemoglobin's was a website of its own, with a process to run it. It is one bar with the address in the middle, tabs below it once there are two, and everything else behind one button, until somebody has it otherwise: `profile/layout.blood` and `ui/frame.blood`.
- Tabs that you don't look at sleep: `browser/room.blood`. Hemoglobin's do so only when the memory of the computer runs short.
- There are no developer tools.
- Extensions of Firefox and Chrome: `extension/` in the browser, `engine/web/script/extension.blood` in pages. An agent of `hemo mcp` works in hidden tabs as the user, once they agreed.
- Themes: `profile/themes.blood` has them as tables of eight colours each, `ui/themes.blood` makes a window of that in which everything can be read, and `ui/themes_in.blood` reads those of others. The famous ones are named after and have the colours of the works of their makers, who are in [`packaging/copyright`](packaging/copyright). None of their code is here.
- Cookies, `localStorage` and databases of websites lie encrypted: `profile/locked.blood`. The websites of Microsoft share the cookies of a sign-in: `home_of` in `net/site.blood`.
- Its spaces are tab groups here: `profile/spaces.blood`. The window and websites can have a size and fonts of their own: `profile/looks.blood`.
- Films on YouTube come without ads: `adblock/films.blood`. Its answers name the ads of a film in a few fields of JSON, and those get another name on their way to the page. The [lists of uBlock Origin](https://github.com/uBlockOrigin/uAssets), which Brave builds on, showed which ones; no code or list of theirs is in here.
- Its GitHub workflows are in `.github/workflows-off`, where GitHub doesn't run them. On a private repository they would use up paid minutes with each push. The one that makes releases runs only for a tag or when somebody presses its button.
- It never offers an update, and asks nobody for one. Hemoglobin's own releases would have taken the place of this program. Once bloodbrowser has releases, `RELEASES` and `RELEASE_KEYS` in `browser/newer.blood` say where they are and who signs them.
- Google is the search engine, and for now the only one. It connects to Google when its window shows, when you come back to it and when you type into the address bar, so that a search starts at once. Google hears what you type before you press Enter, as in Chrome, and when that is a likely search, its results are not only there by then, but drawn as well, by a page that nobody hears a word of before you go there. Addresses don't go to Google. "Offer words while I type" in the settings turns that off, and a private window connects only when you search.
- It connects to where a link leads while the mouse rests on it. A switch in the settings turns that off, and a private window never does it.
- "Report" on a page that crashed opens the issues of bloodbrowser, not those of Hemoglobin.

## License

[GNU General Public License, version 3](LICENSE), as Hemoglobin. Whoever gets the program from you may also have its source, under the same license. The data about characters and languages is under the [Unicode License](UNICODE-LICENSE.txt), and the patterns that divide words under [licenses of their own](HYPHENS-LICENSE.txt).
