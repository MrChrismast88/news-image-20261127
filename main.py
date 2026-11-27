#!/usr/bin/env python3
"""THE WORLD IN ONE DAY -- a 1024x1024 newspaper front page summing up
27 November 2026 world news. Pure Python 3 standard library only: no PIL,
no network, no external images. Every pictogram is drawn with code.

Run:  python3 main.py [output-path]     (default: /output/entry.png)
"""
import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---- palette ------------------------------------------------------------
PAPER = (247, 242, 228)   # newsprint cream
INK   = (22, 22, 22)      # headline black
RED   = (178, 38, 28)     # kicker red
NAVY  = (28, 52, 92)      # masthead band
BLUE  = (46, 98, 172)
YELLOW = (233, 182, 4)
GREY  = (110, 110, 108)
LIGHT = (228, 220, 198)   # panel tint
SKY   = (176, 204, 228)
CLOUD = (96, 101, 112)
GREEN = (46, 125, 66)
BROWN = (122, 84, 48)

# ---- canvas -------------------------------------------------------------
buf = bytearray(PAPER * (W * H))


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def rect(x, y, w, h, c):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            buf[i], buf[i + 1], buf[i + 2] = c


def frame(x, y, w, h, c, t=2):
    rect(x, y, w, t, c)
    rect(x, y + h - t, w, t, c)
    rect(x, y, t, h, c)
    rect(x + w - t, y, t, h, c)


def line(x0, y0, x1, y1, c):
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def thick_line(x0, y0, x1, y1, c, t=3):
    line(x0, y0, x1, y1, c)
    for k in range(1, t):
        line(x0, y0 + k, x1, y1 + k, c)
        line(x0 + k, y0, x1 + k, y1, c)


def disc(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                px(xx, yy, c)


def ring(cx, cy, r, c, t=3):
    for yy in range(cy - r - t, cy + r + t + 1):
        for xx in range(cx - r - t, cx + r + t + 1):
            d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
            if r - t <= d <= r:
                px(xx, yy, c)


def ellipse(cx, cy, rx, ry, c):
    for yy in range(cy - ry, cy + ry + 1):
        for xx in range(cx - rx, cx + rx + 1):
            if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1:
                px(xx, yy, c)


def poly(points, c):
    """Scanline fill of a simple polygon."""
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for j in range(0, len(xs) - 1, 2):
            for x in range(int(xs[j]), int(xs[j + 1]) + 1):
                px(x, y, c)


# ---- 5x7 bitmap font ----------------------------------------------------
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
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
}

CHAR_W = 5  # glyph columns; advance = 5*scale + scale (1px gap scaled)


def text_w(s, scale):
    return len(s) * (CHAR_W * scale + scale) - scale


def draw_text(s, x, y, scale, c):
    for ch in s:
        g = FONT.get(ch.upper(), FONT[' '])
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits[col] == '1':
                    rect(x + col * scale, y + row * scale, scale, scale, c)
        x += CHAR_W * scale + scale
    return x


