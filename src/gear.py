import math
import random

from PIL import Image

from icons import Sprite, col, mix, seed
from local import base, sets, ts
from pbr import png


def armor_plate(k, layer):
    a = k if k != "leather" else "graymap"
    w = Image.new("RGBA", (64, 32))
    p = w.load()
    overlay = Image.new("RGBA", (64, 32))
    q = overlay.load()
    accent = {
        "iron": "brass",
        "gold": "copper",
        "diamond": "diamond",
        "netherite": "amethyst",
        "turtle": "mint",
        "leather": "brass",
        "chainmail": "iron",
    }[k]
    r = random.Random(seed(k))
    chain = k == "chainmail"

    def color(u, v, l, m=None):
        if not 0 <= u < 64 or not 0 <= v < 32:
            return
        if m and k == "leather":
            q[u, v] = (*col(m, l), 255)
        else:
            p[u, v] = (*col(m or a, l), 255)

    def mat(x, y, x2, y2, strength=3):
        for u in range(x, x2):
            for v in range(y, y2):
                if not chain or (u + v) % 2 == 0:
                    color(
                        u,
                        v,
                        r.choice([strength - 1, strength, strength, strength, strength, strength]),
                        None,
                    )

    def roundbody(x, y, width, height, side_end):
        for u in range(width):
            for v in range(height):
                left = 0
                for edge in side_end:
                    if edge > u:
                        break
                    left = edge
                right = next((t for t in side_end if t > u), width)
                off = u - left
                end = right - u - 1
                level = 4 if off == 0 or v == 0 else 2 if end == 0 or v == height - 1 else 3
                if off == 0 and v == 0:
                    level = 5
                if off == 1 and v > 0 and v <= height // 3:
                    level = 4
                if v == height - 1:
                    level = 1
                if not chain and r.random() < 0.063:
                    level = max(2, level - 1)
                if chain and v > 0 and v < height - 1 and (u + v) % 2 == 0:
                    continue
                color(x + u, y + v, level)

    if layer == 1:
        mat(8, 0, 24, 8)
        roundbody(0, 8, 32, 8, [8, 16, 24, 32])
        for u in range(32):
            color(u, 8, 4)
            color(u, 10, 2)
            if u in [0, 7, 16, 23]:
                color(u, 12, 4, accent)
            if u in [1, 6, 17, 22]:
                color(u, 13, 2)
        for v in range(11, 16):
            for u in range(9, 15):
                p[u, v] = (0, 0, 0, 0)
        for x in [8, 15]:
            color(x, 9, 4)
            color(x, 11, 3)
            color(x, 12, 2)
            color(x, 13, 4)
            p[x, 15] = (0, 0, 0, 0)
        for x in [11, 12]:
            color(x, 8, 2)
            color(x, 9, 4, accent)
            color(x, 10, 3, accent)
        if k == "netherite":
            for x in [1, 6, 17, 22]:
                color(x, 9, 3, accent)
                color(x, 10, 2, accent)
        if k == "turtle":
            return w, overlay
        # Torso, shoulder guards, bracers, boots and soles.
        mat(20, 16, 36, 20)
        roundbody(16, 20, 24, 11, [4, 12, 16, 24])
        for u in range(16, 40):
            if not chain or u % 2:
                color(u, 28, 1)
            color(u, 29, 2)
            color(u, 30, 1)
        for i in range(8):
            u = 20 + i
            row = 23 + min(i, 7 - i) // 2
            color(u, row, 1 if i in (0, 7) else 2)
            color(u, row - 1, 4)
            if not chain:
                color(u, 26, 2)
                color(u, 27, 3)
        for i in [23, 24]:
            color(i, 20, 1)
            color(i, 21, 2)
            color(i, 24, 3, accent)
            color(i, 29, 4, accent)
        for i in (21, 26, 33, 38):
            color(i, 21, 4, accent)
        mat(44, 16, 52, 20)
        roundbody(40, 20, 16, 5, [4, 8, 12, 16])
        for i in range(40, 56):
            color(i, 20, 4)
            color(i, 23, 2)
            color(i, 24, 1)
            color(i, 27, 3)
            color(i, 28, 1)
            if i % 4 == 1:
                color(i, 23, 4, accent)
        roundbody(0, 26, 16, 6, [4, 8, 12, 16])
        mat(8, 16, 12, 20, 2)
        for i in range(16):
            color(i, 26, 3)
            color(i, 27, 2)
            color(i, 31, 1)
            if i % 4 in (1, 2):
                color(i, 29, 4)
        color(5, 27, 4, accent)
    else:
        mat(20, 16, 36, 20)
        roundbody(16, 28, 24, 4, [4, 12, 16, 24])
        mat(4, 16, 12, 20)
        roundbody(0, 20, 16, 12, [4, 8, 12, 16])
        for i in range(16):
            color(i, 20, 2)
            color(i, 24, 2)
            color(i, 27, 1)
            if i % 4 in (1, 2):
                color(i, 25, 4)
                color(i, 26, 3)
        for x in (1, 2, 9, 10):
            color(x, 21, 4, accent)
    return w, overlay


