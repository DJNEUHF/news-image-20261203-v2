"""News image v2: THE WORLD IN ONE DAY -- Thursday 3 December 2026.

A 1024x1024 newspaper-style front-page infographic, drawn entirely with
PIL primitives (no photos, no network, no randomness, no clock), so two
runs produce byte-identical PNGs.

Layout contract (see LAYOUT.md in news-image-1203-v2/):
  header 0-88 | timeline 96-124 | 3 big cards 132-352
  13 small cards 360-688 | number strip 696-722
  map + ALSO list 730-982 | footer 988-1020

This file is written in stages by several agents. Agent A wrote the
skeleton, helpers, header, timeline, the three big-card scenes, the
big-card layout and the first working main(). Agents B and C append
the small-card grid, number strip, map, ALSO list and footer, and only
add calls inside main() -- they do not edit the lines below.
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
BG = (248, 246, 240)
HEADER = (18, 32, 62)
GOLD = (255, 210, 63)
CARD = (255, 255, 255)
CARD_EDGE = (210, 205, 195)
INK = (25, 25, 25)
SUB = (70, 70, 70)
FOOT = (120, 115, 105)
CONFIRMED = (18, 120, 90)
REPORTED = (180, 110, 20)

FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

_FONT_CACHE = {}


def F(size, bold=False):
    """Return a cached DejaVu font of the given size."""
    key = (size, bold)
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(
            FONT_BOLD if bold else FONT_REG, size
        )
    return _FONT_CACHE[key]


def wrap(text, font, max_w):
    """Word-wrap text to fit max_w pixels; return a list of lines."""
    lines = []
    for para in text.split("\n"):
        cur = ""
        for word in para.split(" "):
            trial = word if not cur else cur + " " + word
            if font.getlength(trial) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def tag_chip(d, x, y, status):
    """Draw a small status badge (rounded rect + white bold text)."""
    color = CONFIRMED if status == "CONFIRMED" else REPORTED
    font = F(9, True)
    tw = font.getlength(status)
    w = int(tw) + 14
    h = 16
    d.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=color)
    d.text((x + 7, y + 3), status, font=font, fill=(255, 255, 255))


def draw_header(d):
    """Deep-blue masthead band, y 0-88."""
    d.rectangle([0, 0, W, 88], fill=HEADER)
    d.text((24, 12), "THE WORLD IN ONE DAY", font=F(42, True),
           fill=(255, 255, 255))
    d.text((24, 58), "Thursday 3 December 2026", font=F(20, True),
           fill=GOLD)


def draw_timeline(d):
    """All-day UTC timeline, y 96-124."""
    d.text((1000, 96), "ALL TIMES UTC", font=F(10), fill=SUB, anchor="ra")
    d.line([(24, 112), (1000, 112)], fill=(190, 185, 175), width=2)
    dots = [24, 268, 512, 756, 1000]
    labels = ["00:00", "06:00", "12:00", "18:00", "24:00 UTC"]
    for cx, label in zip(dots, labels):
        d.ellipse([cx - 5, 112 - 5, cx + 5, 112 + 5], fill=HEADER)
        if cx == 1000:
            # Centring would clip "24:00 UTC" past the right edge.
            d.text((cx, 120), label, font=F(11), fill=SUB, anchor="ra")
        else:
            d.text((cx, 120), label, font=F(11), fill=SUB, anchor="ma")


def scene_kyiv(d, x, y, w, h):
    """Kyiv skyline under attack: dusk sky, church dome, smoke, flames,
    and a small drone. Draws only inside (x, y, w, h)."""
    # Sky and ground bands.
    d.rectangle([x, y, x + w, y + 92], fill=(38, 52, 66))
    d.rectangle([x, y + 92, x + w, y + h], fill=(18, 24, 32))
    d.line([(x, y + 92), (x + w, y + 92)], fill=(10, 14, 20), width=2)
    # Skyline silhouettes (left two thirds), bases on the ground line.
    buildings = [
        (0, 22, 58), (24, 16, 48), (42, 26, 66), (70, 14, 52),
        (86, 18, 62), (106, 24, 44), (132, 16, 58), (150, 22, 70),
        (174, 14, 50), (190, 24, 60), (216, 18, 54),
    ]
    for bx, bw, top in buildings:
        d.rectangle([x + bx, y + top, x + bx + bw, y + 92],
                    fill=(14, 20, 28))
    # Church tower with a golden dome, centre-left.
    d.rectangle([x + 88, y + 55, x + 102, y + 92], fill=(14, 20, 28))
    d.pieslice([x + 78, y + 36, x + 112, y + 58], 180, 360,
               fill=(212, 175, 55))
    d.rectangle([x + 78, y + 55, x + 112, y + 58], fill=(212, 175, 55))
    d.line([(x + 95, y + 26), (x + 95, y + 38)], fill=(212, 175, 55),
           width=2)
    d.line([(x + 90, y + 31), (x + 100, y + 31)], fill=(212, 175, 55),
           width=2)
    # A few lit windows.
    for wx, wy in [(8, 66), (30, 56), (50, 74), (76, 60), (110, 52),
                   (138, 66), (156, 76), (180, 58), (196, 68), (222, 62)]:
        d.rectangle([x + wx, y + wy, x + wx + 3, y + wy + 4],
                    fill=(232, 196, 106))
    # Smoke column rising from the fire on the right.
    smoke = [(228, 52, 262, 78), (238, 34, 276, 62), (250, 18, 292, 48),
             (262, 6, 306, 34), (246, 44, 282, 70), (270, 26, 308, 52)]
    for sx0, sy0, sx1, sy1 in smoke:
        d.ellipse([x + sx0, y + sy0, x + sx1, y + sy1],
                  fill=(96, 102, 112))
    d.ellipse([x + 250, y + 18, x + 292, y + 48], fill=(138, 148, 160))
    # Flames: red base, orange middle, yellow core, pointed tongues.
    d.ellipse([x + 235, y + 70, x + 300, y + 105], fill=(198, 40, 40))
    d.polygon([(x + 240, y + 100), (x + 252, y + 58), (x + 264, y + 100)],
              fill=(255, 122, 0))
    d.polygon([(x + 262, y + 100), (x + 276, y + 50), (x + 290, y + 100)],
              fill=(255, 122, 0))
    d.ellipse([x + 248, y + 72, x + 288, y + 104], fill=(255, 122, 0))
    d.polygon([(x + 256, y + 100), (x + 266, y + 62), (x + 276, y + 100)],
              fill=(255, 209, 102))
    d.polygon([(x + 272, y + 100), (x + 280, y + 68), (x + 288, y + 100)],
              fill=(255, 209, 102))
    # Sparks above the fire.
    for sx, sy in [(232, 44), (246, 34), (262, 26), (282, 30), (296, 42),
                   (306, 56), (240, 58), (300, 66)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2],
                  fill=(255, 176, 0))
    # Small quadcopter drone, upper centre.
    d.ellipse([x + 178, y + 24, x + 194, y + 30], fill=(47, 62, 70))
    for rx, ry in [(165, 20), (205, 20), (165, 34), (205, 34)]:
        d.line([(x + 186, y + 27), (x + rx, y + ry)], fill=(120, 130, 140),
               width=1)
        d.ellipse([x + rx - 5, y + ry - 1, x + rx + 5, y + ry + 1],
                  fill=(170, 182, 194))
    d.rectangle([x + 184, y + 30, x + 188, y + 34], fill=(31, 41, 51))
    d.line([(x + 156, y + 22), (x + 148, y + 22)], fill=(170, 182, 194),
           width=1)
    d.line([(x + 214, y + 32), (x + 222, y + 32)], fill=(170, 182, 194),
           width=1)


def scene_train(d, x, y, w, h):
    """Green train crossing mountains, flying Chinese and North Korean
    flags. Draws only inside (x, y, w, h)."""
    # Sky, far and near mountains, grassy ground.
    d.rectangle([x, y, x + w, y + 70], fill=(191, 227, 242))
    d.polygon([(x, y + 75), (x + 40, y + 38), (x + 80, y + 68),
               (x + 120, y + 42), (x + 170, y + 70), (x + 220, y + 36),
               (x + 270, y + 66), (x + 325, y + 48), (x + 325, y + 95),
               (x, y + 95)], fill=(127, 160, 143))
    d.polygon([(x, y + 95), (x + 55, y + 58), (x + 110, y + 88),
               (x + 180, y + 60), (x + 240, y + 86), (x + 300, y + 62),
               (x + 325, y + 80), (x + 325, y + 95)],
              fill=(79, 111, 95))
    d.rectangle([x, y + 88, x + w, y + h], fill=(107, 143, 94))
    # Railway sleepers and rails.
    for sx in range(8, 325, 17):
        d.line([(x + sx, y + 98), (x + sx, y + 108)], fill=(107, 79, 58),
               width=3)
    d.line([(x, y + 100), (x + w, y + 100)], fill=(58, 58, 58), width=2)
    d.line([(x, y + 106), (x + w, y + 106)], fill=(58, 58, 58), width=2)
    # Flags on the roof: China (left) and North Korea (right).
    d.line([(x + 105, y + 38), (x + 105, y + 64)], fill=(85, 85, 85),
           width=2)
    d.rectangle([x + 108, y + 38, x + 138, y + 56], fill=(222, 41, 16))
    d.ellipse([x + 112, y + 41, x + 118, y + 47], fill=(255, 222, 0))
    for sx, sy in [(122, 42), (126, 46), (122, 50), (127, 42)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2],
                  fill=(255, 222, 0))
    d.line([(x + 150, y + 38), (x + 150, y + 64)], fill=(85, 85, 85),
           width=2)
    d.rectangle([x + 153, y + 38, x + 183, y + 56], fill=(237, 28, 39))
    d.rectangle([x + 153, y + 38, x + 183, y + 42], fill=(2, 79, 162))
    d.rectangle([x + 153, y + 52, x + 183, y + 56], fill=(2, 79, 162))
    d.rectangle([x + 153, y + 42, x + 183, y + 45], fill=(255, 255, 255))
    d.rectangle([x + 153, y + 49, x + 183, y + 52], fill=(255, 255, 255))
    d.ellipse([x + 155, y + 42, x + 165, y + 52], fill=(255, 255, 255))
    d.ellipse([x + 158, y + 45, x + 162, y + 49], fill=(237, 28, 39))
    # Train body and nose.
    d.rounded_rectangle([x + 45, y + 64, x + 235, y + 96], radius=6,
                        fill=(46, 125, 50), outline=(27, 94, 32), width=2)
    d.polygon([(x + 225, y + 64), (x + 268, y + 60), (x + 285, y + 70),
               (x + 285, y + 96), (x + 225, y + 96)],
              fill=(46, 125, 50))
    d.line([(x + 225, y + 64), (x + 268, y + 60), (x + 285, y + 70)],
           fill=(27, 94, 32), width=2)
    d.line([(x + 285, y + 70), (x + 285, y + 96)], fill=(27, 94, 32),
           width=2)
    # Roof line and yellow waist stripe.
    d.line([(x + 47, y + 64), (x + 233, y + 64)], fill=(27, 94, 32),
           width=2)
    d.rectangle([x + 50, y + 72, x + 280, y + 78], fill=(242, 193, 78))
    # Windows and the front cab window.
    for wx in range(55, 215, 17):
        d.rectangle([x + wx, y + 81, x + wx + 10, y + 91],
                    fill=(167, 216, 240), outline=(27, 94, 32), width=1)
    d.polygon([(x + 250, y + 66), (x + 272, y + 66), (x + 278, y + 76),
               (x + 250, y + 76)], fill=(167, 216, 240),
              outline=(27, 94, 32))
    # Wheels with grey hubs.
    for wx in [70, 95, 120, 145, 170, 195, 245, 265]:
        d.ellipse([x + wx - 6, y + 94, x + wx + 6, y + 106],
                  fill=(31, 31, 31))
        d.ellipse([x + wx - 2, y + 98, x + wx + 2, y + 102],
                  fill=(160, 160, 160))


def scene_climate(d, x, y, w, h):
    """Temperature anomaly bars; every month below 2 C except the
    November 2026 bar at 2.05 C, which crosses the red 2 C line.
    Draws only inside (x, y, w, h)."""
    d.rectangle([x, y, x + w, y + h], fill=(247, 247, 242))

    def ty(v):
        # 0 C -> y+100, 2.5 C -> y+20.
        return int(y + 100 - v * 32)

    # Light gridlines at 0, 1 and 2 C.
    for v in (0.0, 1.0, 2.0):
        d.line([(x + 32, ty(v)), (x + 315, ty(v))], fill=(208, 208, 208),
               width=1)
    # Ordinary monthly bars, all below the 2 C line.
    values = [0.9, 1.1, 1.0, 1.3, 1.2, 1.5, 1.4, 1.7, 1.6]
    for i, v in enumerate(values):
        bx = x + 45 + i * 20
        d.rectangle([bx, ty(v), bx + 14, y + 100], fill=(127, 167, 201),
                    outline=(63, 95, 122), width=1)
    # Red 2 C threshold line across the plot.
    d.line([(x + 32, ty(2.0)), (x + 315, ty(2.0))], fill=(214, 40, 40),
           width=2)
    d.text((x + 312, ty(2.0) - 14), "2°C", font=F(10, True),
           fill=(214, 40, 40), anchor="ra")
    # Highlight bar: November 2026, 2.05 C, crossing the line.
    hx = x + 235
    d.rectangle([hx, ty(2.05), hx + 18, y + 100], fill=(228, 87, 46),
                outline=(140, 29, 24), width=2)
    d.rectangle([hx - 2, ty(2.05) - 3, hx + 20, ty(2.05)],
                fill=(255, 209, 102))
    d.text((hx + 9, ty(2.05) - 18), "2.05°C", font=F(11, True),
           fill=(140, 29, 24), anchor="ma")
    # Axes and tick labels.
    d.line([(x + 32, y + 18), (x + 32, y + 100)], fill=(51, 51, 51),
           width=2)
    d.line([(x + 32, y + 100), (x + 315, y + 100)], fill=(51, 51, 51),
           width=2)
    for v, label in ((0.0, "0"), (1.0, "1"), (2.0, "2")):
        d.line([(x + 28, ty(v)), (x + 32, ty(v))], fill=(51, 51, 51),
               width=1)
        d.text((x + 24, ty(v)), label, font=F(9), fill=SUB, anchor="rm")
    d.text((x + 173, y + 104), "°C above pre-industrial", font=F(9),
           fill=SUB, anchor="ma")


BIG_CARDS = [
    {
        "tag": "UKRAINE",
        "title": "Russian strikes kill 25",
        "body": ("German Embassy in Kyiv damaged; Kharkiv bus station "
                 "strike kills 6. Rubio warns the war risks spreading."),
        "source": "BBC / Al Jazeera",
        "status": "CONFIRMED",
        "scene": scene_kyiv,
    },
    {
        "tag": "CHINA",
        "title": "Kim meets Xi in Beijing",
        "body": ("Red-carpet welcome for Kim Jong Un; China agrees to "
                 "strengthen ties on a 'momentous' visit."),
        "source": "Japan Times",
        "status": "CONFIRMED",
        "scene": scene_train,
    },
    {
        "tag": "CLIMATE",
        "title": "November first tops 2°C",
        "body": ("2.05°C above pre-industrial, a first for any month; "
                 "Nov 28 hit 2.3°C amid a strong El Niño."),
        "source": "Copernicus / AFP",
        "status": "CONFIRMED",
        "scene": scene_climate,
    },
]

BIG_X = [16, 349, 682]
BIG_Y = 132
BIG_W = 325
BIG_H = 220
SCENE_H = 118


def draw_big_cards(d):
    """Three big cards, y 132-352: scene on top, text below."""
    for cx, card in zip(BIG_X, BIG_CARDS):
        d.rectangle([cx, BIG_Y, cx + BIG_W, BIG_Y + BIG_H], fill=CARD,
                    outline=CARD_EDGE, width=1)
        card["scene"](d, cx, BIG_Y, BIG_W, SCENE_H)
        # Title: kicker + headline, at most 2 lines from y=256.
        title = card["tag"] + " · " + card["title"]
        title_lines = wrap(title, F(16, True), BIG_W - 24)[:2]
        ty = 256
        for line in title_lines:
            d.text((cx + 12, ty), line, font=F(16, True), fill=INK)
            ty += 20
        # Body, at most 3 lines (line height 14 keeps the 3rd line
        # clear of the source line at the card bottom).
        body_lines = wrap(card["body"], F(12), BIG_W - 24)[:3]
        by = 296
        for line in body_lines:
            d.text((cx + 12, by), line, font=F(12), fill=SUB)
            by += 14
        # Source line at the bottom, status chip bottom-right.
        d.text((cx + 12, 340), card["source"], font=F(10), fill=FOOT)
        chip_w = int(F(9, True).getlength(card["status"])) + 14
        tag_chip(d, cx + BIG_W - 12 - chip_w, 334, card["status"])


def scene_court(d, x, y, w, h):
    """Courthouse with columns (left) and a gavel (right)."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 216))
    d.rectangle([x, y + 32, x + w, y + h], fill=(214, 204, 184))
    # Courthouse: triangular pediment, four columns, stepped base.
    d.polygon([(x + 10, y + 20), (x + 36, y + 6), (x + 62, y + 20)],
              fill=(176, 158, 120))
    d.ellipse([x + 34, y + 11, x + 38, y + 15], fill=(138, 116, 78))
    for cx in (14, 26, 38, 50):
        d.rectangle([x + cx, y + 20, x + cx + 4, y + 30],
                    fill=(200, 184, 146))
    d.rectangle([x + 8, y + 30, x + 64, y + 33], fill=(138, 116, 78))
    # Gavel: angled head, handle, and knock ripples.
    d.polygon([(x + 118, y + 8), (x + 140, y + 14), (x + 136, y + 22),
               (x + 114, y + 16)], fill=(107, 74, 46))
    d.line([(x + 124, y + 16), (x + 142, y + 30)], fill=(139, 101, 53),
           width=3)
    d.arc([x + 146, y + 6, x + 162, y + 22], 300, 60,
          fill=(176, 154, 114), width=1)
    d.arc([x + 152, y + 2, x + 170, y + 26], 300, 60,
          fill=(176, 154, 114), width=1)
    d.rectangle([x + 128, y + 31, x + 150, y + 33], fill=(176, 154, 114))


