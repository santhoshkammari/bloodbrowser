#!/usr/bin/env python3
"""Saves a web page with its style sheets and pictures, to open without the web: save.py ADDRESS FOLDER [ROOT]

ROOT is where addresses that start with a slash are looked for, when that is not the top of the site.
"""
import hashlib
import pathlib
import re
import sys
import urllib.parse
import urllib.request


def fetch(address):
    ask = urllib.request.Request(address, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) bloodbrowser"})
    with urllib.request.urlopen(ask, timeout=20) as r:
        return r.read(), r.url


def keep(address, folder, base):
    """Saves one file that the page needs and returns its new name, or the full address if it cannot be read."""
    address = address.replace("&amp;", "&")
    if len(sys.argv) > 3 and address.startswith("/") and not address.startswith("//"):
        address = sys.argv[3].rstrip("/") + address
    full = urllib.parse.urljoin(base, address)
    if not full.startswith("http"):
        return address
    end = pathlib.PurePosixPath(urllib.parse.urlparse(full).path).suffix[:6]
    name = hashlib.sha1(full.encode()).hexdigest()[:10] + end
    if (folder / name).exists():
        return name
    try:
        data, real = fetch(full)
    except OSError as e:
        print("not saved:", full, e, file=sys.stderr)
        return full
    if end == ".css":
        text = data.decode("utf-8", "replace")
        text = re.sub(r"""(@import\s+(?:url\()?["']?)([^"')\s;]+)""", lambda m: m[1] + keep(m[2], folder, real), text)
        text = re.sub(r"""(\burl\(\s*["']?)(?!data:|#)([^"')\s]+)""", lambda m: m[1] + keep(m[2], folder, real), text)
        data = text.encode()
    (folder / name).write_bytes(data)
    return name


def main():
    address, folder = sys.argv[1], pathlib.Path(sys.argv[2])
    folder.mkdir(parents=True, exist_ok=True)
    data, real = fetch(address)
    text = data.decode("utf-8", "replace")

    def tag(m):
        t = m[0]
        if t[:5].lower() == "<link" and not re.search(r"rel=[\"']?[^\"'>]*stylesheet", t, re.I):
            return t
        return re.sub(r"""(\s(?:src|href)\s*=\s*["']?)([^"'\s>]+)""", lambda a: a[1] + keep(a[2], folder, real), t, flags=re.I)

    text = re.sub(r"<(?:link|img)\b[^>]*>", tag, text, flags=re.I)
    (folder / "index.html").write_text(text)


main()
