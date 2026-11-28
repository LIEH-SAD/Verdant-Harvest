#!/usr/bin/env python3
"""Generate the maple wood / maple forest textures (16x16 pixel art).

The whole set is derived from two colours asked for by design:
  * wood      #751F1D  (dark maple red, planks/logs/doors/signs)
  * grass     #EC4D38  (maple forest grass tint, used by the biome JSON)
Every other shade is a small, hand-tuned offset around those two so the set reads
as one coherent palette in game instead of flat blocks of colour.

Run with the bundled Python (Pillow is available):
    python tools/gen_maple_textures.py
"""

from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
TEX = ROOT / "src/main/resources/assets/verdant_harvest/textures"
MC_TEX = ROOT / "src/main/resources/assets/minecraft/textures"

# --- palette -----------------------------------------------------------------
# wood: #751F1D is BASE, everything else is a neighbouring value.
DEEP = (43, 10, 9)
SHADOW = (58, 15, 13)
DARK = (74, 18, 16)
BASE = (117, 31, 29)      # #751F1D
MID = (133, 38, 31)
LIGHT = (152, 49, 38)
PALE = (174, 66, 48)
HOT = (200, 84, 58)

# leaves: red maple canopy, with a few highlights borrowed from the grass tint.
LEAF_PALETTE = [
    (242, 132, 96),   # sun-lit edge
    (236, 102, 72),
    (226, 78, 54),
    (208, 62, 44),
    (180, 47, 34),
    (150, 37, 28),    # deep canopy
]
LEAF_EDGE = (112, 26, 19)

OAK_RING = [PALE, MID, BASE, DARK]

TRANSPARENT = (0, 0, 0, 0)


def clamp(value: int) -> int:
    return max(0, min(255, value))


def jitter(color, rng: random.Random, amount: int = 6):
    """Tiny per-pixel value noise so large areas do not look like flat paint."""
    return (
        clamp(color[0] + rng.randint(-amount, amount)),
        clamp(color[1] + rng.randint(-amount, amount)),
        clamp(color[2] + rng.randint(-amount, amount)),
        255,
    )


def new_canvas(width: int = 16, height: int = 16):
    return [[TRANSPARENT for _ in range(width)] for _ in range(height)]


def save(name: str, pixels, folder: Path = TEX / "block") -> None:
    height = len(pixels)
    width = len(pixels[0])
    image = Image.new("RGBA", (width, height))
    for y in range(height):
        for x in range(width):
            image.putpixel((x, y), pixels[y][x])
    folder.mkdir(parents=True, exist_ok=True)
    image.save(folder / name)


# ---------------------------------------------------------------------------
# planks
# ---------------------------------------------------------------------------
def gen_planks(seed: int = 1):
    rng = random.Random(seed)
    px = new_canvas()
    seams = [3, 11, 7, 15]
    for row in range(4):
        y0 = row * 4
        seam_x = seams[row]
        for y in range(y0, y0 + 4):
            for x in range(16):
                if y == y0:
                    color = MID
                elif y == y0 + 3:
                    color = DARK
                else:
                    color = BASE
                # faint vertical grain inside each plank
                if (x * 5 + row * 3 + y) % 9 == 0 and color is BASE:
                    color = MID
                if (x * 3 + y * 5) % 13 == 0 and color is BASE:
                    color = SHADOW
                if x == seam_x:
                    color = SHADOW
                px[y][x] = jitter(color, rng, 4)
    # a few small knots and light flecks
    for kx, ky in ((5, 5), (13, 13), (9, 1)):
        px[ky][kx] = jitter(DEEP, rng, 2)
        if ky + 1 < 16:
            px[ky + 1][kx] = jitter(DARK, rng, 2)
    for _ in range(6):
        x, y = rng.randrange(16), rng.randrange(16)
        px[y][x] = jitter(PALE if rng.random() < 0.4 else LIGHT, rng, 3)
    return px


