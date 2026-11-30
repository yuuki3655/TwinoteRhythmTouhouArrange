#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Draw the U.N.OWEN WAS HER scene's art: our own pixel art, drawn by us, not
from any game or show: box.png (a mountain shrine at night, a torii and a
cedar grove) and sprites.png (the moon, fireworks). The engine's
tools/scenegfx.py converts them during the build; this script only needs to
run again after editing the drawings below.

Usage: python3 make_art.py [--preview PNG]   (needs Pillow)
"""
import pathlib
import sys

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent

# BG palette 4: the script changes 2 (sky) and 3 (light) by section
PANEL, NAVY, SKY, LIGHT = (12, 14, 34), (38, 46, 102), (32, 40, 152), (216, 216, 216)
BG_PAL = [PANEL, NAVY, SKY, LIGHT]
OUTLINE = (24, 16, 48)


def save(img, palette, name):
    flat = [c for rgb in palette for c in rgb]
    img.putpalette(flat + [0] * (768 - len(flat)))
    img.save(HERE / name)


# --- box: 72 x 56, picture x 4-67, y 3-52 inside a navy frame -----------------
# Mirror-symmetric about x = 35.5 so scenegfx reuses the flipped tiles: m is
# the distance-from-the-edge coordinate of the left half (0-35).
W, H = 72, 56
X0, Y0, X1, Y1 = 4, 3, 67, 52
GROUND = 41


def tree(m, y):
    """A cedar centered at m = 6: a tip, then tiers repeating every 8 rows
    (rows 3-4 of the box share their tiles)."""
    if y < 16:
        return False
    if y < 24:
        hw = (y - 16) // 2                      # the tip: 0-3
    else:
        hw = 2 + (y % 8) // 2                   # a tier: 2-5
    return abs(m - 6) <= hw


def torii(m, y):
    if y == 16 and 9 <= m <= 11:                # the upturned tips
        return True
    if y == 17 and m >= 10:
        return True
    if y == 18 and m >= 11:
        return True
    if y == 19 and m >= 13:
        return True
    if y in (22, 23) and m >= 15:               # the lower beam
        return True
    if 19 <= m <= 21 and 19 <= y < GROUND:      # the pillars
        return True
    if y == GROUND and 18 <= m <= 22:           # their bases
        return True
    return False


def plaque(m, y):
    """-> 1 border, 3 lit face, None outside (the plaque between the beams)."""
    if 19 <= y <= 22 and m >= 33:
        return 3 if y in (20, 21) and m >= 34 else 1
    return None


def box_pixel(x, y):
    if not (X0 - 1 <= x <= X1 + 1 and Y0 - 1 <= y <= Y1 + 1):
        return 0
    if x in (X0 - 1, X1 + 1) or y in (Y0 - 1, Y1 + 1):
        return 1                                # frame
    m = min(x, W - 1 - x)
    if y == GROUND and torii(m, y):
        return 1
    if y >= GROUND:                             # stone steps: navy, edges in sky color
        return 2 if y in (44, 49) else 1
    p = plaque(m, y)
    if p is not None:
        return p
    if torii(m, y) or tree(m, y):
        return 1
    if (m, y) in ((6, 9), (5, 13)):             # two stars (the light color),
        return 3                                # in the frame's own tiles
    return 2


box = Image.new("P", (W, H))
box.putdata([box_pixel(x, y) for y in range(H) for x in range(W)])
save(box, BG_PAL, "box.png")

# --- sprites --------------------------------------------------------------------
# OBJ palettes: 1 moon, the others are the fireworks' colors
# (1 dark, 2 the color itself, 3 the hot center)
OBJ_PAL = [
    (0, 0, 0), (184, 24, 96), (255, 112, 168), (255, 232, 240),    # 0 rose
    (0, 0, 0), (168, 160, 120), (248, 240, 192), (255, 255, 236),  # 1 moon
    (0, 0, 0), (200, 112, 16), (255, 208, 64), (255, 255, 216),    # 2 gold
    (0, 0, 0), (24, 112, 200), (96, 216, 255), (232, 255, 255),    # 3 cyan
    (0, 0, 0), (32, 136, 64), (128, 240, 112), (240, 255, 224),    # 4 green
    (0, 0, 0), (112, 64, 208), (200, 152, 255), (248, 236, 255),   # 5 violet
]

MOON = [
    "................",
    "................",
    "......1111......",
    "....11222211....",
    "...1222223321...",
    "...1222222331...",
    "..122222222321..",
    "..122222222221..",
    "..112222222221..",
    "..122122222221..",
    "...1222222221...",
    "...1112222211...",
    "....11222211....",
    "......1111......",
    "................",
    "................",
]
# The rocket on its way up, the flash of the burst, then the burst itself: the
# top left 12 x 12 of three 24 x 24 pictures, which the scene mirrors.
ROCKET = ["...3....", "...3....", "...32...", "...2....", "...2....", "....1...", "...1....", "........"]
FLASH = ["........", "...33...", "..3333..", ".333333.", ".333333.", "..3333..", "...33...", "........"]
BURSTS = [
    ["............",                            # small: eight rays from the center
     "............",
     "............",
     "............",
     "...........2",
     ".....2.....2",
     "......2....3",
     ".......3...3",
     "........3...",
     ".........3.3",
     "..........33",
     "....2233.333"],
    ["...........2",                            # the full ring
     "......2....2",
     "...2...3...3",
     "....2..1...1",
     "..2..3......",
     ".....1......",
     ".23..1..1..1",
     "...31.......",
     "............",
     "......1.....",
     "............",
     "2231..1....."],
    ["...........2",                            # sparks
     "....2.......",
     "............",
     ".......1....",
     "............",
     ".2.........1",
     "............",
     "...1........",
     "............",
     "............",
     "............",
     "2....1......"],
]


assert len(MOON) == 16 and all(len(r) == 16 for r in MOON)
assert all(len(b) == 12 and all(len(r) == 12 for r in b) for b in BURSTS)

def mirrored(quarter):
    """The 24 x 24 picture of a top left quarter."""
    top = [row + row[::-1] for row in quarter]
    return top + top[::-1]


# Sheet layout (tile n at x = 8 * (n % 2), y = 8 * (n // 2)); the scene file
# uses the same numbers (SH_*): 0-3 moon (TL TR BL BR), 4 rocket, 5 flash, then
# each burst's corner, top edge, left edge and center (the rest is mirrored).
def cell(rows, ox, oy):
    return [row[ox:ox + 8] for row in rows[oy:oy + 8]]


tiles = [(cell(MOON, x, y), 1) for y in (0, 8) for x in (0, 8)]
# The fireworks are drawn in the last palette, because scenegfx exports the
# palettes up to the highest one used; the scene picks each one's color.
tiles += [(ROCKET, 5), (FLASH, 5)]
tiles += [(cell(mirrored(b), x, y), 5) for b in BURSTS for y in (0, 8) for x in (0, 8)]
sheet = Image.new("P", (16, 8 * ((len(tiles) + 1) // 2)))
for t, (rows, pal) in enumerate(tiles):
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                sheet.putpixel(((t % 2) * 8 + x, (t // 2) * 8 + y), pal * 4 + int(ch))
save(sheet, OBJ_PAL, "sprites.png")

if "--preview" in sys.argv:                     # the box with the moon and fireworks, 6x
    out = pathlib.Path(sys.argv[sys.argv.index("--preview") + 1])
    rgb = box.convert("RGB")

    def blit(rows, dx, dy, pal):
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch != ".":
                    rgb.putpixel((dx + x, dy + y), OBJ_PAL[pal * 4 + int(ch)])

    blit(MOON, 12, 2, 1)
    for burst, x, y, pal in ((0, 24, 4, 2), (1, 6, 10, 3), (2, 41, 5, 4)):
        blit(mirrored(BURSTS[burst]), x, y, pal)
    blit(ROCKET, 34, 30, 0)
    rgb.resize((W * 6, H * 6), Image.NEAREST).save(out)