def scene_chip(d, x, y, w, h):
    """Microchip (left) and the Capitol dome (right)."""
    d.rectangle([x, y, x + w, y + h], fill=(30, 42, 68))
    d.rectangle([x, y + 30, x + w, y + h], fill=(20, 28, 48))
    # Chip body, inner die, bright core, and pins on all sides.
    d.rectangle([x + 14, y + 10, x + 48, y + 30], fill=(47, 158, 143))
    d.rectangle([x + 20, y + 16, x + 42, y + 24], fill=(30, 107, 96))
    d.rectangle([x + 27, y + 18, x + 35, y + 22], fill=(127, 232, 216))
    for py in (14, 20, 26):
        d.line([(x + 8, y + py), (x + 14, y + py)], fill=(200, 214, 229),
               width=1)
        d.line([(x + 48, y + py), (x + 54, y + py)], fill=(200, 214, 229),
               width=1)
    for px in (20, 28, 36):
        d.line([(x + px, y + 4), (x + px, y + 10)], fill=(200, 214, 229),
               width=1)
        d.line([(x + px, y + 30), (x + px, y + 34)], fill=(200, 214, 229),
               width=1)
    # Capitol dome on a drum, with side wings and a flag.
    d.pieslice([x + 92, y + 4, x + 132, y + 26], 180, 360,
               fill=(143, 163, 196))
    d.rectangle([x + 96, y + 22, x + 128, y + 28], fill=(94, 110, 140))
    d.rectangle([x + 70, y + 24, x + 96, y + 30], fill=(94, 110, 140))
    d.rectangle([x + 128, y + 24, x + 154, y + 30], fill=(94, 110, 140))
    for cx in (76, 82, 88, 136, 142, 148):
        d.line([(x + cx, y + 25), (x + cx, y + 30)], fill=(58, 70, 96),
               width=1)
    d.rectangle([x + 66, y + 30, x + 158, y + 33], fill=(58, 70, 96))
    d.line([(x + 112, y + 0), (x + 112, y + 5)], fill=(200, 214, 229),
           width=1)
    d.rectangle([x + 112, y + 0, x + 118, y + 3], fill=(200, 60, 60))
    for wx, wy in [(74, 26), (80, 26), (140, 26), (146, 26)]:
        d.rectangle([x + wx, y + wy, x + wx + 2, y + wy + 2],
                    fill=(240, 200, 96))


