"""Draws pages made to hurt: each must be done in time and in little memory, whatever it shows. Usage: harm.py SHOOT [NAME]"""
import os, resource, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor

div = lambda style, n, inside="x": f"<div style='{style}'>" * n + inside
css = lambda s, body="<p>x<p>y": f"<style>{s}</style>{body}"
SVG = "<svg xmlns='http://www.w3.org/2000/svg' "

PAGES = {
    # Styles
    "open-url": css('p{background:url("é'), "font-style": css("@font-face{font-style:;font-family:x;src:url(a)}"), "light-dark": css("p{color:light-dark()}"),
    "siblings": css("b" + " ~ i" * 12 + "{color:red}", "<i>x</i>" * 200), "is-in-is": css(":is(:is(:is(x *) *) *) *{color:red}", "<div>" * 60),
    "var-tree": css("p{--a0: ;" + "".join(f"--a{i}:" + f"var(--a{i-1})" * 10 + ";" for i in range(1, 20)) + "color:var(--a19)}"), "var-loop": css("p{--a:var(--b);--b:var(--a);color:var(--a)}"),
    "repeat": css("p{display:grid;grid-template-columns:repeat(1000,[a] repeat(1000,[a] repeat(1000,[a] 1px)))}"), "repeat-names": css("p{display:grid;grid-template-columns:repeat(100000," + "[a]" * 1000 + "1px)}"),
    "nth": css("p:nth-child(-9223372036854775808n){}"), "font-size": "<font size='+9223372036854775807'>x", "ids": css("#a" * 70000 + "{color:red}"),
    "color-depth": css("p{color:" + "color-mix(in srgb," * 20000 + "}"), "light-dark-depth": css("p{color:" + "light-dark(" * 20000 + "}"), "calc-depth": css("p{width:" + "calc(" * 20000 + "}"),
    "stripes": css("tr:nth-child(even){color:red} tr:last-child{color:blue}", "<table>" + "<tr><td>x" * 20000), "vars-each": css(":root{" + "".join(f"--v{i}:{i};" for i in range(1500)) + "}", "".join(f"<p style='--i:{i}'>x" for i in range(5000))),
    # Sizes
    "far-left": div("margin-left:calc(-1*1000000000*1000000000*1000000000px);background:red", 1), "far-text": "<textarea style='margin:-10px calc(-1*1e9*1e9*1e9px)'>x</textarea>",
    "wide-border": div("border:calc(1000000000*4px) solid;border-left-color:red", 1), "em": css("p::after{content:'';position:absolute;border-top:1e8em solid red;border-right:1e9em solid blue}"), "scale": div("transform:scale(100);background:red", 9),
    "round": div("width:200000px;height:200000px;border-radius:50%;background:red", 1), "round-border": "<input style='padding:1e5px;border-radius:50%'>", "dots": "<table><td style='border:1e5px dotted lime'>x", "dots-long": div("border:1px dotted red;width:1000000000px", 1),
    # Layout
    "flex": div("display:flex", 60), "flex-wrap": div("display:flex;flex-wrap:wrap", 60), "flex-column": div("display:flex;flex-direction:column;height:100%", 60), "inline-flex": div("display:inline-flex", 60), "grid": div("display:grid;height:100%", 60),
    "pinned": div("position:absolute;top:0;bottom:0", 60), "pinned-in-flex": div("display:flex", 60, "<b style='position:absolute'>x"), "tables": "<table><td>" * 60 + "x", "inline-block": div("display:inline-block", 60), "floats-in": div("float:left", 60),
    "nowrap": div("white-space:nowrap", 1, "word " * 60000), "pre": "<pre>" + "{a:1,b;c} " * 20000, "long-word": div("width:300px;overflow-wrap:break-word", 1, "x" * 300000), "floats": "<i style='float:left;width:9px;height:9px'></i>" * 20000,
    "collapse": "<table border=1 style='border-collapse:collapse'>" + "<tr><td colspan=1000>" * 30000, "span": "<table>" + "<tr><td colspan=1000 rowspan=65000>x" * 300, "deep": "<div>" * 5000 + "x", "deep-inline": "<span>" * 5000 + "x",
    # Drawings
    "masks": "<svg>" + "<g mask='url(#z)'><path d='M0 0h9'/></g>" * 30000, "uses": "".join("<svg><use href='#a9'/></svg>" for _ in range(3000)) + "<p>x" * 20000 + "<svg><symbol id=a9><path d='M0 0h9'/></symbol></svg>", "large-svgs": "<svg width=8000 height=8000><path d='M0 0h9'/></svg>" * 60,
}

def limits(): resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30)); resource.setrlimit(resource.RLIMIT_CPU, (10, 10))

def draw(shoot, folder, name):
    p = os.path.join(folder, name + ".html"); open(p, "w").write("<!doctype html>" + PAGES[name]); t = time.time()
    r = subprocess.run([shoot, "800", "600", p, "-"], capture_output=True, text=True, preexec_fn=limits)
    return name, r.returncode, time.time() - t, r.stderr.strip().split("\n")[0][:150]

if __name__ == "__main__":
    want = [n for n in PAGES if len(sys.argv) < 3 or sys.argv[2] in n]
    with tempfile.TemporaryDirectory() as d, ThreadPoolExecutor(max(os.cpu_count() // 2, 1)) as ex: got = list(ex.map(lambda n: draw(os.path.abspath(sys.argv[1]), d, n), want))
    bad = [g for g in got if g[1] or g[2] > 3]
    for name, code, took, why in bad if len(sys.argv) < 3 else got: print(f"{name}: ended with {code} after {took:.1f} s {why}")
    print(f"hurtful pages: {len(got) - len(bad)} of {len(got)} held up"); sys.exit(bool(bad))
