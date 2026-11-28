#!/usr/bin/env python3
"""Build the maple texture set from vanilla cherry-wood layouts.

Readability first: vanilla textures encode "what block is this" through their
contrast/structure (plank rows, bark grooves, leaf clusters, door panels,
trapdoor grille).  Rather than inventing new pixel noise, this script keeps the
vanilla luminance structure and maps it onto a red-leaf palette.

Requires the vanilla cherry textures extracted under:
    build/ref/vanilla-tex
(see build/ref; override with MAPLE_VANILLA_TEXTURES).

Run:
    python tools/gen_maple_textures.py
"""

from __future__ import annotations

import math
import os
import random
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
TEX = ROOT / "src/main/resources/assets/verdant_harvest/textures"
MC_TEX = ROOT / "src/main/resources/assets/minecraft/textures"
VANILLA = Path(os.environ.get("MAPLE_VANILLA_TEXTURES", ROOT / "build/ref/vanilla-tex"))

# dark -> light; the shape/contrast comes from the vanilla texture
WOOD_PALETTE = [
    (46, 14, 11),
    (72, 24, 18),
    (100, 38, 28),
    (128, 54, 40),
    (154, 76, 56),
    (180, 102, 78),
]
BARK_PALETTE = [
    (32, 9, 7),
    (52, 16, 11),
    (76, 26, 17),
    (104, 40, 27),
    (132, 60, 41),
    (158, 82, 56),
]
STRAW_PALETTE = [
    (78, 40, 30),
    (108, 56, 42),
    (138, 74, 56),
    (166, 98, 76),
    (190, 122, 96),
    (210, 150, 120),
]
LEAF_PALETTE = [
    (90, 7, 9),       # deep shadow
    (125, 9, 13),
    (158, 15, 16),
    (190, 24, 20),
    (218, 35, 28),
    (236, 62, 45),    # sun-lit leaf
]


def load_source(name: str) -> Image.Image:
    path = VANILLA / name
    if not path.exists():
        raise SystemExit(
            f"missing vanilla reference texture: {path}\n"
            "extract the cherry wood textures into build/ref/vanilla-tex "
            "or set MAPLE_VANILLA_TEXTURES"
        )
    return Image.open(path).convert("RGBA")


def recolor(source: Image.Image, palette) -> Image.Image:
    """Map source luminance onto a palette; alpha and structure are preserved."""
    px = source.load()
    luminance = []
    for y in range(source.height):
        for x in range(source.width):
            r, g, b, a = px[x, y]
            if a > 0:
                luminance.append(0.299 * r + 0.587 * g + 0.114 * b)
    if not luminance:
        return source.copy()

    low, high = min(luminance), max(luminance)
    span = max(1.0, high - low)

    out = Image.new("RGBA", source.size)
    for y in range(source.height):
        for x in range(source.width):
            r, g, b, a = px[x, y]
            if a == 0:
                out.putpixel((x, y), (0, 0, 0, 0))
                continue
            t = max(0.0, min(0.999, ((0.299 * r + 0.587 * g + 0.114 * b) - low) / span))
            scaled = t * (len(palette) - 1)
            lo = int(scaled)
            frac = scaled - lo
            c1 = palette[lo]
            c2 = palette[min(len(palette) - 1, lo + 1)]
            color = tuple(int(c1[k] * (1 - frac) + c2[k] * frac) for k in range(3))
            out.putpixel((x, y), (*color, a))
    return out


