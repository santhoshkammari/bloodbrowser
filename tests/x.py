"""Just enough X11 for the tests, with nothing to install: a private server, and a client that looks at the window."""
import os, socket, struct, subprocess, time

class Server:
    def __init__(self, screen="1366x768x24", *args, env=None):
        r, w = os.pipe()
        self.p = subprocess.Popen(["Xvfb", "-displayfd", str(w), "-screen", "0", screen, "-noreset", *args], pass_fds=[w], stderr=subprocess.DEVNULL)
        os.close(w)
        with os.fdopen(r) as f: self.n = f.readline().strip()
        assert self.n, "Xvfb did not start"
        self.env = {**os.environ, "DISPLAY": ":" + self.n, "XAUTHORITY": "/dev/null", **(env or {})}
    def __enter__(self): return self
    def __exit__(self, *_): self.p.kill(); self.p.wait()

class Client:
    def __init__(self, n, cookie=b""):
        self.s = socket.socket(socket.AF_UNIX); self.s.settimeout(5); self.s.connect("/tmp/.X11-unix/X" + n)
        name = b"MIT-MAGIC-COOKIE-1" if cookie else b""
        self.s.sendall(struct.pack("<BxHHHHxx", 0x6c, 11, 0, len(name), len(cookie)) + self.pad(name) + self.pad(cookie))
        head = self.read(8); assert head[0] == 1, "refused"
        d = head + self.read(struct.unpack_from("<H", head, 6)[0] * 4)
        self.base = struct.unpack_from("<I", d, 12)[0]
        at = 40 + (struct.unpack_from("<H", d, 24)[0] + 3) // 4 * 4 + d[29] * 8
        self.root = struct.unpack_from("<I", d, at)[0]; self.size = struct.unpack_from("<HH", d, at + 20)
    pad = staticmethod(lambda b: b + b"\0" * (-len(b) % 4))
    def read(self, n):
        b = b""
        while len(b) < n:
            k = self.s.recv(n - len(b)); assert k, "server gone"; b += k
        return b
    def send(self, op, arg, body): self.s.sendall(struct.pack("<BBH", op, arg, 1 + len(self.pad(body)) // 4) + self.pad(body))
    def ask(self, op, arg, body):
        self.send(op, arg, body)
        while True:
            p = self.read(32); assert p[0] != 0, f"X error {p[1]}"
            if p[0] == 1: return p + self.read(struct.unpack_from("<I", p, 4)[0] * 4)
    def atom(self, name): return struct.unpack_from("<I", self.ask(16, 0, struct.pack("<Hxx", len(name)) + name.encode()), 8)[0]
    def prop(self, win, name):
        r = self.ask(20, 0, struct.pack("<5I", win, self.atom(name), 0, 0, 999)); return r[32:32 + struct.unpack_from("<I", r, 16)[0] * r[1] // 8]
    def windows(self):
        """Top windows that are on screen, as id: (x, y, width, height)."""
        r = self.ask(15, 0, struct.pack("<I", self.root)); ids = struct.unpack_from(f"<{struct.unpack_from('<H', r, 16)[0]}I", r, 32)
        return {i: struct.unpack_from("<hhHH", self.ask(14, 0, struct.pack("<I", i)), 12) for i in ids if self.ask(3, 0, struct.pack("<I", i))[26] == 2}
    def pixels(self, win, w, h): return self.ask(73, 2, struct.pack("<IhhHHI", win, 0, 0, w, h, 0xffffffff))[32:]
    def resize(self, win, w, h): self.send(12, 0, struct.pack("<IHxxII", win, 12, w, h))
    def close(self, win): self.send(25, 0, struct.pack("<II", win, 0) + struct.pack("<BBHII12x", 33, 32, 0, win, self.atom("WM_PROTOCOLS")) [:12] + struct.pack("<I16x", self.atom("WM_DELETE_WINDOW")))
    # Keys and pointer, through the XTEST extension.
    def fake(self, kind, detail, x=0, y=0):
        if not hasattr(self, "test"):
            self.test = self.ask(98, 0, struct.pack("<Hxx", 5) + b"XTEST")[9]
            lo, hi = 8, 255; r = self.ask(101, 0, struct.pack("<BBxx", lo, hi - lo + 1)); per = r[1]
            syms = struct.unpack_from(f"<{(hi - lo + 1) * per}I", r, 32); self.codes = {}
            for i, s in enumerate(syms):
                if s and i % per < 2: self.codes.setdefault(s, (lo + i // per, i % per))
        self.send(self.test, 2, struct.pack("<BBxxIIxxxxxxxxhhxxxxxxxx", kind, detail, 0, self.root, x, y))
    def move(self, x, y): self.fake(6, 0, x, y)
    def click(self, x, y, button=1, hold=()):
        self.move(x, y); self.press(hold); self.fake(4, button); self.fake(5, button); self.press(hold, 3)
    KEYS = dict(ctrl=0xffe3, shift=0xffe1, alt=0xffe9, enter=0xff0d, esc=0xff1b, tab=0xff09, back=0xff08, delete=0xffff, left=0xff51, up=0xff52, right=0xff53, down=0xff54, pageup=0xff55, pagedown=0xff56, home=0xff50, end=0xff57, space=32, f5=0xffc2)
    def press(self, keys, kind=2):
        if not hasattr(self, "codes"): self.fake(6, 1)  # Finds the key codes.
        for k in keys: self.fake(kind, self.codes[self.KEYS.get(k) or ord(k)][0])
    def clipboard(self):
        """What is on the clipboard, also when it comes in parts."""
        win = self.own()
        clip, text, spot, incr = (self.atom(a) for a in ("CLIPBOARD", "UTF8_STRING", "SPOT", "INCR"))
        def take(first=False):
            for i in range(1000):
                # Asked again now and then: the text may not be there yet.
                if first and i % 20 == 0: self.send(24, 0, struct.pack("<5I", win, clip, text, spot, 0))
                r = self.ask(20, 1, struct.pack("<5I", win, spot, 0, 0, 0x1fffffff)); kind, n = struct.unpack_from("<I", r, 8)[0], struct.unpack_from("<I", r, 16)[0]
                if kind: return kind, r[32:32 + n * r[1] // 8]
                time.sleep(.005)
            raise AssertionError("nothing on the clipboard")
        kind, data = take(True)
        if kind != incr: return data
        out = []
        while (part := take()[1]): out.append(part)
        return b"".join(out)
    def own(self):
        """A window of the test's own, never shown."""
        if not hasattr(self, "mine"):
            self.mine = self.base + 1; self.send(1, 0, struct.pack("<IIhhHHHHII", self.mine, self.root, 0, 0, 1, 1, 0, 2, 0, 0))
        return self.mine
    def focus(self, win): self.send(42, 0, struct.pack("<II", win, 0))
    def key(self, name):
        """Presses keys together, such as `ctrl+l`."""
        ks = name.split("+") if name != "+" else ["+"]; self.press(ks); self.press(ks[::-1], 3)
    def type(self, text):
        self.press(())
        for c in text:
            code, shift = self.codes[ord(c)]
            if shift: self.press(["shift"])
            self.fake(2, code); self.fake(3, code)
            if shift: self.press(["shift"], 3)
