"""Corgi astronaut slurping ramen in zero gravity. Pure-stdlib PNG art."""
import math
import os
import struct
import zlib

S = 1024
px = bytearray(S * S * 3)


def blend(x, y, color, a=1.0):
    if 0 <= x < S and 0 <= y < S:
        i = (y * S + x) * 3
        for k in range(3):
            px[i + k] = int(px[i + k] * (1 - a) + color[k] * a)


def fill(color):
    for i in range(S * S):
        px[i * 3:i * 3 + 3] = bytes(color)


def ellipse(cx, cy, rx, ry, color, rot=0.0, a=1.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = int(max(rx, ry)) + 2
    for y in range(int(cy - R), int(cy + R) + 1):
        for x in range(int(cx - R), int(cx + R) + 1):
            dx, dy = x - cx, y - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            d = u * u + v * v
            if d <= 1.0:
                blend(x, y, color, a * min(1.0, (1.0 - d) * 18 + 0.55))


def circle(cx, cy, r, color, a=1.0):
    ellipse(cx, cy, r, r, color, 0.0, a)


def ring(cx, cy, r, w, color, a=1.0):
    for y in range(int(cy - r - w), int(cy + r + w) + 1):
        for x in range(int(cx - r - w), int(cx + r + w) + 1):
            d = abs(math.hypot(x - cx, y - cy) - r)
            if d <= w / 2:
                blend(x, y, color, a * min(1.0, (w / 2 - d) + 0.6))


def line(x1, y1, x2, y2, w, color, a=1.0):
    steps = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, color, a)


def curve(points, w, color, a=1.0):
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        line(x1, y1, x2, y2, w, color, a)


