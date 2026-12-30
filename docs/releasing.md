# A new release

Every version is made the same way, on GitHub. It builds only when you tell it to: with a tag, or with a button.

## 1. Say what is new

In one pull request:

1. Raise `VERSION` in `browser/browser.blood`. It is the only place with the number.
2. Begin `CHANGELOG.md` with a part for it: `## 0.3.0, 2027-01-15` and a line for each thing that a user notices. The release, the package and the software centre show it.

Merge that into `main`.

## 2. Publish it

With the button: **Actions**, **release**, **Run workflow**, branch `main`, **Run workflow**. That builds `main`, makes the tag and publishes.

Or with a tag, on your computer:

    git checkout main && git pull
    git tag v0.3.0 && git push origin v0.3.0

It checks that the tag and `VERSION` are the same, builds, tries the package on Ubuntu 22.04 and 24.04, and puts these on the page of the release:

| File | For |
|---|---|
| `bloodbrowser_0.3.0_amd64.deb` | Debian 12, Ubuntu 22.04 and newer |
| `bloodbrowser-linux-x86_64.tar.gz` | Any Linux with glibc 2.34, into `~/.local` |
| `bloodbrowser-x86_64.AppImage` | The same, one file to run as it is |
| `SHA256SUMS` | To check them: `sha256sum -c SHA256SUMS --ignore-missing` |

If something fails, nothing is published. Mend it, and run it again. A tag that is there already stays: delete it on the page of the tags first, or raise the number.

A build uses the minutes for Actions that your GitHub plan has for private repositories.

## By hand

    python3 tools/pack.py out

makes the same files on your own computer: see "Build" in the README for what it needs, and add `dpkg-dev`. Then **Releases**, **Draft a new release**, a new tag `v0.3.0` on `main`, all files in `out`, and the part of `CHANGELOG.md` as the text.

## The parts

- `tools/pack.py` builds the program and packs all files.
- `packaging/` has what goes into the package: `control`, `copyright`, the entry for the menu and the page for software centres.
- `.github/workflows/release.yml` runs them on GitHub.
