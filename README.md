# bloodbrowser

The goal is the fastest and smallest browser there is, with every core part written in [Blood](https://blood-lang.org). [`PLAN.md`](PLAN.md) has the targets, today's numbers next to Chrome and the way there.

It starts from **[Hemoglobin](https://github.com/G-man3207/Hemoglobin) 0.7.3** by Gustaf Ekfeldt, commit `37f513d38859b735dd3e3e11ad94754115b35386` of 30 December 2026. All of its code came in on that day, unchanged. The Git history here says what was changed since. [`HEMOGLOBIN.md`](HEMOGLOBIN.md) is its own README: what it can do, and what it can't yet. The program is still called `hemo`, but counts its versions anew, from 0.1.0 on.

The code that bloodbrowser had before is on the branch `old-main`, and its fuller window, tabs and layout on `desktop` and `layout`.

## Install

For Linux on x86-64 with glibc 2.34 or later (Ubuntu 22.04, Debian 12, Fedora 35 and newer) and a processor with AVX2. Get the newest `bloodbrowser-linux-x86_64.tar.gz` from the [releases](https://github.com/santhoshkammari/bloodbrowser/releases) while signed in to GitHub, as this repository is private. Then:

    mkdir -p ~/.local
    tar -xzf bloodbrowser-linux-x86_64.tar.gz -C ~/.local
    ~/.local/bin/hemo

Desktops find it as "bloodbrowser" after the next sign-in. A newer one goes over it with the same lines; your profile stays. Or take `bloodbrowser-x86_64.AppImage`, one file that runs as it is after `chmod +x`. To take it away: `rm ~/.local/bin/hemo ~/.local/share/applications/hemoglobin.desktop`.

Next to your Chrome, with searches on the real Google. It needs `xvfb` and `xdotool`:

    sudo apt install xvfb xdotool
    sudo python3 ~/.local/share/doc/hemoglobin/race.py --user $USER --only start,search --settle 6 --guess --out race hemo=$HOME/.local/bin/hemo chrome=/usr/bin/google-chrome

## Build

Needs 64-bit Linux, Git, `curl`, Clang 16 or newer and [Blood](https://github.com/anomalyco/blood) 0.0.26. Its makers say that a build takes about 9 minutes and 14 GiB of memory with four processors.

    blood pkg fetch
    blood build hemo.main --lto thin -o ./hemo
    ./hemo --once open "data:text/html,Hello"

The last line prints `Hello`. `./hemo` by itself opens a window. Leave out `--lto thin` for a quicker build and a slower browser. Releases are built with `python3 tools/pack.py out`, which needs clang 20, lld 20 and `squashfs-tools`: it goes by a profile of what runs most, so they are faster.

## Different from Hemoglobin

- Its GitHub workflows are in `.github/workflows-off`, where GitHub doesn't run them. On a private repository they would use up paid minutes with each push.
- It never offers an update, and asks nobody for one. Hemoglobin's own releases would have taken the place of this program. Once bloodbrowser has releases, `RELEASES` and `RELEASE_KEYS` in `browser/newer.blood` say where they are and who signs them.
- Google is the search engine, and for now the only one. It connects to Google when its window shows, when you come back to it and when you type into the address bar, so that a search starts at once. Nothing you type goes there before Enter, unless you turn on "Offer words while I type" in the settings: then Google hears what you type, as in Chrome, and when what you typed is a likely search, its results are there before you press Enter. A private window connects only when you search.
- "Report" on a page that crashed opens the issues of bloodbrowser, not those of Hemoglobin.

## License

[GNU General Public License, version 3](LICENSE), as Hemoglobin. Whoever gets the program from you may also have its source, under the same license. The data about characters and languages is under the [Unicode License](UNICODE-LICENSE.txt), and the patterns that divide words under [licenses of their own](HYPHENS-LICENSE.txt).
