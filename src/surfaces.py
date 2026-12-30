"""Grove surface response. The pattern describes a material, not a height map.

Smoothness is perceptual, F0 is linear or a LabPBR metal code. Channels are
per pixel. Clear glass, oxide, clay, metal and plant tissue never share a finish.
"""

import re

import numpy as np

from courses import PLANKS, seam_mask
from pbr import group

# Smoothness, F0 or conductor, porosity / subsurface scattering, relief gain, normal strength.
FINISH = {
    "boards": (72, 9, 14, 2.6, 0.28),
    "bark": (37, 9, 34, 14, 0.41),
    "cut wood": (65, 9, 18, 4.6, 0.29),
    "end grain": (54, 9, 24, 3.5, 0.24),
    "grass": (40, 8, 42, 6, 0.27),
    "earth": (29, 8, 55, 9, 0.34),
    "sand": (26, 9, 63, 5, 0.23),
    "moss": (29, 9, 88, 8, 0.26),
    "foliage": (55, 9, 113, 4, 0.22),
    "silk": (42, 9, 97, 2, 0.13),
    "straw": (39, 8, 30, 3, 0.18),
    "fabric": (31, 8, 40, 3, 0.16),
    "hide": (71, 10, 25, 4, 0.21),
    "stone": (49, 10, 32, 6, 0.31),
    "dressed stone": (68, 10, 28, 4, 0.27),
    "polished": (128, 11, 14, 2.5, 0.21),
    "chalk": (58, 10, 39, 3, 0.20),
    "mud brick": (33, 9, 48, 4, 0.22),
    "fired brick": (56, 10, 30, 3, 0.23),
    "concrete": (44, 10, 34, 2, 0.17),
    "biscuit": (64, 10, 36, 2.5, 0.20),
    "glaze": (187, 11, 1, 0.85, 0.12),
    "porcelain": (146, 11, 7, 1.5, 0.15),
    "glass": (235, 11, 0, 0.35, 0.07),
    "ice": (201, 6, 0, 2, 0.17),
    "gel": (139, 6, 78, 3, 0.20),
    "obsidian": (131, 13, 6, 9, 0.32),
    "coal": (55, 14, 31, 10, 0.31),
    "cobble": (54, 10, 28, 11, 0.36),
    "iron": (157, 230, 0, 2.3, 0.21),
    "steel": (173, 230, 0, 2.0, 0.20),
    "gold": (197, 231, 0, 1.7, 0.18),
    "brass": (157, 231, 0, 2, 0.19),
    "copper": (166, 234, 0, 2, 0.21),
    "bronze": (127, 234, 0, 3, 0.27),
    "patina": (56, 11, 25, 5, 0.22),
    "black metal": (136, 255, 0, 3, 0.22),
    "cast": (103, 230, 0, 5, 0.24),
    "diamond": (193, 44, 0, 2, 0.22),
    "emerald": (172, 22, 0, 3, 0.25),
    "gem": (148, 15, 4, 7, 0.28),
    "lapis": (111, 13, 7, 6, 0.25),
    "paper": (40, 9, 32, 1, 0.13),
    "skin": (55, 8, 81, 3, 0.16),
    "food": (51, 8, 25, 4, 0.19),
    "redstone": (105, 16, 10, 5, 0.27),
    "inlay": (103, 11, 11, 2, 0.19),
    "enamel": (116, 10, 9, 1.4, 0.16),
    "powder": (32, 9, 49, 5, 0.19),
    "resin": (132, 10, 0, 3, 0.18),
    "snow": (51, 6, 96, 4, 0.18),
    "sponge": (29, 9, 64, 12, 0.32),
    "woven": (41, 9, 35, 4, 0.19),
}
BASE = {
    "rock": "stone",
    "soil": "earth",
    "wood": "cut wood",
    "fabric": "fabric",
    "leaf": "foliage",
    "gem": "gem",
    "clay": "biscuit",
    "metal": "inlay",
    "soft": "skin",
    "item": "food",
    "oxidized": "patina",
    "iron": "iron",
    "gold": "gold",
    "copper": "copper",
    "obsidian": "obsidian",
    "glass": "glass",
    "redstone": "redstone",
    "coal": "coal",
    "polished": "polished",
    "paper": "paper",
    "sand": "sand",
    "hide": "hide",
    "light": "light",
    "ore": "ore",
    "water": "water",
}


