"""Deny Everything: The Cat on the Keyboard.

One original 1024x1024 close-up comedy picture drawn entirely in code
with the Python standard library: an orange tabby sits squarely on a
computer keyboard, caught in the act -- halo tilted, brows raised, big
side-eye glance, one paw raised in denial and the other still planted
on a glowing key -- while the monitor behind it glows with the
gibberish it just typed.  Every shape is an ellipse, polygon, thick
line or Bezier stroke on an RGB canvas; the PNG is written by a
hand-rolled encoder (zlib + struct).  No photo, no Pillow.
"""
import math
import os
import struct
import zlib

W = H = 1024
P = bytearray(W * H * 3)

# palette
WALL_T = (38, 44, 78)
WALL_B = (24, 28, 54)
GLOW = (74, 96, 128)
GLOW2 = (56, 74, 104)
DESK = (112, 72, 44)
DESK_D = (84, 52, 32)
FRAME = (30, 34, 48)
FRAME_L = (58, 66, 88)
SCREEN = (196, 238, 240)
SCREEN_D = (160, 216, 226)
INK = (28, 74, 84)
RED = (214, 64, 64)
FUR = (240, 150, 52)
FUR_L = (252, 182, 96)
FUR_D = (196, 104, 34)
FUR_XD = (150, 74, 26)
CREAM = (255, 240, 214)
PINK = (244, 140, 150)
PINK_D = (214, 96, 110)
OUT = (74, 40, 22)
WHITE = (255, 255, 255)
BLACK = (32, 26, 30)
GOLD = (250, 204, 72)
KEY = (216, 222, 232)
KEY_D = (168, 178, 196)
KEY_HOT = (255, 214, 84)
BOARD = (44, 50, 68)
BOARD_L = (66, 74, 96)
SWEAT = (120, 200, 240)


def hline(y, x1, x2, k):
    if 0 <= y < H:
        x1 = max(0, x1)
        x2 = min(W - 1, x2)
        if x2 >= x1:
            i = (y * W + x1) * 3
            P[i:i + (x2 - x1 + 1) * 3] = bytes(k) * (x2 - x1 + 1)


def rect(x1, y1, x2, y2, k):
    for y in range(max(0, y1), min(H - 1, y2) + 1):
        hline(y, x1, x2, k)


def ell(cx, cy, rx, ry, k):
    for y in range(cy - ry, cy + ry + 1):
        t = (y - cy) / ry
        if abs(t) <= 1:
            dx = int(rx * math.sqrt(1 - t * t))
            hline(y, cx - dx, cx + dx, k)


def circ(cx, cy, r, k):
    ell(cx, cy, r, r, k)


def rrect(x1, y1, x2, y2, r, k):
    rect(x1 + r, y1, x2 - r, y2, k)
    rect(x1, y1 + r, x2, y2 - r, k)
    for cx, cy in ((x1 + r, y1 + r), (x2 - r, y1 + r),
                   (x1 + r, y2 - r), (x2 - r, y2 - r)):
        circ(cx, cy, r, k)


