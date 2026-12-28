"""Draws pages made to hurt: each must be done in time and in little memory, whatever it shows. Usage: harm.py SHOOT [NAME]"""
import base64, os, resource, struct, subprocess, sys, tempfile, time, zlib
from concurrent.futures import ThreadPoolExecutor

div = lambda style, n, inside="x": f"<div style='{style}'>" * n + inside
css = lambda s, body="<p>x<p>y": f"<style>{s}</style>{body}"
SVG = "<svg xmlns='http://www.w3.org/2000/svg' "

def png(w, h):
    part = lambda name, d: struct.pack(">I", len(d)) + name + d + struct.pack(">I", zlib.crc32(name + d))
    return b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0)) + part(b"IDAT", zlib.compress(b"\0" * (w + 1) * h)) + part(b"IEND", b"")
data = lambda kind, d: f"data:{kind};base64," + base64.b64encode(d).decode()
# A font whose letters are 500 times as large as they say, and one with 65000 tables.
WALL = zlib.decompress(base64.b85decode("c-rlkzb^w}9EZQxUVprIS3eSiL5jrC!5|@GFc=IZ27|#Msis9GZ5RwBg26yy(8ORc7!1-FBqR(5gM`6gFf`GD#9%NONDMTd>z%Op3%qahym#;2r+4?<O&>8tBqG(3&ZlO*Jz0drRBmC?U+;;;da@I#jJJ%HnYyza@YXdAOl{fx+`PZ;VKQ?w>F@KsBF0KSHSb@)_Kc|o3<-+G*5T)lCjWl!Q?<fUb>Ce{yc{o+7K7ofzvqWG{~tP|GdiO)I-@f>qcb|AGdiO)|2Z=mKQ)#UgUQ<7H))nS_xyRL{>0thm5weeh0o<^F*40EDgp1R)tRKxsYWY>%6hcuAO9H!>EFY>+W_QX6ON$-A4KVSMn7a>0}kO9-bDiRy+9w(D+6nA05|X|5^Mx|V{jZ+VIQvHg=$IPH0hY;7_0#O)VzXckq}QF>Vi?A$A)&{0-i*|w9Ie^i~wCVyaVU(ND0O$(hkEg2irhTjokBUOh~{G&|#xna0<L>g{Hz^;ji#l_$&Ms{tAB!e+z#Le+z#Le+z#Le;a=re;a=re;a=re;a=Xe+PdDe+PdDe+PdD|5$_D$E#l@DSwVHO#>#;"))
MANY = b"wOF2\0\1\0\0" + struct.pack(">IHHIIHHIIIII", 0, 65000, 0, 99, 1, 1, 0, 0, 0, 0, 0, 0) + b"\x03\0" * 65000
font = lambda f, text: css(f"@font-face{{font-family:Z;src:url({data('font/ttf', f)})}}p{{font:16px Z}}", "<p>" + text)

