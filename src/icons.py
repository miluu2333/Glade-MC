"""Glade · 16 px original sprite workshop. No game image is read by this module."""

import hashlib
import itertools
import math
import re

from PIL import Image, ImageColor, ImageDraw


def rgb(c):
    if type(c) is str:
        return ImageColor.getrgb("#" + c.strip("#"))
    return c


def mix(a, b, f):
    return tuple(round(u * (1 - f) + v * f) for u, v in zip(rgb(a), rgb(b)))


def ramp(c):
    return tuple(
        mix(c, b, k)
        for b, k in [
            ("141420", 0.74),
            ("291e2d", 0.48),
            ("301f2d", 0.22),
            ("ffffff", 0),
            ("fff8ce", 0.34),
            ("fffbef", 0.75),
        ]
    )


def pal(s):
    return tuple(rgb(c) for c in s.split()) if " " in s else ramp(s)


P = {
    k: pal(v)
    for k, v in {
        "wood": "402631 694033 985d39 c98d50 ecb86e f8df9a",
        "oak": "b88651",
        "birch": "e7cc8c",
        "crimson": "9c4059",
        "warped": "279189",
        "dark_oak": "74462b",
        "cherry": "f4afb0",
        "birchlog": "ece3c8",
        "spruce": "8f603c",
        "acacia": "d4673d",
        "mangrove": "b44e43",
        "jungle": "be815b",
        "bamboo": "d8c155",
        "bark": "78463c",
        "stone": "282537 464152 645e6b 918a8b bcb9b0 e9e3c9",
        "slate": "161726 282937 393c51 54596b 838999 b8c8cb",
        "ash": "8d8c8b",
        "coal": "171522 24212f 393442 504657 7b6872 9e9297",
        "iron": "272837 465065 697f95 a1b8c4 d6e6e1 fffdee",
        "silver": "27243a 525571 80899e bac8d4 e6ede9 fffff2",
        "gold": "5d3021 9c4e24 d97a24 fabc36 ffe567 fff8c4",
        "brass": "cf8544",
        "bronze": "b5623d",
        "copper": "60303b 94433b c56243 f38e54 ffc487 fff2bf",
        "exposed_copper": "bf8661",
        "weathered_copper": "62a482",
        "oxidized_copper": "36b6a4",
        "diamond": "123548 115460 088886 23cec2 87f6dd eaffef",
        "emerald": "123732 126344 129757 25d877 91fb9a eaffcd",
        "netherite": "1b1829 302438 4d3c53 715970 9a8091 cbb0b4",
        "obsidian": "201a31 302243 493369 684685 9a76be d0b1ed",
        "purple": "a575e6",
        "amethyst": "34264c 513779 8454b6 b787eb e9bdff ffe3fc",
        "lapis": "285aca",
        "prismarine": "52c7b2",
        "crystal": "99e1ea",
        "quartz": "ede4d7",
        "pearl": "11263b 154050 11616b 218a8e 55d1bc c4fff0",
        "redstone": "470f22 831022 ad1727 eb2631 ff6455 ffc694",
        "ruby": "cc2747",
        "rose": "e4506d",
        "leather": "9a5032",
        "hide": "c78253",
        "cloth": "cdb895",
        "parchment": "d8ba82",
        "leaf": "69aa3e",
        "pine": "367a43",
        "mint": "63ecae",
        "berry": "ca3854",
        "sky": "5dafef",
        "peach": "eb8c61",
        "bread": "dc9140",
        "sand": "ebbf78",
        "water": "357fe8",
        "lava": "490e1a 932025 cf3819 ff7314 ffc92b fff4b1",
        "honey": "f09d26",
        "soul": "1d3553 1f6982 149fa7 35f3df afffeb ffffff",
        "turtle": "379f73",
        "paper": "e7dbbf",
        "glass": "293a4c 486379 6889a0 9bc3d5 c7e6ec f3fffe",
        "clay": "b35b45",
        "dusk": "493662",
        "navy": "374776",
        "snow": "d4edff",
        "flint": "474353",
        "chainmail": "899ba5",
        "chain": "728298",
        "fat": "ffd4ab",
        "pork": "e77672",
        "meat": "ba3d45",
        "skin": "e49d6e",
        "bone": "ebe0be",
        "slime": "8fe550",
        "milk": "fff7de",
        "smoke": "615461",
        "star": "fff0a2",
        "blackstone": "453a4b",
        "sea": "1da6a6",
        "twig": "826348",
        "limegreen": "99ce4e",
        "graymap": "c1c1c1",
        "egg": "efe3c8",
        "fur": "a97246",
        "coalred": "7f323f",
        "dark": "343447",
        "rich": "f1cd86",
        "potion": "a244cb",
        "petal": "ed9db4",
        "fire": "ed7f33",
        "shadow": "3a2931",
    }.items()
}
dyes = {
    "white": "eeeede",
    "light_gray": "a8a4a4",
    "gray": "565963",
    "black": "31303b",
    "brown": "935635",
    "red": "ca333a",
    "orange": "fc812e",
    "yellow": "ffd239",
    "lime": "8bcc28",
    "green": "55762c",
    "cyan": "208e9b",
    "light_blue": "42bdec",
    "blue": "4655c1",
    "purple": "923eb2",
    "magenta": "dc55ce",
    "pink": "fa91b1",
}
P.update({k: ramp(v) for k, v in dyes.items()})
P["golden"] = P["gold"]
P["wooden"] = P["wood"]


def col(name, i=3):
    if type(name) != str:
        return name
    if name.startswith("#"):
        return rgb(name)
    if ":" in name:
        name, j = name.split(":")
        i = int(j)
    return P[name][i]


def seed(name):
    return int(hashlib.sha1(name.encode()).hexdigest()[:8], 16)


digits = [
    "111101101101111",
    "010110010010111",
    "111001111100111",
    "111001111001111",
    "101101111001001",
    "111100111001111",
    "111100111101111",
    "111001001001001",
    "111101111101111",
    "111101111001111",
]


