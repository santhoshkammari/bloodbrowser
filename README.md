# bloodbrowser

The goal is the fastest and smallest browser there is, with every core part written in [Blood](https://blood-lang.org). [`PLAN.md`](PLAN.md) has the targets, today's numbers next to Chrome and the way there.

It starts from **[Hemoglobin](https://github.com/G-man3207/Hemoglobin) 0.7.3** by Gustaf Ekfeldt, commit `37f513d38859b735dd3e3e11ad94754115b35386` of 30 December 2026. All of its code came in on that day, unchanged. The Git history here says what was changed since. [`HEMOGLOBIN.md`](HEMOGLOBIN.md) is its own README: what it can do, and what it can't yet. The program is still called `hemo`.

The code that bloodbrowser had before is on the branch `old-main`, and its fuller window, tabs and layout on `desktop` and `layout`.

## Build

Needs 64-bit Linux, Git, `curl`, Clang 16 or newer and [Blood](https://github.com/anomalyco/blood) 0.0.26. Its makers say that a build takes about 9 minutes and 14 GiB of memory with four processors.

    blood pkg fetch
    blood build hemo.main --lto thin -o ./hemo
    ./hemo --once open "data:text/html,Hello"

The last line prints `Hello`. `./hemo` by itself opens a window. Leave out `--lto thin` for a quicker build and a slower browser.

## Different from Hemoglobin

- Its GitHub workflows are in `.github/workflows-off`, where GitHub doesn't run them. On a private repository they would use up paid minutes with each push.
- It never offers an update, and asks nobody for one. Hemoglobin's own releases would have taken the place of this program. Once bloodbrowser has releases, `RELEASES` and `RELEASE_KEYS` in `browser/newer.blood` say where they are and who signs them.
- "Report" on a page that crashed opens the issues of bloodbrowser, not those of Hemoglobin.

## License

[GNU General Public License, version 3](LICENSE), as Hemoglobin. Whoever gets the program from you may also have its source, under the same license. The data about characters and languages is under the [Unicode License](UNICODE-LICENSE.txt), and the patterns that divide words under [licenses of their own](HYPHENS-LICENSE.txt).