PAGES = {
    # Styles
    "open-url": css('p{background:url("é'), "font-style": css("@font-face{font-style:;font-family:x;src:url(a)}"), "light-dark": css("p{color:light-dark()}"),
    "siblings": css("b" + " ~ i" * 12 + "{color:red}", "<i>x</i>" * 200), "is-in-is": css(":is(:is(:is(x *) *) *) *{color:red}", "<div>" * 60),
    "var-tree": css("p{--a0: ;" + "".join(f"--a{i}:" + f"var(--a{i-1})" * 10 + ";" for i in range(1, 20)) + "color:var(--a19)}"), "var-loop": css("p{--a:var(--b);--b:var(--a);color:var(--a)}"),
    "repeat": css("p{display:grid;grid-template-columns:repeat(1000,[a] repeat(1000,[a] repeat(1000,[a] 1px)))}"), "repeat-names": css("p{display:grid;grid-template-columns:repeat(100000," + "[a]" * 1000 + "1px)}"),
    "nth": css("p:nth-child(-9223372036854775808n){}"), "font-size": "<font size='+9223372036854775807'>x", "ids": css("#a" * 70000 + "{color:red}"),
    "color-depth": css("p{color:" + "color-mix(in srgb," * 20000 + "}"), "light-dark-depth": css("p{color:" + "light-dark(" * 20000 + "}"), "calc-depth": css("p{width:" + "calc(" * 20000 + "}"),
    "stripes": css("tr:nth-child(even){color:red} tr:last-child{color:blue}", "<table>" + "<tr><td>x" * 20000), "vars-each": css(":root{" + "".join(f"--v{i}:{i};" for i in range(1500)) + "}", "".join(f"<p style='--i:{i}'>x" for i in range(5000))),
    "layers": css("".join(f"@layer a{i};" for i in range(4000))), "layer-dots": css("@layer " + "a." * 20000 + "b;"), "supports-depth": css("@supports " + "(" * 50000 + "(a:b)" + ")" * 50000 + "{p{color:red}}"), "nested": css("p{" + "&&{" * 10000 + "color:red"),
    "child-inside": css("b > i" + " i > i" * 12 + "{color:red}", "<b><u></u></b><b><u>" + "<i>" * 60 + "x"), "has-in-has": css("*:has(*:has(*:has(zz))){color:red}", "<div>" * 500 + "x"), "same-class": css(".a{color:red}" * 2000, "<p class='" + "a " * 50000 + "'>x"),
    "nth-kind": css("i:nth-of-type(2n){color:red}", "<i>x</i>" * 50000), "counters": css("p{counter-reset:" + " ".join(f"a{i}" for i in range(60000)) + "}"), "zones": css("p{display:grid;grid-template-areas:'" + " ".join(f"a{i}" for i in range(200000)) + "'}"),
    "attr": css("p::before{content:" + "attr(q)" * 3000 + "}", "<p q='" + "x" * 100000 + "'>x"), "gradient": div("background:radial-gradient(red 1px,transparent 1px);background-size:1px 1px;height:600px", 1),
    # Fonts and pictures
    "font-wall": font(WALL, "ab " * 100), "font-tables": font(MANY, "x"), "wide-pictures": "".join(f"<img src='{data('image/png', png(9, 9 + i))}' style='position:absolute;top:0;width:5000px;height:3000px'>" for i in range(12)),
    # Sizes
    "far-left": div("margin-left:calc(-1*1000000000*1000000000*1000000000px);background:red", 1), "far-text": "<textarea style='margin:-10px calc(-1*1e9*1e9*1e9px)'>x</textarea>",
    "wide-border": div("border:calc(1000000000*4px) solid;border-left-color:red", 1), "em": css("p::after{content:'';position:absolute;border-top:1e8em solid red;border-right:1e9em solid blue}"), "scale": div("transform:scale(100);background:red", 9),
    "round": div("width:200000px;height:200000px;border-radius:50%;background:red", 1), "round-border": "<input style='padding:1e5px;border-radius:50%'>", "dots": "<table><td style='border:1e5px dotted lime'>x", "dots-long": div("border:1px dotted red;width:1000000000px", 1),
    # Layout
    "flex": div("display:flex", 60), "flex-wrap": div("display:flex;flex-wrap:wrap", 60), "flex-column": div("display:flex;flex-direction:column;height:100%", 60), "inline-flex": div("display:inline-flex", 60), "grid": div("display:grid;height:100%", 60),
    "pinned": div("position:absolute;top:0;bottom:0", 60), "pinned-in-flex": div("display:flex", 60, "<b style='position:absolute'>x"), "tables": "<table><td>" * 60 + "x", "inline-block": div("display:inline-block", 60), "floats-in": div("float:left", 60),
    "nowrap": div("white-space:nowrap", 1, "word " * 60000), "pre": "<pre>" + "{a:1,b;c} " * 20000, "long-word": div("width:300px;overflow-wrap:break-word", 1, "x" * 300000), "floats": "<i style='float:left;width:9px;height:9px'></i>" * 20000,
    "collapse": "<table border=1 style='border-collapse:collapse'>" + "<tr><td colspan=1000>" * 30000, "span": "<table>" + "<tr><td colspan=1000 rowspan=65000>x" * 300, "deep": "<div>" * 5000 + "x", "deep-inline": "<span>" * 5000 + "x",
    "spans": "<div style='display:grid'>" + "<i style='grid-row:span 1000;grid-column:span 1000'></i>" * 3000, "lifted": div("white-space:nowrap", 1, "<span style='vertical-align:top'>w</span> " * 20000),
    "collapse-many": ("<table style='border-collapse:collapse' border=1><tr><td colspan=1000 rowspan=1000>x<tr><td>" + "<tr>" * 1000) * 100,
    # Drawings
    "masks": "<svg>" + "<g mask='url(#z)'><path d='M0 0h9'/></g>" * 30000, "uses": "".join("<svg><use href='#a9'/></svg>" for _ in range(3000)) + "<p>x" * 20000 + "<svg><symbol id=a9><path d='M0 0h9'/></symbol></svg>", "large-svgs": "<svg width=8000 height=8000><path d='M0 0h9'/></svg>" * 60,
}

