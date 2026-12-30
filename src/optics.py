"""Material segmentation for the original-colour profile. No albedo is exported."""

import re
import numpy as np


def roll_iron(normals, specular):
    """Round the cast surfaces of the golem, without tinting or bending its vines."""
    if normals.shape[1:3] != (128, 128):
        return

    def face(x, y, w, h, su, sv):
        rect = np.s_[:, y : y + h, x : x + w]
        metal = specular[rect] == 230
        u = np.linspace(-1, 1, w, dtype="f4")[None, :]
        v = np.linspace(1, -1, h, dtype="f4")[:, None]
        # Keep a relatively flat centre. The rolled lower lip catches colour from the ground.
        for c, t, strength in ((0, u, su), (1, v, sv)):
            values = normals[rect][..., c]
            bend = strength * t * (0.52 + 0.48 * t**2)
            values[:] = np.where(metal, 128 + 0.45 * (values - 128) + bend, values)

    # The UV origin of each cube lies above its first side, inset by the depth for the top.
    for x, y, w, h, d, su, sv in (
        (0, 0, 8, 10, 8, 23, 23),
        (24, 0, 2, 4, 2, 10, 13),
        (0, 40, 18, 12, 11, 25, 32),
        (0, 70, 9, 5, 6, 20, 25),
        (37, 0, 6, 16, 5, 28, 30),
        (60, 0, 6, 16, 5, 28, 30),
        (60, 21, 4, 30, 6, 23, 31),
        (60, 58, 4, 30, 6, 23, 31),
    ):
        for offset in (d, d + w):
            face(x + offset, y, w, d, 13, 15)
        for size in (d, w, d, w):
            face(x, y + d, size, h, su, sv)
            x += size


