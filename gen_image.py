#!/usr/bin/env python3
"""Draw the news-image-20261128 entry: one 1024x1024 newspaper front page.

Built in-session for make.fun news-image-20261128 (28 November 2026).
Run with the agent-tools venv (PIL). Output: entry.png, deterministic.
Layout follows RANK1-BUILD-PLAYBOOK.md §2 (news-image recipe):
masthead, 3 hero panels with drawn scenes, UTC timeline strip,
THE DAY IN NUMBERS strip, world map with numbered pins, story grid
with source badges, DATE CHECK box, source legend footer.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (26, 26, 26)
RED = (185, 28, 28)
NAVY = (30, 58, 95)
GOLD = (176, 141, 44)
TEAL = (14, 116, 110)
GREY = (107, 107, 100)
LINE = (180, 172, 156)
PANEL = (255, 255, 255)
SKY = (196, 222, 235)
SEA = (158, 196, 219)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
SANS_O = os.path.join(FONT_DIR, "DejaVuSans-Oblique.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, max_w, max_lines):
    """Wrap text, shrinking font until it fits max_lines (min size 60%)."""
    size = fnt.size
    while size > 8:
        f = font(fnt.path, size) if hasattr(fnt, "path") else fnt
        lines = wrap(draw, text, f, max_w)
        if len(lines) <= max_lines:
            return lines, f
        size -= 1
    return wrap(draw, text, font(fnt.path, 8), max_w), font(fnt.path, 8)


def draw_badge(draw, x, y, text, fill=NAVY):
    """Small source badge; returns width used."""
    f = font(SANS_B, 10)
    w = int(draw.textlength(text, font=f)) + 10
    draw.rounded_rectangle([x, y, x + w, y + 15], radius=3, fill=fill)
    draw.text((x + 5, y + 2), text, font=f, fill=(255, 255, 255))
    return w


def hline(draw, x0, x1, y, fill=INK, width=1):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# --- Simplified world map: continent polygons in lon/lat ---
# Equirectangular: x = (lon+180)/360*map_w, y = (90-lat)/180*map_h.
CONTINENTS = {
    "N AMERICA": [
        (-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 73),
        (-75, 72), (-65, 62), (-55, 52), (-60, 46), (-70, 42), (-75, 35),
        (-80, 26), (-85, 20), (-90, 15), (-95, 18), (-105, 22), (-115, 30),
        (-125, 40), (-125, 49), (-135, 58), (-150, 60), (-165, 60),
    ],
    "S AMERICA": [
        (-80, 10), (-75, 12), (-70, 12), (-62, 10), (-55, 6), (-52, 5),
        (-50, 0), (-45, -5), (-40, -10), (-35, -8), (-40, -20), (-48, -28),
        (-55, -35), (-65, -42), (-70, -52), (-72, -55), (-70, -40),
        (-73, -30), (-75, -18), (-80, -5), (-81, 0),
    ],
    "EUROPE": [
        (-10, 37), (-9, 43), (-2, 48), (-5, 50), (0, 51), (5, 53), (8, 57),
        (10, 59), (18, 56), (21, 55), (24, 59), (28, 60), (30, 62), (30, 70),
        (40, 68), (45, 68), (50, 60), (40, 55), (35, 50), (30, 46), (28, 44),
        (23, 40), (19, 42), (15, 44), (12, 44), (8, 44), (3, 42), (0, 39),
    ],
    "AFRICA": [
        (-17, 15), (-16, 20), (-10, 30), (-5, 35), (10, 37), (20, 33),
        (30, 32), (35, 28), (38, 22), (42, 15), (48, 11), (51, 10),
        (46, 0), (42, -5), (40, -15), (35, -25), (32, -29), (26, -34),
        (20, -35), (16, -28), (12, -18), (10, -5), (9, 4), (0, 6),
        (-8, 5), (-13, 8),
    ],
    "ASIA": [
        (35, 36), (42, 38), (48, 38), (55, 38), (60, 40), (65, 42),
        (70, 45), (75, 50), (80, 55), (90, 60), (100, 65), (110, 68),
        (120, 70), (130, 72), (140, 72), (150, 70), (160, 66), (170, 66),
        (178, 65), (170, 60), (160, 55), (150, 50), (142, 45), (135, 40),
        (130, 35), (125, 32), (120, 28), (115, 22), (110, 15), (105, 10),
        (100, 8), (97, 15), (92, 20), (88, 22), (82, 18), (78, 10),
        (75, 8), (70, 20), (65, 25), (60, 25), (55, 25), (50, 28),
        (45, 30), (40, 32),
    ],
    "OCEANIA": [
        (113, -22), (115, -32), (120, -34), (130, -32), (135, -30),
        (140, -38), (145, -38), (150, -37), (153, -28), (150, -22),
        (146, -19), (142, -12), (137, -12), (132, -12), (126, -14),
        (122, -18), (115, -20),
    ],
}


def lonlat_to_xy(lon, lat, box):
    x0, y0, x1, y1 = box
    mw, mh = x1 - x0, y1 - y0
    return (x0 + (lon + 180.0) / 360.0 * mw, y0 + (90.0 - lat) / 180.0 * mh)


def draw_map(draw, box, pins):
    """Draw simplified world map + numbered pins. pins: list of (lon, lat, n)."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(226, 238, 244))
    for name, poly in CONTINENTS.items():
        pts = [lonlat_to_xy(lon, lat, box) for lon, lat in poly]
        draw.polygon(pts, fill=(214, 196, 158), outline=(120, 105, 80))
    # graticule
    for lon in range(-150, 181, 30):
        gx = x0 + (lon + 180.0) / 360.0 * (x1 - x0)
        draw.line([(gx, y0), (gx, y1)], fill=(200, 214, 222), width=1)
    for n, (lon, lat) in enumerate(pins, start=1):
        px, py = lonlat_to_xy(lon, lat, box)
        r = 11
        draw.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                     outline=(255, 255, 255), width=2)
        f = font(SANS_B, 11)
        tw = draw.textlength(str(n), font=f)
        draw.text((px - tw / 2, py - 8), str(n), font=f, fill=(255, 255, 255))
    return


