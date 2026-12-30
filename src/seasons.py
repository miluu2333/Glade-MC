"""Golden wheat ears, a layered birch canopy, and small upright petals."""

import math
import random

from PIL import Image

from icons import Sprite, rgb, seed
from local import a, base
from models import box, entry
from pbr import jsbytes, png


def wheat_tile(age, variant):
    rng = random.Random(seed(f"grain-{age}-{variant}"))
    colors = (
        "643618 8d4517 a85814 c47213 de8b17 ec9e29 f6b736 ffc95b ffdf89"
        if age == 7
        else "53501f 687023 86902a 9fa434 b4bd43 cac650 e1d664 f2e488 f9edab"
    )
    pal = list(map(rgb, colors.split()))
    o = Sprite()
    for x in range(16):
        foot = rng.randint(0, 2)
        o.L(pal[foot], x, 15, x, rng.randint(8, 12))
    # On each plane some stems bend under the weight of an asymmetric grain head.
    for x in range(16):
        u = max(0, min(15, x + rng.randrange(-2, 3)))
        y = rng.randint(2, 7)
        shade = rng.randrange(1, 4)
        o.L(pal[shade], x, 15, u, y + 2)
        side = 1 if x % 2 else -1
        o.L(pal[shade + 1], x, 12, x + side * 2, 9)
        if x % 2 != variant % 2:
            continue
        o.L(pal[4], u, y + 3, u, y)
        o.pts(pal[5], u + side, y + 2, u - side, y + 1, u, y - 1)
        o.pts(pal[6], u, y + 1, u - side, y, u, y)
        o.dot(u, y - 1, pal[7 if x % 3 else 8])
        if rng.random() < 0.7:
            o.dot(u + side, y - 2, pal[6])
    return o.im


def wheat(d, overlay):
    # Keep the underlying pack's growth rules and lower stages wherever possible.
    variants = {f"age={n}": {"model": f"block/wheat_stage{n}"} for n in range(6)}
    for age in (6, 7):
        choices = []
        for i, h in enumerate((17, 19, 22, 20, 16)):
            name = f"wheat_stage{age}" + ("_" + str(i) if i else "")
            key = f"glade/wheat_{age}_{i}"
            d[base + key + ".png"] = png(wheat_tile(age, i))
            parts = []
            for j, x in enumerate((3.5, 12.5, 4.5, 11.5)):
                height = h - (4 if age == 6 else 0) + ((i + 3 * j) % 5 - 2) * 0.55
                f = [x, -1, 0] if j < 2 else [0, -1, x]
                t = [x, height, 16] if j < 2 else [16, height, x]
                faces = ("east", "west") if j < 2 else ("north", "south")
                uv = {faces[0]: [0, 0, 16, 16], faces[1]: [16, 0, 0, 16]}
                parts.append(box(f, t, "#grain", faces, uv, False))
            d[entry("block/" + name)] = jsbytes(
                {
                    "textures": {"particle": "block/" + key, "grain": "block/" + key},
                    "ambientocclusion": False,
                    "elements": parts,
                }
            )
            choices.append({"model": "block/" + name})
        variants["age=" + str(age)] = choices
    if not overlay:
        d[a + "blockstates/wheat.json"] = jsbytes({"variants": variants})


def canopy(variant):
    """Clusters of two- and three-pixel leaves with a ragged outline on the outer sprays."""
    rng = random.Random(seed(f"canopy-{variant}"))
    colors = list(map(rgb, "782817 9e2d16 b63511 ce4415 e05a12 f16c12 fa8722 ff9d33 ffb641".split()))
    im = Image.new("RGBA", (16, 16))
    p = im.load()
    centers = [(rng.randrange(16), rng.randrange(16), rng.randrange(1, 6)) for _ in range(42)]
    for y in range(16):
        for x in range(16):
            u, v, l = min(centers, key=lambda c: (x - c[0]) ** 2 + (y - c[1]) ** 2)
            radius = math.hypot(x - u, y - v)
            if variant:
                # Empty the middle so the extra planes give volume without dense internal shadows.
                if (x - 7.5) ** 2 + (y - 7.5) ** 2 < 14 or radius > 1.6 or rng.random() < 0.18:
                    continue
                if (x in (0, 15) or y in (0, 15)) and rng.random() < 0.64:
                    continue
            elif radius > 2.35 and rng.random() < 0.86:
                continue
            level = l + int(y <= v) - int(y > v + 1) + int(x < u) + int(bool(variant))
            p[x, y] = (*colors[min(8, max(0, level))], 255)
    return im


