"""Opens the real browser on private X servers and looks at what is on screen. Usage: window.py BINARY"""
import os, subprocess, sys, tempfile, threading, time, traceback
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from x import Client, Server

BIN = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else "bloodbrowser"

def until(what, seconds=5):
    end = time.time() + seconds
    while time.time() < end:
        got = what()
        if got: return got
        time.sleep(.005)
    raise AssertionError("waited too long")

class Browser:
    """The browser on a server, once its window is there. Without a page it is empty: white below the tabs and the address."""
    def __init__(self, server, cookie=b"", page=None):
        self.p = subprocess.Popen([BIN] + ([page] if page else []), env=server.env, stderr=subprocess.PIPE, text=True); self.c = Client(server.n, cookie)
        self.win = until(lambda: next(iter(self.c.windows()), None))
        if not page: self.empty(*self.size())
    def size(self): return self.c.windows()[self.win][2:]
    def empty(self, w, h):
        # The scroll bar stands at the right; everything is larger on a dense screen.
        k = max(1, self.c.size[1] / 768); top = round(80 * k); wide = max(w - round(12 * k) - 2, 0); white = b"\xff\xff\xff\0" * wide
        def seen():
            px = self.c.pixels(self.win, w, h); rows = (px[y * w * 4:(y * w + wide) * 4] for y in range(top, h))
            return px[:3] != b"\xff\xff\xff" and all(r == white for r in rows)
        until(seen)
    def name(self): return self.c.prop(self.win, "_NET_WM_NAME").decode().removesuffix(" - bloodbrowser")
    def shows(self, name): until(lambda: self.name() == name)
    def color(self, x, y): w, h = self.size(); at = (y * w + x) * 4; b, g, r = self.c.pixels(self.win, w, h)[at:at + 3]; return r, g, b
    def end(self): code = self.p.wait(5); return code, self.p.stderr.read()

def opens_and_closes():
    with Server() as s:
        b = Browser(s); assert b.size() == (1366, 700), b.size()
        assert b.c.prop(b.win, "_NET_WM_NAME") == b"bloodbrowser" and b.c.prop(b.win, "WM_CLASS") == b"bloodbrowser\0" * 2
        b.c.close(b.win); assert b.end() == (0, "")

def follows_its_size(*args):
    with Server("1366x768x24", *args) as s:
        b = Browser(s)
        # Smaller, larger than the screen (a new framebuffer), one pixel, and back.
        for w, h in [(400, 300), (1800, 900), (1, 1), (1366, 700)]:
            b.c.resize(b.win, w, h); until(lambda: b.size() == (w, h))
            if w <= 1366: b.empty(w, h)
        for i in range(200): b.c.resize(b.win, 300 + i * 5, 900 - i * 3)
        b.c.resize(b.win, 500, 400); until(lambda: b.size() == (500, 400)); b.empty(500, 400)
        b.c.close(b.win); assert b.end() == (0, "")

def works_without_shared_memory(): follows_its_size("-extension", "MIT-SHM")

def grows_on_a_dense_screen():
    with Server("1920x1080x24") as s: b = Browser(s); assert b.size() == (1707, 875), b.size(); b.p.kill(); b.end()

def fits_a_small_screen():
    with Server("800x600x24") as s: b = Browser(s); assert b.size() == (800, 600), b.size(); b.p.kill(); b.end()

def shows_its_cookie():
    key = bytes(range(16))
    with tempfile.NamedTemporaryFile() as f, tempfile.NamedTemporaryFile() as own:
        # First an old one, from when the machine had another name.
        for host, k in ((b"old", bytes(16)), (b"", key)): f.write((b"\1\0" if host else b"\xff\xff") + bytes([0, len(host)]) + host + b"\0\0\0\x12MIT-MAGIC-COOKIE-1\0\x10" + k)
        f.flush()
        own.write(b"\xff\xff\0\0\0\0\0\x12MIT-MAGIC-COOKIE-1\0\x10" + key); own.flush()
        with Server("1366x768x24", "-auth", own.name, env={"XAUTHORITY": f.name}) as s: b = Browser(s, key); b.c.close(b.win); assert b.end() == (0, "")