def finish(key, category):
    if key in PLANKS or key == "bamboo_mosaic":
        return "boards"
    if key.endswith(("_log_top", "_stem_top", "bamboo_block_top")):
        return "end grain"
    if key.startswith("stripped_"):
        return "cut wood"
    if key.endswith(("_log", "_stem")) and "pumpkin" not in key and "melon" not in key:
        return "bark"
    if "glazed_terracotta" in key:
        return "glaze"
    if key.endswith("terracotta") or "decorated_pot" in key or "pottery_sherd" in key:
        return "biscuit"
    if key.endswith("concrete"):
        return "concrete"
    if key.endswith("concrete_powder"):
        return "powder"
    if key.startswith(
        (
            "quartz_block",
            "quartz_pillar",
            "smooth_quartz",
            "chiseled_quartz",
            "quartz_bricks",
        )
    ):
        return "porcelain"
    if key.startswith(
        (
            "pink_petals",
            "flowers_",
            "petal_",
            "bloom_",
            "pollen_",
            "daisy_",
            "blossom_",
            "tulip_",
            "poppy_",
        )
    ):
        return "silk"
    if "wheat" in key or "grain_" in key or key.startswith(("straw", "hay_block")):
        return "straw"
    if key.startswith(
        ("grass_block_top", "meadow_ground", "podzol_top", "mycelium_top")
    ):
        return "grass"
    if (
        key.startswith(
            (
                "grass_block_side_overlay",
                "herb_",
                "rush_",
                "grass_spray",
                "tall_grass",
                "short_grass",
                "leaf_",
                "spray_",
                "fern_",
                "blade_",
                "canopy_",
                "autumn_",
                "bush_",
            )
        )
        or "leaves" in key
    ):
        return "foliage"
    if "moss" in key and "mossy" not in key:
        return "moss"
    if key.startswith("snow") or "powder_snow" in key:
        return "snow"
    if "sponge" in key:
        return "sponge"
    if key in ("bricks", "nether_bricks", "cracked_nether_bricks", "red_nether_bricks"):
        return "fired brick"
    if key == "mud_bricks":
        return "mud brick"
    if "cobblestone" in key or key in (
        "blackstone",
        "basalt_side",
        "tuff",
        "gilded_blackstone",
        "gravel",
    ):
        return "cobble"
    if "bricks" in key or "tiles" in key or "chiseled" in key and "copper" not in key:
        return "dressed stone"
    if "sandstone" in key or key in ("calcite", "bone_block_side", "bone_block_top"):
        return "chalk"
    if "ice" in key and re.search(r"(^|_)ice($|_)", key):
        return "ice"
    if key.startswith(("slime", "honey_block")):
        return "gel"
    if "glass" in key and "spyglass" not in key:
        return "glass"
    if key in ("netherite_block", "netherite_ingot", "heavy_core") or key.startswith(
        "netherite_"
    ):
        return "black metal"
    if "diamond" in key and "ore" not in key:
        return "diamond"
    if "emerald" in key and "ore" not in key:
        return "emerald"
    if "lapis" in key and "ore" not in key:
        return "lapis"
    if key.startswith(("iron_golem", "chainmail_")) or key == "iron":
        return "iron"
    if (
        any(
            s in key
            for s in (
                "anvil",
                "cauldron",
                "hopper",
                "chain",
                "heavy_weighted",
                "iron_bars",
            )
        )
        and "command_block" not in key
    ):
        return "cast"
    if key.startswith(("bell", "brass", "golden_bell")):
        return "brass"
    if key in ("rag", "parchment", "chart", "quill", "vane", "ink", "tint"):
        return "paper"
    if key == "timber":
        return "cut wood"
    if key == "jade":
        return "enamel"
    if "copper" in key and category not in ("ore", "light"):
        return "copper"
    if key.startswith(
        (
            "piston",
            "loom",
            "smithing_table",
            "barrel",
            "beehive",
            "lectern",
            "bookshelf",
            "chiseled_bookshelf",
            "crafting_table",
            "cartography_table",
            "fletching",
            "trapped",
            "jukebox",
            "note_block",
            "bamboo_block",
            "chest",
        )
    ):
        return "cut wood"
    if key.startswith(
        (
            "stonecutter",
            "blast_furnace",
            "dispenser",
            "dropper",
            "furnace",
            "observer",
            "crafter",
            "command_block",
            "chain_command_block",
            "repeating_command_block",
        )
    ) and not key.endswith("_on"):
        return "dressed stone"
    if key.startswith(("wool", "cloth")) or "banner" in key:
        return "fabric"
    if "leather" in key:
        return "hide"
    if key.startswith(("tnt", "target")):
        return "woven"
    if (
        key.startswith(("suspicious_sand", "soul_sand", "red_sand"))
        and "stone" not in key
    ):
        return "sand"
    if key in ("raw_gold_block", "raw_iron_block", "raw_copper_block"):
        return "stone"
    return BASE[category]


