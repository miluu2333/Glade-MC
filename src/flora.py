import random

from PIL import Image, ImageDraw

from icons import Sprite, seed


def extra(n):
    if n.startswith("waxed_"):
        return None
    o = Sprite()
    a = "leaf"
    k = seed(n)
    r = random.Random(k)
    if n.endswith("_sapling"):
        c = n[:-8]
        a = {
            "cherry": "pink",
            "spruce": "pine",
            "birch": "orange",
            "acacia": "limegreen",
            "jungle": "turtle",
        }.get(c, "leaf")
        o.rod("wood", 7, 14, 8, 7, w=2)
        o.L("wood:2", 8, 11, 12, 7)
        o.L("wood:1", 7, 10, 3, 7)
        for x, y in (
            [(7, 3), (5, 6), (10, 6), (3, 9), (11, 9)]
            if c == "spruce"
            else [(4, 6), (10, 6), (7, 3), (12, 9), (4, 10)]
        ):
            o.poly(a, x - 2, y, x - 2, y - 2, x, y - 2, x + 2, y, x + 1, y + 1, x - 1, y + 1)
            o.pts(a + ":4", x - 1, y - 1, x, y)
            o.dot(x, y + 1, a + ":2")
        if c == "birch":
            o.L("paper:3", 7, 14, 7, 11)
    elif n in ("brown_mushroom", "red_mushroom", "crimson_fungus", "warped_fungus"):
        a = {
            "red_mushroom": "red",
            "brown_mushroom": "hide",
            "warped_fungus": "warped",
            "crimson_fungus": "crimson",
        }[n]
        o.poly("bone" if n.endswith("mushroom") else "copper", 5, 13, 7, 7, 9, 7, 11, 13)
        o.poly(a, 1, 7, 4, 3, 7, 2, 11, 3, 14, 8, 10, 9, 6, 8, 3, 9)
        o.L(a + ":1", 2, 8, 6, 7, 12, 8)
        o.pts("paper:5" if n.endswith("mushroom") else "orange", 4, 5, 5, 5, 8, 3, 10, 6, 11, 6)
    elif n.endswith("glass_pane"):
        a = "glass" if n == "glass_pane" else n[:-19] if n.endswith("_stained_glass_pane") else "glass"
        o.box(a, 1, 2, 14, 13)
        o.hole(2, 3, 13, 12)
        o.L(a + ":4", 3, 7, 6, 4)
        o.L(a + ":4", 4, 8, 5, 7)
        o.L(a + ":3", 9, 11, 12, 8)
        o.pts(a + ":5", 2, 3, 7, 3, 13, 12)
        if n != "glass_pane":
            o.L(a + ":2", 2, 12, 2, 3, 13, 3)
            o.L(a + ":3", 3, 12, 13, 12, 13, 4)
        return o.im
    elif n in (
        "fern",
        "large_fern",
        "tall_grass",
        "short_grass",
        "dead_bush",
        "crimson_roots",
        "warped_roots",
        "hanging_roots",
        "twisting_vines",
        "weeping_vines",
        "vine",
        "glow_lichen",
        "sculk_vein",
    ):
        a = (
            "green"
            if "grass" in n
            else "leather"
            if n in ("dead_bush", "hanging_roots")
            else "pearl"
            if "sculk" in n
            else "mint"
            if n == "glow_lichen"
            else "crimson"
            if n in ("weeping_vines", "crimson_roots")
            else "warped"
            if n in ("warped_roots", "twisting_vines")
            else "pine"
        )
        if "fern" in n:
            for x, y in [(1, 7), (8, 1), (14, 6)]:
                o.L(a + ":2", 7, 14, x, y)
                for j in range(1, 5):
                    t = j / 5
                    u = round(x * t + 7 * (1 - t))
                    v = round(y * t + 14 * (1 - t))
                    o.L("leaf:3" if j % 2 else "green:3", u - 2, v - 1, u, v, u + 2, v - 1)
            o.pts("leaf:4", 6, 3, 9, 3, 12, 6, 2, 7)
        elif "grass" in n:
            for j in range(8):
                x = 2 + j * 2
                v = r.randrange(1 if n == "tall_grass" else 5, 10)
                o.L("leaf" if j % 2 else "green:3", 4 + j, 14, x, 9, x - 1, v)
                o.dot(x - 1, v, "limegreen:4")
        elif n == "dead_bush":
            o.rod("wood", 8, 14, 8, 5, w=2)
            o.L("wood:2", 8, 10, 3, 7, 3, 4)
            o.L("wood", 8, 8, 12, 6, 12, 2)
            o.L("sand", 8, 6, 6, 4, 6, 2)
        else:
            for x in (2, 6, 10, 13):
                off = r.choice([-1, 1])
                y = r.randint(1, 6)
                o.L(a + ":2", x, 14, x + off, 10, x - off, 6, x, y)
                for j in range(y, 14, 3):
                    o.L(a + ":4" if j % 2 else a + ":3", x, j, x + off * 2, j - 1)
            if n in ("weeping_vines", "vine", "glow_lichen", "hanging_roots"):
                o.im = o.im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                o.d = ImageDraw.Draw(o.im)
            if n in ("sculk_vein", "glow_lichen"):
                o.pts("soul:4", 3, 4, 5, 6, 12, 7, 12, 10, 7, 9)
        return o.im
    elif "coral" in n:
        k = n.removeprefix("dead_").split("_")[0]
        a = (
            "stone"
            if n.startswith("dead")
            else {"brain": "pink", "bubble": "purple", "fire": "red", "horn": "yellow", "tube": "blue"}[k]
        )
        for x in (2, 5, 8, 11, 14):
            y = r.randrange(3, 9)
            if n.endswith("fan"):
                o.L(a + ":2", 8, 14, x, 9, x, y)
                o.L(a + ":4", x - 1, y - 2, x, y, x + 1, y - 2)
            else:
                o.rod(a, 7, 13, x, 9, x, y, w=2)
                o.ball(a, x - 1, y - 1, x + 1, y + 1)
                if k == "tube":
                    o.dot(x, y, a + ":1")
        if n.endswith("fan"):
            o.L(a + ":2", 2, 7, 5, 9, 8, 6, 11, 9, 14, 7)
            return o.im
    elif n in ("amethyst_cluster", "large_amethyst_bud", "medium_amethyst_bud", "small_amethyst_bud"):
        a = "amethyst"
        h = {
            "amethyst_cluster": 12,
            "large_amethyst_bud": 10,
            "medium_amethyst_bud": 8,
            "small_amethyst_bud": 6,
        }[n]
        for x, y in [(3, 17 - h), (12, 19 - h), (8, 14 - h)]:
            o.poly(a, x - 2, y + 2, x, y, x + 2, y + 2, x + 1, 13, 6, 14)
            o.L(a + ":4", x, y + 1, x, 10)
            o.pts("pink:5", x - 1, y + 2, x, y + 1)
    elif n in ("rail", "powered_rail", "activator_rail", "detector_rail", "ladder", "iron_bars"):
        a = "wood" if n == "ladder" else "gold" if n == "powered_rail" else "iron"
        for y in (2, 6, 10, 13):
            o.box("wood" if n != "iron_bars" else "iron", 2, y, 13, y + 1)
        for x in [2, 7, 12] if n == "iron_bars" else [3, 11]:
            o.box(a, x, 1, x + 1, 14)
        if n in ("powered_rail", "activator_rail"):
            o.L("redstone:2", 6, 1, 6, 14)
            o.L("redstone:3", 9, 1, 9, 14)
        if n == "detector_rail":
            o.box("redstone", 5, 5, 10, 10)
            o.box("stone", 6, 6, 9, 9)
    elif n in ("torch", "soul_torch", "redstone_torch", "lever", "tripwire_hook"):
        a = "wood"
        o.rod("wood", 4, 13, 10, 4, w=3)
        o.L("wood:4", 4, 12, 9, 5)
        if "torch" in n:
            c = "soul" if "soul" in n else "redstone" if "redstone" in n else "lava"
            o.poly(c, 7, 5, 9, 1, 10, 3, 12, 1, 13, 6, 10, 8)
            o.cross(10, 5, c + ":4", c + ":5")
            o.L("bark:2", 6, 6, 9, 9)
        else:
            o.poly("stone" if n == "lever" else "wood", 2, 10, 6, 9, 10, 12, 6, 14, 1, 13)
            if n == "tripwire_hook":
                o.ball("iron", 8, 2, 14, 8)
                o.hole(10, 4, 12, 6)
    elif n == "cobweb":
        for x, y in [(1, 1), (7, 1), (14, 2), (14, 8), (13, 14), (8, 13), (2, 14), (2, 8)]:
            o.L("paper:3", 7, 7, x, y)
        for j in (2, 5):
            o.L(
                "paper:4",
                7 - j,
                7 - j,
                7,
                8 - j,
                7 + j,
                7 - j,
                6 + j,
                7,
                7 + j,
                7 + j,
                7,
                6 + j,
                7 - j,
                7 + j,
                8 - j,
                7,
                7 - j,
                7 - j,
            )
        return o.im
    elif n in ("frogspawn", "lily_pad"):
        a = "leaf"
        if n == "frogspawn":
            for _ in range(17):
                x = r.randint(2, 13)
                y = r.randint(3, 12)
                o.E("bark:4", x - 1, y - 1, x + 1, y + 1)
                o.dot(x, y, "coal:1")
            return o.im
        else:
            o.ball("pine", 1, 4, 14, 12)
            o.G((0, 0, 0, 0), 8, 8, 14, 6, 14, 10)
            o.L("leaf:3", 3, 7, 7, 6, 10, 7)
    else:
        d = {
            "allium": "purple",
            "azure_bluet": "bone",
            "blue_orchid": "sky",
            "cornflower": "blue",
            "dandelion": "yellow",
            "lilac": "amethyst",
            "lily_of_the_valley": "snow",
            "orange_tulip": "orange",
            "oxeye_daisy": "paper",
            "peony": "petal",
            "pink_tulip": "pink",
            "poppy": "redstone",
            "red_tulip": "red",
            "rose_bush": "ruby",
            "sunflower": "gold",
            "torchflower": "lava",
            "white_tulip": "milk",
            "wither_rose": "coal",
        }
        if n not in d:
            return None
        a = d[n]
        o.L("pine:2", 7, 14, 7, 10, 8, 6, 8, 4, w=2)
        o.L("leaf:4", 7, 13, 8, 8)
        o.poly("pine", 7, 13, 3, 11, 2, 8, 5, 9)
        o.poly("leaf", 8, 11, 11, 8, 13, 8, 11, 11)
        if n.endswith("tulip"):
            o.poly(a, 5, 2, 7, 4, 8, 2, 9, 4, 11, 2, 11, 5, 9, 7, 7, 7, 5, 5)
            o.L(a + ":4", 6, 3, 7, 6)
        elif n in ("lilac", "rose_bush", "peony", "lily_of_the_valley", "azure_bluet", "blue_orchid"):
            for x, y in [(8, 3), (5, 6), (11, 6), (9, 8)]:
                o.L("pine:2", 8, y + 1, x, y)
                o.cross(x, y, a + ":3", a + ":5")
                o.pts(a + ":4", x - 1, y - 1, x + 1, y + 1)
        else:
            x, y = 8, 5
            if n in ("allium", "dandelion", "poppy", "sunflower"):
                o.ball(a, 5, 2, 11, 8)
            for dx, dy in [(0, 3), (2, 2), (3, 0), (2, -2), (0, -3), (-2, -2), (-3, 0), (-2, 2)]:
                o.L(a + ":4" if dy < 0 else a + ":3", x, y, x + dx, y + dy, w=2)
            o.ball(
                "wood" if n in ("sunflower", "wither_rose") else "gold" if n != "poppy" else "slate",
                7,
                4,
                9,
                6,
            )
        return o.im
    return o.edge(a + ":0")