def scene_riyadh(d, x, y, w, h):
    """Riyadh towers at dusk with a missile trail overhead."""
    d.rectangle([x, y, x + w, y + 12], fill=(43, 35, 64))
    d.rectangle([x, y + 12, x + w, y + 24], fill=(110, 58, 82))
    d.rectangle([x, y + 24, x + w, y + h], fill=(201, 106, 59))
    # Kingdom Centre-style tower and two side towers.
    d.polygon([(x + 30, y + 28), (x + 38, y + 6), (x + 56, y + 6),
               (x + 64, y + 28)], fill=(58, 46, 79))
    d.line([(x + 38, y + 5), (x + 56, y + 5)], fill=(216, 142, 74),
           width=2)
    d.rectangle([x + 68, y + 14, x + 76, y + 28], fill=(58, 46, 79))
    d.rectangle([x + 80, y + 18, x + 87, y + 28], fill=(58, 46, 79))
    for wx, wy in [(40, 12), (48, 16), (42, 20), (50, 22), (70, 18),
                   (81, 22)]:
        d.rectangle([x + wx, y + wy, x + wx + 2, y + wy + 3],
                    fill=(232, 160, 80))
    d.line([(x, y + 28), (x + w, y + 28)], fill=(232, 176, 112), width=1)
    # Stars, then the dotted missile trail and its warhead.
    for sx, sy in [(100, 4), (150, 8), (170, 16)]:
        d.ellipse([x + sx, y + sy, x + sx + 1, y + sy + 1],
                  fill=(242, 233, 222))
    for i in range(10):
        px = 186 - i * 7
        py = 4 + i
        d.ellipse([x + px, y + py, x + px + 2, y + py + 2],
                  fill=(242, 233, 222))
    d.polygon([(x + 118, y + 12), (x + 110, y + 9), (x + 110, y + 15)],
              fill=(242, 233, 222))
    d.ellipse([x + 184, y + 2, x + 189, y + 7], fill=(255, 140, 60))