def name_and_category(path):
    # Nested CTM sprites are numbered. Their directory encodes the deposited material.
    key = path.rsplit("/", 1)[-1][:-4]
    if "/ctm/" in path and (key.isdigit() or key.startswith("tile_")):
        key = path.split("/")[-2]
        path = "assets/minecraft/textures/block/" + key + ".png"
    return key, group(path)


def response(s, arr, mask, v, height, power, R, G, B, A):
    key, category = name_and_category(s)
    material = finish(key, category)
    r, g, b = (arr[..., i] for i in range(3))
    l = r * 0.29 + g * 0.58 + b * 0.13
    chroma = np.ptp(arr[..., :3], axis=-1)
    h, w = mask.shape[1:]
    y, x = np.indices((h, w))
    u, t = x * 16 // w, y * 16 // h
    pixel = np.clip(v, -1.3, 1.3)
    is_item = "/item/" in s or "/sprite/" in s
    is_block = "/block/" in s or "/ctm/" in s
    metal = G.copy()
    glow = A.copy()

    def paint(m, gloss, f0, porosity=0):
        m = mask & m
        for ch, value in ((R, gloss), (G, f0), (B, porosity)):
            ch[:] = np.where(m, value, ch)

    if material in FINISH:
        gloss, f0, porosity, gain, power = FINISH[material]
        paint(
            mask,
            gloss + pixel * (3 if material in {"glaze", "glass", "boards"} else 6),
            f0,
            porosity,
        )
        height = 248 + pixel * gain
        if material in {
            "stone",
            "earth",
            "cobble",
            "bark",
            "obsidian",
            "coal",
            "grass",
            "sand",
            "snow",
            "sponge",
            "moss",
        }:
            height = 237 + pixel * gain

    joints = seam_mask(key, u, t) if is_block else None
    if joints is not None:
        # A blond board never becomes recessed just because it has a dark knot.
        wood = key in PLANKS or "bamboo" in key
        coat = "copper" in key
        bed = 222 if wood else 224 if coat else 210
        height = np.where(joints, bed + pixel * 1.5, 249 + pixel * (2 if wood else 3))
        paint(joints, 40 if wood else 52 if coat else 33, 9, 24 if wood else 41)
        if "cracked" in key:
            height = np.where(~joints & (v < -1.35), 228, height)
        power = 0.41 if wood else 0.48
    elif material in {"glaze", "porcelain"}:
        # The colour motif sits under the glaze. It is neither relief nor a trench.
        inner = np.minimum.reduce([u, t, 15 - u, 15 - t])
        rim = inner == 0
        height = np.where(rim, 242, 253) + pixel * 0.55
        paint(rim, 137 if material == "glaze" else 103, 10, 5)
        power = 0.33
    elif material == "cobble":
        low = pixel < -0.8
        touching = sum(
            np.roll(low, i, k).astype("i2") for i in (-1, 1) for k in (-1, -2)
        )
        height = np.where(low & (touching >= 2), 209 + pixel * 3, 241 + pixel * 8)
    elif material in {
        "glass",
        "ice",
        "gel",
        "foliage",
        "straw",
        "silk",
        "paper",
        "fabric",
        "skin",
        "food",
        "hide",
    }:
        height = np.where(mask, height, 247)
    elif key.endswith("_block") and material in {
        "iron",
        "gold",
        "diamond",
        "emerald",
        "lapis",
        "black metal",
    }:
        edge = (u == 0) | (t == 0) | (u == 15) | (t == 15)
        height = np.where(edge, 239, 250) + pixel * 1.6
        paint(edge, R - 18, G, 0)
        power = 0.32

    if category == "ore":
        # Refine the mineral, leaving the host the same porous stone as its neighbours.
        ore = (R > 110) | (G >= 230)
        paint(~ore, 48 + pixel * 5, 10, 33)
        for which, smooth, fresnel in (
            ("iron", 149, 230),
            ("gold", 176, 231),
            ("copper", 154, 234),
            ("diamond", 182, 44),
            ("emerald", 158, 22),
            ("quartz", 121, 12),
            ("lapis", 99, 14),
            ("redstone", 116, 18),
        ):
            if which in key:
                paint(ore, smooth + pixel * 7, fresnel)
        if "copper" in key:
            paint((g > r * 1.04) & (chroma > 16), 61 + pixel * 4, 11, 21)
        height = np.where(ore, 246 + pixel * 4, 231 + pixel * 7)
        power = 0.48
        A.fill(255)

    if "copper" in key and category != "ore" and not key.startswith("raw_"):
        oxide = (g > r * 1.04) | (b > r + 6)
        if key.startswith("oxidized_"):
            oxide = mask
        glaze = 13 if "exposed" in key else 25 if "weathered" in key else 0
        paint(~oxide, 166 - glaze + pixel * 7, 234)
        paint(oxide, 51 + pixel * 5, 11, 24)
        if "bulb" in key:
            paint((glow < 255) & (glow > 0), 148, 11, 1)
            paint((r > g * 1.8) & (b < 66), 91, 14, 5)
        if joints is not None:
            paint(joints & ~oxide, 95, 234)
            paint(joints & oxide, 38, 10, 28)
    if key.startswith("raw_") and ("iron" in key or "gold" in key or "copper" in key):
        if "iron" in key:
            paint(mask, 112 + pixel * 8, 28, 9)
        if "gold" in key:
            paint(mask, 158 + pixel * 10, 231)
        if "copper" in key:
            paint(mask, 134 + pixel * 8, 234)
            paint(g > r, 61, 11, 21)
        height = 235 + pixel * 13
        power = 0.35
    if "iron_golem" in s and "/entity/" in s:
        body = metal == 230
        paint(body, 155 + pixel * 7, 230)
        paint(~body, 44, 9, 91)
        if "crack" in key:
            paint(mask, 35, 9, 39)
        height = np.where(mask, 241 + pixel * 5, 241)
        power = 0.2
    if (
        "/models/armor/" in s
        or is_item
        and re.search(r"_(helmet|boots|leggings|chestplate)$", key)
    ):
        for prefix, gloss, f0 in (
            ("gold", 190, 231),
            ("iron", 166, 230),
            ("chainmail", 127, 230),
            ("diamond", 177, 44),
            ("netherite", 139, 255),
        ):
            if key.startswith(prefix):
                paint(mask, gloss + pixel * 9, f0)
                height = np.where(mask, 245 + pixel * 4, 245)
                power = 0.22
                break
    if "/entity/" in s and ("/chest/" in s or "/shield_base" in s):
        paint(mask, 67 + pixel * 5, 9, 17)
        paint((chroma < 20) & (l > 68), 142 + pixel * 9, 230)
    if (is_item or "/entity/" in s) and re.search(
        r"(_sword|_pickaxe|_axe|_hoe|_shovel|^mace$|^trident$|^crossbow|^bow)", key
    ):
        blade = ~((r > g + 6) & (g > b + 4))
        if key.startswith(("golden", "gold_")):
            blade = (r > 140) & (g > 88) & (b < g * 0.83)
        if key.startswith("diamond_"):
            blade = (b > r + 7) | (g > r + 7)
        if key.startswith("netherite_"):
            blade = (b >= g - 3) & (r - g < 35)
        if key.startswith("wooden"):
            blade = np.zeros_like(mask)
        if key.startswith("bow"):
            blade = np.zeros_like(mask)
        paint(mask, 62 + pixel * 5, 9, 19)
        gloss, f0 = (154, 230)
        if key.startswith("gold"):
            gloss, f0 = 186, 231
        if key.startswith("stone"):
            gloss, f0 = 64, 11
        if key.startswith("diamond"):
            gloss, f0 = 183, 44
        if key.startswith("netherite"):
            gloss, f0 = 144, 255
        if key.startswith("trident"):
            gloss, f0 = 136, 20
        if key.startswith("crossbow"):
            blade = (chroma < 25) & (l > 75) & (l < 212)
        paint(blade, gloss + pixel * 7, f0, 27 if f0 == 11 else 0)
        if (
            key.endswith("_sword")
            and (h, w) == (16, 16)
            and "/mb3d/" not in s
            and f0 > 20
        ):
            paint(
                blade & (u >= t) & (np.abs(u + t - 15) >= 1), gloss + 17 + pixel * 4, f0
            )
        height = np.where(mask, 246 + pixel * 4, 246)
        power = 0.26
    if is_item and key.startswith(("compass", "recovery_compass", "clock")):
        paint(mask, 122, 13, 3)
        paint((chroma < 23) & (l < 167), 147 + pixel * 5, 230)
        if "clock" in key:
            paint((r > g + 7) & (g > b + 16), 167, 231)
    if is_item and ("potion" in key or "bottle" in key):
        paint(mask, 207, 11)
        paint((r > g + 12) & (g > b + 5) & (t <= 4), 66, 9, 29)
    if is_block:
        if "rail" in key:
            paint(mask, 164 + pixel * 5, 230)
            paint((r > g + 8) & (g > b + 6), 66, 9, 18)
            if "powered" in key:
                paint((r > 148) & (g > 101) & (g > b + 27), 168, 231)
            paint((r > g * 1.65) & (r > b * 1.6), 102, 17, 8)
        elif key.startswith(
            (
                "barrel_side",
                "barrel_top",
                "crafting_table_",
                "smithing_table_",
                "piston_",
                "loom_",
                "cartography_table_",
                "lectern_",
            )
        ):
            paint(mask, 69 + pixel * 4, 9, 16)
            if key.startswith(("crafting_table", "smithing_table", "barrel", "piston")):
                paint((chroma < 26) & (l > 54), 145 + pixel * 6, 230)
            if key == "piston_top_sticky":
                paint((g > r + 5) & (g > b + 10), 105, 8, 73)
            if key == "cartography_table_top":
                paint((u >= 2) & (u < 6) & (t >= 2) & (t < 6) & (chroma < 30), 150, 230)
                paint((u >= 8) & (t <= 8), 45, 9, 24)
            if key == "loom_front":
                paint((t < 8) & (u > 0) & (u < 15), 43, 9, 33)
            height = 245 + pixel * 4
        elif "furnace" in key or "smoker" in key or "stonecutter" in key:
            paint(mask, 58 + pixel * 5, 10, 32)
            if "blast" in key or "stonecutter_saw" in key:
                paint((chroma < 36) & (l > 55), 123 + pixel * 7, 230)
            if "smoker" in key:
                paint((r > g + 4) & (g > b + 3), 65, 9, 18)
            paint((glow < 255) & (glow > 0), 95, 11, 10)
            height = 242 + pixel * 4
        elif "sweet_berry" in key:
            paint(mask, 53, 9, 101)
            paint((r > g * 1.7) & (r > b * 1.5), 127 + pixel * 6, 11, 74)
        elif key.startswith(("lantern", "soul_lantern")):
            paint(mask, 122 + pixel * 7, 230)
            paint(glow < 255, 182, 11, 0)
        elif key.startswith(("grass_block_side", "dirt_path")):
            grass = (g > r) | (t < 3)
            paint(mask, 36, 9, 49)
            paint(grass, 47, 8, 84)
        elif key.startswith(("bookshelf", "chiseled_bookshelf")):
            paint(mask, 66, 9, 16)
            paint((chroma > 47) & ~np.isin(t, (0, 7, 8, 15)), 61 + pixel * 5, 9, 22)
            height = 246 + pixel * 2
        elif key.startswith("cave_vines"):
            berry = (r > g + 6) & (r > b + 26)
            paint(mask, 43, 9, 112)
            paint(berry, 118, 11, 72)
            A[:] = np.where(berry & ("lit" in key), 134, 255)
        elif "wool" in key or key == "hay_block_side":
            paint(mask, 36, 9, 36)
        if "mossy_" in key or "moss_block" in key:
            paint((g > r + 2) & (g > b + 6), 30, 9, 97)
    return height, power
