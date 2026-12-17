#!/usr/bin/env python3
"""A hopeless alarm clock versus an impossibly sleepy orange cat.

Pure-stdlib deterministic raster drawing; writes entry.png (1024x1024,
no text anywhere in the picture) to MAKEFUN_OUTPUT_DIR or /output.
"""
import math
import os
import struct
import zlib

S = 2                      # supersampling factor for smooth edges
W = H = 1024
CW, CH = W * S, H * S
px = bytearray(CW * CH * 3)

INK = (74, 44, 36)         # warm dark-brown outline
CREAM = (255, 243, 214)
RED = (216, 54, 48)
DARKRED = (154, 32, 34)
GOLD = (250, 183, 49)
ORANGE = (245, 150, 52)
DARKORANGE = (205, 105, 28)
LIGHTORANGE = (255, 190, 105)
PINK = (248, 150, 160)
TEAL = (38, 138, 140)
BLUE = (70, 110, 180)
SKY = (150, 205, 235)
WHITE = (255, 255, 255)


def span(y, x0, x1, c):
    y = int(y)
    if y < 0 or y >= CH:
        return
    x0 = max(0, int(x0))
    x1 = min(CW - 1, int(x1))
    if x1 < x0:
        return
    i = (y * CW + x0) * 3
    px[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def dot(x, y, c):
    x, y = int(x), int(y)
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        px[i:i + 3] = bytes(c)


def ellipse(cx, cy, rx, ry, c, rot=0.0):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    if rot == 0.0:
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) <= 1.0:
                dx = rx * math.sqrt(1.0 - t * t)
                span(y, cx - dx, cx + dx, c)
        return
    co, si = math.cos(rot), math.sin(rot)
    exty = math.sqrt((rx * si) ** 2 + (ry * co) ** 2)
    qa = (co / rx) ** 2 + (si / ry) ** 2
    for y in range(int(cy - exty), int(cy + exty) + 1):
        dy = y - cy
        qb = 2 * dy * (co * si / rx ** 2 - si * co / ry ** 2)
        qc = (dy * si / rx) ** 2 + (dy * co / ry) ** 2 - 1.0
        disc = qb * qb - 4 * qa * qc
        if disc >= 0:
            root = math.sqrt(disc)
            span(y, cx + (-qb - root) / (2 * qa), cx + (-qb + root) / (2 * qa), c)


def outlined_ellipse(cx, cy, rx, ry, c, w=7, rot=0.0):
    ellipse(cx, cy, rx + w, ry + w, INK, rot)
    ellipse(cx, cy, rx, ry, c, rot)


def poly(points, c):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(y, nodes[i], nodes[i + 1], c)


def outlined_poly(points, c, w=7):
    poly(points, c)
    for i in range(len(points)):
        line(points[i], points[(i + 1) % len(points)], w, INK)


def line(a, b, w, c):
    (x1, y1), (x2, y2) = a, b
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(1, int(dist / max(1.0, w * 0.32)))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, w / 2, c)


def arc(cx, cy, r, w, a0, a1, c, ry=None):
    ry = r if ry is None else ry
    steps = max(2, int(max(r, ry) * abs(a1 - a0) / max(1.0, w * 0.32)))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        ellipse(cx + r * math.cos(a), cy + ry * math.sin(a), w / 2, w / 2, c)


def background():
    top, bottom = (255, 231, 190), (255, 205, 150)
    for y in range(CH):
        t = y / CH
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        span(y, 0, CW - 1, c)
    # floor
    for y in range(800 * S, CH):
        span(y, 0, CW - 1, (199, 124, 74))
    line((0, 800), (1024, 800), 8, (160, 92, 52))
    for x in range(-200, 1100, 190):
        line((x, 1024), (x + 90, 802), 5, (178, 105, 60))
    # rising sun, centre top: it is morning, allegedly
    for k in range(12):
        a = k * math.pi / 6
        line((470 + 92 * math.cos(a), 150 + 92 * math.sin(a)),
             (470 + 128 * math.cos(a), 150 + 128 * math.sin(a)), 13, GOLD)
    outlined_ellipse(470, 150, 78, 78, (255, 205, 66), 6)
    ellipse(442, 138, 10, 14, INK)
    ellipse(498, 138, 10, 14, INK)
    arc(470, 152, 34, 8, 0.25, math.pi - 0.25, INK)
    # two sleepy clouds
    for cx, cy in ((150, 120), (830, 105)):
        ellipse(cx, cy, 85, 34, WHITE)
        ellipse(cx - 45, cy + 8, 52, 26, WHITE)
        ellipse(cx + 48, cy + 8, 56, 28, WHITE)
    # crooked picture of a fish, knocked askew by the noise
    outlined_poly([(812, 205), (962, 232), (942, 345), (792, 318)], (255, 250, 235), 9)
    ellipse(868, 276, 42, 20, TEAL, rot=0.16)
    poly([(902, 282), (936, 258), (934, 304)], TEAL)
    ellipse(845, 270, 5, 5, WHITE)
    # rug
    ellipse(610, 892, 450, 112, TEAL)
    ellipse(610, 892, 390, 88, (64, 165, 164))
    ellipse(610, 892, 300, 62, (92, 186, 180))