def says_why_it_cannot_start():
    def run(env): r = subprocess.run([BIN], env=env, capture_output=True, text=True, timeout=5); return r.returncode, r.stderr
    bare = {k: v for k, v in os.environ.items() if k != "DISPLAY"}
    assert run(bare) == (1, "bloodbrowser: DISPLAY is not set\n")
    assert run({**bare, "DISPLAY": ":59999"}) == (1, "bloodbrowser: cannot connect to X display :59999\n")
    assert run({**bare, "DISPLAY": "elsewhere:0"}) == (1, "bloodbrowser: only displays of this machine can be used, not elsewhere:0\n")
    with Server("800x600x16") as s: assert run(s.env) == (1, "bloodbrowser: the screen has 16 bits of colour; 24 are needed\n")

def ends_when_the_server_dies():
    with Server() as s: b = Browser(s); s.p.kill(); assert b.end() == (1, "bloodbrowser: the X server closed the connection\n")

def segments(pid): return [l.split() for l in open("/proc/sysvipc/shm").read().splitlines()[1:] if int(l.split()[4]) == pid]

def ends_whenever_the_server_dies():
    """At any moment of the start: with a message and an exit code, and with nothing left behind."""
    for i in range(24):
        with Server() as s:
            p = subprocess.Popen([BIN], env=s.env, stderr=subprocess.PIPE, text=True); time.sleep(i / 2500); s.p.kill(); s.p.wait()
            why = p.communicate(timeout=5)[1]; assert p.returncode == 1 and why.startswith("bloodbrowser: "), (i, p.returncode, why)
            until(lambda: not segments(p.pid))

def leaves_no_shared_memory():
    with Server() as s:
        b = Browser(s); mine = segments(b.p.pid)
        assert len(mine) == 1 and int(mine[0][2], 8) & 0o1000, f"not marked for removal: {mine}"
        # A window larger than the screen gets another one, and the first goes away.
        b.c.resize(b.win, 1800, 900); until(lambda: len(mine := segments(b.p.pid)) == 1 and int(mine[0][3]) >= 1800 * 900 * 4 and int(mine[0][2], 8) & 0o1000)
        b.p.kill(); b.end()

def pages(folder):
    """Two pages that lead to each other, and a long one."""
    def write(name, text): open(os.path.join(folder, name), "w").write(text)
    write("one.html", "<title>One</title><body style='margin:0'><a href=two.html style='display:block;width:300px;height:100px;background:#010203'></a><p>needle <b>Needle</b> hay needle<p>a&nbsp;b hay&nbsp;x<p style='width:40px'>hay hay hay")
    write("two.html", "<title>Two</title><body style='margin:0;background:#040506'><a href='#low'>x</a><div style='height:5000px'></div><div id=low style='height:900px;background:#070809'></div>")
    return os.path.join(folder, "one.html")

def goes_from_page_to_page():
    with tempfile.TemporaryDirectory() as d, Server() as s:
        one = pages(d); b = Browser(s, page=one); b.shows("One"); until(lambda: b.color(20, 100) == (1, 2, 3))
        b.c.click(20, 100); b.shows("Two"); until(lambda: b.color(700, 400) == (4, 5, 6))
        b.c.key("alt+left"); b.shows("One"); b.c.key("alt+right"); b.shows("Two")
        b.c.key("end"); until(lambda: b.color(700, 400) == (7, 8, 9)); b.c.key("home"); until(lambda: b.color(700, 400) == (4, 5, 6))
        b.c.key("ctrl+l"); b.c.type(one); b.c.key("enter"); b.shows("One")
        b.c.key("ctrl+l"); b.c.type(os.path.join(d, "none.html")); b.c.key("enter"); until(lambda: b.name() not in ("One", "Two"))
        b.c.close(b.win); assert b.end() == (0, "")