def scene_boat(d, x, y, w, h):
    """An overturned migrant boat in rough seas."""
    d.rectangle([x, y, x + w, y + 20], fill=(159, 180, 196))
    d.rectangle([x, y + 20, x + w, y + h], fill=(51, 86, 107))
    # Hull upside down, keel line, and a broken bow.
    d.polygon([(x + 56, y + 26), (x + 66, y + 16), (x + 96, y + 16),
               (x + 106, y + 26)], fill=(176, 65, 62))
    d.line([(x + 81, y + 17), (x + 81, y + 25)], fill=(122, 42, 40),
           width=2)
    d.polygon([(x + 106, y + 24), (x + 114, y + 19), (x + 114, y + 26)],
              fill=(138, 52, 50))
    # Wave crests and spray.
    for ax, ay in [(8, 24), (40, 27), (72, 24), (104, 27), (136, 24),
                   (160, 27)]:
        d.arc([x + ax, y + ay, x + ax + 24, y + ay + 8], 180, 360,
              fill=(220, 233, 239), width=1)
    for sx, sy in [(52, 22), (110, 22), (60, 28), (100, 28)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2],
                  fill=(220, 233, 239))
    # A distant sail on the horizon.
    d.polygon([(x + 140, y + 14), (x + 148, y + 4), (x + 148, y + 14)],
              fill=(122, 147, 166))


def scene_parliament(d, x, y, w, h):
    """Knesset-style parliament building with a central dome."""
    d.rectangle([x, y, x + w, y + 30], fill=(216, 222, 230))
    d.rectangle([x, y + 30, x + w, y + h], fill=(185, 194, 204))
    # Central tower and dome, stepped wings on both sides.
    d.rectangle([x + 86, y + 10, x + 106, y + 30], fill=(233, 228, 216),
                outline=(110, 118, 132), width=1)
    d.pieslice([x + 88, y + 2, x + 104, y + 12], 180, 360,
               fill=(140, 147, 160))
    d.rectangle([x + 62, y + 17, x + 86, y + 30], fill=(233, 228, 216),
                outline=(110, 118, 132), width=1)
    d.rectangle([x + 106, y + 17, x + 130, y + 30], fill=(233, 228, 216),
                outline=(110, 118, 132), width=1)
    d.rectangle([x + 42, y + 23, x + 62, y + 30], fill=(220, 214, 200),
                outline=(110, 118, 132), width=1)
    d.rectangle([x + 130, y + 23, x + 150, y + 30], fill=(220, 214, 200),
                outline=(110, 118, 132), width=1)
    # Flag on the dome, colonnade lines, and a triangular doorway.
    d.line([(x + 96, y + 0), (x + 96, y + 3)], fill=(110, 118, 132),
           width=1)
    d.rectangle([x + 96, y + 0, x + 102, y + 3], fill=(176, 65, 62))
    for cx in (68, 76, 84, 112, 120, 128):
        d.line([(x + cx, y + 20), (x + cx, y + 30)], fill=(154, 162, 174),
               width=1)
    d.polygon([(x + 92, y + 22), (x + 96, y + 18), (x + 100, y + 22)],
              fill=(85, 96, 110))
    d.rectangle([x + 94, y + 24, x + 98, y + 30], fill=(85, 96, 110))
    # Three steps at the base.
    for sy, sx0, sx1 in [(31, 40, 152), (33, 36, 156), (35, 32, 160)]:
        d.line([(x + sx0, y + sy), (x + sx1, y + sy)],
               fill=(110, 118, 132), width=1)


def scene_laptop(d, x, y, w, h):
    """A laptop under attack, with a warning triangle."""
    d.rectangle([x, y, x + w, y + h], fill=(34, 38, 46))
    # Screen (skewed), code lines, and keyboard base.
    d.polygon([(x + 18, y + 8), (x + 62, y + 6), (x + 62, y + 26),
               (x + 18, y + 28)], fill=(88, 166, 255))
    for lx, ly, lw in [(24, 12, 26), (24, 16, 20), (24, 20, 14)]:
        d.line([(x + lx, y + ly), (x + lx + lw, y + ly)],
               fill=(30, 58, 110), width=2)
    d.polygon([(x + 14, y + 28), (x + 66, y + 28), (x + 70, y + 33),
               (x + 10, y + 33)], fill=(58, 64, 72))
    d.line([(x + 16, y + 30), (x + 64, y + 30)], fill=(120, 128, 138),
           width=1)
    d.ellipse([x + 56, y + 8, x + 58, y + 10], fill=(255, 255, 255))
    # Warning triangle with an exclamation mark.
    d.polygon([(x + 118, y + 30), (x + 140, y + 30), (x + 129, y + 10)],
              fill=(245, 197, 66), outline=(26, 26, 26))
    d.line([(x + 129, y + 16), (x + 129, y + 23)], fill=(26, 26, 26),
           width=2)
    d.ellipse([x + 128, y + 25, x + 130, y + 27], fill=(26, 26, 26))
    d.line([(x + 112, y + 14), (x + 116, y + 18)], fill=(245, 197, 66),
           width=1)
    d.line([(x + 146, y + 14), (x + 142, y + 18)], fill=(245, 197, 66),
           width=1)


