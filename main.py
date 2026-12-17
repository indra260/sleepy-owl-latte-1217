"""Brewed to perfection: a sleepy owl barista's first latte art.

Draws one 1024x1024 PNG to /output/entry.png with a hand-written
stdlib PNG encoder: a tiny ruffled owl in a teal cafe apron, one
eye half-shut, pouring steamed milk from a steel pitcher into a
big ceramic mug whose foam heart is hilariously crooked.
Deterministic, standard library only.
"""
import binascii
import math
import os
import struct
import zlib

W = H = 1024
WALL = (250, 228, 196)
WALL2 = (244, 205, 164)
BROWN = (146, 96, 58)
DARKB = (96, 58, 34)
CREAM = (255, 244, 220)
TEAL = (38, 140, 140)
TEALD = (26, 104, 108)
ORANGE = (240, 138, 44)
PINK = (246, 170, 150)
COFFEE = (94, 52, 28)
STEEL = (176, 188, 198)
STEELD = (120, 134, 146)
INK = (46, 30, 20)

px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            put(x, y, c)


def circle(cx, cy, r, c):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                put(x, y, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                put(x, y, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        for i in range(len(points)):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % len(points)]
            if y0 == y1:
                continue
            if min(y0, y1) <= y < max(y0, y1):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(round(xs[i]), y, round(xs[i + 1]) + 1, y + 1, c)


def line(x0, y0, x1, y1, thick, c):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = round(x0 + (x1 - x0) * s / steps)
        y = round(y0 + (y1 - y0) * s / steps)
        circle(x, y, thick // 2, c)


def arc(cx, cy, r, a0, a1, thick, c):
    steps = 90
    for s in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * s / steps)
        circle(round(cx + r * math.cos(a)), round(cy + r * math.sin(a)),
               thick // 2, c)


def draw():
    # cafe wall, soft two-tone
    for y in range(H):
        rect(0, y, W, y + 1, WALL if y < 640 else WALL2)
    # arched morning window, top right
    rect(716, 150, 952, 470, (255, 214, 140))
    ellipse(834, 150, 118, 90, (255, 214, 140))
    circle(884, 216, 44, (255, 176, 66))
    rect(826, 96, 842, 470, DARKB)
    rect(716, 300, 952, 314, DARKB)
    for (x0, y0, x1, y1) in [(716, 150, 730, 470), (938, 150, 952, 470),
                             (716, 456, 952, 470)]:
        rect(x0, y0, x1, y1, DARKB)
    arc(834, 150, 118, 180, 360, 14, DARKB)
    # hanging lamp, top left
    line(150, 0, 150, 120, 8, DARKB)
    poly([(84, 196), (216, 196), (178, 118), (122, 118)], TEALD)
    circle(150, 210, 26, (255, 206, 110))
    # shelf with cups, left
    rect(56, 392, 300, 408, DARKB)
    for i, c in enumerate((TEAL, ORANGE, (196, 84, 84))):
        x = 84 + i * 76
        rect(x, 348, x + 46, 392, c)
        arc(x + 52, 370, 13, -80, 80, 7, c)
    # counter
    rect(0, 812, W, 848, DARKB)
    rect(0, 848, W, H, (120, 76, 44))
    for x in range(60, W, 170):
        rect(x, 876, x + 110, 986, (104, 64, 36))

    # ---- owl body ----
    ellipse(392, 586, 196, 238, BROWN)
    # ruffled ear tufts (zigzag)
    poly([(238, 392), (206, 288), (262, 340), (252, 272), (316, 352),
          (330, 392)], BROWN)
    poly([(546, 392), (578, 288), (522, 340), (532, 272), (468, 352),
          (454, 392)], BROWN)
    ellipse(392, 452, 178, 168, BROWN)
    # face discs
    ellipse(322, 452, 84, 92, CREAM)
    ellipse(462, 452, 84, 92, CREAM)
    # open eye (left), big and earnest
    circle(322, 458, 34, INK)
    circle(334, 444, 11, (255, 255, 255))
    # half-shut eye (right): lid covers the top, lash line sags
    circle(462, 462, 32, INK)
    ellipse(462, 436, 46, 34, BROWN)
    arc(462, 452, 40, 15, 165, 9, DARKB)
    circle(472, 470, 8, (255, 255, 255))
    # sleepy brow over the open eye too
    arc(322, 430, 48, 200, 320, 9, DARKB)
    # beak + cheeks
    poly([(368, 512), (416, 512), (392, 548)], ORANGE)
    ellipse(262, 530, 34, 20, PINK)
    ellipse(522, 530, 34, 20, PINK)
    # chest scallops (ruffled feathers)
    for row, yy in enumerate((588, 626, 664)):
        for i in range(4):
            arc(300 + i * 62 + (row % 2) * 28, yy, 26, 15, 165, 7, DARKB)
    # apron: straps, bib, skirt, pocket
    poly([(300, 612), (484, 612), (528, 824), (256, 824)], TEAL)
    rect(318, 540, 344, 626, TEALD)
    rect(440, 540, 466, 626, TEALD)
    rect(348, 706, 436, 782, TEALD)
    rect(348, 706, 436, 724, CREAM)
    circle(392, 662, 15, CREAM)          # apron badge
    circle(392, 662, 7, ORANGE)
    # left wing resting on the counter, feather arcs showing
    ellipse(216, 680, 52, 118, DARKB)
    ellipse(216, 680, 36, 100, BROWN)
    for yy in (640, 692, 744):
        arc(216, yy - 30, 30, 25, 155, 7, DARKB)

    # ---- pouring wing + steel pitcher ----
    poly([(520, 620), (648, 520), (688, 566), (566, 690)], BROWN)
    poly([(520, 620), (648, 520), (664, 544), (548, 660)], DARKB)
    # pitcher body, tilted toward the mug
    poly([(622, 452), (742, 492), (706, 616), (600, 576)], STEEL)
    poly([(622, 452), (742, 492), (730, 528), (612, 488)], STEELD)
    ellipse(682, 472, 64, 20, CREAM)     # milk surface in pitcher
    arc(606, 512, 34, 90, 270, 12, STEELD)   # handle
    poly([(736, 486), (796, 514), (740, 544)], STEELD)  # spout
    # milk stream arcing into the mug, thick and unmistakable
    for s in range(101):
        t = s / 100
        x = 792 + 26 * t - 52 * t * t
        y = 520 + 148 * t
        circle(round(x), round(y), 9, (255, 252, 244))

    # ---- big ceramic mug, foreground right ----
    # handle first so the body overlaps its roots
    arc(930, 756, 62, -75, 75, 30, TEALD)
    # body with a slight taper
    for y in range(664, 872):
        half = 148 - (y - 664) // 9
        rect(776 - half, y, 776 + half, y + 1, TEAL)
    ellipse(776, 872, 126, 26, TEALD)
    # coffee surface
    ellipse(776, 664, 150, 48, CREAM)
    ellipse(776, 664, 138, 41, COFFEE)
    # hilariously crooked heart: big, rotated, one lobe far bigger
    tilt = math.radians(-24)
    for y in range(606, 724):
        for x in range(620, 934):
            if ((x - 776) / 138) ** 2 + ((y - 664) / 41) ** 2 > 1:
                continue
            dx, dy = x - 766, (y - 662) * 2.6
            rx = dx * math.cos(tilt) - dy * math.sin(tilt)
            ry = dx * math.sin(tilt) + dy * math.cos(tilt)
            hx = rx / (72 if rx < 0 else 46)   # left lobe swollen
            hy = -ry / 64 + 0.32
            if (hx * hx + hy * hy - 1) ** 3 - hx * hx * hy ** 3 <= 0:
                put(x, y, CREAM)
    # saucer + one steam curl, clear of the milk stream
    ellipse(776, 892, 196, 30, CREAM)
    ellipse(776, 888, 196, 28, (238, 220, 196))
    for s in range(81):
        t = s / 80
        x = 884 + 18 * math.sin(2.1 + t * 5.2)
        y = 606 - 104 * t
        circle(round(x), round(y), 6, (255, 255, 255))


def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", binascii.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    assert len(png) <= 1024 * 1024, len(png)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    print(f"wrote {path} {len(png)} bytes {W}x{H}")


def main():
    draw()
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    write_png(out)


if __name__ == "__main__":
    main()