# --- Pictogram icons (small, flat, one per story kind) ---
def draw_icon(draw, cx, cy, kind, s=11):
    """Draw a tiny pictogram centred at (cx, cy), half-size s."""
    c = NAVY
    if kind == "vote":  # ballot box + tick
        draw.rectangle([cx - s, cy - s + 3, cx + s, cy + s], outline=c, width=2)
        draw.line([(cx - s + 3, cy), (cx - 2, cy + s - 4), (cx + s - 3, cy - s + 2)],
                  fill=RED, width=3)
    elif kind == "blast":  # burst
        for dx, dy in [(0, -s), (s, -s), (s, 0), (s, s), (0, s), (-s, s), (-s, 0), (-s, -s)]:
            draw.line([(cx, cy), (cx + dx, cy + dy)], fill=RED, width=3)
        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=RED)
    elif kind == "drone":  # quadcopter
        draw.ellipse([cx - 4, cy - 3, cx + 4, cy + 3], fill=c)
        for dx in (-s, s):
            draw.line([(cx + dx - 4, cy - s + 2), (cx + dx + 4, cy - s + 2)], fill=c, width=2)
            draw.line([(cx, cy), (cx + dx, cy - s + 2)], fill=c, width=2)
    elif kind == "court":  # scales
        draw.line([(cx, cy - s), (cx, cy + s)], fill=c, width=2)
        draw.line([(cx - s, cy - s + 4), (cx + s, cy - s + 4)], fill=c, width=2)
        draw.arc([cx - s - 3, cy - 2, cx - s + 5, cy + 6], 0, 180, fill=c, width=2)
        draw.arc([cx + s - 5, cy - 2, cx + s + 3, cy + 6], 0, 180, fill=c, width=2)
    elif kind == "crash":  # helicopter
        draw.ellipse([cx - s, cy - 2, cx + s - 2, cy + 4], fill=c)
        draw.line([(cx - s - 3, cy - s + 2), (cx + s + 3, cy - s + 2)], fill=c, width=2)
        draw.line([(cx + s - 2, cy), (cx + s + 5, cy - 5)], fill=c, width=2)
    elif kind == "flood":  # waves
        for k, yy in enumerate((cy - 4, cy + 2, cy + 7)):
            draw.arc([cx - s, yy - 3, cx + s, yy + 5], 180, 360, fill=TEAL, width=2)
    elif kind == "market":  # rising chart
        draw.line([(cx - s, cy + s - 2), (cx - 3, cy + 2), (cx + 3, cy - 3), (cx + s, cy - s)],
                  fill=(16, 120, 60), width=3)
        draw.polygon([(cx + s - 5, cy - s), (cx + s, cy - s), (cx + s, cy - s + 5)], fill=(16, 120, 60))
    elif kind == "health":  # cross
        draw.rectangle([cx - 3, cy - s, cx + 3, cy + s], fill=RED)
        draw.rectangle([cx - s, cy - 3, cx + s, cy + 3], fill=RED)
    elif kind == "space":  # rocket
        draw.polygon([(cx, cy - s), (cx + 5, cy + 2), (cx, cy + 6), (cx - 5, cy + 2)], fill=c)
        draw.polygon([(cx - 5, cy + 2), (cx - 8, cy + 8), (cx - 2, cy + 5)], fill=RED)
        draw.polygon([(cx + 5, cy + 2), (cx + 8, cy + 8), (cx + 2, cy + 5)], fill=RED)
    elif kind == "sport":  # ball
        draw.ellipse([cx - s, cy - s, cx + s, cy + s], outline=c, width=2)
        draw.polygon([(cx, cy - s), (cx + 5, cy - 2), (cx + 3, cy + 5), (cx - 3, cy + 5), (cx - 5, cy - 2)],
                     outline=c, width=2)
    elif kind == "storm":  # cloud + rain
        draw.ellipse([cx - s, cy - 5, cx + 2, cy + 4], fill=c)
        draw.ellipse([cx - 4, cy - s, cx + s, cy + 3], fill=c)
        for dx in (-6, 0, 6):
            draw.line([(cx + dx, cy + 6), (cx + dx - 2, cy + s)], fill=TEAL, width=2)
    elif kind == "tech":  # chip
        draw.rectangle([cx - 7, cy - 7, cx + 7, cy + 7], outline=c, width=2)
        draw.rectangle([cx - 3, cy - 3, cx + 3, cy + 3], fill=c)
        for dx in (-5, 0, 5):
            draw.line([(cx + dx, cy - s), (cx + dx, cy - 7)], fill=c, width=2)
            draw.line([(cx + dx, cy + 7), (cx + dx, cy + s)], fill=c, width=2)
    elif kind == "flag":  # flag
        draw.line([(cx - s + 2, cy - s), (cx - s + 2, cy + s)], fill=c, width=2)
        draw.polygon([(cx - s + 2, cy - s), (cx + s, cy - s + 4), (cx - s + 2, cy - s + 8)], fill=RED)
    elif kind == "ship":  # ship
        draw.polygon([(cx - s, cy + 2), (cx + s, cy + 2), (cx + s - 3, cy + s), (cx - s + 3, cy + s)], fill=c)
        draw.line([(cx, cy - s), (cx, cy + 2)], fill=c, width=2)
        draw.polygon([(cx, cy - s), (cx + 7, cy - 3), (cx, cy - 3)], fill=RED)
    elif kind == "money":  # coin stack
        for k in range(3):
            yy = cy + 6 - k * 5
            draw.ellipse([cx - 7, yy - 3, cx + 7, yy + 3], fill=GOLD, outline=(120, 95, 20))
    elif kind == "court2":  # gavel
        draw.line([(cx - s, cy + s), (cx + s, cy - s)], fill=c, width=3)
        draw.rectangle([cx - 6, cy - 8, cx + 2, cy - 2], fill=c)
    else:  # globe
        draw.ellipse([cx - s, cy - s, cx + s, cy + s], outline=c, width=2)
        draw.arc([cx - s, cy - s, cx + s, cy + s], 200, 340, fill=c, width=2)
        draw.line([(cx - s, cy), (cx + s, cy)], fill=c, width=1)