def scene_ai_orb(d, x, y, w, h):
    """A glowing AI orb on an orbit, in deep space."""
    d.rectangle([x, y, x + w, y + h], fill=(13, 16, 36))
    for sx, sy in [(10, 6), (30, 26), (160, 8), (180, 24), (140, 30)]:
        d.ellipse([x + sx, y + sy, x + sx + 1, y + sy + 1],
                  fill=(138, 147, 184))
    # Four concentric layers: halo, mid glow, bright shell, white core.
    d.ellipse([x + 72, y + 2, x + 120, y + 34], fill=(42, 47, 110))
    d.ellipse([x + 80, y + 7, x + 112, y + 29], fill=(74, 95, 217))
    d.ellipse([x + 87, y + 12, x + 105, y + 24], fill=(157, 184, 255))
    d.ellipse([x + 91, y + 15, x + 101, y + 21], fill=(255, 255, 255))
    # Flat orbit ring with a small satellite dot, plus light rays.
    d.arc([x + 68, y + 9, x + 124, y + 27], 20, 160,
          fill=(110, 127, 217), width=1)
    d.ellipse([x + 118, y + 11, x + 120, y + 13], fill=(232, 240, 255))
    for rx0, ry0, rx1, ry1 in [(66, 18, 70, 18), (122, 18, 126, 18),
                               (76, 2, 79, 5), (113, 31, 116, 34)]:
        d.line([(x + rx0, y + ry0), (x + rx1, y + ry1)],
               fill=(157, 184, 255), width=1)


def scene_music(d, x, y, w, h):
    """Headphones (left) and two eighth notes (right)."""
    d.rectangle([x, y, x + w, y + h], fill=(36, 27, 51))
    # Sound-wave arcs behind the notes.
    d.arc([x + 64, y + 4, x + 96, y + 32], 300, 60, fill=(58, 46, 82),
          width=2)
    d.arc([x + 72, y + 8, x + 104, y + 28], 300, 60, fill=(58, 46, 82),
          width=2)
    # Headphones: band and two ear cups with inner pads.
    d.arc([x + 18, y + 4, x + 56, y + 30], 180, 360, fill=(232, 97, 140),
          width=3)
    d.ellipse([x + 14, y + 22, x + 28, y + 34], fill=(232, 97, 140))
    d.ellipse([x + 46, y + 22, x + 60, y + 34], fill=(232, 97, 140))
    d.ellipse([x + 18, y + 25, x + 24, y + 31], fill=(138, 53, 88))
    d.ellipse([x + 50, y + 25, x + 56, y + 31], fill=(138, 53, 88))
    # Two eighth notes, one tall, one small and higher.
    d.ellipse([x + 112, y + 24, x + 124, y + 32], fill=(245, 166, 35))
    d.line([(x + 122, y + 26), (x + 122, y + 8)], fill=(245, 166, 35),
           width=2)
    d.polygon([(x + 122, y + 8), (x + 132, y + 11), (x + 122, y + 16)],
              fill=(245, 166, 35))
    d.ellipse([x + 138, y + 18, x + 148, y + 25], fill=(245, 197, 66))
    d.line([(x + 146, y + 20), (x + 146, y + 6)], fill=(245, 197, 66),
           width=2)
    d.polygon([(x + 146, y + 6), (x + 154, y + 9), (x + 146, y + 13)],
              fill=(245, 197, 66))
    for nx, ny in [(104, 12), (160, 20), (166, 12)]:
        d.ellipse([x + nx, y + ny, x + nx + 2, y + ny + 2],
                  fill=(245, 197, 66))


def scene_flood(d, x, y, w, h):
    """A house half-submerged in murky flood water."""
    d.rectangle([x, y, x + w, y + 24], fill=(107, 118, 132))
    # House body and roof, with one lit window.
    d.rectangle([x + 58, y + 12, x + 102, y + 30], fill=(184, 168, 142))
    d.polygon([(x + 54, y + 12), (x + 80, y + 2), (x + 106, y + 12)],
              fill=(138, 74, 58))
    d.line([(x + 92, y + 0), (x + 92, y + 3)], fill=(60, 60, 60), width=1)
    d.rectangle([x + 66, y + 16, x + 76, y + 23], fill=(240, 192, 96))
    d.rectangle([x + 86, y + 16, x + 96, y + 23], fill=(46, 52, 64))
    # Flood water covers the lower walls; stain line marks the level.
    d.rectangle([x, y + 24, x + w, y + h], fill=(78, 97, 87))
    d.line([(x + 58, y + 24), (x + 102, y + 24)], fill=(110, 90, 66),
           width=1)
    # Ripples and a floating plank.
    for rx0, ry, rx1 in [(20, 28, 44), (120, 28, 150), (40, 32, 70),
                         (130, 32, 160)]:
        d.line([(x + rx0, y + ry), (x + rx1, y + ry)],
               fill=(122, 139, 114), width=1)
    d.polygon([(x + 118, y + 28), (x + 134, y + 26), (x + 135, y + 29),
               (x + 119, y + 31)], fill=(138, 116, 88))


def scene_tents(d, x, y, w, h):
    """A tent in the rain, door glowing warm."""
    d.rectangle([x, y, x + w, y + 28], fill=(62, 74, 90))
    d.rectangle([x, y + 28, x + w, y + h], fill=(46, 56, 68))
    # Tent triangle, dark doorway, warm inner glow, and a small flag.
    d.polygon([(x + 66, y + 30), (x + 96, y + 8), (x + 126, y + 30)],
              fill=(181, 83, 60))
    d.polygon([(x + 88, y + 30), (x + 96, y + 16), (x + 104, y + 30)],
              fill=(90, 50, 34))
    d.polygon([(x + 92, y + 30), (x + 96, y + 22), (x + 100, y + 30)],
              fill=(240, 192, 96))
    d.line([(x + 96, y + 4), (x + 96, y + 8)], fill=(200, 60, 60),
           width=1)
    d.rectangle([x + 96, y + 4, x + 102, y + 7], fill=(200, 60, 60))
    # Slanted rain on both sides of the tent, clear of its peak.
    for rx in (8, 22, 36, 50, 138, 152, 166, 180):
        d.line([(x + rx, y + 4), (x + rx - 3, y + 10)],
               fill=(159, 182, 201), width=1)
        d.line([(x + rx + 7, y + 16), (x + rx + 4, y + 22)],
               fill=(159, 182, 201), width=1)
    # Puddles on the wet ground.
    d.ellipse([x + 20, y + 30, x + 44, y + 34], fill=(74, 90, 110))
    d.ellipse([x + 150, y + 31, x + 172, y + 34], fill=(74, 90, 110))