def poly(pts, k):
    ys = [p[1] for p in pts]
    for y in range(max(0, min(ys)), min(H - 1, max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if y1 == y2:
                continue
            if min(y1, y2) <= y < max(y1, y2):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            hline(y, int(xs[i]), int(xs[i + 1]), k)


def line(x1, y1, x2, y2, wdt, k):
    steps = max(1, int(math.hypot(x2 - x1, y2 - y1)))
    r = max(1, wdt // 2)
    for i in range(steps + 1):
        t = i / steps
        circ(int(x1 + (x2 - x1) * t), int(y1 + (y2 - y1) * t), r, k)


def bez(p0, p1, p2, p3, wdt, k):
    steps = 90
    r = max(1, wdt // 2)
    for i in range(steps + 1):
        t = i / steps
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        circ(int(x), int(y), r, k)


def ring(cx, cy, rx, ry, wdt, k, tilt=0.0):
    steps = 220
    r = max(1, wdt // 2)
    ct, st = math.cos(tilt), math.sin(tilt)
    for i in range(steps + 1):
        a = 2 * math.pi * i / steps
        x, y = rx * math.cos(a), ry * math.sin(a)
        circ(int(cx + x * ct - y * st), int(cy + x * st + y * ct), r, k)


def arc(cx, cy, rx, ry, a1, a2, wdt, k):
    steps = 80
    r = max(1, wdt // 2)
    for i in range(steps + 1):
        a = a1 + (a2 - a1) * i / steps
        circ(int(cx + rx * math.cos(a)), int(cy + ry * math.sin(a)), r, k)


# tiny 5x7 bitmap font, just the gibberish a cat would type
FONT = {
    "a": ["     ", "     ", " ### ", "    #", " ####", "#   #", " ####"],
    "s": ["     ", "     ", " ####", "#    ", " ### ", "    #", "#### "],
    "d": ["    #", "    #", " ####", "#   #", "#   #", "#   #", " ####"],
    "f": ["  ## ", " #   ", "#####", " #   ", " #   ", " #   ", " #   "],
    "g": ["     ", "     ", " ####", "#   #", "#   #", " ####", "    #"],
    "h": ["#    ", "#    ", "#### ", "#   #", "#   #", "#   #", "#   #"],
    "j": ["    #", "     ", "   ##", "    #", "    #", "#   #", " ### "],
    "k": ["#    ", "#    ", "#  # ", "# #  ", "##   ", "# #  ", "#  # "],
    "l": ["##   ", " #   ", " #   ", " #   ", " #   ", " #   ", "###  "],
    ";": ["     ", " ##  ", " ##  ", "     ", "     ", " ##  ", " #   "],
    "q": ["     ", "     ", " ####", "#   #", "#   #", " ####", "    #"],
    "w": ["     ", "     ", "#   #", "#   #", "# # #", "# # #", " # # "],
    "e": ["     ", "     ", " ##  ", "#  # ", "#### ", "#    ", " ### "],
    "r": ["     ", "     ", "# ## ", "##  #", "#    ", "#    ", "#    "],
    "t": [" #   ", " #   ", "#####", " #   ", " #   ", " #  #", "  #  "],
    "y": ["     ", "     ", "#   #", "#   #", " ####", "    #", " ### "],
    "u": ["     ", "     ", "#   #", "#   #", "#   #", "#  ##", " ## #"],
    "i": ["  #  ", "     ", " ##  ", "  #  ", "  #  ", "  #  ", " ### "],
    "o": ["     ", "     ", " ### ", "#   #", "#   #", "#   #", " ### "],
    "p": ["     ", "     ", "#### ", "#   #", "#   #", "#### ", "#    "],
    "z": ["     ", "     ", "#####", "   # ", "  #  ", " #   ", "#####"],
    "x": ["     ", "     ", "#   #", " # # ", "  #  ", " # # ", "#   #"],
    "c": ["     ", "     ", " ####", "#    ", "#    ", "#    ", " ####"],
    "v": ["     ", "     ", "#   #", "#   #", "#   #", " # # ", "  #  "],
    "b": ["#    ", "#    ", "#### ", "#   #", "#   #", "#   #", "#### "],
    "n": ["     ", "     ", "#### ", "#   #", "#   #", "#   #", "#   #"],
    "m": ["     ", "     ", "## # ", "# # #", "# # #", "#   #", "#   #"],
    "1": ["  #  ", " ##  ", "# #  ", "  #  ", "  #  ", "  #  ", "#####"],
    "2": [" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"],
    "3": ["#####", "   # ", "  #  ", "   # ", "    #", "#   #", " ### "],
    "!": ["  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "],
    "?": [" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "],
    " ": ["     "] * 7,
}


def text(x, y, s, scale, k):
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for gy, row in enumerate(glyph):
            for gx, px in enumerate(row):
                if px == "#":
                    rect(x + gx * scale, y + gy * scale,
                         x + gx * scale + scale - 1,
                         y + gy * scale + scale - 1, k)
        x += 6 * scale


def scene():
    # ---- room: dark wall, desk ----
    for y in range(H):
        t = y / H
        k = tuple(int(WALL_T[i] + (WALL_B[i] - WALL_T[i]) * t) for i in range(3))
        hline(y, 0, W - 1, k)
    rect(0, 742, W - 1, H - 1, DESK)
    rect(0, 742, W - 1, 758, DESK_D)
    for x in range(40, W, 190):
        line(x, 770, x - 60, 1023, 4, DESK_D)

    # ---- monitor glow + frame ----
    ell(512, 300, 500, 310, GLOW2)
    ell(512, 300, 462, 282, GLOW)
    rrect(96, 44, 928, 566, 26, FRAME)
    rrect(96, 44, 928, 92, 26, FRAME_L)
    rect(128, 84, 896, 534, SCREEN)
    rect(128, 84, 896, 118, SCREEN_D)
    for i, k in enumerate((RED, GOLD, (96, 200, 120))):
        circ(156 + i * 34, 101, 10, k)
    # the gibberish it just typed, filling the screen
    lines = [
        "asdfghjkl; qwertyuiop zxcvbnm asdf",
        "zxcvbnm asdf asdf!! qwerty hjkl;",
        "qwerty asdfghjkl;123 zxcvbnm,,,",
        ";;;; jkl; jkl; fffff asdfghjkl;",
        "asdfqwer zxcv tyuiop hjkl; asdf",
        "hjkl; hjkl; asdfg??? qwertyuiop",
        "qazwsx edcrfv tgbyhn asdfghjkl;",
        "asdfghjkl; asdfghjkl; qwerty123",
        "pppp oooo iiii uuuu yyyy tttt",
        "zxcvbnm asdfgh qwert hjkl; jkl;",
        "jkl;jkl; fdsafdsa!!! asdfghjkl;",
        "asdfghjkl;qwertyuiop zxcvbnm!!!",
    ]
    for i, s in enumerate(lines):
        y = 140 + i * 33
        text(152, y, s, 3, INK)
        if i in (2, 6, 9):  # spell-check squiggles: even the editor knows
            for x in range(152, 640, 16):
                arc(x + 8, y + 27, 8, 4, math.pi, 2 * math.pi, 3, RED)
    rect(838, 500, 862, 528, INK)  # cursor block, mid-gibberish
    text(724, 500, "asdf", 3, RED)  # the newest line, still warm
    # monitor stand (mostly hidden behind the culprit)
    poly([(462, 566), (562, 566), (592, 660), (432, 660)], FRAME)
    ell(512, 664, 150, 22, FRAME)

    # ---- tail curling round the side, tip twitching ----
    bez((790, 820), (960, 800), (980, 600), (880, 540), 64, OUT)
    bez((790, 820), (960, 800), (980, 600), (880, 540), 48, FUR)
    bez((905, 640), (950, 590), (930, 550), (880, 540), 48, FUR_D)
    bez((790, 820), (960, 800), (980, 600), (880, 540), 14, FUR_L)

    # ---- body sitting squarely on the keyboard ----
    ell(512, 786, 318, 272, OUT)
    ell(512, 780, 304, 260, FUR)
    ell(512, 828, 196, 196, CREAM)          # chest / belly
    for sx in (268, 318, 706, 756):          # flank stripes
        arc(sx, 760, 26, 92, -0.9, 0.9, 16, FUR_D)
    # haunches
    ell(252, 892, 118, 104, OUT)
    ell(252, 888, 106, 94, FUR)
    ell(772, 892, 118, 104, OUT)
    ell(772, 888, 106, 94, FUR_D)

    # ---- keyboard in the foreground ----
    poly([(38, 1023), (128, 838), (896, 838), (986, 1023)], OUT)
    poly([(52, 1023), (140, 850), (884, 850), (972, 1023)], BOARD)
    poly([(140, 850), (884, 850), (900, 884), (124, 884)], BOARD_L)
    rows = [(866, 34, 15), (912, 40, 14), (962, 46, 13)]
    for ry, kh, n in rows:
        kw = 780 // n
        x0 = 512 - (kw * n) // 2
        for i in range(n):
            x = x0 + i * kw
            rrect(x + 3, ry, x + kw - 6, ry + kh - 6, 6, KEY_D)
            rrect(x + 3, ry, x + kw - 6, ry + kh - 12, 6, KEY)
    rrect(332, 962, 692, 1002, 8, KEY_D)     # spacebar, sat on
    rrect(332, 962, 692, 994, 8, KEY)
    # the key still being pressed glows hot under the paw
    ring(782, 922, 86, 52, 10, GOLD)
    ring(782, 922, 62, 38, 8, KEY_HOT)
    rrect(736, 896, 828, 946, 10, KEY_HOT)
    text(758, 906, "j", 4, OUT)
    # two keycaps popped clean off
    for cx, cy, ch in ((150, 790, "a"), (884, 762, ";")):
        poly([(cx - 30, cy + 18), (cx - 18, cy - 22), (cx + 30, cy - 14),
              (cx + 22, cy + 26)], OUT)
        poly([(cx - 24, cy + 14), (cx - 14, cy - 16), (cx + 24, cy - 10),
              (cx + 17, cy + 20)], KEY)
        text(cx - 8, cy - 12, ch, 3, OUT)
        arc(cx, cy + 34, 34, 14, 0.15 * math.pi, 0.85 * math.pi, 5, WHITE)

    # ---- raised paw: the universal "wasn't me" ----
    bez((300, 760), (196, 720), (176, 640), (196, 566), 92, OUT)
    bez((300, 760), (196, 720), (176, 640), (196, 566), 76, FUR)
    ell(198, 528, 76, 88, OUT)
    ell(198, 524, 66, 78, FUR_L)
    for tx in (156, 198, 240):               # toe beans, palm out
        ell(tx, 478, 17, 22, PINK)
    ell(198, 540, 30, 26, PINK)
    for tx in (156, 198, 240):
        line(tx, 500, tx, 516, 5, OUT)

    # ---- planted paw, still on the keys ----
    bez((700, 760), (770, 820), (782, 866), (782, 900), 100, OUT)
    bez((700, 760), (770, 820), (782, 866), (782, 900), 84, FUR)
    ell(782, 914, 84, 52, OUT)
    ell(782, 908, 74, 44, FUR_L)
    for tx in (736, 782, 828):               # toes pressing down
        ell(tx, 940, 20, 18, FUR_L)
        line(tx, 928, tx, 948, 5, OUT)
    # front foot on the spacebar for good measure
    ell(430, 986, 92, 40, OUT)
    ell(430, 980, 82, 34, FUR_L)
    for tx in (386, 430, 474):
        line(tx, 962, tx, 990, 5, OUT)

    # ---- head: the close-up denial ----
    poly([(272, 330), (238, 96), (452, 196)], OUT)     # ears
    poly([(752, 330), (786, 96), (572, 196)], OUT)
    poly([(284, 316), (262, 138), (432, 214)], FUR)
    poly([(740, 316), (762, 138), (592, 214)], FUR)
    poly([(300, 292), (288, 176), (396, 228)], PINK)
    poly([(724, 292), (736, 176), (628, 228)], PINK)
    ell(512, 438, 300, 262, OUT)
    ell(512, 432, 286, 250, FUR)
    ell(512, 360, 250, 170, FUR_L)           # forehead light
    # tabby stripes
    for sx, ln in ((420, 74), (512, 92), (604, 74)):
        line(sx, 196, sx, 196 + ln, 20, FUR_D)
    for sx in (252, 772):
        line(sx, 470, sx + (44 if sx < 512 else -44), 492, 16, FUR_D)
        line(sx, 530, sx + (44 if sx < 512 else -44), 540, 16, FUR_D)
    # cheeks + muzzle
    ell(512, 586, 176, 118, CREAM)
    ell(392, 556, 92, 76, CREAM)
    ell(632, 556, 92, 76, CREAM)
    for cx in (330, 694):                    # blush of the caught
        ell(cx, 556, 42, 26, PINK)
    # huge innocent eyes, glancing hard away from the screen
    for cx in (398, 626):
        ell(cx, 442, 76, 92, OUT)
        ell(cx, 442, 68, 84, WHITE)
        ell(cx - 30, 418, 34, 46, BLACK)     # pupils up-and-away
        circ(cx - 42, 398, 13, WHITE)
        circ(cx - 18, 438, 7, WHITE)
        arc(cx, 442, 68, 84, math.pi * 1.08, math.pi * 1.92, 10, OUT)
    # raised brows: who, me?
    arc(398, 330, 74, 44, math.pi * 1.12, math.pi * 1.88, 13, OUT)
    arc(626, 330, 74, 44, math.pi * 1.12, math.pi * 1.88, 13, OUT)
    # nose + tiny whistling mouth
    poly([(486, 548), (538, 548), (512, 580)], PINK_D)
    line(512, 580, 512, 600, 7, OUT)
    circ(512, 626, 24, OUT)
    circ(512, 626, 16, (120, 52, 48))
    # whiskers, stiff with innocence
    for sx, sy, ex, ey in ((330, 560, 150, 524), (326, 596, 148, 600),
                           (334, 632, 168, 676), (694, 560, 874, 524),
                           (698, 596, 876, 600), (690, 632, 856, 676)):
        line(sx, sy, ex, ey, 7, WHITE)
    # tilted halo, not fooling anyone
    ring(512, 128, 128, 34, 17, OUT, tilt=-0.16)
    ring(512, 128, 128, 34, 11, GOLD, tilt=-0.16)
    # whistle notes + sweat drops
    for cx, cy in ((842, 420), (884, 356)):
        circ(cx, cy, 16, WHITE)
        line(cx + 14, cy, cx + 14, cy - 52, 8, WHITE)
        poly([(cx + 14, cy - 52), (cx + 44, cy - 40), (cx + 14, cy - 26)], WHITE)
    for cx, cy in ((196, 330), (150, 420)):
        poly([(cx, cy - 34), (cx - 20, cy + 12), (cx + 20, cy + 12)], SWEAT)
        circ(cx, cy + 12, 20, SWEAT)
        circ(cx - 7, cy + 6, 6, WHITE)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += P[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    scene()
    out = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    write_png(os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
