#!/usr/bin/env python3
"""news-image-20261205: draws the 5 December 2026 world news front page.

Stdlib only. No network, no external files, no timestamps, no randomness.
Writes /output/entry.png when /output exists, else entry.png beside the script.
Deterministic: PNG encoded by hand (zlib level 9, filter 0, fixed chunks).
"""
import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 232)
PANEL = (255, 253, 247)
INK = (26, 26, 26)
GREY = (110, 105, 95)
RED = (157, 43, 30)
DARKRED = (120, 28, 18)
BLUE = (42, 90, 138)
SKY = (191, 217, 232)
SEA = (42, 106, 154)
GOLD = (201, 162, 39)
GREEN = (46, 110, 62)
TAN = (216, 201, 163)
LAND = (216, 201, 163)
OCEAN = (186, 214, 230)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
ORANGE = (214, 106, 24)
LIGHTGREY = (210, 205, 192)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 chars, '#' = on, '.' = off.
def _g(*rows):
    return rows

FONT = {
    'A': _g(".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': _g("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': _g(".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."),
    'D': _g("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': _g("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': _g("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': _g(".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"),
    'H': _g("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': _g(".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': _g("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': _g("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': _g("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': _g("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': _g("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    'O': _g(".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': _g("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': _g(".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': _g("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': _g(".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': _g("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': _g("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': _g("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': _g("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': _g("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': _g("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': _g("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': _g(".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': _g("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': _g(".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"),
    '3': _g("#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."),
    '4': _g("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': _g("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': _g("..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."),
    '7': _g("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    '8': _g(".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': _g(".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."),
    ' ': _g(".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': _g(".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': _g(".....", ".....", ".....", ".....", ".##..", "..#..", ".#..."),
    ':': _g(".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': _g(".....", ".##..", ".##..", ".....", ".##..", "..#..", ".#..."),
    '!': _g("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': _g(".###.", "#...#", "....#", "..##.", "..#..", ".....", "..#.."),
    "'": _g("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': _g(".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '-': _g(".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    '(': _g("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': _g(".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': _g("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    '%': _g("##..#", "##.#.", "....#", "...#.", "..#..", "#.#.#", "#.###"),
    '$': _g("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '&': _g(".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    '+': _g(".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '=': _g(".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '*': _g(".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."),
    '#': _g(".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '_': _g(".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    '<': _g("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    '>': _g(".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
    '@': _g(".###.", "#...#", "#.###", "#.#.#", "#.##.", "#....", ".###."),
    '[': _g(".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    ']': _g(".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    # middle dot (separator)
    '\u00b7': _g(".....", ".....", ".....", ".##..", ".##..", ".....", "....."),
    # em dash
    '\u2014': _g(".....", ".....", ".....", "#####", ".....", ".....", "....."),
}

TEXTBOXES = []   # (x0, y0, x1, y1, label) — every rendered text box, for overlap checks
VIOLATIONS = []  # strings describing layout/drawing violations
CHECKS = [0]     # count of self-checks run


def check(cond, msg):
    CHECKS[0] += 1
    if not cond:
        raise SystemExit("SELF-CHECK FAILED: " + msg)


def text_width(s, scale=1):
    s = s.upper()  # the embedded font is uppercase-only
    w = 0
    for ch in s:
        if ch not in FONT:
            raise SystemExit("SELF-CHECK FAILED: missing glyph for %r" % ch)
        w += 6 * scale
    return w - scale if s else 0


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)
        for i in range(w * h):
            self.buf[i * 3] = bg[0]
            self.buf[i * 3 + 1] = bg[1]
            self.buf[i * 3 + 2] = bg[2]
        self.clip = (0, 0, w, h)

    def set_clip(self, x0, y0, x1, y1):
        self.clip = (x0, y0, x1, y1)

    def clear_clip(self):
        self.clip = (0, 0, self.w, self.h)

    def _in_clip(self, x, y):
        cx0, cy0, cx1, cy1 = self.clip
        return cx0 <= x < cx1 and cy0 <= y < cy1

    def px(self, x, y, color):
        if not (0 <= x < self.w and 0 <= y < self.h):
            VIOLATIONS.append("pixel outside canvas at (%d,%d)" % (x, y))
            return
        if not self._in_clip(x, y):
            VIOLATIONS.append("pixel outside clip at (%d,%d)" % (x, y))
            return
        i = (y * self.w + x) * 3
        self.buf[i] = color[0]
        self.buf[i + 1] = color[1]
        self.buf[i + 2] = color[2]

    def hline(self, x0, x1, y, color):
        if x1 < x0:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color)

    def vline(self, x, y0, y1, color):
        if y1 < y0:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            self.hline(x, x + w - 1, yy, color)

    def frame(self, x, y, w, h, color, t=1):
        for k in range(t):
            self.hline(x + k, x + w - 1 - k, y + k, color)
            self.hline(x + k, x + w - 1 - k, y + h - 1 - k, color)
            self.vline(x + k, y + k, y + h - 1 - k, color)
            self.vline(x + w - 1 - k, y + k, y + h - 1 - k, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.hline(cx - dx, cx + dx, cy + dy, color)

    def ring(self, cx, cy, r, color):
        for a in range(0, 360, 3):
            t = math.radians(a)
            self.px(cx + int(r * math.cos(t)), cy + int(r * math.sin(t)), color)

    def poly(self, pts, color):
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.hline(int(xs[i]), int(xs[i + 1]), y, color)

    def tri(self, ax, ay, bx, by, cx, cy, color):
        self.poly([(ax, ay), (bx, by), (cx, cy)], color)


# ---------------------------------------------------------------- text
def draw_text(c, x, y, s, scale, color, bold=False, label=""):
    s = s.upper()  # the embedded font is uppercase-only
    for ch in s:
        if ch not in FONT:
            raise SystemExit("SELF-CHECK FAILED: missing glyph for %r" % ch)
    w = text_width(s, scale) + (1 if bold else 0)
    TEXTBOXES.append((x, y, x + w, y + 7 * scale, label or s[:20]))
    cx = x
    for ch in s:
        g = FONT[ch]
        for r in range(7):
            row = g[r]
            for cc in range(5):
                if row[cc] == '#':
                    for dy in range(scale):
                        for dx in range(scale):
                            c.px(cx + cc * scale + dx, y + r * scale + dy, color)
                            if bold:
                                c.px(cx + cc * scale + dx + 1, y + r * scale + dy, color)
        cx += 6 * scale
    return w


def wrap_text(s, max_w, scale=1):
    words = s.split(' ')
    lines = []
    cur = ''
    for wd in words:
        trial = wd if not cur else cur + ' ' + wd
        if text_width(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            if text_width(wd, scale) > max_w:
                raise SystemExit("SELF-CHECK FAILED: single word too wide: %r" % wd)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(c, x, y, s, max_w, max_lines, line_h, scale, color, label):
    lines = wrap_text(s, max_w, scale)
    check(len(lines) <= max_lines,
          "text overflow: %s needs %d lines, max %d: %r" % (label, len(lines), max_lines, s[:60]))
    for i, ln in enumerate(lines):
        draw_text(c, x, y + i * line_h, ln, scale, color, label="%s L%d" % (label, i))
    return len(lines)


# ---------------------------------------------------------------- content
# All facts, figures, quotes and places are from the verified 5 Dec 2026
# news file. Nothing invented. REPORTED marks single-party claims.
LEAD = {
    "num": 1, "kicker": "LEAD \u00b7 STRAIT OF HORMUZ",
    "headline": ["IRAN CLAIMS US JET", "DOWNED BY FRIENDLY FIRE"],
    "body": ("Iran's military command says, citing air-defence data, the US F-16 that crashed "
             "near the Strait of Hormuz on Friday was shot down by a missile from another US "
             "F-16. The US says the cause is under investigation and the pilot, rescued by a "
             "drone boat, is in good condition. On Saturday two more tankers are hit off the "
             "UAE coast, one near Fujairah and one near Dibba; crews safe."),
    "footer": "PILOT RESCUED BY DRONE BOAT \u00b7 IN GOOD CONDITION",
    "pin": (56.5, 26.5), "badge": (14, -18),
}

MAIN = [
    {"num": 2, "kicker": "SAUDI ARABIA",
     "headline": "SAUDI COALITION HITS BACK AT HOUTHIS",
     "body": ("The Saudi-led coalition launches a 'decisive military response' after a Houthi "
              "missile and a drone aimed at Riyadh are intercepted. A missile hits a pier at "
              "Farasan port, limited damage, no injuries; an attack on a power station is "
              "thwarted. The Houthis threaten the Al Faisaliah Tower and Aramco HQ and warn "
              "airlines Saudi airspace is unsafe."),
     "pin": (46.7, 24.6), "badge": (-34, -16)},
    {"num": 3, "kicker": "PAKISTAN \u00b7 BALOCHISTAN",
     "headline": "MILITANTS STORM GOLD MINE, HOSTAGES SEIZED",
     "body": ("Separatist militants storm Barrick's Reko Diq project in Balochistan, killing "
              "five (a security officer, four civilians) and wounding 14. About 30 workers "
              "are taken hostage, incl. at least two Australians; 950+ are rescued as forces "
              "clear most of the camp. Freeing about two dozen hostages is still under way. "
              "The Balochistan Liberation Front claims responsibility."),
     "pin": (62.0, 29.0), "badge": (16, 10)},
    {"num": 4, "kicker": "CHINA \u00b7 FUJIAN",
     "headline": "TUNNEL FIRE KILLS 26, MOST ON A BUS",
     "body": ("A heavy semi-trailer truck catches fire in the Jikeng tunnel on the "
              "Shenyang-Haikou expressway in Fujian province late on Friday, trapping "
              "vehicles. 26 people are killed, most of them passengers on a bus behind the "
              "truck. The driver is taken into custody."),
     "footer": "26 KILLED \u00b7 DRIVER TAKEN INTO CUSTODY",
     "pin": (118.0, 26.0), "badge": (14, 10)},
    {"num": 5, "kicker": "UKRAINE \u00b7 ZAPORIZHZHIA",
     "headline": "DRONE HITS PEOPLE AT CHRISTMAS TREE",
     "body": ("A Russian drone strikes people gathered around a new Christmas tree on "
              "Artists' Square in central Zaporizhzhia, injuring five, including a "
              "two-year-old girl and her baby brother under one. President Zelenskyy calls "
              "it a deliberate strike on children. A separate strike on the Shevchenkivskyi "
              "district kills four and partly destroys two residential buildings."),
     "pin": (35.2, 47.8), "badge": (12, -18)},
    {"num": 6, "kicker": "UNITED STATES \u00b7 FORT HOOD",
     "headline": "HASAN EXECUTED BY FIRING SQUAD",
     "body": ("The US Army executes former Army major Nidal Hasan, 56, by firing squad at "
              "Fort Hood, Texas, for killing 13 in the 2009 shooting there; he is pronounced "
              "dead at 1:17 p.m. CST. It is the first US military execution in 65 years and "
              "the first by firing squad since World War II. The Supreme Court rejects a "
              "second last-minute bid to stop it on Saturday."),
     "pin": (-97.8, 31.1), "badge": (12, -16)},
    {"num": 7, "kicker": "QATAR \u00b7 DOHA",
     "headline": "MI6: 600,000+ RUSSIAN TROOPS KILLED",
     "body": ("MI6 chief Blaise Metreweli tells the Doha Forum that Russia has suffered more "
              "than 1.6 million casualties in Ukraine, including over 600,000 killed, with "
              "50,000 killed or wounded every month, and has taken just over 0.3% of "
              "Ukrainian territory in 2026. She also warns of 'increased cognitive warfare' "
              "as Russia scales up AI-driven disinformation."),
     "pin": (51.5, 25.3), "badge": (8, 12)},
    {"num": 8, "kicker": "MARKETS \u00b7 NEW YORK",
     "headline": "BITCOIN CRASHES BELOW $50,000",
     "body": ("Bitcoin slides to about $43,200 on Saturday, down about 12% on the day and "
              "below $50,000, after US stocks fell on Friday, Dow 50,761, -0.8%; S&P 7,297, "
              "-1.5%; Nasdaq 24,187, -2.4%, led by Nvidia, down 7.8% after it delayed its "
              "quarterly filing; gold rises to about $3,795 and the VIX jumps 17.4% to 21.67."),
     "pin": (-74.0, 40.7), "badge": (12, -14)},
    {"num": 9, "kicker": "SPACE \u00b7 TIANWEN-2",
     "headline": "CHINA SAMPLES AN ASTEROID, A FIRST",
     "body": ("China's Tianwen-2 spacecraft collects its first samples from the near-Earth "
              "asteroid Kamo'oalewa (2016 HO3) at 03:59 UTC, hovering 30 metres above the "
              "tiny spinning body. China becomes the third country to collect asteroid "
              "samples, after Japan and the United States. The samples are due back on Earth "
              "in late 2027."),
     "pin": (116.4, 39.9), "badge": (-30, -16)},
    {"num": 10, "kicker": "CONGO \u00b7 GOMA",
     "headline": "A YEAR AFTER THE DEAL, FIGHTING RAGES",
     "body": ("A year after Congo and Rwanda signed the Washington Accords, Rwanda-backed "
              "rebels advance on Uvira in South Kivu, thousands of Congolese flee to Burundi, "
              "and US senators mark the anniversary saying neither side has kept its "
              "commitments."),
     "footer": "THOUSANDS FLEE TO BURUNDI",
     "pin": (29.2, -1.7), "badge": (12, 6)},
    {"num": 11, "kicker": "GAZA",
     "headline": "FLOODS SWAMP THE TENT CAMPS",
     "body": ("Heavy winter rain floods displacement camps across Gaza; officials say more "
              "than 103,000 tents have been flooded or damaged, affecting over 220,000 "
              "people, and the WHO warns of a meningitis outbreak, with 570 cases since "
              "mid-October. About 1.4 million displaced Palestinians live in tents."),
     "pin": (34.5, 31.5), "badge": (-36, -2)},
    {"num": 12, "kicker": "GAMBIA \u00b7 BANJUL",
     "headline": "VOTERS CHOOSE A PRESIDENT",
     "body": ("Gambians vote for president as incumbent Adama Barrow seeks a third term amid "
              "concerns over prices, jobs and migration; results are not yet known."),
     "footer": "BARROW SEEKS A THIRD TERM \u00b7 RESULTS NOT YET KNOWN",
     "pin": (-16.6, 13.5), "badge": (12, -16)},
    {"num": 13, "kicker": "NATO \u00b7 BRUSSELS",
     "headline": "US TO EUROPE: CARRY MORE OF THE LOAD",
     "body": ("The United States demands Europe take on a greater share of NATO's "
              "conventional defence capabilities by 2027, including intelligence and "
              "missiles, and NATO's commander says the Alliance must be ready to answer "
              "growing hybrid threats."),
     "footer": "EUROPE TO TAKE GREATER SHARE BY 2027",
     "pin": (4.35, 50.85), "badge": (12, -14)},
]

ALSO = [
    "IRAN NAVY HOLDS 2-DAY DRILLS, FIRES MISSILES",
    "AOUN: ISRAEL TALKS IRREVERSIBLE, HEZBOLLAH OBJECTS",
    "SWEDEN ENDS AID TO 5 STATES TO BACK UKRAINE",
    "POLAND FAILS TO OVERTURN CRYPTO VETO",
    "REPORTED: EXILES IN MOSCOW FUND RIVAL FORCES",
    "UKRAINE, POLAND DETAIN 42 IN SABOTAGE PROBE",
    "REPORTED: EU DEFENCE LOAN, US ARMS SALE FOR UKRAINE",
    "ESTONIA MAY CURB RUSSIAN SHIPS IN GULF OF FINLAND",
    "29 CIVILIANS RETURN TO UKRAINE FROM RUSSIA",
    "HEZBOLLAH'S QASSEM ANNOUNCES MORE PROTESTS",
    "BETHLEHEM PREPARES FOR CHRISTMAS",
    "REPORTED: SYRIA STUDIES REBUILDING RAILWAY",
    "OBJECTS THROWN AT MACHADO CONVOY IN VENEZUELA",
    "BRAZIL COURT WEIGHS LAW AFFECTING BOLSONARO",
    "80+ MEXICAN MEN LURED INTO RUSSIAN ARMY",
    "ARGENTINA TO SANCTION ISRAELI FUNDS",
    "NZ RECOUNT CONFIRMS LABOUR WIN",
    "GERMANY'S AFD SEEKS FIRST STATE PREMIER",
    "FRANCE TO HALVE RUSSIAN TOURIST VISAS IN 2027",
    "GREECE PROBES CYBERATTACK ON GOVERNMENT",
    "CHINESE NATIONAL INDICTED IN US SPY CASE",
    "MANGIONE ASKS FOR 25-YEAR SENTENCE CAP",
    "CARNEY TO RECEIVE CHARLEMAGNE PRIZE",
]

DATECHECK = [
    "BOLTON JAILED 6 MONTHS (4 DEC)",
    "TRUMP NAMES WALTZ PRESS SECRETARY (4 DEC)",
    "LAGARDE OFFERED WEF CHAIR (4 DEC)",
    "TRUMP URGES $1.5TN DEFENCE BUDGET (4 DEC)",
    "POPE REMOVES TWO PATRIARCHS (4 DEC)",
    "ICE AGENT SHOOTS MAN IN TEXAS (4 DEC)",
    "US PAYROLLS -6,000, JOBLESS 4.0% (4 DEC)",
    "COGNITION RAISES $3BN AT $78BN (3 DEC)",
    "GENERIC HIV JAB IN ZAMBIA, $40/YR (25 NOV)",
    "GERMANY MILITARY SERVICE LAW (5 DEC 2025)",
    "S. KOREA NUCLEAR SUB APPROVAL (OCT 2025)",
    "ETHIOPIA CONSTITUTION VOTE (4 DEC)",
]

NUMBERS = ("BITCOIN $43,200 -12% \u00b7GOLD $3,795 +2.7% \u00b7BRENT $90.94 -2.1% \u00b7"
           "WTI $83.17 -1.4% \u00b7DOW 50,761 -0.8% \u00b7S&P 7,297 -1.5% \u00b7"
           "NASDAQ 24,187 -2.4% \u00b7NVIDIA -7.8% \u00b7VIX 21.67 +17.4%")

SOURCES = ("SOURCES: REUTERS \u00b7 AP \u00b7 AFP \u00b7 BBC \u00b7 AL JAZEERA \u00b7 BLOOMBERG \u00b7 "
           "THE HINDU \u00b7 SPACENEWS \u00b7 KYIV POST \u00b7 ARAB NEWS \u00b7 GULF NEWS \u00b7 "
           "BARRON'S \u00b7 FINNHUB \u2014 VERIFIED 5 DEC 2026")

# Simplified world map outlines (lon, lat), drawn flat.
MAP_LAND = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-80, 62),
     (-76, 58), (-70, 45), (-75, 38), (-80, 32), (-81, 26), (-90, 21), (-97, 16),
     (-94, 17), (-105, 20), (-112, 28), (-120, 34), (-125, 40), (-125, 48),
     (-135, 58), (-155, 58), (-165, 60), (-168, 66)],                     # N America
    [(-55, 60), (-45, 60), (-40, 64), (-32, 68), (-25, 70), (-30, 74), (-45, 76),
     (-58, 76), (-60, 70), (-55, 60)],                                     # Greenland
    [(-80, 10), (-77, 4), (-80, -3), (-81, -6), (-70, -18), (-70, -25), (-65, -35),
     (-70, -50), (-65, -55), (-60, -45), (-55, -35), (-48, -28), (-40, -20),
     (-35, -8), (-45, -2), (-52, 4), (-60, 8), (-70, 11), (-80, 10)],      # S America
    [(-6, 35), (10, 37), (20, 32), (30, 31), (35, 28), (43, 12), (51, 11), (48, 0),
     (40, -10), (35, -20), (32, -29), (25, -34), (18, -35), (12, -18), (9, -1),
     (9, 4), (-8, 4), (-15, 11), (-17, 15), (-16, 20), (-10, 31), (-6, 35)],  # Africa
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (3, 53), (8, 57), (10, 59), (5, 60),
     (5, 62), (12, 65), (18, 69), (25, 71), (30, 70), (35, 66), (40, 68), (45, 66),
     (40, 60), (35, 55), (30, 50), (28, 45), (23, 40), (20, 40), (15, 44), (10, 44),
     (5, 43), (0, 40), (-5, 36), (-10, 36)],                               # Europe
    [(30, 70), (40, 68), (55, 68), (70, 72), (90, 75), (110, 76), (130, 72),
     (150, 70), (170, 66), (178, 65), (170, 60), (162, 56), (158, 52), (150, 60),
     (142, 55), (140, 45), (135, 40), (130, 35), (127, 35), (122, 30), (120, 25),
     (110, 20), (108, 12), (105, 8), (100, 8), (98, 12), (95, 16), (90, 22),
     (85, 20), (80, 15), (77, 8), (75, 12), (72, 20), (68, 23), (62, 25), (58, 26),
     (55, 27), (50, 26), (48, 29), (45, 30), (40, 30), (36, 36), (32, 36), (30, 40),
     (28, 45), (30, 50), (35, 55), (40, 60), (35, 65), (30, 70)],          # Asia
    [(130, 31), (132, 33), (135, 34), (138, 35), (140, 38), (141, 41), (143, 43),
     (145, 44), (142, 42), (140, 39), (137, 37), (133, 35), (130, 31)],     # Japan
    [(95, 5), (100, 0), (105, -5), (110, -7), (115, -8), (120, -9), (125, -8),
     (130, -4), (135, -3), (140, -5), (138, -8), (130, -8), (120, -10), (110, -8),
     (100, -3), (95, 5)],                                                  # Indonesia
    [(113, -22), (114, -30), (115, -35), (120, -34), (130, -32), (135, -35),
     (140, -38), (145, -38), (150, -37), (153, -32), (153, -27), (150, -22),
     (146, -19), (142, -15), (142, -11), (137, -12), (135, -15), (132, -12),
     (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)],           # Australia
]

# ---------------------------------------------------------------- scenes
# Every scene draws flat shapes only: no faces, no brand logos, no photos.
def jet(c, x, y, s, color):
    c.poly([(x, y), (x + 26 * s, y + 5 * s), (x + 30 * s, y + 8 * s),
            (x + 6 * s, y + 8 * s), (x + 2 * s, y + 14 * s), (x - 2 * s, y + 14 * s),
            (x, y + 8 * s)], color)
    c.tri(x + 8 * s, y + 8 * s, x + 16 * s, y + 16 * s, x + 20 * s, y + 8 * s, color)


def burst(c, cx, cy, r, color):
    for a in range(0, 360, 30):
        t = math.radians(a)
        c.line(cx, cy, cx + int(r * math.cos(t)), cy + int(r * math.sin(t)), color)
    c.circle(cx, cy, 3, color)


def tent(c, x, y, w, h, color):
    c.tri(x, y + h - 1, x + w // 2, y, x + w - 1, y + h - 1, color)
    c.tri(x + w // 2 - 3, y + h - 1, x + w // 2, y + h // 2, x + w // 2 + 3, y + h - 1, INK)


def walker(c, x, y, color):
    c.circle(x, y - 6, 2, color)
    c.line(x, y - 4, x, y + 2, color)
    c.line(x, y + 2, x - 3, y + 6, color)
    c.line(x, y + 2, x + 3, y + 6, color)
    c.line(x, y - 2, x + 4, y + 1, color)


def scene_lead(c, x, y, w, h):
    c.rect(x, y, w, h - 46, SKY)
    c.rect(x, y + h - 46, w, 46, SEA)
    c.circle(x + w - 42, y + 20, 13, (240, 200, 60))
    for cx, cy in ((70, 16), (190, 12), (280, 30)):
        c.circle(x + cx, y + cy, 7, WHITE)
        c.circle(x + cx + 9, y + cy + 2, 6, WHITE)
        c.rect(x + cx - 8, y + cy, 24, 6, WHITE)
    jet(c, x + 36, y + 26, 1, (70, 76, 84))
    jet(c, x + 210, y + 50, 1, (100, 106, 114))
    for k in range(6):  # dashed missile trail between the jets
        c.line(x + 84 + k * 14, y + 34 + k * 2, x + 92 + k * 14, y + 35 + k * 2, RED)
    burst(c, x + 168, y + 44, 11, ORANGE)
    for k in range(5):  # waves
        c.hline(x + 12 + k * 64, x + 44 + k * 64, y + h - 38 + (k % 2) * 9, (170, 205, 228))
        c.hline(x + 30 + k * 64, x + 58 + k * 64, y + h - 22 + (k % 2) * 8, (170, 205, 228))
    # tanker silhouette, bottom right
    c.rect(x + w - 118, y + h - 18, 104, 12, (48, 52, 58))
    c.rect(x + w - 106, y + h - 28, 16, 10, (48, 52, 58))
    c.rect(x + w - 84, y + h - 24, 52, 6, (80, 86, 92))
    # drone boat, bottom left
    c.rect(x + 22, y + h - 16, 34, 8, (60, 64, 70))
    c.line(x + 39, y + h - 16, x + 39, y + h - 30, (60, 64, 70))
    c.hline(x + 30, x + 48, y + h - 30, (60, 64, 70))


def scene_saudi(c, x, y, w, h):
    c.rect(x, y, w, h, (234, 217, 184))
    for bx, bw, bh, col in ((8, 30, 14, (170, 158, 132)), (44, 22, 19, (150, 140, 118)),
                            (110, 26, 12, (170, 158, 132)), (196, 34, 15, (150, 140, 118)),
                            (240, 24, 20, (170, 158, 132)), (272, 30, 13, (150, 140, 118))):
        c.rect(x + bx, y + h - bh, bw, bh, col)
    # Al Faisaliah Tower: tapered shaft with a globe near the top
    c.poly([(x + 150, y + h - 1), (x + 158, y + 3), (x + 172, y + 3), (x + 180, y + h - 1)],
           (120, 112, 96))
    c.circle(x + 165, y + 11, 6, GOLD)
    burst(c, x + 92, y + 8, 7, ORANGE)          # interception
    c.line(x + 40, y + h - 4, x + 86, y + 12, RED)  # incoming missile trail
    c.line(x + 286, y + h - 3, x + 252, y + 6, RED)


def scene_reko(c, x, y, w, h):
    c.rect(x, y, w, h, (232, 220, 196))
    c.tri(x, y + h - 1, x + 70, y + 4, x + 150, y + h - 1, (150, 116, 78))
    c.tri(x + 190, y + h - 1, x + 256, y + 2, x + w - 1, y + h - 1, (136, 104, 68))
    # open-pit terraces
    for k in range(3):
        c.rect(x + 128 + k * 16, y + h - 6 - k * 6, 92 - k * 32, 5, (176, 138, 88))
    c.rect(x + 30, y + h - 8, 26, 6, (90, 90, 96))   # dump truck
    c.rect(x + 50, y + h - 12, 8, 5, (90, 90, 96))
    c.circle(x + 36, y + h - 4, 3, INK)
    c.circle(x + 50, y + h - 4, 3, INK)
    c.line(x + 262, y + h - 16, x + 262, y + h - 1, INK)  # headframe
    c.line(x + 286, y + h - 16, x + 286, y + h - 1, INK)
    c.hline(x + 262, x + 286, y + h - 16, INK)


def scene_fujian(c, x, y, w, h):
    c.rect(x, y, w, h, (120, 142, 108))
    c.tri(x + 60, y + h - 1, x + 160, y + 2, x + 260, y + h - 1, (92, 118, 84))
    c.rect(x, y + h - 7, w, 7, (70, 70, 74))          # road
    c.poly([(x + 128, y + h - 7), (x + 128, y + 12), (x + 144, y + 5), (x + 176, y + 5),
            (x + 192, y + h - 7)], BLACK)              # tunnel mouth
    c.rect(x + 150, y + h - 15, 34, 8, (200, 90, 40))  # truck in the tunnel
    for fx, fh in ((156, 9), (166, 12), (176, 8)):     # flames
        c.tri(x + fx, y + h - 14, x + fx + 4, y + h - 14 - fh, x + fx + 8, y + h - 14, ORANGE)
    c.rect(x + 84, y + h - 16, 40, 9, (216, 216, 220))  # bus behind
    c.rect(x + 88, y + h - 14, 32, 3, BLUE)
    c.circle(x + 92, y + h - 6, 3, INK)
    c.circle(x + 116, y + h - 6, 3, INK)
    c.rect(x + 228, y + h - 14, 30, 7, (180, 60, 50))   # car ahead
    c.circle(x + 234, y + h - 6, 3, INK)
    c.circle(x + 250, y + h - 6, 3, INK)


def scene_zaporizhzhia(c, x, y, w, h):
    c.rect(x, y, w, h, (88, 92, 120))
    for bx, bw, bh in ((6, 44, 20), (262, 50, 22), (216, 36, 15)):
        c.rect(x + bx, y + h - bh, bw, bh, (58, 60, 78))
        for wy in range(y + h - bh + 4, y + h - 3, 6):
            for wx in range(x + bx + 5, x + bx + bw - 4, 9):
                c.rect(wx, wy, 3, 3, (240, 210, 120))
    # Christmas tree
    c.tri(x + 128, y + h - 1, x + 160, y + 12, x + 192, y + h - 1, (34, 96, 52))
    c.tri(x + 136, y + 20, x + 160, y + 5, x + 184, y + 20, (44, 116, 62))
    for dx, dy, col in ((150, 16, RED), (170, 18, GOLD), (144, 23, GOLD), (176, 24, RED),
                        (160, 21, (240, 240, 240)), (152, 24, RED), (168, 24, GOLD)):
        c.circle(x + dx, y + dy, 2, col)
    burst(c, x + 160, y + 4, 4, GOLD)                   # star
    # drone above
    c.rect(x + 232, y + 5, 12, 4, INK)
    for dx in (228, 246):
        c.hline(x + dx, x + dx + 8, y + 3, INK)
    c.line(x + 238, y + 9, x + 168, y + 18, (240, 120, 90))  # strike line


def scene_forthood(c, x, y, w, h):
    c.rect(x, y, w, h, SKY)
    c.circle(x + w - 30, y + 8, 7, (240, 200, 60))
    c.rect(x + 150, y + h - 16, 120, 16, (196, 178, 146))     # building
    c.rect(x + 150, y + h - 19, 120, 3, (150, 134, 104))
    for wx in range(x + 158, x + 262, 14):
        c.rect(wx, y + h - 12, 6, 7, (90, 104, 120))
    c.vline(x + 70, y + 2, y + h - 1, INK)                    # flag pole
    for k in range(7):                                        # flag stripes
        c.rect(x + 71, y + 2 + k * 2, 34, 2, RED if k % 2 == 0 else WHITE)
    c.rect(x + 71, y + 2, 14, 7, BLUE)                        # canton
    c.rect(x, y + h - 3, w, 3, (120, 140, 96))                # ground
    for fx in range(x + 8, x + 140, 16):                      # fence
        c.vline(fx, y + h - 12, y + h - 3, GREY)
    c.hline(x + 8, x + 140, y + h - 11, GREY)


def scene_doha(c, x, y, w, h):
    c.rect(x, y, w, h, (250, 226, 196))
    for bx, bw, bh, col in ((10, 26, 18, (150, 170, 190)), (44, 20, 24, (120, 150, 178)),
                            (72, 28, 15, (150, 170, 190)), (238, 24, 21, (120, 150, 178)),
                            (270, 30, 16, (150, 170, 190))):
        c.rect(x + bx, y + h - bh, bw, bh, col)
    c.rect(x + 140, y + h - 12, 44, 12, (90, 90, 100))        # podium
    c.line(x + 162, y + h - 12, x + 162, y + h - 22, INK)     # microphone
    c.circle(x + 162, y + h - 23, 3, INK)
    for k, bh in enumerate((20, 15, 10, 5)):                  # falling bars
        c.rect(x + 196 + k * 10, y + h - bh, 7, bh, RED)
    c.line(x + 196, y + h - 22, x + 232, y + h - 6, RED)


def scene_markets(c, x, y, w, h):
    c.rect(x, y, w, h, WHITE)
    c.hline(x + 10, x + w - 10, y + h - 4, GREY)
    c.vline(x + 10, y + 3, y + h - 4, GREY)
    tops = (5, 8, 6, 12, 15, 19)
    for k, top in enumerate(tops):                            # red candles, falling
        cx = x + 30 + k * 34
        c.vline(cx + 5, y + top - 2, y + top + 8, RED)
        c.rect(cx, y + top, 11, 7, RED)
    c.poly([(x + 236, y + 6), (x + 262, y + 6), (x + 262, y + 12), (x + 276, y + 12),
            (x + 249, y + 26), (x + 222, y + 12), (x + 236, y + 12)], RED)  # down arrow
    c.circle(x + 300, y + 10, 8, GOLD)                        # coin
    c.ring(x + 300, y + 10, 5, (150, 118, 20))


def scene_tianwen(c, x, y, w, h):
    c.rect(x, y, w, h, (10, 12, 26))
    for sx, sy in ((18, 6), (52, 14), (96, 5), (140, 16), (196, 7), (240, 15),
                   (286, 6), (306, 18), (70, 22), (220, 22), (30, 20)):
        c.px(x + sx, y + sy, WHITE)
        c.px(x + sx + 1, y + sy, WHITE)
    # asteroid, lumpy grey rock
    c.poly([(x + 236, y + 8), (x + 252, y + 4), (x + 268, y + 8), (x + 274, y + 16),
            (x + 264, y + 24), (x + 246, y + 25), (x + 234, y + 18)], (128, 124, 118))
    c.circle(x + 250, y + 13, 3, (96, 92, 86))
    c.circle(x + 260, y + 18, 2, (96, 92, 86))
    # spacecraft: gold body, blue panels, sampling arm toward the rock
    c.rect(x + 120, y + 8, 20, 14, GOLD)
    c.rect(x + 78, y + 10, 38, 9, BLUE)
    c.rect(x + 144, y + 10, 38, 9, BLUE)
    c.line(x + 140, y + 20, x + 232, y + 15, (200, 200, 205))
    c.circle(x + 232, y + 15, 2, (200, 200, 205))
    for k in range(4):                                        # sample grains
        c.circle(x + 196 + k * 9, y + 12 - (k % 2) * 3, 1, (220, 214, 200))


def scene_congo(c, x, y, w, h):
    c.rect(x, y, w, h, (196, 224, 196))
    c.poly([(x, y + h - 1), (x, y + 14), (x + 90, y + 6), (x + 180, y + 13),
            (x + w - 1, y + 8), (x + w - 1, y + h - 1)], (92, 148, 92))
    c.poly([(x + 120, y + h - 1), (x + 150, y + 12), (x + 168, y + 12),
            (x + 156, y + h - 1)], SEA)                      # river
    tent(c, x + 26, y + h - 15, 30, 15, (214, 196, 150))
    tent(c, x + 66, y + h - 12, 24, 12, (196, 176, 132))
    tent(c, x + 252, y + h - 14, 28, 14, (214, 196, 150))
    walker(c, x + 196, y + h - 8, INK)
    walker(c, x + 216, y + h - 7, INK)
    walker(c, x + 234, y + h - 9, INK)


def scene_gaza(c, x, y, w, h):
    c.rect(x, y, w, h, (168, 178, 190))
    for cx in (40, 130, 226, 292):                            # clouds
        c.circle(x + cx, y + 7, 6, (120, 130, 144))
        c.circle(x + cx + 10, y + 7, 6, (120, 130, 144))
        c.rect(x + cx - 8, y + 6, 26, 6, (120, 130, 144))
    for rx in range(8, w - 6, 13):                            # rain
        c.line(x + rx, y + 11, x + rx - 3, y + 19, (70, 110, 160))
    tent(c, x + 24, y + h - 14, 34, 14, (226, 220, 204))
    tent(c, x + 120, y + h - 13, 30, 13, (208, 200, 180))
    tent(c, x + 212, y + h - 14, 34, 14, (226, 220, 204))
    tent(c, x + 272, y + h - 12, 28, 12, (208, 200, 180))
    c.rect(x, y + h - 3, w, 3, (96, 130, 168))                # floodwater
    c.hline(x + 70, x + 104, y + h - 5, (96, 130, 168))
    c.hline(x + 170, x + 204, y + h - 5, (96, 130, 168))


def scene_gambia(c, x, y, w, h):
    c.rect(x, y, w, h, (250, 230, 190))
    c.circle(x + 34, y + 8, 7, (240, 200, 60))
    c.rect(x, y + h - 4, w, 4, (150, 120, 80))
    c.rect(x + 128, y + h - 16, 56, 16, (140, 104, 66))       # ballot box
    c.rect(x + 146, y + h - 17, 20, 3, INK)                   # slot
    c.rect(x + 150, y + h - 27, 13, 11, WHITE)                # ballot paper
    c.frame(x + 150, y + h - 27, 13, 11, GREY)
    c.vline(x + 252, y + 2, y + h - 4, INK)                   # flag pole
    for k, col in enumerate(((196, 44, 40), WHITE, (44, 76, 160), WHITE, (52, 128, 66))):
        c.rect(x + 253, y + 2 + k * 3, 36, 3, col)            # Gambian flag stripes
    walker(c, x + 84, y + h - 8, INK)
    walker(c, x + 104, y + h - 7, INK)


def scene_nato(c, x, y, w, h):
    c.rect(x, y, w, h, SKY)
    c.rect(x + 96, y + 6, 128, h - 6, (110, 140, 168))        # HQ glass block
    for wy in range(y + 10, y + h - 3, 6):
        c.hline(x + 100, x + 220, wy, (70, 100, 130))
    for wx in range(x + 108, x + 220, 12):
        c.vline(wx, y + 8, y + h - 2, (70, 100, 130))
    for sx in (36, 252):                                      # shields
        c.poly([(x + sx, y + 4), (x + sx + 26, y + 4), (x + sx + 26, y + 16),
                (x + sx + 13, y + 26), (x + sx, y + 16)], BLUE)
        c.poly([(x + sx + 13, y + 8), (x + sx + 15, y + 13), (x + sx + 20, y + 13),
                (x + sx + 16, y + 16), (x + sx + 17, y + 21), (x + sx + 13, y + 18),
                (x + sx + 9, y + 21), (x + sx + 10, y + 16), (x + sx + 6, y + 13),
                (x + sx + 11, y + 13)], WHITE)
    c.poly([(x + 157, y + 8), (x + 163, y + 2), (x + 169, y + 8), (x + 166, y + 8),
            (x + 166, y + 14), (x + 160, y + 14), (x + 160, y + 8)], GREEN)  # up arrow


SCENES = {
    2: scene_saudi, 3: scene_reko, 4: scene_fujian, 5: scene_zaporizhzhia,
    6: scene_forthood, 7: scene_doha, 8: scene_markets, 9: scene_tianwen,
    10: scene_congo, 11: scene_gaza, 12: scene_gambia, 13: scene_nato,
}


# ---------------------------------------------------------------- layout
COLS = [(8, 330), (346, 331), (685, 331)]       # x, width of the 3 columns
GRID_ROWS = [232, 362, 492, 622]                # y of the 4 grid rows
PANEL_H = 126
MAP_RECT = (8, 838, 1008, 92)                   # x, y, w, h


def project(lon, lat):
    mx, my, mw, mh = MAP_RECT
    x = mx + (lon + 180.0) / 360.0 * mw
    y = my + (78.0 - lat) / 136.0 * mh
    return int(round(x)), int(round(y))


def draw_panel(c, story, x, y, w):
    c.rect(x, y, w, PANEL_H, PANEL)
    c.frame(x, y, w, PANEL_H, INK)
    kicker = "%d \u00b7 %s" % (story["num"], story["kicker"])
    check(text_width(kicker) <= w - 12, "kicker too wide: %r" % kicker)
    draw_text(c, x + 6, y + 6, kicker, 1, RED, bold=True, label="kicker %d" % story["num"])
    lines = wrap_text(story["headline"], w - 13)
    check(len(lines) <= 2, "headline needs >2 lines: %r" % story["headline"])
    for i, ln in enumerate(lines):
        draw_text(c, x + 6, y + 16 + i * 9, ln, 1, INK, bold=True,
                  label="headline %d L%d" % (story["num"], i))
    sx, sy, sw, sh = x + 6, y + 37, w - 12, 28
    c.set_clip(sx, sy, sx + sw, sy + sh)
    SCENES[story["num"]](c, sx, sy, sw, sh)
    c.clear_clip()
    c.frame(sx, sy, sw, sh, GREY)
    n = draw_wrapped(c, x + 6, y + 69, story["body"], w - 12, 7, 8, 1, INK,
                     "body %d" % story["num"])
    if "footer" in story:
        check(n <= 5, "footer panel %d body too long (%d lines)" % (story["num"], n))
        check(text_width(story["footer"]) <= w - 12,
              "footer too wide: %r" % story["footer"])
        draw_text(c, x + 6, y + 112, story["footer"], 1, RED, bold=True,
                  label="footer %d" % story["num"])


def draw(c):
    # masthead
    title = "THE WORLD IN ONE DAY"
    tw = text_width(title, 3)
    draw_text(c, (W - tw) // 2, 6, title, 3, INK, bold=True, label="masthead")
    c.rect(16, 10, 12, 12, RED)
    c.rect(W - 28, 10, 12, 12, RED)
    date = "SATURDAY 5 DECEMBER 2026 \u2014 WORLD NEWS IN ONE IMAGE"
    draw_text(c, (W - text_width(date)) // 2, 34, date, 1, INK, label="dateline")
    c.hline(8, 1016, 48, INK)
    c.hline(8, 1016, 49, INK)
    c.hline(8, 1016, 53, INK)

    # numbers strip
    check(text_width(NUMBERS) <= 1008, "numbers strip too wide")
    draw_text(c, (W - text_width(NUMBERS)) // 2, 58, NUMBERS, 1, INK, label="numbers")
    c.hline(8, 1016, 70, GREY)

    # lead panel
    lx, ly, lw, lh = 8, 78, 1008, 148
    c.rect(lx, ly, lw, lh, PANEL)
    c.frame(lx, ly, lw, lh, INK)
    c.frame(lx + 1, ly + 1, lw - 2, lh - 2, RED)
    draw_text(c, 16, 86, LEAD["kicker"], 1, RED, bold=True, label="lead kicker")
    for i, ln in enumerate(LEAD["headline"]):
        check(text_width(ln, 2) <= 616, "lead headline too wide: %r" % ln)
        draw_text(c, 16, 98 + i * 19, ln, 2, INK, bold=True, label="lead headline %d" % i)
    draw_wrapped(c, 16, 142, LEAD["body"], 616, 4, 9, 1, INK, "lead body")
    draw_text(c, 16, 196, LEAD["footer"], 1, RED, bold=True, label="lead footer")
    sx, sy, sw, sh = 644, 86, 364, 132
    c.set_clip(sx, sy, sx + sw, sy + sh)
    scene_lead(c, sx, sy, sw, sh)
    c.clear_clip()
    c.frame(sx, sy, sw, sh, GREY)

    # grid of 12 panels
    for i, story in enumerate(MAIN):
        cx, cw = COLS[i % 3]
        draw_panel(c, story, cx, GRID_ROWS[i // 3], cw)

    # ALSO band
    draw_text(c, 8, 754, "ALSO IN THE NEWS TODAY", 1, INK, bold=True, label="also header")
    c.hline(8, 1016, 764, GREY)
    for i, line in enumerate(ALSO):
        col, row = divmod(i, 8)
        cx, cw = COLS[col]
        check(text_width(line) <= cw, "ALSO line too wide: %r" % line)
        draw_text(c, cx, 768 + row * 8, line, 1, INK, label="also %d" % i)

    # map band
    mx, my, mw, mh = MAP_RECT
    c.set_clip(mx, my, mx + mw, my + mh)
    c.rect(mx, my, mw, mh, OCEAN)
    for shape in MAP_LAND:
        c.poly([project(lon, lat) for lon, lat in shape], LAND)
    label = "WHERE IT HAPPENED \u2014 13 STORIES"
    c.rect(mx + 4, my + 4, text_width(label) + 8, 11, WHITE)
    c.clear_clip()
    c.frame(mx, my, mw, mh, INK)
    draw_text(c, mx + 8, my + 6, label, 1, INK, bold=True, label="map label")

    badges = []
    stories = [LEAD] + MAIN
    c.set_clip(mx, my, mx + mw, my + mh)
    for story in stories:
        px_, py_ = project(*story["pin"])
        bx, by = px_ + story["badge"][0], py_ + story["badge"][1]
        badges.append((bx, by, bx + 18, by + 13, story["num"]))
        c.line(px_, py_, bx + 9, by + 6, RED)
        c.circle(px_, py_, 2, RED)
        c.rect(bx, by, 18, 13, WHITE)
        c.frame(bx, by, 18, 13, RED)
    c.clear_clip()
    for bx, by, _x1, _y1, num in badges:
        s = str(num)
        draw_text(c, bx + (18 - text_width(s)) // 2, by + 3, s, 1, RED, bold=True,
                  label="pinnum-%d" % num)

    # DATE CHECK band
    c.rect(8, 936, 1008, 13, RED)
    hdr = "DATE CHECK \u2014 THESE STORIES ARE NOT FROM 5 DECEMBER 2026"
    check(text_width(hdr) <= 1000, "date check header too wide")
    draw_text(c, 12, 939, hdr, 1, WHITE, bold=True, label="datecheck header")
    for i, line in enumerate(DATECHECK):
        col, row = divmod(i, 4)
        cx, cw = COLS[col]
        s = "- " + line
        check(text_width(s) <= cw, "DATE CHECK line too wide: %r" % s)
        draw_text(c, cx, 954 + row * 8, s, 1, INK, label="datecheck %d" % i)

    # sources line
    c.hline(8, 1016, 989, GREY)
    check(text_width(SOURCES) <= 1008, "sources line too wide")
    draw_text(c, (W - text_width(SOURCES)) // 2, 994, SOURCES, 1, INK, label="sources")
    c.hline(8, 1016, 1008, INK)
    return badges


# ---------------------------------------------------------------- checks
def run_checks(badges):
    check(len(MAIN) + 1 == 13, "main panel count is not 13")
    check(len(ALSO) == 23, "ALSO count is not 23")
    check(len(DATECHECK) == 12, "DATE CHECK count is not 12")
    check(len(badges) == 13, "pin count is not 13")
    check(len(MAIN) + 1 + len(ALSO) == 36, "total visible stories is not 36")

    # glyph coverage for every string in the program
    strings = [LEAD["kicker"], LEAD["body"], LEAD["footer"]] + LEAD["headline"]
    for s in MAIN:
        strings += [s["kicker"], s["headline"], s["body"], s.get("footer", "")]
    strings += ALSO + DATECHECK + [NUMBERS, SOURCES]
    for s in strings:
        for ch in s:
            check(ch.upper() in FONT, "missing glyph for %r" % ch)

    # no drawing escaped its clip
    check(not VIOLATIONS, "drawing escaped clip: %s" % "; ".join(VIOLATIONS[:5]))

    # text boxes: inside canvas, pairwise non-overlapping
    for (x0, y0, x1, y1, label) in TEXTBOXES:
        check(0 <= x0 and 0 <= y0 and x1 <= W and y1 <= H,
              "text box outside canvas: %s" % label)
    for i in range(len(TEXTBOXES)):
        ax0, ay0, ax1, ay1, al = TEXTBOXES[i]
        for j in range(i + 1, len(TEXTBOXES)):
            bx0, by0, bx1, by1, bl = TEXTBOXES[j]
            check(not (ax0 < bx1 and bx0 < ax1 and ay0 < by1 and by0 < ay1),
                  "text boxes overlap: %s vs %s" % (al, bl))

    # pin badges: inside map, pairwise non-overlapping, clear of other text
    mx, my, mw, mh = MAP_RECT
    for (x0, y0, x1, y1, num) in badges:
        check(mx <= x0 and my <= y0 and x1 <= mx + mw and y1 <= my + mh,
              "pin badge %d outside map" % num)
    for i in range(len(badges)):
        ax0, ay0, ax1, ay1, an = badges[i]
        for j in range(i + 1, len(badges)):
            bx0, by0, bx1, by1, bn = badges[j]
            check(not (ax0 < bx1 and bx0 < ax1 and ay0 < by1 and by0 < ay1),
                  "pin badges overlap: %d vs %d" % (an, bn))
    for (x0, y0, x1, y1, num) in badges:
        for (tx0, ty0, tx1, ty1, label) in TEXTBOXES:
            if label.startswith("pinnum-"):
                continue
            check(not (x0 < tx1 and tx0 < x1 and y0 < ty1 and ty0 < y1),
                  "pin badge %d overlaps text %s" % (num, label))


# ---------------------------------------------------------------- PNG
def encode_png(c):
    raw = bytearray()
    stride = c.w * 3
    for y in range(c.h):
        raw.append(0)  # filter: none
        raw += c.buf[y * stride:(y + 1) * stride]
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))
    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)  # 8-bit RGB
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def verify_png(data):
    check(data[:8] == b"\x89PNG\r\n\x1a\n", "PNG signature wrong")
    check(len(data) < 1048576, "PNG is 1 MiB or larger")
    pos = 8
    seen = []
    while pos < len(data):
        check(pos + 12 <= len(data), "truncated PNG chunk")
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        crc = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])[0]
        check(zlib.crc32(tag + body) & 0xffffffff == crc, "PNG CRC wrong in %r" % tag)
        seen.append(tag)
        if tag == b"IHDR":
            w, h = struct.unpack(">II", body[:8])
            check((w, h) == (1024, 1024), "PNG dimensions are not 1024x1024")
        pos += 12 + length
    check(seen == [b"IHDR", b"IDAT", b"IEND"], "unexpected PNG chunk order: %r" % seen)


def main():
    c = Canvas(W, H, PAPER)
    badges = draw(c)
    run_checks(badges)
    data = encode_png(c)
    verify_png(data)
    if os.path.isdir("/output"):
        out = "/output/entry.png"
    else:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    with open(out, "wb") as f:
        f.write(data)
    print("ALL SELF-CHECKS PASSED (%d checks)" % CHECKS[0])
    print("wrote %s (%d bytes)" % (out, len(data)))


if __name__ == "__main__":
    main()