def shield(simple):
    o = Sprite(64)
    for v in range(23):
        for u in range(26):
            x = (u - 1) % 13
            l = 3
            if x in (2, 5, 8, 11):
                l = 2
            if x in (0, 3, 7) and v % 6 < 4:
                l = 4
            if x in (4, 10) and v % 5 == 2:
                l = 2
            o.dot(u, v, ("wood" if simple else "bone") + ":" + str(l))
    for off in (1, 14):
        for v in range(1, 23):
            for u in range(12):
                if v in (1, 22) or u in (0, 11):
                    o.dot(off + u, v, ("iron:4" if v == 1 or u == 0 else "iron:2"))
                elif simple:
                    if v in (4, 18):
                        o.dot(off + u, v, "bark:1")
                    if u in (1, 10) and v in (3, 19):
                        o.dot(off + u, v, "gold:4")
        if simple:
            for y in range(6, 17):
                xw = round((5 - abs(y - 11)) * 0.75)
                o.L("iron:2", off + 5 - xw, y, off + 6 + xw, y)
            o.R("iron:4", off + 4, 9, off + 7, 12)
            o.R("brass:4", off + 5, 10, off + 6, 11)
            o.pts("silver:5", off + 4, 9, off + 5, 9)
    o.box("leather", 26, 0, 41, 11)
    return o.im


