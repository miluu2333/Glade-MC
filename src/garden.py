"""Small solids projected onto existing texture regions, plus procedural cut crystals."""

from functools import lru_cache

from atelier import custom
from local import base, img
from models import box, pose


@lru_cache(maxsize=None)
def sample(key, region):
    """Find an opaque rectangle in a known part of a 16x16 sprite."""
    im = img(base + key + ".png")
    x0, y0, x1, y1 = region
    candidates = []
    for top in range(y0, y1):
        free = [True] * (x1 - x0)
        for bottom in range(top, y1):
            length = 0
            for x in range(x0, x1):
                free[x - x0] &= im.getpixel((x, bottom))[3] > 240
                length = length + 1 if free[x - x0] else 0
                if length:
                    candidates.append(
                        ((bottom + 1 - top) * length, (x + 1 - length, top, x + 1, bottom + 1))
                    )
    if not candidates:
        raise ValueError((key, region))
    return max(candidates)[1]


def fungi(d):
    for key, h, w, v, top in (
        ("red_mushroom", 3, 8, 9, 13),
        ("brown_mushroom", 4, 8, 8, 12),
        ("crimson_fungus", 5, 10, 4, 11),
        ("warped_fungus", 5, 10, 7, 11),
    ):
        foot = sample(key, (6, top, 10, 16))
        brim = sample(key, (3, v, 13, top))
        crown = sample(key, (5, v, 11, min(v + 3, top)))
        parts = [
            box((7, 0, 7), (9, h, 9), "#skin", uv=foot),
            box((8 - w / 2, h, 8 - w / 2), (8 + w / 2, h + 2.1, 8 + w / 2), "#skin", uv=brim),
        ]
        if key != "warped_fungus":
            parts.append(
                box(
                    (5.35, h + 2.1, 5.35),
                    (10.65, h + (5.2 if key == "crimson_fungus" else 3.45), 10.65),
                    "#skin",
                    uv=crown,
                )
            )
        custom(d, key, key, parts)
    for age, h in enumerate((4, 8, 13)):
        name = f"nether_wart_stage{age}"
        bulb = sample(name, (0, 16 - h, 16, 16 - h // 3))
        root = sample(name, (0, 16 - h // 2, 16, 16))
        parts = []
        for i, (x, z) in enumerate(((4, 3), (12, 4), (7.5, 8), (3, 12), (12, 12))):
            peak = h * (0.72 + 0.07 * ((i + 2) % 5))
            w = 1.27 + age * 0.42
            joint = peak * 0.5
            parts.extend(
                [
                    box((x - 0.84, 0, z - 0.84), (x + 0.84, joint, z + 0.84), "#skin", uv=root),
                    box((x - w, joint, z - w), (x + w, peak - 0.6, z + w), "#skin", uv=bulb),
                    box(
                        (x - w + 0.53, peak - 0.6, z - w + 0.53),
                        (x + w - 0.53, peak, z + w - 0.53),
                        "#skin",
                        uv=bulb,
                    ),
                ]
            )
        custom(d, name, name, parts)


def cane(d):
    parts = []
    key = "sugar_cane"
    # Fixed X/Z alignment keeps the joints continuous across multiple blocks.
    for i, (x, z) in enumerate(((3, 4), (9, 3), (13, 7), (7, 8), (4, 12), (11, 13))):
        uv = sample(key, (1 + (i % 4) * 4, 0, min(16, 4 + (i % 4) * 4), 16))
        parts.append(box([x - 0.88, 0, z - 0.88], [x + 0.88, 16, z + 0.88], "#skin", uv=uv, tint=0))
        for y in (1 + i % 4, 9 + i % 4):
            parts.append(
                box(
                    [x - 1.19, y, z - 1.19],
                    [x + 1.19, y + 0.83, z + 1.19],
                    "#skin",
                    uv=[1, 7, 2, 8],
                    tint=0,
                )
            )
    custom(d, key, key, parts)


def berries(d):
    """Keep the shrub's original silhouette. Give only the ripe fruit real thickness."""
    for age, points in (
        (2, ((3, 4), (5, 9), (11, 9))),
        (3, ((1, 6), (3, 2), (3, 8), (5, 7), (7, 4), (9, 9), (11, 10), (12, 3), (13, 8))),
    ):
        name = f"sweet_berry_bush_stage{age}"
        parts = []
        # Two unscaled diagonals preserve the round cross-section of each fruit.
        scale = 0.9 * 2**0.5
        for angle in (45, -45):
            rot = {"origin": [8, 8, 8], "axis": "y", "angle": angle}
            parts.append(
                box(
                    (8 - scale * 8, 0, 8),
                    (8 + scale * 8, 16, 8),
                    "#skin",
                    ("north", "south"),
                    {"north": [16, 0, 0, 16], "south": [0, 0, 16, 16]},
                    shade=False,
                    rot=rot,
                )
            )
            for u, v in points:
                if u == 7 and angle < 0:
                    continue
                x = 8 + (u + 1 - 8) * scale
                y = 15 - v
                parts.append(
                    box(
                        (x - 1.23, y - 1.01, 7.07),
                        (x + 1.23, y + 1.01, 8.93),
                        "#skin",
                        uv=[u + 0.04, v + 0.04, u + 1.96, v + 1.96],
                        rot=rot,
                    )
                )
        custom(d, name, name, parts)


def crystals(d):
    for n, scale in (
        ("small_amethyst_bud", 0.36),
        ("medium_amethyst_bud", 0.54),
        ("large_amethyst_bud", 0.73),
        ("amethyst_cluster", 1),
    ):
        parts = []
        for i, (x, z, height, w, axis, angle) in enumerate(
            (
                (8, 8, 14, 4.8, "y", 22.5),
                (5.3, 7, 8, 3.3, "z", 22.5),
                (10.8, 8.8, 9, 3.1, "z", -22.5),
                (7, 10.2, 6.5, 2.8, "x", 22.5),
                (9, 5.8, 7.3, 2.9, "x", -22.5),
            )
        ):
            x = 8 + (x - 8) * scale
            z = 8 + (z - 8) * scale
            r = w * scale * 0.5
            h = height * scale
            rot = {"axis": axis, "angle": angle, "origin": [x, 0, z]}

            def prism(y, Y, rad, uv):
                parts.append(box([x - rad, y, z - rad], [x + rad, Y, z + rad], "#skin", uv=uv, rot=rot))

            prism(-0.16, h - r, r, [6, 5, 10, 14] if not i % 2 else [8, 6, 10, 15])
            # A diamond-section cap made with a 45 degree square; its lower half sits inside the shaft.
            tip = {"axis": "z", "angle": 45, "origin": [x, h - r, z]}
            if i == 0:
                a = r * 0.702
                parts.append(
                    box(
                        (x - a, h - r - a, z - 0.91 * r),
                        (x + a, h - r + a, z + 0.91 * r),
                        "#skin",
                        uv=[7, 3, 9, 6],
                        rot=tip,
                    )
                )
            else:
                prism(h - r, h - 0.38 * r, r * 0.76, [7, 4, 9, 6])
                prism(h - 0.38 * r, h, r * 0.39, [7, 3, 9, 5])
        # MB-3D links the item to this block. Centre even the smallest bud in
        # the slot while keeping the four stages distinct on the cave wall.
        zoom = round(0.56 + 0.30 / scale, 3)
        shift = round((8 - 7 * scale) * 0.866 * zoom, 3)
        gui = pose((30, 225, 0), (0, shift, 0), zoom)
        custom(d, n, "amethyst_cluster", parts, gui=gui)


def garden(d):
    fungi(d)
    cane(d)
    berries(d)
    crystals(d)