def drawnum(o, num, y=6, c="paper:5"):
    s = str(num)
    x = 6 if len(s) == 1 else 4
    for i, ch in enumerate(s):
        for j, k in enumerate(digits[int(ch)]):
            if k == "1":
                o.dot(x + 4 * i + j % 3, y + j // 3, c)


class Sprite:
    def __init__(self, n=16):
        self.im = Image.new("RGBA", (n, n))
        self.d = ImageDraw.Draw(self.im)
        self.n = n

    def dot(self, x, y, c):
        self.d.point((x, y), col(c))

    def pts(self, c, *xy):
        self.d.point(xy, col(c))

    def L(self, c, *xy, w=1):
        self.d.line(xy, fill=col(c), width=w)

    def R(self, c, x, y, x2, y2):
        self.d.rectangle((x, y, x2, y2), fill=col(c))

    def E(self, c, x, y, x2, y2):
        self.d.ellipse((x, y, x2, y2), fill=col(c))

    def G(self, c, *xy):
        self.d.polygon(xy, fill=col(c))

    def hole(self, x, y, x2, y2):
        self.R((0, 0, 0, 0), x, y, x2, y2)

    def cross(self, x, y, c="paper:5", c2=None):
        self.L(c, x - 1, y, x + 1, y)
        self.L(c, x, y - 1, x, y + 1)
        if c2:
            self.dot(x, y, c2)

    def shape(self, c, kind, coords, w=1, shine=1, shinefrom="nw"):
        n = self.n
        mask = Image.new("L", (n, n))
        m = ImageDraw.Draw(mask)
        if kind == "p":
            m.polygon(coords, fill=255)
        elif kind == "r":
            m.rectangle(coords, fill=255)
        elif kind == "e":
            m.ellipse(coords, fill=255)
        else:
            m.line(coords, fill=255, width=w)
        s = mask.load()
        px = self.im.load()
        cols = P[c]
        x0, y0, xe, ye = mask.getbbox()

        def inside(i, j):
            return 0 <= i < n and 0 <= j < n and s[i, j]

        for y in range(y0, ye):
            for x in range(x0, xe):
                if not s[x, y]:
                    continue
                l, t, r, b = tuple(
                    not inside(x + u, y + v) for u, v in [(-1, 0), (0, -1), (1, 0), (0, 1)]
                )
                if shinefrom == "ne":
                    l, r = r, l
                pos = (x - x0) / max(1, xe - 1 - x0) + (y - y0) / max(1, ye - 1 - y0)
                level = 3 if pos <= 1.22 else 2
                if pos < 0.52:
                    level = 4
                if r or b:
                    level = 1 if b and r or pos > 1.45 else 2
                if l or t:
                    level = 4 if not (r or b) else 3
                if (l and t or (t and pos <= 0.38)) and shine:
                    level = 5
                if b and pos > 1.70:
                    level = 1
                px[x, y] = (*cols[level], 255)

    def box(self, c, x, y, x2, y2):
        self.shape(c, "r", (x, y, x2, y2))

    def ball(self, c, x, y, x2, y2):
        self.shape(c, "e", (x, y, x2, y2))

    def poly(self, c, *xy):
        self.shape(c, "p", xy)

    def rod(self, c, *xy, w=2):
        self.shape(c, "l", xy, w=w)

    def edge(self, c="slate:0", dark=False):
        q = self.im.load()
        n = self.n
        xy = {(x, y): q[x, y] for x in range(n) for y in range(n) if q[x, y][3] > 0}
        for (x, y), color in xy.items():
            for i, j in [(x - 1, y), (x, y - 1), (x + 1, y), (x, y + 1)]:
                if (i, j) not in xy and 0 <= i < n and 0 <= j < n:
                    q[i, j] = (*mix(color[:3], col(c), 0.78 if dark else 0.70), 255)
        return self.im

    def paste(self, other, x=0, y=0):
        self.im.alpha_composite(other.im if isinstance(other, Sprite) else other, (x, y))


def sword(tier):
    """A single ridge, polished bevels and different guards for each material."""
    o = Sprite()
    grip = "slate" if tier == "netherite" else "bark"
    if tier == "wooden":
        grip = "leather"
    pin = {"diamond": "crystal", "netherite": "amethyst", "golden": "redstone"}.get(tier, "brass")
    for x in range(1, 6):
        y = 15 - x
        o.pts(grip + ":0", x - 1, y, x, y + 1)
        o.pts(grip + ":2", x + 1, y, x, y - 1)
        o.dot(x, y, grip + ":4" if x % 2 else grip + ":3")
    o.pts(tier + ":1", 0, 14, 1, 15, 2, 14, 1, 13)
    o.pts(tier + ":4", 0, 13, 1, 14)
    for x in range(6, 15):
        y = 15 - x
        o.pts(tier + ":1", x, y + 1, x + 1, y)
        o.pts(tier + ":2", x - 1, y, x, y - 1)
        o.dot(x, y, tier + ":3")
        if 6 < x < 14:
            o.dot(x - 1, y - 1, tier + ":4")
            o.dot(x + 1, y + 1, tier + ":2")
        if x in (8, 12, 13):
            o.dot(x, y, tier + ":4")
    o.pts(tier + ":4", 13, 1, 14, 1, 14, 0)
    o.pts(tier + ":5", 10, 4, 12, 2, 13, 1)
    o.dot(15, 0, tier + ":2")
    if tier == "netherite":
        o.L(tier + ":1", 7, 7, 12, 2)
        o.pts(tier + ":5", 7, 6, 11, 2, 14, 0)
    # A long swept guard on gem blades, a chisel end on stone and a straight cross on iron.
    o.L(tier + ":0", 2, 7, 8, 13)
    o.L(tier + ":2", 3, 7, 8, 12)
    o.L(tier + ":4", 3, 6, 9, 12)
    if tier in ("diamond", "netherite", "golden"):
        o.pts(tier + ":2", 2, 6, 3, 5, 9, 13, 10, 12)
        o.pts(tier + ":5", 3, 6, 4, 7, 8, 11, 9, 12)
    if tier == "netherite":
        o.pts(tier + ":1", 3, 4, 4, 5, 10, 11, 11, 12)
    if tier in ("wooden", "stone"):
        o.pts(grip + ":3", 3, 7, 7, 11, 4, 8)
    o.pts(tier + ":1", 4, 9, 5, 10, 6, 9)
    o.dot(5, 9, pin + ":4")
    o.dot(5, 8, pin + ":5")
    return o.im


def tool(n):
    a, b = n.split("_")
    o = Sprite()
    h = "bark" if a != "netherite" else "slate"
    trim = "brass" if a in ("wooden", "stone") else "gold" if a != "golden" else "copper"
    if b == "sword":
        return sword(a)
    else:
        o.rod(h, 2, 13, 12, 3, w=2)
        o.L(h + ":2", 2, 14, 12, 4)
        o.L(h + ":4", 2, 13, 11, 4)
        o.pts(h + ":1", 4, 11, 5, 11, 6, 9, 7, 9)
        o.pts(trim + ":4", 7, 8, 8, 8, 1, 14)
        if b == "pickaxe":
            o.poly(a, 3, 3, 5, 2, 9, 2, 12, 4, 14, 7, 14, 10, 13, 12, 12, 8, 9, 5, 6, 4)
            o.L(a + ":1", 5, 4, 8, 4, 11, 7, 13, 10)
            o.L(a + ":4", 6, 2, 9, 3, 12, 5, 13, 7)
            o.pts(a + ":5", 3, 3, 7, 2, 11, 4, 14, 9)
        elif b == "axe":
            o.poly(a, 4, 5, 6, 2, 8, 1, 11, 2, 13, 5, 13, 8, 10, 7, 9, 5, 7, 6, 5, 6)
            o.L(a + ":4", 4, 5, 7, 2, 9, 1)
            o.L(a + ":1", 6, 6, 9, 3, 11, 4)
            o.L(a + ":5", 5, 5, 6, 3, 8, 2)
            o.pts(a + ":3", 12, 5, 13, 6, 12, 6)
        elif b == "hoe":
            o.poly(a, 4, 3, 7, 2, 10, 2, 13, 5, 12, 7, 9, 4, 6, 4, 4, 5)
            o.L(a + ":1", 5, 4, 9, 4, 12, 7)
            o.pts(a + ":5", 5, 3, 7, 2, 10, 3)
        elif b == "shovel":
            o.poly(a, 8, 5, 10, 2, 14, 1, 14, 5, 11, 8, 9, 7)
            o.L(a + ":1", 10, 6, 12, 4)
            o.L(a + ":4", 9, 5, 12, 2)
            o.dot(12, 3, a + ":5")
        else:
            return None
        if b != "shovel":
            o.L(h + ":1", 11, 3, 12, 2)
            o.pts(trim + ":2", 9, 5, 10, 6)
            o.dot(10, 5, trim + ":5")
        else:
            o.pts(trim + ":4", 8, 6, 9, 7)
    return o.edge(a + ":0", True)


def armor(n):
    o = Sprite()
    if n.endswith("_horse_armor"):
        a = n.split("_")[0]
        o.poly(a, 2, 6, 6, 2, 10, 3, 13, 6, 14, 12, 10, 14, 9, 10, 6, 8, 3, 10, 1, 8)
        o.poly(a, 5, 2, 5, 1, 7, 3, 9, 4, 6, 5)
        o.L(a + ":1", 3, 6, 6, 5, 8, 8, 11, 9, 13, 8)
        o.dot(5, 5, "slate:0")
        o.pts("gold:4", 4, 7, 8, 6, 11, 8, 12, 12)
        return o.edge(a + ":0")
    if n in ("wolf_armor", "wolf_armor_overlay"):
        if n.endswith("overlay"):
            o.pts("iron", 4, 6, 6, 5, 10, 5, 12, 6, 6, 9, 10, 9)
            o.L("leather:3", 5, 11, 10, 11)
            return o.im
        o.poly("graymap", 2, 3, 6, 2, 8, 4, 10, 2, 14, 3, 13, 8, 11, 9, 10, 13, 5, 13, 4, 9, 1, 8)
        o.L("graymap:1", 4, 6, 6, 8, 9, 8, 12, 5)
        return o.edge("graymap:0")
    tier, cut = n.split("_")[:2]
    mat = "graymap" if tier == "leather" else tier
    parts = {
        "helmet": [(3, 4), (4, 4), (5, 4), (9, 4), (10, 4), (11, 4), (8, 6), (3, 9), (12, 9)],
        "chestplate": [(3, 4), (5, 5), (8, 7), (11, 5), (12, 4), (7, 11), (8, 11), (9, 11)],
        "leggings": [(4, 3), (7, 3), (8, 3), (11, 3), (4, 10), (11, 10)],
        "boots": [(4, 8), (5, 8), (10, 8), (11, 8), (2, 11), (13, 11)],
    }
    if n.endswith("_overlay"):
        o.pts("brass:4", *[q for p in parts[cut] for q in p])
        return o.im
    if cut == "helmet":
        o.poly(
            mat, 2, 6, 3, 4, 6, 2, 10, 2, 13, 4, 14, 7, 13, 12, 11, 13, 10, 11, 10, 8, 6, 8, 5, 12, 3, 12
        )
        o.L(mat + ":1", 3, 8, 5, 7, 10, 7, 12, 8)
        o.L(mat + ":4", 4, 5, 7, 4, 10, 4, 12, 5)
        o.L(mat + ":2", 8, 3, 8, 6, 9, 7, 8, 9)
        o.pts(mat + ":5", 5, 4, 6, 3, 4, 6)
        o.pts(mat + ":3", 3, 10, 11, 9, 12, 10)
    elif cut == "chestplate":
        o.poly(
            mat,
            1,
            4,
            4,
            2,
            6,
            2,
            7,
            5,
            9,
            5,
            10,
            2,
            12,
            2,
            14,
            4,
            14,
            7,
            12,
            7,
            11,
            13,
            5,
            13,
            4,
            7,
            1,
            7,
        )
        o.L(mat + ":1", 4, 6, 7, 8, 9, 8, 12, 6)
        o.L(mat + ":4", 5, 6, 7, 7, 9, 7, 11, 6)
        o.L(mat + ":1", 5, 10, 11, 10)
        o.L(mat + ":2", 5, 12, 11, 12)
        o.L(mat + ":5", 2, 4, 4, 3)
        o.pts(mat + ":4", 6, 9, 7, 9, 5, 11, 8, 11)
    elif cut == "leggings":
        o.poly(mat, 3, 2, 12, 2, 13, 6, 12, 13, 9, 13, 9, 8, 7, 7, 6, 8, 6, 13, 3, 13, 2, 6)
        o.L(mat + ":1", 3, 4, 12, 4)
        o.L(mat + ":2", 7, 5, 8, 6, 10, 5)
        for x in (3, 9):
            o.L(mat + ":1", x, 9, x + 3, 9)
            o.L(mat + ":4", x + 1, 10, x + 2, 10)
            o.dot(x + 1, 6, mat + ":4")
    else:
        o.poly(mat, 3, 4, 6, 4, 6, 12, 1, 12, 1, 10, 3, 8)
        o.poly(mat, 9, 4, 12, 4, 12, 8, 14, 10, 14, 12, 9, 12)
        for x in [3, 9]:
            o.L(mat + ":2", x, 6, x + 3, 6)
            o.L(mat + ":1", x, 8, x + 3, 8)
            o.L(mat + ":4", x, 7, x + 1, 7)
        o.pts(mat + ":5", 2, 10, 3, 10, 12, 10)
    if tier == "chainmail":
        for x, y in itertools.product(range(3, 13), range(5, 12)):
            if (x + y) % 3 == 1 and o.im.getpixel((x, y))[3]:
                o.dot(x, y, "slate:1")
    if tier != "leather":
        hi = {
            "netherite": "amethyst",
            "chainmail": "iron",
            "turtle": "limegreen",
            "golden": "copper",
            "iron": "silver",
            "diamond": "crystal",
        }.get(tier, "gold")
        o.pts(hi + ":4", *[q for p in parts[cut][::2] for q in p])
    return o.edge(mat + ":0")


def mineral(n):
    o = Sprite()
    a = n.split("_")[0]
    if n.endswith("_ingot") or n in ("brick", "nether_brick"):
        a = {"brick": "clay", "nether": "coalred"}.get(a, a)
        o.poly(a, 1, 8, 9, 3, 13, 4, 14, 8, 6, 13, 2, 12)
        o.G(a + ":2", 2, 9, 6, 10, 6, 13, 2, 12)
        o.G(a + ":1", 6, 11, 14, 6, 14, 8, 6, 13)
        o.L(a + ":3", 6, 11, 13, 7)
        o.L(a + ":4", 2, 8, 6, 9, 13, 5)
        o.L(a + ":5", 3, 7, 8, 4)
        o.pts(a + ":5", 6, 9, 6, 10, 11, 4)
        o.pts(a + ":4", 10, 8, 11, 7)
        if a == "netherite":
            o.L("gold:2", 8, 10, 10, 9)
            o.dot(9, 9, "gold:4")
    elif n == "diamond":
        o.poly(a, 1, 6, 4, 3, 11, 3, 14, 6, 8, 13, 7, 13)
        o.G(a + ":1", 2, 7, 5, 7, 7, 12)
        o.G(a + ":2", 9, 7, 13, 7, 8, 12)
        o.G(a + ":4", 5, 6, 7, 4, 10, 6, 8, 11)
        o.L(a + ":3", 6, 7, 8, 10, 9, 7)
        o.L(a + ":1", 2, 6, 13, 6)
        o.L(a + ":5", 4, 6, 8, 6)
        o.pts(a + ":5", 4, 4, 5, 4, 6, 3, 10, 4, 8, 7)
        o.dot(11, 5, a + ":2")
    elif n == "emerald":
        o.poly(a, 3, 4, 6, 1, 10, 1, 13, 4, 13, 11, 10, 14, 6, 14, 3, 11)
        o.L(a + ":1", 6, 4, 10, 4, 11, 5, 11, 10, 9, 12, 6, 12, 5, 10)
        o.R(a + ":3", 6, 5, 10, 10)
        o.L(a + ":4", 6, 9, 6, 5, 9, 5)
        o.L(a + ":5", 4, 6, 4, 4, 6, 2, 8, 2)
        o.pts(a + ":4", 7, 11, 9, 10, 10, 9, 11, 12)
    elif n in (
        "coal",
        "charcoal",
        "flint",
        "netherite_scrap",
        "raw_copper",
        "raw_gold",
        "raw_iron",
        "gold_nugget",
        "iron_nugget",
        "clay_ball",
        "resin_clump",
    ):
        a = {
            "raw_copper": "copper",
            "raw_gold": "gold",
            "raw_iron": "sand",
            "coal": "coal",
            "charcoal": "slate",
            "netherite_scrap": "netherite",
            "clay_ball": "iron",
        }.get(n, a)
        if n.endswith("_nugget"):
            o.poly(a, 4, 7, 7, 4, 10, 4, 12, 8, 10, 11, 5, 11, 3, 9)
            o.L(a + ":5", 5, 7, 8, 5)
            o.L(a + ":2", 6, 10, 9, 8, 11, 8)
        elif n == "clay_ball":
            o.ball(a, 3, 3, 12, 12)
            o.pts(a + ":4", 5, 6, 6, 5)
        elif n == "flint":
            o.poly(a, 2, 12, 7, 4, 12, 2, 13, 7, 11, 11, 5, 13)
            o.L(a + ":2", 8, 6, 5, 11, 10, 10)
        elif n == "charcoal":
            o.poly(a, 1, 11, 5, 4, 11, 2, 14, 6, 10, 12, 5, 13)
            o.L("wood:1", 3, 10, 6, 6, 10, 4)
            o.L(a + ":1", 6, 12, 10, 7, 12, 6)
        elif n == "netherite_scrap":
            o.poly(a, 3, 6, 7, 2, 13, 3, 12, 7, 10, 8, 11, 11, 6, 13, 2, 11)
            o.L(a + ":1", 4, 8, 9, 5, 11, 5)
            o.L("copper:2", 5, 11, 8, 9)
        else:
            o.poly(a, 2, 7, 6, 3, 10, 2, 13, 6, 12, 11, 7, 13, 2, 12)
            o.poly(a, 2, 8, 5, 6, 8, 8, 6, 12, 2, 12)
            o.poly(a, 8, 7, 12, 5, 14, 8, 12, 11, 9, 11)
            if n == "raw_copper":
                o.pts("prismarine:2", 7, 4, 7, 5, 10, 9, 5, 10, 11, 8)
            if n == "raw_iron":
                o.pts("stone:2", 3, 9, 5, 7, 10, 10, 11, 6, 9, 3)
    elif n in (
        "amethyst_shard",
        "prismarine_shard",
        "quartz",
        "lapis_lazuli",
        "echo_shard",
        "prismarine_crystals",
    ):
        a = {"echo": "pearl"}.get(a, a)
        if n == "prismarine_crystals":
            for x, y in [(8, 2), (3, 5), (7, 9)]:
                o.poly(a, x, y + 2, x + 2, y, x + 4, y + 2, x + 1, y + 5)
        else:
            o.poly(a, 2, 12, 5, 5, 11, 2, 13, 2, 13, 7, 9, 12, 4, 14)
            o.G(a + ":2", 12, 4, 11, 8, 5, 13, 7, 9)
            o.L(a + ":4", 4, 11, 7, 6, 11, 4)
            o.pts(a + ":5", 6, 6, 7, 5, 8, 5)
            if n == "echo_shard":
                o.pts("soul:4", 5, 10, 8, 9, 10, 4, 11, 6)
                o.L(a + ":0", 6, 11, 9, 7)
            if a == "lapis":
                o.pts("gold:4", 7, 7, 5, 11, 10, 8)
            if a == "quartz":
                o.poly("quartz", 3, 10, 3, 4, 5, 2, 6, 6, 5, 11)
    else:
        return None
    return o.edge(a + ":0")


def craft(n):
    o = Sprite()
    a = n.split("_")[0]
    c = "wood"
    if n.endswith(("_boat", "_raft")):
        c = "dark_oak" if n.startswith("dark_oak") else a
        if n.endswith("_raft"):
            for x, y in [(1, 7), (3, 9), (5, 11)]:
                o.rod("bamboo", x, y + 1, x + 9, y - 2, w=3)
                o.L("bamboo:1", x, y + 2, x + 9, y - 1)
            o.L("bark:2", 3, 8, 7, 12)
            o.L("bark:2", 9, 6, 13, 10)
        else:
            o.poly(c, 1, 7, 9, 4, 14, 6, 13, 10, 6, 13, 2, 11)
            o.G(c + ":1", 2, 7, 9, 5, 13, 6, 6, 9)
            o.L(c + ":4", 1, 7, 6, 9, 14, 6)
            o.L(c + ":2", 6, 10, 6, 12)
            o.L(c + ":2", 3, 10, 5, 11)
            o.L(c + ":3", 8, 10, 12, 8)
        o.rod(c, 8, 8, 13, 12, w=1)
        o.L(c + ":4", 12, 11, 14, 12)
        o.rod(c, 4, 8, 1, 5, w=1)
        if "_chest_" in n:
            o.R("bark:0", 5, 2, 11, 8)
            o.box("bread", 6, 2, 10, 7)
            o.L("wood:0", 5, 5, 11, 5)
            o.L("iron:4", 8, 5, 8, 6)
    elif n.endswith("_sign"):
        c = n.removesuffix("_sign").removesuffix("_hanging")
        if "_hanging_" in n:
            for x in (3, 12):
                o.L("iron:2", x, 1, x, 5)
                o.pts("iron:4", x + 1, 2, x - 1, 4)
            o.box(c, 2, 6, 13, 13)
            y = 6
        else:
            o.box(c, 7, 8, 8, 14)
            o.box(c, 1, 3, 14, 10)
            y = 3
        o.L(c + ":2", 3, y + 2, 8, y + 2)
        o.L(c + ":1", 4, y + 4, 11, y + 4)
        o.pts(c + ":4", 9, y + 3, 11, y + 2, 6, y + 5)
        if "_hanging_" in n:
            o.pts("brass:4", 3, 7, 12, 7)
    elif n.endswith("_door"):
        c = n[:-5]
        o.box(c, 4, 1, 11, 14)
        o.R(c + ":1", 5, 2, 10, 13)
        o.R(c + ":3", 5, 8, 10, 12)
        o.L(c + ":4", 6, 12, 6, 9, 9, 9)
        o.L(c + ":2", 7, 10, 7, 11)
        if c in ["spruce", "dark_oak", "crimson", "mangrove", "birch", "warped", "cherry"]:
            o.box(c, 5, 3, 10, 6)
            if c in ("spruce", "crimson", "warped"):
                o.L("slate:1", 4, 4, 11, 4)
                o.L("slate:1", 4, 11, 11, 11)
            elif c == "birch":
                o.R("paper", 6, 3, 9, 7)
                o.L(c + ":2", 5, 5, 10, 5)
            elif c == "mangrove":
                o.R(c + ":1", 7, 3, 8, 5)
                o.dot(7, 4, c + ":4")
            elif c == "cherry":
                o.cross(8, 4, "petal:5", "petal:1")
        else:
            o.hole(5, 3, 10, 6)
            o.L(c + ":3", 7, 2, 7, 7)
            o.L(c + ":3", 5, 5, 10, 5)
            if "copper" in c:
                o.hole(6, 10, 9, 11)
                o.L(c + ":4", 7, 9, 7, 12)
        o.pts("gold:4" if c != "iron" else "slate", 10, 8, 10, 9)
        for y in (3, 11):
            o.dot(4, y, "slate:2")
    elif n == "candle" or n.endswith("_candle"):
        c = "sand" if n == "candle" else n[:-7]
        o.box(c, 5, 5, 10, 14)
        o.L("coal:1", 7, 4, 7, 2, 8, 1)
        o.L(c + ":2", 6, 6, 9, 6)
        o.L(c + ":4", 6, 5, 6, 9)
        o.L(c + ":2", 9, 7, 9, 10)
        o.pts(c + ":5", 5, 5, 7, 5)
    elif n.endswith("_dye"):
        c = n[:-4]
        o.poly(c, 1, 11, 5, 5, 9, 7, 10, 4, 14, 10, 10, 13, 4, 13)
        o.poly(c, 4, 10, 7, 7, 10, 10, 8, 13, 5, 12)
        o.L(c + ":1", 9, 11, 12, 10)
        o.pts(c + ":4", 3, 10, 5, 6, 6, 9, 9, 8, 12, 9)
        o.pts(c + ":3", 3, 5, 7, 3, 10, 2)
    elif n.endswith("minecart"):
        c = "iron"
        o.poly(c, 1, 7, 9, 5, 14, 7, 13, 11, 6, 13, 2, 11)
        o.G("slate:1", 2, 7, 9, 6, 13, 7, 6, 9)
        o.L("silver:4", 1, 7, 6, 9, 14, 7)
        o.L("slate:1", 6, 9, 6, 12)
        for x, y in [(4, 12), (8, 13), (12, 12)]:
            o.R("slate:1", x - 1, y, x, y + 1)
            o.dot(x, y, "iron")
        if n != "minecart":
            b = {
                "chest": "bread",
                "furnace": "stone",
                "command": "copper",
                "tnt": "red",
                "hopper": "slate",
            }[a]
            o.box(b, 4, 3, 11, 8)
            if a == "chest":
                o.L("wood:0", 4, 5, 11, 5)
                o.R("iron:4", 7, 5, 8, 6)
            if a == "hopper":
                o.R("slate:0", 5, 4, 10, 5)
                o.hole(4, 7, 5, 7)
                o.hole(10, 7, 11, 7)
            if a == "furnace":
                o.R("coal:0", 5, 4, 10, 5)
                o.R("coal:1", 6, 7, 9, 7)
            if a == "tnt":
                o.R("paper:4", 4, 5, 11, 6)
                o.pts("coal:0", 6, 5, 8, 5, 10, 5)
            if a == "command":
                o.box("paper", 6, 4, 9, 7)
                o.pts("red", 7, 5, 9, 6)
                o.dot(8, 6, "green")
    elif n in (
        "bucket",
        "water_bucket",
        "lava_bucket",
        "powder_snow_bucket",
        "milk_bucket",
        "cod_bucket",
        "salmon_bucket",
        "axolotl_bucket",
        "tadpole_bucket",
        "tropical_fish_bucket",
        "pufferfish_bucket",
    ):
        c = "iron"
        o.poly(c, 2, 5, 5, 3, 11, 3, 14, 5, 12, 13, 5, 14, 3, 12)
        o.G("iron:2", 3, 7, 7, 8, 8, 13, 4, 12)
        o.L("iron:5", 4, 8, 5, 12)
        b = {"milk": "milk", "powder": "snow", "lava": "lava", "bucket": "slate"}.get(a, "water")
        o.E(b + ":2", 3, 4, 13, 7)
        o.E(b + ":3", 4, 5, 12, 7)
        o.L(b + ":4", 6, 5, 11, 5)
        o.L("silver:5", 2, 5, 4, 7, 10, 7)
        o.L("iron:1", 11, 8, 10, 11, 6, 11, 4, 9)
        o.pts("iron:4", 5, 9, 7, 12, 9, 12)
        o.pts("slate:2", 3, 8, 12, 8)
        if b in ("water", "lava"):
            o.L(b + ":3", 10, 7, 10, 9)
            o.dot(11, 6, b + ":5")
        if a in ("cod", "salmon", "axolotl", "tadpole", "tropical", "pufferfish"):
            fc = {
                "cod": "sand",
                "salmon": "rose",
                "axolotl": "pink",
                "tadpole": "bark",
                "tropical": "orange",
                "pufferfish": "yellow",
            }[a]
            o.ball(fc, 5, 2, 11, 6)
            o.dot(7, 4, "coal:0")
            o.pts(fc + ":2", 10, 3, 10, 5)
            if a == "axolotl":
                o.pts("berry", 4, 2, 5, 3, 11, 3, 12, 2, 4, 5, 12, 5)
                o.dot(10, 4, "coal:0")
            else:
                o.pts(fc + ":3", 12, 3, 13, 2, 13, 5, 12, 4)
            if a == "pufferfish":
                o.pts(fc + ":2", 7, 1, 9, 1, 5, 2)
    elif n.endswith("lantern"):
        c = "slate"
        b = "soul" if n.startswith("soul") else "honey"
        o.box(c, 6, 1, 9, 4)
        o.hole(7, 2, 8, 3)
        o.box(c, 4, 4, 11, 6)
        o.box(c, 3, 6, 12, 13)
        o.R(b + ":2", 4, 7, 11, 12)
        o.R(b + ":4", 5, 7, 10, 11)
        o.R(b + ":5", 6, 8, 8, 10)
        o.L("slate:1", 4, 13, 11, 13)
        o.L("slate:4", 5, 5, 10, 5)
        o.L(c + ":2", 9, 6, 9, 12)
        o.dot(4, 12, "brass")
    else:
        return None
    return o.edge(c + ":0", True)


def instrument(n):
    o = Sprite()
    if n.startswith("music_disc_") or n == "disc_fragment_5":
        disc = n.removeprefix("music_disc_")
        c = {
            "11": "slate",
            "13": "gold",
            "5": "pearl",
            "blocks": "copper",
            "cat": "lime",
            "chirp": "red",
            "creator": "sky",
            "creator_music_box": "paper",
            "far": "mint",
            "mall": "amethyst",
            "mellohi": "pink",
            "otherside": "emerald",
            "pigstep": "honey",
            "precipice": "soul",
            "relic": "peach",
            "stal": "coal",
            "strad": "snow",
            "wait": "water",
            "ward": "pine",
        }.get(disc, "pearl")
        b = "coalred" if disc == "pigstep" else "pearl" if disc == "5" else "coal"
        o.ball(b, 1, 1, 14, 14)
        o.E(b + ":1", 3, 3, 12, 12)
        o.E(b + ":2", 4, 4, 11, 11)
        o.ball(c, 5, 5, 10, 10)
        o.R("coal:0", 7, 7, 8, 8)
        o.L(b + ":4", 2, 6, 5, 3)
        o.L(b + ":3", 10, 12, 12, 10)
        o.pts(c + ":5", 6, 6, 7, 6)
        o.dot(10, 8, c + ":1")
        if disc == "11":
            o.G((0, 0, 0, 0), 0, 0, 8, 0, 8, 6, 5, 8, 6, 10, 0, 13)
        if n == "disc_fragment_5":
            o.hole(0, 0, 6, 15)
            o.hole(0, 0, 15, 4)
            o.hole(0, 12, 15, 15)
        return o.edge(b + ":0")
    if n.startswith("light_") or n == "light":
        o.ball("gold", 2, 2, 13, 12)
        o.box("bronze", 6, 11, 9, 14)
        o.E("honey:5", 3, 3, 12, 10)
        if n != "light":
            drawnum(o, int(n[6:]), 5, "bronze:0")
        else:
            o.cross(7, 7, "gold:2")
        return o.edge("honey:0")
    z = re.match(r"^(recovery_compass|clock|compass)_(\d+)$", n)
    if z:
        typ, ix = z.groups()
        ix = int(ix)
        c = {"clock": "gold", "compass": "iron", "recovery_compass": "pearl"}[typ]
        o.ball(c, 1, 1, 14, 14)
        o.E(c + ":1", 2, 2, 13, 13)
        o.E("slate:1", 3, 3, 12, 12)
        if typ == "clock":
            r = ix * math.tau / 64
            for x, y in itertools.product(range(3, 13), repeat=2):
                u, v = x - 7.5, y - 7.5
                if u * u + v * v <= 24.5:
                    yy = u * math.sin(r) - v * math.cos(r)
                    xx = u * math.cos(r) + v * math.sin(r)
                    clr = (
                        ("sky:4" if yy < 1.4 else "sky")
                        if yy >= 0
                        else ("navy" if yy >= -2.4 else "navy:1")
                    )
                    if (yy - 2.7) ** 2 + xx * xx < 1.68:
                        clr = "gold:5"
                    if (yy + 2.7) ** 2 + xx * xx < 2.2 and (yy + 3.0) ** 2 + (xx - 0.9) ** 2 > 1.1:
                        clr = "snow:4"
                    o.dot(x, y, clr)
            o.L("gold:2", 6, 12, 9, 12)
        else:
            r = ix * math.tau / 32
            b = "redstone" if typ == "compass" else "soul"
            for sg in (-1, 1):
                dx, dy = -math.sin(r) * sg, math.cos(r) * sg

                def pt(run, drift=0, dx=dx, dy=dy):
                    return (round(7.5 + dx * run - dy * drift), round(7.5 + dy * run + dx * drift))

                basec = b if sg == 1 else "iron"
                o.G(basec + ":3", *pt(0, -1.1), *pt(4.9), *pt(0, 1.1))
                o.L(basec + ":4", *pt(0.7, -0.3), *pt(4.9))
            o.R("brass:2", 7, 7, 8, 8)
            o.dot(7, 7, "gold:5")
        o.pts(c + ":5", 4, 3, 3, 4, 7, 1, 8, 1)
        o.pts(c + ":3", 2, 7, 13, 7, 8, 13)
        return o.edge(c + ":0")
    return None


def food(n):
    o = Sprite()
    a = "wood"
    if n in ("apple", "golden_apple", "beetroot", "chorus_fruit", "popped_chorus_fruit"):
        a = {
            "apple": "redstone",
            "golden_apple": "gold",
            "beetroot": "berry",
            "chorus_fruit": "purple",
            "popped_chorus_fruit": "petal",
        }[n]
        o.ball(a, 2, 5, 10, 13)
        o.ball(a, 6, 5, 13, 13)
        o.R(a, 5, 6, 9, 10)
        o.L(a + ":1", 4, 12, 8, 13, 11, 12, 12, 11)
        o.L(a + ":4", 3, 9, 3, 7, 5, 6)
        o.L(a + ":5", 4, 7, 5, 7)
        o.dot(3, 8, a + ":5")
        o.L(a + ":2", 9, 5, 8, 6, 6, 5)
        o.L("bark:2", 7, 5, 7, 3, 9, 1)
        o.G("leaf:2", 8, 4, 10, 2, 13, 2, 11, 4)
        o.pts("leaf:4", 9, 3, 10, 2, 11, 2)
        if n == "golden_apple":
            o.cross(11, 8, "gold:5")
            o.pts("gold:5", 2, 4, 13, 12)
        if n == "beetroot":
            o.L(a + ":2", 7, 12, 8, 14, 10, 14)
            o.L("leaf:3", 6, 5, 4, 1, 3, 2, w=2)
            o.L("pine:3", 7, 4, 7, 1)
        if "chorus" in n:
            o.hole(6, 1, 13, 4)
            for x, y in [(3, 5), (9, 3), (6, 7), (9, 10)]:
                o.box(a, x, y, x + 3, y + 3)
                o.dot(x + 1, y + 1, a + ":5")
            if n.startswith("popped"):
                o.pts("bone:5", 3, 9, 7, 4, 8, 6, 6, 9, 11, 8, 7, 12)
    elif n in ("potato", "poisonous_potato", "baked_potato", "bread"):
        a = "sand" if n.startswith("potato") else "bread"
        if n == "bread":
            o.poly("bread", 1, 10, 3, 7, 8, 3, 12, 3, 14, 6, 12, 9, 7, 13, 3, 13)
            o.L("bread:1", 4, 12, 7, 12, 12, 8)
            for x, y in [(3, 8), (6, 6), (9, 4)]:
                o.L("bread:2", x, y, x + 2, y + 2)
                o.L("bread:5", x + 1, y - 1, x + 3, y + 1)
            o.pts("sand:4", 2, 10, 4, 10, 6, 11, 11, 5)
        else:
            o.poly(a, 2, 7, 6, 4, 11, 3, 14, 6, 13, 10, 9, 12, 4, 13, 1, 10)
            o.pts(a + ":2", 5, 8, 9, 6, 12, 7, 8, 11, 6, 12)
            o.pts(a + ":4", 4, 8, 8, 6, 11, 7, 8, 9)
            if n.startswith("baked"):
                o.L("bark:2", 3, 10, 6, 9, 9, 6, 12, 6, w=2)
                o.L("sand:5", 4, 10, 7, 9, 9, 7, 12, 6)
            if n.startswith("poisonous"):
                o.L("green:3", 4, 6, 7, 6, 9, 4, w=2)
                o.pts("lime:3", 5, 5, 9, 5, 11, 10, 6, 10, 2, 10)
    elif n in ("carrot", "golden_carrot"):
        a = "orange" if n == "carrot" else "gold"
        o.poly(a, 2, 14, 4, 8, 7, 4, 10, 4, 12, 7, 11, 10, 6, 13)
        o.pts(a + ":1", 5, 9, 6, 10, 9, 10, 8, 9, 7, 6, 4, 12)
        o.pts(a + ":5", 4, 9, 7, 5, 8, 5, 5, 11)
        if n == "carrot":
            o.L("pine:2", 10, 5, 14, 1, w=2)
            o.L("leaf:3", 10, 4, 10, 1, w=2)
            o.L("leaf:3", 11, 5, 14, 4, w=2)
            o.pts("leaf:4", 10, 1, 13, 1, 13, 4)
        else:
            o.cross(9, 7, "gold:5")
            o.pts("gold:2", 11, 3, 12, 2, 12, 3, 13, 4)
    elif n in ("cookie", "pumpkin_pie", "cake"):
        a = "bread"
        if n == "cookie":
            o.ball("bread", 2, 3, 13, 13)
            for x, y in [(5, 5), (9, 4), (11, 8), (6, 8), (4, 10), (8, 11)]:
                o.dot(x, y, "wood:0")
                o.pts("wood:1", x + 1, y, x, y + 1)
                o.dot(x + 1, y + 1, "bread:4")
        elif n == "pumpkin_pie":
            o.poly("bread", 1, 7, 11, 3, 14, 6, 13, 11, 9, 13, 1, 10)
            o.G("orange:3", 2, 7, 10, 4, 12, 7, 9, 9)
            o.L("sand:5", 1, 7, 9, 10, 13, 7)
            o.L("wood:2", 9, 10, 9, 12)
            o.L("bone:5", 7, 6, 8, 5, 9, 6)
        else:
            o.poly(a, 1, 5, 8, 3, 14, 5, 14, 11, 8, 13, 1, 11)
            o.G("milk", 1, 5, 7, 3, 14, 5, 14, 7, 8, 9, 1, 7)
            o.L("milk:2", 1, 8, 7, 10, 14, 8)
            o.pts("berry:3", 3, 5, 6, 4, 8, 6, 10, 4, 12, 6, 6, 7)
            o.pts("milk:4", 3, 8, 5, 9, 9, 9, 12, 8)
            o.L(a + ":2", 8, 10, 8, 12)
    elif n in ("melon_slice", "glistering_melon_slice"):
        gold = n.startswith("glistering")
        a = "gold" if gold else "pine"
        b = "peach" if gold else "redstone"
        o.poly(a, 1, 6, 14, 3, 14, 8, 11, 12, 6, 13, 2, 10)
        o.G(a + ":4", 1, 6, 14, 3, 13, 8, 10, 11, 6, 11, 3, 9)
        o.G(b, 2, 6, 13, 3, 12, 7, 10, 9, 6, 10, 3, 8)
        o.pts("gold:5" if gold else "bark:0", 4, 7, 7, 8, 9, 6, 11, 5)
        if gold:
            o.cross(11, 9, "gold:5")
    elif n in ("bowl", "beetroot_soup", "rabbit_stew", "suspicious_stew", "mushroom_stew"):
        a = "wood"
        b = {
            "bowl": "wood",
            "beetroot_soup": "berry",
            "rabbit_stew": "bread",
            "mushroom_stew": "bark",
            "suspicious_stew": "olive",
        }.get(n, "bark")
        if b == "olive":
            b = "green"
        o.poly(a, 1, 7, 14, 7, 13, 11, 10, 13, 5, 13, 2, 11)
        o.E(a + ":4", 1, 5, 14, 9)
        o.E(b + ":1", 2, 6, 13, 8)
        o.L("wood:1", 5, 12, 10, 12)
        o.L("wood:4", 3, 10, 5, 11)
        if n != "bowl":
            o.E(b + ":3", 3, 6, 12, 8)
            o.pts("leaf:4", 4, 6, 8, 7, 11, 6)
            o.pts("sand:5", 5, 7, 6, 6, 10, 8)
            if n == "suspicious_stew":
                o.cross(7, 4, "petal:3", "gold:4")
            elif n == "mushroom_stew":
                o.pts("ruby:3", 8, 6, 9, 5, 10, 5, 11, 6)
                o.dot(10, 6, "snow:5")
            elif n == "rabbit_stew":
                o.L("bone:4", 9, 6, 12, 3, w=2)
                o.pts("bone:5", 11, 2, 13, 3)
            else:
                o.L("slate:4", 9, 5, 8, 4, 9, 3)
    elif n.removeprefix("cooked_") in ["beef", "chicken", "porkchop", "mutton", "rabbit", "rotten_flesh"]:
        cooked = n.startswith("cooked_")
        q = n.removeprefix("cooked_")
        a = (
            "leather"
            if cooked
            else {
                "beef": "meat",
                "mutton": "red",
                "porkchop": "pork",
                "chicken": "skin",
                "rabbit": "peach",
                "rotten_flesh": "bark",
            }[q]
        )
        if q in ("beef", "porkchop"):
            o.poly(a, 1, 8, 5, 4, 10, 2, 13, 4, 14, 8, 11, 11, 7, 11, 5, 13, 2, 13, 1, 11)
            o.L("bread:2" if cooked else "fat:4", 2, 10, 3, 12, 6, 10, 10, 10, 13, 7)
            if q == "porkchop":
                o.ball("bone", 8, 4, 11, 7)
                o.dot(10, 5, "fat:1")
            else:
                o.L(a + ":1", 3, 9, 6, 7, 8, 8, 12, 5)
            if cooked:
                for x, y in [(4, 7), (7, 5), (9, 4)]:
                    o.L("bark:1", x, y, x + 2, y + 2)
            else:
                o.pts("fat:4", 4, 8, 7, 6, 8, 7, 11, 4)
        elif q == "rotten_flesh":
            o.poly("leather", 1, 13, 3, 8, 7, 5, 8, 2, 13, 3, 14, 6, 11, 9, 8, 9, 6, 13)
            o.L("green:2", 3, 9, 5, 9, 7, 6, 10, 6, 12, 4)
            o.pts("green:4", 2, 12, 5, 11, 8, 7, 11, 5)
        else:
            o.rod("bone", 6, 10, 2, 13, w=2)
            o.pts("bone:5", 1, 12, 2, 12, 3, 14)
            o.poly(a, 4, 10, 5, 6, 9, 2, 12, 2, 14, 5, 13, 9, 8, 12, 6, 12)
            o.L(a + ":2", 7, 10, 10, 10, 13, 7)
            o.pts(a + ":5", 7, 6, 8, 5, 10, 4)
            if q == "chicken":
                o.ball(a, 5, 4, 11, 9)
                o.L(a + ":1", 8, 9, 11, 8, 13, 6)
            if q == "rabbit":
                o.rod("bone", 8, 6, 5, 3, w=2)
                o.L(a + ":2", 8, 3, 5, 1, w=2)
                o.L(a + ":2", 11, 9, 14, 11, w=2)
            if cooked:
                o.pts("bark:1", 7, 7, 8, 8, 9, 6, 10, 7)
    elif n.removeprefix("cooked_") in ("cod", "salmon", "pufferfish", "tropical_fish"):
        k = n.removeprefix("cooked_")
        a = {"cod": "sand", "salmon": "rose", "pufferfish": "gold", "tropical_fish": "orange"}[k]
        if n.startswith("cooked"):
            a = "bread" if k == "cod" else "peach"
        if k == "pufferfish":
            o.ball(a, 2, 3, 13, 13)
            o.E("sand:5", 3, 8, 12, 12)
            o.pts("honey:2", 4, 3, 7, 1, 8, 2, 12, 3, 13, 4, 1, 8, 14, 7, 4, 12, 9, 14)
            o.pts("coal:1", 5, 7, 10, 7)
            o.L("bark:2", 7, 9, 8, 9)
        else:
            o.poly(a, 2, 6, 5, 3, 9, 4, 12, 8, 9, 11, 5, 10, 2, 8)
            o.poly(a, 10, 8, 15, 6, 14, 10, 14, 13, 10, 10)
            o.L("pine:1" if k == "salmon" else a + ":1", 5, 4, 8, 4, 11, 7)
            o.L("sand:5", 3, 8, 6, 9, 9, 9)
            o.pts(a + ":3", 6, 2, 7, 2, 8, 3, 7, 11, 8, 12)
            o.dot(4, 6, "coal:0")
            o.dot(4, 5, "snow")
            if k == "tropical_fish":
                o.L("snow:5", 6, 4, 5, 9, w=2)
                o.L("snow:5", 9, 6, 8, 9)
            if n.startswith("cooked_"):
                o.L("wood:1", 6, 5, 8, 8)
                o.L("wood:1", 8, 5, 10, 8)
    else:
        return None
    return o.edge(a + ":0")


def combat(n):
    o = Sprite()
    a = "wood"
    if n == "bow" or n.startswith("bow_pulling_"):
        f = -1 if n == "bow" else int(n[-1])
        p = 7 if f < 0 else 5 - f * 2
        o.L("silver:3", 1, 3, p, 15 - p, 12, 14)
        o.L("bark:1", 1, 3, 5, 2, 9, 3, 12, 6, 13, 10, 12, 14, w=2)
        o.L("wood:4", 1, 3, 5, 2, 8, 3, 12, 7, 13, 10, 12, 14)
        o.L("leather:1", 8, 3, 12, 7, w=2)
        o.L("leather:3", 9, 3, 12, 6)
        o.pts("gold:4", 2, 2, 8, 3, 12, 7, 13, 13)
        if f >= 0:
            o.L("wood:4", p, 15 - p, 13 - f, 2 + f)
            o.pts("silver:4", p, 14 - p, p + 1, 15 - p)
            o.R("iron:4", 12 - f, 1 + f, 14 - f, 3 + f)
            o.dot(14 - f, 1 + f, "silver:5")
    elif n.startswith("crossbow"):
        f = int(n[-1]) if n[-1].isdigit() else (-1 if "standby" in n else 2)
        a = "leather"
        p = 7 if f < 0 else 6 - f
        o.rod("wood", 2, 13, 11, 4, w=3)
        o.L("bark:1", 2, 14, 12, 4)
        o.L("iron:2", 2, 3, p, 15 - p, 12, 13)
        o.L("bark:2", 2, 3, 6, 2, 10, 4, 13, 8, 12, 13, w=3)
        o.L("wood:4", 2, 2, 6, 1, 10, 3, 14, 8, 13, 13)
        o.pts("silver:3", 2, 3, 3, 3, 12, 12, 13, 12)
        o.box("iron", 8, 4, 11, 7)
        o.L("silver:5", 9, 4, 12, 1, 14, 3, 11, 6)
        o.L("wood:1", 3, 12, 8, 7)
        o.pts("gold:4", 4, 11, 5, 12, 6, 8, 8, 9)
        if n.endswith("arrow"):
            o.L("bone:4", 4, 11, 13, 2)
            o.pts("iron:4", 13, 1, 14, 1, 14, 2, 12, 2)
        if n.endswith("firework"):
            o.rod("redstone", 5, 10, 13, 2, w=3)
            o.L("white:5", 8, 6, 10, 8)
            o.L("gold:4", 12, 2, 14, 1, 13, 3)
    elif n in ("arrow", "spectral_arrow", "tipped_arrow_base", "tipped_arrow_head"):
        a = "gold" if n == "spectral_arrow" else "iron" if n == "arrow" else "graymap"
        if n != "tipped_arrow_head":
            o.rod("wood", 2, 13, 11, 4, w=2)
            o.L("wood:4", 2, 13, 11, 4)
            o.poly("bone", 1, 11, 4, 8, 4, 11, 7, 11, 4, 14, 1, 14)
            o.L("slate:3", 1, 14, 5, 10)
        if n != "tipped_arrow_base":
            o.poly(a, 8, 4, 14, 1, 12, 7, 10, 5)
            o.L(a + ":4", 9, 4, 14, 1)
            o.dot(12, 3, a + ":5")
            if n == "tipped_arrow_head":
                return o.im
        if n == "spectral_arrow":
            o.cross(6, 5, "gold:5")
            o.pts("gold", 10, 10, 4, 6)
    elif n in ("fishing_rod", "fishing_rod_cast", "carrot_on_a_stick", "warped_fungus_on_a_stick"):
        o.rod(a, 2, 13, 8, 3, 12, 2, w=2)
        o.L("bark:1", 2, 14, 9, 4, 13, 3)
        o.pts("gold:3", 3, 11, 4, 12, 9, 3)
        o.box("iron", 4, 10, 6, 12)
        o.dot(5, 11, "slate:1")
        if n != "fishing_rod_cast":
            o.L("silver:3", 12, 3, 11, 8, 11, 10)
            if n == "fishing_rod":
                o.L("iron:2", 11, 9, 11, 13, 9, 13, 9, 11)
                o.R("red", 10, 7, 12, 8)
                o.L("snow:5", 10, 9, 12, 9)
            elif n.startswith("carrot"):
                o.poly("orange", 10, 9, 14, 9, 9, 14)
                o.pts("green", 12, 8, 13, 7, 14, 8)
            else:
                o.ball("warped", 8, 8, 14, 12)
                o.box("copper", 10, 11, 12, 14)
                o.pts("soul:4", 9, 10, 11, 9, 12, 10)
    elif n == "trident":
        a = "prismarine"
        o.rod("pearl", 1, 14, 10, 5, w=2)
        o.L(a + ":4", 1, 14, 9, 6)
        o.L("pearl:2", 6, 3, 6, 6, 10, 10, 13, 10, w=2)
        for x, y in [(6, 5), (9, 6), (11, 9)]:
            o.rod("iron", x, y, x + 4, y - 4, w=2)
            o.L("crystal:5", x, y, x + 4, y - 4)
        o.pts("gold:4", 6, 8, 7, 9, 8, 7)
        o.dot(8, 6, "soul:4")
    elif n == "mace":
        a = "slate"
        o.rod("navy", 2, 13, 9, 6, w=3)
        o.L("sky:4", 2, 13, 8, 7)
        o.L("iron:2", 2, 11, 4, 13)
        o.poly("slate", 6, 3, 10, 1, 14, 4, 14, 9, 10, 11, 5, 7)
        o.G("iron:2", 6, 3, 10, 1, 14, 4, 10, 6)
        o.L("slate:5", 6, 3, 10, 6, 14, 4)
        o.L("silver:3", 5, 5, 10, 9, 14, 7, w=2)
        o.L("slate:1", 10, 6, 10, 10)
        o.pts("sky:4", 9, 4, 10, 4, 7, 7, 12, 7)
    elif n in ("stick", "blaze_rod", "breeze_rod", "bone"):
        a = {"stick": "wood", "blaze_rod": "gold", "breeze_rod": "sky", "bone": "bone"}[n]
        o.rod(a, 2, 13, 13, 2, w=3 if n != "stick" else 2)
        o.L(a + ":4", 2, 13, 13, 2)
        if n == "bone":
            for x, y in [(2, 11), (4, 13), (11, 2), (13, 4)]:
                o.box(a, x - 1, y - 1, x + 1, y + 1)
        if n == "blaze_rod":
            for x in (4, 7, 10, 12):
                o.L("lava:3", x - 1, 15 - x, x, 16 - x)
                o.dot(x, 14 - x, "gold:5")
        if n == "breeze_rod":
            for x in (3, 7, 11):
                y = 15 - x
                o.L("crystal:4", x - 2, y - 1, x - 1, y - 2, x + 2, y, x + 1, y + 2)
                o.pts("navy:3", x + 1, y + 1, x - 1, y)
    elif n == "shears":
        a = "iron"
        o.ball("leather", 2, 9, 6, 14)
        o.ball("leather", 8, 8, 13, 13)
        o.hole(4, 11, 5, 12)
        o.hole(10, 10, 11, 11)
        o.poly(a, 4, 9, 12, 1, 11, 6, 7, 10)
        o.poly(a, 3, 2, 6, 4, 10, 9, 7, 9, 3, 5)
        o.dot(7, 8, "gold:2")
    elif n == "flint_and_steel":
        a = "iron"
        o.rod("iron", 9, 5, 8, 3, 5, 3, 2, 7, 3, 10, 6, 11, w=3)
        o.L("iron:4", 8, 3, 5, 3, 2, 7)
        o.poly("flint", 5, 13, 8, 8, 12, 6, 14, 10, 10, 14)
        o.L("slate:4", 7, 12, 10, 9, 12, 9)
        o.cross(12, 3, "gold:4", "gold:5")
    elif n == "brush":
        o.rod("bark", 2, 13, 8, 7, w=2)
        o.poly("bone", 6, 5, 9, 1, 13, 2, 14, 6, 11, 9)
        o.L("paper:1", 9, 5, 11, 2)
        o.L("paper:2", 11, 7, 14, 4)
        o.rod("copper", 6, 5, 10, 9, w=3)
        o.L("copper:4", 5, 6, 9, 10)
    elif n in ["elytra", "broken_elytra", "phantom_membrane"]:
        a = "slate" if n != "phantom_membrane" else "bone"
        for flip in (False, True):

            def p(x, flip=flip):
                return 15 - x if flip else x

            o.poly(a, p(7), 3, p(4), 2, p(2), 5, p(1), 12, p(3), 14, p(6), 11)
            o.L(a + ":1", p(5), 4, p(3), 11)
            o.L(a + ":4", p(4), 4, p(2), 10)
        if n == "phantom_membrane":
            o.L("bone:2", 2, 12, 5, 10, 7, 13, 10, 10, 13, 12, w=2)
        else:
            o.box("leather", 6, 2, 9, 6)
            o.L("gold:4", 7, 4, 8, 4)
        if n == "broken_elytra":
            o.hole(0, 10, 6, 14)
            o.hole(1, 7, 3, 10)
            o.hole(10, 9, 14, 9)
    elif n in ("spyglass", "spyglass_model"):
        a = "copper"
        if n == "spyglass_model":
            for y in range(16):
                for x in range(16):
                    o.dot(x, y, ("copper" if y < 8 else "gold") + ":" + str([2, 4, 3, 1][x % 4]))
            o.R("sky:4", 4, 0, 5, 1)
            o.R("pearl:3", 0, 0, 1, 1)
            return o.im
        o.rod("gold", 2, 13, 10, 5, w=4)
        o.L("gold:5", 2, 12, 8, 6)
        o.poly("copper", 5, 6, 10, 1, 14, 5, 9, 10)
        o.L("copper:4", 7, 6, 10, 3)
        o.L("copper:1", 5, 6, 9, 10, w=2)
        o.ball("pearl", 9, 1, 14, 6)
        o.pts("soul:5", 10, 3, 11, 2, 12, 2)
        o.L("bark:0", 1, 12, 3, 14)
    elif n in ("trial_key", "ominous_trial_key"):
        a = "pearl" if n.startswith("ominous") else "copper"
        o.rod(a, 2, 13, 10, 5, w=3)
        o.pts(a + ":4", 3, 14, 4, 14, 5, 12, 6, 12, 7, 10)
        o.poly(a, 6, 6, 8, 2, 12, 1, 14, 4, 13, 7, 10, 9)
        o.R("coal:1", 8, 4, 12, 6)
        o.dot(9, 5, "soul" if a == "pearl" else "lava:4")
        o.dot(12, 5, "soul" if a == "pearl" else "lava:4")
    else:
        return None
    return o.edge(a + ":0")


def vessel(n):
    o = Sprite()
    a = "glass"
    if n in (
        "potion",
        "potion_overlay",
        "splash_potion",
        "lingering_potion",
        "experience_bottle",
        "honey_bottle",
        "dragon_breath",
        "glass_bottle",
        "ominous_bottle",
    ):
        if n == "potion_overlay":
            o.G("graymap:4", 4, 9, 11, 9, 11, 11, 9, 13, 6, 13, 4, 11)
            o.L("graymap:5", 4, 9, 11, 9)
            o.pts("graymap:2", 10, 12, 7, 13, 8, 13, 9, 13)
            return o.im
        a = "glass" if n != "ominous_bottle" else "navy"
        if n == "splash_potion":
            o.rod(a, 7, 7, 11, 3, w=4)
            o.L("silver:4", 9, 2, 12, 5, w=2)
            o.rod("bark", 11, 1, 13, 3, w=2)
        elif n == "lingering_potion":
            o.box(a, 5, 3, 10, 7)
            o.R("copper:2", 5, 2, 10, 4)
            o.L("gold:4", 5, 3, 10, 3)
            o.pts("potion:3", 2, 3, 13, 5, 4, 1)
        else:
            o.box(a, 6, 3, 9, 7)
            o.box(a, 5, 3, 10, 4)
            if n != "glass_bottle":
                o.box("bark", 6, 1, 9, 3)
                o.L("sand:3", 6, 1, 8, 1)
            if n == "honey_bottle":
                o.box("gold", 5, 4, 10, 5)
        o.poly(a, 6, 6, 9, 6, 12, 9, 12, 12, 10, 14, 5, 14, 3, 12, 3, 9)
        o.G((0, 0, 0, 0), 6, 7, 9, 7, 11, 9, 11, 12, 9, 13, 6, 13, 4, 12, 4, 9)
        if n in ("experience_bottle", "honey_bottle", "dragon_breath", "ominous_bottle"):
            b = {
                "experience_bottle": "lime",
                "honey_bottle": "honey",
                "dragon_breath": "petal",
                "ominous_bottle": "pearl",
            }[n]
            o.G(b, 4, 9, 11, 9, 11, 12, 9, 13, 6, 13, 4, 12)
            o.L(b + ":4", 4, 9, 11, 9)
            o.pts(b + ":2", 6, 13, 7, 13, 8, 13, 9, 13, 10, 12, 11, 11)
            if n == "experience_bottle":
                o.cross(8, 11, "gold:5")
            if n == "dragon_breath":
                o.pts("potion:3", 8, 10, 7, 12, 10, 11)
                o.dot(8, 8, "pink:4")
            if n == "ominous_bottle":
                o.pts("soul:5", 6, 10, 9, 10, 7, 12, 8, 12)
            if n == "honey_bottle":
                o.pts("honey:5", 7, 11, 8, 10, 9, 11)
        o.pts("silver:5", 5, 8, 4, 9, 4, 10, 6, 7, 5, 12, 9, 13)
        if n == "lingering_potion":
            o.pts("potion:4", 4, 6, 11, 7, 13, 11, 2, 12)
        ret = o.edge(a + ":0")
        # Empty glass must leave space for the tint plane in the generated item model.
        o.G((0, 0, 0, 0), 6, 8, 9, 8, 10, 9, 10, 11, 9, 12, 6, 12, 5, 11, 5, 9) if n in (
            "potion",
            "splash_potion",
            "lingering_potion",
            "glass_bottle",
        ) else None
        return ret
    if n in ("spawn_egg", "spawn_egg_overlay", "egg", "turtle_egg", "sniffer_egg"):
        if n == "spawn_egg_overlay":
            for x, y, r in [
                (6, 4, 1),
                (9, 7, 1),
                (5, 10, 1),
                (10, 12, 0),
                (11, 5, 0),
                (8, 10, 0),
                (4, 7, 0),
                (7, 12, 0),
            ]:
                if r:
                    o.E("graymap:4", x - 1, y - 1, x + 1, y + 1)
                else:
                    o.dot(x, y, "graymap:3")
                o.dot(x, y, "graymap:5" if y <= 7 else "graymap:3")
            return o.im
        a = {"egg": "egg", "spawn_egg": "graymap", "turtle_egg": "bone", "sniffer_egg": "red"}[n]
        o.poly(a, 2, 10, 4, 5, 6, 2, 8, 1, 11, 4, 13, 9, 13, 11, 10, 14, 5, 14, 2, 12)
        o.L(a + ":1", 5, 13, 10, 13, 12, 11)
        o.L(a + ":4", 4, 9, 5, 5, 7, 3)
        o.pts(a + ":5", 6, 4, 5, 6, 5, 7)
        if n == "turtle_egg":
            o.pts("turtle:2", 6, 5, 7, 5, 10, 8, 9, 9, 5, 11, 6, 12, 11, 10)
            o.pts("turtle:4", 8, 3, 5, 10, 4, 10)
        if n == "sniffer_egg":
            o.G("turtle:2", 3, 9, 6, 10, 8, 7, 11, 10, 13, 9, 12, 12, 10, 14, 6, 14, 3, 12)
            o.pts("gold:3", 7, 10, 8, 10, 11, 6, 5, 9)
    elif n in (
        "ender_eye",
        "ender_pearl",
        "slime_ball",
        "snowball",
        "fire_charge",
        "heart_of_the_sea",
        "magma_cream",
        "wind_charge",
        "spider_eye",
        "fermented_spider_eye",
    ):
        a = {
            "ender_eye": "turtle",
            "ender_pearl": "pearl",
            "slime_ball": "slime",
            "snowball": "snow",
            "fire_charge": "coal",
            "heart_of_the_sea": "sea",
            "magma_cream": "honey",
            "wind_charge": "sky",
            "spider_eye": "berry",
            "fermented_spider_eye": "coalred",
        }[n]
        o.ball(a, 2, 2, 13, 13)
        o.L(a + ":1", 5, 12, 9, 12, 12, 9)
        o.L(a + ":4", 3, 8, 4, 5, 8, 3)
        if n in ("ender_eye", "spider_eye", "fermented_spider_eye"):
            b = "gold" if n == "ender_eye" else "ruby"
            o.ball(b, 4, 4, 11, 11)
            o.E("coal:0", 6, 4, 9, 11)
            o.L("pearl:2" if b == "gold" else "berry:2", 7, 6, 7, 10)
            if n == "fermented_spider_eye":
                o.pts("mangrove:2", 4, 4, 3, 6, 10, 9, 8, 12)
                o.L("green:2", 10, 4, 12, 7)
        if n == "ender_pearl":
            o.L("diamond:2", 6, 10, 9, 10, 11, 8)
            o.pts("mint:4", 8, 5, 10, 9)
        if n == "slime_ball":
            o.pts("lime:2", 8, 9, 7, 10, 10, 6, 5, 11)
            o.pts("slime:5", 5, 6, 6, 5, 10, 8)
        if n == "snowball":
            o.pts("sky:4", 9, 10, 11, 9, 11, 7)
            o.L("snow:5", 4, 8, 8, 4)
        if n in ("magma_cream", "fire_charge"):
            o.G(
                "slime:3" if n == "magma_cream" else "lava:3",
                2,
                7,
                4,
                7,
                6,
                6,
                8,
                3,
                10,
                5,
                8,
                7,
                6,
                8,
                5,
                11,
                4,
                10,
            )
            o.L("lava:4", 5, 8, 6, 6, 9, 4)
            o.L("lava:2", 12, 5, 10, 8, 8, 9, 7, 12)
        if n == "wind_charge":
            o.L("snow:5", 5, 10, 3, 7, 5, 5, 9, 4, 11, 6, 10, 8, 7, 8, 8, 6, w=2)
            o.L("snow", 2, 9, 5, 12, 10, 12, 13, 9)
        if n == "heart_of_the_sea":
            o.L("water:2", 3, 9, 6, 11, 10, 10, 12, 6)
            o.cross(8, 7, "soul:4", "snow:5")
        o.pts(a + ":5", 4, 6, 5, 5, 6, 4, 5, 6)
    elif n == "ghast_tear":
        o.poly("crystal", 8, 1, 12, 8, 12, 11, 10, 13, 6, 14, 3, 11, 4, 8)
        o.L("snow:5", 5, 10, 7, 5)
        o.L("glass:3", 7, 12, 10, 11, 11, 9)
    elif n in ("redstone", "blaze_powder", "gunpowder", "sugar", "bone_meal", "glowstone_dust"):
        a = {
            "redstone": "redstone",
            "blaze_powder": "lava",
            "gunpowder": "slate",
            "sugar": "snow",
            "bone_meal": "bone",
            "glowstone_dust": "gold",
        }[n]
        o.poly(a, 1, 12, 3, 8, 6, 7, 8, 4, 10, 8, 12, 8, 14, 12, 10, 13, 6, 14)
        o.L(a + ":2", 4, 11, 6, 10, 9, 11, 11, 9)
        o.pts(a + ":5", 3, 10, 5, 9, 7, 7, 8, 6, 9, 9, 4, 12)
        o.pts(a + ":3", 3, 6, 6, 4, 10, 3, 12, 5)
        if n == "blaze_powder":
            o.L("lava:3", 3, 9, 4, 5, 3, 3)
            o.L("lava:4", 8, 10, 11, 7, 10, 4)
            o.pts("gold:5", 6, 8, 9, 11, 6, 6)
        if n == "glowstone_dust":
            o.cross(6, 5, "gold:5")
            o.cross(10, 10, "star:5")
        if n == "bone_meal":
            o.box("bone", 3, 6, 5, 8)
            o.box("bone", 9, 5, 11, 7)
    elif n in ("nether_star", "end_crystal"):
        a = "amethyst"
        if n == "end_crystal":
            o.L("glass:4", 7, 1, 14, 5, 14, 11, 8, 14, 1, 11, 1, 5, 7, 1)
            o.L("glass:2", 1, 5, 8, 8, 14, 5)
            o.L("glass:3", 8, 8, 8, 14)
            o.poly("potion", 4, 6, 8, 3, 12, 7, 10, 11, 5, 10)
            o.cross(8, 7, "pink:5")
        else:
            o.poly("amethyst", 7, 1, 9, 6, 14, 7, 10, 9, 8, 14, 6, 10, 1, 8, 6, 6)
            o.L("crystal:4", 4, 4, 11, 11)
            o.L("crystal:4", 4, 11, 11, 4)
            o.L("silver:5", 8, 3, 8, 12)
            o.L("silver:5", 3, 8, 12, 8)
            o.cross(8, 8, "star:4", "snow:5")
    else:
        return None
    return o.edge(a + ":0")


symbols = {
    "angler": "1a140a1315",
    "archer": "042d16110e",
    "arms_up": "110e04040a",
    "blade": "0102041a0c",
    "brewer": "04040e111f",
    "burn": "040d15110e",
    "danger": "0e150e0a0a",
    "explorer": "040e151b0e",
    "flow": "0e11150618",
    "friend": "0a0e15110e",
    "guster": "001d070c00",
    "heart": "0a1f1f0e04",
    "heartbreak": "0a1b1d0e04",
    "howl": "110b15110e",
    "miner": "1c0e051204",
    "mourner": "0e1115000e",
    "plenty": "040e1b0a04",
    "prize": "1f110e040e",
    "scrape": "03060c1a04",
    "sheaf": "15150e0404",
    "shelter": "040e110a0e",
    "skull": "0e1b1f0e0a",
    "snort": "0e111f151f",
    "bolt": "02061f0c08",
    "coast": "11150a111f",
    "dune": "02051a051f",
    "eye": "000e150e00",
    "host": "110a110a11",
    "raiser": "040e15041f",
    "rib": "110a110a04",
    "sentry": "0e110e0404",
    "shaper": "1f110e040e",
    "silence": "1b0e150e1b",
    "snout": "000e1f150e",
    "spire": "04040e1515",
    "tide": "0415060c11",
    "vex": "11150a040a",
    "ward": "111b0e040a",
    "wayfinder": "04160d040a",
    "wild": "0a15110a04",
    "netherite": "040e150404",
    "flower": "040a150a04",
    "globe": "0e151f150e",
    "creeper": "0011040e0a",
    "mojang": "0f181b191f",
    "piglin": "110e1f150e",
}


def glyph(o, n, c, x=5, y=5):
    code = symbols[n]
    for j in range(5):
        row = int(code[2 * j : 2 * j + 2], 16)
        for i in range(5):
            if row & (16 >> i):
                o.dot(x + i, y + j, c)


def page(n):
    o = Sprite()
    a = "parchment"
    k = n.split("_")[0]
    if n.endswith("_pottery_sherd"):
        a = "clay"
        k = n[:-14]
        o.poly(a, 2, 2, 13, 2, 12, 5, 13, 6, 10, 13, 7, 14, 3, 12, 2, 6, 3, 5)
        o.L(a + ":1", 3, 4, 12, 4)
        o.L(a + ":2", 5, 12, 10, 12)
        o.L(a + ":4", 3, 5, 4, 11)
        glyph(o, k, "sand:4", 5, 6)
    elif n.endswith("_smithing_template"):
        a = "coalred" if n.startswith("netherite") else "slate"
        o.poly(a, 2, 4, 4, 2, 11, 2, 13, 4, 13, 11, 10, 14, 5, 14, 2, 11)
        o.L("brass:3", 3, 5, 5, 3, 10, 3, 12, 5)
        o.L("brass:2", 4, 11, 6, 12, 9, 12, 11, 11)
        o.pts("gold:4", 3, 8, 12, 8, 7, 12)
        glyph(o, k, "diamond:4" if k != "netherite" else "crystal:5", 5, 5)
    elif n.endswith("_banner_pattern"):
        o.poly(a, 3, 1, 11, 1, 12, 3, 12, 12, 10, 14, 2, 14, 4, 11)
        o.box(a, 3, 1, 13, 3)
        o.box(a, 2, 11, 11, 13)
        o.L("bark:1", 3, 3, 11, 3)
        o.L("bark:1", 3, 11, 11, 11)
        glyph(o, k, "leather:0", 5, 5)
    elif n in ("paper", "map", "filled_map", "filled_map_markings", "name_tag"):
        if n == "filled_map_markings":
            o.L("graymap:3", 4, 9, 6, 8, 8, 9, 12, 7)
            o.pts("graymap:4", 4, 7, 10, 5, 11, 9, 7, 6)
            return o.im
        if n == "name_tag":
            o.poly("sand", 1, 10, 9, 3, 13, 3, 13, 7, 5, 14)
            o.dot(11, 5, "wood:0")
            o.L("leather:1", 11, 5, 12, 2, 14, 1)
            o.L("paper:4", 3, 10, 8, 6)
        elif n == "paper":
            o.poly("paper", 2, 6, 10, 2, 14, 9, 5, 13)
            o.L("paper:2", 3, 6, 6, 11, 12, 8)
            o.L("paper:5", 4, 6, 10, 3)
        else:
            o.poly(a, 1, 4, 5, 2, 10, 4, 14, 2, 14, 11, 10, 13, 5, 11, 1, 13)
            o.L("parchment:1", 5, 3, 5, 11)
            o.L("paper:4", 10, 5, 10, 12)
            if n == "filled_map":
                o.L("leaf:2", 2, 6, 4, 5, 7, 7, 8, 6)
                o.L("sky:3", 7, 11, 9, 8, 12, 8, 13, 6)
                o.cross(11, 6, "ruby")
    elif n in ("book", "writable_book", "enchanted_book", "written_book", "knowledge_book"):
        a = {
            "book": "leather",
            "writable_book": "bark",
            "written_book": "ruby",
            "knowledge_book": "turtle",
            "enchanted_book": "purple",
        }[n]
        o.poly(a, 1, 7, 9, 2, 14, 5, 14, 10, 7, 14, 1, 11)
        o.G("paper:3", 3, 8, 7, 10, 13, 6, 13, 9, 7, 13, 3, 10)
        o.L("paper:5", 7, 11, 13, 7)
        o.poly(a, 1, 6, 9, 1, 14, 5, 7, 10)
        o.L(a + ":1", 2, 7, 10, 2)
        o.L(a + ":4", 4, 7, 9, 4)
        o.pts("gold:4", 2, 6, 8, 2, 13, 5, 7, 9)
        if n == "enchanted_book":
            o.cross(8, 5, "gold:4", "diamond:4")
            o.L("rose:2", 7, 10, 9, 13)
        if n == "writable_book":
            o.poly("snow", 6, 9, 9, 4, 14, 1, 12, 5)
            o.L("iron:2", 4, 11, 12, 3)
        if n == "written_book":
            o.ball("gold", 6, 4, 10, 7)
            o.pts("ruby:2", 8, 5, 9, 6)
        if n == "knowledge_book":
            o.L("gold", 5, 6, 8, 4, 9, 6, 7, 7, 5, 6)
    elif n in ("item_frame", "glow_item_frame", "painting"):
        a = "gold" if n.startswith("glow") else "wood"
        o.box(a, 1, 2, 14, 13)
        o.R("leather:1", 3, 4, 12, 11)
        o.R("leather:3", 4, 5, 12, 11)
        if n == "painting":
            o.R("sky", 3, 4, 12, 11)
            o.ball("gold", 5, 5, 7, 7)
            o.G("pine", 3, 9, 5, 7, 8, 9, 10, 6, 12, 8, 12, 11, 3, 11)
            o.L("leaf", 3, 10, 8, 9, 12, 11)
        if n.startswith("glow"):
            o.pts("soul:4", 2, 3, 13, 3, 2, 12, 13, 12)
    else:
        return None
    return o.edge(a + ":0")


def empty(n):
    target = n.split("_slot_")[1]
    if "smithing" in target:
        im = page(
            "netherite_upgrade_smithing_template"
            if "netherite" in target
            else "eye_armor_trim_smithing_template"
        )
    elif target in ["helmet", "chestplate", "leggings", "boots"]:
        im = armor("iron_" + target)
    elif target in ["pickaxe", "axe", "shovel", "sword", "hoe"]:
        im = tool("iron_" + target)
    elif target == "redstone_dust":
        im = vessel("redstone")
    elif target == "shield":
        o = Sprite()
        o.poly("iron", 3, 2, 12, 2, 12, 10, 8, 14, 3, 10)
        o.L("silver:2", 7, 3, 7, 12)
        im = o.edge()
    else:
        im = mineral("iron_ingot" if target == "ingot" else target)
    t = Sprite()
    for x, y in itertools.product(range(16), repeat=2):
        p = im.getpixel((x, y))
        if p[3] > 80:
            l = sum(p[:3]) / 765
            t.dot(x, y, mix("515361", "92989d", l))
    return t.im


def living(n):
    o = Sprite()
    a = "leaf"
    if n.endswith("_seeds") or n == "cocoa_beans":
        a = {
            "wheat": "leaf",
            "melon": "coal",
            "pumpkin": "bone",
            "beetroot": "bark",
            "torchflower": "copper",
            "cocoa": "leather",
        }[n.split("_")[0]]
        for x, y in [(2, 10), (5, 5), (8, 9), (11, 3), (11, 11), (4, 12)]:
            o.poly(a, x - 1, y + 1, x + 1, y - 1, x + 2, y - 1, x + 1, y + 1, x, y + 2)
            o.dot(x, y, a + ":4")
        if a == "copper":
            o.pts("turtle:4", 6, 6, 10, 10, 4, 11, 12, 4)
    elif n in ("sweet_berries", "glow_berries", "nether_wart", "pink_petals"):
        a = {
            "sweet_berries": "ruby",
            "glow_berries": "honey",
            "nether_wart": "coalred",
            "pink_petals": "pink",
        }[n]
        if n != "nether_wart":
            o.L("pine", 5, 12, 8, 6, 10, 2, w=2)
            o.poly("leaf", 4, 2, 7, 3, 8, 6, 5, 5)
            o.poly("leaf", 9, 5, 12, 3, 14, 4, 10, 7)
        for x, y in [(4, 8), (8, 7), (11, 10), (6, 12)]:
            if n == "pink_petals":
                o.cross(x, y, "pink:4", "gold")
                o.pts("pink", x - 1, y + 1, x + 1, y - 1)
            else:
                o.ball(a, x - 2, y - 2, x + 2, y + 2)
                o.dot(x - 1, y - 1, a + ":5")
        if n == "nether_wart":
            o.ball("ruby", 5, 3, 8, 7)
            o.pts("redstone:3", 10, 5, 9, 12)
    elif n in (
        "bamboo",
        "sugar_cane",
        "wheat",
        "kelp",
        "dried_kelp",
        "nether_sprouts",
        "seagrass",
        "mangrove_propagule",
        "pitcher_plant",
        "pitcher_pod",
        "sea_pickle",
    ):
        if n == "bamboo":
            o.rod("leaf", 3, 14, 11, 1, w=3)
            o.L("lime:4", 2, 14, 10, 1)
            for x, y in [(5, 10), (8, 5)]:
                o.L("pine:1", x - 1, y - 1, x + 1, y)
                o.poly("leaf", x, y, x + 4, y - 2, x + 5, y - 1)
        if n == "sugar_cane":
            for x, y, d in [(3, 5, 0), (8, 1, -1), (12, 3, -2)]:
                o.rod("lime", x, y, x + d, 13, w=2)
                o.pts("green:1", x, y + 2, x - 1, y + 2, x + d, 11)
                o.L("leaf:3", x, 8, x - 2, 6)
        if n == "wheat":
            a = "honey"
            for x, y in [(2, 5), (7, 2), (12, 3)]:
                o.L("sand:2", 6, 14, x, y)
                o.L("gold:4", x, y, x, y + 4)
                for j in (0, 2, 4):
                    o.pts("gold:3", x - 1, y + j, x + 1, y + j - 1)
            o.L("sand:4", 3, 11, 7, 10, 10, 11)
            o.L("bark:2", 4, 12, 8, 12)
        if n == "kelp":
            a = "pine"
            o.L("green", 4, 14, 7, 9, 7, 5, 11, 2)
            for x, y, d in [(6, 12, -1), (7, 10, 1), (7, 8, -1), (8, 6, 1), (9, 4, -1)]:
                o.poly(a, x, y, x + 3 * d, y - 1, x + 4 * d, y - 3, x + 2 * d, y - 3)
        if n == "dried_kelp":
            a = "green"
            o.poly(a, 2, 6, 11, 2, 14, 10, 5, 14)
            o.G("pine:1", 3, 7, 10, 3, 13, 10, 6, 13)
            for x, y in [(5, 7), (7, 6), (9, 5)]:
                o.L("green:2", x, y, x + 2, y + 4)
        if n in ("nether_sprouts", "seagrass"):
            a = "warped" if n == "nether_sprouts" else "leaf"
            for x, y in [(2, 5), (6, 1), (11, 3), (13, 7)]:
                o.rod(a, 7, 14, x, 9, x + 1, y, w=2)
                o.pts(a + ":4", x + 1, y, x, y + 2)
        if n == "mangrove_propagule":
            o.rod("green", 7, 13, 8, 4, w=3)
            o.box("leather", 6, 3, 9, 6)
            o.L("leaf:4", 7, 2, 11, 1)
        if n in ("pitcher_plant", "pitcher_pod"):
            o.poly("pine", 7, 14, 2, 12, 2, 8, 6, 10, 7, 12, 13, 7, 12, 12)
            o.poly(("turtle" if n == "pitcher_plant" else "leather"), 5, 5, 11, 5, 10, 11, 7, 13, 5, 9)
            if n == "pitcher_plant":
                o.ball("amethyst", 4, 2, 11, 6)
                o.E("purple:1", 6, 4, 10, 5)
                o.pts("pink:3", 6, 2, 9, 3)
            else:
                o.ball("bark", 4, 5, 10, 10)
                o.L("sand:2", 5, 7, 8, 6)
        if n == "sea_pickle":
            a = "green"
            o.box(a, 5, 5, 10, 13)
            o.ball("lime", 5, 4, 10, 7)
            o.R("mint:5", 7, 3, 8, 5)
            o.pts("pine:2", 7, 8, 8, 9, 6, 11, 9, 12)
    elif n in (
        "leather",
        "rabbit_hide",
        "rabbit_foot",
        "armadillo_scute",
        "turtle_scute",
        "shulker_shell",
        "saddle",
        "bundle",
        "bundle_filled",
    ):
        a = {
            "rabbit_hide": "sand",
            "rabbit_foot": "sand",
            "armadillo_scute": "clay",
            "turtle_scute": "turtle",
            "shulker_shell": "amethyst",
        }.get(n, "leather")
        if n in ("rabbit_hide", "leather"):
            o.poly(
                a,
                1,
                4,
                4,
                2,
                6,
                4,
                10,
                4,
                12,
                2,
                14,
                4,
                11,
                7,
                12,
                10,
                14,
                12,
                11,
                14,
                8,
                12,
                5,
                13,
                2,
                14,
                1,
                11,
                4,
                9,
                4,
                6,
            )
            o.L(a + ":2", 5, 6, 6, 10, 9, 10)
            o.L(a + ":4", 7, 5, 10, 5)
            if n == "rabbit_hide":
                o.ball("bone", 5, 6, 10, 10)
        elif n == "rabbit_foot":
            o.poly(a, 4, 13, 3, 10, 6, 7, 8, 2, 12, 3, 10, 9, 9, 12)
            o.L("brown:2", 7, 5, 10, 6)
            o.pts("paper:4", 4, 10, 6, 11, 8, 11)
        elif n == "saddle":
            o.poly(a, 2, 6, 5, 2, 9, 5, 14, 4, 13, 11, 11, 12, 9, 9, 5, 11, 4, 13, 1, 12)
            o.L(a + ":1", 3, 7, 6, 9, 9, 7, 12, 8)
            o.L("gold:3", 6, 9, 6, 13, 9, 13, 9, 9)
            o.pts("gold:4", 4, 4, 12, 6)
        elif n.startswith("bundle"):
            o.poly(a, 2, 10, 5, 5, 4, 2, 11, 2, 10, 5, 14, 10, 12, 13, 5, 14)
            o.L("gold:3", 4, 6, 11, 6)
            o.L("hide:4", 4, 10, 5, 8)
            o.pts("bark:2", 7, 12, 10, 10)
            if n.endswith("filled"):
                o.ball("diamond", 3, 2, 7, 5)
                o.box("gold", 8, 1, 11, 4)
                o.dot(6, 3, "diamond:5")
        else:
            o.poly(a, 1, 7, 6, 3, 12, 4, 14, 10, 9, 13, 3, 11)
            o.L(a + ":1", 2, 8, 9, 10, 14, 8)
            o.L(a + ":4", 4, 7, 9, 8, 12, 6)
            if n != "shulker_shell":
                o.L(a + ":2", 6, 4, 5, 7, 8, 10, 11, 7, 9, 4)
                o.L(a + ":2", 8, 10, 8, 12)
    elif n in (
        "feather",
        "ink_sac",
        "glow_ink_sac",
        "goat_horn",
        "nautilus_shell",
        "honeycomb",
        "pointed_dripstone",
    ):
        a = {
            "feather": "paper",
            "ink_sac": "slate",
            "glow_ink_sac": "pearl",
            "goat_horn": "stone",
            "nautilus_shell": "bone",
            "honeycomb": "honey",
            "pointed_dripstone": "hide",
        }[n]
        if n == "feather":
            o.poly(a, 3, 12, 5, 6, 11, 1, 14, 1, 13, 5, 10, 6, 12, 6, 8, 10)
            o.L("iron:2", 1, 14, 12, 3)
            o.pts("snow:5", 7, 6, 9, 4, 6, 8)
        if "ink_sac" in n:
            o.ball(a, 4, 2, 13, 11)
            o.rod(a, 6, 9, 3, 13, w=3)
            o.L("bronze:2", 3, 10, 6, 13)
            o.pts(a + ":4", 6, 4, 8, 4, 9, 6, 6, 8)
            if n == "glow_ink_sac":
                o.cross(9, 6, "soul:3", "soul:5")
                o.pts("mint", 4, 3, 12, 9)
        if n == "goat_horn":
            o.poly(a, 1, 12, 6, 8, 8, 4, 7, 1, 12, 3, 14, 7, 11, 11, 6, 13)
            o.L("bone:2", 5, 10, 9, 10, 12, 7)
            o.L("wood:1", 9, 5, 12, 3)
            o.pts("sand:4", 9, 3, 10, 3)
        if n == "nautilus_shell":
            o.ball(a, 2, 2, 13, 13)
            o.L("peach", 4, 10, 4, 6, 7, 4, 11, 5, 12, 9, 8, 12, 6, 10, 6, 7, 9, 7, 9, 9)
            o.pts("clay:3", 5, 3, 10, 3, 12, 6, 3, 8, 8, 9)
        if n == "honeycomb":
            for x, y in [(5, 4), (10, 4), (3, 8), (8, 8), (12, 8), (6, 12), (11, 12)]:
                o.ball(a, x - 2, y - 2, x + 2, y + 1)
                o.dot(x, y, "wood:1")
        if n == "pointed_dripstone":
            o.poly(a, 3, 14, 5, 10, 6, 6, 8, 1, 10, 7, 12, 14)
            o.L("bark:1", 6, 11, 8, 10, 10, 11)
            o.pts("sand:4", 7, 8, 8, 5)
    else:
        return None
    return o.edge(a + ":0")


def misc(n):
    o = Sprite()
    a = "slate"
    if n == "armor_stand":
        a = "wood"
        o.box("stone", 2, 13, 13, 14)
        o.box("wood", 7, 1, 8, 4)
        o.box("wood", 3, 4, 12, 5)
        for x in [5, 9]:
            o.box("wood", x, 6, x + 1, 12)
        o.L("wood:2", 4, 9, 11, 9, w=2)
        o.pts("wood:4", 6, 5, 8, 5, 6, 10)
    elif n in ("barrier", "structure_void"):
        a = "redstone"
        o.E("redstone", 1, 1, 14, 14)
        o.E((0, 0, 0, 0), 3, 3, 12, 12)
        if n == "barrier":
            o.rod(a, 3, 3, 12, 12, w=2)
            o.L("redstone:4", 4, 3, 12, 11)
        if n == "structure_void":
            o.L("redstone:4", 6, 6, 9, 6, 9, 9, 6, 9, 6, 6)
        o.pts("redstone:4", 3, 3, 4, 2, 5, 2)
    elif n == "bell":
        a = "gold"
        o.box("wood", 2, 1, 13, 3)
        o.box("bronze", 6, 3, 9, 6)
        o.poly("gold", 2, 12, 4, 9, 4, 6, 6, 4, 10, 4, 12, 6, 12, 10, 14, 12)
        o.L("gold:1", 4, 10, 12, 10)
        o.L("gold:4", 6, 6, 6, 9)
        o.box("wood", 7, 13, 9, 14)
        o.L("gold:5", 3, 11, 12, 11)
    elif n == "brewing_stand":
        o.box("stone", 2, 12, 13, 13)
        o.box("gold", 7, 2, 8, 12)
        o.L("iron:2", 3, 6, 13, 6, w=2)
        o.L("gold:5", 7, 2, 7, 6)
        for x in (3, 12):
            o.box("glass", x - 1, 8, x + 1, 11)
            o.pts("rose", x, 10, x, 11)
            o.dot(x, 7, "wood:2")
    elif n in ("campfire", "soul_campfire"):
        a = "wood"
        b = "soul" if n.startswith("soul") else "lava"
        o.rod("bark", 2, 9, 12, 13, w=3)
        o.rod("wood", 3, 13, 13, 9, w=3)
        o.poly(b, 3, 8, 4, 4, 6, 6, 8, 1, 11, 6, 12, 4, 13, 9, 10, 11, 5, 10)
        o.G(b + ":4", 5, 9, 8, 5, 9, 8, 11, 8, 10, 10, 7, 10)
        o.pts(b + ":5", 7, 9, 8, 8, 9, 9)
        o.pts("sand:3", 2, 13, 3, 13, 12, 13, 13, 9)
    elif n in ("cauldron", "hopper", "flower_pot"):
        a = "clay" if n == "flower_pot" else "slate"
        if n == "cauldron":
            o.box(a, 2, 5, 13, 13)
            o.hole(5, 12, 10, 14)
            o.L("iron:2", 3, 8, 12, 8)
        elif n == "hopper":
            o.poly(a, 1, 5, 14, 5, 13, 8, 9, 11, 9, 14, 6, 14, 6, 11, 2, 8)
        else:
            o.poly(a, 3, 6, 12, 6, 11, 13, 4, 13)
            o.L("copper:3", 4, 9, 11, 9)
        i = 2 if n == "flower_pot" else 0
        o.box(a, 1 + i, 3, 14 - i, 7)
        o.R(a + ":0", 2 + i, 4, 13 - i, 5)
        o.L(a + ":4", 2 + i, 6, 12 - i, 6)
    elif n in ["lead", "chain", "string"]:
        a = {"chain": "iron", "lead": "hide", "string": "paper"}[n]
        if n == "chain":
            for i in (2, 6, 10):
                o.L("iron:3", i, 13 - i, i + 3, 10 - i, i + 5, 12 - i, i + 2, 15 - i, i, 13 - i, w=2)
                o.dot(i, 13 - i, "iron:5")
            for i in (5, 9):
                o.L("iron:1", i, 14 - i, i + 2, 12 - i)
        else:
            o.E(a + ":3", 3, 2, 13, 12)
            o.E((0, 0, 0, 0), 5, 4, 11, 10)
            o.L(a + ":2", 3, 8, 6, 10, 10, 9, 9, 7, 6, 7, 2, 12, 3, 14, 7, 13)
            o.L(a + ":5", 4, 5, 6, 3, 9, 3)
            if n == "lead":
                o.rod("bark", 5, 10, 7, 12, w=2)
                o.dot(5, 11, "iron:4")
    elif n in ("repeater", "comparator"):
        o.poly("quartz", 1, 8, 9, 5, 14, 8, 14, 10, 7, 14, 1, 11)
        o.L("stone:2", 1, 9, 7, 12, 14, 9)
        o.L("redstone:2", 4, 9, 11, 7)
        for x, y in [(4, 8), (10, 6)] if n == "repeater" else [(4, 9), (8, 6), (12, 8)]:
            o.L("wood:2", x, y, x, y - 3)
            o.R("redstone", x - 1, y - 4, x + 1, y - 3)
            o.dot(x, y - 4, "honey:4")
    elif n.startswith("firework"):
        a = "ruby"
        if "rocket" in n:
            o.L("wood:3", 1, 14, 7, 8, w=2)
            o.poly("paper", 4, 9, 10, 3, 12, 6, 7, 12)
            o.L("redstone", 6, 7, 9, 10, w=2)
            o.poly("redstone", 8, 3, 14, 1, 13, 8)
            o.pts("redstone:4", 10, 3, 11, 3, 12, 2)
            o.pts("ruby:2", 3, 8, 4, 8, 7, 12, 7, 13)
        elif n.endswith("overlay"):
            o.pts("graymap:5", 5, 6, 6, 5, 8, 7, 9, 7, 10, 9, 7, 10, 4, 8, 11, 6)
            return o.im
        else:
            o.ball("slate", 2, 2, 13, 13)
            o.L("iron:3", 4, 10, 6, 12, 10, 12)
            o.pts("silver", 4, 5, 8, 4, 11, 8)
    elif n == "totem_of_undying":
        a = "gold"
        o.poly("gold", 3, 3, 6, 2, 8, 4, 10, 2, 12, 3, 11, 7, 8, 8, 4, 7)
        o.poly(a, 1, 7, 5, 9, 8, 8, 12, 9, 14, 7, 13, 11, 10, 11, 8, 14, 6, 14, 5, 11, 2, 11)
        o.pts("emerald:2", 5, 5, 6, 5, 9, 5, 10, 5)
        o.pts("mint:4", 5, 5, 10, 5)
        o.L("gold:2", 7, 5, 8, 7)
        o.L("gold:5", 4, 3, 6, 3)
        o.cross(7, 10, "turtle:3", "mint:4")
        o.pts("gold:4", 4, 10, 10, 10, 7, 12)
    else:
        return None
    return o.edge(a + ":0")