def filigree(im, k, layer):
    if k in ("chainmail", "leather", "turtle"):
        return im
    # A two-pixel turned hem, narrow chased lines and an enamel pin. Retain the original face opening.
    im = im.resize((128, 64), Image.Resampling.NEAREST)
    p = im.load()
    gem = {"iron": "brass", "gold": "emerald", "diamond": "gold", "netherite": "amethyst"}[k]

    def point(x, y, index, metal=None):
        if p[x, y][3] > 0:
            p[x, y] = (*col(metal or k, index), 255)

    for y in range(1, 63):
        for x in range(1, 127):
            if p[x, y][3] == 0:
                continue
            v = p[x, y][:3]
            lu = sum(v)
            a, b = p[x - 1, y], p[x, y - 1]
            if (a[3] and lu - sum(a[:3]) > 100) or (b[3] and lu - sum(b[:3]) > 101):
                p[x, y] = (*mix(v, "fff6d4", 0.14), 255)
            elif p[x, y + 1][3] and lu - sum(p[x, y + 1][:3]) > 160:
                p[x, y] = (*mix(v, "130f24", 0.12), 255)
    if layer == 1:
        for i in range(8):
            for x in (40 + i, 55 - i):
                y = 45 + int(i * 0.61)
                point(x, y + 1, 1)
                point(x, y, 4)
                point(x, y - 1, 3)
                point(x, 54 + i // 4, 2)
                point(x, 53 + i // 4, 4 if i in (1, 2) else 3)
                if i in (1, 6):
                    point(x, 54 + i // 4, 4, gem)
            for x in (16 + i, 31 - i):
                point(x, 19 - i // 5, 4)
                point(x, 20 - i // 5, 2)
                if i in (1, 6, 7):
                    point(x, 17, 4, gem)
        for u in (47, 48):
            for v in range(46, 52):
                point(u, v, 4 if v < 49 else 2, gem)
            for side in [-1, 1]:
                point(u + side, 48, 4, gem)
                point(u + side, 49, 3, gem)
            point(u, 47, 5)
            point(u, 16, 5, gem)
            point(u, 18, 4, gem)
        for j in range(4):
            for i in range(8):
                u = j * 8 + i
                point(u + 80, 46, 3, gem if i in (1, 6) else None)
                point(u + 80, 47, 1)
                point(u + 80, 48, 3)
                point(u, 54, 2)
                point(u, 55, 3, gem if i == 2 else None)
    elif layer == 2:
        for j in range(4):
            for i in range(8):
                u = j * 8 + i
                y = 50 + int(min(i, 7 - i) * 0.55)
                point(u, y, 4)
                point(u, y + 1, 2)
                point(u, 44, 2 if i > 0 else 4)
                if i == 1 or i == 6:
                    point(u, 45, 3, gem)
        for u in range(32, 80):
            point(u, 57, 1)
            point(u, 59, 2)
            if u % 8 == 2:
                point(u, 58, 4, gem)
    return im


def materials(d):
    for k in ["chainmail", "iron", "diamond", "netherite", "gold", "leather", "turtle"]:
        for ly in (1, 2):
            if k == "turtle" and ly == 2:
                continue
            im, other = armor_plate(k, ly)
            t = ts + "models/armor/" + k + "_layer_" + str(ly)
            d[t + ".png"] = png(filigree(im, k, ly))
            if k == "leather":
                d[t + "_overlay.png"] = png(other)
    for i in (True, False):
        d[ts + "entity/shield_base" + ("_nopattern" if i else "") + ".png"] = png(shield(i))
    # Geometric flecks in construction materials, never flatten the existing multi-variant wood and stone.
    earth = {
        "white": "d6b29f",
        "orange": "b16138",
        "magenta": "aa5f79",
        "light_blue": "776d8e",
        "yellow": "be882e",
        "lime": "747a39",
        "pink": "b65f5a",
        "gray": "4a3c3a",
        "light_gray": "987664",
        "cyan": "586361",
        "purple": "794563",
        "blue": "52446b",
        "brown": "58392a",
        "green": "50572d",
        "red": "a74434",
        "black": "352222",
    }
    strong = {
        "white": "e1e5e4",
        "orange": "e27622",
        "magenta": "af39a4",
        "light_blue": "3094cc",
        "yellow": "efbc26",
        "lime": "66b71e",
        "pink": "dd7ba4",
        "gray": "393f46",
        "light_gray": "858583",
        "cyan": "1c7986",
        "purple": "7132ad",
        "blue": "303992",
        "brown": "69432c",
        "green": "4b6024",
        "red": "a23130",
        "black": "161723",
    }
    for mat, palette in [("terracotta", earth), ("concrete", strong)]:
        for color, hex0 in palette.items():
            name = base + color + "_" + mat + ".png"
            if name in sets[0]:
                continue
            r = random.Random(seed(name))
            im = Image.new("RGBA", (16, 16))
            px = im.load()
            for i in range(16):
                for j in range(16):
                    t = (
                        r.uniform(-0.032, 0.026) + 0.012 * math.sin((i + 2 * j) * math.pi * 0.25)
                        if mat == "terracotta"
                        else r.uniform(-0.018, 0.014)
                    )
                    px[i, j] = (*mix(hex0, "100f24" if t < 0 else "ffebd6", abs(t)), 255)
            d[name] = png(im)
    for metal, n in [
        ("iron", "iron_block"),
        ("copper", "copper_block"),
        ("netherite", "netherite_block"),
    ]:
        if base + n + ".png" in sets[0]:
            continue
        o = Sprite()
        o.box(metal, 0, 0, 15, 15)
        rng = random.Random(seed(n))
        for x, y in __import__("itertools").product(range(1, 15), repeat=2):
            t = (math.sin((x + y) * 0.65) + math.sin((x + y) * 0.27)) * 0.14 + rng.uniform(-0.06, 0.075)
            o.dot(x, y, mix(col(metal, 3), col(metal, 4 if t > 0 else 1), abs(t)))
        o.L(metal + ":4", 1, 14, 1, 1, 14, 1)
        o.L(metal + ":2", 2, 14, 14, 14, 14, 2)
        if metal != "iron":
            for x in [2, 13]:
                for y in [2, 13]:
                    o.dot(x, y, metal + ":2")
                    o.dot(x, y - 1, metal + ":4")
        d[base + n + ".png"] = png(o.im)