def keeps_tabs():
    with tempfile.TemporaryDirectory() as d, Server() as s:
        b = Browser(s, page=pages(d)); b.shows("One")
        b.c.click(20, 100, 2)  # The middle button opens a tab behind this one.
        time.sleep(.3); assert b.name() == "One"
        b.c.key("ctrl+tab"); b.shows("Two"); b.c.key("ctrl+t"); b.shows("bloodbrowser"); b.c.key("ctrl+w"); until(lambda: b.name() != "bloodbrowser")
        b.c.key("ctrl+w"); until(lambda: b.name() in ("One", "Two")); b.c.key("ctrl+w"); assert b.end() == (0, "")

def finds_words():
    with tempfile.TemporaryDirectory() as d, Server() as s:
        b = Browser(s, page=pages(d)); b.shows("One"); until(lambda: b.color(20, 100) == (1, 2, 3))
        before = b.c.pixels(b.win, 600, 300)[600 * 185 * 4:]
        b.c.key("ctrl+f"); time.sleep(.1)
        below = b.c.pixels(b.win, 600, 300)[600 * 185 * 4:]  # The page with the bar open; the bar stands above row 185.
        # Words with a space at the end, before one that holds words together, and over the end of a line.
        for w in ("a b", "hay ", "needle"):
            b.c.key("ctrl+a"); b.c.type(w); time.sleep(.05)
            until(lambda: b.c.pixels(b.win, 600, 300)[600 * 185 * 4:] != below)
        # A query that matches nothing leaves the page below the bar as it was.
        b.c.key("ctrl+a"); b.c.type("zzz qqq"); time.sleep(.05)
        until(lambda: b.c.pixels(b.win, 600, 300)[600 * 185 * 4:] == below)
        b.c.key("esc"); until(lambda: b.c.pixels(b.win, 600, 300)[600 * 185 * 4:] == before)
        b.c.close(b.win); assert b.end() == (0, "")

class Site(ThreadingHTTPServer):
    """A web site on this machine. Pages are texts or functions that return one; `asked` lists what was fetched."""
    daemon_threads = True
    def __init__(self, pages):
        self.asked = []; self.go = threading.Event()
        class Answer(BaseHTTPRequestHandler):
            def do_GET(me):
                self.asked.append(me.path); page = pages.get(me.path)
                if callable(page): page = page(self)
                if page is None: me.send_error(404, explain="<style>*{margin:0}body{background:#ff0000}</style>"); return
                body = page if isinstance(page, bytes) else page.encode(); me.send_response(200)
                me.send_header("Content-Type", "image/svg+xml" if me.path.endswith(".svg") else "text/css" if me.path.endswith(".css") else "text/html"); me.send_header("Content-Length", str(len(body))); me.end_headers(); me.wfile.write(body)
            def log_message(*_): pass
        super().__init__(("127.0.0.1", 0), Answer); self.at = f"http://127.0.0.1:{self.server_port}"; threading.Thread(target=self.serve_forever, daemon=True).start()
    def handle_error(*_): pass  # The browser was closed before the answer came.
    def __exit__(self, *_): self.go.set(); self.shutdown(); self.server_close()

def plain(name, color, more=""): return f"<title>{name}</title><body style='margin:0;background:{color}'>{more}"
def block(link, more=""): return f"<a href='{link}' style='display:block;width:300px;height:100px;background:#010203'></a>{more}"
SVG = "<svg xmlns='http://www.w3.org/2000/svg' width='%d' height='%d'><rect width='100%%' height='100%%' fill='%s'/></svg>"

