"""Runs the layout tests of web-platform-tests that need no script. Usage: layout.py SHOOT WPT [NAME] [--keep]
Each test draws two pages that must look the same. SHOOT is the program of src/shoot.blood. WPT is a clone of
https://github.com/web-platform-tests/wpt; the list was made at commit 7b578f6372269ffbc590c59e89072c7aaacaf017 with the folders
css/CSS2 css/css-flexbox css/css-grid css/css-tables css/reference css/support fonts.
The tests in data/layout-wrong.txt are known to be wrong. A wrong one that is not in it is a failure. --keep writes the list anew.
NAME runs only the tests with this text in their address, and lists the wrong ones."""
import argparse, collections, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

LIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data/layout-wrong.txt")
SETS = ["css/CSS2", "css/css-flexbox", "css/css-tables", "css/css-grid"]

def link(a, b):
    try: os.link(a, b)
    except OSError: shutil.copyfile(a, b)

def prepare(wpt, to):
    """A tree of links to the tests, in which addresses that start at the root of the site start at the tree."""
    for d in SETS + ["css/reference", "css/support", "fonts"]: shutil.copytree(f"{wpt}/{d}", f"{to}/{d}", copy_function=link)
    cases = []
    for d, _, files in os.walk(to):
        for f in files:
            p = os.path.join(d, f)
            if not f.endswith((".html", ".htm", ".xht", ".css")): continue
            text = open(p, encoding="utf-8", errors="surrogateescape").read()
            own = re.sub(r"""((?:href|src|data)=["']?|url\(["']?|@import ["'])/(?=css/|fonts/)""", rf"\1{to}/", text)
            if own != text: os.remove(p); open(p, "w", encoding="utf-8", errors="surrogateescape").write(own)
            tag = re.search(r"""<link[^>]*rel=["']?match["']?[^>]*>""", own); name = tag and re.search(r"""href=["']?([^"'\s>]+)""", tag[0])
            if not name or "<script" in own or not p[len(to) + 1:].startswith(tuple(SETS)): continue
            other = os.path.normpath(os.path.join(d, name[1]))
            if os.path.exists(other): cases.append((other, p))
    return sorted(cases)

def draw(shoot, cases):
    """How many pixels differ in each case; -1 when the program ended or hung on it."""
    out = {}
    while cases:
        try: text = subprocess.run([shoot, "same", "800", "600"] + [x for r, t in cases for x in (t, r)], capture_output=True, text=True, timeout=60).stdout
        except subprocess.TimeoutExpired as e: text = (e.stdout or b"").decode()
        lines = [l.rpartition(" ") for l in text.splitlines()]
        for p, _, n in lines: out[p] = int(n)
        if len(lines) < len(cases): out[cases[len(lines)][1]] = -1
        cases = cases[len(lines) + 1:]
    return out

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("shoot"); p.add_argument("wpt"); p.add_argument("name", nargs="?", default=""); p.add_argument("--keep", action="store_true"); a = p.parse_args()
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(os.cpu_count()) as ex:
        cases = [c for c in prepare(a.wpt, tmp) if a.name in c[1]]
        got = {t[len(tmp) + 1:]: n for part in ex.map(lambda i: draw(os.path.abspath(a.shoot), cases[i:i + 100]), range(0, len(cases), 100)) for t, n in part.items()}
    wrong = sorted(t for t, n in got.items() if n); score = collections.Counter(s for t in got for s in SETS if t.startswith(s + "/")); bad = collections.Counter(s for t in wrong for s in SETS if t.startswith(s + "/"))
    for s in score: print(f"{score[s] - bad[s]:6} of {score[s]} right in {s}")
    if a.name: print(*(f"{got[t]:8} {t}" for t in wrong), sep="\n"); sys.exit()
    if a.keep: open(LIST, "w").write("\n".join(wrong) + "\n")
    known = set(open(LIST).read().split("\n")); lost = [t for t in wrong if t not in known]; won = [t for t in known if t and not got.get(t, 1)]
    for t in lost: print("newly wrong:", t)
    if won: print(f"{len(won)} are right now that were wrong; --keep writes the list anew")
    if not got: print("no tests found")
    dead = [t for t in wrong if got[t] < 0]
    for t in dead: print("the program ended on:", t)
    sys.exit(bool(lost or dead or not got))
