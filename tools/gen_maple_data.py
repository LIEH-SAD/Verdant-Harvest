#!/usr/bin/env python3
"""Generate the maple wood block/item data plus the maple forest worldgen data.

Most block/item JSON is cloned from the vanilla cherry set (state -> model mappings,
crafting recipes, loot tables, recipe advancements) and renamed to the maple
namespace. Cloning keeps every property combination and the 26.x JSON schema
exactly right; only identifiers change.

The remaining files (tags, lang, worldgen biome / tree features) are authored here.

Requires a directory with the vanilla 26.2 data extracted, for example:
    build/ref/cherry            (used by this repository)
Override with the VANILLA_JSON environment variable.
"""

from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "src/main/resources"
VANILLA = Path(os.environ.get("VANILLA_JSON", ROOT / "build/ref/cherry"))

NS = "verdant_harvest"
ASSETS = RES / "assets" / NS
DATA = RES / "data" / NS

# 26.2 and 26.3 have incompatible worldgen data layouts (configured_feature vs
# feature registry, and the 26.3 biome spawner attribute), so each node gets its
# own resource root; build.*.gradle.kts adds `src/<version>/resources` to the
# source set for the matching node.
RES_262 = ROOT / "src/26.2/resources"
RES_263 = ROOT / "src/26.3/resources"
WORLDGEN_262 = RES_262 / "data" / NS / "worldgen"
WORLDGEN_263 = RES_263 / "data" / NS / "worldgen"

# longest-first so e.g. stripped_* and *_fence_gate win over their prefixes
RENAMES = [
    ("stripped_cherry_log_top", "stripped_maple_log_top"),
    ("stripped_cherry_log", "stripped_maple_log"),
    ("stripped_cherry_wood", "stripped_maple_wood"),
    ("cherry_wall_hanging_sign", "maple_wall_hanging_sign"),
    ("cherry_wall_sign", "maple_wall_sign"),
    ("cherry_hanging_sign", "maple_hanging_sign"),
    ("cherry_pressure_plate", "maple_pressure_plate"),
    ("cherry_fence_gate", "maple_fence_gate"),
    ("cherry_trapdoor", "maple_trapdoor"),
    ("cherry_sapling", "maple_sapling"),
    ("cherry_leaves", "maple_leaves"),
    ("cherry_button", "maple_button"),
    ("cherry_planks", "maple_planks"),
    ("cherry_log_top", "maple_log_top"),
    ("cherry_log", "maple_log"),
    ("cherry_wood", "maple_wood"),
    ("cherry_stairs", "maple_stairs"),
    ("cherry_slab", "maple_slab"),
    ("cherry_fence", "maple_fence"),
    ("cherry_sign", "maple_sign"),
    ("cherry_door", "maple_door"),
]

EXCLUDED = ("boat", "chest", "shelf", "potted")

BLOCKS = [
    "maple_log",
    "maple_wood",
    "stripped_maple_log",
    "stripped_maple_wood",
    "maple_planks",
    "maple_stairs",
    "maple_slab",
    "maple_fence",
    "maple_fence_gate",
    "maple_door",
    "maple_trapdoor",
    "maple_button",
    "maple_pressure_plate",
    "maple_sign",
    "maple_wall_sign",
    "maple_hanging_sign",
    "maple_wall_hanging_sign",
    "maple_leaves",
    "maple_sapling",
]

ITEMS = [b for b in BLOCKS if b not in ("maple_wall_sign", "maple_wall_hanging_sign")]


def ns(path: str) -> str:
    return f"{NS}:{path}"


