# A new release

Every version is made the same way, on GitHub. It builds only when you tell it to: with a tag, or with a button.

## 1. Say what is new

In one pull request:

1. Raise `VERSION` in `browser/browser.blood`. It is the only place with the number.
2. Begin `CHANGELOG.md` with a part for it: `## 0.3.0, 2027-01-15` and a line for each thing that a user notices. The release, the package and the software centre show it.

3. Race it against Chrome and fill the table of `README.md` with that. Build the version first (`python3 tools/pack.py out`), leave the computer alone meanwhile, and take the same Chrome for both. It takes about 40 minutes, half of it for the tabs that fall asleep:

       O=bench/results/latest; B="hemo=PATH/TO/hemo chrome=PATH/TO/chrome"
       sudo python3 bench/race.py --user $USER --out $O --only start,memory,tabs --runs 12 --later 620 $B
       sudo python3 bench/race.py --user $USER --out $O --only moments,idle --runs 8 $B
       sudo python3 bench/race.py --user $USER --out $O --only scripts --iterations 10 --speedometer FOLDER $B
       G="--user $USER --only search --runs 8 --gap 0.2 --settle 6 --front 2277cc --settings $(cat KEY-HASH)"
       sudo python3 bench/race.py $G --out $O/search-off --searches front,new,again --guess off $B
       sudo python3 bench/race.py $G --out $O/search-on --searches new,again --guess on $B
       python3 bench/table.py

   The two about searches need the simulated Google: the first lines of `bench/searchlike.mjs` say how to start it, and
   `openssl x509 -in CERTIFICATE.pem -pubkey -noout | openssl pkey -pubin -outform der | openssl dgst -sha256 -binary | base64` prints what goes into KEY-HASH. Look at the pictures of the window in `docs/assets/bloodbrowser-*.webp`, too, and make new ones if it looks different by now.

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
