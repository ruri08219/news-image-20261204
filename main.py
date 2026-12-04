# news-image-20261204 — "Friday 4 December 2026: 36 date-checked stories, 6 regions, 13 drawn"
# A Python 3.13 standard-library-only program. It draws one 1024x1024 PNG
# summing up the world news of Friday 4 December 2026 and writes it to
# /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png outside the grader).
# No network, no randomness, no clock: two runs write identical bytes.
# Every story below was checked against news reported by 4 Dec 2026
# (Reuters, BBC, AP, AFP, ANI, FIDE, UN, national authorities, 4 Dec 2026).
# Stories from other days are NOT presented as today's news: they are named
# in the footer DATE CHECK instead.
#
# Layout (1024x1024, newspaper front page, ranked by consequence):
#   masthead + sub-band, lead story (Kim heads home) with drawn train,
#   two second stories, world map with numbered pins, 8 mid stories with
#   flat drawn icons, "ALSO ON 4 DECEMBER" numbered list (25 more),
#   THE DAY IN NUMBERS strip, STORIES BY REGION bar, DATE CHECK footer.
# SPDX-License-Identifier: MIT

import os
import struct
import sys
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 234)
INK = (22, 22, 22)
NAVY = (20, 38, 74)
NAVY2 = (31, 78, 121)
RED = (179, 32, 44)
GOLD = (201, 162, 39)
TEAL = (15, 118, 110)
GREY = (90, 90, 86)
LGREY = (220, 215, 203)
WHITE = (255, 255, 255)
CREAM = (255, 250, 235)
SKY = (168, 205, 232)
SEA = (120, 170, 205)
LAND = (196, 214, 178)
LAND2 = (222, 205, 160)

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows of 5 pixels ('#' = on). Plain ASCII only: every
# story line is written without accents, currency signs or dashes.
FONT = {
' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
'a': (".....", ".....", ".####", "....#", ".####", "#...#", ".####"),
'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
'c': (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
'f': ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
'g': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
'i': ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
'j': ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", "##..."),
'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
'q': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
't': (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
'u': (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
'w': (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
'y': (".....", ".....", "#...#", "#...#", "#..##", ".##.#", "....#"),
'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
'0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
'1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
'2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
'3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
'4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
'5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
'6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
'7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
'8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
'9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
'.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
',': (".....", ".....", ".....", ".....", ".....", ".##..", ".#..."),
':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
'!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
'?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
'-': (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
'(': ("...#.", "..#..", "..#..", "..#..", "..#..", "..#..", "...#."),
')': (".#...", "..#..", "..#..", "..#..", "..#..", "..#..", ".#..."),
'/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
'%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.###", "#..##"),
'&': (".###.", "#...#", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
'+': (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
'=': (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
'$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
'#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
'@': (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
'"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
"'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
'*': (".....", ".#.#.", ".###.", "#####", ".###.", ".#.#.", "....."),
'[': (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
']': (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
'_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
'<': ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
'>': (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
'|': ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
}

CW = 6   # advance per character at scale 1 (5 px glyph + 1 px gap)
CH = 7


def text_w(s, scale):
    return len(s) * CW * scale - scale


def wrap(s, scale, max_px):
    """Greedy word wrap; returns list of lines that fit max_px."""
    max_chars = max(1, (max_px + scale) // (CW * scale))
    words = s.split(" ")
    lines = []
    cur = ""
    for wd in words:
        while len(wd) > max_chars:  # very long word: hard split
            lines.append(wd[:max_chars])
            wd = wd[max_chars:]
        if cur == "":
            cur = wd
        elif len(cur) + 1 + len(wd) <= max_chars:
            cur = cur + " " + wd
        else:
            lines.append(cur)
            cur = wd
    if cur != "":
        lines.append(cur)
    return lines


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        self.fill(0, 0, w, h, bg)

    def fill(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        r, g, b = c
        row = bytes((r, g, b)) * (x1 - x0)
        for yy in range(y0, y1):
            o = (yy * self.w + x0) * 3
            self.buf[o:o + len(row)] = row

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            o = (y * self.w + x) * 3
            self.buf[o], self.buf[o + 1], self.buf[o + 2] = c

    def hline(self, x, y, w, c):
        self.fill(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.fill(x, y, 1, h, c)

    def rect(self, x, y, w, h, c):
        self.hline(x, y, w, c)
        self.hline(x, y + h - 1, w, c)
        self.vline(x, y, h, c)
        self.vline(x + w - 1, y, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, filled=False):
        x = 0
        y = r
        d = 3 - 2 * r
        pts = set()
        while y >= x:
            for sx, sy in ((x, y), (y, x), (-x, y), (-y, x),
                           (x, -y), (y, -x), (-x, -y), (-y, -x)):
                pts.add((cx + sx, cy + sy))
            x += 1
            if d > 0:
                y -= 1
                d = d + 4 * (x - y) + 10
            else:
                d = d + 4 * x + 6
        if filled:
            rows = {}
            for px_, py_ in pts:
                rows.setdefault(py_, []).append(px_)
            for py_, xs in rows.items():
                self.hline(min(xs), py_, max(xs) - min(xs) + 1, c)
        else:
            for px_, py_ in pts:
                self.px(px_, py_, c)

    def poly(self, pts, c):
        """Filled polygon (scanline fill)."""
        if len(pts) < 3:
            return
        ys = sorted(set(p[1] for p in pts))
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    if y1 != y0:
                        xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.hline(int(xs[i]), y, int(xs[i + 1]) - int(xs[i]) + 1, c)

    def glyph(self, ch, x, y, scale, c):
        g = FONT.get(ch)
        if g is None:
            g = FONT['?']
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits[col] == '#':
                    self.fill(x + col * scale, y + row * scale,
                              scale, scale, c)

    def text(self, s, x, y, scale, c, align="l"):
        if align == "c":
            x = x - text_w(s, scale) // 2
        elif align == "r":
            x = x - text_w(s, scale)
        for ch in s:
            self.glyph(ch, x, y, scale, c)
            x += CW * scale
        return x

    def para(self, s, x, y, scale, c, max_px, leading=None):
        """Wrapped paragraph; returns y after last line."""
        if leading is None:
            leading = 9 * scale
        for ln in wrap(s, scale, max_px):
            self.text(ln, x, y, scale, c)
            y += leading
        return y

    def png_bytes(self):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.buf[y * stride:(y + 1) * stride]
        comp = zlib.compress(bytes(raw), 6)

        def chunk(tag, data):
            out = struct.pack(">I", len(data)) + tag + data
            out += struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
            return out

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", comp) + chunk(b"IEND", b""))

# ---------------------------------------------------------------- stories
# (num, region, kicker, headline, deck, source, icon)
# Ranked by consequence. Headlines/decks use plain ASCII only.
# All 36 verified as reported by Friday 4 December 2026.
STORIES = [
(1, "ASIA", "LEAD - KOREA", "KIM HEADS HOME",
 "Kim Jong Un returns home on Friday after his first state visit to China, saying the trip took ties to a new stage.",
 "Reuters", "train"),
(2, "ASIA", "INDIA", "A BIGGER HOUSE",
 "Parliament passes all three bills: the Rajya Sabha clears the women's quota amendment 177-65 and the house grows to 850 seats.",
 "Reuters", "parliament"),
(3, "MID EAST", "GAZA", "500 IN 60 DAYS",
 "US Gen. Jeffers says up to 500 peacekeepers will deploy to Gaza within 60 days to disarm Hamas, starting in Rafah.",
 "Reuters", "shield"),
(4, "EUROPE", "UKRAINE", "SPILLOVER WARNING",
 "US Secretary of State Rubio tells NATO the war in Ukraine risks spilling into other countries.",
 "BBC", "megaphone"),
(5, "AFRICA", "SUDAN", "UAE QUITS QUAD",
 "The UAE withdraws from the international group on Sudan, citing differences over how to reach peace.",
 "Reuters", "compass"),
(6, "AFRICA", "HORN", "$2.8BN PLEA",
 "UN chief Guterres appeals for $2.8bn as famine risk grows across the Horn of Africa.",
 "UN", "un"),
(7, "AMERICAS", "USA", "HASAN CLEARED",
 "An appeals court clears the way for the firing-squad execution of Fort Hood gunman Nidal Hasan.",
 "AP", "gavel"),
(8, "AMERICAS", "USA", "PARDON FOR JOE LOUIS",
 "Trump grants a posthumous pardon to boxing great Joe Louis over tax offences.",
 "AP", "flag"),
(9, "ASIA", "TURKEY", "CORUM SHAKES",
 "A magnitude 5.5 quake hits Turkey's Corum province, the disaster agency says.",
 "AFAD", "blast"),
(10, "ASIA", "NEPAL", "FLOOD TOLL 5,366",
 "Nepal declares 3,915 missing people dead from the August floods; the toll now stands at 5,366.",
 "NDRRMA", "wave"),
(11, "EUROPE", "POLAND", "SPY PLANE ROW",
 "Poland intercepts a Russian spy plane for the second time in two days over the Baltic Sea.",
 "Reuters", "plane"),
]

ALSO = [
(12, "MID EAST", "BENNETT'S VETO BID", "Bennett tries to veto coalition talks as MPs turn to ex-military chief Eisenkot.", "Reuters"),
(13, "AMERICAS", "HEGSETH ON EDGE", "Trump asks aides about replacing Defence Secretary Hegseth amid Iran war criticism.", "Report"),
(14, "AMERICAS", "QUANTUM WARNING", "The NSA urges a faster switch to quantum-resistant encryption after an Anthropic find.", "NSA"),
(15, "AMERICAS", "DIANE REHM, 90", "Radio host Diane Rehm says she is dying after a cancer diagnosis.", "AP"),
(16, "EUROPE", "EV BOOM", "German car market: pure EVs outsell hybrids in November.", "Reuters"),
(17, "ASIA", "EV PLAN", "South Korea unveils an EV plan: 2m units a year by 2030, with tax credits.", "Yonhap"),
(18, "ASIA", "$1M QUESTION", "An AI-assisted proof of the Riemann Hypothesis is claimed; the Clay Institute weighs its $1m prize.", "Korea News"),
(19, "EUROPE", "ASYLUM BILL", "Refugee Council: UK asylum rules could cost taxpayers nearly 1bn pounds over 10 years.", "BBC"),
(20, "ASIA", "VALLEY 2040", "Nepal launches Kathmandu Valley Vision 2040 for a cleaner, safer capital.", "Govt"),
(21, "EUROPE", "INDIA TIES", "Sweden's PM Kristersson signals a deeper strategic partnership with India.", "ANI"),
(22, "ASIA", "$350M FOR SCHOOLS", "The ADB approves a $350m education package for Bangladesh.", "ADB"),
(23, "ASIA", "38 DEAD", "At least 38 die in Papua unrest amid independence anniversary protests.", "Reports"),
(24, "AMERICAS", "CRIME MAP", "Drug factions now operate in 423 Amazon municipalities, a study finds.", "Study"),
(25, "EUROPE", "HEAT BILL 112BN", "EU summer weather losses hit 112bn euros, double 2025, a study says.", "Study"),
(26, "AFRICA", "BARROW'S PLEDGE", "Gambia's Barrow pledges a two-term limit if re-elected; the vote is Saturday.", "Reuters"),
(27, "AMERICAS", "WITKOFF UNDER FIRE", "38 US lawmakers call for Witkoff's removal from the Ukraine talks.", "Congress"),
(28, "EUROPE", "BORDER DEADLINE", "Armenia sets a deadline for Russian border guards to leave.", "Reports"),
(29, "ASIA", "GDP 7.9%", "India grows 7.9% in Q2; GST collections up 27% to Rs 2.16 lakh crore in November.", "Govt"),
(30, "ASIA", "SENSEX DIPS", "Sensex closes 263 down at 83,367 ahead of the RBI policy decision.", "BSE"),
(31, "ASIA", "CAT KEY OUT", "CAT 2026 provisional answer key released; objections open on Dec 8.", "IIM Indore"),
(32, "ASIA", "DRDO CHIEF", "Jagannath Nayak takes charge as DRDO chairman.", "DRDO"),
(33, "ASIA", "NAVY SHIELD", "Indian Navy deploys ships to guard shipping in the Western Arabian Sea.", "Navy"),
(34, "ASIA", "CATCH 2.0", "IndiaAI and the National Cancer Grid launch CATCH 2.0 for AI cancer care.", "Govt"),
(35, "WORLD", "GAME 9 TODAY", "Sindarov leads Gukesh 5-3; Game 9 plays today in Geneva.", "FIDE"),
(36, "WORLD", "BOXERS THROUGH", "Four Indian women boxers reach the World Boxing Cup finals in Tashkent.", "Boxing"),
]

NUMBERS = [
("44", "yrs since last NK visit"),
("850", "seats in the new house"),
("177-65", "Rajya Sabha vote"),
("33%", "seats reserved for women"),
("$2.8bn", "UN Horn appeal"),
("500", "peacekeepers in 60 days"),
("5,366", "Nepal flood toll"),
("5.5", "quake that hit Corum"),
("5-3", "Sindarov leads Gukesh"),
("112", "EU heat losses, bn euros"),
]

LEFT_OUT = ("LEFT OUT AS OTHER DAYS' NEWS: Kim in Beijing 1 Dec - "
 "Alaska quake 29 Nov - Mexico quake 30 Nov - Mauritania boat 1 Dec - "
 "UN Lebanon report 3 Dec - El Nino warning 2 Dec - Nobel chair ouster 2 Dec - "
 "Myanmar bus crash 3 Dec - Huang testimony 3 Dec - chess Game 8 3 Dec - "
 "Gaza approval 29 Nov.")

# World map: rough continent polygons on a 1024-wide strip (equirect-ish).
# x = (lon + 180) / 360 * 1000 + 12, y = (90 - lat) / 180 * 130 + 6.
def _mx(lon):
    return int((lon + 180) / 360.0 * 1000 + 12)

def _my(lat):
    return int((90 - lat) / 180.0 * 130 + 6)

CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-75, 58), (-70, 44), (-75, 35), (-80, 26), (-85, 30),
     (-90, 21), (-95, 19), (-100, 16), (-105, 20), (-110, 24), (-117, 33),
     (-125, 40), (-125, 49), (-135, 58), (-150, 60), (-165, 60)],
    # South America
    [(-78, 8), (-72, 11), (-60, 8), (-52, 5), (-42, -5), (-35, -8),
     (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -50),
     (-73, -53), (-72, -40), (-75, -25), (-78, -12), (-80, 0)],
    # Africa
    [(-17, 15), (-15, 27), (-10, 31), (-5, 35), (10, 37), (20, 32),
     (30, 31), (35, 28), (40, 20), (43, 12), (48, 11), (51, 2),
     (40, -10), (35, -20), (30, -30), (20, -35), (15, -28), (12, -18),
     (9, -2), (8, 4), (-8, 5), (-15, 10)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (2, 51), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 59), (30, 60), (28, 71),
     (40, 68), (45, 68), (50, 60), (40, 55), (35, 50), (28, 45),
     (23, 40), (19, 42), (12, 44), (7, 44), (3, 42), (-2, 37)],
    # Asia
    [(45, 68), (60, 69), (70, 72), (90, 75), (110, 76), (130, 72),
     (150, 70), (160, 66), (162, 60), (156, 51), (140, 40), (130, 35),
     (122, 31), (118, 25), (108, 18), (105, 9), (100, 7), (97, 15),
     (92, 21), (88, 22), (80, 13), (75, 8), (70, 20), (60, 25),
     (55, 26), (50, 29), (48, 30), (45, 38), (42, 42), (40, 48),
     (35, 55), (30, 60)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32),
     (137, -35), (140, -38), (146, -39), (150, -37), (153, -27),
     (146, -19), (142, -11), (135, -12), (130, -13), (126, -14),
     (122, -17), (117, -20)],
]

# (story num, lon, lat) pins for the map
PINS = [
    (1, 116.4, 39.9), (2, 75.0, 30.0), (3, 34.5, 31.5), (4, 4.4, 50.8),
    (5, 54.4, 24.5), (6, 38.7, 9.0), (7, -97.8, 31.1), (8, -77.0, 38.9),
    (9, 34.9, 40.5), (10, 88.0, 24.5), (11, 21.0, 52.2), (12, 35.2, 31.8),
]

# Display offsets (px) for pins that would otherwise hide each other:
# Rafah (3), Jerusalem (12) and Corum (9) sit within ~9 px on this map,
# so their numbered circles are nudged apart, with a leader line to the
# true spot. Washington is pin 8 (the Joe Louis pardon, story 8).
PIN_OFFSETS = {3: (-18, 14), 9: (-4, -20), 12: (16, -2)}


# ---------------------------------------------------------------- flat icons
def icon(cv, kind, x, y, s, c):
    """Draw a small flat pictogram of size ~s at (x, y)."""
    u = max(1, s // 24)
    if kind == "train":
        cv.fill(x, y + 8 * u, 22 * u, 10 * u, c)
        cv.fill(x + 2 * u, y + 2 * u, 18 * u, 8 * u, c)
        cv.fill(x + 4 * u, y + 4 * u, 5 * u, 4 * u, SKY)
        cv.fill(x + 13 * u, y + 4 * u, 5 * u, 4 * u, SKY)
        cv.circle(x + 6 * u, y + 19 * u, 2 * u, INK, True)
        cv.circle(x + 16 * u, y + 19 * u, 2 * u, INK, True)
        cv.hline(x, y + 22 * u, 22 * u, INK)
    elif kind == "parliament":
        cv.fill(x + 2 * u, y + 4 * u, 20 * u, 3 * u, c)
        cv.fill(x + 3 * u, y + 7 * u, 3 * u, 10 * u, c)
        cv.fill(x + 10 * u, y + 7 * u, 3 * u, 10 * u, c)
        cv.fill(x + 18 * u, y + 7 * u, 3 * u, 10 * u, c)
        cv.fill(x + 1 * u, y + 17 * u, 22 * u, 3 * u, c)
        cv.poly([(x + 12 * u, y), (x + 2 * u, y + 4 * u),
                 (x + 22 * u, y + 4 * u)], c)
    elif kind == "blast":
        cv.poly([(x + 12 * u, y + 2 * u), (x + 16 * u, y + 8 * u),
                 (x + 22 * u, y + 6 * u), (x + 18 * u, y + 12 * u),
                 (x + 22 * u, y + 18 * u), (x + 14 * u, y + 17 * u),
                 (x + 12 * u, y + 22 * u), (x + 9 * u, y + 16 * u),
                 (x + 2 * u, y + 18 * u), (x + 6 * u, y + 12 * u),
                 (x + 2 * u, y + 7 * u), (x + 8 * u, y + 8 * u)], c)
        cv.circle(x + 12 * u, y + 12 * u, 3 * u, RED, True)
    elif kind == "un":
        cv.fill(x + 8 * u, y, 2 * u, 22 * u, c)
        cv.fill(x + 10 * u, y + 2 * u, 12 * u, 14 * u, NAVY2)
        cv.circle(x + 16 * u, y + 9 * u, 4 * u, WHITE, False)
        cv.hline(x + 13 * u, y + 9 * u, 6 * u, WHITE)
    elif kind == "clinic":
        cv.fill(x + 2 * u, y + 2 * u, 20 * u, 20 * u, WHITE)
        cv.rect(x + 2 * u, y + 2 * u, 20 * u, 20 * u, c)
        cv.fill(x + 10 * u, y + 5 * u, 4 * u, 14 * u, RED)
        cv.fill(x + 5 * u, y + 10 * u, 14 * u, 4 * u, RED)
    elif kind == "church":
        cv.fill(x + 6 * u, y + 8 * u, 12 * u, 14 * u, c)
        cv.poly([(x + 12 * u, y + 2 * u), (x + 4 * u, y + 10 * u),
                 (x + 20 * u, y + 10 * u)], c)
        cv.fill(x + 11 * u, y, 2 * u, 5 * u, GOLD)
        cv.fill(x + 9 * u, y + 1 * u, 6 * u, 2 * u, GOLD)
        cv.fill(x + 10 * u, y + 15 * u, 4 * u, 7 * u, PAPER)
    elif kind == "satellite":
        cv.fill(x + 2 * u, y + 12 * u, 8 * u, 6 * u, NAVY2)
        cv.fill(x + 14 * u, y + 6 * u, 8 * u, 6 * u, NAVY2)
        cv.fill(x + 9 * u, y + 9 * u, 6 * u, 6 * u, c)
        cv.line(x + 10 * u, y + 9 * u, x + 14 * u, y + 5 * u, c)
        cv.line(x + 15 * u, y + 12 * u, x + 19 * u, y + 2 * u, c)
        cv.circle(x + 20 * u, y + 2 * u, 1 * u, RED, True)
    elif kind == "rocket":
        cv.poly([(x + 12 * u, y), (x + 17 * u, y + 10 * u),
                 (x + 16 * u, y + 18 * u), (x + 8 * u, y + 18 * u),
                 (x + 7 * u, y + 10 * u)], c)
        cv.circle(x + 12 * u, y + 8 * u, 2 * u, SKY, True)
        cv.poly([(x + 8 * u, y + 16 * u), (x + 4 * u, y + 22 * u),
                 (x + 8 * u, y + 20 * u)], RED)
        cv.poly([(x + 16 * u, y + 16 * u), (x + 20 * u, y + 22 * u),
                 (x + 16 * u, y + 20 * u)], RED)
        cv.poly([(x + 12 * u, y + 18 * u), (x + 14 * u, y + 23 * u),
                 (x + 10 * u, y + 23 * u)], GOLD)
    elif kind == "compass":
        cv.circle(x + 12 * u, y + 12 * u, 10 * u, c, False)
        cv.poly([(x + 12 * u, y + 4 * u), (x + 15 * u, y + 12 * u),
                 (x + 12 * u, y + 20 * u), (x + 9 * u, y + 12 * u)], RED)
        cv.circle(x + 12 * u, y + 12 * u, 2 * u, INK, True)
    elif kind == "ship":
        cv.poly([(x + 2 * u, y + 14 * u), (x + 22 * u, y + 14 * u),
                 (x + 18 * u, y + 20 * u), (x + 6 * u, y + 20 * u)], c)
        cv.fill(x + 11 * u, y + 2 * u, 2 * u, 12 * u, c)
        cv.poly([(x + 13 * u, y + 3 * u), (x + 13 * u, y + 10 * u),
                 (x + 20 * u, y + 10 * u)], RED)
    elif kind == "megaphone":
        cv.poly([(x + 2 * u, y + 10 * u), (x + 10 * u, y + 7 * u),
                 (x + 10 * u, y + 17 * u), (x + 2 * u, y + 14 * u)], c)
        cv.poly([(x + 10 * u, y + 7 * u), (x + 20 * u, y + 3 * u),
                 (x + 20 * u, y + 21 * u), (x + 10 * u, y + 17 * u)], RED)
        cv.fill(x + 4 * u, y + 14 * u, 5 * u, 6 * u, INK)
    elif kind == "flag":
        cv.fill(x + 4 * u, y, 2 * u, 22 * u, INK)
        cv.poly([(x + 6 * u, y + 1 * u), (x + 21 * u, y + 4 * u),
                 (x + 6 * u, y + 9 * u)], c)
        cv.circle(x + 12 * u, y + 4 * u, 1 * u, WHITE, True)
    elif kind == "gavel":
        cv.fill(x + 3 * u, y + 14 * u, 16 * u, 3 * u, c)
        cv.fill(x + 9 * u, y + 17 * u, 4 * u, 5 * u, c)
        cv.fill(x + 2 * u, y + 2 * u, 6 * u, 6 * u, c)
        cv.fill(x + 14 * u, y + 6 * u, 6 * u, 6 * u, c)
        cv.line(x + 7 * u, y + 7 * u, x + 15 * u, y + 11 * u, c)
    elif kind == "wave":
        cv.hline(x + 2 * u, y + 5 * u, 20 * u, c)
        cv.hline(x + 2 * u, y + 11 * u, 20 * u, c)
        cv.hline(x + 2 * u, y + 17 * u, 20 * u, c)
        cv.fill(x + 2 * u, y + 3 * u, 4 * u, 2 * u, c)
        cv.fill(x + 18 * u, y + 9 * u, 4 * u, 2 * u, c)
        cv.fill(x + 2 * u, y + 15 * u, 4 * u, 2 * u, c)
    elif kind == "shield":
        cv.poly([(x + 4 * u, y + 2 * u), (x + 20 * u, y + 2 * u),
                 (x + 20 * u, y + 12 * u), (x + 12 * u, y + 22 * u),
                 (x + 4 * u, y + 12 * u)], c)
        cv.fill(x + 10 * u, y + 6 * u, 4 * u, 8 * u, WHITE)
        cv.fill(x + 8 * u, y + 8 * u, 8 * u, 4 * u, WHITE)
    elif kind == "plane":
        cv.fill(x + 2 * u, y + 10 * u, 20 * u, 4 * u, c)
        cv.poly([(x + 8 * u, y + 6 * u), (x + 14 * u, y + 6 * u),
                 (x + 12 * u, y + 14 * u), (x + 10 * u, y + 14 * u)], c)
        cv.poly([(x + 16 * u, y + 12 * u), (x + 22 * u, y + 16 * u),
                 (x + 16 * u, y + 16 * u)], c)
        cv.fill(x + 4 * u, y + 14 * u, 2 * u, 6 * u, c)
        cv.fill(x + 18 * u, y + 4 * u, 2 * u, 6 * u, c)

# ---------------------------------------------------------------- layout
VARIANT = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ("A", "B") else "A"

REGION_COLORS = {"ASIA": RED, "AMERICAS": NAVY2, "MID EAST": GOLD,
                 "EUROPE": TEAL, "AFRICA": (120, 70, 30), "WORLD": GREY}
REGION_COUNTS = [("ASIA", 15), ("AMERICAS", 7), ("MID EAST", 2),
                 ("EUROPE", 7), ("AFRICA", 3), ("WORLD", 2)]


def num_chip(cv, n, x, y, s=18):
    cv.fill(x, y, s, s, RED)
    t = str(n)
    cv.text(t, x + s // 2, y + (s - 7) // 2, 1, WHITE, align="c")


def draw_train_scene(cv, x, y, w, h):
    """Lead illustration: Kim's armoured train crossing a bridge at dawn."""
    cv.fill(x, y, w, h, SKY)
    cv.circle(x + w - 40, y + 22, 16, GOLD, True)
    cv.poly([(x, y + h), (x + 60, y + 30), (x + 140, y + 55),
             (x + 220, y + 35), (x + 300, y + h)], LAND)
    cv.fill(x, y + h - 14, w, 4, (90, 70, 50))
    cv.fill(x, y + h - 10, w, 10, (60, 55, 50))
    # train: engine + 3 cars, red with gold stripe, windows lit
    ty = y + h - 42
    for i in range(4):
        cx = x + 18 + i * 62
        cv.fill(cx, ty, 56, 26, RED)
        cv.fill(cx, ty + 18, 56, 4, GOLD)
        for wx in (6, 22, 38):
            cv.fill(cx + wx, ty + 5, 10, 9, CREAM)
    cv.fill(x + 18, ty - 8, 20, 8, RED)
    cv.fill(x + 18, ty - 8, 20, 3, GOLD)
    # flags on the engine: China red, North Korea blue-white-red
    cv.fill(x + 24, ty - 26, 2, 18, INK)
    cv.fill(x + 26, ty - 26, 16, 10, RED)
    for sx, sy in ((29, -23), (33, -23), (37, -23), (30, -20), (35, -20)):
        cv.px(x + sx, ty + sy, GOLD)
    cv.fill(x + 46, ty - 26, 2, 18, INK)
    cv.fill(x + 48, ty - 26, 16, 10, NAVY2)
    cv.fill(x + 48, ty - 23, 16, 4, WHITE)
    cv.fill(x + 48, ty - 19, 16, 3, RED)


def draw_globe(cv, x, y, r):
    cv.circle(x, y, r, NAVY2, False)
    cv.circle(x, y, r, SKY, True)
    cv.poly([(x - r + 3, y - 2), (x - 4, y - r + 4), (x + 2, y - r + 6),
             (x + 6, y - 6), (x + 2, y + 2), (x - 6, y + 4)], LAND)
    cv.poly([(x + 2, y + 4), (x + 8, y + 2), (x + r - 3, y + 8),
             (x + 6, y + r - 4), (x - 2, y + 8)], LAND)
    cv.circle(x, y, r, NAVY2, False)


def draw_map(cv, x, y, w, h):
    cv.fill(x, y, w, h, SEA)
    def mx(lon):
        return int(x + (lon + 180) / 360.0 * w)
    def my(lat):
        return int(y + (90 - lat) / 180.0 * h)
    for cont in CONTINENTS:
        cv.poly([(mx(lon), my(lat)) for lon, lat in cont], LAND)
    cv.rect(x, y, w, h, INK)
    for n, lon, lat in PINS:
        px_, py_ = mx(lon), my(lat)
        dx, dy = PIN_OFFSETS.get(n, (0, 0))
        if dx or dy:
            cv.circle(px_, py_, 2, RED, True)
            cv.line(px_, py_, px_ + dx, py_ + dy, RED)
            px_ += dx
            py_ += dy
        cv.circle(px_, py_, 10, RED, True)
        cv.circle(px_, py_, 10, WHITE, False)
        cv.text(str(n), px_, py_ - 3, 1, WHITE, align="c")


PIN_PLACES = [
    (1, "Beijing: Kim heads home"), (2, "New Delhi: bigger house"),
    (3, "Rafah: 500 in 60 days"), (4, "Brussels: spillover warning"),
    (5, "Abu Dhabi: UAE quits Quad"), (6, "Addis Ababa: $2.8bn plea"),
    (7, "Fort Hood: Hasan cleared"), (8, "Washington: pardon"),
    (9, "Corum: quake 5.5"), (10, "Kathmandu: flood toll"),
    (11, "Warsaw: spy plane row"), (12, "Jerusalem: veto bid"),
]


def draw_map_legend(cv, x, y, w, h):
    cv.fill(x, y, w, h, CREAM)
    cv.rect(x, y, w, h, LGREY)
    cv.text("PIN KEY", x + 8, y + 6, 1, RED)
    for i, (n, label) in enumerate(PIN_PLACES):
        yy = y + 20 + i * 13
        cv.fill(x + 8, yy, 14, 12, RED)
        cv.text(str(n), x + 15, yy + 2, 1, WHITE, align="c")
        cv.text(label, x + 26, yy + 2, 1, INK)


def draw_mid_cell(cv, st, x, y, w, h):
    n, region, kicker, head, deck, src, ic = st
    cv.fill(x, y, w, h, CREAM)
    cv.rect(x, y, w, h, LGREY)
    num_chip(cv, n, x + 6, y + 6)
    cv.text(kicker, x + 30, y + 9, 1, REGION_COLORS[region])
    icon(cv, ic, x + w - 30, y + 6, 24, REGION_COLORS[region])
    yy = y + 30
    for ln in wrap(head, 2, w - 12):
        cv.text(ln, x + 6, yy, 2, INK)
        yy += 16
    yy += 2
    for ln in wrap(deck, 1, w - 12):
        cv.text(ln, x + 6, yy, 1, INK)
        yy += 9
    cv.text("Source: " + src, x + 6, y + h - 14, 1, GREY)


def draw_lead(cv):
    # masthead
    cv.fill(0, 0, W, 56, NAVY)
    cv.text("THE WORLD IN ONE DAY", 16, 14, 4, WHITE)
    cv.text("FRIDAY", 1012, 10, 2, GOLD, align="r")
    cv.text("4 DECEMBER 2026", 1012, 30, 2, WHITE, align="r")
    draw_globe(cv, 660, 28, 16)
    # sub-band
    cv.fill(0, 56, W, 26, GOLD)
    cv.text("36 DATE-CHECKED STORIES  |  13 DRAWN  |  RANKED BY CONSEQUENCE  |  DAY 338 OF 2026",
            16, 64, 1, INK)
    cv.text("No. 338", 1012, 64, 1, INK, align="r")
    if VARIANT == "A":
        # lead story 1, left; stories 2-3 stacked right
        s1 = STORIES[0]
        cv.fill(12, 82, 648, 214, CREAM)
        cv.rect(12, 82, 648, 214, LGREY)
        num_chip(cv, 1, 20, 90, 20)
        cv.text("LEAD - KOREA", 48, 95, 1, RED)
        cv.text("KIM HEADS HOME", 20, 112, 4, INK)
        cv.para(s1[4], 20, 150, 2, INK, 620)
        cv.text("Source: " + s1[5], 20, 288, 1, GREY)
        draw_train_scene(cv, 20, 204, 632, 80)
        for i, st in enumerate(STORIES[1:3]):
            n, region, kicker, head, deck, src, ic = st
            bx, by = 672, 82 + i * 109
            cv.fill(bx, by, 340, 103, CREAM)
            cv.rect(bx, by, 340, 103, LGREY)
            num_chip(cv, n, bx + 6, by + 6)
            cv.text(kicker, bx + 30, by + 9, 1, REGION_COLORS[region])
            icon(cv, ic, bx + 306, by + 6, 24, REGION_COLORS[region])
            cv.text(head, bx + 6, by + 30, 2, INK)
            yy = cv.para(deck, bx + 6, by + 50, 1, INK, 328)
            cv.text("Source: " + src, bx + 6, by + 103 - 12, 1, GREY)
        grid_stories = STORIES[3:11]
        also = ALSO
    else:
        # B: stories 1 and 2 as two big columns; story 3 joins the grid
        s1, s2 = STORIES[0], STORIES[1]
        cv.fill(12, 82, 494, 214, CREAM)
        cv.rect(12, 82, 494, 214, LGREY)
        num_chip(cv, 1, 20, 90, 20)
        cv.text("LEAD - KOREA", 48, 95, 1, RED)
        cv.text("KIM HEADS HOME", 20, 112, 4, INK)
        cv.para("Kim Jong Un returns home on Friday after his first state visit to China.",
                20, 148, 2, INK, 466)
        cv.text("Source: " + s1[5], 20, 288, 1, GREY)
        cv.fill(518, 82, 494, 214, CREAM)
        cv.rect(518, 82, 494, 214, LGREY)
        num_chip(cv, 2, 526, 90, 20)
        cv.text("INDIA", 554, 95, 1, RED)
        cv.text("A BIGGER HOUSE", 526, 112, 4, INK)
        cv.para("Parliament passes all three bills: the Rajya Sabha clears the women's quota amendment 177-65.",
                526, 148, 2, INK, 466)
        cv.text("Source: " + s2[5], 526, 288, 1, GREY)
        draw_train_scene(cv, 20, 208, 478, 80)
        icon(cv, "parliament", 930, 232, 56, NAVY2)
        grid_stories = STORIES[2:10]
        also = [(11, "EUROPE", "SPY PLANE ROW",
                 "Poland intercepts a Russian spy plane for the second time in two days over the Baltic Sea.",
                 "Reuters")] + list(ALSO)
    return grid_stories, also


def build():
    cv = Canvas(W, H, PAPER)
    grid_stories, also = draw_lead(cv)
    # map strip + pin key
    cv.text("WHERE IT HAPPENED - 12 PLACES, 12 STORIES", 12, 302, 1, NAVY)
    cv.text("Pins are numbered to match the stories", 1012, 302, 1, GREY, align="r")
    draw_map(cv, 12, 318, 700, 174)
    draw_map_legend(cv, 724, 318, 288, 174)
    # mid grid: 4 cols x 2 rows
    gx, gy = 12, 496
    cw, ch, gap = 244, 118, 8
    for i, st in enumerate(grid_stories):
        x = gx + (i % 4) * (cw + gap)
        y = gy + (i // 4) * (ch + gap)
        draw_mid_cell(cv, st, x, y, cw, ch)
    # ALSO list
    ay = 744
    cv.fill(12, ay, 1000, 2, RED)
    cv.text("ALSO ON 4 DECEMBER", 12, ay + 8, 2, RED)
    cv.text("every story below was reported by 4 December 2026",
            1012, ay + 10, 1, GREY, align="r")
    rows = 9
    for col in range(3):
        chunk = also[col * rows:(col + 1) * rows]
        for j, (n, region, head, deck, src) in enumerate(chunk):
            x = 12 + col * 336
            y = ay + 28 + j * 17
            cv.text(str(n), x, y, 1, RED)
            cv.text(head, x + 20, y, 1, INK)
            cv.text("(" + src + ")", x + 20 + text_w(head, 1) + 4, y, 1, GREY)
    # numbers strip
    ny = 918
    cv.fill(0, ny, W, 54, NAVY)
    cv.text("THE DAY IN NUMBERS", 16, ny + 6, 1, GOLD)
    for i, (val, lab) in enumerate(NUMBERS):
        x = 16 + (i % 5) * 200
        y = ny + 18 + (i // 5) * 21
        cv.text(val, x, y, 2, WHITE)
        cv.text(lab, x + text_w(val, 2) + 8, y + 3, 1, (200, 210, 225))
    # region bar
    ry = 975
    cv.text("STORIES BY REGION:", 16, ry, 1, INK)
    rx = 16 + text_w("STORIES BY REGION:  ", 1)
    for name, cnt in REGION_COUNTS:
        cv.fill(rx, ry + 1, 8, 8, REGION_COLORS[name])
        cv.text(name + " " + str(cnt), rx + 12, ry, 1, INK)
        rx += 12 + text_w(name + " " + str(cnt) + "   ", 1)
    # footer: date check + left out
    fy = 984
    cv.fill(12, fy - 4, 1000, 1, LGREY)
    cv.text("DATE CHECK: Every story on this page was reported by Friday 4 December 2026; the lead is datelined 4 Dec.",
            12, fy + 2, 1, INK)
    cv.text("Sources: Reuters, BBC, AP, AFP, ANI, FIDE, UN, national authorities.",
            12, fy + 12, 1, GREY)
    yy = fy + 22
    for ln in wrap(LEFT_OUT, 1, 1000):
        cv.text(ln, 12, yy, 1, RED)
        yy += 9
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = build().png_bytes()
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (path, len(data)))
    if len(data) > 1048576:
        print("OVER 1 MiB!", file=sys.stderr)


if __name__ == "__main__":
    main()
