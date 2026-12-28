"""Draws small pages that must look the same as others that say it more simply. Usage: pairs.py SHOOT [NAME]

Each stands for something that ordinary sites do and that was wrong once."""
import os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

def at(x, y, w, h, color): return f"<b style='position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{color}'></b>"
def box(style, inside=""): return f"<div style='{style}'>{inside}</div>"
def rule(sheet, body="<div class=x>x</div>"): return f"<style>{sheet}</style>{body}"
RED, BLUE = "height:20px;background:red", "height:20px;background:blue"
FLOAT = box("float:left;width:50px;height:50px;background:red")

PAIRS = {
    # Styles
    "font-inherit": (rule("h1,em,th,button{font:inherit}", "<h1>a</h1><em>b</em>"), rule("h1{font-size:16px;font-weight:400}em{font-style:normal}", "<h1>a</h1><em>b</em>")),
    "font-over-weight": (rule(".x{font-weight:bold;font:20px/20px serif}"), rule(".x{font-size:20px;font-family:serif}")),
    "container-min-width": (
        rule("@container (min-width: 250px){.x{height:20px;background:red}}", "<div style='container-type:inline-size;width:300px'><div class=x></div></div>"),
        "<div style='width:300px'><div style='height:20px;background:red'></div></div>",
    ),
    "calc-in-calc": (rule(".x{margin-left:calc(100px * calc(1 - 0.5))}"), rule(".x{margin-left:50px}")),
    "variable-of-before": (rule(".x::before{--t:'HELLO';content:var(--t)}"), "<div>HELLOx</div>"),
    "corner-inherit": (rule(".p{border:9px solid red}.x{border-top-left-radius:inherit}", "<div class=p><div class=x>x</div></div>"), rule(".p{border:9px solid red}", "<div class=p>x</div>")),
    "has-child": (rule(".x:has(> i){color:red}", "<div class=x><p><i>a</i></p></div><div class=x><i>b</i></div>"), "<div><p><i>a</i></p></div><div style='color:red'><i>b</i></div>"),
    "has-next": (rule(".x:has(+ p){color:red}", "<div class=x>q</div><p>a</p>"), "<div style='color:red'>q</div><p>a</p>"),
    "bad-values": (rule(".x{color:red;color:rgb(from blue r g b);background:lime;background:foo;margin:20px;margin:5px foo;border:5px solid;border:1px solid foo(3);visibility:foo;width:50px;width:80px 90px}"), rule(".x{color:red;background:lime;margin:20px;border:5px solid;width:50px}")),
    "nested": (rule(".x{color:blue;&.y{color:red} .z{color:lime} @media (min-width:1px){background:gold}}", "<div class='x y'>a<i class=z>b</i></div>"), "<div style='color:red;background:gold'>a<i style='color:lime'>b</i></div>"),
    "initial": (rule(".x{display:flex;flex-direction:column;flex-direction:initial;padding-inline:9px;padding-inline:unset}", "<div class=x><i>a</i><i>b</i></div>"), "<i>a</i><i>b</i>"),
    "hidden-line": (rule(".x{position:relative}.x::after{content:'';position:absolute;left:0;bottom:0;width:100%;height:2px;background:red;transform:scaleX(0)}"), "<div>x</div>"),
    "hard-stops": (box("height:50px;background:linear-gradient(red 10px,blue 10px)"), box("height:10px;background:red") + box("height:40px;background:blue")),
    "zero-stop": (box("height:50px;background:linear-gradient(to right,red 50%,blue 0)"), at(0, 0, 200, 50, "red") + at(200, 0, 200, 50, "blue")),
    "round-over-color": (box("height:50px;background:radial-gradient(transparent,transparent),#0f0"), box("height:50px;background:#0f0")),
    "opacity-group": (box("width:100px;height:100px;background:blue;opacity:.5", box("width:100px;height:100px;background:red;opacity:.5")), box("width:100px;height:100px;background:#800080;opacity:.5")),
    "multiple-background-images": (box("width:4px;height:4px;background-color:green;background-image:url(data:image/svg+xml;base64,PHN2ZyB4bWxucz0naHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmcnIHdpZHRoPSc0JyBoZWlnaHQ9JzQnPjxyZWN0IHdpZHRoPScyJyBoZWlnaHQ9JzInIGZpbGw9J3JlZCcvPjwvc3ZnPg==),url(data:image/svg+xml;base64,PHN2ZyB4bWxucz0naHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmcnIHdpZHRoPSc0JyBoZWlnaHQ9JzQnPjxyZWN0IHdpZHRoPSc0JyBoZWlnaHQ9JzInIGZpbGw9J2JsdWUnLz48L3N2Zz4=);background-repeat:no-repeat"), at(0, 0, 2, 2, "red") + at(2, 0, 2, 2, "blue") + at(0, 2, 4, 2, "green")),
    "gradient-closest-side": (box("width:200px;height:100px;background:radial-gradient(closest-side at 20px 30px,red,blue)"), box("width:200px;height:100px;background:radial-gradient(20px 30px at 20px 30px,red,blue)")),
    "gradient-closest-side-circle": (box("width:200px;height:100px;background:radial-gradient(circle closest-side at 20px 30px,red,blue)"), box("width:200px;height:100px;background:radial-gradient(20px 20px at 20px 30px,red,blue)")),
    # Layout
    "clear-empty": (FLOAT + box("clear:both") + box(BLUE), at(0, 0, 50, 50, "red") + at(0, 50, 400, 20, "blue")),
    "clearfix": (rule(".c::after{content:'';display:block;clear:both}", f"<div class=c>{FLOAT}</div>" + box(BLUE)), at(0, 0, 50, 50, "red") + at(0, 50, 400, 20, "blue")),
    "clear-margin": (box("background:gold", FLOAT + box("clear:both;margin-top:20px;" + BLUE)), at(0, 0, 400, 70, "gold") + at(0, 0, 50, 50, "red") + at(0, 50, 400, 20, "blue")),
    "least-height": (box("min-height:100px", box("margin:0 0 20px;" + RED)) + box(BLUE), at(0, 0, 400, 20, "red") + at(0, 100, 400, 20, "blue")),
    "float-limit": (box("overflow:hidden;max-height:20px", FLOAT) + box(BLUE), at(0, 0, 50, 20, "red") + at(0, 20, 400, 20, "blue")),
    "flex-shrink": (box("display:flex;width:300px", box("width:200px;" + RED) + box("width:200px;" + BLUE)), at(0, 0, 150, 20, "red") + at(150, 0, 150, 20, "blue")),
    "column-shrink": (box("display:flex;flex-direction:column;height:100px", box("height:100px;background:red") + box("height:100px;background:blue")), at(0, 0, 400, 50, "red") + at(0, 50, 400, 50, "blue")),
    "cell-middle": ("<table cellspacing=0 cellpadding=0><tr><td height=100 width=50>" + box(RED) + "<td valign=bottom width=50>" + box(BLUE) + "</table>", at(0, 40, 50, 20, "red") + at(50, 80, 50, 20, "blue")),
    "cell-box": (box("display:table-cell;height:100px;width:50px;vertical-align:middle", box(RED)), at(0, 40, 50, 20, "red")),
    "rows-share": ("<table cellspacing=0 cellpadding=0 style='height:100px;width:50px'><tr style='height:20px;background:red'><td><tr style='background:blue'><td></table>", at(0, 0, 50, 20, "red") + at(0, 20, 50, 80, "blue")),
    "ratio": (box("width:160px;aspect-ratio:16/9;background:red"), at(0, 0, 160, 90, "red")),
    "ratio-padding": (box("width:200px;aspect-ratio:2/1;padding:20px;background:red"), at(0, 0, 240, 140, "red")),
    "ratio-border-box": (box("width:200px;aspect-ratio:2/1;padding:20px;border:5px solid red;box-sizing:border-box;background:red"), at(0, 0, 200, 100, "red")),
    "in-picture": ("<p style='margin:0;padding:20px'><span style='position:relative'><i style='display:inline-block;width:50px;height:50px;background:red'></i><b style='position:absolute;left:0;top:0;width:9px;height:9px;background:blue'></b></span>", at(20, 20, 50, 50, "red") + at(20, 20, 9, 9, "blue")),
    "grid-pinned": (box("display:grid;place-items:center;position:relative;height:100px", "<b style='position:absolute;width:20px;height:20px;background:red'></b>"), at(190, 40, 20, 20, "red")),
    # Safe alignment: when the content is wider or taller than the box, `safe` falls back to start.
    "safe-center": (box("display:flex;width:100px;justify-content:safe center", box("width:200px;height:20px;background:red")), box("display:flex;width:100px;justify-content:start", box("width:200px;height:20px;background:red"))),
    "safe-end": (box("display:flex;width:100px;justify-content:safe end", box("width:200px;height:20px;background:red")), box("display:flex;width:100px;justify-content:start", box("width:200px;height:20px;background:red"))),
    "safe-center-items": (box("display:flex;height:50px;width:100px;align-items:safe center", box("width:20px;height:100px;background:red")), box("display:flex;height:50px;width:100px;align-items:flex-start", box("width:20px;height:100px;background:red"))),
    "safe-end-content": (box("display:flex;flex-wrap:wrap;height:50px;width:400px;align-content:safe flex-end", box("width:250px;height:40px;background:red") + box("width:250px;height:40px;background:blue")), box("display:flex;flex-wrap:wrap;height:50px;width:400px;align-content:start", box("width:250px;height:40px;background:red") + box("width:250px;height:40px;background:blue"))),
    "safe-grid-items": (box("display:grid;grid-template-columns:100px;justify-items:safe center", box("width:200px;height:20px;background:red")), box("display:grid;grid-template-columns:100px;justify-items:start", box("width:200px;height:20px;background:red"))),
    "safe-grid-self": (box("display:grid;grid-template-rows:50px;align-self:safe center;height:50px", box("height:100px;width:20px;background:red")), box("display:grid;grid-template-rows:50px;align-self:flex-start;height:50px", box("height:100px;width:20px;background:red"))),
    "grid-subgrid-cols": (box("display:grid;width:300px;grid-template-columns:80px 120px 100px", box("display:grid;grid-column:1/4;grid-template-columns:subgrid", "<i style='height:20px;background:red'></i><i style='height:20px;background:lime'></i><i style='height:20px;background:blue'></i>")), box("display:grid;width:300px;grid-template-columns:80px 120px 100px", "<i style='height:20px;background:red'></i><i style='height:20px;background:lime'></i><i style='height:20px;background:blue'></i>")),
    "grid-subgrid-rows": (box("display:grid;height:120px;grid-template-rows:30px 50px 40px", box("display:grid;grid-row:1/4;grid-template-rows:subgrid", "<i style='width:20px;background:red'></i><i style='width:20px;background:lime'></i><i style='width:20px;background:blue'></i>")), box("display:grid;height:120px;grid-template-rows:30px 50px 40px", "<i style='width:20px;background:red'></i><i style='width:20px;background:lime'></i><i style='width:20px;background:blue'></i>")),
    # Text
    "tab-default-stop": ("<pre style='font:16px monospace'>a&#9;b</pre>", "<pre style='font:16px monospace'>a       b</pre>"),
    "tab-next-stop": ("<pre style='font:16px monospace'>abc&#9;b</pre>", "<pre style='font:16px monospace'>abc     b</pre>"),
    "tab-size-inherited": ("<pre style='font:16px monospace;tab-size:4'>a<span>&#9;b</span></pre>", "<pre style='font:16px monospace'>a   b</pre>"),
    "tab-size-length": ("<pre style='font:16px monospace;tab-size:19.2px'>a&#9;b</pre>", "<pre style='font:16px monospace'>a b</pre>"),
    "tab-size-spacing": ("<pre style='font:16px monospace;letter-spacing:2px;word-spacing:10px'>&#9;a</pre>", "<pre style='font:16px monospace;letter-spacing:2px;word-spacing:10px'>        a</pre>"),
    "tab-wrap": ("<pre style='font:16px monospace;white-space:pre-wrap;width:30px'>a&#9;b</pre>", "<pre style='font:16px monospace;white-space:pre-wrap;width:30px'>a<br>b</pre>"),
    "soft-hyphen": (box("width:60px", "Donau&shy;dampf"), box("width:60px", "Donau-<br>dampf")),
    "soft-hyphen-close": (box("width:30px;font:16px monospace", "<span>ab&shy;</span>cd"), box("width:30px;font:16px monospace", "ab-<br>cd")),
    "soft-hyphen-prewrap": (box("width:30px;white-space:pre-wrap;font:16px monospace", "<span>ab&shy;</span>cd"), box("width:30px;white-space:pre-wrap;font:16px monospace", "ab-<br>cd")),
    "break-inline": (box("width:60px", "<code style='word-break:break-all'>abcdefghijklmn</code>"), box("width:60px;word-break:break-all", "<code>abcdefghijklmn</code>")),
    "dash": (box("width:60px", "one—two"), box("width:60px", "one—<br>two")),
    "rtl-paragraph": (box("direction:rtl", "שלום עולם"), box("text-align:right", "םלוע םולש")),
    "rtl-mixed": (box("direction:rtl", "שלום abc עולם"), box("text-align:right", "םלוע abc םולש")),
    "rtl-inline-run": ("<div>abc <span style='direction:rtl'>שלום</span> xyz</div>", "<div>abc םולש xyz</div>"),
    "line-clamp": ("<p style='margin:0;display:-webkit-box;-webkit-line-clamp:1;-webkit-box-orient:vertical;overflow:hidden;width:60px'>one <b>two</b> three four", box("width:60px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis", "one <b>two</b>…")),
    "ellipsis": (box("width:100px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis", "one two three four five six"), box("white-space:nowrap", "one two thr…")),
    "reversed": ("<ol reversed><li>a<li>b</ol>", "<ol><li value=2>a<li value=1>b</ol>"),
    # Outline: the ring is where the bars are drawn by hand, and the box stays put
    "outline-ring": (box("margin:20px;width:100px;height:40px;outline:3px solid red;outline-offset:5px"), box("margin:20px;width:100px;height:40px") + at(12, 12, 116, 3, "red") + at(12, 65, 116, 3, "red") + at(12, 15, 3, 50, "red") + at(125, 15, 3, 50, "red")),
    "outline-longhands": (box("margin:20px;width:100px;height:40px;outline-width:3px;outline-style:solid;outline-color:red;outline-offset:5px"), box("margin:20px;width:100px;height:40px;outline:3px solid red;outline-offset:5px")),
    "outline-overflow": (box("margin:20px;width:60px;height:30px;overflow:hidden;outline:2px solid blue", "<div style='width:100px;height:10px;background:lime'></div>"), box("margin:20px;width:60px;height:30px;overflow:hidden", "<div style='width:100px;height:10px;background:lime'></div>") + at(18, 18, 64, 2, "blue") + at(18, 50, 64, 2, "blue") + at(18, 20, 2, 30, "blue") + at(80, 20, 2, 30, "blue")),
    # A replaced element keeps its own box even as a column, so its outline has a box to stand on
    "outline-replaced-column": ("<div style='margin:20px;display:table'><img style='display:table-column-group;width:30px;height:20px;outline:3px solid red'></div>", "<div style='margin:20px;display:table'></div>" + at(17, 17, 36, 3, "red") + at(17, 40, 36, 3, "red") + at(17, 20, 3, 20, "red") + at(50, 20, 3, 20, "red")),
    # An inline element with an outline gets the ring around its text box, and nothing else moves
    "outline-inline": ("<div style='margin:20px'><span style='outline:3px solid red'>x</span></div>", "<div style='margin:20px'>x</div>" + at(17, 19, 14, 3, "red") + at(17, 39, 14, 3, "red") + at(17, 22, 3, 17, "red") + at(28, 22, 3, 17, "red")),
}

def same(shoot, folder, name):
    files = []
    for i, page in enumerate(PAIRS[name]):
        files.append(os.path.join(folder, f"{name}-{i}.html")); open(files[i], "w").write("<!doctype html><style>body{margin:0;font:16px/20px sans-serif}</style>" + page)
    out = subprocess.run([shoot, "same", "400", "300", *files], capture_output=True, text=True); return name, out.stdout.split()[-1] if out.stdout else out.stderr[:200]

if __name__ == "__main__":
    want = [n for n in PAIRS if len(sys.argv) < 3 or sys.argv[2] in n]
    with tempfile.TemporaryDirectory() as d, ThreadPoolExecutor(os.cpu_count()) as ex: got = list(ex.map(lambda n: same(os.path.abspath(sys.argv[1]), d, n), want))
    bad = [g for g in got if g[1] != "0"]
    for name, off in bad: print(f"{name}: {off} pixels differ")
    print(f"pairs of pages: {len(got) - len(bad)} of {len(got)} look the same"); sys.exit(bool(bad))
