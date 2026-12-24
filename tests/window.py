"""Opens the real browser on private X servers and looks at what is on screen. Usage: window.py BINARY"""
import os, subprocess, sys, tempfile, time, traceback
from concurrent.futures import ThreadPoolExecutor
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
    write("one.html", "<title>One</title><body style='margin:0'><a href=two.html style='display:block;width:300px;height:100px;background:#010203'></a><p>needle <b>Needle</b> hay needle")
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
        b = Browser(s, page=pages(d)); b.shows("One"); until(lambda: b.color(20, 100) == (1, 2, 3));
        before = b.c.pixels(b.win, 600, 300)[600 * 185 * 4:]; b.c.key("ctrl+f"); b.c.type("needle")
        until(lambda: b.c.pixels(b.win, 600, 300)[600 * 185 * 4:] != before); b.c.key("esc"); until(lambda: b.c.pixels(b.win, 600, 300)[600 * 185 * 4:] == before)
        b.c.close(b.win); assert b.end() == (0, "")

def run(f):
    try: f(); return f.__name__, ""
    except Exception: return f.__name__, traceback.format_exc(limit=-3)

if __name__ == "__main__":
    tests = [opens_and_closes, follows_its_size, works_without_shared_memory, grows_on_a_dense_screen, fits_a_small_screen, shows_its_cookie, says_why_it_cannot_start, goes_from_page_to_page, keeps_tabs, finds_words, ends_when_the_server_dies, ends_whenever_the_server_dies, leaves_no_shared_memory]
    with ThreadPoolExecutor(4) as ex: res = list(ex.map(run, tests))
    for name, why in res: print("FAIL" if why else "ok  ", name, why)
    sys.exit(any(why for _, why in res))