def scene_satellite(d, x, y, w, h):
    """A satellite beaming at Earth, in deep space."""
    d.rectangle([x, y, x + w, y + h], fill=(10, 14, 30))
    for sx, sy in [(8, 6), (100, 4), (110, 30), (170, 6)]:
        d.ellipse([x + sx, y + sy, x + sx + 1, y + sy + 1],
                  fill=(157, 184, 255))
    # Earth: atmosphere ring, blue body, green continents, cloud arc.
    d.ellipse([x + 120, y + 1, x + 180, y + 35], fill=(127, 184, 217))
    d.ellipse([x + 123, y + 4, x + 177, y + 32], fill=(46, 111, 163))
    d.polygon([(x + 132, y + 10), (x + 146, y + 8), (x + 152, y + 14),
               (x + 138, y + 18)], fill=(78, 158, 90))
    d.polygon([(x + 152, y + 20), (x + 162, y + 20), (x + 160, y + 26),
               (x + 150, y + 24)], fill=(78, 158, 90))
    d.polygon([(x + 130, y + 22), (x + 138, y + 22), (x + 136, y + 28),
               (x + 128, y + 26)], fill=(78, 158, 90))
    d.arc([x + 126, y + 8, x + 174, y + 28], 200, 340,
          fill=(232, 242, 248), width=1)
    # Satellite: body, two panel wings with grid lines, dish antenna.
    d.rectangle([x + 40, y + 13, x + 58, y + 25], fill=(200, 205, 214))
    d.rectangle([x + 18, y + 15, x + 38, y + 23], fill=(46, 74, 138))
    d.rectangle([x + 60, y + 15, x + 80, y + 23], fill=(46, 74, 138))
    for px in (24, 30, 36, 66, 72, 78):
        d.line([(x + px, y + 15), (x + px, y + 23)], fill=(90, 120, 192),
               width=1)
    d.line([(x + 38, y + 19), (x + 40, y + 19)], fill=(200, 205, 214),
           width=2)
    d.line([(x + 58, y + 19), (x + 60, y + 19)], fill=(200, 205, 214),
           width=2)
    d.pieslice([x + 58, y + 9, x + 66, y + 17], 270, 90,
               fill=(200, 205, 214))
    # Signal arcs between satellite and Earth.
    d.arc([x + 84, y + 12, x + 100, y + 24], 270, 90,
          fill=(157, 184, 255), width=1)
    d.arc([x + 90, y + 10, x + 106, y + 26], 270, 90,
          fill=(157, 184, 255), width=1)


def scene_drought(d, x, y, w, h):
    """A blazing sun over cracked, dry earth."""
    d.rectangle([x, y, x + w, y + 22], fill=(242, 216, 167))
    d.rectangle([x, y + 22, x + w, y + h], fill=(192, 133, 82))
    d.line([(x, y + 22), (x + w, y + 22)], fill=(169, 107, 63), width=1)
    # Sun with a pale halo and a bright highlight.
    d.ellipse([x + 146, y + 0, x + 186, y + 26], outline=(242, 200, 121),
              width=2)
    d.ellipse([x + 150, y + 2, x + 182, y + 22], fill=(245, 166, 35))
    d.ellipse([x + 158, y + 6, x + 166, y + 12], fill=(252, 216, 138))
    # Heat shimmer under the sun.
    d.arc([x + 140, y + 24, x + 160, y + 32], 180, 360,
          fill=(232, 184, 112), width=1)
    d.arc([x + 162, y + 24, x + 182, y + 32], 180, 360,
          fill=(232, 184, 112), width=1)
    # Cracks branching up from the bottom edge, with lifted flakes.
    d.line([(x + 30, y + 35), (x + 48, y + 30), (x + 58, y + 26)],
           fill=(122, 74, 40), width=2)
    d.line([(x + 48, y + 30), (x + 40, y + 26)], fill=(122, 74, 40),
           width=1)
    d.line([(x + 58, y + 26), (x + 66, y + 29)], fill=(122, 74, 40),
           width=1)
    d.line([(x + 100, y + 35), (x + 112, y + 28)], fill=(122, 74, 40),
           width=2)
    d.line([(x + 112, y + 28), (x + 120, y + 31)], fill=(122, 74, 40),
           width=1)
    d.polygon([(x + 60, y + 26), (x + 64, y + 23), (x + 68, y + 26)],
              fill=(216, 154, 98))
    d.polygon([(x + 114, y + 28), (x + 118, y + 25), (x + 122, y + 28)],
              fill=(216, 154, 98))
    for sx, sy in [(20, 30), (80, 33), (130, 32)]:
        d.ellipse([x + sx, y + sy, x + sx + 1, y + sy + 1],
                  fill=(122, 74, 40))


def scene_truck(d, x, y, w, h):
    """A military truck passing a damaged house."""
    d.rectangle([x, y, x + w, y + 24], fill=(138, 133, 120))
    d.rectangle([x, y + 24, x + w, y + h], fill=(110, 106, 92))
    # Damaged house: collapsed roof corner, wall crack, dark window.
    d.rectangle([x + 14, y + 16, x + 44, y + 30], fill=(184, 168, 142))
    d.polygon([(x + 10, y + 16), (x + 29, y + 6), (x + 48, y + 16)],
              fill=(110, 90, 72))
    d.polygon([(x + 38, y + 16), (x + 48, y + 16), (x + 44, y + 9)],
              fill=(138, 133, 120))
    d.line([(x + 20, y + 18), (x + 26, y + 24), (x + 22, y + 28)],
           fill=(122, 110, 88), width=1)
    d.rectangle([x + 22, y + 20, x + 30, y + 26], fill=(58, 54, 48))
    # Smoke drifting up from the roof.
    d.ellipse([x + 42, y + 2, x + 48, y + 8], fill=(154, 149, 138))
    d.ellipse([x + 50, y + 0, x + 58, y + 8], fill=(154, 149, 138))
    d.ellipse([x + 58, y + 2, x + 64, y + 8], fill=(154, 149, 138))
    # Military truck: sloped body, cab, antenna, wheels, dust.
    d.polygon([(x + 78, y + 20), (x + 120, y + 20), (x + 124, y + 26),
               (x + 76, y + 26)], fill=(91, 107, 58))
    d.polygon([(x + 88, y + 12), (x + 108, y + 12), (x + 114, y + 20),
               (x + 84, y + 20)], fill=(74, 88, 48))
    d.rectangle([x + 90, y + 14, x + 106, y + 19], fill=(46, 52, 40))
    d.line([(x + 100, y + 6), (x + 100, y + 12)], fill=(60, 60, 60),
           width=1)
    d.ellipse([x + 84, y + 25, x + 96, y + 35], fill=(42, 42, 38))
    d.ellipse([x + 106, y + 25, x + 118, y + 35], fill=(42, 42, 38))
    d.ellipse([x + 89, y + 29, x + 91, y + 31], fill=(160, 160, 160))
    d.ellipse([x + 111, y + 29, x + 113, y + 31], fill=(160, 160, 160))
    for dx, dy in [(70, 28), (64, 30), (126, 28)]:
        d.ellipse([x + dx, y + dy, x + dx + 3, y + dy + 3],
                  fill=(154, 149, 138))


