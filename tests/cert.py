"""Checks that the browser refuses a site with a bad certificate, and that the check can fail. Usage: cert.py BINARY"""
import os, socket, ssl, subprocess, sys, tempfile, threading, time, traceback
from x import Client, Server

BIN = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else "bloodbrowser"

# A throwaway self-signed certificate (ECDSA P-256, CN=localhost, also for 127.0.0.1, good to 2126).
# Its key is public and guards nothing: it exists only so the site below can hold up a certificate
# that no one trusts, which is the one thing wrong with it.
CERT = b"""-----BEGIN CERTIFICATE-----
MIIBmzCCAUGgAwIBAgIUVo65cyLNbz1DWyX1AeQZ4tE7ZfwwCgYIKoZIzj0EAwIw
FDESMBAGA1UEAwwJbG9jYWxob3N0MCAXDTI2MTIyODA4MDIxNFoYDzIxMjYxMjA0
MDgwMjE0WjAUMRIwEAYDVQQDDAlsb2NhbGhvc3QwWTATBgcqhkjOPQIBBggqhkjO
PQMBBwNCAASU8yXUqjD9km7eirkuLv1/fMTEaDeMtpAcx65/oyOvki9zpnJP+hhq
U8hxYbMt2X5MqE/3k+jIyxSO6BCBTPboo28wbTAdBgNVHQ4EFgQU1mkeN01LsMqa
CURlG1I7zG+ayrMwHwYDVR0jBBgwFoAU1mkeN01LsMqaCURlG1I7zG+ayrMwDwYD
VR0TAQH/BAUwAwEB/zAaBgNVHREEEzARgglsb2NhbGhvc3SHBH8AAAEwCgYIKoZI
zj0EAwIDSAAwRQIhAMICaNd0qg0kCTyjbmn4spjB8ifARz87FQGviAo0ympQAiAD
MV09s9vrusH2y6SB63CY+sG2xHVY89KXUx8M3/hKfA==
-----END CERTIFICATE-----
"""
KEY = b"""-----BEGIN PRIVATE KEY-----
MIGHAgEAMBMGByqGSM49AgEGCCqGSM49AwEHBG0wawIBAQQgg8PJPs1nmu+X9Cew
/unWUKJGpg5qWkwsp3e+c0sVaMmhRANCAASU8yXUqjD9km7eirkuLv1/fMTEaDeM
tpAcx65/oyOvki9zpnJP+hhqU8hxYbMt2X5MqE/3k+jIyxSO6BCBTPbo
-----END PRIVATE KEY-----
"""

PAGE = b"<!doctype html><title>Bad Site</title><body style='margin:0;background:#030405'>"
ANSWER = b"HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nContent-Length: " + str(len(PAGE)).encode() + b"\r\nConnection: close\r\n\r\n" + PAGE
REFUSED = "Cannot open this page"  # The title of the page the engine shows when it refuses.

def until(what, seconds=10):
    end = time.time() + seconds
    while time.time() < end:
        got = what()
        if got: return got
        time.sleep(.01)
    raise AssertionError("waited too long")

class Site:
    """A site on this machine over TLS with the certificate above, or over plain HTTP without it.
    `handed` counts TLS handshakes that finished, `killed` the visitors that died on the certificate
    with an alert naming it, and `served` the pages handed over."""
    def __init__(self, tls=True):
        self.tls = tls; self.handed = 0; self.killed = 0; self.served = 0; self.stop = False; self.files = []
        self.p = socket.socket(); self.p.bind(("127.0.0.1", 0)); self.p.listen(16)
        self.port = self.p.getsockname()[1]
        self.at = f"{'https' if tls else 'http'}://127.0.0.1:{self.port}/"
        self.ctx = None
        if tls:
            self.ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            self.ctx.minimum_version = ssl.TLSVersion.TLSv1_3
            for blob in (CERT, KEY):
                fd, name = tempfile.mkstemp(); self.files.append(name)
                with os.fdopen(fd, "wb") as f: f.write(blob)
            self.ctx.load_cert_chain(self.files[0], self.files[1])
    def loop(self):
        while not self.stop:
            try: c, _ = self.p.accept()
            except OSError: return
            threading.Thread(target=self.serve, args=(c,), daemon=True).start()
    def serve(self, c):
        c.settimeout(10)
        try:
            if self.ctx: c = self.ctx.wrap_socket(c, server_side=True); self.handed += 1
            if c.recv(65536): c.sendall(ANSWER); self.served += 1
        except ssl.SSLError as e:
            # The engine refuses the certificate mid-handshake and sends a fatal alert naming it.
            if "CERTIFICATE" in (e.reason or ""): self.killed += 1
        except OSError: pass
        finally:
            try: c.close()
            except OSError: pass
    def probe(self):
        """A client that trusts nothing fetches the site, and the page must come back: this proves
        the site itself works and that the certificate is the only thing wrong with it."""
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE; ctx.minimum_version = ssl.TLSVersion.TLSv1_3
        with socket.create_connection(("127.0.0.1", self.port), timeout=5) as raw, ctx.wrap_socket(raw) as c:
            c.sendall(b"GET / HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n")
            got = b""
            while len(got) < 65536:
                part = c.recv(4096)
                if not part: break
                got += part
        assert PAGE in got, got[:200]
    def __enter__(self):
        self.t = threading.Thread(target=self.loop, daemon=True); self.t.start(); return self
    def __exit__(self, *_):
        self.stop = True
        try: self.p.close()
        except OSError: pass
        for name in self.files:
            try: os.unlink(name)
            except OSError: pass

class Open:
    """The browser on a private X server, with one address open in it."""
    def __init__(self, server, url):
        self.p = subprocess.Popen([BIN, url], env=server.env, stderr=subprocess.PIPE, text=True)
        self.c = Client(server.n)
        self.win = until(lambda: next(iter(self.c.windows()), None))
    def name(self): return self.c.prop(self.win, "_NET_WM_NAME").decode().removesuffix(" - bloodbrowser")
    def settled(self):
        """Waits for the page to land, on either the refusal or the site's own page."""
        until(lambda: self.name() in (REFUSED, "Bad Site"))
        return self.name()
    def end(self): code = self.p.wait(5); return code, self.p.stderr.read()

def refuses_a_bad_certificate():
    with Site() as site, Server() as s:
        site.probe(); killed, served = site.killed, site.served
        b = Open(s, site.at)
        assert b.settled() == REFUSED, "the site with the bad certificate opened"
        until(lambda: site.killed > killed)  # The engine died on the certificate, with an alert naming it.
        assert site.served == served, "the site handed its page over"
        b.c.close(b.win); assert b.end() == (0, "")

def the_check_catches_a_page_that_loads():
    """The same check against the same site over plain HTTP: the engine must open it, so the check
    must say it did. A check that passed here would prove nothing about certificates."""
    with Site(tls=False) as site, Server() as s:
        b = Open(s, site.at)
        assert b.settled() == "Bad Site", "the refusal check passed on a page that loaded"
        assert site.served == 1
        b.c.close(b.win); assert b.end() == (0, "")

def run(f):
    try: f(); return f.__name__, ""
    except Exception: return f.__name__, traceback.format_exc(limit=-3)

if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    tests = [refuses_a_bad_certificate, the_check_catches_a_page_that_loads]
    with ThreadPoolExecutor(2) as ex: res = list(ex.map(run, tests))
    for name, why in res: print("FAIL" if why else "ok  ", name, why)
    sys.exit(any(why for _, why in res))