def opens_pages_from_the_web():
    slow = lambda s: (s.go.wait(9), "")[1]
    with Site({"/": plain("Home", "#040506", block("/two", "<link rel=stylesheet href=a.css><link rel=stylesheet href=b.css><p class=a>x<p class=b>y")),
               "/a.css": ".a{height:100px;margin:0;background:#0a0b0c}", "/b.css": ".b{height:100px;margin:0;background:#0d0e0f}",
               "/two": plain("Two", "#070809", block("/never") + "".join(f"<img src=/slow{i}>" for i in range(20))), "/never": slow, **{f"/slow{i}": slow for i in range(20)}, "/three": plain("Three", "#111213")}) as web, Server() as s:
        b = Browser(s, page=web.at + "/"); b.shows("Home"); until(lambda: b.color(700, 220) == (10, 11, 12) and b.color(700, 320) == (13, 14, 15))
        b.c.click(20, 100); b.shows("Two"); until(lambda: b.color(700, 600) == (7, 8, 9))
        # Pictures that never come do not keep pages from coming, and neither do pages that never come.
        for _ in range(8): b.c.click(20, 100, 2)
        b.c.key("ctrl+l"); b.c.type(web.at + "/three"); b.c.key("enter"); b.shows("Three")
        b.c.key("alt+left"); b.shows("Two"); b.c.click(20, 100); until(lambda: web.asked.count("/never") >= 8); time.sleep(.1)
        # Stopping leaves the page as it was, with its own address.
        b.c.click(86, 54); b.c.key("ctrl+l"); b.c.key("ctrl+c"); until(lambda: b.c.clipboard().decode() == web.at + "/two")
        b.c.close(b.win); assert b.end() == (0, "")

def keeps_web_pages_out_of_files():
    with tempfile.TemporaryDirectory() as d, Server() as s:
        one = pages(d); open(d + "/red.svg", "w").write(SVG % (100, 100, "#ff0000")); file = "file://" + d
        with Site({"/": plain("Home", "#040506", block(f"{file}/one.html", f"<img src='{file}/red.svg'><div style='height:100px;background:url({file}/red.svg)'></div><p id=end>"))}) as web:
            b = Browser(s, page=web.at + "/"); b.shows("Home"); until(lambda: b.color(700, 600) == (4, 5, 6)); time.sleep(.3)
            assert (255, 0, 0) not in {b.color(20, y) for y in range(180, 400, 10)}
            b.c.click(20, 100); time.sleep(.2); assert b.name() == "Home"
            # Someone who types it may.
            b.c.key("ctrl+l"); b.c.type(one); b.c.key("enter"); b.shows("One")
            b.c.key("ctrl+l"); b.c.type("/dev/zero"); b.c.key("enter"); b.shows("Cannot open this page")
            b.c.close(b.win); assert b.end() == (0, "")

def keeps_its_place():
    """Going back finds the place on the page, also when pictures that come later push it down."""
    late = lambda s: (time.sleep(.15), SVG % (50, 900, "#ff0000"))[1]
    with Site({"/": plain("Home", "#040506", "<img src=a.svg style='display:block'><img src=b.svg style='display:block'><div id=mark style='height:100px;background:#0a0b0c'></div>" + block("/two") + "<div style='height:300px;background:#0d0e0f'></div><a href='#' style='display:block;height:100px;background:#111213'></a><div style='height:3000px'></div>"),
               "/a.svg": late, "/b.svg": late, "/two": plain("Two", "#070809")}) as web, Server() as s:
        b = Browser(s, page=web.at + "/#mark"); b.shows("Home"); until(lambda: b.color(700, 100) == (10, 11, 12)); time.sleep(.4); assert b.color(700, 100) == (10, 11, 12)
        b.c.click(20, 200); b.shows("Two"); b.c.key("alt+left"); b.shows("Home"); until(lambda: b.color(700, 100) == (10, 11, 12)); time.sleep(.4); assert b.color(700, 100) == (10, 11, 12)
        # A link to `#` goes to the top and loads nothing.
        n = len(web.asked); b.c.click(700, 600); until(lambda: b.color(20, 100) == (255, 0, 0)); assert len(web.asked) == n
        b.c.close(b.win); assert b.end() == (0, "")

