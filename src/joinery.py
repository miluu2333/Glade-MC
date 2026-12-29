"""Panelled cases, patinated clasp, inlaid pot and marine heart. Only standard UV rectangles are shared."""

import math
import random

from PIL import Image

from icons import mix, rgb, seed
from local import ts
from pbr import jsbytes, png
from textiles import product_xy, shade


def chest(which, side="", pulse=0):
    r = random.Random(seed(which + "side" + side))
    end = which == "ender"
    trapped = which == "trapped"
    w = 14 if not side else 15
    im = Image.new("RGBA", (64, 64))
    p = im.load()
    c = "3e5767" if end else "a85a36" if trapped else "b4783f"
    frame = "202439" if end else "422537" if trapped else "4a302a"
    stud = "eab856" if not end else "7fe1da"
    strap = "854ca2" if end else "b22b34" if trapped else "8a5636"

    def put(x, y, val):
        p[x, y] = (*rgb(val), 255)

    def panel(x, y, u, v, part):
        for i, j in product_xy(u, v):
            dl = min(i, u - 1 - i)
            dt = min(j, v - 1 - j)
            val = c
            t = r.uniform(-0.063, 0.061) + math.sin(i * 0.87 + j * 2.51) * 0.028
            if j % 4 == 0:
                t -= 0.14
            if j % 4 == 1:
                t += 0.075
            if dl == 0 or dt == 0:
                val = frame
            elif dl in (1, 2):
                val = strap
                t += 0.17 if dl == 1 else -0.07
                if dt == 1 and dl == 1:
                    val = stud
            elif dt == 1:
                t += 0.115 if j < 3 else -0.14
            if part == "lid" and dt == 1 and dl > 2 and trapped:
                val = "e34d35"
            if part == "top" and dl > 3 and dt > 2:
                d = abs(i * 2 - u + 1) + abs(j * 2 - v + 1)
                if d == 6:
                    val = strap
                if d <= 4 and min(abs(i * 2 - u + 1), abs(j * 2 - v + 1)) <= 1:
                    val = stud
            if part == "body" and dl > 2 and dt > 1 and end:
                d = abs(i * 2 - u + 1) + abs(j * 2 - v + 1)
                if d <= 8:
                    val = "191a35"
                if d == 6:
                    val = mix("167e84", "8dffe0", pulse)
                if d <= 2:
                    val = mix("678be8", "d9fbff", pulse)
            put(x + i, y + j, shade(val, t))

    for j in (0, 19):
        panel(14, j, w, 14, "top")
        panel(14 + w, j, w, 14, "floor")
    for j, h, q in [(14, 5, "lid"), (33, 10, "body")]:
        for x, u in [(0, 14), (14, w), (14 + w, 14), (28 + w, w)]:
            panel(x, j, u, h, q)
    for x, y in product_xy(6, 5):
        put(
            x,
            y,
            shade(
                "e6b65a" if end or not trapped else "c6bcc4",
                [0.38, 0.17, 0.04, -0.18, -0.35][y] - (0.24 if x in [0, 3] else 0),
            ),
        )
    for x in [1, 4]:
        put(x, 2, "532939" if not trapped else "f33729")
    return im


def conduit():
    im = Image.new("RGBA", (32, 16))
    p = im.load()
    for x, y in product_xy(32, 16):
        a, b = x % 8, y % 8
        if y < 8 and x // 8 in (0, 3):
            continue
        v = min(a, 7 - a, b, 7 - b)
        mat = ["476977", "83b8ae", "f9c87c", "51e9d7"][v]
        if a in (0, 7) and b in (0, 7):
            mat = "c99167"
        if v == 1 and ((a + b) % 3 == 1):
            mat = "52898e"
        if b < 3 and a < 4:
            mat = shade(mat, 0.28)
        p[x, y] = (*rgb(mat), 255)
    return im


def pot():
    im = Image.new("RGBA", (16, 16))
    p = im.load()
    for x, y in product_xy(16, 16):
        mat = "ab513b"
        if y in (1, 14):
            mat = "7b362e"
        if y in (2, 13):
            mat = "e08f56"
        if y in (3, 12):
            mat = "8a4031"
        u, v = abs(2 * x - 15), abs(2 * y - 15)
        if u + v in (6, 10):
            mat = "ce7440"
        if u + v == 8:
            mat = "f0c278"
        if u + v <= 4:
            mat = "734039"
        p[x, y] = (*shade(mat, 0.07 * math.sin(x * 0.737 + y * 1.1) - 0.02 * x / 16), 255)
    return im


def joinery(d, c):
    for kind in ["normal", "trapped"]:
        for side in ("", "_left", "_right"):
            d[ts + "entity/chest/" + kind + side + ".png"] = png(chest(kind, side))
    t = ts + "entity/chest/ender.png"
    im = Image.new("RGBA", (64, 384))
    for i, f in enumerate((0.05, 0.16, 0.35, 0.65, 0.95, 0.5)):
        im.paste(chest("ender", pulse=f), (0, 64 * i))
    d[t] = png(im)
    d[t + ".mcmeta"] = jsbytes(
        {"animation": {"frametime": 5, "frames": [{"index": 0, "time": 38}, 1, 2, 3, 4, 5, 2, 1]}}
    )
    d[ts + "entity/conduit/base.png"] = png(conduit())
    d[ts + "entity/decorated_pot/decorated_pot_side.png"] = png(pot())
    for n, word in {
        "chest": "黄铜锁扣木箱",
        "trapped_chest": "红边陷阱箱",
        "ender_chest": "脉动纹末影箱",
        "decorated_pot": "釉彩陶罐侧面",
        "conduit": "海晶核心",
        "shield": "盾面与握柄",
    }.items():
        c[n] = word
    for n in c:
        if c[n] == "特殊渲染与材质":
            c[n] = "生物头颅保留外观"
