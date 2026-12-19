#!/usr/bin/env python3
"""A tiny sleepy owl barista pours her first latte; the foam heart lands crooked.

Pure-stdlib deterministic renderer: shapes are rasterised at 2x and box-
downsampled to a 1024x1024 PNG written to /output/entry.png.
"""
import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024 * S
px = bytearray(W * H * 3)


def C(hexs):
    return tuple(int(hexs[i:i + 2], 16) for i in (0, 2, 4))


# palette: warm morning cafe, teal accents against caramel browns
WALL   = C("f6e3c2")
WALL_D = C("eed3a8")
WOOD   = C("9a5b33")
WOOD_D = C("7c4525")
CREAM  = C("fff6e6")
TEAL   = C("1f7a72")
TEAL_D = C("155e58")
TEAL_L = C("3a9a90")
BROWN  = C("8a5a3b")
BROWN_D = C("6e452b")
BELLY  = C("f3ddba")
COFFEE = C("6b3a22")
COFFEE_L = C("8a5230")
FOAM   = C("fff3da")
STEEL  = C("c9d2d6")
STEEL_D = C("93a3ab")
PINK   = C("f2a18e")
INK    = C("3a2a20")
SUN    = C("ffcf6e")
SKY    = C("bfe3e0")


def put(x, y, col):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(col)


def rect(x0, y0, x1, y1, col):
    x0, y0, x1, y1 = [int(v * S) for v in (x0, y0, x1, y1)]
    row = bytes(col) * max(0, x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + max(0, x0)) * 3
        px[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, col, clip=None):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        for x in range(int(cx - dx), int(cx + dx) + 1):
            if clip and not clip(x / S, y / S):
                continue
            put(x, y, col)


def ring(cx, cy, rx, ry, thick, col, a0=0.0, a1=360.0):
    steps = 720
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        ellipse(cx + rx * math.cos(a), cy + ry * math.sin(a),
                thick, thick, col)


def poly(points, col, clip=None):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) / (y2 - y1) * (x2 - x1))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            for x in range(int(a), int(b) + 1):
                if clip and not clip(x / S, y / S):
                    continue
                put(x, y, col)


def line(x1, y1, x2, y2, thick, col):
    n = max(2, int(math.hypot(x2 - x1, y2 - y1) * 2))
    for i in range(n + 1):
        t = i / n
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, thick, thick, col)


def curve(points, thick, col):
    """Quadratic-bezier chain through control points (p0, c, p1, c, p2...)."""
    for i in range(0, len(points) - 2, 2):
        (x0, y0), (cx, cy), (x1, y1) = points[i:i + 3]
        for j in range(121):
            t = j / 120
            x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1
            y = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1
            ellipse(x, y, thick, thick, col)


def heart(cx, cy, size, rot_deg, col, clip=None, squash=0.62):
    """Lopsided foam heart: left lobe swollen, right lobe shy, tip bent."""
    rot = math.radians(rot_deg)
    pts = []
    for i in range(160):
        t = 2 * math.pi * i / 160
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        if x < 0:
            x *= 1.30            # the over-achieving lobe
            y *= 1.10
        else:
            x *= 0.78            # the lobe that gave up
        if y < -6:
            x += (-y - 6) * 0.42  # tip bends sideways, defeated
        x, y = x * size / 16, -y * size / 16 * squash
        pts.append((cx + x * math.cos(rot) - y * math.sin(rot),
                    cy + x * math.sin(rot) + y * math.cos(rot)))
    poly(pts, col, clip=clip)
    return pts