def scrolls_inside_a_box():
    with tempfile.TemporaryDirectory() as d, Server() as s:
        page = os.path.join(d, "scroll.html")
        open(page, "w").write("<title>Scroll</title><body style='margin:0'><div style='height:40px;background:lime'></div><div style='width:300px;height:100px;overflow:auto'><div style='height:100px;background:red'></div><div style='height:100px;background:blue'></div><div style='height:100px;background:yellow'></div></div><div style='height:3000px'></div>")
        b = Browser(s, page=page); b.shows("Scroll")
        until(lambda: b.color(20, 180) == (255, 0, 0))
        b.c.click(100, 200, 5)
        until(lambda: b.color(20, 180) == (0, 0, 255))
        assert b.color(20, 110) == (0, 255, 0), "wheel also moved the page"
        b.c.close(b.win); assert b.end() == (0, "")

def keeps_what_is_selected():
    """Lines that break elsewhere must not lead past the end of a text, and must keep the selection: the copy is the whole text."""
    with tempfile.TemporaryDirectory() as d, Server() as s:
        words = "some words of a text that is long enough " * 7
        open(d + "/a.html", "w").write("<title>A</title><p>" + words)
        b = Browser(s, page=d + "/a.html"); b.shows("A"); b.c.resize(b.win, 900, 500); time.sleep(.1); b.c.key("ctrl+a")
        for w in range(900, 1000, 5): b.c.resize(b.win, w, 500); time.sleep(.01)
        b.c.key("ctrl+c")
        until(lambda: b.c.clipboard().decode().split() == words.split())
        b.c.close(b.win); assert b.end() == (0, "")

def knows_other_keyboards():
    with tempfile.TemporaryDirectory() as d, Server() as s:
        subprocess.run(["setxkbmap", "ru"], env=s.env, check=True); b = Browser(s, page=pages(d)); b.shows("One")
        b.c.press(()); b.c.codes = {0x74: (28, 0), 0x77: (25, 0), 0xffe3: (37, 0)}  # The keys of T and W, which have Russian letters here.
        b.c.press(["ctrl", "t"]); b.c.press(["ctrl", "t"], 3); b.shows("bloodbrowser"); b.c.press(["ctrl", "w"]); b.c.press(["ctrl", "w"], 3); b.shows("One")
        b.c.close(b.win); assert b.end() == (0, "")

def asks_once_for_what_it_has_seen():
    """A page and its sheets that came before come from the memory cache: the site is not asked again."""
    with Site({"/": plain("Home", "#040506", block("/two", "<link rel=stylesheet href=a.css><link rel=stylesheet href=b.css><p class=a>x<p class=b>y")),
               "/a.css": ".a{height:100px;margin:0;background:#0a0b0c}", "/b.css": ".b{height:100px;margin:0;background:#0d0e0f}",
               "/two": plain("Two", "#070809")}) as web, Server() as s:
        b = Browser(s, page=web.at + "/"); b.shows("Home"); until(lambda: b.color(700, 220) == (10, 11, 12) and b.color(700, 320) == (13, 14, 15))
        b.c.click(20, 100); b.shows("Two"); until(lambda: b.color(700, 600) == (7, 8, 9))
        b.c.key("alt+left"); b.shows("Home"); until(lambda: b.color(700, 220) == (10, 11, 12) and b.color(700, 320) == (13, 14, 15))
        time.sleep(.2)
        assert web.asked.count("/") == 1 and web.asked.count("/a.css") == 1 and web.asked.count("/b.css") == 1, web.asked
        b.c.close(b.win); assert b.end() == (0, "")

def reads_sheets_as_they_are():
    with Site({"/": "<title>Home</title><link rel=stylesheet href=gone.css><link rel=stylesheet href=bom.css><link rel=stylesheet href=quote.css><style>@import url(in.css) layer(low);" + "".join(f"@import '/slow{i}.css';" for i in range(30)) + "body{margin:0}</style><div></div><p></p><h1></h1>",
               "/bom.css": b"\xef\xbb\xbfdiv{height:100px;background:#010203}", "/quote.css": "p{margin:0;height:100px;background:#040506 url('a (1).svg')}h1{margin:0;height:100px;background:#070809}", "/in.css": "div{background:#ff0000}h1{color:red}",
               "/a%20(1).svg": SVG % (900, 300, "#0a0b0c"), **{f"/slow{i}.css": lambda s: (s.go.wait(30), "")[1] for i in range(30)}}) as web, Server() as s:
        b = Browser(s, page=web.at + "/"); until(lambda: b.name() == "Home", 15)
        until(lambda: [b.color(700, y) for y in (100, 200, 300)] == [(1, 2, 3), (10, 11, 12), (7, 8, 9)]); b.c.close(b.win); assert b.end() == (0, "")