# ---------------------------------------------------------------------------
# logs
# ---------------------------------------------------------------------------
def gen_log_side(seed: int = 2):
    rng = random.Random(seed)
    px = new_canvas()
    # vertical bark ridges, broken up into short segments
    ridge = {2: DEEP, 3: PALE, 6: SHADOW, 7: LIGHT, 10: DARK, 11: MID, 14: DEEP, 0: SHADOW}
    for y in range(16):
        for x in range(16):
            if x in ridge:
                color = ridge[x]
            elif (x + y // 3) % 5 == 0:
                color = SHADOW
            else:
                color = DARK if (x * 7 + y) % 3 else BASE
            # bark breaks: short horizontal notches
            if (x * 13 + y * 3) % 17 == 0:
                color = DEEP
            px[y][x] = jitter(color, rng, 5)
    # horizontal bark cracks
    for cy in (4, 10):
        for x in range(2, 14):
            if x % 3 != 0:
                px[cy][x] = jitter(SHADOW, rng, 3)
                px[cy + 1][x] = jitter(DEEP, rng, 3)
    # two knots
    for cx, cy in ((5, 7), (11, 12)):
        for dx, dy, color in ((0, 0, DEEP), (1, 0, SHADOW), (0, 1, SHADOW), (1, 1, DARK)):
            px[(cy + dy) % 16][(cx + dx) % 16] = jitter(color, rng, 2)
    return px


def gen_log_top(seed: int = 3):
    rng = random.Random(seed)
    px = new_canvas()
    for y in range(16):
        for x in range(16):
            if x in (0, 15) or y in (0, 15):
                color = SHADOW if (x + y) % 3 else DEEP
                px[y][x] = jitter(color, rng, 5)
                continue
            distance = math.hypot(x - 7.5, y - 7.5)
            if distance < 1.8:
                color = PALE
            else:
                index = min(len(OAK_RING) - 1, int(distance / 2.0))
                color = OAK_RING[index]
            px[y][x] = jitter(color, rng, 4)
    return px


def gen_stripped_side(seed: int = 4):
    rng = random.Random(seed)
    px = new_canvas()
    for x in range(16):
        if x % 4 == 1:
            shade = LIGHT
        elif x % 4 == 3:
            shade = DARK
        else:
            shade = MID
        for y in range(16):
            color = shade
            if (x * 11 + y * 7) % 19 == 0:
                color = PALE
            if (x * 5 + y * 3) % 23 == 0:
                color = SHADOW
            # slight wobble on the grain lines
            if x % 4 == 1 and y % 6 == 0:
                color = BASE
            px[y][x] = jitter(color, rng, 4)
    for ky in (4, 12):
        px[ky][6] = jitter(DARK, rng, 2)
        px[ky][7] = jitter(PALE, rng, 2)
    return px


def gen_stripped_top(seed: int = 5):
    rng = random.Random(seed)
    px = new_canvas()
    for y in range(16):
        for x in range(16):
            if x in (0, 15) or y in (0, 15):
                px[y][x] = jitter(SHADOW, rng, 4)
                continue
            distance = math.hypot(x - 7.5, y - 7.5)
            if distance < 2.0:
                color = PALE
            elif int(distance) % 3 == 0:
                color = LIGHT
            elif int(distance) % 3 == 1:
                color = MID
            else:
                color = BASE
            px[y][x] = jitter(color, rng, 4)
    return px


# ---------------------------------------------------------------------------
# leaves
# ---------------------------------------------------------------------------
def gen_leaves(seed: int = 6):
    rng = random.Random(seed)
    phases = [rng.random() * math.tau for _ in range(6)]

    def fine(x, y):
        return (math.sin(x * 2.1 + phases[0])
                + math.sin(y * 1.7 + phases[1])
                + math.sin((x + y) * 1.3 + phases[2])) / 3.0

    def coarse(x, y):
        return (math.sin(x * 0.6 + phases[3])
                + math.sin(y * 0.8 + phases[4])
                + math.sin((x - y) * 0.5 + phases[5])) / 3.0

    px = new_canvas()
    for y in range(16):
        for x in range(16):
            cover = coarse(x, y)
            hole_chance = 0.13 + (0.10 if cover < -0.3 else 0.0)
            if rng.random() < hole_chance:
                continue
            value = min(1.0, max(0.0, 0.72 + 0.30 * fine(x, y) + 0.18 * cover))
            index = 5 - min(5, int(value * 6))
            index = max(0, min(5, index + rng.choice([-1, 0, 0, 1])))
            px[y][x] = jitter(LEAF_PALETTE[index], rng, 4)

    # dark rim around the holes so the canopy still reads as clumps
    for y in range(16):
        for x in range(16):
            if px[y][x][3] == 0:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < 16 and 0 <= ny < 16 and px[ny][nx][3] == 0:
                    if rng.random() < 0.7:
                        px[y][x] = jitter(LEAF_EDGE, rng, 3)
                    break
    return px


def leaf_pixel(rng: random.Random):
    index = rng.choices(range(6), weights=[1, 2, 3, 4, 3, 2])[0]
    return jitter(LEAF_PALETTE[index], rng, 4)


# ---------------------------------------------------------------------------
# sapling
# ---------------------------------------------------------------------------
def gen_sapling(seed: int = 7):
    rng = random.Random(seed)
    px = new_canvas()

    # trunk and two small branches
    for y in range(9, 16):
        px[y][7] = jitter(BASE, rng, 3)
        px[y][8] = jitter(DARK, rng, 3)
    for x, y in ((6, 10), (5, 11), (9, 10), (10, 11)):
        px[y][x] = jitter(DARK, rng, 3)

    # canopy: overlapping clumps with ragged edges, then a few holes
    for cx, cy, radius in ((7.5, 5.4, 4.3), (4.0, 7.9, 2.8), (11.0, 8.3, 2.8), (7.0, 2.6, 2.5)):
        for y in range(16):
            for x in range(16):
                distance = math.hypot(x - cx, y - cy)
                if distance <= radius * (0.9 + 0.16 * rng.random()):
                    px[y][x] = leaf_pixel(rng)

    for _ in range(9):
        x, y = rng.randrange(2, 14), rng.randrange(2, 13)
        if px[y][x][3]:
            px[y][x] = TRANSPARENT

    # darken the lower rim so the sapling sits on the ground visually
    for y in range(16):
        for x in range(16):
            if px[y][x][3] and y + 1 < 16 and px[y + 1][x][3] == 0:
                px[y][x] = jitter(LEAF_EDGE, rng, 3)
    return px


# ---------------------------------------------------------------------------
# door / trapdoor
# ---------------------------------------------------------------------------
def gen_door(seed: int, bottom: bool):
    rng = random.Random(seed)
    px = new_canvas()
    for y in range(16):
        for x in range(16):
            edge = x in (0, 15) or y in (0, 15)
            inner_frame = x in (1, 14) or y in (1, 14)
            if edge:
                color = SHADOW
            elif inner_frame:
                color = PALE if (x == 1 or y == 1) else DARK
            elif x in (2, 7, 8, 13):
                color = DARK
            else:
                color = BASE
            px[y][x] = jitter(color, rng, 4)
    # recessed panels: two on the bottom half, one tall on top
    panels = [(3, 3, 5, 5), (9, 3, 12, 5)] if not bottom else [(3, 3, 5, 4), (9, 3, 12, 4), (3, 7, 12, 13)]
    if bottom:
        panels = [(3, 3, 5, 6), (9, 3, 12, 6), (3, 9, 12, 13)]
    for x0, y0, x1, y1 in panels:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or y in (y0, y1):
                    px[y][x] = jitter(SHADOW, rng, 2)
                else:
                    px[y][x] = jitter(MID, rng, 3)
        for x in range(x0, x1 + 1):
            px[y0][x] = jitter(DEEP, rng, 2)
    if bottom:
        # handle
        px[8][12] = jitter(PALE, rng, 2)
        px[8][13] = jitter(HOT, rng, 2)
    return px


def gen_trapdoor(seed: int):
    rng = random.Random(seed)
    px = new_canvas()
    for y in range(16):
        for x in range(16):
            if x in (0, 1, 14, 15) or y in (0, 1, 14, 15):
                color = SHADOW if (x + y) % 4 else DEEP
            elif y in (4, 8, 12):
                color = DARK
            elif x in (7, 8):
                color = MID
            else:
                color = BASE
            px[y][x] = jitter(color, rng, 4)
    # two iron-ish dark braces
    for y in range(2, 14):
        for x in (3, 4, 11, 12):
            px[y][x] = jitter(DARK if x % 2 else SHADOW, rng, 3)
    return px


# ---------------------------------------------------------------------------
# signs
# ---------------------------------------------------------------------------
def _plank_fill(px, rng, x0, y0, x1, y1, shades, seam_offset=0):
    """Fill a rectangle with horizontal plank rows (1px dark seam every 4px)."""
    for y in range(y0, y1):
        row = (y - y0) % 4
        for x in range(x0, x1):
            if row == 0:
                color = shades[0]
            elif row == 3:
                color = shades[2]
            else:
                color = shades[1]
            if (x + seam_offset) % 13 == 0:
                color = shades[3]
            px[y][x] = jitter(color, rng, 4)


def gen_sign_block(seed: int):
    """32x32 sign sheet matching the vanilla template_sign UV layout."""
    rng = random.Random(seed)
    px = [[TRANSPARENT for _ in range(32)] for _ in range(32)]
    board = (MID, BASE, DARK, SHADOW)
    edge = (DARK, SHADOW, DEEP, DEEP)

    # front / back boards (template samples x 0..24, y 1..14 and y 8..15)
    _plank_fill(px, rng, 0, 2, 24, 14, board)
    _plank_fill(px, rng, 0, 16, 24, 28, board)
    # board side edges
    for y0, y1 in ((2, 14), (16, 28)):
        for y in range(y0, y1):
            for x in range(24, 26):
                px[y][x] = jitter(edge[(y - y0) % 3], rng, 3)
    # top / bottom edges of the board
    for x in range(0, 26):
        px[0][x] = jitter(DEEP, rng, 2)
        px[1][x] = jitter(edge[0], rng, 3)
        px[28][x] = jitter(edge[0], rng, 3)
        px[29][x] = jitter(DEEP, rng, 2)
    # post: vertical grain
    for y in range(0, 32):
        for x in range(28, 32):
            base = PALE if x == 28 else BASE if x == 29 else SHADOW
            px[y][x] = jitter(base, rng, 4)
        if y % 6 == 0:
            for x in range(28, 32):
                px[y][x] = jitter(DARK, rng, 2)
    return px


def gen_hanging_sign_block(seed: int):
    rng = random.Random(seed)
    px = [[TRANSPARENT for _ in range(32)] for _ in range(32)]
    board = (DARK, MID, BASE, SHADOW)

    # board front / back (template samples x 0..16 and x 18..32 at y 16..26)
    _plank_fill(px, rng, 0, 16, 32, 26, board)
    _plank_fill(px, rng, 0, 26, 32, 28, board)
    for x in range(0, 32):
        px[14][x] = jitter(SHADOW, rng, 3)
        px[15][x] = jitter(DEEP, rng, 3)
    # chains: two dark vertical links per side
    for x0 in (22, 28):
        for y in range(6, 15):
            for x in range(x0, x0 + 3):
                color = SHADOW if (y // 2) % 2 else DEEP
                px[y][x] = jitter(color, rng, 3)
    return px


def gen_sign_item(seed: int, hanging: bool):
    rng = random.Random(seed)
    px = new_canvas()
    if hanging:
        # chains
        for y in range(0, 5):
            for x in (4, 5, 10, 11):
                px[y][x] = jitter(SHADOW if (y % 2) else DARK, rng, 2)
        board_y0, board_y1 = 5, 13
    else:
        # post
        for y in range(8, 16):
            px[y][7] = jitter(BASE, rng, 2)
            px[y][8] = jitter(DARK, rng, 2)
        board_y0, board_y1 = 3, 8

    for y in range(board_y0, board_y1 + 1):
        for x in range(2, 14):
            if x in (2, 13) or y in (board_y0, board_y1):
                color = DEEP if (x, y) in ((2, board_y0), (13, board_y0)) else SHADOW
            else:
                color = BASE if y in (board_y0 + 2, board_y1 - 1) else MID
            px[y][x] = jitter(color, rng, 3)
    # carved lines
    for y in (board_y0 + 2, board_y0 + 4):
        for x in range(4, 12):
            px[y][x] = jitter(DARK, rng, 2)
    return px


def gen_door_item(seed: int):
    rng = random.Random(seed)
    px = new_canvas()
    for y in range(1, 16):
        for x in range(4, 12):
            if x in (4, 11) or y in (1, 15):
                color = SHADOW
            elif x in (5, 10):
                color = PALE
            else:
                color = BASE
            px[y][x] = jitter(color, rng, 3)
    for y0, y1 in ((4, 10), (12, 14)):
        for y in range(y0, y1 + 1):
            for x in range(6, 10):
                if x in (6, 9) or y in (y0, y1):
                    px[y][x] = jitter(DARK, rng, 2)
                else:
                    px[y][x] = jitter(MID, rng, 2)
    px[8][9] = jitter(HOT, rng, 2)
    return px


def gen_gui_sign(seed: int, height: int, width: int = 24):
    rng = random.Random(seed)
    px = [[TRANSPARENT for _ in range(width)] for _ in range(height)]
    for y in range(height):
        for x in range(width):
            if x in (0, 1, width - 2, width - 1) or y in (0, 1, height - 2, height - 1):
                color = DEEP if x in (0, width - 1) or y in (0, height - 1) else SHADOW
            elif x in (2, width - 3) or y in (2, height - 3):
                color = DARK
            elif (x * 7 + y * 3) % 13 == 0:
                color = PALE
            else:
                color = BASE
            px[y][x] = jitter(color, rng, 3)
    return px


def main() -> None:
    save("maple_planks.png", gen_planks())
    save("maple_log.png", gen_log_side())
    save("maple_log_top.png", gen_log_top())
    save("stripped_maple_log.png", gen_stripped_side())
    save("stripped_maple_log_top.png", gen_stripped_top())
    save("maple_leaves.png", gen_leaves())
    save("maple_sapling.png", gen_sapling())
    save("maple_door_top.png", gen_door(10, bottom=False))
    save("maple_door_bottom.png", gen_door(11, bottom=True))
    save("maple_trapdoor.png", gen_trapdoor(12))
    save("maple_sign.png", gen_sign_block(13))
    save("maple_hanging_sign.png", gen_hanging_sign_block(14))

    save("maple_door.png", gen_door_item(15), TEX / "item")
    save("maple_sign.png", gen_sign_item(16, hanging=False), TEX / "item")
    save("maple_hanging_sign.png", gen_sign_item(17, hanging=True), TEX / "item")

    save("maple.png", gen_gui_sign(18, 26), MC_TEX / "gui/signs")
    save("maple.png", gen_gui_sign(19, 16, width=16), MC_TEX / "gui/hanging_signs")


if __name__ == "__main__":
    main()
