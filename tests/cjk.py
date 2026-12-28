"""Checks that CJK fallback draws glyphs and keeps full-em advances."""
import os, struct, subprocess, sys, tempfile, zlib


def pixels(path):
    data = open(path, "rb").read()
    at = 8
    chunks = []
    while at < len(data):
        size = struct.unpack(">I", data[at:at + 4])[0]
        kind = data[at + 4:at + 8]
        body = data[at + 8:at + 8 + size]
        at += size + 12
        if kind == b"IHDR":
            width, height, depth, color, _, _, interlace = struct.unpack(">IIBBBBB", body)
            channels = {2: 3, 6: 4}.get(color, 0)
            assert depth == 8 and channels and interlace == 0
        elif kind == b"IDAT":
            chunks.append(body)
        elif kind == b"IEND":
            break
    raw = zlib.decompress(b"".join(chunks))
    stride = width * channels
    rows = []
    previous = bytearray(stride)
    pos = 0
    for _ in range(height):
        mode = raw[pos]
        row = bytearray(raw[pos + 1:pos + 1 + stride])
        pos += stride + 1
        for i in range(stride):
            left = row[i - channels] if i >= channels else 0
            above = previous[i]
            upper_left = previous[i - channels] if i >= channels else 0
            if mode == 1:
                row[i] = (row[i] + left) & 255
            elif mode == 2:
                row[i] = (row[i] + above) & 255
            elif mode == 3:
                row[i] = (row[i] + (left + above) // 2) & 255
            elif mode == 4:
                p = left + above - upper_left
                pa, pb, pc = abs(p - left), abs(p - above), abs(p - upper_left)
                near = left if pa <= pb and pa <= pc else above if pb <= pc else upper_left
                row[i] = (row[i] + near) & 255
            else:
                assert mode == 0
        rows.append(row)
        previous = row
    return width, height, channels, rows


def main(shoot):
    page = """<!doctype html><meta charset=utf-8>
<style>body{margin:0;font:16px/24px sans-serif;color:black}</style>
GLYPH<span style="display:inline-block;width:4px;height:4px;background:red"></span>"""
    with tempfile.TemporaryDirectory() as folder:
        images = []
        for char in ("中", "文", "あ", "日"):
            html = os.path.join(folder, "cjk.html")
            png = os.path.join(folder, "cjk.png")
            open(html, "w", encoding="utf-8").write(page.replace("GLYPH", char))
            run = subprocess.run([shoot, "40", "32", html, png], capture_output=True, text=True)
            assert run.returncode == 0, run.stderr
            width, height, channels, rows = pixels(png)
            ink = sum(1 for y in range(height) for x in range(width)
                      if rows[y][x * channels:x * channels + 3] not in (b"\xff\xff\xff", b"\xff\x00\x00"))
            red = [(x, y) for y in range(height) for x in range(width)
                   if rows[y][x * channels:x * channels + 3] == b"\xff\x00\x00"]
            assert ink > 20, f"expected visible CJK glyph for {char}, got {ink} ink pixels"
            assert red and min(x for x, _ in red) == 16, f"one Han character should advance 16px, red starts at {min((x for x, _ in red), default=None)}"
            images.append(rows)
        assert images[0] != images[1], "distinct Han characters rendered as the same glyph"
    print("distinct CJK glyphs visible; Han characters advance 16px")


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]))