def save(name: str, image: Image.Image, folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    image.save(folder / name)


# --- custom falling-leaf particle ------------------------------------------
def gen_particle_leaf(seed: int, variant: int):
    """16x16 five-lobed maple leaf; the particle is small, so keep it readable."""
    mask = [
        ".......##.......",
        "......####......",
        ".....######.....",
        "#....######....#",
        "##..########..##",
        "###.########.###",
        "################",
        ".##############.",
        "..############..",
        ".##.########.##.",
        "###..######..###",
        ".##...####...##.",
        "..#....##....#..",
        ".......##.......",
        ".......##.......",
        ".......##.......",
    ]
    grid = [list(row) for row in mask]
    if variant & 1:
        grid = [row[::-1] for row in grid]
    for _ in range(variant >> 1):
        grid = [list(row) for row in zip(*grid[::-1])]

    px = [[(0, 0, 0, 0) for _ in range(16)] for _ in range(16)]
    for y in range(16):
        for x in range(16):
            if grid[y][x] != "#":
                continue
            distance = abs(x - 7.5) + abs(y - 8)
            if distance < 3:
                color = LEAF_PALETTE[5]
            elif distance < 6:
                color = LEAF_PALETTE[4]
            elif distance < 9:
                color = LEAF_PALETTE[3]
            else:
                color = LEAF_PALETTE[2]
            if abs(x - 7.5) < 1:
                color = LEAF_PALETTE[1]
            if x in (7, 8) and y >= 13:
                color = WOOD_PALETTE[1]
            px[y][x] = (*color, 255)

    out = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            out.putpixel((x, y), px[y][x])
    return out


def solidify(pixels):
    """Keep palette tuples as 3-tuples; PIL handles RGBA conversion."""
    return pixels


def main() -> None:
    # wood / bark based blocks use the vanilla cherry layout + wood palette
    planks = recolor(load_source("block_cherry_planks.png"), WOOD_PALETTE)
    log = recolor(load_source("block_cherry_log.png"), BARK_PALETTE)
    log_top = recolor(load_source("block_cherry_log_top.png"), BARK_PALETTE)
    stripped_log = recolor(load_source("block_stripped_cherry_log.png"), STRAW_PALETTE)
    stripped_top = recolor(load_source("block_stripped_cherry_log_top.png"), STRAW_PALETTE)
    leaves = recolor(load_source("block_cherry_leaves.png"), LEAF_PALETTE)
    sapling = recolor(load_source("block_cherry_sapling.png"), LEAF_PALETTE)
    door_top = recolor(load_source("block_cherry_door_top.png"), WOOD_PALETTE)
    door_bottom = recolor(load_source("block_cherry_door_bottom.png"), WOOD_PALETTE)
    trapdoor = recolor(load_source("block_cherry_trapdoor.png"), WOOD_PALETTE)
    sign = recolor(load_source("block_cherry_sign.png"), WOOD_PALETTE)
    hanging_sign = recolor(load_source("block_cherry_hanging_sign.png"), WOOD_PALETTE)

    save("maple_planks.png", planks, TEX / "block")
    save("maple_log.png", log, TEX / "block")
    save("maple_log_top.png", log_top, TEX / "block")
    save("stripped_maple_log.png", stripped_log, TEX / "block")
    save("stripped_maple_log_top.png", stripped_top, TEX / "block")
    save("maple_leaves.png", leaves, TEX / "block")
    save("maple_sapling.png", sapling, TEX / "block")
    save("maple_door_top.png", door_top, TEX / "block")
    save("maple_door_bottom.png", door_bottom, TEX / "block")
    save("maple_trapdoor.png", trapdoor, TEX / "block")
    save("maple_sign.png", sign, TEX / "block")
    save("maple_hanging_sign.png", hanging_sign, TEX / "block")

    save("maple_door.png", recolor(load_source("item_cherry_door.png"), WOOD_PALETTE), TEX / "item")
    save("maple_sign.png", recolor(load_source("item_cherry_sign.png"), WOOD_PALETTE), TEX / "item")
    save("maple_hanging_sign.png",
         recolor(load_source("item_cherry_hanging_sign.png"), WOOD_PALETTE), TEX / "item")

    save("maple.png", recolor(load_source("gui_signs_cherry.png"), WOOD_PALETTE), MC_TEX / "gui/signs")
    save("maple.png", recolor(load_source("gui_hanging_signs_cherry.png"), WOOD_PALETTE),
         MC_TEX / "gui/hanging_signs")

    for variant in range(8):
        save(f"maple_leaf_{variant}.png", gen_particle_leaf(30, variant), TEX / "particle")


if __name__ == "__main__":
    main()