def wrap(s, scale, max_w):
    words, lines, cur = s.split(), [], ""
    for wd in words:
        trial = wd if not cur else cur + " " + wd
        if text_w(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_para(s, x, y, scale, c, max_w, lh=None):
    lh = lh or int(7 * scale * 1.45)
    for ln in wrap(s, scale, max_w):
        draw_text(ln, x, y, scale, c)
        y += lh
    return y


def centre(s, cx, y, scale, c):
    draw_text(s, cx - text_w(s, scale) // 2, y, scale, c)


# ---- pictograms (all drawn with code) ------------------------------------
def scene_storm(x, y, w, h):
    """Nor'easter: storm cloud, rain, lightning, leaning power pole."""
    rect(x, y, w, h, SKY)
    rect(x, y + h - 26, w, 26, (52, 68, 54))          # wet ground
    disc(x + 62, y + 58, 34, CLOUD)                   # cloud mass
    disc(x + 108, y + 44, 42, CLOUD)
    disc(x + 158, y + 60, 36, CLOUD)
    disc(x + 200, y + 52, 30, CLOUD)
    rect(x + 40, y + 66, 200, 26, CLOUD)
    for rx in range(x + 50, x + w - 20, 26):          # rain slashes
        thick_line(rx, y + 96, rx - 12, y + 126, BLUE, 3)
    poly([(x + 168, y + 96), (x + 188, y + 96), (x + 172, y + 128),
          (x + 190, y + 128), (x + 158, y + 176), (x + 170, y + 134),
          (x + 154, y + 134)], YELLOW)               # lightning bolt
    thick_line(x + 232, y + 118, x + 244, y + h - 26, BROWN, 4)  # pole
    line(x + 224, y + 122, x + 252, y + 122, BROWN)
    line(x + 232, y + 118, x + 150, y + 150, INK)    # sagging wire
    line(x + 244, y + 120, x + w - 8, y + 138, INK)
    rect(x + 22, y + h - 62, 52, 36, (146, 58, 44))   # dark house
    poly([(x + 18, y + h - 62), (x + 48, y + h - 84), (x + 78, y + h - 62)],
         (90, 40, 32))
    rect(x + 32, y + h - 52, 12, 12, (30, 30, 30))
    rect(x + 56, y + h - 52, 12, 12, (30, 30, 30))


def scene_drone(x, y, w, h):
    """Drone over a Kuwaiti air-defence site, explosion burst."""
    rect(x, y, w, h, SKY)
    disc(x + w - 60, y + 26, 22, YELLOW)              # sun
    rect(x, y + h - 24, w, 24, (176, 158, 118))       # desert ground
    rect(x + 30, y + h - 52, 70, 28, GREY)            # radar building
    line(x + 65, y + h - 52, x + 65, y + h - 74, INK)
    disc(x + 65, y + h - 76, 8, INK)
    # quadcopter drone
    disc(x + 150, y + 34, 7, INK)
    disc(x + 128, y + 26, 7, INK)
    disc(x + 172, y + 26, 7, INK)
    rect(x + 136, y + 30, 28, 12, INK)
    line(x + 128, y + 22, x + 178, y + 22, INK)
    line(x + 132, y + 44, x + 168, y + 44, INK)
    # explosion starburst
    cx, cy = x + 268, y + 56
    for k in range(12):
        import math
        a = k * 3.14159 / 6
        line(cx, cy, int(cx + 30 * (1 if k % 2 == 0 else 0.55) * math.cos(a)),
             int(cy + 30 * (1 if k % 2 == 0 else 0.55) * math.sin(a)), RED)
    disc(cx, cy, 12, (232, 90, 20))
    disc(cx, cy, 6, YELLOW)


def scene_ukraine(x, y, w, h):
    """Ukrainian flag on a pole, missile streak, shield."""
    rect(x, y, w, h, SKY)
    rect(x, y + h - 22, w, 22, GREEN)
    # flag pole + blue/yellow flag
    line(x + 60, y + 16, x + 60, y + h - 22, INK)
    rect(x + 60, y + 16, 120, 24, BLUE)
    rect(x + 60, y + 40, 120, 24, YELLOW)
    # incoming missile streak
    thick_line(x + w - 20, y + 18, x + w - 110, y + 52, RED, 4)
    poly([(x + w - 110, y + 52), (x + w - 96, y + 44), (x + w - 84, y + 56)],
         RED)
    for i in range(3):
        disc(x + w - 60 - i * 18, y + 34 + i * 6, 3, (200, 200, 200))
    # shield with dove-ish check
    poly([(x + 260, y + 18), (x + 330, y + 18), (x + 330, y + 56),
          (x + 295, y + 78), (x + 260, y + 56)], NAVY)
    thick_line(x + 272, y + 46, x + 288, y + 60, (255, 255, 255), 5)
    thick_line(x + 288, y + 60, x + 322, y + 32, (255, 255, 255), 5)


def scene_ecb(x, y, w, h):
    """Bank building + euro coin with star ring."""
    rect(x, y, w, h, LIGHT)
    # bank: pediment + columns
    poly([(x + 40, y + 10), (x + 170, y + 10), (x + 105, y + 34)], NAVY)
    rect(x + 40, y + 34, 130, 6, NAVY)
    for cx in range(x + 52, x + 170, 30):
        rect(cx, y + 40, 12, 32, NAVY)
    rect(x + 36, y + 72, 138, 6, NAVY)
    # euro coin
    disc(x + 300, y + 44, 30, YELLOW)
    ring(x + 300, y + 44, 30, (176, 134, 0), 3)
    draw_text("E", x + 288, y + 30, 2, NAVY)
    rect(x + 282, y + 38, 36, 4, NAVY)
    rect(x + 282, y + 48, 36, 4, NAVY)
    # 12-star arc
    import math
    for k in range(12):
        a = k * 3.14159 / 6 - 3.14159 / 2
        disc(int(x + 396 + 26 * math.cos(a)), int(y + 44 + 26 * math.sin(a)),
             3, YELLOW)


def scene_nz(x, y, w, h):
    """Ballot box with a tick + kiwi bird."""
    rect(x, y, w, h, (214, 232, 214))
    # ballot box
    rect(x + 40, y + 26, 120, 48, (250, 250, 250))
    frame(x + 40, y + 26, 120, 48, INK, 3)
    rect(x + 30, y + 14, 140, 14, RED)
    rect(x + 84, y + 19, 32, 5, INK)
    thick_line(x + 62, y + 52, x + 88, y + 68, GREEN, 6)
    thick_line(x + 88, y + 68, x + 138, y + 34, GREEN, 6)
    # kiwi bird
    ellipse(x + 300, y + 52, 52, 26, BROWN)
    disc(x + 344, y + 36, 16, BROWN)
    poly([(x + 358, y + 32), (x + 388, y + 40), (x + 358, y + 44)], BROWN)
    disc(x + 348, y + 32, 3, INK)
    line(x + 286, y + 74, x + 286, y + 80, INK)
    line(x + 314, y + 74, x + 314, y + 80, INK)
    line(x + 232, y + 80, x + 360, y + 80, GREEN)


def scene_ebola(x, y, w, h):
    """Virus with spikes + rising case bars + medical cross."""
    rect(x, y, w, h, (238, 226, 214))
    cx, cy = x + 70, y + h // 2
    import math
    for k in range(10):
        a = k * 3.14159 / 5
        line(cx, cy, int(cx + 34 * math.cos(a)), int(cy + 34 * math.sin(a)),
             RED)
        disc(int(cx + 38 * math.cos(a)), int(cy + 38 * math.sin(a)), 4, RED)
    disc(cx, cy, 24, RED)
    disc(cx - 7, cy - 7, 5, (255, 120, 100))
    # rising bars
    base = y + h - 14
    for i, bh in enumerate((16, 26, 38, 52)):
        rect(x + 140 + i * 34, base - bh, 24, bh, NAVY)
    line(x + 132, base, x + 288, base, INK)


# ---- layout ----------------------------------------------------------------
def masthead():
    rect(0, 0, W, 8, RED)
    rect(0, 8, W, 118, NAVY)
    centre("THE WORLD IN ONE DAY", W // 2, 28, 6, (255, 255, 255))
    centre("FRIDAY 27 NOVEMBER 2026", W // 2, 90, 3, YELLOW)


def lead():
    x, y, w, h = 24, 136, W - 48, 212
    frame(x, y, w, h, INK, 3)
    scene_storm(x + 3, y + 3, 250, h - 6)
    tx = x + 266
    draw_text("LEAD STORY  -  UNITED STATES", tx, y + 12, 3, RED)
    draw_text("THANKSGIVING STORM", tx, y + 40, 5, INK)
    draw_text("CUTS POWER TO NEARLY", tx, y + 78, 5, INK)
    draw_text("1 MILLION HOMES", tx, y + 116, 5, INK)
    draw_para("900,000+ WITHOUT POWER. 400+ FLIGHTS CANCELLED. PARADE MOVED "
              "TO SATURDAY.", tx, y + 160, 3, INK, w - 282, lh=27)


def cell(x, y, w, h, tag, scene, head_lines, summary):
    frame(x, y, w, h, INK, 2)
    scene(x + 2, y + 2, w - 4, 80)
    draw_text(tag, x + 14, y + 90, 3, RED)
    hy = y + 118
    for hl in head_lines:
        draw_text(hl, x + 14, hy, 3, INK)
        hy += 26
    draw_para(summary, x + 14, y + 172, 3, INK, w - 28, lh=26)


def ebola_strip():
    x, y, w, h = 24, 844, W - 48, 84
    frame(x, y, w, h, INK, 2)
    scene_ebola(x + 2, y + 2, 300, h - 4)
    tx = x + 318
    draw_text("HEALTH  -  CONGO", tx, y + 8, 3, RED)
    draw_text("EBOLA PASSES 12,000 CASES", tx, y + 32, 4, INK)
    draw_text("12,021 CASES, 5,904 DEAD.", tx, y + 62, 3, GREY)


def bottom_strip():
    y = 940
    rect(24, y, W - 48, 3, INK)
    draw_text("ARAMCO REFINERY HIT, 1 WORKER KILLED", 24, y + 10, 3, INK)
    draw_text("ARGENTINA BANS CENTRAL BANK FROM PRINTING MONEY",
              24, y + 36, 3, INK)
    rect(24, 996, W - 48, 3, INK)
    centre("SOURCES: REUTERS / AP / AL JAZEERA", W // 2, 1002, 3, GREY)


def build():
    masthead()
    lead()
    gy1, gy2 = 360, 602
    cw, ch, gap = 476, 230, 24
    cell(24, gy1, cw, ch, "MIDDLE EAST",
         scene_drone,
         ["DRONE ATTACK KILLS", "TWO ITALIANS"],
         "ITALY, KUWAIT BLAME IRAN. TEHRAN DENIES ANY ROLE.")
    cell(24 + cw + gap, gy1, cw, ch, "EUROPE",
         scene_ukraine,
         ["TRUMP TO PUTIN:", "'PULL BACK'"],
         "ZELENSKYY WARNS OF A NEW MASS STRIKE IN DAYS.")
    cell(24, gy2, cw, ch, "EUROPE",
         scene_ecb,
         ["NEW ECB CHIEF:", "DE COS PICKED"],
         "BUDGET TALKS STALL OVER A EUR45BN LOAN FOR UKRAINE.")
    cell(24 + cw + gap, gy2, cw, ch, "PACIFIC",
         scene_nz,
         ["HUNG PARLIAMENT", "IN NEW ZEALAND"],
         "65 OF 130, ONE SHORT OF A MAJORITY.")
    ebola_strip()
    bottom_strip()


# ---- PNG encoder (stdlib only) ---------------------------------------------
def save_png(path):
    raw = bytearray()
    for yy in range(H):
        raw.append(0)  # filter: none
        raw += buf[yy * W * 3:(yy + 1) * W * 3]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    build()
    n = save_png(out)
    print(f"wrote {out}: {W}x{H}, {n} bytes")