def works_with_tabs_behind():
    with tempfile.TemporaryDirectory() as d, Server() as s:
        b = Browser(s, page=pages(d)); b.shows("One"); until(lambda: b.color(20, 100) == (1, 2, 3))
        for i in range(60): b.c.click(20, 100, 2)
        b.c.key("ctrl+l"); b.c.type("half an address"); b.c.key("ctrl+a"); b.c.key("ctrl+c"); until(lambda: b.c.clipboard() == b"half an address")
        time.sleep(.3); b.c.key("ctrl+pagedown"); b.c.move(300, 300); b.c.key("ctrl+a"); b.c.click(400, 400); b.c.key("ctrl+f"); b.c.type("x"); b.shows("Two"); b.c.key("ctrl+pageup"); b.shows("One")
        b.c.key("ctrl+pageup"); b.shows("Two")  # The last of all tabs.
        b.c.click(2, 10); time.sleep(.05); assert b.name() == "Two"  # Nothing is in the corner.
        b.c.close(b.win); assert b.end() == (0, "")

def copies_long_texts():
    with tempfile.TemporaryDirectory() as d, Server() as s:
        words = " ".join(f"word{i}" for i in range(90000)); open(d + "/long.html", "w").write(f"<title>Long</title><p>{words}")
        b = Browser(s, page=d + "/long.html"); b.shows("Long"); b.c.key("ctrl+a"); b.c.key("ctrl+c"); until(lambda: b.c.clipboard().decode().split() == words.split())
        b.c.close(b.win); assert b.end() == (0, "")

def sticks_until_its_container_ends():
    with tempfile.TemporaryDirectory() as d, Server() as s:
        page = "<title>Sticky</title><body style='margin:0'><main style='height:1800px;background:#0000ff'><header style='position:sticky;top:0;height:60px;background:#ff0000'></header><div style='height:1740px'></div></main><div style='height:1200px;background:#00ff00'></div>"
        open(d + "/sticky.html", "w").write(page)
        b = Browser(s, page=d + "/sticky.html"); b.shows("Sticky")
        until(lambda: b.color(700, 100) == (255, 0, 0))
        b.c.key("pagedown"); time.sleep(.15); assert b.color(700, 100) == (255, 0, 0), b.color(700, 100)
        b.c.key("pagedown"); time.sleep(.15); assert b.color(700, 100) == (255, 0, 0), b.color(700, 100)
        b.c.key("end"); time.sleep(.15); assert b.color(700, 100) == (0, 255, 0), b.color(700, 100)
def edits_page_controls():
    with tempfile.TemporaryDirectory() as d, Server() as s:
        page = d + "/controls.html"
        open(page, "w").write("<title>Controls</title><body style='margin:0'><input value='a' style='width:180px;height:30px'><div style='height:35px'><input type=checkbox></div><div style='height:35px'><input type=radio></div><div style='height:60px'><textarea>x</textarea></div>")
        b = Browser(s, page=page); b.shows("Controls")
        # A text field takes typing, and gives back what it holds.
        before = b.c.pixels(b.win, *b.size()); b.c.click(7, 85); b.c.type("z")
        until(lambda: b.c.pixels(b.win, *b.size()) != before)
        # The whole shows as selected when ctrl+a is pressed, and the caret moves with the arrow keys.
        before = b.c.pixels(b.win, *b.size()); b.c.key("ctrl+a")
        until(lambda: b.c.pixels(b.win, *b.size()) != before)
        b.c.key("ctrl+c"); until(lambda: b.c.clipboard().decode() == "az")
        before = b.c.pixels(b.win, *b.size()); b.c.key("left")
        until(lambda: b.c.pixels(b.win, *b.size()) != before)
        # A checkbox and a radio mark themselves when clicked.
        before = b.c.pixels(b.win, *b.size()); b.c.click(10, 115)
        until(lambda: b.c.pixels(b.win, *b.size()) != before)
        before = b.c.pixels(b.win, *b.size()); b.c.click(10, 150)
        until(lambda: b.c.pixels(b.win, *b.size()) != before)
        # A text area takes typing, and Escape lets go of it.
        before = b.c.pixels(b.win, *b.size()); b.c.click(10, 185); b.c.type("y")
        until(lambda: b.c.pixels(b.win, *b.size()) != before)
        before = b.c.pixels(b.win, *b.size()); b.c.key("esc")
        until(lambda: b.c.pixels(b.win, *b.size()) != before)
        b.c.close(b.win); assert b.end() == (0, "")