SMALL_CARDS = [
    {
        "tag": "USA",
        "title": "Senate passes Epstein Files Act",
        "body": "Senate unanimous after a 419–4 House vote; goes to Trump.",
        "source": "Japan Times",
        "status": "CONFIRMED",
        "scene": scene_court,
    },
    {
        "tag": "TECH",
        "title": "Huang grilled on China chips",
        "body": "Nvidia chief admits its chips reached China despite limits.",
        "source": "Al Jazeera",
        "status": "CONFIRMED",
        "scene": scene_chip,
    },
    {
        "tag": "SAUDI ARABIA",
        "title": "Missile debris hits Riyadh",
        "body": ("Debris from an intercepted Houthi missile injures 4 "
                 "in the capital."),
        "source": "Al Jazeera",
        "status": "CONFIRMED",
        "scene": scene_riyadh,
    },
    {
        "tag": "MAURITANIA",
        "title": "Boat sinks, 100+ feared dead",
        "body": ("A boat carrying migrants sinks off the Mauritanian "
                 "coast."),
        "source": "OneTurn",
        "status": "REPORTED",
        "scene": scene_boat,
    },
    {
        "tag": "ISRAEL",
        "title": "Eisenkot nears ousting Netanyahu",
        "body": "Deals sealed as the ex-general closes in on the PM.",
        "source": "Morning Briefing",
        "status": "CONFIRMED",
        "scene": scene_parliament,
    },
    {
        "tag": "CANADA",
        "title": "AI cyberattack downs export system",
        "body": "Export-permit system taken offline after an AI attack.",
        "source": "Morning Briefing",
        "status": "CONFIRMED",
        "scene": scene_laptop,
    },
    {
        "tag": "TECH",
        "title": "Google launches Gemini 4 Live",
        "body": ("Real-time AI promised three times faster than "
                 "before."),
        "source": "Morning Briefing",
        "status": "CONFIRMED",
        "scene": scene_ai_orb,
    },
    {
        "tag": "MUSIC",
        "title": "Bad Bunny tops Spotify Wrapped",
        "body": "Most-streamed artist a record fifth time.",
        "source": "Morning Briefing",
        "status": "CONFIRMED",
        "scene": scene_music,
    },
    {
        "tag": "NEPAL",
        "title": "Flood toll nearly doubles to 5,366",
        "body": ("Thousands missing declared dead after August's "
                 "floods."),
        "source": "UBStandard",
        "status": "CONFIRMED",
        "scene": scene_flood,
    },
    {
        "tag": "GAZA",
        "title": "Storm swamps 20,000 shelters",
        "body": ("Rain submerges makeshift shelters for displaced "
                 "families."),
        "source": "joyofgreen",
        "status": "CONFIRMED",
        "scene": scene_tents,
    },
    {
        "tag": "SPACE",
        "title": "Europa Clipper slingshots past Earth",
        "body": ("Closest 3,140 km west of Africa; Jupiter orbit due "
                 "April 2030."),
        "source": "NASA / SciTechDaily",
        "status": "CONFIRMED",
        "scene": scene_satellite,
    },
    {
        "tag": "AFRICA",
        "title": "UN warns of famine in three nations",
        "body": "Famine risk flagged across three African countries.",
        "source": "10things.news",
        "status": "REPORTED",
        "scene": scene_drought,
    },
    {
        "tag": "DR CONGO",
        "title": "350+ civilians killed in east",
        "body": ("Killings in the eastern regions over the past three "
                 "months."),
        "source": "joyofgreen",
        "status": "REPORTED",
        "scene": scene_truck,
    },
]

SMALL_X = [16, 216, 416, 616, 816]
SMALL_Y = [360, 472, 584]
SMALL_W = 192
SMALL_H = 104
SMALL_SCENE_H = 36


