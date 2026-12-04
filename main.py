#!/usr/bin/env python3
"""news-image-20261204: a newspaper front page summing up the world news
of Friday 4 December 2026, written to entry.png.

Pure Python standard library only: an embedded 5x7 bitmap font, a small
RGB canvas and a hand-rolled PNG encoder. No network, no randomness and
no timestamps, so every run writes exactly the same bytes.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- colours
PAPER = (247, 243, 231)
INK = (16, 18, 22)
SOFT = (70, 66, 58)
NAVY = (16, 34, 64)
RED = (172, 30, 26)
BLUE = (26, 70, 132)
GREEN = (26, 94, 52)
GOLD = (168, 116, 18)
TEAL = (12, 102, 100)
PLUM = (92, 50, 118)
RULE = (58, 54, 46)
PALE = (233, 227, 209)
SKY = (38, 62, 104)
SUN = (244, 178, 52)

# ---------------------------------------------------------------- 5x7 font
# 7 rows of 5 bits per glyph, '1' = ink. Anything unlisted draws blank.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11110", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "00000", "01100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "01100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '|': ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    '~': ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
    '^': ("00100", "01010", "10001", "00000", "00000", "00000", "00000"),
}
BLANK = ("00000",) * 7
CW, CH = 6, 8  # glyph advance / line pitch, in font units


def twidth(text, scale):
    return len(text) * CW * scale - scale


def wrap(text, scale, max_w):
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if twidth(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        x0, x1 = max(x, 0), min(x + w, self.w)
        y0, y1 = max(y, 0), min(y + h, self.h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, BLANK)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += CW * scale
        return cx

    def text_c(self, cx, y, s, scale, color):
        self.text(cx - twidth(s, scale) // 2, y, s, scale, color)

    def para(self, x, y, s, scale, color, max_w, leading=None):
        lh = leading if leading is not None else CH * scale + scale * 2
        for line in wrap(s, scale, max_w):
            self.text(x, y, line, scale, color)
            y += lh
        return y


# ---------------------------------------------------------------- PNG out
def chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))


def write_png(cv, path):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


# ---------------------------------------------------------------- the news
# Every item below happened, or was first reported, on Friday 4 Dec 2026.
LEAD = {
    "kicker": "VENEZUELA  -  LEAD STORY",
    "headline": "Exiled leader Gonzalez returns home to Venezuela after two years in Spain",
    "body": ("Crowds chant 'elections now' as Nobel laureate Maria "
             "Corina Machado greets him in Caracas."),
}

STORIES = [
    ("UKRAINE", RED, "Ukraine hits Sverdlov plant",
     "Kyiv says its drones hit a big explosives plant in Russia."),
    ("RUSSIA", PLUM, "Sarov centre fire kills five",
     "Five staff die in a fire at the Sarov nuclear centre."),
    ("GERMANY - UKRAINE", BLUE, "Berlin summons Russian envoy",
     "Germany pledges more IRIS-T missiles for Kyiv air defence."),
    ("YEMEN - SAUDI ARABIA", GOLD, "Houthi strike kills Syria navy chief",
     "A strike on a Saudi base kills four Syrian officers."),
    ("GAZA", TEAL, "500 troops may deploy to Gaza",
     "A US general outlines a Gaza force to arrive in 60 days."),
    ("EUROPEAN UNION", BLUE, "EU trims migration pool",
     "States agree 30,000 moves or EUR 600 million for 2027."),
    ("SERBIA", PLUM, "Ruling party to boycott vote",
     "Vucic's party will skip the 27 December presidential vote."),
    ("UNITED STATES - CHIPS", TEAL, "Trump breaks ground on TSMC",
     "Trump launches TSMC's $265 billion Arizona chip expansion."),
    ("MARKETS", RED, "Bitcoin sinks toward $50,000",
     "Bitcoin falls to $51,140, down 3.1%; oil drops $2."),
    ("SCIENCE", GREEN, "Gaia maps Milky Way anew",
     "Gaia gives its most detailed Milky Way map yet."),
]

ALSO = ("ALSO TODAY: UN warns a record El Nino will shape weather into "
        "2027. Tech giants urge faster encryption upgrades. Tiger Woods "
        "returns. Baseball lockout goes on.")


# ---------------------------------------------------------------- drawing
def draw_airfield(cv, x, y, w, h):
    """Dawn airfield: sun, a landing plane silhouette and a crowd strip."""
    cv.rect(x, y, w, h, SKY)
    cv.disc(x + w - 46, y + 34, 22, SUN)
    cv.disc(x + w - 46, y + 34, 30, (86, 104, 140))
    cv.disc(x + w - 46, y + 34, 22, SUN)
    # distant hills
    for i in range(0, w, 8):
        top = y + h - 44 - (18 if (i // 8) % 3 == 0 else 8)
        cv.rect(x + i, top, 8, y + h - top, (26, 44, 74))
    # runway
    cv.rect(x, y + h - 26, w, 26, (10, 12, 16))
    for i in range(6, w, 34):
        cv.rect(x + i, y + h - 14, 18, 3, (240, 230, 190))
    # plane: body, wing, tail (simple bold silhouette, facing left)
    px, py = x + 26, y + 30
    cv.rect(px, py, 118, 13, (238, 240, 244))
    cv.rect(px + 96, py - 14, 12, 14, (238, 240, 244))
    cv.rect(px + 100, py - 14, 26, 6, RED)
    cv.rect(px + 44, py + 12, 30, 12, (210, 214, 220))
    cv.rect(px + 52, py + 22, 10, 8, (210, 214, 220))
    for wx in range(px + 8, px + 96, 14):
        cv.rect(wx, py + 4, 6, 5, SKY)
    # crowd strip: rows of heads along the fence
    for i, cx in enumerate(range(x + 8, x + w - 6, 13)):
        cy = y + h - 38 - (4 if i % 2 else 0)
        cv.disc(cx, cy, 4, (250, 214, 150))
        cv.rect(cx - 4, cy + 4, 9, 6, (SUN if i % 3 == 0 else PAPER))


def draw(cv):
    M = 28
    cv.rect(0, 0, W, H, PAPER)
    # outer double frame
    cv.rect(8, 8, W - 16, 3, INK)
    cv.rect(8, H - 11, W - 16, 3, INK)
    cv.rect(8, 8, 3, H - 16, INK)
    cv.rect(W - 11, 8, 3, H - 16, INK)
    cv.rect(14, 14, W - 28, 1, RULE)
    cv.rect(14, H - 15, W - 28, 1, RULE)
    cv.rect(14, 14, 1, H - 28, RULE)
    cv.rect(W - 15, 14, 1, H - 28, RULE)

    # ---- navy masthead band
    y = 24
    cv.rect(M, y, W - 2 * M, 118, NAVY)
    cv.text_c(W // 2, y + 14, "ONE DAY  -  ONE WORLD  -  ONE PAGE", 2,
              (196, 206, 226))
    cv.text_c(W // 2, y + 38, "THE WORLD TODAY", 8, (255, 253, 244))
    cv.text_c(W // 2, y + 38 + 64 + 2, "", 1, NAVY)
    y += 118 + 10
    cv.text_c(W // 2, y, "FRIDAY, 4 DECEMBER 2026", 4, RED)
    y += 4 * 8 + 8
    cv.text_c(W // 2, y, "The day's world news, summed up in one image",
              2, SOFT)
    y += 2 * 8 + 10
    cv.hline(M, y, W - 2 * M, INK, 4)
    y += 12

    # ---- lead story
    lead_h = 182
    cv.rect(M, y, W - 2 * M, lead_h, INK)
    cv.rect(M + 1, y + 1, W - 2 * M - 2, lead_h - 2, (255, 253, 244))
    lx, ly = M + 16, y + 12
    cv.text(lx, ly, LEAD["kicker"], 2, RED)
    ly += 2 * 8 + 10
    ly = cv.para(lx, ly, LEAD["headline"], 3, INK, 646, leading=3 * 8 + 6)
    ly += 6
    cv.para(lx, ly, LEAD["body"], 2, (52, 50, 44), 646, leading=2 * 8 + 5)
    draw_airfield(cv, M + 686, y + 14, 266, lead_h - 28)
    y += lead_h + 12

    # ---- grid: 2 columns x 5 rows
    cols, rows = 2, 5
    gw = W - 2 * M
    cw = (gw - 16) // cols
    ch = 94
    for idx, (region, color, head, body) in enumerate(STORIES):
        r, c = divmod(idx, cols)
        x0 = M + c * (cw + 16)
        y0 = y + r * ch
        cv.vline(x0, y0 + 4, ch - 12, color, 5)
        tx, ty = x0 + 14, y0 + 2
        cv.text(tx, ty, region, 2, color)
        ty += 2 * 8 + 7
        ty = cv.para(tx, ty, head, 2, INK, cw - 16, leading=2 * 8 + 4)
        ty += 3
        cv.para(tx, ty, body, 2, (64, 60, 52), cw - 16, leading=2 * 8 + 4)
        if r < rows - 1:
            cv.hline(x0, y0 + ch - 8, cw, PALE, 1)
    y += rows * ch + 4

    # ---- also today + footer
    cv.hline(M, y, W - 2 * M, INK, 3)
    y += 10
    y = cv.para(M, y, ALSO, 2, (52, 50, 44), W - 2 * M, leading=2 * 8 + 5)
    y += 8
    cv.hline(M, y, W - 2 * M, INK, 1)
    y += 10
    cv.text_c(W // 2, y,
              "All events happened, or were first reported, on "
              "Friday 4 December 2026.", 2, SOFT)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if not out_dir:
        out_dir = "/output" if os.path.isdir("/output") else "."
    cv = Canvas(W, H, PAPER)
    draw(cv)
    write_png(cv, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