def kids(pid):
    """The living children of a process, from /proc."""
    out = set()
    for t in os.listdir(f"/proc/{pid}/task"):
        try: out.update(int(c) for c in open(f"/proc/{pid}/task/{t}/children").read().split())
        except OSError: pass
    return out

def a_dead_tab_leaves_the_browser():
    """Every page is loaded by its own process: when that process dies the tab shows the error page and the browser goes on."""
    with Site({"/": plain("Home", "#040506", block("/two")), "/two": plain("Two", "#070809")}) as web, Server() as s:
        s.env["BLOODBROWSER_TABFAULT"] = "crash:/two"
        b = Browser(s, page=web.at + "/")
        b.shows("Home"); until(lambda: b.color(20, 100) == (1, 2, 3))
        assert not kids(b.p.pid), "the child that loaded the page is left behind"
        b.c.click(20, 100)
        b.shows("Cannot open this page")
        assert b.p.poll() is None, "the browser died with the tab"
        assert not kids(b.p.pid), "the crashed child is left behind"
        b.c.key("alt+left"); b.shows("Home")
        b.c.close(b.win); assert b.end() == (0, "")

def garbage_and_a_hang_are_contained():
    """A loader that sends damage or nothing at all costs only its own tab."""
    for fault in ("garbage", "hang"):
        with Site({"/": plain("Home", "#040506", block("/two")), "/two": plain("Two", "#070809")}) as web, Server() as s:
            s.env["BLOODBROWSER_TABFAULT"] = f"{fault}:/two"; s.env["BLOODBROWSER_TABWAIT"] = "500"
            b = Browser(s, page=web.at + "/")
            b.shows("Home")
            b.c.click(20, 100); b.shows("Cannot open this page")
            time.sleep(.2)
            assert b.p.poll() is None, f"the browser died with the {fault} tab"
            assert not kids(b.p.pid), f"the {fault} child is left behind"
            b.c.close(b.win); assert b.end() == (0, "")

def run(f):
    try: f(); return f.__name__, ""
    except Exception: return f.__name__, traceback.format_exc(limit=-3)

if __name__ == "__main__":
    tests = [opens_and_closes, follows_its_size, works_without_shared_memory, grows_on_a_dense_screen, fits_a_small_screen, shows_its_cookie, says_why_it_cannot_start, goes_from_page_to_page, keeps_tabs, finds_words, opens_pages_from_the_web, asks_once_for_what_it_has_seen, keeps_web_pages_out_of_files, keeps_its_place, scrolls_inside_a_box, keeps_what_is_selected, knows_other_keyboards, reads_sheets_as_they_are, works_with_tabs_behind, copies_long_texts, a_dead_tab_leaves_the_browser, garbage_and_a_hang_are_contained, sticks_until_its_container_ends, edits_page_controls, ends_when_the_server_dies, ends_whenever_the_server_dies, leaves_no_shared_memory]
    with ThreadPoolExecutor(4) as ex: res = list(ex.map(run, tests))
    for name, why in res: print("FAIL" if why else "ok  ", name, why)
    sys.exit(any(why for _, why in res))
