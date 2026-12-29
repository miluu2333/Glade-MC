"""Original cloth, decorative bindings and hardware in the engine's standard UV layout."""

import math
import random

from PIL import Image

from icons import mix, rgb, seed
from local import ts
from pbr import png

colors = {
    "white": "e9e8dc",
    "orange": "f28b25",
    "magenta": "bb51aa",
    "light_blue": "54bcdc",
    "yellow": "f6c635",
    "lime": "84bb35",
    "pink": "f39ab1",
    "gray": "525667",
    "light_gray": "a7a6a8",
    "cyan": "249498",
    "purple": "8a4ec3",
    "blue": "4254a1",
    "brown": "925731",
    "green": "607e35",
    "red": "c2453e",
    "black": "302b39",
}


def shade(color, d):
    return mix(color, "fff1d4" if d > 0 else "191126", min(1, abs(d)))


def bed(key):
    c = colors[key]
    im = Image.new("RGBA", (64, 64))
    pix = im.load()
    r = random.Random(seed(key))

    def put(x, y, v):
        pix[x, y] = (*v, 255)

    for j in range(2):
        # Six texels of depth on each side of the two mattress sections.
        for u in range(44):
            for v in range(22):
                x = u - 6
                y = v - 6 + j * 16
                base0 = c
                f = r.uniform(-0.037, 0.031)
                trim = False
                if u >= 28:
                    base0 = "855239"
                    f += 0.18 if u % 4 == 0 else -0.05
                elif x < 0 or x >= 16:
                    margin = x + 6 if x < 0 else 21 - x
                    if margin < 2:
                        base0 = "74452f"
                        f += 0.16 if margin == 1 else -0.17
                    else:
                        f += -0.28 if margin == 2 else 0.06 if margin == 5 else -0.09
                elif v < 6:
                    if v < 2:
                        base0 = "845034"
                        f += -0.23 if v == 0 else 0.09
                    else:
                        f += -0.14
                else:
                    if x == 0 or y == 0:
                        f += 0.09
                    if x == 15 or y == 31:
                        f -= 0.22
                    if 1 <= x <= 14 and 1 <= y <= 6:
                        base0 = "fdf4e0"
                        f += -0.19 if y == 6 or x == 14 else -0.06 if y == 1 or x == 1 else 0
                        if (x, y) in [(2, 2), (3, 3), (12, 4), (13, 5), (11, 5), (2, 5)]:
                            f -= 0.12
                    elif y >= 10 and y <= 25:
                        z = abs(2 * x - 15) + abs(2 * y - 35)
                        if z in (10, 14):
                            f += 0.21
                        if z <= 8 and (abs(2 * x - 15) <= 1 or abs(2 * y - 35) <= 1 or z < 5):
                            trim = True
                if u < 28 and (y in (8, 26) or (y in (9, 25) and x % 3 == 0)):
                    trim = True
                if u < 28 and y in (7, 27):
                    f -= 0.21
                q = shade(base0, f)
                if trim:
                    q = mix(c, "fff1ae" if key != "white" else "68a297", 0.76)
                put(u, v + 22 * j, q)
    for y in range(24):
        for x in range(50, 62):
            put(x, y, shade("95623b", (0.13, -0.06, -0.25)[x % 3] - y % 6 * 0.03))
    return im


def shell(key):
    c = colors.get(key, "a26392")
    im = Image.new("RGBA", (64, 64))
    pix = im.load()
    r = random.Random(seed("case" + key))

    def put(x, y, v):
        pix[x, y] = (*v, 255)

    for tile, oy in [(0, 0), (1, 28)]:
        for x, y in product_xy(32, 16):
            a = x % 16
            b = y
            dist = min(a, 15 - a, b, 15 - b)
            f = r.uniform(-0.05, 0.04) + (-0.23 if x >= 16 and not tile else 0)
            if dist == 0:
                f += -0.16 if a > 13 or b > 13 else 0.09
            if dist == 1:
                f += 0.19 if a < 2 or b < 2 else -0.06
            if dist in (2, 3):
                f -= 0.17
            z = abs(2 * a - 15) + abs(2 * b - 15)
            if z == 10:
                f += 0.24
            if z == 12:
                f -= 0.31
            if z < 7:
                f += 0.18
            q = shade(c, f)
            if z <= 4 or (dist == 2 and a in (2, 13) and b in (2, 13)):
                q = mix(c, "ffe0a6", 0.68)
            put(x + 16, y + oy, q)
        for x, y in product_xy(64, 12 if not tile else 8):
            a = x % 16
            t = abs(2 * a - 15)
            f = r.uniform(-0.04, 0.04) + (0.18 if a <= 1 else -0.19 if a >= 14 else 0)
            if not tile:
                if y == 0:
                    f += 0.25
                elif y == 1:
                    f += 0.08
                elif y == 2:
                    f -= 0.17
                elif y >= 7 and t < 8:
                    continue
                elif y >= 6:
                    f -= 0.20
                if y == 6 and t < 8:
                    f -= 0.34
            else:
                if y < 4 and t >= 8:
                    continue
                if y < 4:
                    f -= 0.13 if y == 0 or t == 7 else 0
                if y >= 6:
                    f += 0.11 if y == 6 else -0.35
                if y == 4 and t >= 8:
                    f -= 0.44
            q = shade(c, f)
            if (t == 11 and y == 4 and not tile) or (t <= 1 and y == 1 and tile):
                q = mix(c, "fff09e", 0.81)
            put(x, oy + 16 + y, q)
    # The live mob and container share a material sheet. Its inner head keeps a separate neutral face.
    for x, y in product_xy(24, 12):
        if y < 6 and (x < 6 or x >= 18):
            continue
        q = shade("e7c788", r.uniform(-0.07, 0.03) - (0.16 if x % 6 in (0, 5) else 0))
        if y == 9 and x in (7, 10):
            q = rgb("412845")
        put(x, 52 + y, q)
    return im


def product_xy(w, h):
    for y in range(h):
        for x in range(w):
            yield x, y


def banner():
    im = Image.new("RGBA", (64, 64))
    p = im.load()
    for x, y in product_xy(42, 41):
        t = (x - 1) % 21
        v = 246 + round(6 * math.sin(t * 0.67)) - ((x + y) % 2) * 4
        if y in (0, 40) or t in (0, 19, 20):
            v = 185
        if y in (2, 37) or t in (1, 18):
            v = 219
        if t % 3 == 1 and y in (3, 38):
            v = 193
        p[x, y] = (v, v, v, 255)
    return im


def textiles(d, c):
    for key in colors:
        d[ts + "entity/bed/" + key + ".png"] = png(bed(key))
        c[key + "_bed"] = "星纹床品"
        c[key + "_banner"] = "染色旗面织纹"
    for key in [""] + list(colors):
        d[ts + "entity/shulker/shulker" + ("_" + key if key else "") + ".png"] = png(shell(key))
        c[(key + "_" if key else "") + "shulker_box"] = "潜影盒外壳与锁饰"
    d[ts + "entity/banner/base.png"] = png(banner())