def refine_surface(s, c, arr, m, v, height, power, R, G, B, A):
    red, green, blue = (arr[..., i] for i in range(3))
    luma = 0.29 * red + 0.58 * green + 0.13 * blue
    sat = np.maximum.reduce((red, green, blue)) - np.minimum.reduce((red, green, blue))
    key = s.rsplit("/", 1)[-1][:-4]
    y, x = np.indices(m.shape[-2:])

    def paint(where, smooth, fresnel, porosity=0):
        for target, value in ((R, smooth), (G, fresnel), (B, porosity)):
            target[:] = np.where(m & where, value, target)

    if c == "ore":
        # A hard highlight tracks the mineral. Rock stays porous even at grazing angles.
        ore = (R > 118) & m
        if "coal_ore" in key:
            ore = (luma < np.mean(luma, axis=(-2, -1), keepdims=True) - 13) & m
        if "copper_ore" in key:
            ore = (sat > 22) & m
            patina = (green > red * 1.05) & ore
            paint(ore & ~patina, 227 + v * 7, 234)
            paint(patina, 121 + v * 8, 17, 10)
        elif "gold_ore" in key:
            paint(ore, 237 + v * 6, 231)
        elif "iron_ore" in key:
            paint(ore, 216 + v * 7, 230)
        elif "coal_ore" in key:
            paint(ore, 86, 13, 21)
        paint(~ore, 52 + v * 5, 10, 32)
        # Avoid a double black border or a raised grid on otherwise plain stone.
        height = np.where(ore, 247 + v * 4, 207 + np.clip(v, -1.1, 0.65) * 12)
        power = 0.72
        A.fill(255)
    elif "/entity/iron_golem/" in s:
        vine = (green > red + 2) & (green > blue + 10)
        flower = ((red > green + 33) & (red > blue + 40)) | ((red > 145) & (green > 116) & (blue < 75))
        paint(m, 231 + v * 7, 230)
        paint(vine | flower | (luma < 32), 51, 10, 75)
        if "crack" in key:
            paint(m, 48, 11, 40)
        height = np.where(m, 232 + np.clip(v, -1, 1) * 10, 231)
        power = 0.32
    elif "/models/armor/" in s:
        for family, gloss, metal in (
            ("iron", 224, 230),
            ("chainmail", 190, 230),
            ("gold", 237, 231),
            ("netherite", 202, 233),
            ("diamond", 227, 45),
        ):
            if key.startswith(family + "_"):
                paint(m, gloss + v * 8, metal)
                height = np.where(m, 231 + v * 8, 231)
                power = 0.28
                A.fill(255)
                break
    elif ("/item/" in s or "/entity/" in s) and re.search(
        r"(?:_sword|_axe|_shovel|_hoe|_pickaxe|^mace$|^trident$|^shield_base|crossbow|^bow)", key
    ):
        if key.startswith(("wooden_", "stone_")):
            paint(m, 60 + v * 6, 10, 27)
        elif key.startswith("bow"):
            paint(m, 71 + v * 8, 10, 25)
        elif key.startswith(("crossbow", "shield_base")):
            paint(m, 76 + v * 6, 10, 27)
            paint((sat < 24) & (luma > 78) & (luma < 208), 180 + v * 10, 230)
        else:
            gloss, metal = next(
                (
                    (a, b)
                    for p, a, b in (
                        ("iron_", 225, 230),
                        ("golden_", 236, 231),
                        ("diamond_", 228, 48),
                        ("netherite_", 204, 233),
                        ("trident", 194, 40),
                    )
                    if key.startswith(p)
                ),
                (187, 230),
            )
            paint(m, gloss + v * 8, metal)
            if "/item/" in s:
                grip = ((x - y) < -5) & (x + y > 10) & (x + y < 20)
                if key == "mace":
                    grip = (x - y) < -1
                if key == "trident":
                    grip = ~m
                paint(grip, 62 + v * 5, 10, 25)
            A.fill(255)
    elif "/block/" in s:
        if "rail" in key:
            wooden = (red > green + 7) & (green > blue + 4)
            paint(m, 201 + v * 9, 230)
            paint(wooden, 66, 10, 27)
            if key.startswith("powered_rail"):
                paint((red > 150) & (green > 112) & (red > blue + 60), 209, 231)
            paint((red > green * 1.8) & (red > blue * 1.75), 142, 20)
            height = np.where(m, 224 + v * 8, 224)
        elif key.startswith("sweet_berry_bush"):
            fruit = (red > green * 1.8) & (red > blue * 1.6)
            paint(~fruit, 60, 10, 90)
            paint(fruit, 151 + v * 9, 12, 73)
        elif key in ("iron_bars", "chain", "cauldron_side", "stonecutter_saw", "lantern", "soul_lantern"):
            paint((sat < 49) & (luma < 215), 182 + v * 10, 230)
        elif "copper" in key and "raw" not in key:
            # Patina is diffuse. Oxidised blue-green spots should not reflect as polished copper.
            patina = (green > red * 1.04) | (blue > red)
            paint(~patina, 217 + v * 8, 234)
            paint(patina, 103 + v * 8, 13, 19)
            height = 235 + v * 9
            if "grate" in key:
                height = np.where(m, 233 + v * 7, 197)
        elif key in ("gold_block", "iron_block", "diamond_block", "netherite_block", "emerald_block"):
            gloss, metal = {
                "gold_block": (237, 231),
                "iron_block": (224, 230),
                "netherite_block": (198, 233),
                "diamond_block": (221, 48),
                "emerald_block": (204, 36),
            }[key]
            edge = (x == 0) | (x == 15) | (y == 0) | (y == 15)
            height = np.where(edge, 212, 247) + v * 4
            paint(m, gloss + v * 5, metal)
            power = 0.61
        elif key.endswith("_planks") and m.shape[-2:] == (16, 16):
            seam = (y % 4 == 3) | ((v < -0.88) & ((x + 1) % 4 == 0))
            height = np.where(seam, 189 + v * 4, 243 + v * 5)
            power = 0.55
        elif key in (
            "bookshelf",
            "loom_front",
            "loom_top",
            "loom_side",
            "crafting_table_top",
            "cartography_table_top",
        ):
            # Geometry carries most depth on these, so texture parallax should stay shallow.
            height = 241 + v * 7
            power = 0.32
            paint(m, 64 + v * 7, 10, 23)
            if key == "cartography_table_top":
                paint((x >= 2) & (x < 6) & (y >= 2) & (y < 6) & (sat < 30), 197, 230)
        elif key.startswith("crafting_table_"):
            paint((sat < 29) & (luma > 48), 207 + v * 8, 230)
            height = 237 + v * 8
        elif key.startswith("enchanting_table"):
            paint((green > 124) & (blue > 149), 207, 46)
            paint((red > green * 1.6) & (red > 108), 58, 10, 24)
        elif key in (
            "stone",
            "andesite",
            "diorite",
            "granite",
            "smooth_stone",
            "calcite",
            "tuff",
            "deepslate",
        ):
            height = 231 + v * 13
            power = 0.41
        elif key.endswith(("bricks", "tiles", "cobblestone", "brick_wall")):
            deep = v < -0.83
            height = np.where(deep, 173 + v * 6, 240 + v * 9)
            power = 0.62
        elif c in ("soil", "sand") or key == "gravel":
            height = np.where(v < -1, 197, 232 + v * 13)
            power = 0.43
    return height, power
