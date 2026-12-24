"""Runs the public HTML tests. Usage: html.py DUMP [NAME...] [--at-least N]
DUMP is the program of src/dump.blood. A NAME shows that file's failures. Fewer than N right answers is a failure; without it, any wrong one is."""
import argparse, glob, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))

def ask(dump, pages):
    """Every (kind, mode, last, bytes) through the dump program in one go."""
    data = b"".join(f"{k} {m} {l} {len(p)}\n".encode() + p for k, m, l, p in pages)
    r = subprocess.run([dump], input=data, capture_output=True, timeout=60)
    assert r.returncode == 0, f"dump failed ({r.returncode}): {r.stderr.decode()[-600:]}"
    out, at = [], 0
    while at < len(r.stdout):
        end = r.stdout.index(b"\n", at); n = int(r.stdout[at:end]); out.append(r.stdout[end + 1:end + 1 + n].decode()); at = end + 1 + n
    return out

MODES = {"Data state": "data", "PLAINTEXT state": "plain", "RCDATA state": "rcdata", "RAWTEXT state": "rawtext", "Script data state": "script", "CDATA section state": "cdata"}

def unescape(x):
    if isinstance(x, str): return re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m[1], 16)), x)
    if isinstance(x, list): return [unescape(y) for y in x]
    return {unescape(k): unescape(v) for k, v in x.items()} if isinstance(x, dict) else x

def token_cases():
    for path in sorted(glob.glob(HERE + "/data/tokenizer/*.test")):
        for t in json.load(open(path)).get("tests", []):
            page, want = (unescape(t["input"]), unescape(t["output"])) if t.get("doubleEscaped") else (t["input"], t["output"])
            if re.search("[\ud800-\udfff]", page): continue  # half a surrogate pair cannot be in a page
            for state in t.get("initialStates", ["Data state"]):
                mode = MODES[state]
                text = ("<![CDATA[" if mode == "cdata" else "") + page
                yield os.path.basename(path), t["description"] + " in " + mode, ("tokens", mode, t.get("lastStartTag", "-"), text.encode()), joined(want)

def joined(tokens):
    """Runs of text as one token, however they were cut."""
    out = []
    for t in tokens:
        if t[0] == "DOCTYPE" and t[1] is None: t = [t[0], "", *t[2:]]  # no name and an empty one are the same doctype
        if t[0] == "Character" and out and out[-1][0] == "Character": out[-1] = ["Character", out[-1][1] + t[1]]
        else: out.append(list(t))
    return out

def run(dump, names, cases, read):
    cases = list(cases); score = {}
    for (file, title, page, want), got in zip(cases, ask(dump, [c[2] for c in cases]), strict=True):
        ok = read(got) == want; good, n = score.get(file, (0, 0)); score[file] = (good + ok, n + 1)
        if not ok and file in names: print(f"--- {file}: {title}\npage {page!r}\nwant {want}\ngot  {read(got)}")
    bad = {f: s for f, s in score.items() if s[0] < s[1]}; right = sum(s[0] for s in score.values())
    print(f"{right} of {len(cases)} pass" + "".join(f"\n  {f}: {n - g} of {n} fail" for f, (g, n) in bad.items()))
    return right

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("dump"); p.add_argument("names", nargs="*"); p.add_argument("--at-least", type=int); a = p.parse_args()
    print("tokens: ", end=""); cases = list(token_cases())
    right = run(os.path.abspath(a.dump), a.names, cases, lambda s: joined(json.loads(l) for l in s.split("\n") if l))
    sys.exit(right < (len(cases) if a.at_least is None else a.at_least))