def birch(d, overlay):
    for i, tex in enumerate(("birch_leaves", "birch_leaves_bushy", "birch_leaves_bushy1")):
        # Only replace the orange biome set in Stay True. Blossom and green variants remain selectable.
        prefix = a + "optifine/ctm/leaves/birch_leaves/orange/" if overlay else base
        d[prefix + tex + ".png"] = png(canopy(i))
    if overlay:
        return
    variants = []
    for i in range(2):
        key = "block/birch_leaves" + ("_amber" if i else "")
        textures = {
            "all": "block/birch_leaves",
            "particle": "#all",
            "outer": "block/birch_leaves_bushy" + ("1" if i else ""),
        }
        parts = [box([0, 0, 0], [16, 16, 16], "#all", cull=True)]
        for yaw in (45, -45):
            parts.append(
                box(
                    [-6, -4, 8],
                    [22, 20, 8],
                    "#outer",
                    ["north", "south"],
                    [0, 0, 16, 16],
                    False,
                    rot={"angle": yaw, "origin": [8, 8, 8], "axis": "y"},
                )
            )
        d[entry(key)] = jsbytes({"parent": "block/block", "textures": textures, "elements": parts})
        variants.append({"model": key})
    d[a + "blockstates/birch_leaves.json"] = jsbytes({"variants": {"": variants}})
    d[entry("item/birch_leaves")] = jsbytes({"parent": "block/birch_leaves"})


def petals(d):
    # Four subpatches preserve the vanilla placement order and all 16 facing/amount states.
    for i, (x, z) in enumerate(((4, 4), (4, 12), (12, 12), (12, 4)), 1):
        o = Sprite()
        for j, (cx, y) in enumerate(((3, 7), (8, 3), (12, 8))):
            y += (i + j) % 3 - 1
            o.L("#649730", cx, 15, cx, y + 1)
            o.L("#85b441", cx, 13, cx + 2, 11)
            o.L("#4c802e", cx, 12, cx - 2, 10)
            o.R("#de7298", cx - 1, y, cx + 1, y + 2)
            o.R("#ffa6c4", cx - 2, y - 1, cx + 2, y + 1)
            o.pts("#fff0ec", cx - 1, y - 2, cx, y - 2, cx + 1, y - 2, cx + 2, y - 1)
            o.pts("#ffbfd7", cx, y + 2, cx - 2, y + 1, cx + 1, y - 1)
            o.dot(cx, y, "#ffe37d")
        key = "glade/petal_spray_" + str(i)
        d[base + key + ".png"] = png(o.im)
        elements = []
        for angle in (-45, 45):
            rot = {"origin": [x, 0, z], "axis": "y", "angle": angle}
            elements.append(
                box(
                    [x - 5, 0, z],
                    [x + 5, 7 + i % 3, z],
                    "#spray",
                    ["north", "south"],
                    {"north": [0, 0, 16, 16], "south": [16, 0, 0, 16]},
                    False,
                    rot=rot,
                )
            )
        d[entry(f"block/pink_petals_{i}")] = jsbytes(
            {
                "ambientocclusion": False,
                "textures": {"particle": "block/pink_petals", "spray": "block/" + key},
                "elements": elements,
            }
        )


def seasons(d, overlay):
    wheat(d, overlay)
    birch(d, overlay)
    petals(d)