def cat():
    # cushion the cat has melted into
    outlined_ellipse(680, 782, 365, 128, BLUE, 8)
    ellipse(680, 768, 330, 104, (92, 134, 205))
    for cx, cy in ((420, 800), (540, 838), (820, 838), (940, 796)):
        ellipse(cx, cy, 17, 12, (120, 158, 222))
    # tail curled round the front, tip twitching in a dream
    tail = [(948, 730), (978, 786), (962, 844), (902, 886), (812, 904),
            (724, 900)]
    for i in range(len(tail) - 1):
        line(tail[i], tail[i + 1], 62, INK)
    for i in range(len(tail) - 1):
        line(tail[i], tail[i + 1], 48, ORANGE)
    for a, b in (((966, 800), (938, 812)), ((916, 874), (898, 844)),
                 ((806, 900), (800, 868))):
        line(a, b, 16, DARKORANGE)
    ellipse(716, 900, 32, 24, CREAM)
    # body
    outlined_ellipse(742, 648, 292, 218, ORANGE, 8)
    ellipse(772, 724, 196, 126, (255, 224, 178))
    for a, b in (((892, 500), (918, 544)), ((956, 574), (974, 622)),
                 ((812, 466), (830, 508))):
        line(a, b, 17, DARKORANGE)
    # hind paw flopped over the cushion edge, toe beans out
    outlined_ellipse(706, 806, 112, 56, LIGHTORANGE, 7, rot=-0.12)
    for dx in (-58, -20, 20, 58):
        ellipse(706 + dx, 788, 15, 19, PINK)
    ellipse(706, 824, 30, 20, PINK)
    # foreleg reaching up behind the head to clamp the near ear shut;
    # drawn now so the head covers most of it and the face stays clear
    line((716, 664), (468, 404), 76, INK)
    line((716, 664), (468, 404), 60, ORANGE)
    # ears (before the head, so their bases tuck behind it)
    outlined_poly([(428, 398), (452, 248), (566, 344)], ORANGE, 8)
    outlined_poly([(648, 344), (756, 240), (772, 398)], ORANGE, 8)
    poly([(462, 372), (476, 292), (532, 348)], PINK)
    poly([(680, 348), (736, 288), (744, 374)], PINK)
    # a pink earplug in the far ear: the cat came prepared
    ellipse(724, 330, 20, 26, (240, 90, 130), rot=0.4)
    ellipse(724, 330, 9, 13, (255, 170, 195), rot=0.4)
    # head
    outlined_ellipse(592, 508, 196, 182, ORANGE, 8)
    for a, b in (((540, 348), (546, 398)), ((606, 340), (604, 392)),
                 ((668, 356), (656, 402))):
        line(a, b, 18, DARKORANGE)
    ellipse(592, 588, 128, 92, (255, 230, 190))
    ellipse(462, 566, 34, 20, (255, 176, 150))
    ellipse(722, 566, 34, 20, (255, 176, 150))
    # blissfully shut eyes
    arc(512, 512, 40, 11, math.pi + 0.25, 2 * math.pi - 0.25, INK, ry=30)
    arc(672, 512, 40, 11, math.pi + 0.25, 2 * math.pi - 0.25, INK, ry=30)
    # nose and a tiny contented mouth, one fang escaping
    outlined_poly([(570, 556), (614, 556), (592, 580)], (238, 110, 130), 5)
    arc(566, 578, 27, 8, 0.15, math.pi - 0.4, INK, ry=20)
    arc(618, 578, 27, 8, 0.4, math.pi - 0.15, INK, ry=20)
    poly([(612, 592), (628, 592), (619, 618)], WHITE)
    # whiskers, utterly unbothered
    for a, b in (((486, 566), (392, 544)), ((486, 592), (398, 596)),
                 ((698, 566), (792, 544)), ((698, 592), (786, 596))):
        line(a, b, 6, (150, 96, 60))
    # the near paw is clamped firmly over the near ear
    outlined_ellipse(458, 396, 86, 58, LIGHTORANGE, 8, rot=-0.55)
    for a, b in (((410, 364), (432, 400)), ((452, 344), (466, 386)),
                 ((494, 350), (500, 392))):
        line(a, b, 8, DARKORANGE)
    # sleep bubbles drifting up from the nose
    for cx, cy, r in ((652, 528, 14), (692, 474, 19), (728, 412, 25),
                      (768, 342, 31)):
        arc(cx, cy, r, 6, -math.pi, math.pi, SKY)
        ellipse(cx - r * 0.35, cy - r * 0.35, r * 0.18, r * 0.18, WHITE)