def poly(points, color, a=1.0):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) / (y2 - y1) * (x2 - x1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                blend(x, y, color, a)


def save(path):
    raw = b"".join(b"\x00" + bytes(px[y * S * 3:(y + 1) * S * 3])
                   for y in range(S))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", S, S, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def draw():
    # deep space cabin wall
    fill((24, 30, 58))
    for i in range(140):
        x = (i * 173 + 41) % S
        y = (i * 271 + 97) % S
        circle(x, y, 2.2 if i % 5 else 3.6, (255, 244, 200), 0.85)
    ellipse(512, 540, 560, 500, (38, 48, 86))
    # big round window with Earth
    circle(735, 285, 232, (16, 22, 46))
    circle(735, 285, 214, (58, 140, 220))
    ellipse(660, 215, 105, 62, (74, 190, 110), -0.4)
    ellipse(800, 330, 92, 58, (74, 190, 110), 0.35)
    ellipse(760, 180, 55, 34, (96, 205, 125), 0.2)
    for cx, cy, rx in [(640, 300, 90), (820, 230, 80), (720, 400, 100),
                       (610, 160, 60), (860, 390, 55)]:
        ellipse(cx, cy, rx, 20, (255, 255, 255), -0.15, 0.8)
    ring(735, 285, 224, 26, (196, 208, 224))
    ring(735, 285, 240, 8, (120, 138, 168))
    for k in range(10):
        a = k * math.tau / 10
        circle(735 + 224 * math.cos(a), 285 + 224 * math.sin(a), 7,
               (90, 104, 132))
    # floating props: spoon, egg, spring onion rings, noodle blob
    line(120, 180, 190, 120, 10, (205, 215, 228))
    ellipse(205, 108, 30, 18, (225, 233, 244), -0.7)
    ellipse(905, 640, 34, 44, (255, 252, 240), 0.4)
    circle(905, 648, 17, (255, 176, 32))
    for cx, cy in [(150, 760), (880, 820), (120, 470)]:
        ring(cx, cy, 17, 8, (92, 200, 110))
    curve([(855, 520), (895, 495), (925, 525), (895, 555), (862, 535)],
          9, (255, 214, 110))

    # ---- corgi in a white suit, tilted as if floating ----
    # tail + stubby legs behind body
    ellipse(215, 690, 58, 40, (240, 164, 84), -0.6)
    ellipse(200, 682, 34, 24, (255, 244, 224), -0.6)
    for (x, y, r) in [(300, 800, 0.5), (470, 835, -0.2), (610, 790, 0.7)]:
        ellipse(x, y, 66, 36, (244, 246, 250), r)
        ellipse(x + 42, y + 16, 34, 24, (240, 164, 84), r)
    # suit body
    ellipse(455, 655, 235, 175, (246, 248, 252), -0.18)
    ellipse(455, 700, 205, 130, (226, 233, 244), -0.18)
    # chest pack with buttons
    poly([(400, 610), (530, 585), (545, 690), (415, 715)], (210, 222, 238))
    for i, c in enumerate([(226, 59, 59), (47, 191, 113), (59, 167, 226)]):
        circle(440 + i * 38, 635 - i * 3, 13, c)
    poly([(432, 668), (512, 655), (516, 682), (436, 695)], (70, 90, 120))
    # mission patch
    circle(330, 590, 34, (226, 59, 59))
    circle(330, 590, 25, (255, 217, 77))
    ellipse(330, 596, 15, 10, (240, 164, 84))
    # left arm waving
    curve([(285, 600), (205, 520), (165, 430)], 62, (246, 248, 252))
    circle(160, 415, 40, (240, 164, 84))
    for dx in (-24, 0, 24):
        line(160 + dx, 392, 160 + dx * 1.3, 362, 13, (240, 164, 84))
    # right arm reaching to bowl
    curve([(620, 640), (700, 665), (745, 640)], 60, (246, 248, 252))
    circle(752, 636, 38, (240, 164, 84))

    # ---- head inside helmet bubble ----
    # ears
    poly([(330, 330), (300, 165), (425, 255)], (240, 164, 84))
    poly([(345, 310), (330, 205), (405, 260)], (255, 190, 190))
    poly([(560, 300), (640, 150), (655, 330)], (240, 164, 84))
    poly([(575, 295), (625, 195), (630, 315)], (255, 190, 190))
    # face
    ellipse(478, 405, 185, 160, (244, 172, 92))
    ellipse(478, 470, 118, 92, (255, 244, 224))
    ellipse(478, 330, 60, 78, (255, 244, 224))
    # happy closed eyes (arcs)
    curve([(372, 400), (398, 378), (428, 400)], 11, (52, 36, 28))
    curve([(528, 400), (554, 378), (584, 400)], 11, (52, 36, 28))
    # brows, blush, nose, slurping mouth
    curve([(375, 355), (405, 345), (430, 355)], 8, (190, 120, 60))
    curve([(528, 355), (555, 345), (582, 355)], 8, (190, 120, 60))
    ellipse(365, 465, 34, 18, (255, 150, 150), 0, 0.75)
    ellipse(592, 465, 34, 18, (255, 150, 150), 0, 0.75)
    ellipse(478, 472, 30, 21, (52, 36, 28))
    ellipse(468, 464, 10, 6, (255, 255, 255), -0.4, 0.8)
    ellipse(492, 528, 26, 30, (120, 52, 48))          # open slurp mouth
    ellipse(492, 542, 16, 13, (255, 130, 150))        # tongue
    # helmet glass over head
    circle(478, 390, 238, (190, 225, 255), 0.13)
    ring(478, 390, 238, 17, (210, 222, 238))
    curve([(300, 250), (360, 185), (455, 160)], 20, (255, 255, 255), 0.55)
    circle(645, 520, 16, (255, 255, 255), 0.5)

    # ---- ramen bowl floating at lower right ----
    # noodles lifted by chopsticks, strands to the mouth
    for off in (-30, -18, -6, 6, 18, 30):
        wob = 14 if off % 12 == 0 else -12
        curve([(492 + off // 4, 545), (575 + off, 575 + wob),
               (650 + off, 545 - wob), (725 + off, 580 + wob),
               (782 + off // 2, 525)], 6, (255, 214, 110))
    # chopsticks
    line(752, 636, 905, 430, 11, (150, 92, 46))
    line(778, 650, 945, 470, 11, (170, 108, 54))
    # bowl
    poly([(640, 640), (930, 640), (880, 790), (700, 790)], (226, 59, 59))
    ellipse(785, 640, 148, 42, (255, 240, 210))
    ellipse(785, 638, 128, 34, (255, 196, 96))
    for cx, cy in [(720, 632), (785, 648), (850, 630), (755, 620)]:
        ring(cx, cy, 20, 8, (255, 224, 140))
    ellipse(855, 642, 30, 20, (255, 252, 240))
    circle(855, 644, 12, (255, 176, 32))
    ring(700, 645, 14, 7, (92, 200, 110))
    ring(820, 618, 12, 6, (92, 200, 110))
    ellipse(785, 792, 92, 16, (170, 36, 36))
    # steam curls escaping sideways (zero-G joke)
    curve([(700, 590), (660, 545), (695, 505), (655, 465)], 9,
          (220, 235, 250), 0.75)
    curve([(875, 585), (915, 540), (880, 500)], 9, (220, 235, 250), 0.75)
    # motion sparkles
    for cx, cy in [(250, 300), (820, 120), (150, 620), (930, 300)]:
        line(cx - 20, cy, cx + 20, cy, 7, (255, 217, 77))
        line(cx, cy - 20, cx, cy + 20, 7, (255, 217, 77))


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    size = save(os.path.join(out_dir, "entry.png"))
    print("entry.png", S, "x", S, size, "bytes")


if __name__ == "__main__":
    main()