# --- Hero scenes: flat drawn illustrations, one per hero story ---
def scene_sky(draw, box, top=(176, 214, 232), bot=(226, 238, 244)):
    x0, y0, x1, y1 = box
    for i in range(y1 - y0):
        t = i / max(1, (y1 - y0))
        col = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        draw.line([(x0, y0 + i), (x1, y0 + i)], fill=col)


def hero_scene(draw, box, kind):
    """Paint a flat illustration for a hero story inside box."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if kind == "school":  # school building, smoke, rescue
        scene_sky(draw, box, (210, 196, 170), (238, 228, 205))
        draw.rectangle([x0 + 14, y1 - 52, x1 - 14, y1 - 8], fill=(168, 128, 84))
        draw.rectangle([x0 + 30, y1 - 70, x1 - 30, y1 - 52], fill=(188, 148, 100))
        draw.polygon([(x0 + 22, y1 - 70), (cx, y1 - 84), (x1 - 22, y1 - 70)], fill=(150, 60, 50))
        for wx in range(x0 + 38, x1 - 40, 26):
            draw.rectangle([wx, y1 - 44, wx + 14, y1 - 26], fill=(255, 240, 200))
        # smoke plume (all inside the 86-tall scene box)
        for r, ox, oy in [(16, 30, -58), (12, 44, -72), (9, 56, -78)]:
            draw.ellipse([x0 + ox - r, y1 + oy - r, x0 + ox + r, y1 + oy + r], fill=(120, 115, 105))
        draw.rectangle([x0 + 60, y1 - 12, x1 - 60, y1 - 8], fill=(90, 90, 90))
    elif kind == "vote":  # ballot box, flags, crowd dots
        scene_sky(draw, box, (196, 222, 235), (240, 244, 248))
        draw.rectangle([x0, y1 - 26, x1, y1], fill=(120, 150, 110))
        # ballot box (fits the 96px scene: box 26..70, lid 18..26, paper 0..18)
        draw.rectangle([cx - 42, y1 - 70, cx + 42, y1 - 26], fill=(30, 58, 95))
        draw.rectangle([cx - 50, y1 - 78, cx + 50, y1 - 70], fill=(20, 42, 72))
        draw.rectangle([cx - 14, y1 - 78, cx + 14, y1 - 72], fill=(247, 243, 234))
        # ballot paper going in (scene box is 86 tall: paper top y1-84 stays inside)
        draw.polygon([(cx - 10, y1 - 84), (cx + 12, y1 - 82), (cx + 8, y1 - 68), (cx - 12, y1 - 70)],
                     fill=(255, 255, 255), outline=INK)
        draw.line([(cx - 6, y1 - 80), (cx + 2, y1 - 74)], fill=RED, width=3)
        # flags
        for fx, col in [(x0 + 26, RED), (x1 - 26, (16, 120, 60))]:
            draw.line([(fx, y1 - 26), (fx, y1 - 90)], fill=INK, width=3)
            draw.polygon([(fx, y1 - 90), (fx + 26, y1 - 82), (fx, y1 - 74)], fill=col)
        # crowd
        for i, px in enumerate(range(x0 + 18, x1 - 18, 24)):
            draw.ellipse([px, y1 - 44, px + 12, y1 - 32], fill=(70 + i * 8 % 60, 60, 50))
            draw.rectangle([px - 1, y1 - 32, px + 13, y1 - 26], fill=(70 + i * 8 % 60, 60, 50))
    elif kind == "drones":  # night sky, drone swarm, searchlights
        scene_sky(draw, box, (24, 32, 54), (58, 74, 110))
        for sx, sy in [(30, 20), (90, 44), (150, 16), (210, 50), (260, 26)]:
            draw.ellipse([x0 + sx - 2, y0 + sy - 2, x0 + sx + 2, y0 + sy + 2], fill=(255, 255, 255))
        # searchlights
        for bx in (x0 + 40, x0 + 220):
            draw.polygon([(bx, y1), (bx - 34, y0 + 30), (bx + 6, y0 + 30)], fill=(240, 230, 170))
        # city silhouette
        for bx, bw, bh in [(x0 + 10, 34, 34), (x0 + 52, 26, 52), (x0 + 86, 40, 28),
                           (x0 + 134, 30, 60), (x0 + 172, 36, 40), (x0 + 216, 30, 48), (x0 + 252, 26, 30)]:
            draw.rectangle([bx, y1 - bh, bx + bw, y1], fill=(16, 20, 34))
            for wy in range(y1 - bh + 6, y1 - 6, 12):
                draw.rectangle([bx + 6, wy, bx + 12, wy + 5], fill=(255, 220, 120))
        # drones with red lights
        for dx, dy in [(70, 46), (140, 30), (205, 58), (250, 34)]:
            draw.ellipse([x0 + dx - 5, y0 + dy - 3, x0 + dx + 5, y0 + dy + 3], fill=(40, 40, 44))
            draw.ellipse([x0 + dx - 2, y0 + dy - 2, x0 + dx + 2, y0 + dy + 2], fill=RED)
    elif kind == "court":  # courtroom scales + gavel
        scene_sky(draw, box, (222, 214, 196), (240, 236, 224))
        draw.rectangle([x0, y1 - 22, x1, y1], fill=(120, 90, 60))
        # pillar
        draw.rectangle([cx - 8, y1 - 110, cx + 8, y1 - 22], fill=(150, 125, 90))
        draw.rectangle([cx - 22, y1 - 118, cx + 22, y1 - 110], fill=(150, 125, 90))
        draw.rectangle([cx - 22, y1 - 22, cx + 22, y1 - 14], fill=(150, 125, 90))
        # beam + pans
        draw.line([(cx - 52, y1 - 106), (cx + 52, y1 - 106)], fill=(90, 70, 40), width=4)
        for sgn in (-1, 1):
            px = cx + sgn * 52
            draw.line([(px, y1 - 106), (px, y1 - 78)], fill=(90, 70, 40), width=2)
            draw.arc([px - 16, y1 - 88, px + 16, y1 - 62], 0, 180, fill=(90, 70, 40), width=3)
        # gavel
        draw.line([(x1 - 78, y1 - 40), (x1 - 30, y1 - 66)], fill=(90, 60, 30), width=5)
        draw.rectangle([x1 - 82, y1 - 58, x1 - 52, y1 - 44], fill=(120, 85, 45))
    elif kind == "missile":  # sky burst intercept
        scene_sky(draw, box, (240, 200, 170), (250, 232, 200))
        draw.rectangle([x0, y1 - 30, x1, y1], fill=(150, 130, 100))
        # skyline
        for bx, bw, bh in [(x0 + 8, 30, 40), (x0 + 44, 22, 58), (x0 + 72, 34, 34),
                           (x0 + 200, 30, 52), (x0 + 236, 28, 38)]:
            draw.rectangle([bx, y1 - 30 - bh, bx + bw, y1 - 30], fill=(90, 75, 60))
        # burst
        bx, by = cx + 30, y0 + 42
        for dx, dy in [(0, -26), (20, -20), (26, 0), (20, 20), (0, 26), (-20, 20), (-26, 0), (-20, -20)]:
            draw.line([(bx, by), (bx + dx, by + dy)], fill=(220, 120, 40), width=4)
        draw.ellipse([bx - 14, by - 14, bx + 14, by + 14], fill=(255, 210, 90))
        draw.ellipse([bx - 7, by - 7, bx + 7, by + 7], fill=(255, 255, 255))
        # interceptor trail
        draw.line([(x0 + 60, y1 - 30), (bx - 8, by + 10)], fill=(120, 120, 120), width=2)
    elif kind == "market":  # trading floor chart
        scene_sky(draw, box, (220, 235, 220), (244, 248, 240))
        draw.rectangle([x0 + 12, y0 + 12, x1 - 12, y1 - 12], fill=(255, 255, 255), outline=LINE)
        pts = []
        for i in range(9):
            px = x0 + 24 + i * (w - 48) / 8
            py = y1 - 30 - (i * i) * (h - 60) / 64 - (i % 3) * 4
            pts.append((px, py))
        draw.line(pts, fill=(16, 120, 60), width=4)
        draw.polygon(pts + [(pts[-1][0], y1 - 20), (pts[0][0], y1 - 20)], fill=(200, 235, 205))
        draw.ellipse([pts[-1][0] - 5, pts[-1][1] - 5, pts[-1][0] + 5, pts[-1][1] + 5], fill=(16, 120, 60))
        f = font(SANS_B, 16)
        draw.text((x0 + 20, y0 + 18), "+1.6%", font=f, fill=(16, 120, 60))
    elif kind == "storm":  # storm clouds, rain, power lines
        scene_sky(draw, box, (150, 160, 175), (200, 205, 210))
        for ex, ey, er in [(60, 30, 34), (110, 22, 42), (170, 32, 36), (230, 24, 30)]:
            draw.ellipse([x0 + ex - er, y0 + ey - er // 2, x0 + ex + er, y0 + ey + er // 2], fill=(90, 95, 105))
        for rx in range(x0 + 20, x1 - 10, 18):
            draw.line([(rx, y0 + 62), (rx - 5, y0 + 82)], fill=(60, 90, 130), width=2)
        # leaning power pole
        draw.line([(x0 + 40, y1), (x0 + 52, y1 - 70)], fill=(70, 55, 40), width=5)
        draw.line([(x0 + 30, y1 - 62), (x0 + 76, y1 - 62)], fill=(70, 55, 40), width=3)
        draw.line([(x0 + 76, y1 - 62), (x0 + 60, y1 - 20)], fill=(70, 55, 40), width=2)
        draw.rectangle([x0, y1 - 14, x1, y1], fill=(110, 120, 110))
    elif kind == "ship":  # sea, ship, blockade
        scene_sky(draw, box, (196, 222, 235), (226, 238, 244))
        draw.rectangle([x0, y0 + h // 2, x1, y1], fill=(120, 165, 195))
        for wx in range(x0 + 10, x1 - 10, 44):
            draw.arc([wx, y0 + h // 2 + 12, wx + 30, y0 + h // 2 + 26], 180, 360, fill=(240, 248, 252), width=2)
        # cargo ship
        draw.polygon([(cx - 90, y0 + h // 2 + 6), (cx + 90, y0 + h // 2 + 6),
                      (cx + 78, y0 + h // 2 + 34), (cx - 78, y0 + h // 2 + 34)], fill=(140, 40, 40))
        for i, col in enumerate([(200, 90, 40), (40, 110, 160), (220, 170, 40)]):
            draw.rectangle([cx - 70 + i * 46, y0 + h // 2 - 22, cx - 30 + i * 46, y0 + h // 2 + 4], fill=col)
        draw.rectangle([cx + 55, y0 + h // 2 - 34, cx + 78, y0 + h // 2 + 4], fill=(240, 240, 235))
        # naval vessel behind
        draw.polygon([(cx - 130, y0 + h // 2 + 2), (cx - 96, y0 + h // 2 + 2),
                      (cx - 100, y0 + h // 2 + 18), (cx - 126, y0 + h // 2 + 18)], fill=(70, 80, 90))
    else:  # generic: globe + sun
        scene_sky(draw, box)
        draw.ellipse([x1 - 62, y0 + 14, x1 - 22, y0 + 54], fill=(255, 210, 90))
        draw.ellipse([cx - 52, cy - 52, cx + 52, cy + 52], fill=(150, 190, 220), outline=NAVY, width=3)
        draw.arc([cx - 52, cy - 52, cx + 52, cy + 52], 200, 340, fill=(60, 140, 80), width=3)
        draw.ellipse([cx - 18, cy - 30, cx + 6, cy - 8], fill=(60, 140, 80))
        draw.ellipse([cx - 6, cy + 12, cx + 22, cy + 34], fill=(60, 140, 80))


# --- Layout assembly ---
def story_cell(draw, box, item):
    """One grid story: icon + headline (<=2 lines) + badge/place line."""
    x0, y0, x1, y1 = box
    draw_icon(draw, x0 + 12, y0 + 12, item["icon"], s=10)
    tx = x0 + 26
    tw = x1 - tx - 4
    f_head = font(SANS_B, 11)
    lines = wrap(draw, item["headline"], f_head, tw)[:2]
    y = y0 + 3
    for ln in lines:
        draw.text((tx, y), ln, font=f_head, fill=INK)
        y += 13
    f_meta = font(SANS, 8)
    meta = "%s · %s" % (item["badge"], item["place"])
    draw.text((tx, y), meta, font=f_meta, fill=GREY)


def build(data):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 16
    cw = W - 2 * mx  # 992

    # --- Masthead ---
    f_title = font(SERIF_B, 46)
    d.text((mx, 8), "THE WORLD IN ONE IMAGE", font=f_title, fill=INK)
    f_date = font(SANS_B, 20)
    d.text((mx, 62), "SATURDAY, 28 NOVEMBER 2026", font=f_date, fill=RED)
    f_sub = font(SANS_B, 13)
    sub = "%d STORIES · %d REGIONS · %d FIELDS — EVERY STORY DATED 28 NOVEMBER 2026" % (
        data["count"], data["regions"], data["fields"])
    d.text((mx, 86), sub, font=f_sub, fill=NAVY)
    hline(d, mx, W - mx, 100, fill=INK, width=2)

    # --- Heroes ---
    hy0, hy1 = 100, 272
    hw = (cw - 16) // 3
    for i, hero in enumerate(data["heroes"]):
        x0 = mx + i * (hw + 8)
        x1 = x0 + hw
        d.rectangle([x0, hy0, x1, hy1], fill=PANEL, outline=LINE)
        hero_scene(d, (x0 + 1, hy0 + 1, x1 - 1, hy0 + 87), hero["kind"])
        ty = hy0 + 90
        f_h = font(SANS_B, 13)
        lines = wrap(d, hero["headline"], f_h, hw - 16)[:2]
        for ln in lines:
            d.text((x0 + 8, ty), ln, font=f_h, fill=INK)
            ty += 17
        f_s = font(SANS, 10)
        slines = wrap(d, hero["sub"], f_s, hw - 16)[:2]
        for ln in slines:
            d.text((x0 + 8, ty), ln, font=f_s, fill=(60, 60, 60))
            ty += 13
        bw = draw_badge(d, x0 + 8, hy1 - 20, hero["badge"])
        d.text((x0 + 8 + bw + 6, hy1 - 19), hero["place"], font=font(SANS, 9), fill=GREY)
        # story number chip
        d.ellipse([x1 - 26, hy0 + 6, x1 - 6, hy0 + 26], fill=RED)
        f_n = font(SANS_B, 12)
        tw = d.textlength(str(hero["n"]), font=f_n)
        d.text((x1 - 16 - tw / 2, hy0 + 8), str(hero["n"]), font=f_n, fill=(255, 255, 255))

    # --- Timeline strip ---
    ty0, ty1 = 276, 336
    d.rectangle([mx, ty0, W - mx, ty1], fill=(235, 230, 218), outline=LINE)
    f_t = font(SANS_B, 11)
    d.text((mx + 8, ty0 + 2), "THE DAY IN UTC", font=f_t, fill=NAVY)
    line_y = ty0 + 32
    hline(d, mx + 10, W - mx - 10, line_y, fill=NAVY, width=2)
    pts = data["timeline"]
    span = (W - mx - 40) / max(1, len(pts) - 1)
    f_l = font(SANS, 8)
    for i, (t, label) in enumerate(pts):
        px = mx + 20 + i * span
        d.ellipse([px - 5, line_y - 5, px + 5, line_y + 5], fill=RED, outline=(255, 255, 255), width=1)
        tw = d.textlength(t, font=font(SANS_B, 10))
        tx = min(max(px - tw / 2, mx + 2), W - mx - 2 - tw)
        d.text((tx, line_y - 18), t, font=font(SANS_B, 10), fill=INK)
        lw = d.textlength(label, font=f_l)
        lx = min(max(px - lw / 2, mx + 2), W - mx - 2 - lw)
        ly = line_y + 7 if i % 2 == 0 else line_y + 17
        d.text((lx, ly), label, font=f_l, fill=(60, 60, 60))

    # --- Numbers strip ---
    ny0, ny1 = 340, 388
    d.rectangle([mx, ny0, W - mx, ny1], fill=NAVY, outline=NAVY)
    d.text((mx + 8, ny0 + 3), "THE DAY IN NUMBERS", font=f_t, fill=(255, 255, 255))
    ncols = len(data["numbers"])
    colw = cw // ncols
    for i, (num, label) in enumerate(data["numbers"]):
        cx = mx + i * colw
        f_num = font(SANS_B, 20)
        tw = d.textlength(num, font=f_num)
        d.text((cx + (colw - tw) / 2, ny0 + 12), num, font=f_num, fill=(255, 210, 90))
        f_lab = font(SANS, 9)
        tw = d.textlength(label, font=f_lab)
        d.text((cx + (colw - tw) / 2, ny0 + 38), label, font=f_lab, fill=(220, 225, 235))

    # --- Map panel: proper-aspect map (left) + region list (right) ---
    my0, my1 = 392, 584
    d.rectangle([mx, my0, W - mx, my1], fill=PANEL, outline=LINE)
    d.text((mx + 8, my0 + 4), "WHERE IT HAPPENED — 38 STORIES, 7 REGIONS",
           font=f_t, fill=NAVY)
    # map uses lat -55..80 so a 440x164 box keeps ~2.68:1 (true equirectangular)
    map_box = (mx + 8, my0 + 22, mx + 448, my1 - 22)
    LAT_TOP, LAT_BOT = 80.0, -55.0

    def map_xy(lon, lat):
        x0, y0, x1, y1 = map_box
        return (x0 + (lon + 180.0) / 360.0 * (x1 - x0),
                y0 + (LAT_TOP - lat) / (LAT_TOP - LAT_BOT) * (y1 - y0))

    all_items = data["heroes"] + data["grid"]
    pins = [(it["lon"], it["lat"]) for it in all_items]
    placed = []
    adj = []
    for lon, lat in pins:
        px, py = map_xy(lon, lat)
        for dx, dy in [(0, 0), (12, -10), (-12, -10), (12, 10), (-12, 10), (0, -15), (0, 15), (18, 0), (-18, 0)]:
            ok = all((px + dx - qx) ** 2 + (py + dy - qy) ** 2 >= 17 * 17 for qx, qy in placed)
            if ok:
                placed.append((px + dx, py + dy))
                adj.append((px + dx, py + dy))
                break
        else:
            placed.append((px, py))
            adj.append((px, py))
    d.rectangle(map_box, fill=(226, 238, 244))
    for name, poly in CONTINENTS.items():
        pts2 = [map_xy(lon, lat) for lon, lat in poly]
        d.polygon(pts2, fill=(214, 196, 158), outline=(120, 105, 80))
    f_p = font(SANS_B, 7)
    for k, (px, py) in enumerate(adj, start=1):
        r = 6
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED, outline=(255, 255, 255), width=1)
        tw = d.textlength(str(k), font=f_p)
        d.text((px - tw / 2, py - 5), str(k), font=f_p, fill=(255, 255, 255))
    # region list (right of map): count + top story per region
    rx = mx + 464
    f_rh = font(SANS_B, 11)
    d.text((rx, my0 + 22), "BY REGION — TOP STORY", font=f_rh, fill=NAVY)
    region_top = [
        ("AFRICA · 1", "S. Sudan extends voter registration"),
        ("ASIA · 7", "Kunar school blast kills 10, wounds 110"),
        ("EUROPE · 15", "Russia claims 1,246 drones downed"),
        ("N. AMERICA · 6", "Hackers penetrate USAF Cloud One"),
        ("S. AMERICA · 3", "Falklands drilling bid rejected"),
        ("OCEANIA · 2", "Victoria landslide ends 12 yrs of Labor"),
        ("M. EAST · 6", "Houthi missile at Riyadh intercepted"),
    ]
    ry = my0 + 42
    for name, top in region_top:
        d.text((rx, ry), name, font=font(SANS_B, 10), fill=RED)
        d.text((rx + 108, ry), top, font=font(SANS, 10), fill=INK)
        ry += 20

    # --- Story grid: 4 columns x 9 rows ---
    gy0, gy1 = 588, 944
    cols, rows = 4, 9
    cellw = cw // cols
    cellh = (gy1 - gy0) // rows
    for i, item in enumerate(data["grid"]):
        r, c = divmod(i, cols)
        x0 = mx + c * cellw
        y0 = gy0 + r * cellh
        story_cell(d, (x0 + 2, y0 + 1, x0 + cellw - 2, y0 + cellh - 1), item)
        if c > 0:
            d.line([(x0, y0 + 4), (x0, y0 + cellh - 4)], fill=LINE, width=1)
        if r > 0:
            d.line([(x0 + 4, y0), (x0 + cellw - 4, y0)], fill=LINE, width=1)

    # --- DATE CHECK box ---
    dy0, dy1 = 948, 994
    d.rectangle([mx, dy0, W - mx, dy1], fill=(255, 238, 238), outline=RED, width=2)
    d.text((mx + 8, dy0 + 4), "DATE CHECK — WHAT WE LEFT OUT ON PURPOSE",
           font=font(SANS_B, 11), fill=RED)
    f_dc = font(SANS, 10)
    dclines = wrap(d, data["datecheck"], f_dc, cw - 16)
    ly = dy0 + 20
    for ln in dclines[:2]:
        d.text((mx + 8, ly), ln, font=f_dc, fill=INK)
        ly += 13

    # --- Footer ---
    f_f = font(SANS, 8)
    d.text((mx, 998), data["legend"], font=f_f, fill=GREY)
    f_f2 = font(SANS, 9)
    d.text((mx, 1008), "All 38 stories happened or were first reported on Saturday 28 November 2026. Drawn illustrations; no photographs.",
           font=f_f2, fill=GREY)
    return img


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "stories.json"), encoding="utf-8") as f:
        data = json.load(f)
    img = build(data)
    out = os.path.join(here, "entry.png")
    img.save(out, format="PNG", optimize=True)
    print("wrote", out, img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