def clock():
    # legs mid-jump, splayed with effort
    line((168, 646), (112, 742), 34, INK)
    line((168, 646), (112, 742), 22, DARKRED)
    line((292, 646), (356, 736), 34, INK)
    line((292, 646), (356, 736), 22, DARKRED)
    outlined_ellipse(100, 758, 58, 26, DARKRED, 7, rot=-0.15)
    outlined_ellipse(374, 752, 58, 26, DARKRED, 7, rot=0.15)
    # left arm raised, fist shaking at the ceiling
    line((96, 540), (54, 438), 36, INK)
    line((96, 540), (54, 438), 24, RED)
    outlined_ellipse(50, 418, 31, 34, CREAM, 6, rot=-0.3)
    for a, b in (((32, 396), (44, 420)), ((56, 390), (62, 416)),
                 ((78, 398), (78, 424))):
        line(a, b, 7, INK)
    # right arm shoving the cat's cheek, to no effect whatsoever
    line((356, 566), (430, 548), 38, INK)
    line((356, 566), (430, 548), 26, RED)
    outlined_ellipse(442, 546, 33, 31, CREAM, 6, rot=0.4)
    for a, b in (((424, 524), (438, 546)), ((448, 518), (456, 544)),
                 ((470, 528), (470, 554))):
        line(a, b, 7, INK)
    # bell stems and the hammer between them
    line((150, 398), (118, 340), 20, INK)
    line((316, 398), (350, 340), 20, INK)
    line((233, 386), (233, 318), 14, INK)
    outlined_ellipse(233, 304, 27, 27, GOLD, 6)
    # twin bells, ringing themselves ragged
    outlined_ellipse(112, 322, 88, 56, GOLD, 8, rot=-0.5)
    outlined_ellipse(356, 322, 88, 56, GOLD, 8, rot=0.5)
    ellipse(88, 300, 30, 14, (255, 226, 140), rot=-0.5)
    ellipse(332, 300, 30, 14, (255, 226, 140), rot=0.5)
    # vibration arcs flying off the bells
    for r in (104, 132):
        arc(112, 322, r, 10, math.pi * 0.82, math.pi * 1.38, TEAL)
        arc(356, 322, r, 10, -math.pi * 0.42, math.pi * 0.1, TEAL)
    # body and face
    outlined_ellipse(233, 522, 162, 162, RED, 9)
    outlined_ellipse(233, 522, 134, 134, CREAM, 6)
    for k in range(12):
        a = k * math.pi / 6
        r0 = 104 if k % 3 == 0 else 112
        line((233 + r0 * math.cos(a), 522 + r0 * math.sin(a)),
             (233 + 124 * math.cos(a), 522 + 124 * math.sin(a)), 8, INK)
    # hands: one pointing up, one snapped and dangling
    line((233, 522), (233, 432), 13, INK)
    line((233, 522), (302, 566), 13, INK)
    line((302, 566), (330, 632), 10, INK)
    ellipse(233, 522, 15, 15, RED)
    # bulging eyes locked on the cat, brows at full strain
    outlined_ellipse(176, 478, 33, 38, WHITE, 6)
    outlined_ellipse(282, 470, 37, 42, WHITE, 6)
    ellipse(192, 482, 11, 14, INK)
    ellipse(300, 474, 12, 15, INK)
    line((140, 428), (206, 448), 12, INK)
    line((322, 420), (252, 444), 12, INK)
    # screaming mouth
    outlined_ellipse(233, 614, 48, 58, (110, 30, 34), 7)
    poly([(196, 578), (270, 578), (262, 606), (204, 606)], WHITE)
    ellipse(233, 650, 32, 22, (240, 110, 130))
    # sweat flying off in every direction
    for cx, cy, rot in ((66, 520, 0.7), (96, 620, 0.4), (392, 430, -0.7),
                        (404, 612, -0.4), (233, 240, 0.0)):
        poly([(cx, cy - 26), (cx + 15, cy + 12), (cx - 15, cy + 12)], SKY)
        ellipse(cx, cy + 12, 15, 14, SKY)
    # (the sound waves above bounce uselessly off the paw over the ear)


def coffee():
    # the spilled coffee the clock already tried, ignored
    ellipse(508, 884, 104, 26, (122, 72, 40))
    ellipse(508, 880, 78, 18, (150, 92, 52))
    outlined_poly([(446, 812), (508, 792), (526, 852), (466, 870)], WHITE, 7)
    arc(532, 822, 22, 10, -1.2, 1.2, INK)
    ellipse(478, 810, 28, 9, (122, 72, 40), rot=-0.3)


def encode_png(rows):
    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))
    raw = b"".join(b"\x00" + row for row in rows)
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    background()
    cat()
    clock()
    coffee()
    rows = []
    for y in range(H):
        row = bytearray(W * 3)
        for x in range(W):
            acc = [0, 0, 0]
            for dy in range(S):
                base = ((y * S + dy) * CW + x * S) * 3
                for dx in range(S):
                    i = base + dx * 3
                    acc[0] += px[i]
                    acc[1] += px[i + 1]
                    acc[2] += px[i + 2]
            row[x * 3:x * 3 + 3] = bytes(v // (S * S) for v in acc)
        rows.append(bytes(row))
    data = encode_png(rows)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    with open(path, "rb") as fh:
        back = fh.read()
    assert back == data and len(back) <= 1048576
    assert back[:8] == b"\x89PNG\r\n\x1a\n"
    print("wrote", path, len(data), "bytes")


if __name__ == "__main__":
    main()
