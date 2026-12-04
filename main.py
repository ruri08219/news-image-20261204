#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - Friday 4 December 2026.

A one-page newspaper front page that sums up 4 December 2026 world news
in a single 1024x1024 PNG. Standard library only, fully deterministic:
two runs write byte-identical output.
"""

import os
import struct
import sys
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 232)
INK = (20, 20, 20)
SOFT = (107, 101, 88)
RULE = (216, 210, 192)
RED = (176, 30, 36)
GOLD = (200, 162, 74)
GOLD_BG = (232, 214, 160)
NAVY = (30, 58, 95)
TEAL = (42, 127, 127)
GREEN = (46, 107, 52)
SKY = (186, 214, 232)
SEA = (148, 184, 208)
LAND = (196, 205, 170)
SAND = (226, 208, 170)
WHITE = (255, 255, 255)
CREAM = (250, 247, 238)

# ---------------------------------------------------------------- font
# My own 5x7 pixel font. Each glyph is 7 rows of 5 cells; '#' is on.
FONT = {
    "A": ("..#..", ".#.#.", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "####.", "#...#", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    "$": ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "<": ("....#", "...#.", "..#..", ".#...", "..#..", "...#.", "....#"),
    ">": ("#....", ".#...", "..#..", "...#.", "..#..", ".#...", "#...."),
    "|": ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.##.", "#....", ".###."),
}

BLANK = (".....",) * 7


def glyph(ch):
    # single-case font: lowercase renders as its capital (all-caps paper)
    return FONT.get(ch.upper(), BLANK)


def text_w(s, sc):
    return len(s) * 6 * sc - sc


def wrap(s, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
    out = []
    for chunk in s.split("\n"):
        words = chunk.split(" ")
        line = ""
        for word in words:
            if not line:
                line = word
            elif len(line) + 1 + len(word) <= max_chars:
                line += " " + word
            else:
                out.append(line)
                line = word
        if line or not out:
            out.append(line)
    return out

# ---------------------------------------------------------------- canvas

class Page:
    def __init__(self):
        self.px = bytearray(PAPER * W * H)

    def dot(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def fill(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(W, x + w)
        y1 = min(H, y + h)
        for yy in range(y0, y1):
            base = (yy * W + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = c[0]
                self.px[i + 1] = c[1]
                self.px[i + 2] = c[2]

    def hline(self, x, y, w, c):
        self.fill(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.fill(x, y, 1, h, c)

    def frame(self, x, y, w, h, c, t=1):
        self.fill(x, y, w, t, c)
        self.fill(x, y + h - t, w, t, c)
        self.fill(x, y, t, h, c)
        self.fill(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.dot(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                    self.dot(xx, yy, c)

    def ring(self, cx, cy, r, c, t=2):
        for yy in range(cy - r - t, cy + r + t + 1):
            for xx in range(cx - r - t, cx + r + t + 1):
                d = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
                if (r - t) * (r - t) <= d <= (r + t) * (r + t):
                    self.dot(xx, yy, c)

    def tri(self, x0, y0, x1, y1, x2, y2, c):
        ys = sorted([y0, y1, y2])
        for yy in range(ys[0], ys[2] + 1):
            xs = []
            for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x2, y2), (x2, y2, x0, y0)):
                if ay == by:
                    continue
                if min(ay, by) <= yy <= max(ay, by):
                    xs.append(ax + (bx - ax) * (yy - ay) / (by - ay))
            if len(xs) >= 2:
                a = int(min(xs))
                b = int(max(xs))
                self.fill(a, yy, b - a + 1, 1, c)

    def text(self, x, y, s, sc, c):
        cx = x
        for ch in s:
            g = glyph(ch)
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == "#":
                        self.fill(cx + col * sc, y + row * sc, sc, sc, c)
            cx += 6 * sc
        return cx

    def text_c(self, cx, y, s, sc, c):
        self.text(cx - text_w(s, sc) // 2, y, s, sc, c)

    def text_r(self, rx, y, s, sc, c):
        self.text(rx - text_w(s, sc), y, s, sc, c)


def chunk(tag, data):
    out = struct.pack(">I", len(data)) + tag + data
    out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return out


def save_png(page, path):
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += page.px[yy * W * 3:(yy + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    blob = b"\x89PNG\r\n\x1a\n"
    blob += chunk(b"IHDR", ihdr)
    blob += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    blob += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(blob)
    os.chmod(path, 0o644)


# ---------------------------------------------------------------- icons
# Small flat drawings, each fits in a 44x44 box at (x, y) unless noted.

def icon_train(p, x, y, w, h):
    # sky, sun, mountains, rails, loco + two cars
    p.fill(x, y, w, h, SKY)
    p.disc(x + w - 26, y + 18, 11, GOLD)
    p.tri(x + 8, y + h - 26, x + 60, y + 18, x + 112, y + h - 26, (120, 140, 110))
    p.tri(x + 90, y + h - 26, x + 150, y + 30, x + 210, y + h - 26, (100, 125, 95))
    base = y + h - 24
    p.fill(x, base + 12, w, 3, INK)
    p.fill(x, base + 18, w, 3, INK)
    for tx in range(x + 6, x + w - 6, 22):
        p.fill(tx, base + 12, 3, 9, INK)
    # cars
    car_y = base - 26
    for i, cx in enumerate((x + 30, x + 150, x + 270)):
        body = RED if i == 0 else NAVY
        p.fill(cx, car_y, 104, 26, body)
        p.fill(cx + 8, car_y + 5, 20, 12, WHITE)
        p.fill(cx + 38, car_y + 5, 20, 12, WHITE)
        p.fill(cx + 68, car_y + 5, 20, 12, WHITE)
        p.disc(cx + 20, car_y + 28, 6, INK)
        p.disc(cx + 84, car_y + 28, 6, INK)
    # loco cabin + chimney
    p.fill(x + 30, car_y - 14, 40, 14, RED)
    p.fill(x + 36, car_y - 10, 14, 8, WHITE)
    p.fill(x + 128, car_y - 12, 8, 12, INK)
    p.fill(x + 124, car_y - 16, 16, 4, INK)


def icon_parliament(p, x, y):
    p.fill(x + 14, y + 6, 16, 8, GOLD)
    p.tri(x + 10, y + 14, x + 22, y + 2, x + 34, y + 14, GOLD)
    p.fill(x + 2, y + 14, 40, 4, NAVY)
    for cx in (x + 4, x + 14, x + 24, x + 34):
        p.fill(cx, y + 18, 4, 18, NAVY)
    p.fill(x + 2, y + 36, 40, 4, NAVY)
    p.fill(x, y + 40, 44, 3, INK)


def icon_shield(p, x, y):
    p.tri(x + 22, y + 2, x + 40, y + 8, x + 22, y + 14, NAVY)
    p.fill(x + 6, y + 8, 32, 20, NAVY)
    p.tri(x + 6, y + 28, x + 22, y + 42, x + 38, y + 28, NAVY)
    p.line(x + 14, y + 20, x + 20, y + 26, WHITE)
    p.line(x + 20, y + 26, x + 32, y + 12, WHITE)
    p.line(x + 14, y + 21, x + 20, y + 27, WHITE)
    p.line(x + 20, y + 27, x + 32, y + 13, WHITE)


def icon_megaphone(p, x, y):
    p.tri(x + 6, y + 16, x + 38, y + 4, x + 38, y + 28, RED)
    p.fill(x + 2, y + 14, 8, 10, RED)
    p.fill(x + 10, y + 24, 6, 12, INK)
    p.fill(x + 38, y + 4, 4, 24, GOLD)
    p.line(x + 24, y + 32, x + 30, y + 40, SOFT)
    p.line(x + 30, y + 32, x + 36, y + 40, SOFT)


def icon_flag(p, x, y):
    p.fill(x + 6, y + 2, 3, 38, INK)
    p.fill(x + 9, y + 4, 28, 16, GREEN)
    p.fill(x + 9, y + 20, 28, 6, WHITE)
    p.fill(x + 9, y + 26, 28, 6, INK)
    p.fill(x + 9, y + 4, 28, 4, RED)


def icon_globe(p, x, y):
    p.disc(x + 22, y + 22, 19, TEAL)
    p.ring(x + 22, y + 22, 19, NAVY, 2)
    p.fill(x + 4, y + 20, 36, 3, WHITE)
    p.fill(x + 4, y + 12, 36, 2, WHITE)
    p.fill(x + 4, y + 30, 36, 2, WHITE)
    p.fill(x + 20, y + 4, 3, 36, WHITE)
    p.disc(x + 16, y + 14, 5, GREEN)
    p.disc(x + 30, y + 30, 5, GREEN)


def icon_gavel(p, x, y):
    p.fill(x + 8, y + 6, 26, 9, (120, 82, 40))
    p.fill(x + 6, y + 4, 30, 3, (90, 60, 28))
    p.fill(x + 20, y + 15, 5, 20, (120, 82, 40))
    p.fill(x + 10, y + 36, 26, 4, GOLD)
    p.fill(x + 8, y + 40, 30, 2, GOLD)


def icon_glove(p, x, y):
    p.fill(x + 10, y + 8, 26, 22, RED)
    p.disc(x + 23, y + 12, 12, RED)
    p.fill(x + 14, y + 30, 18, 10, RED)
    p.fill(x + 14, y + 30, 18, 4, WHITE)
    p.fill(x + 28, y + 16, 8, 8, WHITE)


def icon_quake(p, x, y):
    p.fill(x + 4, y + 18, 12, 22, NAVY)
    p.fill(x + 20, y + 10, 12, 30, NAVY)
    p.fill(x + 34, y + 22, 8, 18, NAVY)
    for bx, by in ((x + 7, y + 22), (x + 7, y + 28), (x + 23, y + 14), (x + 23, y + 20), (x + 36, y + 26)):
        p.fill(bx, by, 4, 4, GOLD)
    p.line(x + 2, y + 4, x + 12, y + 12, RED)
    p.line(x + 12, y + 12, x + 6, y + 18, RED)
    p.line(x + 30, y + 2, x + 38, y + 10, RED)


def icon_wave(p, x, y):
    for k, yy in enumerate((y + 10, y + 20, y + 30)):
        c = TEAL if k % 2 == 0 else NAVY
        for xx in range(x + 2, x + 42, 4):
            p.fill(xx, yy + (2 if (xx // 4) % 2 else 0), 3, 3, c)
    p.fill(x + 2, y + 36, 40, 3, SAND)


def icon_plane(p, x, y):
    p.fill(x + 4, y + 18, 36, 6, NAVY)
    p.tri(x + 38, y + 18, x + 44, y + 21, x + 38, y + 24, NAVY)
    p.tri(x + 18, y + 18, x + 26, y + 4, x + 30, y + 18, NAVY)
    p.tri(x + 20, y + 24, x + 28, y + 38, x + 32, y + 24, NAVY)
    p.tri(x + 4, y + 18, x + 10, y + 8, x + 12, y + 18, NAVY)
    p.fill(x + 30, y + 20, 6, 2, WHITE)


ICONS = {
    "parliament": icon_parliament,
    "shield": icon_shield,
    "megaphone": icon_megaphone,
    "flag": icon_flag,
    "globe": icon_globe,
    "gavel": icon_gavel,
    "glove": icon_glove,
    "quake": icon_quake,
    "wave": icon_wave,
    "plane": icon_plane,
}

# ---------------------------------------------------------------- data

LEAD = {
    "num": 1, "region": "ASIA", "kicker": "LEAD - KOREA",
    "head": "KIM HEADS HOME",
    "deck": "Kim returns on Friday after his first state visit to China, saying the trip took ties to a new stage. He crossed the border at dawn aboard his private train after leaving Tianjin on Thursday.",
    "src": "Reuters",
}

SECOND = [
    {
        "num": 2, "region": "INDIA", "kicker": "A BIGGER HOUSE",
        "head": "INDIA VOTES TO GROW HOUSE TO 850 SEATS, 33% FOR WOMEN",
        "deck": "Parliament passes all three bills: the Rajya Sabha clears the women's quota amendment 177-65 and the house grows to 850 seats. States must still ratify it.",
        "src": "Reuters",
    },
    {
        "num": 3, "region": "GAZA", "kicker": "500 IN 60 DAYS",
        "head": "GAZA FORCE TO DEPLOY 500 TROOPS IN 60 DAYS",
        "deck": "US Gen. Jeffers: up to 500 peacekeepers deploy to Gaza within 60 days to disarm Hamas, starting in Rafah. No US troops will deploy.",
        "src": "Reuters",
    },
]

MID = [
    {"num": 4, "region": "UKRAINE", "kicker": "SPILLOVER WARNING",
     "head": "RUBIO WARNS WAR MAY SPILL OVER",
     "deck": "Rubio tells NATO the Ukraine war risks spilling into other countries as allies meet in Brussels.",
     "src": "BBC", "icon": "megaphone"},
    {"num": 5, "region": "SUDAN", "kicker": "UAE QUITS QUAD",
     "head": "UAE LEAVES THE SUDAN GROUP",
     "deck": "UAE withdraws from the Sudan group, citing differences over how to reach peace.",
     "src": "Reuters", "icon": "flag"},
    {"num": 6, "region": "HORN", "kicker": "$2.8BN PLEA",
     "head": "UN APPEALS FOR $2.8BN",
     "deck": "UN chief Guterres appeals for $2.8bn as famine risk grows across the Horn of Africa.",
     "src": "UN", "icon": "globe"},
    {"num": 7, "region": "USA", "kicker": "HASAN CLEARED",
     "head": "FIRING SQUAD GETS GO-AHEAD",
     "deck": "Appeals court clears the way for the firing-squad execution of Fort Hood gunman Nidal Hasan.",
     "src": "AP", "icon": "gavel"},
    {"num": 8, "region": "USA", "kicker": "PARDON FOR JOE LOUIS",
     "head": "TRUMP PARDONS BOXING GREAT",
     "deck": "Trump grants a posthumous pardon to boxing great Joe Louis over tax offences.",
     "src": "AP", "icon": "glove"},
    {"num": 9, "region": "TURKEY", "kicker": "CORUM SHAKES",
     "head": "M5.5 QUAKE HITS CORUM",
     "deck": "M5.5 quake hits Turkey's Corum province at 3:01 pm, felt in Ankara. No casualties reported.",
     "src": "AFAD", "icon": "quake"},
    {"num": 10, "region": "NEPAL", "kicker": "FLOOD TOLL 5,366",
     "head": "NEPAL DECLARES 3,915 DEAD",
     "deck": "Nepal declares 3,915 missing dead from the August floods; the toll now stands at 5,366.",
     "src": "NDRRMA", "icon": "wave"},
    {"num": 11, "region": "POLAND", "kicker": "SPY PLANE ROW",
     "head": "POLAND INTERCEPTS SPY PLANE",
     "deck": "Poland intercepts a Russian spy plane for the second time in two days over the Baltic Sea.",
     "src": "Reuters", "icon": "plane"},
]

ALSO = [
    (12, "Bennett veto bid hits coalition talks", "Reuters"),
    (13, "Trump asks aides about replacing Hegseth", "Report"),
    (14, "NSA urges quantum-proof encryption", "NSA"),
    (15, "Diane Rehm, 90, says she is dying", "AP"),
    (16, "German EVs outsell hybrids in November", "Reuters"),
    (17, "Korea EV plan: 2m units a year by 2030", "Yonhap"),
    (18, "Riemann proof claim puts $1m prize in play", "Korea News"),
    (19, "UK asylum rules may cost 1bn pounds", "BBC"),
    (20, "Nepal unveils Kathmandu Valley Vision 2040", "Govt"),
    (21, "Sweden PM eyes deeper India partnership", "ANI"),
    (22, "ADB gives $350m for Bangladesh schools", "ADB"),
    (23, "At least 38 dead in Papua unrest", "Reports"),
    (24, "Drug gangs hold 423 Amazon towns", "Study"),
    (25, "EU heat losses hit 112bn euros", "Study"),
    (26, "Barrow pledges two-term limit in Gambia", "Reuters"),
    (27, "38 in Congress seek Witkoff removal", "Congress"),
    (28, "Armenia sets border-guard exit deadline", "Reports"),
    (29, "India GDP grows 7.9% in Q2", "Govt"),
    (30, "Sensex slips 263 to 83,367", "BSE"),
    (31, "CAT key out, objections open Dec 8", "IIM Indore"),
    (32, "Nayak takes charge as DRDO chief", "DRDO"),
    (33, "Navy guards Arabian Sea shipping lanes", "Navy"),
    (34, "CATCH 2.0 brings AI to cancer care", "Govt"),
    (35, "Game 9 today: Sindarov leads Gukesh 5-3", "FIDE"),
    (36, "Four Indian boxers reach Cup finals", "Boxing"),
]

NUMBERS = [
    ("44", "YRS SINCE LAST NK VISIT"),
    ("850", "SEATS IN NEW HOUSE"),
    ("177-65", "RAJYA SABHA VOTE"),
    ("33%", "SEATS FOR WOMEN"),
    ("$2.8BN", "UN HORN APPEAL"),
    ("500", "PEACEKEEPERS IN 60 DAYS"),
    ("5,366", "NEPAL FLOOD TOLL"),
    ("5.5", "QUAKE THAT HIT CORUM"),
    ("5-3", "SINDAROV LEADS GUKESH"),
    ("112", "EU HEAT LOSSES BN EUROS"),
]

REGIONS = [
    ("ASIA", 15, NAVY), ("AMERICAS", 7, TEAL), ("MID EAST", 2, GOLD),
    ("EUROPE", 7, RED), ("AFRICA", 3, GREEN), ("WORLD", 2, SOFT),
]

# name, lon, lat, pin number, nudge (dx, dy) to dodge a neighbour
PINS = [
    ("BEIJING", 116.4, 39.9, 1, (0, 0)),
    ("NEW DELHI", 77.2, 28.6, 2, (0, 0)),
    ("RAFAH", 34.25, 31.3, 3, (0, 0)),
    ("BRUSSELS", 4.35, 50.85, 4, (0, 0)),
    ("ABU DHABI", 54.4, 24.5, 5, (0, 0)),
    ("ADDIS ABABA", 38.7, 9.0, 6, (0, 0)),
    ("FORT HOOD", -97.8, 31.1, 7, (0, 0)),
    ("WASHINGTON", -77.0, 38.9, 8, (0, 0)),
    ("CORUM", 34.8, 40.55, 9, (-16, -18)),
    ("KATHMANDU", 85.3, 27.7, 10, (14, -14)),
    ("WARSAW", 21.0, 52.2, 11, (0, 0)),
    ("JERUSALEM", 35.2, 31.8, 12, (18, 12)),
]

MAP_X, MAP_Y, MAP_W, MAP_H = 16, 302, 632, 122


def lonlat(lon, lat):
    x = MAP_X + int((lon + 180.0) / 360.0 * MAP_W)
    y = MAP_Y + int((75.0 - lat) / 130.0 * MAP_H)
    return x, y


def draw_map(p):
    p.fill(MAP_X, MAP_Y, MAP_W, MAP_H, SEA)
    p.frame(MAP_X, MAP_Y, MAP_W, MAP_H, INK, 2)
    # coarse continents, my own simplified polygons
    continents = [
        [(60, 330), (110, 318), (160, 316), (200, 330), (210, 350), (180, 366),
         (150, 360), (130, 380), (110, 400), (90, 396), (70, 372), (56, 350)],
        [(210, 372), (250, 368), (280, 380), (270, 404), (240, 416), (220, 396)],
        [(330, 322), (352, 316), (380, 320), (398, 332), (392, 348), (372, 352),
         (350, 344), (334, 336)],
        [(360, 352), (400, 348), (430, 358), (440, 380), (420, 404), (398, 412),
         (380, 392), (366, 372)],
        [(440, 330), (520, 318), (580, 324), (600, 344), (560, 356), (500, 352),
         (460, 344)],
        [(560, 392), (596, 388), (606, 400), (580, 408), (562, 402)],
    ]
    for poly in continents:
        xs = [q[0] for q in poly]
        ys = [q[1] for q in poly]
        for yy in range(min(ys), max(ys) + 1):
            cuts = []
            for i in range(len(poly)):
                ax, ay = poly[i]
                bx, by = poly[(i + 1) % len(poly)]
                if ay == by:
                    continue
                if min(ay, by) <= yy <= max(ay, by):
                    cuts.append(ax + (bx - ax) * (yy - ay) / (by - ay))
            if len(cuts) >= 2:
                p.fill(int(min(cuts)), yy, int(max(cuts)) - int(min(cuts)) + 1, 1, LAND)
    # graticule
    for gx in range(MAP_X + 105, MAP_X + MAP_W, 105):
        for yy in range(MAP_Y + 4, MAP_Y + MAP_H - 4, 8):
            p.dot(gx, yy, (170, 200, 220))
    for gy in range(MAP_Y + 24, MAP_Y + MAP_H, 24):
        for xx in range(MAP_X + 4, MAP_X + MAP_W - 4, 8):
            p.dot(xx, gy, (170, 200, 220))
    p.text(MAP_X + 6, MAP_Y + 5, "THE WORLD AT A GLANCE", 1, NAVY)
    for name, lon, lat, num, (dx, dy) in PINS:
        tx, ty = lonlat(lon, lat)
        px, py = tx + dx, ty + dy
        if dx or dy:
            p.dot(tx, ty, RED)
            p.line(tx, ty, px, py, RED)
        p.disc(px, py, 8, RED)
        p.ring(px, py, 8, WHITE, 1)
        num_s = str(num)
        p.text(px - text_w(num_s, 1) // 2, py - 3, num_s, 1, WHITE)


def draw_pin_key(p, x, y, w):
    p.text(x, y, "PIN KEY", 1, RED)
    col_w = w // 2
    for i, (name, lon, lat, num, off) in enumerate(PINS):
        cx = x + (i // 6) * col_w
        cy = y + 14 + (i % 6) * 17
        p.disc(cx + 7, cy + 3, 7, RED)
        p.text(cx + 4, cy, str(num), 1, WHITE)
        p.text(cx + 18, cy, name, 1, INK)


def draw_lead(p):
    x, y, w = 16, 100, 584
    p.text(x, y, "1  ASIA  |  LEAD - KOREA", 1, RED)
    p.text(x, y + 12, LEAD["head"], 3, INK)
    lines = wrap(LEAD["deck"], 92)
    for i, ln in enumerate(lines):
        p.text(x, y + 40 + i * 9, ln, 1, INK)
    p.text_r(x + w, y, "Reuters", 1, SOFT)
    icon_train(p, x, y + 78, w, 112)
    p.text(x, y + 194, "Kim crossed the border at dawn aboard his private train.", 1, SOFT)


def draw_second(p, st, x, y, w, h):
    p.frame(x, y, w, h, RULE, 1)
    p.fill(x, y, w, 3, GOLD)
    p.text(x + 10, y + 10, "%d  %s  |  %s" % (st["num"], st["region"], st["kicker"]), 1, RED)
    head_lines = wrap(st["head"], 30)
    yy = y + 24
    for ln in head_lines:
        p.text(x + 10, yy, ln, 2, INK)
        yy += 16
    deck_lines = wrap(st["deck"], 60)
    for ln in deck_lines:
        p.text(x + 10, yy, ln, 1, INK)
        yy += 9
    p.text_r(x + w - 10, y + h - 12, st["src"], 1, SOFT)


def draw_mid(p, st, x, y, w, h):
    p.frame(x, y, w, h, RULE, 1)
    p.text(x + 8, y + 6, "%d  %s  |  %s" % (st["num"], st["region"], st["kicker"]), 1, RED)
    head_lines = wrap(st["head"], 29)
    hy = y + 16
    for ln in head_lines:
        p.text(x + 56, hy, ln, 1, INK)
        hy += 9
    body_y = y + 16 + 9 * len(head_lines) + 5
    ICONS[st["icon"]](p, x + 8, body_y)
    deck_lines = wrap(st["deck"], 29)
    yy = body_y
    for ln in deck_lines[:4]:
        p.text(x + 56, yy, ln, 1, INK)
        yy += 9
    p.text_r(x + w - 8, y + h - 12, st["src"], 1, SOFT)

# ---------------------------------------------------------------- sections

def draw_also(p):
    p.text(16, 644, "ALSO ON 4 DECEMBER", 2, INK)
    p.hline(16, 660, 992, INK)
    cols = [ALSO[0:9], ALSO[9:17], ALSO[17:25]]
    for ci, col in enumerate(cols):
        cx = 16 + ci * 336
        for ri, (num, head, src) in enumerate(col):
            cy = 668 + ri * 21
            p.text(cx, cy, "%d %s" % (num, head), 1, INK)
            p.text(cx + 18, cy + 9, src, 1, SOFT)


def draw_numbers(p):
    y, h = 858, 54
    p.frame(16, y, 992, h, INK, 2)
    p.fill(16, y, 992, 2, GOLD)
    for i, (big, label) in enumerate(NUMBERS):
        cx = 16 + i * 99
        if i:
            p.vline(cx, y + 4, h - 8, RULE)
        p.text_c(cx + 49, y + 8, big, 2, RED)
        lines = wrap(label, 15)
        for li, ln in enumerate(lines[:2]):
            p.text_c(cx + 49, y + 28 + li * 9, ln, 1, INK)


def draw_regions(p):
    y = 918
    p.text(16, y + 6, "STORIES BY REGION", 1, INK)
    bx, bw, bh = 140, 868, 20
    total = sum(n for _, n, _ in REGIONS)
    x = bx
    small = []
    for name, n, col in REGIONS:
        wseg = int(round(bw * n / total))
        p.fill(x, y, wseg, bh, col)
        tag = "%s %d" % (name, n)
        if text_w(tag, 1) <= wseg - 6:
            p.text_c(x + wseg // 2, y + 6, tag, 1, WHITE)
        else:
            small.append((x, wseg, tag, col))
        x += wseg
    p.frame(bx, y, bw, bh, INK, 1)
    for sx, sw, tag, col in small:
        p.text_c(sx + sw // 2, y + bh + 4, tag, 1, col)


def draw_footer(p):
    y = 956
    p.hline(16, y - 4, 992, INK)
    p.text(16, y, "DATE CHECK: Every story on this page was reported by Friday 4 December 2026; the lead is datelined 4 Dec.", 1, INK)
    p.text(16, y + 11, "Sources: Reuters, BBC, AP, AFP, ANI, FIDE, UN, national authorities.", 1, SOFT)
    left_out = ("LEFT OUT: Kim in Beijing 1 Dec; Alaska quake 29 Nov; Mexico quake 30 Nov; "
                "Mauritania boat 1 Dec; UN Lebanon report 3 Dec; El Nino warning 2 Dec; "
                "Nobel chair ouster 2 Dec; Myanmar bus crash 3 Dec; Huang testimony 3 Dec; "
                "chess Game 8 3 Dec; Gaza approval 29 Nov.")
    lines = wrap(left_out, 165)
    for i, ln in enumerate(lines):
        p.text(16, y + 22 + i * 9, ln, 1, SOFT)


def build():
    p = Page()
    p.fill(0, 0, W, 4, INK)
    p.text_c(W // 2, 10, "THE WORLD IN ONE DAY", 5, INK)
    p.text_c(W // 2, 52, "FRIDAY 4 DECEMBER 2026", 2, INK)
    p.fill(16, 70, 992, 24, GOLD_BG)
    p.frame(16, 70, 992, 24, GOLD, 1)
    p.text_c(W // 2, 77, "36 DATE-CHECKED STORIES | 10 DRAWN | RANKED BY CONSEQUENCE | DAY 338 OF 2026", 1, INK)
    p.text_r(1000, 77, "No. 338", 1, INK)
    draw_lead(p)
    draw_second(p, SECOND[0], 616, 100, 392, 92)
    draw_second(p, SECOND[1], 616, 200, 392, 96)
    draw_map(p)
    draw_pin_key(p, 664, 306, 344)
    for r in range(2):
        for c in range(4):
            st = MID[r * 4 + c]
            draw_mid(p, st, 16 + c * 250, 430 + r * 106, 242, 100)
    draw_also(p)
    draw_numbers(p)
    draw_regions(p)
    draw_footer(p)
    p.fill(0, 1020, W, 4, INK)
    return p


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    page = build()
    save_png(page, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
