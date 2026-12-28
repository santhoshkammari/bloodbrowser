"""Uses the desktop browser like a person, on private X servers. Usage: shell.py BINARY ENGINE"""
import os, signal, struct, subprocess, sys, tempfile, threading, time, traceback
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from x import Client, Server

BIN, ENGINE = (os.path.abspath(a) for a in sys.argv[1:3])
HOME = """<!doctype html><meta charset=utf-8><title>Home</title><body style="font:16px sans-serif;margin:20px"><p style="margin:0;height:30px"><a href=two>two</a></p>
<p style="margin:0;height:30px"><a href=two target=_blank>blank</a></p><p style="margin:0;height:40px"><input id=t style="width:200px;height:24px"></p>
<p style="margin:0;height:40px"><select id=s style="width:160px;height:24px"><option>Red<option>Green<option>Blue</select></p><p style="margin:0;height:40px"><a href=file>get</a></p>
<script>t.oninput=()=>document.title='typed '+t.value;s.onchange=()=>document.title='chose '+s.value;onresize=()=>document.title=innerWidth+'x'+innerHeight;onscroll=()=>document.title='at '+scrollY</script><div style="height:3000px"></div><p>needle"""
PAGES = {"/": HOME, "/two": "<!doctype html><title>Two</title><body style='background:#0f0'>", "/red": "<!doctype html><title>Red</title><body style='background:#f00'>",
    "/peek": "<!doctype html><title>Peek</title><script>onload=()=>{location='file:///etc/hostname';setTimeout(()=>document.title='stayed',300)}</script>",
    "/cookie": "<!doctype html><script>document.title='had '+document.cookie;document.cookie='a=1'</script>"}
