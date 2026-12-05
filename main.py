#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast — make.fun entry.

Renders one plated one-egg breakfast (sunny-side-up egg on toast,
sambal drizzle, herbs, fork at the side) as a PNG and writes it to
$MAKEFUN_OUTPUT_DIR/entry.png. Standard library only (zlib + struct);
no PIL, no bundled image — the picture is drawn procedurally so the
grader can reproduce it from this file alone.

Gate: whole PNG or JPEG, at most 1 MiB, at most 1024x1024 px.
Canvas here is 800x800.
"""
import math
import os
import struct
import zlib

W = H = 800


def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, pixels, w, h):
    """pixels: bytearray of w*h*3 RGB bytes, top row first."""
    raw = b"".join(
        b"\x00" + bytes(pixels[y * w * 3:(y + 1) * w * 3])
        for y in range(h)
    )
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(raw, 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def _set(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(rgb)

    def fill_rect(self, x0, y0, x1, y1, rgb):
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(self.w, x1), min(self.h, y1)
        row = bytes(rgb) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def fill_circle(self, cx, cy, r, rgb):
        r2 = r * r
        for y in range(max(0, cy - r), min(self.h, cy + r + 1)):
            dy = y - cy
            dx = int(math.sqrt(max(0, r2 - dy * dy)))
            self.fill_rect(cx - dx, y, cx + dx + 1, y + 1, rgb)

    def fill_ellipse(self, cx, cy, rx, ry, rgb):
        for y in range(max(0, cy - ry), min(self.h, cy + ry + 1)):
            dy = (y - cy) / ry
            dx = int(rx * math.sqrt(max(0.0, 1.0 - dy * dy)))
            self.fill_rect(cx - dx, y, cx + dx + 1, y + 1, rgb)

    def fill_rounded_rect(self, x0, y0, x1, y1, r, rgb):
        self.fill_rect(x0 + r, y0, x1 - r, y1, rgb)
        self.fill_rect(x0, y0 + r, x1, y1 - r, rgb)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.fill_circle(cx, cy, r, rgb)


def draw_breakfast():
    c = Canvas(W, H, (172, 128, 80))  # warm wooden table
    # Plank seams on the table.
    for y in (198, 398, 598):
        c.fill_rect(0, y, W, y + 5, (146, 104, 62))
    # Soft shadow under the plate.
    c.fill_ellipse(404, 716, 312, 34, (120, 84, 48))
    # Plate: rim + well.
    c.fill_circle(400, 410, 302, (226, 221, 210))
    c.fill_circle(400, 410, 282, (250, 247, 241))
    c.fill_circle(400, 410, 268, (243, 239, 231))
    # Toast slice (crust, then crumb).
    c.fill_rounded_rect(258, 296, 544, 544, 30, (176, 110, 52))
    c.fill_rounded_rect(274, 312, 528, 528, 22, (233, 181, 112))
    # Toasted spots on the crumb.
    c.fill_ellipse(320, 350, 26, 14, (214, 154, 84))
    c.fill_ellipse(480, 500, 30, 15, (214, 154, 84))
    c.fill_ellipse(500, 350, 20, 11, (220, 162, 92))
    # Egg white: a slightly irregular sunny-side-up blob. The yolk
    # sits proud in the middle so the plate reads as one egg, not a
    # pile — the "one egg, stretched by the kitchen" idea of the dish.
    for cx, cy, r in ((400, 420, 104), (348, 392, 68), (456, 396, 64),
                      (448, 462, 68), (352, 458, 64), (400, 372, 60)):
        c.fill_circle(cx, cy, r, (252, 250, 243))
    # Yolk: glossy orange with a highlight.
    c.fill_circle(400, 414, 60, (222, 122, 12))
    c.fill_circle(400, 414, 56, (245, 152, 18))
    c.fill_circle(382, 394, 17, (255, 198, 84))
    c.fill_circle(418, 432, 9, (255, 190, 70))
    # Sambal drizzle: red beads zig-zagging over toast and egg edge.
    for x, y in ((300, 480), (330, 505), (360, 482), (392, 508),
                 (424, 484), (456, 506), (488, 482), (512, 500),
                 (300, 330), (340, 318), (470, 322), (505, 336)):
        c.fill_circle(x, y, 9, (196, 42, 26))
        c.fill_circle(x - 2, y - 2, 3, (226, 74, 52))
    # Herb flecks.
    for x, y in ((330, 430), (470, 450), (420, 350), (360, 500),
                 (500, 420), (310, 380), (455, 520)):
        c.fill_ellipse(x, y, 7, 4, (72, 138, 58))
    # Fork on the right: handle + head + four tines.
    c.fill_rounded_rect(648, 330, 676, 580, 12, (188, 190, 194))
    c.fill_rounded_rect(640, 224, 684, 336, 10, (200, 202, 206))
    for tx in (644, 656, 668, 680):
        c.fill_rect(tx, 196, tx + 6, 240, (200, 202, 206))
    # A few chilli flakes and crumbs on the plate.
    for x, y in ((250, 620), (540, 640), (560, 300), (240, 300)):
        c.fill_circle(x, y, 4, (178, 60, 30))
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    canvas = draw_breakfast()
    size = write_png(path, canvas.px, W, H)
    print(f"wrote {W}x{H} PNG ({size} bytes) to {path}")


if __name__ == "__main__":
    main()
