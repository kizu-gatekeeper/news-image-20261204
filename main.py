"""Fresh front-page renderer: builds a 1024x1024 newspaper PNG.

Everything here is plain standard-library Python.  Pixels live in a
flat bytearray, lettering comes from a small hand-drawn 5x7 glyph
table, and the PNG file is assembled chunk by chunk at the end.
"""

import os
import struct
import zlib

SIDE = 1024

PAPER = (247, 243, 231)
INK = (16, 18, 22)
HAIR = (58, 54, 46)
NAVY = (16, 34, 64)
MIST_TXT = (196, 206, 226)
NEAR_WHITE = (255, 253, 244)
RED = (172, 30, 26)
SOFT = (70, 66, 58)
BODY_GREY = (64, 60, 52)
PALE_LINE = (205, 198, 178)

GLYPHS = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "....#", "....#", "....#", "....#", "#...#", ".###."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".....", ".####", "....#", ".####", "#...#", ".####"),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#...", "#####", ".#...", ".#...", ".#...", ".#..."),
    "g": (".....", ".....", ".####", "#...#", "#...#", ".####", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    "j": ("...#.", ".....", "..##.", "...#.", "...#.", "#..#.", ".##.."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#...#", "#...#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "#####", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".####"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", "#...#", ".####", ".###."),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": ("..#..", ".#...", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "...#.", ".#..."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "'": (".##..", ".##..", ".#...", ".....", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", ".#.##", "#..##"),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "..##.", "..#..", ".....", "..#.."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
}

STORIES = [
    ("UKRAINE", (172, 30, 26), "Ukraine hits Sverdlov plant",
     "Kyiv says its drones hit a big explosives plant in Russia."),
    ("RUSSIA", (92, 50, 118), "Sarov centre fire kills five",
     "Five staff die in a fire at the Sarov nuclear centre."),
    ("GERMANY - UKRAINE", (26, 70, 132), "Berlin summons Russian envoy",
     "Germany pledges more IRIS-T missiles for Kyiv air defence."),
    ("YEMEN - SAUDI ARABIA", (168, 116, 18), "Houthi strike kills Syria navy chief",
     "A strike on a Saudi base kills four Syrian officers."),
    ("GAZA", (12, 102, 100), "500 troops may deploy to Gaza",
     "A US general outlines a Gaza force to arrive in 60 days."),
    ("EUROPEAN UNION", (26, 70, 132), "EU trims migration pool",
     "States agree 30,000 moves or EUR 600 million for 2027."),
    ("SERBIA", (92, 50, 118), "Ruling party to boycott vote",
     "Vucic's party will skip the 27 December presidential vote."),
    ("UNITED STATES - CHIPS", (12, 102, 100), "Trump breaks ground on TSMC",
     "Trump launches TSMC's $265 billion Arizona chip expansion."),
    ("MARKETS", (172, 30, 26), "Bitcoin sinks toward $50,000",
     "Bitcoin falls to $51,140, down 3.1%; oil drops $2."),
    ("SCIENCE", (26, 94, 52), "Gaia maps Milky Way anew",
     "Gaia gives its most detailed Milky Way map yet."),
]


class Canvas:
    """Minimal RGB raster with rectangle / disc helpers."""

    def __init__(self, size, colour):
        self.size = size
        self.buf = bytearray(bytes(colour) * size * size)

    def put(self, x, y, colour):
        if 0 <= x < self.size and 0 <= y < self.size:
            pos = (y * self.size + x) * 3
            self.buf[pos:pos + 3] = bytes(colour)

    def rect(self, x, y, w, h, colour):
        # Fill one row at a time with a repeated pixel pattern, which
        # is much faster than poking individual pixels in a loop.
        start = max(x, 0)
        stop = min(x + w, self.size)
        if stop <= start:
            return
        row_bytes = bytes(colour) * (stop - start)
        for yy in range(y, y + h):
            if 0 <= yy < self.size:
                pos = (yy * self.size + start) * 3
                self.buf[pos:pos + len(row_bytes)] = row_bytes

    def outline(self, x, y, w, h, thick, colour):
        self.rect(x, y, w, thick, colour)
        self.rect(x, y + h - thick, w, thick, colour)
        self.rect(x, y, thick, h, colour)
        self.rect(x + w - thick, y, thick, h, colour)

    def disc(self, cx, cy, radius, colour):
        r2 = radius * radius
        for yy in range(cy - radius, cy + radius + 1):
            for xx in range(cx - radius, cx + radius + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r2:
                    self.put(xx, yy, colour)

    def ring(self, cx, cy, radius, thick, colour):
        outer = radius * radius
        inner = (radius - thick) * (radius - thick)
        for yy in range(cy - radius, cy + radius + 1):
            for xx in range(cx - radius, cx + radius + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if inner < d2 <= outer:
                    self.put(xx, yy, colour)


def measure(text, scale):
    if not text:
        return 0
    return len(text) * 6 * scale - scale


def stamp(canvas, x, y, text, scale, colour):
    pen = x
    for ch in text:
        glyph = GLYPHS.get(ch, GLYPHS["?"])
        for row_i, row in enumerate(glyph):
            for col_i, cell in enumerate(row):
                if cell == "#":
                    canvas.rect(pen + col_i * scale, y + row_i * scale,
                                scale, scale, colour)
        pen += 6 * scale
    return pen


def stamp_centred(canvas, y, text, scale, colour, left=0, width=SIDE):
    stamp(canvas, left + (width - measure(text, scale)) // 2, y,
          text, scale, colour)


def wrap_words(text, scale, max_width):
    lines = []
    current = ""
    for word in text.split(" "):
        trial = word if not current else current + " " + word
        if measure(trial, scale) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def stamp_block(canvas, x, y, text, scale, colour, max_width, leading):
    for line in wrap_words(text, scale, max_width):
        stamp(canvas, x, y, line, scale, colour)
        y += leading
    return y


def paint_airfield(cv, ox, oy, w, h):
    sky = (38, 62, 104)
    cv.rect(ox, oy, w, h, sky)
    cv.ring(ox + w - 34, oy + 36, 31, 3, (110, 132, 168))
    cv.disc(ox + w - 34, oy + 36, 22, (244, 178, 52))
    hill = (22, 32, 52)
    horizon = oy + h - 42
    for dx in range(w):
        rise_a = 26 - abs(dx - 52) // 6 if abs(dx - 52) < 150 else 0
        rise_b = 20 - abs(dx - 190) // 7 if abs(dx - 190) < 130 else 0
        rise = max(rise_a, rise_b, 4)
        cv.rect(ox + dx, horizon - rise, 1, rise, hill)
    runway_y = oy + h - 30
    cv.rect(ox, runway_y, w, 30, (10, 10, 12))
    dash_x = ox + 10
    while dash_x + 20 < ox + w:
        cv.rect(dash_x, runway_y + 14, 20, 3, (220, 210, 170))
        dash_x += 36
    skins = [(244, 200, 150), (180, 120, 80), (250, 220, 190), (150, 95, 60)]
    coats = [(172, 30, 26), (26, 70, 132), (26, 94, 52), (168, 116, 18),
             (92, 50, 118), (12, 102, 100)]
    for i in range(12):
        cx = ox + 14 + i * 21
        cy = runway_y - 12
        cv.rect(cx - 6, cy + 4, 12, 8, coats[i % len(coats)])
        cv.disc(cx, cy, 5, skins[i % len(skins)])
    plane = (245, 246, 248)
    window = (38, 62, 104)
    base_x = ox + 26
    base_y = oy + 34
    cv.rect(base_x + 10, base_y, 118, 15, plane)
    for i in range(10):
        cv.rect(base_x + i, base_y + 2 + (9 - i) // 3, 1, 11 - 2 * ((9 - i) // 3), plane)
    cv.rect(base_x + 116, base_y - 16, 10, 18, plane)
    cv.rect(base_x + 116, base_y - 16, 10, 5, RED)
    for i in range(26):
        cv.rect(base_x + 58 + i, base_y + 13 + i // 3, 4, 3, plane)
    for i in range(9):
        cv.rect(base_x + 22 + i * 11, base_y + 5, 5, 5, window)


def build_page():
    cv = Canvas(SIDE, PAPER)
    cv.outline(8, 8, SIDE - 16, SIDE - 16, 3, INK)
    cv.outline(14, 14, SIDE - 28, SIDE - 28, 1, HAIR)
    margin = 28
    inner_w = SIDE - 2 * margin
    cv.rect(margin, 24, inner_w, 118, NAVY)
    stamp_centred(cv, 40, "ONE DAY  -  ONE WORLD  -  ONE PAGE", 2, MIST_TXT)
    stamp_centred(cv, 64, "THE WORLD TODAY", 8, NEAR_WHITE)
    stamp_centred(cv, 154, "FRIDAY, 4 DECEMBER 2026", 3, RED)
    stamp_centred(cv, 184, "The day's world news, summed up in one image", 2, SOFT)
    cv.rect(margin, 206, inner_w, 4, INK)
    lead_y = 218
    cv.rect(margin, lead_y, inner_w, 182, NEAR_WHITE)
    cv.outline(margin, lead_y, inner_w, 182, 1, INK)
    text_x = margin + 16
    stamp(cv, text_x, lead_y + 12, "VENEZUELA  -  LEAD STORY", 2, RED)
    stamp_block(cv, text_x, lead_y + 36,
                "Exiled leader Gonzalez returns home to Venezuela "
                "after two years in Spain",
                3, INK, 646, 27)
    stamp_block(cv, text_x, lead_y + 124,
                "Crowds chant 'elections now' as Nobel laureate Maria "
                "Corina Machado greets him in Caracas.",
                2, BODY_GREY, 646, 18)
    paint_airfield(cv, margin + inner_w - 266 - 16, lead_y + 14, 266, 154)
    grid_y = lead_y + 182 + 12
    cell_h = 94
    col_w = inner_w // 2
    for idx, (region, accent, head, body) in enumerate(STORIES):
        col = idx % 2
        row = idx // 2
        cx = margin + col * col_w
        cy = grid_y + row * cell_h
        cv.rect(cx + 2, cy + 8, 5, cell_h - 16, accent)
        tx = cx + 18
        tw = col_w - 34
        stamp(cv, tx, cy + 6, region, 2, accent)
        stamp_block(cv, tx, cy + 26, head, 2, INK, tw, 18)
        stamp_block(cv, tx, cy + 46, body, 2, BODY_GREY, tw, 18)
        if row < 4:
            cv.rect(cx + 2, cy + cell_h - 2, col_w - 4, 1, PALE_LINE)
    foot_y = grid_y + 5 * cell_h + 10
    cv.rect(margin, foot_y, inner_w, 3, INK)
    stamp_block(cv, margin, foot_y + 12,
                "ALSO TODAY: UN warns a record El Nino will shape weather "
                "into 2027. Tech giants urge faster encryption upgrades. "
                "Tiger Woods returns. Baseball lockout goes on.",
                2, INK, inner_w, 18)
    cv.rect(margin, foot_y + 52, inner_w, 1, HAIR)
    stamp_centred(cv, foot_y + 62,
                  "All events happened, or were first reported, on "
                  "Friday 4 December 2026.", 2, SOFT)
    return cv


def chunk(kind, payload):
    return (struct.pack(">I", len(payload)) + kind + payload
            + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF))


def save_png(canvas, path):
    raw = bytearray()
    stride = canvas.size * 3
    for yy in range(canvas.size):
        raw.append(0)
        raw += canvas.buf[yy * stride:(yy + 1) * stride]
    header = struct.pack(">IIBBBBB", canvas.size, canvas.size, 8, 2, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))
    with open(path, "wb") as handle:
        handle.write(data)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    save_png(build_page(), os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