class Site(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("?")[0]; body = b"data" if path == "/file" else PAGES.get(path, "<title>none</title>").encode()
        self.send_response(200); self.send_header("Content-Type", "application/zip" if path == "/file" else "text/html"); self.send_header("Content-Length", str(len(body)))
        if path == "/file": self.send_header("Content-Disposition", 'attachment; filename="../.a b.zip"')
        self.end_headers(); self.wfile.write(body)
    def log_message(self, *_): pass

def until(what, seconds=8):
    end = time.time() + seconds
    while time.time() < end:
        got = what()
        if got: return got
        time.sleep(.005)
    raise AssertionError("waited too long")

class Shell:
    def __init__(self, server, page="", home=None):
        env = {**server.env, "BLOODBROWSER_ENGINE": ENGINE, **({"HOME": home} if home else {})}
        self.p = subprocess.Popen([BIN] + ([page if ":" in page else URL + page] if page is not None else []), env=env, stderr=subprocess.PIPE, text=True); self.c = Client(server.n)
        self.win = until(lambda: next(iter(self.c.windows()), None)); self.c.press(())
    def name(self): return self.c.prop(self.win, "_NET_WM_NAME").decode().removesuffix(" - bloodbrowser")
    def shows(self, name):
        try: until(lambda: self.name() == name)
        except AssertionError: raise AssertionError(f"shows {self.name()!r}, not {name!r}") from None
    def color(self, x, y): b, g, r = self.c.ask(73, 2, struct.pack("<IhhHHI", self.win, x, y, 1, 1, 0xffffffff))[32:35]; return r, g, b
    def has(self, x, y, color): 
        try: until(lambda: self.color(x, y) == color)
        except AssertionError: raise AssertionError(f"{x},{y} is {self.color(x, y)}, not {color}") from None
    def go(self, page): self.c.key("ctrl+l"); self.c.type(URL[7:] + page); self.c.key("enter")
    def engines(self): return [int(p) for p in subprocess.run(["pgrep", "-P", str(self.p.pid)], capture_output=True, text=True).stdout.split()]
    def end(self):
        kids = self.engines(); self.c.close(self.win); code = self.p.wait(5); err = self.p.stderr.read(); assert (code, err) == (0, ""), (code, err)
        until(lambda: not any(os.path.exists(f"/proc/{k}") for k in kids))

GREEN, RED, WHITE = (0, 255, 0), (255, 0, 0), (255, 255, 255)

def tabs_open_switch_and_close(s):
    b = Shell(s, "two"); b.shows("Two"); b.has(600, 400, GREEN)
    b.c.key("ctrl+t"); b.shows("bloodbrowser"); b.has(600, 700, WHITE); b.c.type(URL[7:] + "red"); b.c.key("enter"); b.shows("Red"); b.has(600, 400, RED)
    b.c.click(100, 20); b.shows("Two"); b.has(600, 400, GREEN); b.c.key("ctrl+tab"); b.shows("Red"); b.c.key("ctrl+1"); b.shows("Two")
    b.c.key("ctrl+w"); b.shows("Red"); b.has(600, 400, RED); b.c.key("ctrl+shift+t"); b.shows("Two"); b.c.click(455, 21); b.shows("Red")
    b.c.key("ctrl+w"); assert b.p.wait(5) == 0

def tabs_are_dragged(s):
    b = Shell(s, "two"); b.shows("Two"); b.c.key("ctrl+t"); b.c.type(URL[7:] + "red"); b.c.key("enter"); b.shows("Red")
    b.c.move(300, 20); b.c.fake(4, 1); [b.c.move(x, 20) for x in range(300, 60, -20)]; b.c.fake(5, 1)
    time.sleep(.2); b.c.key("ctrl+2"); b.shows("Two"); b.c.key("ctrl+1"); b.shows("Red"); b.end()

def forms_and_lists(s):
    b = Shell(s); b.shows("Home"); b.c.click(100, 172); b.c.type("a b"); b.shows("typed a b"); b.c.key("ctrl+a"); b.c.key("ctrl+c"); time.sleep(.2); assert b.c.clipboard() == b"a b"; b.c.focus(b.win)
    b.c.key("ctrl+v"); time.sleep(.1); b.c.key("end"); b.c.type("c"); b.shows("typed a bc")
    b.c.click(100, 212); time.sleep(.3); b.c.key("down"); b.c.key("enter"); b.shows("chose Green"); b.c.click(100, 212); time.sleep(.3); b.c.click(60, 303); b.shows("chose Blue"); b.end()

def links_and_history(s):
    b = Shell(s); b.shows("Home"); b.c.key("alt+left"); time.sleep(.3); b.shows("Home")  # Nothing lies before the first page.
    b.c.click(33, 110); b.shows("Two"); b.c.key("alt+left"); b.shows("Home"); b.c.key("alt+right"); b.shows("Two"); b.c.click(23, 59); b.shows("Home")
    b.c.click(33, 140); b.shows("Two"); b.c.key("ctrl+1"); b.shows("Home"); b.c.move(33, 110); time.sleep(.3); b.c.click(33, 110, 2); time.sleep(.5); b.shows("Home"); b.c.key("ctrl+2"); b.shows("Two"); b.end()

def scrolls_and_finds(s):
    b = Shell(s); b.shows("Home"); b.c.click(600, 500, 5); until(lambda: b.name().startswith("at ")); b.c.key("home"); time.sleep(.3)
    b.c.key("ctrl+f"); b.c.type("needle"); until(lambda: b.name().startswith("at ") and int(b.name()[3:]) > 2000); b.c.key("esc")
    b.c.move(1360, 700); b.c.fake(4, 1); b.c.move(1360, 90); until(lambda: int(b.name()[3:]) < 300); b.c.fake(5, 1); b.end()

def follows_its_size(s):
    b = Shell(s); b.shows("Home")
    for w, h in [(700, 500), (1800, 900), (900, 600)]: b.c.resize(b.win, w, h); b.shows(f"{w - 12}x{h - 80}")
    b.c.resize(b.win, 1, 1); time.sleep(.2); b.c.resize(b.win, 1000, 700); b.shows("988x620"); b.end()

def a_dead_page_leaves_the_others(s):
    b = Shell(s, "two"); b.shows("Two"); time.sleep(.3); first = min(b.engines()); page = [k for k in b.engines()]
    b.c.key("ctrl+t"); b.c.type(URL[7:] + "red"); b.c.key("enter"); b.shows("Red"); b.c.key("ctrl+1"); b.shows("Two")
    for k in page: os.kill(k, signal.SIGKILL)
    b.has(600, 200, WHITE); time.sleep(.2); b.c.key("ctrl+r"); b.shows("Two"); b.has(600, 400, GREEN); b.end()

def keeps_downloads(s):
    with tempfile.TemporaryDirectory() as home:
        b = Shell(s, home=home); b.shows("Home"); d = home + "/Downloads"
        for n in (1, 2): b.c.click(33, 250); until(lambda: os.path.isdir(d) and len(os.listdir(d)) == n)
        time.sleep(.1); names = sorted(os.listdir(d)); assert not any(f.startswith(".") for f in names) and all(open(f"{d}/{f}").read() == "data" for f in names), names; assert set(os.listdir(home)) <= {".cache", "Downloads"}, os.listdir(home); b.end()

def the_web_reads_no_files(s):
    b = Shell(s, "peek"); b.shows("stayed"); time.sleep(.5); b.shows("stayed"); b.end()

def opens_files_alone(s):
    with tempfile.NamedTemporaryFile("w", suffix=".html") as f:
        f.write("<title>Mine</title>"); f.flush(); b = Shell(s, "file://" + f.name); b.shows("Mine"); b.go("two"); b.shows("Two"); b.end()

def tabs_share_cookies(s):
    b = Shell(s, "cookie"); b.shows("had"); time.sleep(.3); b.c.key("ctrl+t"); b.c.type(URL[7:] + "cookie"); b.c.key("enter"); b.shows("had a=1"); b.end()

def says_what_is_wrong(s):
    b = Shell(s, "http://127.0.0.1:1/"); b.has(430, 325, (26, 115, 232)); b.go("two"); b.shows("Two"); b.has(600, 400, GREEN); b.end()

def many_tabs(s):
    b = Shell(s, "two"); b.shows("Two")
    for _ in range(60): b.c.key("ctrl+t")
    b.c.type(URL[7:] + "red"); b.c.key("enter"); b.shows("Red"); b.c.key("ctrl+1"); b.shows("Two"); b.has(600, 400, GREEN); b.end()

def grows_on_a_dense_screen():
    with Server("2560x1536x24") as s: b = Shell(s, "two"); b.shows("Two"); b.has(600, 900, GREEN); b.has(600, 154, WHITE); b.end()
def works_without_shared_memory():
    with Server("1366x768x24", "-extension", "MIT-SHM") as s: b = Shell(s, "two"); b.shows("Two"); b.has(600, 400, GREEN); b.has(1000, 700, GREEN); b.end()

TESTS = [tabs_open_switch_and_close, tabs_are_dragged, forms_and_lists, links_and_history, scrolls_and_finds, follows_its_size, a_dead_page_leaves_the_others, keeps_downloads, the_web_reads_no_files,
    opens_files_alone, tabs_share_cookies, says_what_is_wrong, many_tabs, grows_on_a_dense_screen, works_without_shared_memory]

def run(test):
    try:
        if test.__code__.co_argcount:
            with Server() as s: test(s)
        else: test()
        return True
    except Exception: print(f"FAIL {test.__name__}\n{traceback.format_exc(limit=-3)}", flush=True)

if __name__ == "__main__":
    web = ThreadingHTTPServer(("127.0.0.1", 0), Site); threading.Thread(target=web.serve_forever, daemon=True).start(); URL = f"http://127.0.0.1:{web.server_port}/"
    with ThreadPoolExecutor(4) as pool: good = sum(map(bool, pool.map(run, [t for t in TESTS if len(sys.argv) < 4 or t.__name__ == sys.argv[3]])))
    print(f"shell: {good} passed"); sys.exit(good != (len(TESTS) if len(sys.argv) < 4 else 1))