# Keep each input bounded; vary shape and size instead of copying one stress case.
for i in range(87):
    n = 40 + i * 3
    PAGES[f"deep-nest-{i:02}"] = "<div>" * n + "x" + "</div>" * n
    PAGES[f"huge-attr-{i:02}"] = "<p data-x='" + "x" * (256 + i * 256) + "'>text</p>"
    PAGES[f"bad-encoding-{i:02}"] = b"<meta charset=utf-8><p>before" + b"\xff\xfe" * (16 + i * 4) + b"after</p>"
    depth = 2 + i % 20
    PAGES[f"css-hostile-{i:02}"] = css("p" + ":not(" * depth + "*)" * depth + "{color:red}" + f"p{{--v:{'var(--missing,' * (1 + i % 12)}x{')' * (1 + i % 12)};width:calc({i + 1}px * 999)}}")
    size = ["0.001px", "1px", "1e6px", "100000px"][i % 4]
    image = data("image/png", png(9, 9))
    PAGES[f"size-refs-{i:02}"] = f"<style>p{{font-size:{size}}}</style><p>" + (f"<img src='{image}' width=1000000 height=1000000>" * (1 + i % 8))


def limits(): resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30)); resource.setrlimit(resource.RLIMIT_CPU, (4, 4))

def draw(shoot, folder, name):
    p = os.path.join(folder, name + ".html"); page = PAGES[name]; open(p, "wb").write(b"<!doctype html>" + (page if isinstance(page, bytes) else page.encode())); t = time.time()
    r = subprocess.run([shoot, "800", "600", p, "-"], capture_output=True, text=True, preexec_fn=limits)
    return name, r.returncode, time.time() - t, r.stderr.strip().split("\n")[0][:150]

if __name__ == "__main__":
    assert len(PAGES) == 500, f"expected 500 hurtful pages, got {len(PAGES)}"
    want = [n for n in PAGES if len(sys.argv) < 3 or sys.argv[2] in n]
    with tempfile.TemporaryDirectory() as d, ThreadPoolExecutor(max(os.cpu_count() // 2, 1)) as ex: got = list(ex.map(lambda n: draw(os.path.abspath(sys.argv[1]), d, n), want))
    bad = [g for g in got if g[1] or g[2] > 3]
    for name, code, took, why in bad if len(sys.argv) < 3 else got: print(f"{name}: ended with {code} after {took:.1f} s {why}")
    print(f"hurtful pages: {len(got) - len(bad)} of {len(got)} held up"); sys.exit(bool(bad))
