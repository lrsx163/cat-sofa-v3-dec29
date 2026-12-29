#!/usr/bin/env python3
"""The Cat Who Definitely Didn't Touch the Sofa.

One 1024x1024 PNG drawn with the standard library only: a prim orange
tabby sits beside a wrecked teal sofa, halo on, paws together, eyes
wide and looking anywhere else -- while a cat-shaped dent, claw tears
leaking stuffing, a toppled cushion, orange fur and one loose thread
from its paw to the tear tell the other story. No captions, one frame.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c, r=0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            if r:
                cx = min(max(x, x0 + r), x1 - r)
                cy = min(max(y, y0 + r), y1 - r)
                if (x - cx) ** 2 + (y - cy) ** 2 > r * r:
                    continue
            put(x, y, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        for x in range(max(0, cx - rx), min(W, cx + rx + 1)):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                put(x, y, c)


def poly(pts, c):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        for x in range(max(0, min(xs)), min(W, max(xs) + 1)):
            inside = False
            j = len(pts) - 1
            for i in range(len(pts)):
                xi, yi = pts[i]
                xj, yj = pts[j]
                if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                put(x, y, c)


def line(x0, y0, x1, y1, w, c):
    r = w / 2.0
    dx, dy = x1 - x0, y1 - y0
    length2 = dx * dx + dy * dy or 1
    for y in range(max(0, int(min(y0, y1) - r - 1)), min(H, int(max(y0, y1) + r + 2))):
        for x in range(max(0, int(min(x0, x1) - r - 1)), min(W, int(max(x0, x1) + r + 2))):
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / length2))
            if (x - (x0 + t * dx)) ** 2 + (y - (y0 + t * dy)) ** 2 <= r * r:
                put(x, y, c)


def path(pts, w, c):
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], w, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    pts = []
    steps = 40
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        pts.append((int(cx + rx * math.cos(a)), int(cy + ry * math.sin(a))))
    path(pts, w, c)


# palette
WALL = (243, 229, 207)
WALL_D = (232, 211, 182)
FLOOR = (176, 122, 79)
FLOOR_D = (150, 100, 62)
RUG = (201, 79, 66)
RUG_D = (168, 58, 48)
TEAL = (23, 97, 107)
TEAL_L = (30, 122, 133)
TEAL_D = (15, 69, 78)
TEAL_X = (10, 50, 58)
CREAM = (255, 243, 220)
STUFF = (250, 246, 235)
MUSTARD = (227, 167, 47)
ORANGE = (242, 140, 40)
ORANGE_D = (199, 102, 22)
ORANGE_L = (255, 176, 92)
PINK = (244, 143, 160)
INK = (43, 32, 28)
GOLD = (245, 197, 66)
SHADOW = (196, 168, 138)


def room():
    rect(0, 0, W, 712, WALL)
    rect(0, 712, W, H, FLOOR)
    for i, y in enumerate(range(712, H, 52)):
        rect(0, y, W, y + 5, FLOOR_D)
        for x in range((i * 173) % 340, W, 340):
            rect(x, y, x + 5, y + 52, FLOOR_D)
    rect(0, 696, W, 712, WALL_D)
    ellipse(545, 902, 480, 112, RUG)
    ellipse(545, 902, 410, 88, RUG_D)
    ellipse(545, 902, 340, 66, RUG)
    # crooked picture frame above the sofa
    poly([(612, 96), (812, 72), (830, 232), (630, 256)], (122, 82, 52))
    poly([(632, 112), (796, 92), (810, 216), (646, 236)], (168, 205, 214))
    ellipse(720, 150, 34, 34, GOLD)
    poly([(646, 236), (720, 168), (770, 214), (810, 216)], (94, 150, 105))


def sofa():
    ellipse(712, 858, 330, 42, SHADOW)
    # back and arms
    rect(448, 292, 984, 646, TEAL, 46)
    rect(500, 322, 706, 596, TEAL_L, 34)        # back cushions
    rect(718, 322, 924, 596, TEAL_L, 34)
    line(712, 330, 712, 590, 7, TEAL_D)
    rect(416, 452, 528, 796, TEAL, 42)          # left arm
    rect(896, 452, 1006, 796, TEAL, 42)         # right arm
    ellipse(472, 462, 58, 34, TEAL_L)
    ellipse(951, 462, 58, 34, TEAL_L)
    # seat cushions
    rect(516, 592, 712, 748, TEAL_L, 30)
    rect(716, 592, 902, 748, TEAL_L, 30)
    rect(448, 736, 984, 826, TEAL_D, 24)        # base
    rect(486, 820, 520, 868, (90, 60, 40))      # legs
    rect(906, 820, 940, 868, (90, 60, 40))
    # seams
    line(714, 600, 714, 740, 6, TEAL_D)
    line(524, 742, 896, 742, 6, TEAL_D)
    # cat-shaped dent pressed into the right cushion: a shallow hollow
    # in the fabric (not a second cat), ringed with wrinkles and fur
    ellipse(806, 668, 74, 58, TEAL_D)           # dent body
    ellipse(806, 592, 46, 42, TEAL_D)           # dent head
    poly([(772, 566), (782, 528), (800, 560)], TEAL_D)   # dent ears
    poly([(812, 560), (832, 528), (842, 568)], TEAL_D)
    arc(748, 700, 62, 30, 0.2, 2.6, 16, TEAL_D)          # dent tail curl
    for a in (0.4, 1.1, 1.9, 2.7, 3.6, 4.4, 5.2, 5.9):   # fabric wrinkles
        x0 = int(806 + 84 * math.cos(a))
        y0 = int(640 + 76 * math.sin(a))
        line(x0, y0, int(806 + 112 * math.cos(a)), int(640 + 100 * math.sin(a)),
             5, TEAL_D)
    # claw tears on the left arm: three short curved slashes, stuffing leaking
    for k in range(3):
        x = 448 + k * 24
        path([(x, 556), (x + 12, 600), (x + 30, 640)], 9, CREAM)
        path([(x, 556), (x + 12, 600), (x + 30, 640)], 4, TEAL_X)
    for cx, cy, r in [(474, 604, 14), (494, 634, 11), (458, 630, 9)]:
        ellipse(cx, cy, r, int(r * 0.75), STUFF)
    # claw tears across the left back cushion
    for k in range(4):
        x = 552 + k * 28
        path([(x, 368), (x + 16, 406), (x + 38, 442)], 8, CREAM)
        path([(x, 368), (x + 16, 406), (x + 38, 442)], 3, TEAL_X)
    for cx, cy, r in [(594, 408, 11), (632, 432, 9)]:
        ellipse(cx, cy, r, int(r * 0.75), STUFF)
    # shredded corner of the left seat cushion
    for k in range(3):
        path([(544 + k * 20, 648), (558 + k * 20, 684), (574 + k * 20, 716)], 8, CREAM)
    ellipse(574, 688, 13, 9, STUFF)
    ellipse(552, 710, 9, 7, STUFF)


def toppled_cushion():
    # mustard cushion knocked onto the floor, leaning, clawed open
    poly([(700, 806), (884, 762), (922, 884), (738, 932)], (196, 138, 34))
    poly([(714, 812), (876, 772), (908, 878), (746, 920)], MUSTARD)
    poly([(738, 826), (860, 794), (884, 866), (762, 900)], (238, 183, 74))
    ellipse(812, 848, 13, 10, (196, 138, 34))   # button dimple
    for k in range(3):
        path([(764 + k * 34, 812), (780 + k * 34, 850), (796 + k * 34, 888)], 7, CREAM)
        path([(764 + k * 34, 812), (780 + k * 34, 850), (796 + k * 34, 888)], 3, (150, 104, 26))
    ellipse(814, 856, 15, 11, STUFF)
    ellipse(850, 880, 11, 8, STUFF)
    ellipse(790, 884, 9, 7, STUFF)


def fur_tuft(x, y, s=1.0):
    # three separate curved hairs lying side by side, like shed fur
    for k in range(3):
        ox = int((k - 1) * 9 * s)
        path([(x + ox, y), (int(x + ox + 6 * s), int(y - 11 * s)),
              (int(x + ox + 16 * s), int(y - 15 * s))],
             max(2, int(3 * s)), ORANGE)


def scattered_fur():
    spots = [(560, 560), (660, 520), (880, 560), (760, 640), (852, 700),
             (620, 700), (950, 640), (470, 760), (700, 780), (420, 880),
             (560, 880), (660, 940), (940, 920), (380, 820), (520, 960),
             (806, 560), (730, 596), (884, 620)]
    for x, y in spots:
        fur_tuft(x, y, 1.1)
    # a few tufts still drifting in the air
    for x, y in [(520, 430), (610, 300), (430, 350), (700, 250)]:
        fur_tuft(x, y, 0.9)


def cat():
    ellipse(262, 928, 190, 36, SHADOW)
    # tail curled round the side, tip toward the sofa, stuffing stuck to it
    path([(392, 820), (452, 872), (440, 926), (362, 946), (300, 940)], 46, ORANGE)
    for x, y in [(438, 884), (420, 922), (372, 942)]:
        line(x - 8, y - 18, x + 10, y + 16, 10, ORANGE_D)
    ellipse(452, 866, 20, 15, STUFF)
    # haunches and body, sitting primly upright
    ellipse(150, 812, 82, 108, ORANGE)
    ellipse(374, 812, 82, 108, ORANGE)
    ellipse(262, 726, 152, 196, ORANGE)
    ellipse(262, 768, 92, 132, CREAM)           # belly
    for k in range(3):                          # body stripes
        arc(262, 640 + k * 44, 138 - k * 12, 60, 3.5, 5.9, 11, ORANGE_D)
    # front legs straight down, paws together like a choirboy
    rect(206, 740, 254, 918, ORANGE, 22)
    rect(270, 740, 318, 918, ORANGE, 22)
    ellipse(230, 922, 34, 20, CREAM)
    ellipse(294, 922, 34, 20, CREAM)
    line(230, 908, 230, 930, 4, ORANGE_D)
    line(294, 908, 294, 930, 4, ORANGE_D)
    # ears
    poly([(150, 372), (168, 238), (262, 318)], ORANGE)
    poly([(374, 372), (356, 238), (262, 318)], ORANGE)
    poly([(176, 344), (186, 272), (238, 320)], PINK)
    poly([(348, 344), (338, 272), (286, 320)], PINK)
    # head
    ellipse(262, 438, 150, 138, ORANGE)
    for dx in (-52, 0, 52):                     # forehead stripes
        line(262 + dx, 312, 262 + dx, 356, 12, ORANGE_D)
    ellipse(262, 508, 86, 58, CREAM)            # muzzle
    ellipse(168, 500, 30, 18, PINK)             # blush
    ellipse(356, 500, 30, 18, PINK)
    # wide innocent eyes, pupils slid up and away from the sofa
    for cx in (198, 326):
        ellipse(cx, 438, 40, 46, (255, 255, 255))
        ellipse(cx - 16, 420, 19, 24, INK)
        ellipse(cx - 22, 410, 7, 9, (255, 255, 255))
    arc(198, 372, 44, 20, 3.4, 6.0, 9, ORANGE_D)   # raised brows
    arc(326, 372, 44, 20, 3.4, 6.0, 9, ORANGE_D)
    poly([(244, 486), (280, 486), (262, 506)], PINK)   # nose
    arc(240, 500, 24, 18, 0.3, 2.4, 6, INK)            # small sweet smile
    arc(284, 500, 24, 18, 0.7, 2.8, 6, INK)
    for s in (-1, 1):                           # whiskers
        for k, dy in enumerate((-14, 2, 18)):
            line(262 + s * 70, 496 + dy, 262 + s * 168, 486 + dy * 2, 4, (255, 255, 255))
    # halo, floating at a saintly tilt
    arc(262, 216, 88, 24, 0, 2 * math.pi, 13, GOLD)


def loose_thread():
    # one pale thread runs from the cat's paw straight to the arm tear
    pts = [(318, 916), (392, 884), (436, 812), (452, 724), (466, 646)]
    path(pts, 6, CREAM)
    ellipse(326, 912, 18, 13, STUFF)            # stuffing still on the paw
    fur_tuft(404, 856, 1.0)


def draw():
    room()
    sofa()
    toppled_cushion()
    scattered_fur()
    cat()
    loose_thread()


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass


def main():
    draw()
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError:
        out = "entry.png"
    try:
        write_png(out)
    except OSError:
        write_png("entry.png")


if __name__ == "__main__":
    main()
