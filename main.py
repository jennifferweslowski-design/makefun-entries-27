"""The cat clearly did not knock over that mug. Pure-stdlib PNG art."""
import math
import os
import struct
import zlib

S = 1024
buf = bytearray(S * S * 3)


def put(x, y, color, a=1.0):
    if 0 <= x < S and 0 <= y < S:
        i = (y * S + x) * 3
        for k in range(3):
            buf[i + k] = int(buf[i + k] * (1 - a) + color[k] * a)


def oval(cx, cy, rx, ry, color, rot=0.0, a=1.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = int(max(rx, ry)) + 2
    for y in range(int(cy - R), int(cy + R) + 1):
        for x in range(int(cx - R), int(cx + R) + 1):
            dx, dy = x - cx, y - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            d = u * u + v * v
            if d <= 1.0:
                put(x, y, color, a * min(1.0, (1.0 - d) * 16 + 0.6))


def disc(cx, cy, r, color, a=1.0):
    oval(cx, cy, r, r, color, 0.0, a)


def stroke(x1, y1, x2, y2, w, color, a=1.0):
    steps = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
    for i in range(steps + 1):
        t = i / steps
        disc(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, color, a)


def path(points, w, color, a=1.0):
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        stroke(x1, y1, x2, y2, w, color, a)


def polygon(points, color, a=1.0):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) / (y2 - y1) * (x2 - x1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                put(x, y, color, a)


def rect(x1, y1, x2, y2, color, a=1.0):
    polygon([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], color, a)


def save(path):
    raw = b"".join(b"\x00" + bytes(buf[y * S * 3:(y + 1) * S * 3])
                   for y in range(S))

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    data = (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", S, S, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(data)
    return len(data)


def paw_print(cx, cy, rot, color):
    oval(cx, cy, 20, 15, color, rot, 0.85)
    for dx, dy in [(-24, -16), (-8, -24), (9, -24), (25, -15)]:
        cr, sr = math.cos(rot), math.sin(rot)
        oval(cx + dx * cr - dy * sr, cy + dx * sr + dy * cr, 8, 11,
             color, rot, 0.85)


def draw():
    # kitchen wall + window with morning light
    rect(0, 0, S, S, (250, 238, 214))
    rect(70, 60, 430, 470, (255, 252, 244))
    rect(92, 82, 408, 448, (168, 216, 240))
    disc(330, 160, 46, (255, 214, 90))
    oval(180, 180, 78, 30, (255, 255, 255), 0, 0.9)
    oval(300, 300, 95, 34, (255, 255, 255), 0, 0.85)
    rect(238, 82, 262, 448, (255, 252, 244))
    rect(92, 252, 408, 274, (255, 252, 244))
    # hanging plant
    stroke(880, 0, 880, 90, 6, (120, 90, 60))
    polygon([(815, 90), (945, 90), (920, 175), (840, 175)], (214, 110, 70))
    for dx, dy, r in [(-45, 60, 42), (0, 35, 50), (48, 62, 40), (-15, 95, 36),
                      (25, 100, 34)]:
        disc(880 + dx, 120 + dy, r, (86, 168, 92))
    # table
    rect(0, 720, S, S, (196, 138, 92))
    rect(0, 720, S, 748, (222, 168, 116))
    for y in (800, 880, 960):
        stroke(0, y, S, y, 5, (172, 114, 72), 0.7)
    # newspaper the cat is definitely reading
    polygon([(60, 790), (330, 760), (355, 905), (85, 940)], (252, 250, 242))
    for i in range(6):
        stroke(95, 810 + i * 20, 300 - (i % 3) * 35, 790 + i * 20, 7,
               (170, 175, 185))
    rect(105, 778, 215, 800, (90, 100, 120))

    # ---- coffee spill with paw prints leading away ----
    oval(430, 845, 215, 62, (110, 66, 38))
    oval(360, 820, 120, 42, (128, 80, 46))
    oval(540, 880, 110, 36, (96, 56, 32))
    oval(455, 838, 60, 18, (160, 108, 66), -0.1, 0.8)
    for cx, cy, r in [(300, 905, 0.5), (430, 945, 0.2), (565, 930, -0.3),
                      (680, 965, -0.1)]:
        paw_print(cx, cy, r, (110, 66, 38))
    # drips off the table edge
    path([(250, 900), (248, 970), (252, 1010)], 13, (110, 66, 38))

    # ---- tipped-over mug on its side ----
    polygon([(300, 640), (470, 690), (445, 800), (285, 745)],
             (59, 140, 200))
    oval(468, 745, 34, 58, (240, 248, 252), 0.25)      # open rim
    oval(468, 745, 24, 45, (110, 66, 38), 0.25)        # coffee inside rim
    oval(292, 692, 20, 52, (44, 112, 168), 0.25)       # base
    path([(345, 655), (395, 600), (450, 625), (455, 680)], 17,
         (59, 140, 200))  # handle, pointing up where it landed
    disc(385, 712, 27, (255, 217, 77))                 # sun decal
    for k in range(8):
        a = k * math.tau / 8
        stroke(385 + 32 * math.cos(a), 712 + 32 * math.sin(a),
               385 + 44 * math.cos(a), 712 + 44 * math.sin(a), 7,
               (255, 217, 77))
    # last steam curl from the spill
    path([(520, 795), (495, 740), (525, 695), (500, 645)], 8,
         (215, 220, 230), 0.75)

    # ---- the innocent cat, sitting very upright ----
    # tail curled neatly around, tip twitching
    path([(855, 850), (760, 905), (655, 895), (620, 845)], 46, (242, 150, 70))
    path([(855, 850), (790, 890)], 46, (214, 112, 44))
    disc(622, 842, 27, (255, 244, 224))
    # body
    oval(770, 690, 165, 190, (246, 160, 80))
    oval(770, 735, 108, 145, (255, 244, 224))
    # stripes on the back
    for i, y in enumerate((565, 615, 665)):
        path([(640 + i * 8, y), (685, y + 22), (640 + i * 8, y + 44)], 13,
             (214, 112, 44), 0.85)
    # front legs straight down, paws together like a statue
    oval(722, 815, 34, 85, (246, 160, 80))
    oval(818, 815, 34, 85, (246, 160, 80))
    oval(722, 892, 40, 24, (255, 244, 224))
    oval(818, 892, 40, 24, (255, 244, 224))
    for x in (708, 722, 736, 804, 818, 832):
        stroke(x, 882, x, 900, 5, (214, 160, 120))
    # one hind paw has a suspicious coffee tint
    oval(640, 885, 52, 30, (246, 160, 80), 0.3)
    oval(622, 895, 30, 18, (150, 96, 58), 0.3, 0.85)
    # ears
    polygon([(650, 420), (625, 255), (745, 345)], (246, 160, 80))
    polygon([(660, 400), (648, 300), (720, 350)], (255, 190, 190))
    polygon([(890, 420), (915, 255), (795, 345)], (246, 160, 80))
    polygon([(880, 400), (892, 300), (820, 350)], (255, 190, 190))
    # head
    oval(770, 445, 158, 138, (248, 168, 88))
    oval(770, 505, 92, 70, (255, 244, 224))
    for dx in (-42, 0, 42):  # forehead stripes
        path([(770 + dx, 322), (770 + dx, 362)], 12, (214, 112, 44), 0.9)
    # eyes looking pointedly away from the mug (to the right)
    oval(712, 445, 27, 31, (255, 255, 255))
    oval(828, 445, 27, 31, (255, 255, 255))
    disc(724, 448, 14, (52, 36, 28))
    disc(840, 448, 14, (52, 36, 28))
    disc(729, 442, 5, (255, 255, 255))
    disc(845, 442, 5, (255, 255, 255))
    path([(682, 402), (712, 392), (740, 402)], 8, (190, 120, 60))
    path([(800, 402), (828, 392), (858, 402)], 8, (190, 120, 60))
    # nose + tiny innocent mouth
    polygon([(755, 492), (785, 492), (770, 508)], (240, 120, 140))
    path([(770, 508), (770, 520), (752, 530)], 6, (150, 90, 70))
    path([(770, 520), (788, 530)], 6, (150, 90, 70))
    # whiskers
    for dy in (-14, 0, 14):
        stroke(688, 500 + dy, 590, 488 + dy * 2, 5, (255, 255, 255), 0.9)
        stroke(852, 500 + dy, 950, 488 + dy * 2, 5, (255, 255, 255), 0.9)
    # blush of pure innocence
    oval(665, 500, 30, 16, (255, 160, 160), 0, 0.65)
    oval(875, 500, 30, 16, (255, 160, 160), 0, 0.65)
    # halo, obviously
    oval(770, 238, 92, 24, (255, 217, 77), 0, 0.0)
    for k in range(60):
        a = k * math.tau / 60
        disc(770 + 92 * math.cos(a), 238 + 24 * math.sin(a), 9,
             (255, 217, 77), 0.95)
    # speech bubble: a single question mark, drawn as dots and a hook
    oval(545, 300, 88, 66, (255, 255, 255))
    polygon([(585, 350), (640, 420), (540, 365)], (255, 255, 255))
    path([(522, 272), (545, 250), (572, 268), (548, 292), (548, 312)], 15,
         (90, 100, 120))
    disc(548, 340, 10, (90, 100, 120))


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    size = save(os.path.join(out_dir, "entry.png"))
    print("entry.png", S, "x", S, size, "bytes")


if __name__ == "__main__":
    main()
