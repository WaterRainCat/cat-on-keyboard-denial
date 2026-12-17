#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

Renders one 1024x1024 PNG with the Python standard library only:
shapes are rasterized into an RGB buffer at 2x, box-downsampled for
anti-aliased edges, and encoded as PNG by hand (zlib + struct).
A tiny built-in 5x7 bitmap font draws the screen gibberish and the
speech bubble, so no PIL and no font files are needed.

Output path: $OUTPUT_PATH, else /output/entry.png.
"""
import os
import struct
import zlib

W = H = 1024
SS = 2  # supersampling factor

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs, rows top to bottom, '1' = filled pixel.
FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "D": "11100 10010 10001 10001 10001 10010 11100",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "01110 00100 00100 00100 00100 00100 01110",
    "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 10101 01010",
    "X": "10001 01010 00100 00100 00100 01010 10001",
    "Y": "10001 01010 00100 00100 00100 00100 00100",
    "Z": "11111 00001 00010 00100 01000 10000 11111",
    "0": "01110 10001 10011 10101 11001 10001 01110",
    "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00010 00100 01000 11111",
    "3": "11111 00010 00100 00010 00001 10001 01110",
    "4": "00010 00110 01010 10010 11111 00010 00010",
    "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110",
    "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110",
    "9": "01110 10001 10001 01111 00001 00010 01100",
    ";": "00000 00100 00100 00000 00100 00100 01000",
    ",": "00000 00000 00000 00000 00100 00100 01000",
    ".": "00000 00000 00000 00000 00000 00100 00100",
    "!": "00100 00100 00100 00100 00100 00000 00100",
    "?": "01110 10001 00001 00010 00100 00000 00100",
    "'": "00100 00100 01000 00000 00000 00000 00000",
    "+": "00000 00100 00100 01110 00100 00100 00000",
    "=": "00000 00000 11111 00000 11111 00000 00000",
    "-": "00000 00000 00000 01110 00000 00000 00000",
    "/": "00001 00010 00010 00100 01000 01000 10000",
    ":": "00000 00100 00100 00000 00100 00100 00000",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}
FONT = {k: v.split() for k, v in FONT.items()}


def rgb(hexstr):
    h = hexstr.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def lerp(c1, c2, t):
    return tuple(round(a + (b - a) * t) for a, b in zip(c1, c2))


class Canvas:
    """RGB rasterizer; public coordinates are in final-image pixels."""

    def __init__(self, w, h):
        self.w, self.h = w * SS, h * SS
        self.buf = bytearray(self.w * self.h * 3)

    def _px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        x0, y0 = int(x * SS), int(y * SS)
        x1, y1 = int((x + w) * SS), int((y + h) * SS)
        row = bytes(color) * max(0, min(x1, self.w) - max(x0, 0))
        for yy in range(max(y0, 0), min(y1, self.h)):
            i = (yy * self.w + max(x0, 0)) * 3
            self.buf[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, color):
        for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
            t = ((yy / SS - cy) / ry) ** 2
            if t >= 1:
                continue
            half = rx * (1 - t) ** 0.5
            self.rect(cx - half, yy / SS, half * 2, 1 / SS, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def rounded_rect(self, x, y, w, h, r, color):
        self.rect(x + r, y, w - 2 * r, h, color)
        self.rect(x, y + r, w, h - 2 * r, color)
        for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                       (x + r, y + h - r), (x + w - r, y + h - r)):
            self.circle(cx, cy, r, color)

    def polygon(self, pts, color):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
            y = yy / SS
            nodes = []
            for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) / (y2 - y1) * (x2 - x1))
            nodes.sort()
            for a, b in zip(nodes[::2], nodes[1::2]):
                self.rect(a, y, b - a, 1 / SS, color)

    def line(self, x1, y1, x2, y2, width, color):
        steps = max(2, int(((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5 * 2))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                        width / 2, color)

    def polyline(self, pts, width, color):
        for a, b in zip(pts, pts[1:]):
            self.line(a[0], a[1], b[0], b[1], width, color)

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def text(self, x, y, s, scale, color):
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[" "])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        self.rect(x + gx * scale, y + gy * scale,
                                  scale, scale, color)
            x += 6 * scale

    def text_center(self, cx, y, s, scale, color):
        self.text(cx - self.text_width(s, scale) / 2, y, s, scale, color)

    def downsample(self):
        """Box-downsample SSxSS blocks; returns final RGB bytes."""
        out = bytearray(W * H * 3)
        n = SS * SS
        for y in range(H):
            for x in range(W):
                r = g = b = 0
                for dy in range(SS):
                    base = ((y * SS + dy) * self.w + x * SS) * 3
                    for dx in range(SS):
                        i = base + dx * 3
                        r += self.buf[i]
                        g += self.buf[i + 1]
                        b += self.buf[i + 2]
                o = (y * W + x) * 3
                out[o], out[o + 1], out[o + 2] = r // n, g // n, b // n
        return bytes(out)


# ---------------------------------------------------------------- scene
NAVY_TOP, NAVY_BOT = rgb("#1b2a52"), rgb("#0c1226")
BEZEL, BEZEL_EDGE = rgb("#232733"), rgb("#3a4152")
SCREEN_TOP, SCREEN_BOT = rgb("#0a4a42"), rgb("#052e33")
GREEN, CYAN = rgb("#3dff8e"), rgb("#3ee6ff")
YELLOW, PINK_TXT = rgb("#ffe14d"), rgb("#ff8fb2")
DESK_TOP, DESK_BOT = rgb("#7a4a2b"), rgb("#4c2c17")
ORANGE, ORANGE_DARK = rgb("#f79c1d"), rgb("#d97706")
CREAM, OUTLINE = rgb("#fff3dd"), rgb("#5f2d0e")
PINK, BLUSH = rgb("#ff7d9c"), rgb("#ffb3a0")
KEY, KEY_DARK = rgb("#efe9da"), rgb("#2b2f3a")
WHITE, BLACK = rgb("#ffffff"), rgb("#14100c")


def draw(c):
    # Room: navy wall gradient + soft glow behind the monitor.
    for y in range(H):
        c.rect(0, y, W, 1, lerp(NAVY_TOP, NAVY_BOT, y / H))
    c.ellipse(512, 330, 520, 330, rgb("#24366b"))

    # Monitor stand (mostly hidden behind the cat).
    c.rect(472, 540, 80, 190, BEZEL)
    c.ellipse(512, 745, 190, 26, BEZEL)

    # Monitor bezel + screen.
    c.rounded_rect(92, 60, 840, 500, 30, BEZEL_EDGE)
    c.rounded_rect(100, 68, 824, 484, 26, BEZEL)
    for y in range(96, 524):
        c.rect(128, y, 768, 1, lerp(SCREEN_TOP, SCREEN_BOT, (y - 96) / 428))
    # Window chrome: traffic dots + title.
    for i, col in enumerate((rgb("#ff5f57"), rgb("#febc2e"), rgb("#28c840"))):
        c.circle(162 + i * 34, 122, 11, col)
    c.text(280, 108, "UNTITLED.TXT", 4, rgb("#9fe8d8"))

    # The gibberish the cat just typed, glowing.
    lines = [
        ("ASDFJKL;ASDFJKL;", GREEN),
        ("QWERTYUIOP123456", CYAN),
        ("ZXCVBNM,,,,....", GREEN),
        ("PPPPPPPPPP!!!!!!", YELLOW),
        ("CTRL+Z CTRL+Z", PINK_TXT),
    ]
    for i, (s, col) in enumerate(lines):
        y = 158 + i * 66
        c.text(163, y + 3, s, 6, rgb("#06302a"))  # glow shadow
        c.text(160, y, s, 6, col)
    c.rect(160, 492, 26, 40, GREEN)  # blinking cursor block

    # Desk surface.
    for y in range(712, H):
        c.rect(0, y, W, 1, lerp(DESK_TOP, DESK_BOT, (y - 712) / (H - 712)))
    c.rect(0, 712, W, 6, rgb("#96603a"))

    # Mug on the left, mouse on the right (small desk dressing).
    c.rounded_rect(66, 742, 86, 96, 14, rgb("#e4572e"))
    c.ellipse(109, 748, 43, 12, rgb("#5b2d16"))
    c.ellipse(109, 748, 34, 8, rgb("#3a1c0d"))
    c.line(152, 766, 178, 790, 12, rgb("#e4572e"))
    c.line(178, 790, 152, 816, 12, rgb("#e4572e"))
    c.polyline([(92, 724), (98, 702), (90, 680)], 6, rgb("#cfd8ff"))
    c.polyline([(124, 724), (130, 702), (122, 680)], 6, rgb("#cfd8ff"))

    # Tail curling up on the right, behind the body.
    c.polyline([(700, 870), (852, 852), (934, 752), (896, 622)],
               66, OUTLINE)
    c.polyline([(700, 870), (852, 852), (934, 752), (896, 622)],
               52, ORANGE)
    c.circle(894, 616, 27, CREAM)
    for (x1, y1, x2, y2) in ((838, 820, 872, 862), (904, 726, 946, 748),
                             (884, 656, 926, 640)):
        c.line(x1, y1, x2, y2, 13, ORANGE_DARK)

    # Body sitting on the desk, cream belly, side stripes.
    c.ellipse(512, 820, 282, 218, OUTLINE)
    c.ellipse(512, 820, 272, 208, ORANGE)
    c.ellipse(512, 868, 148, 138, CREAM)
    for (x1, y1, x2, y2) in ((268, 760, 330, 782), (262, 828, 326, 840),
                             (756, 760, 694, 782), (762, 828, 698, 840)):
        c.line(x1, y1, x2, y2, 16, ORANGE_DARK)

    # Ears (outline pass, then fill, then pink inners).
    for ear, inner in (
            ([(322, 478), (352, 278), (508, 398)],
             [(362, 440), (380, 330), (462, 398)]),
            ([(702, 478), (672, 278), (516, 398)],
             [(662, 440), (644, 330), (562, 398)])):
        cx = sum(p[0] for p in ear) / 3
        cy = sum(p[1] for p in ear) / 3
        big = [(cx + (x - cx) * 1.09, cy + (y - cy) * 1.09) for x, y in ear]
        c.polygon(big, OUTLINE)
        c.polygon(ear, ORANGE)
        c.polygon(inner, PINK)

    # Head with cheek fluff.
    c.polygon([(300, 560), (238, 640), (318, 652)], OUTLINE)
    c.polygon([(724, 560), (786, 640), (706, 652)], OUTLINE)
    c.ellipse(512, 548, 252, 212, OUTLINE)
    c.ellipse(512, 548, 242, 202, ORANGE)
    c.polygon([(306, 566), (252, 634), (322, 644)], ORANGE)
    c.polygon([(718, 566), (772, 634), (702, 644)], ORANGE)
    # Forehead stripes.
    for x in (452, 512, 572):
        c.line(x, 362, x, 424, 17, ORANGE_DARK)
    c.line(352, 470, 404, 492, 14, ORANGE_DARK)
    c.line(672, 470, 620, 492, 14, ORANGE_DARK)

    # Raised innocent brows.
    c.line(356, 448, 462, 428, 13, OUTLINE)
    c.line(668, 448, 562, 428, 13, OUTLINE)

    # Huge eyes locked on the viewer.
    for cx in (416, 608):
        c.ellipse(cx, 542, 66, 82, OUTLINE)
        c.ellipse(cx, 542, 59, 75, WHITE)
        c.ellipse(cx, 550, 31, 47, BLACK)
        c.circle(cx - 13, 524, 13, WHITE)
        c.circle(cx + 14, 574, 7, WHITE)

    # Blush, muzzle, nose, tiny "o" mouth.
    c.ellipse(332, 632, 44, 23, BLUSH)
    c.ellipse(692, 632, 44, 23, BLUSH)
    c.ellipse(512, 648, 132, 84, CREAM)
    c.polygon([(486, 612), (538, 612), (512, 644)], PINK)
    c.line(512, 644, 512, 656, 6, OUTLINE)
    c.ellipse(512, 682, 17, 21, OUTLINE)
    c.ellipse(512, 686, 10, 13, rgb("#a63d50"))

    # Whiskers.
    for (x1, y1, x2, y2) in ((400, 636, 268, 612), (402, 662, 274, 668),
                             (624, 636, 756, 612), (622, 662, 750, 668)):
        c.line(x1, y1, x2, y2, 6, rgb("#fff8ea"))

    # Caught! Sweat drops either side of the head.
    for cx, cy in ((228, 478), (786, 486)):
        c.polygon([(cx, cy - 34), (cx - 20, cy + 12), (cx + 20, cy + 12)],
                   rgb("#5ec8ff"))
        c.circle(cx, cy + 14, 20, rgb("#5ec8ff"))
        c.circle(cx - 7, cy + 6, 6, WHITE)

    # Keyboard: wide trapezoid across the bottom.
    c.polygon([(64, 852), (960, 852), (1012, 1012), (12, 1012)], OUTLINE)
    c.polygon([(72, 860), (952, 860), (1002, 1004), (22, 1004)], KEY_DARK)
    rows = [(876, 92, 12), (920, 76, 12), (964, 58, 11)]
    labels = ["QWERTYUIOP[]", "ASDFGHJKL;'", "ZXCVBNM,./"]
    for ri, (y, x0, n) in enumerate(rows):
        kw = (1024 - 2 * x0 - (n - 1) * 8) / n
        for i in range(n):
            x = x0 + i * (kw + 8)
            c.rounded_rect(x, y, kw, 36, 7, KEY)
            if i < len(labels[ri]):
                c.text_center(x + kw / 2, y + 11, labels[ri][i], 2,
                              rgb("#6b7280"))
    # Spacebar row peeking at the very bottom.
    c.rounded_rect(322, 994, 380, 24, 8, KEY)

    # Front legs reaching over the keyboard, connecting body to paws.
    c.line(392, 800, 366, 922, 96, OUTLINE)
    c.line(392, 800, 366, 922, 82, ORANGE)
    c.line(632, 800, 658, 922, 96, OUTLINE)
    c.line(632, 800, 658, 922, 82, ORANGE)

    # Glowing keys under the paws + the paws themselves, planted.
    for cx, glow in ((366, rgb("#ff5f57")), (658, rgb("#28c840"))):
        c.ellipse(cx, 934, 96, 50, glow)
        c.ellipse(cx, 934, 84, 42, OUTLINE)
        c.ellipse(cx, 930, 76, 38, ORANGE)
        for dx in (-42, -14, 14, 42):  # toe beans
            c.ellipse(cx + dx, 952, 11, 9, PINK)
        for dx in (-28, 0, 28):  # toe separations
            c.line(cx + dx, 906, cx + dx, 936, 6, ORANGE_DARK)

    # Speech bubble: the denial.
    c.polygon([(706, 176), (636, 306), (772, 196)], BLACK)
    c.polygon([(710, 182), (652, 292), (764, 194)], WHITE)
    c.ellipse(802, 122, 206, 98, BLACK)
    c.ellipse(802, 122, 198, 90, WHITE)
    c.text_center(802, 62, "WASN'T", 8, BLACK)
    c.text_center(802, 130, "ME!", 8, rgb("#e4572e"))


# ---------------------------------------------------------------- PNG out
def write_png(path, pixels):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    raw = b"".join(b"\x00" + pixels[y * W * 3:(y + 1) * W * 3]
                   for y in range(H))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def validate(path):
    with open(path, "rb") as f:
        data = f.read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    assert data[12:16] == b"IHDR", "missing IHDR"
    w, h = struct.unpack(">II", data[16:24])
    assert (w, h) == (W, H), f"dimensions {w}x{h}, expected {W}x{H}"
    assert w <= 1024 and h <= 1024, "over 1024x1024 gate"
    assert len(data) <= 1024 * 1024, "over 1 MiB gate"
    return w, h, len(data)


def main():
    out = os.environ.get("OUTPUT_PATH") or "/output/entry.png"
    canvas = Canvas(W, H)
    draw(canvas)
    write_png(out, canvas.downsample())
    w, h, size = validate(out)
    print(f"wrote {out}: {w}x{h} PNG, {size} bytes "
          f"({size / 1024:.1f} KiB), gates OK")


if __name__ == "__main__":
    main()
