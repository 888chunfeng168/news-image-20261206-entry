# SPDX-License-Identifier: MIT
"""The World Today - front page for Sunday 6 December 2026.

Draws a one-page broadsheet front page (1024x1024 PNG) with pure Python
standard library only: a small raster canvas, a hand-made 5x7 bitmap font,
and a hand-written PNG encoder. No network, no files read, no timestamps,
so two runs produce byte-identical output.
"""

import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 234)
INK = (18, 18, 18)
RED = (163, 22, 33)
BLUE = (27, 58, 92)
GREY = (110, 108, 100)
LIGHT = (232, 226, 214)
ORANGE = (214, 96, 20)
GOLD = (198, 148, 32)
GREEN = (46, 110, 62)
DARK = (32, 32, 38)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows of 5 pixels, '#' = on, '.' = off.

FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".....", ".##..", ".#..."),
    ':': (".....", ".....", ".##..", ".....", ".##..", ".....", "....."),
    ';': (".....", ".....", ".##..", ".....", ".##..", ".#...", "....."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "...#.", "...#.", "..#..", ".#...", "#....", "#...."),
    '&': (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    '%': ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    '$': ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '*': (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
}

_NORMALISE = {
    '\u2013': '-', '\u2014': '-', '\u2019': "'", '\u2018': "'",
    '\u201c': '"', '\u201d': '"', '\u00d7': 'x', '\u00b7': '.',
    '\u00e9': 'E', '\u00e8': 'E', '\u00fc': 'U', '\u00e4': 'A',
}


def _clean(text):
    out = []
    for ch in text:
        ch = _NORMALISE.get(ch, ch)
        out.append(ch.upper() if ch.isalpha() else ch)
    return ''.join(out)


def text_width(text, scale):
    return len(_clean(text)) * 6 * scale - scale


def draw_text(buf, x, y, scale, color, text):
    """Draw text at (x, y); returns the x just past the last glyph."""
    cx = x
    for ch in _clean(text):
        glyph = FONT.get(ch)
        if glyph is None:
            cx += 6 * scale
            continue
        for row, line in enumerate(glyph):
            for col, px in enumerate(line):
                if px == '#':
                    fill_rect(buf, cx + col * scale, y + row * scale,
                              scale, scale, color)
        cx += 6 * scale
    return cx


def draw_text_centred(buf, cx, y, scale, color, text):
    draw_text(buf, cx - text_width(text, scale) // 2, y, scale, color, text)


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines that fit max_width px."""
    words = _clean(text).split(' ')
    lines = []
    cur = ''
    for word in words:
        trial = word if not cur else cur + ' ' + word
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(buf, x, y, max_width, scale, color, text, leading=None):
    """Draw a wrapped paragraph; returns the y just below the last line."""
    if leading is None:
        leading = 9 * scale
    for line in wrap_text(text, max_width, scale):
        draw_text(buf, x, y, scale, color, line)
        y += leading
    return y


# ---------------------------------------------------------------- canvas

def new_canvas():
    buf = bytearray(W * H * 3)
    for i in range(0, len(buf), 3):
        buf[i] = PAPER[0]
        buf[i + 1] = PAPER[1]
        buf[i + 2] = PAPER[2]
    return buf


def _idx(x, y):
    return (y * W + x) * 3


def set_px(buf, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = _idx(x, y)
        buf[i] = color[0]
        buf[i + 1] = color[1]
        buf[i + 2] = color[2]


def fill_rect(buf, x, y, w, h, color):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(color) * (x1 - x0)
    for yy in range(y0, y1):
        i = _idx(x0, yy)
        buf[i:i + len(row)] = row


def hline(buf, x, y, w, color, t=1):
    fill_rect(buf, x, y, w, t, color)


def vline(buf, x, y, h, color, t=1):
    fill_rect(buf, x, y, t, h, color)


def rect(buf, x, y, w, h, color, t=1):
    hline(buf, x, y, w, color, t)
    hline(buf, x, y + h - t, w, color, t)
    vline(buf, x, y, h, color, t)
    vline(buf, x + w - t, y, h, color, t)


def draw_line(buf, x0, y0, x1, y1, color, t=1):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        fill_rect(buf, x0 - t // 2, y0 - t // 2, t, t, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_circle(buf, cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        half = int((r * r - (yy - cy) ** 2) ** 0.5)
        fill_rect(buf, cx - half, yy, half * 2 + 1, 1, color)


def fill_circle_clip(buf, cx, cy, r, color, clip):
    """fill_circle clipped to the rect (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = clip
    for yy in range(max(cy - r, y0), min(cy + r, y1 - 1) + 1):
        half = int((r * r - (yy - cy) ** 2) ** 0.5)
        fill_rect(buf, max(cx - half, x0), yy,
                  min(cx + half, x1 - 1) - max(cx - half, x0) + 1, 1, color)


def circle(buf, cx, cy, r, color, t=2):
    for yy in range(cy - r, cy + r + 1):
        half = int((r * r - (yy - cy) ** 2) ** 0.5)
        for xx in (cx - half, cx + half):
            fill_rect(buf, xx - t // 2, yy - t // 2, t, t, color)


def dashed_hline(buf, x, y, w, color, dash=10, gap=6, t=3):
    xx = x
    while xx < x + w:
        fill_rect(buf, xx, y, min(dash, x + w - xx), t, color)
        xx += dash + gap


# ---------------------------------------------------------------- PNG

def _chunk(kind, data):
    out = struct.pack('>I', len(data)) + kind + data
    out += struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)
    return out


def encode_png(buf):
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += buf[yy * W * 3:(yy + 1) * W * 3]
    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n'
    png += _chunk(b'IHDR', ihdr)
    png += _chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    png += _chunk(b'IEND', b'')
    return png


# ---------------------------------------------------------------- pictures
# Small drawn scenes, one per story, built only from the primitives above.

def draw_firing_squad(buf, x, y, w, h):
    """Dusk parade ground: a row of riflemen facing a lone chair."""
    fill_rect(buf, x, y, w, h, (84, 78, 70))
    fill_rect(buf, x, y + h - 46, w, 46, (52, 48, 44))
    # low sun
    fill_circle(buf, x + w - 40, y + 24, 14, GOLD)
    # horizon
    hline(buf, x, y + h - 46, w, (60, 56, 50), 2)
    # the chair with its target, alone on the right
    cx = x + w - 78
    cy = y + h - 46
    fill_rect(buf, cx - 16, cy - 52, 4, 52, (228, 224, 216))
    fill_rect(buf, cx + 12, cy - 52, 4, 52, (228, 224, 216))
    fill_rect(buf, cx - 20, cy - 30, 44, 4, (228, 224, 216))
    fill_circle(buf, cx - 2, cy - 66, 9, (228, 224, 216))
    circle(buf, cx - 2, cy - 44, 8, RED, 3)
    fill_circle(buf, cx - 2, cy - 44, 3, RED)
    # a row of seven riflemen on the left
    for i in range(7):
        sx = x + 26 + i * 34
        fill_rect(buf, sx - 5, cy - 46, 10, 46, (16, 16, 20))
        fill_circle(buf, sx, cy - 54, 8, (16, 16, 20))
        draw_line(buf, sx + 4, cy - 40, sx + 26, cy - 58, (16, 16, 20), 3)
    draw_text(buf, x + 12, y + h - 24, 1, (228, 224, 216),
              "FORT HOOD, TEXAS - 1:17 P.M.")


def draw_tunnel_fire(buf, x, y, w, h):
    """A tunnel mouth at night, flames and smoke inside."""
    fill_rect(buf, x, y, w, h, (24, 22, 26))
    # tunnel arch, clipped to the panel so it cannot spill over the page
    fill_rect(buf, x + 18, y + 30, w - 36, h - 30, (58, 54, 50))
    fill_circle_clip(buf, x + w // 2, y + 30, (w - 36) // 2, (58, 54, 50),
                     (x, y, x + w, y + h))
    # road
    fill_rect(buf, x + 18, y + h - 34, w - 36, 34, (38, 36, 34))
    dashed_hline(buf, x + w // 2 - 40, y + h - 18, 80, GOLD, 12, 8, 3)
    # flames: three layered triangles
    cx = x + w // 2
    base = y + h - 34
    for (fw, fh, col) in ((86, 74, ORANGE), (60, 54, GOLD),
                          (34, 36, (240, 200, 60))):
        for yy in range(fh):
            half = int(fw * (1 - yy / fh) / 2)
            fill_rect(buf, cx - half, base - yy, half * 2, 1, col)
    # smoke puffs
    for (sx, sy, r) in ((x + 44, y + 34, 14), (x + w - 48, y + 26, 12),
                        (x + w - 78, y + 48, 9)):
        fill_circle(buf, sx, sy, r, (120, 116, 110))
    draw_text(buf, x + 12, y + 8, 1, (220, 216, 208),
              "JIKENG TUNNEL, FUJIAN")


def draw_white_house(buf, x, y, w, h):
    """A white portico with columns and a flag, on a blue morning sky."""
    fill_rect(buf, x, y, w, h, (178, 205, 224))
    fill_rect(buf, x, y + h - 26, w, 26, GREEN)
    # main block
    fill_rect(buf, x + 26, y + 52, w - 52, h - 78, WHITE)
    rect(buf, x + 26, y + 52, w - 52, h - 78, (180, 180, 180), 1)
    # roof and a small pediment
    fill_rect(buf, x + 20, y + 44, w - 40, 8, WHITE)
    for yy in range(12):
        half = int((w // 2 - 90) * (1 - yy / 12))
        fill_rect(buf, x + w // 2 - half, y + 32 + yy, half * 2, 1, WHITE)
    # columns
    for i in range(5):
        cxx = x + 52 + i * ((w - 104) // 4)
        fill_rect(buf, cxx - 6, y + 56, 12, h - 86, (150, 150, 150))
    # windows between the columns
    for i in range(4):
        wx = x + 52 + i * ((w - 104) // 4) + 18
        fill_rect(buf, wx, y + 62, 16, 20, DARK)
    # door
    fill_rect(buf, x + w // 2 - 12, y + h - 62, 24, 36, DARK)
    # flag
    vline(buf, x + w - 34, y + 10, 46, INK, 2)
    fill_rect(buf, x + w - 34, y + 10, 26, 14, RED)
    fill_rect(buf, x + w - 34, y + 17, 26, 4, WHITE)
    # sun
    fill_circle(buf, x + 34, y + 32, 11, GOLD)
    draw_text(buf, x + 12, y + 8, 1, INK, "WASHINGTON")


def draw_bitcoin_chart(buf, x, y, w, h):
    """A falling price line: $82,000 a month ago, under $41,000 now."""
    fill_rect(buf, x, y, w, h, (238, 240, 236))
    rect(buf, x, y, w, h, GREY, 1)
    # grid
    for gy in range(1, 4):
        hline(buf, x + 8, y + gy * h // 4, w - 16, (205, 207, 203), 1)
    pts = [(x + 14, y + 16), (x + w // 4, y + 26), (x + w // 2, y + 44),
           (x + 3 * w // 4, y + 66), (x + w - 16, y + h - 30)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        draw_line(buf, ax, ay, bx, by, RED, 3)
    for (px, py) in pts:
        fill_circle(buf, px, py, 4, RED)
    draw_text(buf, x + 10, y + 4, 1, INK, "$82,000 - NOV")
    draw_text(buf, x + w - 108, y + h - 18, 1, RED, "UNDER $41,000")


def draw_football(buf, x, y, w, h):
    """A green pitch, a ball, and the score in big type."""
    fill_rect(buf, x, y, w, h, GREEN)
    rect(buf, x, y, w, h, WHITE, 2)
    hline(buf, x, y + h // 2, w, WHITE, 2)
    circle(buf, x + w // 2, y + h // 2, 26, WHITE, 2)
    fill_circle(buf, x + w - 60, y + h - 28, 10, WHITE)
    fill_circle(buf, x + w - 60, y + h - 28, 10, INK)
    fill_circle(buf, x + w - 60, y + h - 28, 4, WHITE)
    # goal posts
    fill_rect(buf, x + w - 14, y + 18, 4, 44, WHITE)
    fill_rect(buf, x + w - 14, y + 18, 30, 4, WHITE)
    draw_text(buf, x + 14, y + 10, 3, WHITE, "3-0")
    draw_text(buf, x + 14, y + h - 22, 1, WHITE, "CAICEDO 17'  EMEGHA 82'")


def draw_border(buf, x, y, w, h):
    """Two land masses split by a red dashed frontier and a closed gate."""
    fill_rect(buf, x, y, w, h, (214, 226, 214))
    # land on both sides
    fill_rect(buf, x, y, w // 2 - 8, h, (168, 196, 160))
    fill_rect(buf, x + w // 2 + 8, y, w - w // 2 - 8, h, (196, 196, 168))
    # frontier
    for yy in range(y + 6, y + h - 6, 18):
        fill_rect(buf, x + w // 2 - 2, yy, 4, 10, RED)
    # closed gate
    gx = x + w // 2
    fill_rect(buf, gx - 34, y + h // 2 - 4, 68, 6, INK)
    fill_rect(buf, gx - 34, y + h // 2 - 26, 5, 30, INK)
    fill_rect(buf, gx + 29, y + h // 2 - 26, 5, 30, INK)
    draw_text(buf, x + 12, y + 8, 1, INK, "ESTONIA")
    draw_text(buf, x + w - 76, y + 8, 1, INK, "RUSSIA")
    draw_text(buf, x + 12, y + h - 20, 1, INK, "CLOSED 6 MONTHS")


# ---------------------------------------------------------------- page

def rule(buf, y, t=2, color=INK, x0=28, x1=996):
    hline(buf, x0, y, x1 - x0, color, t)


def kicker(buf, x, y, text, color=RED):
    draw_text(buf, x, y, 2, color, text)
    return y + 22


def story_head(buf, x, y, max_w, text, scale=3):
    lines = wrap_text(text, max_w, scale)
    for line in lines:
        draw_text(buf, x, y, scale, INK, line)
        y += 9 * scale
    return y


def masthead(buf):
    rule(buf, 10, 3)
    draw_text_centred(buf, W // 2, 26, 6, INK, "THE WORLD TODAY")
    draw_text(buf, 28, 30, 2, GREY, "NO. 340")
    draw_text(buf, 996 - text_width("PRICE: ONE DAY", 2), 30, 2, GREY,
              "PRICE: ONE DAY")
    draw_text_centred(buf, W // 2, 78, 2, INK,
                      "SUNDAY 6 DECEMBER 2026  -  ONE DAY IN ONE PICTURE")
    rule(buf, 104, 4)
    rule(buf, 110, 1)


def lead_story(buf):
    y = 126
    y = kicker(buf, 28, y,
               "FIRST U.S. MILITARY EXECUTION SINCE 1961")
    y = story_head(buf, 28, y + 4, 968,
                   "FIRING SQUAD AT FORT HOOD", 6)
    y = draw_para(buf, 28, y + 8, 968, 2, INK,
                  "NIDAL HASAN, THE FORMER ARMY MAJOR WHO KILLED 13 PEOPLE "
                  "AT THE TEXAS BASE IN 2009, WAS PUT TO DEATH BY A "
                  "14-SOLDIER FIRING SQUAD ON SATURDAY.")
    # body column + picture side by side
    y0 = y + 12
    draw_para(buf, 28, y0, 500, 2, INK,
              "FORT HOOD, TEXAS - HASAN, 56, WAS PRONOUNCED DEAD AT 1:17 "
              "P.M., TWO MINUTES AFTER THE VOLLEY, AT THE SAME HOUR HIS "
              "2009 RAMPAGE BEGAN. FOUR SOLDIERS FIRED LIVE ROUNDS, NINE "
              "FIRED BLANKS. FIFTY-FIVE VICTIMS AND FAMILY MEMBERS WATCHED. "
              "THE SUPREME COURT HAD REFUSED A LAST APPEAL HOURS EARLIER.")
    draw_firing_squad(buf, 556, y0, 440, 150)
    return y0 + 150


def middle_row(buf, y):
    rule(buf, y, 2)
    y += 14
    top = y
    # left: China tunnel fire
    y1 = kicker(buf, 28, top, "DISASTER  -  CHINA")
    draw_tunnel_fire(buf, 28, y1 + 4, 460, 110)
    y1 = story_head(buf, 28, y1 + 124, 460, "26 DIE IN CHINA TUNNEL FIRE", 3)
    y1 = draw_para(buf, 28, y1 + 6, 460, 2, INK,
                   "FUJIAN - A TRUCK CAUGHT FIRE IN THE JIKENG TUNNEL LATE "
                   "FRIDAY, TRAPPING A BUS IN THICK SMOKE. TWENTY-TWO DIED "
                   "AT THE SCENE, FOUR MORE IN HOSPITAL.")
    # right: Trump names Waltz
    y2 = kicker(buf, 536, top, "WASHINGTON  -  WHITE HOUSE", BLUE)
    draw_white_house(buf, 536, y2 + 4, 460, 110)
    y2 = story_head(buf, 536, y2 + 124, 460,
                    "TRUMP NAMES WALTZ PRESS SECRETARY", 3)
    y2 = draw_para(buf, 536, y2 + 6, 460, 2, INK,
                   "PRESIDENT DONALD TRUMP HAS PICKED MIKE WALTZ, THE U.S. "
                   "AMBASSADOR TO THE UNITED NATIONS, AS HIS NEXT WHITE "
                   "HOUSE PRESS SECRETARY FROM 1 JANUARY 2027.")
    return max(y1, y2)


def bottom_row(buf, y):
    rule(buf, y, 2)
    y += 14
    top = y
    cols = [
        (28, "MARKETS", RED, draw_bitcoin_chart,
         "BITCOIN SLIDES BELOW $41,000",
         "HALVED IN A MONTH ON AI ENCRYPTION FEARS."),
        (352, "SPORT  -  PREMIER LEAGUE", GREEN, draw_football,
         "CHELSEA ROUT LIVERPOOL 3-0",
         "CHELSEA'S SECOND WIN IN FOUR DAYS."),
        (676, "EUROPE  -  SECURITY", BLUE, draw_border,
         "ESTONIA SHUTS BORDER WITH RUSSIA",
         "ALL LAND CROSSINGS SHUT FOR SIX MONTHS."),
    ]
    bottom = top
    for (x, kick, col, draw, head, body) in cols:
        yy = kicker(buf, x, top, kick, col)
        draw(buf, x, yy + 4, 300, 90)
        yy = story_head(buf, x, yy + 104, 300, head, 2)
        yy = draw_para(buf, x, yy + 4, 300, 2, INK, body)
        bottom = max(bottom, yy)
    return bottom


def ticker_and_footer(buf, y):
    rule(buf, y, 2)
    y += 8
    draw_text(buf, 28, y, 1, RED, "ALSO TODAY:")
    y = draw_para(buf, 28, y + 12, 968, 1, INK,
                  "UK SPY CHIEF SAYS MORE THAN 600,000 RUSSIAN TROOPS HAVE "
                  "BEEN KILLED IN UKRAINE - LOS ANGELES BRACES FOR A "
                  "LIFE-THREATENING WINTER STORM - SPICEJET HALTS FLIGHTS "
                  "UNTIL 10 DECEMBER - MODI MEETS POLICE CHIEFS IN TIRUPATI.")
    rule(buf, y + 8, 1, GREY)
    draw_text_centred(buf, W // 2, y + 16, 1, GREY,
                      "SOURCES: AP, REUTERS, WSJ, CNN, CCTV, SKY NEWS - "
                      "REPORTS OF 5-6 DECEMBER 2026")
    return y


def build():
    buf = new_canvas()
    masthead(buf)
    y = lead_story(buf)
    y = middle_row(buf, y + 10)
    y = bottom_row(buf, y + 10)
    ticker_and_footer(buf, y + 8)
    return buf


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(build())
    with open(os.path.join(out_dir, 'entry.png'), 'wb') as f:
        f.write(png)


if __name__ == '__main__':
    main()