def write(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def map_name(name: str) -> str:
    out = name
    for old, new in RENAMES:
        out = out.replace(old, new)
    return out


def transform(value):
    if isinstance(value, str):
        out = map_name(value)
        if "maple_" in out:
            if out.startswith("#minecraft:"):
                out = "#" + ns(out[len("#minecraft:"):])
            elif out.startswith("minecraft:"):
                out = ns(out[len("minecraft:"):])
        return out
    if isinstance(value, list):
        return [transform(v) for v in value]
    if isinstance(value, dict):
        return {k: transform(v) for k, v in value.items()}
    return value


def wanted(filename: str) -> bool:
    stem = filename[:-5] if filename.endswith(".json") else filename
    if "cherry" not in stem:
        return False
    return not any(word in stem for word in EXCLUDED)


def clone_json_tree(source_root: Path, target_root: Path) -> int:
    """Copy every cherry JSON under source_root, renaming files and identifiers."""
    count = 0
    for source in source_root.rglob("*.json"):
        if not wanted(source.name):
            continue
        relative = source.relative_to(source_root)
        target = target_root / relative.parent / map_name(source.name)
        payload = json.loads(source.read_text(encoding="utf-8"))
        write(target, transform(payload))
        count += 1
    return count


def clone_assets() -> int:
    count = 0
    for folder in ("blockstates", "items", "models/block", "models/item"):
        count += clone_json_tree(
            VANILLA / "assets/minecraft" / folder,
            ASSETS / folder,
        )
    return count


def clone_data() -> int:
    count = 0
    count += clone_json_tree(VANILLA / "data/minecraft/recipe", DATA / "recipe")
    count += clone_json_tree(VANILLA / "data/minecraft/loot_table/blocks", DATA / "loot_table/blocks")
    # vanilla has no loot tables for the wall variants; the block id is what
    # selects a loot table, so provide them explicitly.
    for wall, item in (("maple_wall_sign", "maple_sign"),
                       ("maple_wall_hanging_sign", "maple_hanging_sign")):
        write(DATA / f"loot_table/blocks/{wall}.json", {
            "type": "minecraft:block",
            "pools": [{
                "conditions": [{"condition": "minecraft:survives_explosion"}],
                "entries": [{"type": "minecraft:item", "name": ns(item)}],
                "rolls": 1.0,
            }],
            "random_sequence": ns(f"blocks/{wall}"),
        })
    return count


def clone_advancements(target_root: Path, modern: bool) -> int:
    """Recipe advancements; 26.3 renamed the recipe_unlocked condition key."""
    source_root = VANILLA / "data/minecraft/advancement/recipes"
    count = 0
    for source in source_root.rglob("*.json"):
        if not wanted(source.name):
            continue
        relative = source.relative_to(source_root)
        payload = transform(json.loads(source.read_text(encoding="utf-8")))
        for criterion in payload.get("criteria", {}).values():
            if criterion.get("trigger") != "minecraft:recipe_unlocked":
                continue
            conditions = criterion.setdefault("conditions", {})
            if modern:
                if "recipe" in conditions:
                    conditions["recipes"] = conditions.pop("recipe")
            elif "recipes" in conditions:
                conditions["recipe"] = conditions.pop("recipes")
        write(target_root / relative.parent / map_name(source.name), payload)
        count += 1
    return count


# ---------------------------------------------------------------------------
# tags
# ---------------------------------------------------------------------------
LOG_BLOCKS = ["maple_log", "maple_wood", "stripped_maple_log", "stripped_maple_wood"]

BLOCK_TAGS = {
    "logs": LOG_BLOCKS,
    "logs_that_burn": LOG_BLOCKS,
    "planks": ["maple_planks"],
    "wooden_stairs": ["maple_stairs"],
    "wooden_slabs": ["maple_slab"],
    "wooden_fences": ["maple_fence"],
    "fence_gates": ["maple_fence_gate"],
    "wooden_doors": ["maple_door"],
    "wooden_trapdoors": ["maple_trapdoor"],
    "wooden_buttons": ["maple_button"],
    "wooden_pressure_plates": ["maple_pressure_plate"],
    "standing_signs": ["maple_sign"],
    "wall_signs": ["maple_wall_sign"],
    "ceiling_hanging_signs": ["maple_hanging_sign"],
    "wall_hanging_signs": ["maple_wall_hanging_sign"],
    "leaves": ["maple_leaves"],
    "saplings": ["maple_sapling"],
}

ITEM_TAGS = {
    "logs": LOG_BLOCKS,
    "logs_that_burn": LOG_BLOCKS,
    "planks": ["maple_planks"],
    "wooden_stairs": ["maple_stairs"],
    "wooden_slabs": ["maple_slab"],
    "wooden_fences": ["maple_fence"],
    "fence_gates": ["maple_fence_gate"],
    "wooden_doors": ["maple_door"],
    "wooden_trapdoors": ["maple_trapdoor"],
    "wooden_buttons": ["maple_button"],
    "wooden_pressure_plates": ["maple_pressure_plate"],
    "signs": ["maple_sign"],
    "hanging_signs": ["maple_hanging_sign"],
    "leaves": ["maple_leaves"],
    "saplings": ["maple_sapling"],
    "stairs": ["maple_stairs"],
    "slabs": ["maple_slab"],
    "doors": ["maple_door"],
    "trapdoors": ["maple_trapdoor"],
    "fences": ["maple_fence"],
}

MINEABLE_WITH_AXE = [b for b in BLOCKS if b not in ("maple_leaves", "maple_sapling")]


def write_tags() -> None:
    write(DATA / "tags/block/maple_logs.json",
          {"values": [ns(b) for b in LOG_BLOCKS]})
    write(DATA / "tags/item/maple_logs.json",
          {"values": [ns(b) for b in LOG_BLOCKS]})

    for tag, blocks in BLOCK_TAGS.items():
        write(RES / "data/minecraft/tags/block" / f"{tag}.json",
              {"replace": False, "values": [ns(b) for b in blocks]})
    for tag, items in ITEM_TAGS.items():
        write(RES / "data/minecraft/tags/item" / f"{tag}.json",
              {"replace": False, "values": [ns(i) for i in items]})

    write(RES / "data/minecraft/tags/block/mineable/axe.json",
          {"replace": False, "values": [ns(b) for b in MINEABLE_WITH_AXE]})

    # worldgen tags: let vanilla structure/feature placement treat the biome as a forest
    write(RES / "data/minecraft/tags/worldgen/biome/is_overworld.json",
          {"replace": False, "values": [ns("maple_forest")]})
    write(RES / "data/minecraft/tags/worldgen/biome/is_forest.json",
          {"replace": False, "values": [ns("maple_forest")]})
    # 山岳标签让原版地表规则在陡坡上露出石头，配合枫林形成山地层次。
    write(RES / "data/minecraft/tags/worldgen/biome/is_mountain.json",
          {"replace": False, "values": [ns("maple_forest")]})


# ---------------------------------------------------------------------------
# lang
# ---------------------------------------------------------------------------
ZH = {
    "block.verdant_harvest.maple_log": "枫木原木",
    "block.verdant_harvest.maple_wood": "枫木",
    "block.verdant_harvest.stripped_maple_log": "去皮枫木原木",
    "block.verdant_harvest.stripped_maple_wood": "去皮枫木",
    "block.verdant_harvest.maple_planks": "枫木木板",
    "block.verdant_harvest.maple_stairs": "枫木楼梯",
    "block.verdant_harvest.maple_slab": "枫木台阶",
    "block.verdant_harvest.maple_fence": "枫木栅栏",
    "block.verdant_harvest.maple_fence_gate": "枫木栅栏门",
    "block.verdant_harvest.maple_door": "枫木门",
    "block.verdant_harvest.maple_trapdoor": "枫木活板门",
    "block.verdant_harvest.maple_button": "枫木按钮",
    "block.verdant_harvest.maple_pressure_plate": "枫木压力板",
    "block.verdant_harvest.maple_sign": "枫木告示牌",
    "block.verdant_harvest.maple_hanging_sign": "枫木悬挂告示牌",
    "block.verdant_harvest.maple_leaves": "枫树叶",
    "block.verdant_harvest.maple_sapling": "枫树苗",
    "biome.verdant_harvest.maple_forest": "枫林",
}

EN = {
    "block.verdant_harvest.maple_log": "Maple Log",
    "block.verdant_harvest.maple_wood": "Maple Wood",
    "block.verdant_harvest.stripped_maple_log": "Stripped Maple Log",
    "block.verdant_harvest.stripped_maple_wood": "Stripped Maple Wood",
    "block.verdant_harvest.maple_planks": "Maple Planks",
    "block.verdant_harvest.maple_stairs": "Maple Stairs",
    "block.verdant_harvest.maple_slab": "Maple Slab",
    "block.verdant_harvest.maple_fence": "Maple Fence",
    "block.verdant_harvest.maple_fence_gate": "Maple Fence Gate",
    "block.verdant_harvest.maple_door": "Maple Door",
    "block.verdant_harvest.maple_trapdoor": "Maple Trapdoor",
    "block.verdant_harvest.maple_button": "Maple Button",
    "block.verdant_harvest.maple_pressure_plate": "Maple Pressure Plate",
    "block.verdant_harvest.maple_sign": "Maple Sign",
    "block.verdant_harvest.maple_hanging_sign": "Maple Hanging Sign",
    "block.verdant_harvest.maple_leaves": "Maple Leaves",
    "block.verdant_harvest.maple_sapling": "Maple Sapling",
    "biome.verdant_harvest.maple_forest": "Maple Forest",
}


def merge_lang(name: str, additions: dict[str, str]) -> None:
    path = ASSETS / "lang" / name
    existing = {}
    if path.exists():
        existing = json.loads(path.read_text(encoding="utf-8"))
    # the mod no longer registers its own creative tabs
    existing = {key: value for key, value in existing.items()
                if not key.startswith("itemGroup.verdant_harvest")}
    existing.update(additions)
    # keep the file sorted for easier diffs, like the existing file
    write(path, dict(sorted(existing.items())))


# ---------------------------------------------------------------------------
# worldgen
# ---------------------------------------------------------------------------
DIRT_BELOW_TRUNK = {
    "type": "minecraft:rule_based_state_provider",
    "rules": [
        {
            "if_true": {
                "type": "minecraft:not",
                "predicate": {
                    "type": "minecraft:matching_block_tag",
                    "tag": "minecraft:cannot_replace_below_tree_trunk",
                },
            },
            "then": {
                "type": "minecraft:simple_state_provider",
                "state": {"Name": "minecraft:dirt"},
            },
        }
    ],
}


def maple_leaves_state() -> dict:
    return {
        "type": "minecraft:simple_state_provider",
        "state": {
            "Name": ns("maple_leaves"),
            "Properties": {"distance": "7", "persistent": "false", "waterlogged": "false"},
        },
    }


def maple_log_state() -> dict:
    return {
        "type": "minecraft:simple_state_provider",
        "state": {
            "Name": ns("maple_log"),
            "Properties": {"axis": "y"},
        },
    }


def configured_tree(base_height: int, rand_a: int, foliage_height: int, foliage_radius: int, offset: int) -> dict:
    return {
        "type": "minecraft:tree",
        "config": {
            "below_trunk_provider": DIRT_BELOW_TRUNK,
            "decorators": [],
            "foliage_placer": {
                "type": "minecraft:blob_foliage_placer",
                "height": foliage_height,
                "offset": offset,
                "radius": foliage_radius,
            },
            "foliage_provider": maple_leaves_state(),
            "ignore_vines": True,
            "minimum_size": {"type": "minecraft:two_layers_feature_size"},
            "trunk_placer": {
                "type": "minecraft:straight_trunk_placer",
                "base_height": base_height,
                "height_rand_a": rand_a,
                "height_rand_b": 0,
            },
            "trunk_provider": maple_log_state(),
        },
    }


def placed_trees(feature: str, count: int) -> dict:
    return {
        "feature": ns(feature),
        "placement": [
            {"type": "minecraft:count", "count": count},
            {"type": "minecraft:in_square"},
            {"type": "minecraft:surface_water_depth_filter", "max_water_depth": 0},
            {"type": "minecraft:heightmap", "heightmap": "OCEAN_FLOOR"},
            {"type": "minecraft:biome"},
            {
                "type": "minecraft:block_predicate_filter",
                "predicate": {
                    "type": "minecraft:would_survive",
                    "state": {
                        "Name": ns("maple_sapling"),
                        "Properties": {"stage": "0"},
                    },
                },
            },
        ],
    }


def slope_trees(feature: str, count: int) -> dict:
    """山地版本：不要求地面能放树苗，让树也能长在陡坡的石头/砂砾上。"""
    placed = placed_trees(feature, count)
    placed["placement"] = [
        step for step in placed["placement"]
        if step["type"] != "minecraft:block_predicate_filter"
    ]
    return placed


def write_worldgen_262(forest: dict) -> None:
    root = WORLDGEN_262
    write(root / "configured_feature/maple_tree.json",
          configured_tree(base_height=5, rand_a=2, foliage_height=3, foliage_radius=3, offset=0))
    write(root / "configured_feature/maple_tree_tall.json",
          configured_tree(base_height=7, rand_a=3, foliage_height=4, foliage_radius=3, offset=0))
    write(root / "configured_feature/maple_tree_giant.json",
          configured_tree(base_height=9, rand_a=3, foliage_height=5, foliage_radius=4, offset=0))
    write(root / "configured_feature/maple_tree_small.json",
          configured_tree(base_height=3, rand_a=1, foliage_height=2, foliage_radius=2, offset=0))

    write(root / "placed_feature/trees_maple.json", placed_trees("maple_tree", 6))
    write(root / "placed_feature/trees_maple_tall.json", placed_trees("maple_tree_tall", 3))
    write(root / "placed_feature/trees_maple_giant.json", placed_trees("maple_tree_giant", 2))
    write(root / "placed_feature/trees_maple_small.json", placed_trees("maple_tree_small", 6))
    write(root / "placed_feature/trees_maple_slope.json", slope_trees("maple_tree_small", 8))
    write(root / "biome/maple_forest.json", forest)


def modern_state(block: str, properties: dict) -> dict:
    return {"id": ns(block), "properties": properties}


def modern_tree(base_height: int, rand_a: int, foliage_height: int, foliage_radius: int, offset: int) -> dict:
    # 26.3 flattened configured features into the `feature` registry: the `config`
    # wrapper is gone and block states are written as {"id": ..., "properties": ...}.
    return {
        "type": "minecraft:tree",
        "below_trunk_provider": "minecraft:soil_beneath_tree",
        "decorators": [],
        "foliage_placer": {
            "type": "minecraft:blob_foliage_placer",
            "height": foliage_height,
            "offset": offset,
            "radius": foliage_radius,
        },
        "foliage_provider": modern_state(
            "maple_leaves",
            {"distance": "7", "persistent": "false", "waterlogged": "false"},
        ),
        "ignore_vines": True,
        "minimum_size": {"type": "minecraft:two_layers_feature_size"},
        "trunk_placer": {
            "type": "minecraft:straight_trunk_placer",
            "base_height": base_height,
            "height_rand_a": rand_a,
            "height_rand_b": 0,
        },
        "trunk_provider": modern_state("maple_log", {"axis": "y"}),
    }


def modern_placed_trees(feature: str, count: int) -> dict:
    return {
        "feature": ns(feature),
        "placement": [
            {"type": "minecraft:count", "count": count},
            {"type": "minecraft:in_square"},
            {"type": "minecraft:surface_water_depth_filter", "max_water_depth": 0},
            {"type": "minecraft:heightmap", "heightmap": "OCEAN_FLOOR"},
            {"type": "minecraft:biome"},
            {
                "type": "minecraft:block_predicate_filter",
                "predicate": {
                    "type": "minecraft:would_survive",
                    "state": ns("maple_sapling"),
                },
            },
        ],
    }


def modern_slope_trees(feature: str, count: int) -> dict:
    placed = modern_placed_trees(feature, count)
    placed["placement"] = [
        step for step in placed["placement"]
        if step["type"] != "minecraft:block_predicate_filter"
    ]
    return placed


def convert_spawners(spawners: dict) -> dict:
    """26.2 spawners -> 26.3 `spawns_by_category` (min/maxCount -> count)."""
    converted = {}
    for category, entries in spawners.items():
        values = []
        for entry in entries:
            minimum, maximum = entry["minCount"], entry["maxCount"]
            count = minimum if minimum == maximum else {
                "type": "minecraft:uniform",
                "max_inclusive": maximum,
                "min_inclusive": minimum,
            }
            values.append({"type": entry["type"], "count": count, "weight": entry["weight"]})
        converted[category] = values
    return converted


def write_worldgen_263(forest: dict) -> None:
    root = WORLDGEN_263
    write(root / "feature/maple_tree.json",
          modern_tree(base_height=5, rand_a=2, foliage_height=3, foliage_radius=3, offset=0))
    write(root / "feature/maple_tree_tall.json",
          modern_tree(base_height=7, rand_a=3, foliage_height=4, foliage_radius=3, offset=0))
    write(root / "feature/maple_tree_giant.json",
          modern_tree(base_height=9, rand_a=3, foliage_height=5, foliage_radius=4, offset=0))
    write(root / "feature/maple_tree_small.json",
          modern_tree(base_height=3, rand_a=1, foliage_height=2, foliage_radius=2, offset=0))

    write(root / "placed_feature/trees_maple.json", modern_placed_trees("maple_tree", 6))
    write(root / "placed_feature/trees_maple_tall.json", modern_placed_trees("maple_tree_tall", 3))
    write(root / "placed_feature/trees_maple_giant.json", modern_placed_trees("maple_tree_giant", 2))
    write(root / "placed_feature/trees_maple_small.json", modern_placed_trees("maple_tree_small", 6))
    write(root / "placed_feature/trees_maple_slope.json", modern_slope_trees("maple_tree_small", 8))

    biome = json.loads(json.dumps(forest))
    biome["attributes"]["minecraft:gameplay/natural_mob_spawns"] = {
        "argument": {
            "spawn_costs": {},
            "spawns_by_category": convert_spawners(biome.pop("spawners")),
        },
        "modifier": "overlay",
    }
    biome.pop("spawn_costs", None)
    write(root / "biome/maple_forest.json", biome)


def write_worldgen() -> None:
    forest = json.loads((VANILLA / "data/minecraft/worldgen/biome/forest.json").read_text(encoding="utf-8"))
    forest["effects"] = {
        "water_color": "#2f6f7a",
        "grass_color": "#6f0000",
        "foliage_color": "#6f0000",
        "dry_foliage_color": "#560503",
    }
    forest["attributes"] = {
        "minecraft:audio/background_music": {
            "default": {
                "max_delay": 24000,
                "min_delay": 12000,
                "sound": "minecraft:music.overworld.forest",
            }
        },
        "minecraft:visual/sky_color": "#e8a38b",
        "minecraft:visual/fog_color": "#d98a70",
        "minecraft:visual/water_fog_color": "#3c6f78",
    }
    forest["temperature"] = 0.7
    forest["downfall"] = 0.8
    forest["has_precipitation"] = True
    forest["features"][9] = [
        "minecraft:glow_lichen",
        "minecraft:forest_flowers",
        ns("trees_maple"),
        ns("trees_maple_tall"),
        ns("trees_maple_giant"),
        ns("trees_maple_small"),
        ns("trees_maple_slope"),
        "minecraft:patch_bush",
        "minecraft:flower_default",
        "minecraft:patch_grass_forest",
        "minecraft:brown_mushroom_normal",
        "minecraft:red_mushroom_normal",
        "minecraft:patch_pumpkin",
        "minecraft:patch_sugar_cane",
        "minecraft:patch_firefly_bush_near_water",
    ]
    forest["spawners"]["creature"] = [
        {"type": "minecraft:sheep", "maxCount": 4, "minCount": 4, "weight": 10},
        {"type": "minecraft:pig", "maxCount": 4, "minCount": 4, "weight": 8},
        {"type": "minecraft:chicken", "maxCount": 4, "minCount": 4, "weight": 8},
        {"type": "minecraft:cow", "maxCount": 4, "minCount": 4, "weight": 6},
        {"type": "minecraft:rabbit", "maxCount": 3, "minCount": 1, "weight": 4},
        {"type": "minecraft:fox", "maxCount": 2, "minCount": 2, "weight": 4},
    ]

    write_worldgen_262(forest)
    write_worldgen_263(forest)



def write_misc() -> None:
    # leaf texture mipmapping, matching the vanilla leaf declaration
    write(ASSETS / "textures/block/maple_leaves.png.mcmeta",
          {"texture": {"mipmap_strategy": "dark_cutout"}})
    # custom falling-leaf particle sprites
    write(ASSETS / "particles/maple_leaf.json",
          {"textures": [ns(f"maple_leaf_{i}") for i in range(8)]})
    write_tags()
    merge_lang("zh_cn.json", ZH)
    merge_lang("en_us.json", EN)
    write_worldgen()


def main() -> None:
    if not VANILLA.exists():
        raise SystemExit(
            f"missing vanilla JSON reference directory: {VANILLA}\n"
            "extract the 26.2 assets/data (or set VANILLA_JSON)"
        )
    assets = clone_assets()
    data = clone_data()
    advancements_262 = clone_advancements(RES_262 / "data" / NS / "advancement/recipes", modern=False)
    advancements_263 = clone_advancements(RES_263 / "data" / NS / "advancement/recipes", modern=True)
    write_misc()
    # these now live in the per-version resource roots; remove stale copies
    import shutil

    for stale in (DATA / "worldgen", DATA / "advancement"):
        if stale.exists():
            shutil.rmtree(stale)
    print(f"cloned {assets} asset files and {data} data files; "
          f"wrote {advancements_262} / {advancements_263} per-version advancements; "
          "authored tags/lang/worldgen")


if __name__ == "__main__":
    main()