def scene():
    # ---- room -------------------------------------------------------------
    rect(0, 0, 1024, 1024, WALL)
    for x in range(0, 1024, 128):                     # soft wall panels
        rect(x, 0, x + 3, 800, WALL_D)
    # arched morning window, upper left
    ellipse(185, 215, 128, 150, WOOD_D)
    ellipse(185, 215, 112, 134, SKY)
    rect(73, 215, 297, 360, SKY)
    ellipse(185, 215, 112, 134, SKY)
    ellipse(140, 165, 44, 44, SUN)
    ellipse(225, 250, 62, 24, CREAM)
    ellipse(150, 292, 74, 26, CREAM)
    rect(180, 84, 190, 352, WOOD_D)
    rect(76, 208, 294, 218, WOOD_D)
    rect(60, 350, 310, 368, WOOD)
    # shelf with cups, upper right (kept quiet)
    rect(700, 150, 980, 164, WOOD)
    for cx, col in ((745, TEAL_L), (825, C("e08a5a")), (905, TEAL)):
        rect(cx - 26, 104, cx + 26, 150, col)
        ring(cx + 32, 127, 13, 15, 5, col, -80, 80)
    # hanging lamp
    line(560, 0, 560, 92, 4, INK)
    poly([(505, 150), (615, 150), (578, 92), (542, 92)], C("e08a5a"))
    ellipse(560, 156, 30, 12, SUN)

    # ---- counter ----------------------------------------------------------
    rect(0, 796, 1024, 1024, WOOD)
    rect(0, 796, 1024, 824, WOOD_D)
    for y in (880, 950):
        rect(0, y, 1024, y + 4, WOOD_D)
    ellipse(720, 952, 250, 30, C("864e2b"))           # mug shadow
    ellipse(300, 952, 190, 26, C("864e2b"))           # book-stack shadow

    # ---- the giant mug (foreground punchline) -----------------------------
    # handle first, behind body
    ring(936, 720, 74, 108, 26, TEAL_D, -95, 95)
    ring(936, 720, 74, 108, 17, TEAL, -95, 95)
    # body: tapered ceramic
    poly([(512, 560), (928, 560), (884, 940), (556, 940)], TEAL)
    poly([(512, 560), (600, 560), (596, 940), (556, 940)], TEAL_L)
    poly([(830, 560), (928, 560), (884, 940), (820, 940)], TEAL_D)
    ellipse(720, 940, 164, 26, TEAL_D)
    # rim + coffee surface, tall enough for the heart to show its lobes
    ellipse(720, 558, 212, 84, TEAL_D)
    ellipse(720, 554, 196, 74, COFFEE)
    ellipse(720, 554, 180, 66, COFFEE_L)

    def in_coffee(x, y):
        return ((x - 720) / 190) ** 2 + ((y - 554) / 70) ** 2 <= 1.0

    # THE crooked heart: tilted toward the viewer, ringed by coffee so
    # its lopsided silhouette (swollen lobe, shy lobe, bent tip) reads
    heart(716, 548, 98, -20, FOAM, clip=in_coffee, squash=0.80)
    # carve the notch between the lobes so the heart reads instantly
    ellipse(694, 496, 17, 11, COFFEE_L, clip=in_coffee)
    # stray foam blob that escaped toward the rim
    ellipse(562, 588, 24, 9, FOAM, clip=in_coffee)
    ellipse(874, 528, 16, 7, FOAM, clip=in_coffee)
    # one steam curl, clear of the pour
    curve([(812, 458), (848, 410), (814, 362), (780, 318), (806, 278)],
          6, C("ffffff"))

    # ---- book stack the tiny owl stands on --------------------------------
    rect(168, 884, 438, 940, C("b5523c"))
    rect(182, 896, 424, 928, CREAM)
    rect(196, 828, 420, 884, TEAL_D)
    rect(210, 840, 406, 872, CREAM)
    line(300, 828, 300, 884, 4, TEAL)

    # ---- tiny owl ----------------------------------------------------------
    # feet gripping the top book
    for fx in (262, 344):
        ellipse(fx, 826, 30, 13, C("e8a33d"))
        for toe in (-16, 0, 16):
            line(fx + toe, 820, fx + toe * 1.5, 838, 5, C("e8a33d"))
    # ruffled body: zigzag-feathered silhouette
    body = []
    for i in range(64):
        a = 2 * math.pi * i / 64
        ruffle = 8 if i % 2 else -3
        body.append((303 + (138 + ruffle) * math.cos(a),
                     612 + (196 + ruffle) * math.sin(a)))
    poly(body, BROWN)
    ellipse(303, 640, 104, 158, BELLY)
    # ear tufts, one flopped over with sleep
    poly([(210, 448), (186, 372), (262, 418)], BROWN_D)
    poly([(396, 442), (452, 402), (432, 472), (388, 484)], BROWN_D)
    # face disc, ringed by brown head feathers
    ellipse(303, 512, 112, 100, BELLY)
    # blush
    ellipse(216, 566, 30, 17, PINK)
    ellipse(392, 566, 30, 17, PINK)
    # wide eye (watching the pour, alarmed) + half-shut eye (asleep)
    ellipse(362, 512, 40, 46, CREAM)
    ellipse(374, 520, 19, 23, INK)
    ellipse(380, 510, 7, 8, CREAM)
    ellipse(244, 512, 40, 46, CREAM)
    ellipse(252, 524, 17, 20, INK)
    ellipse(257, 516, 6, 7, CREAM)
    # drooping eyelid over the left eye: a soft rounded lid sagging
    # past halfway, lash line curving under the half-shut eye
    lid = [(244 + 43 * math.cos(math.radians(a)),
            512 + 47 * math.sin(math.radians(a)))
           for a in range(180, 361, 10)]
    lid += [(287, 512), (244, 530), (201, 512)]
    poly(lid, C("ecc9a0"))
    curve([(203, 512), (244, 532), (287, 510)], 4, BROWN_D)
    curve([(322, 462), (364, 448), (404, 466)], 6, BROWN_D)
    # small beak, open in concentration
    poly([(288, 548), (322, 548), (305, 578)], C("e8a33d"))
    poly([(296, 560), (314, 560), (305, 578)], C("c47b24"))
    # sleepy Zs drifting up from the flopped tuft, each its own glyph
    for (zx, zy, zs) in ((448, 352, 13), (492, 296, 17), (544, 230, 22)):
        line(zx - zs, zy - zs, zx + zs, zy - zs, 5, TEAL_D)
        line(zx + zs, zy - zs, zx - zs, zy + zs, 5, TEAL_D)
        line(zx - zs, zy + zs, zx + zs, zy + zs, 5, TEAL_D)

    # ---- apron -------------------------------------------------------------
    poly([(222, 626), (384, 626), (404, 800), (202, 800)], TEAL)
    poly([(222, 626), (384, 626), (390, 676), (216, 676)], TEAL_L)
    rect(258, 716, 348, 786, TEAL_D)                  # pocket
    rect(258, 716, 348, 730, TEAL_L)
    heart(303, 752, 26, 0, FOAM, squash=0.95)         # neat pocket heart
    line(240, 630, 262, 592, 6, TEAL_D)               # neck straps
    line(366, 630, 344, 592, 6, TEAL_D)
    # bow at the back side
    poly([(206, 700), (150, 668), (156, 726)], TEAL_D)
    poly([(206, 700), (158, 742), (196, 752)], TEAL_D)
    ellipse(206, 706, 14, 14, TEAL_L)

    # ---- pouring wing + steel pitcher --------------------------------------
    # left wing pressed to her side, trembling with effort
    poly([(208, 632), (152, 720), (176, 798), (234, 706)], BROWN_D)
    for i in range(3):
        curve([(150 + i * 6, 742 + i * 14), (186, 762 + i * 12),
               (214, 748 + i * 10)], 4, BROWN)
    # right wing stretched out, holding the pitcher high
    poly([(392, 620), (520, 520), (556, 566), (428, 688)], BROWN_D)
    for i in range(3):
        curve([(440 + i * 26, 640 - i * 26), (492 + i * 22, 596 - i * 24),
               (532 + i * 8, 574 - i * 18)], 4, BROWN)
    # pitcher, tilted hard toward the mug
    poly([(512, 452), (640, 408), (668, 512), (548, 566)], STEEL)
    poly([(512, 452), (560, 438), (584, 548), (548, 566)], C("e2eaed"))
    poly([(512, 452), (640, 408), (648, 440), (524, 484)], STEEL_D)
    ellipse(576, 430, 66, 20, STEEL_D)                # open top
    ellipse(576, 428, 54, 15, FOAM)                   # milk inside
    poly([(640, 408), (704, 440), (646, 472)], STEEL_D)  # spout
    poly([(640, 414), (692, 440), (646, 464)], STEEL)
    ring(516, 500, 34, 44, 10, STEEL_D, 60, 300)      # handle
    # wing-tip feathers gripping the handle
    ellipse(528, 548, 26, 20, BROWN_D)
    # the milk stream: thick, earnest, landing on the heart's swollen lobe
    curve([(694, 442), (678, 492), (664, 528)], 9, FOAM)
    curve([(694, 442), (678, 492), (664, 528)], 4, C("ffffff"))
    ellipse(662, 534, 20, 8, FOAM)
    # coffee beans scattered on the counter by the mug
    for (bx, by) in ((470, 916), (508, 944), (936, 928)):
        ellipse(bx, by, 17, 11, COFFEE)
        curve([(bx - 12, by - 6), (bx, by + 2), (bx + 12, by - 6)],
              3, COFFEE_L)
    # effort marks by the wing
    for (mx, my) in ((470, 470), (438, 512), (492, 428)):
        line(mx - 14, my, mx + 14, my - 10, 5, C("e08a5a"))


def write_png(path):
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        for x in range(1024):
            acc = [0, 0, 0]
            for dy in range(S):
                base = ((y * S + dy) * W + x * S) * 3
                for dx in range(S):
                    i = base + dx * 3
                    acc[0] += px[i]
                    acc[1] += px[i + 1]
                    acc[2] += px[i + 2]
            raw += bytes(v // (S * S) for v in acc)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    scene()
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError:
        out = os.path.join(os.getcwd(), "entry.png")
    size = write_png(out)
    print(out, size)


if __name__ == "__main__":
    main()
