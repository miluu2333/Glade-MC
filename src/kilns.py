"""Original furnace and blast-furnace faces for the cut-outs in blocks.furnace."""

import math
import random

from PIL import Image

from icons import Sprite, seed
from local import base
from pbr import jsbytes, png


def masonry(blast):
    rng = random.Random(seed("kiln" + str(blast)))
    o = Sprite()
    for y in range(16):
        for x in range(16):
            yv = rng.choice((0, 1, 1, 2, 2, 2, 3)) + (1 if y in (1, 9) else 0)
            o.dot(x, y, ("#736e6d", "#848181", "#92908d", "#9f9d99", "#acaaa4")[yv])
    o.L("#706d6c", 0, 15, 15, 15, 15, 0)
    o.L("#b8b4ab", 0, 14, 0, 0, 14, 0)
    if blast:
        o.R("#74706d", 1, 1, 14, 14)
        o.R("#868480", 2, 2, 13, 13)
        o.R("#615e60", 4, 4, 11, 4)
        o.R("#a6a5a1", 3, 6, 12, 12)
        for x in (1, 13):
            for y in (1, 13):
                o.R("#c2c2bc", x, y, x + 1, y + 1)
                o.dot(x, y, "#e1dfd5")
        o.R("#383335", 4, 7, 11, 11)
    else:
        o.L("#615e5c", 0, 8, 15, 8)
        o.L("#bcb8b1", 1, 9, 14, 9)
        for y in (4, 11):
            o.R("#605c58", 4, y - 1, 11, y - 1)
            o.R("#282328", 3, y, 12, 6 if y == 4 else 14)
        o.L("#443e3c", 5, 6, 10, 6)
    return o.im


def fired(base_image, blast, step):
    im = base_image.copy()
    px = im.load()
    if blast:
        # The four raised iron bars in front stay cold. Only the channels pulse.
        colors = ["#cc4921", "#ee6122", "#ff872c", "#ffaf4a", "#ffcf70", "#ffe39d"]
        for x in range(4, 12):
            for y in range(7, 12):
                k = 3.3 - abs(y - 9.6) * 0.85 + 1.45 * math.sin((step + x % 2) * math.pi / 4)
                px[x, y] = tuple(bytes.fromhex(colors[max(0, min(5, round(k)))][1:])) + (255,)
    else:
        colors = ("63271a", "be3919", "ef541a", "ff8c22", "ffc02d", "ffdc65", "fff5b3")
        for x in range(3, 13):
            for y in range(11, 15):
                u = step * math.pi / 4
                peak = 1.35 * math.cos(u + 1.7 * x) + 0.55 * math.sin(2 * u + x)
                value = (y - 11) * 1.25 + peak + 1.25 - 0.4 * max(0, abs(x - 7.5) - 2)
                px[x, y] = (*bytes.fromhex(colors[max(0, min(6, round(value)))]), 255)
    return im


def kilns(d):
    for blast in (False, True):
        key = base + ("blast_" if blast else "") + "furnace_front"
        face = masonry(blast)
        d[key + ".png"] = png(face)
        frames = Image.new("RGBA", (16, 16 * 8))
        for step in range(8):
            frames.paste(fired(face, blast, step), (0, 16 * step))
        d[key + "_on.png"] = png(frames)
        d[key + "_on.png.mcmeta"] = jsbytes({"animation": {"frametime": 3 if blast else 2}})
