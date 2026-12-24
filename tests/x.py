"""Just enough X11 for the tests, with nothing to install: a private server, and a client that looks at the window."""
import os, socket, struct, subprocess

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