def draw_small_grid(d):
    """13 small cards in a 5x3 grid (last row has 3): scene on top,
    title and body below, source + mini badge at the bottom."""
    for i, card in enumerate(SMALL_CARDS):
        cx = SMALL_X[i % 5]
        cy = SMALL_Y[i // 5]
        d.rectangle([cx, cy, cx + SMALL_W, cy + SMALL_H], fill=CARD,
                    outline=CARD_EDGE, width=1)
        card["scene"](d, cx, cy, SMALL_W, SMALL_SCENE_H)
        # Title: kicker + headline, at most 2 lines from cy+38.
        title = card["tag"] + " · " + card["title"]
        title_lines = wrap(title, F(12, True), SMALL_W - 16)[:2]
        ty = cy + 38
        for line in title_lines:
            d.text((cx + 8, ty), line, font=F(12, True), fill=INK)
            ty += 14
        # Body, at most 2 lines, starting just below the title.
        body_lines = wrap(card["body"], F(10), SMALL_W - 16)[:2]
        by = cy + 38 + len(title_lines) * 14 + 1
        for line in body_lines:
            d.text((cx + 8, by), line, font=F(10), fill=SUB)
            by += 12
        # Source at the bottom left, mini badge at the bottom right.
        d.text((cx + 8, cy + 92), card["source"], font=F(8), fill=FOOT)
        color = CONFIRMED if card["status"] == "CONFIRMED" else REPORTED
        font = F(8, True)
        bw = int(font.getlength(card["status"])) + 10
        bx = cx + SMALL_W - 8 - bw
        chy = cy + 92
        d.rounded_rectangle([bx, chy, bx + bw, chy + 11], radius=5,
                            fill=color)
        d.text((bx + 5, chy + 2), card["status"], font=font,
               fill=(255, 255, 255))


NUMBERS_TEXT = ("25 killed · 2.05°C · 5,366 · 20,000 shelters · "
                  "100+ feared dead · 419–4 · 3,140 km · 5th time")


def draw_numbers(d):
    """Number strip, y 696-722: key figures centred in bold ink."""
    d.text((512, 704), NUMBERS_TEXT, font=F(13, True), fill=INK,
           anchor="ma")


# Simplified continent outlines, as (lon, lat) vertices, after the
# external-AI map sketch (single contract grey, white 1px outline).
CONTINENTS = [
    [  # North America.
        (-168, 66), (-158, 71), (-140, 70), (-125, 71), (-105, 69),
        (-85, 69), (-65, 60), (-55, 47), (-65, 44), (-75, 39),
        (-81, 31), (-84, 30), (-91, 19), (-97, 16), (-105, 20),
        (-114, 29), (-124, 40), (-124, 48), (-135, 58), (-152, 60),
        (-165, 60),
    ],
    [  # South America.
        (-79, 9), (-72, 11), (-62, 10), (-52, 5), (-35, -6),
        (-40, -15), (-48, -27), (-57, -38), (-65, -47), (-70, -55),
        (-73, -44), (-72, -30), (-70, -18), (-77, -5), (-81, 3),
    ],
    [  # Europe.
        (-9, 37), (-9, 43), (-2, 48), (-4, 50), (-2, 55), (3, 58),
        (8, 57), (10, 59), (18, 69), (28, 71), (40, 68), (40, 55),
        (32, 46), (28, 41), (22, 40), (12, 38), (3, 37), (-2, 36),
    ],
    [  # Africa.
        (-17, 33), (-10, 31), (-15, 27), (-17, 21), (-17, 15),
        (-15, 11), (-8, 5), (8, 6), (9, 4), (12, -6), (13, -12),
        (16, -22), (19, -29), (20, -35), (28, -33), (32, -28),
        (35, -18), (40, -11), (42, -4), (48, -1), (51, 11), (48, 11),
        (43, 12), (38, 18), (36, 28), (33, 31), (22, 33), (11, 37),
        (0, 36), (-6, 35),
    ],
    [  # Asia.
        (40, 70), (60, 73), (75, 75), (100, 75), (130, 73), (160, 70),
        (178, 66), (180, 60), (162, 60), (158, 52), (142, 45),
        (140, 38), (130, 33), (127, 35), (122, 30), (120, 22),
        (110, 20), (108, 12), (105, 9), (103, 1), (100, 8), (98, 16),
        (94, 17), (91, 22), (88, 22), (80, 13), (77, 8), (76, 20),
        (72, 20), (66, 25), (61, 25), (58, 26), (56, 26), (54, 24),
        (52, 26), (50, 29), (48, 30), (44, 29), (43, 32), (42, 36),
        (40, 36), (40, 42), (43, 47), (48, 52), (50, 58), (50, 66),
        (44, 68),
    ],
    [  # Australia.
        (113, -12), (125, -11), (135, -12), (142, -11), (142, -15),
        (150, -22), (153, -27), (150, -37), (146, -39), (140, -38),
        (135, -35), (129, -32), (124, -33), (118, -35), (114, -31),
        (113, -22), (112, -17),
    ],
]

# Numbered story locations (lon, lat) from LAYOUT.md; a few nudged
# so the r=7 dots do not overlap: 3 down from the top edge, 5 east
# of Washington, 6 east in Arabia, 8 north, 9 north-west in Canada,
# 13 south-west of Jerusalem.
MAP_POINTS = [
    (30, 50), (116, 40), (0, 70), (-77, 39), (-58, 44),
    (52, 22), (-17, 20), (33, 36), (-88, 48), (-122, 37.5),
    (-66, 18), (84, 28), (36, 26), (-30, 10), (10, 15), (25, -2),
]

MAP_X0, MAP_Y0, MAP_X1, MAP_Y1 = 28, 758, 388, 972
MAP_LON0, MAP_LON1 = -170, 190
MAP_LAT0, MAP_LAT1 = 75, -55


def draw_map(d):
    """World map panel, x 16-400, y 730-982: pale sea, grey
    continents, 16 numbered dots for the illustrated stories."""
    d.rectangle([16, 730, 400, 982], fill=CARD, outline=CARD_EDGE,
                width=1)
    d.text((28, 738), "WHERE IT HAPPENED", font=F(11, True), fill=INK)
    d.rectangle([MAP_X0, MAP_Y0, MAP_X1, MAP_Y1], fill=(225, 235, 242))

    def px(lon, lat):
        x = MAP_X0 + (lon - MAP_LON0) * (MAP_X1 - MAP_X0) / (
            MAP_LON1 - MAP_LON0)
        y = MAP_Y0 + (MAP_LAT0 - lat) * (MAP_Y1 - MAP_Y0) / (
            MAP_LAT0 - MAP_LAT1)
        return (x, y)

    for continent in CONTINENTS:
        pts = [px(lon, lat) for lon, lat in continent]
        d.polygon(pts, fill=(200, 210, 220))
        d.line(pts + [pts[0]], fill=(255, 255, 255), width=1)
    for i, (lon, lat) in enumerate(MAP_POINTS, start=1):
        cx, cy = px(lon, lat)
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=HEADER)
        d.text((cx, cy), str(i), font=F(9, True),
               fill=(255, 255, 255), anchor="mm")


ALSO_ITEMS = [
    "US Supreme Court appears divided over state assault-weapons bans",
    "UK to ban schools and hospitals from paying ransomware demands",
    "South Korea top court upholds ex-first lady's 5-year term "
    "in jobs-for-gifts case",
    "China holds combat-readiness patrols in East China Sea as "
    "tensions with Japan rise",
    "Russian petrol output falls 24% as shortages worsen",
    "Iran vows to break US blockade as economic crisis deepens",
    "Papua New Guinea rejects Bougainville independence bid",
    "Pentagon confirms Chinese space-weapons test",
    "US proposes first definition of ultra-processed foods",
    "Gambia votes with marbles, not ballots, in Saturday's "
    "presidential election",
    "Norway's governing party ousts Nobel Peace Prize chair in "
    "unprecedented shake-up",
    "Slovakia evacuates Roma settlement after deadly fire, "
    "landslide threat",
    "Ford to end vehicle production at Cologne plant in June 2028",
    "Germany prepares €6.7B package for offensive space capabilities",
    "Trump opens Syria to accept US military assistance",
]


def draw_also(d):
    """ALSO list panel, x 408-1008, y 730-982: 15 one-line items."""
    d.rectangle([408, 730, 1008, 982], fill=CARD, outline=CARD_EDGE,
                width=1)
    d.text((420, 738), "ALSO ON THURSDAY 3 DECEMBER", font=F(13, True),
           fill=INK)
    for i, item in enumerate(ALSO_ITEMS):
        d.text((420, 758 + i * 15), "• " + item, font=F(11), fill=INK)


def draw_footer(d):
    """Footer, y 988-1020: sources on the left, disclaimer right."""
    d.text((16, 996), ("Sources: BBC, Al Jazeera, Japan Times, "
                       "Copernicus/AFP, NASA, Morning Briefing, "
                       "OneTurn, UBStandard, joyofgreen, "
                       "10things.news, SciTechDaily"),
           font=F(10), fill=FOOT)
    d.text((1008, 996), "Drawn scenes, not photos", font=F(10, True),
           fill=INK, anchor="ra")


def main():
    out = None
    if len(sys.argv) > 1:
        out = sys.argv[1]
    elif os.environ.get("MAKEFUN_OUTPUT_DIR"):
        out = os.path.join(os.environ["MAKEFUN_OUTPUT_DIR"], "entry.png")
    else:
        out = "entry.png"
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_header(d)
    draw_timeline(d)
    draw_big_cards(d)
    # Agent B: small-card grid call goes here.
    draw_small_grid(d)
    # Agent C: number strip, map + ALSO list, footer calls go here.
    draw_numbers(d)
    draw_map(d)
    draw_also(d)
    draw_footer(d)
    img.save(out, "PNG")
    print(out)


if __name__ == "__main__":
    main()
