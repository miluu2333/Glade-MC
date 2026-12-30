"""Sparse leaf sprays and arching grass with an intact, cullable canopy core."""

import random

from PIL import Image, ImageDraw

from icons import seed
from local import a, base
from models import box, entry, pose
from pbr import jsbytes, png

TREES = "oak dark_oak spruce birch acacia jungle mangrove cherry azalea flowering_azalea".split()
GOLD = "754021 935026 b46327 d08330 e49d35 f1b747 f8cb5c ffe08e".split()
PINK = "8d556b b5677c cf8199 df95ac ebb0bf f8c1cc ffd6de ffe6e9".split()
LIME = "314123 455822 546e27 678632 77923b 8ca345 9ebc50 b8ce73".split()


def texture(d, name, im):
    key = "grove/" + name
    d[base + key + ".png"] = png(im)
    return "block/" + key


def block(d, name, textures, parts, ao=False, gui=None):
    obj = {
        "parent": "block/block",
        "ambientocclusion": ao,
        "textures": textures,
        "elements": parts,
    }
    if gui:
        obj["display"] = {"gui": gui}
    d[entry("block/" + name)] = jsbytes(obj)
    return {"model": "block/" + name}


def state(d, name, variants):
    d[a + "blockstates/" + name + ".json"] = jsbytes({"variants": variants})


def turn(axis, angle, xyz):
    return {"axis": axis, "angle": angle, "origin": xyz}


def card(x, y, z, width, height, angle, key, tint=None):
    """Double-sided card with a stem at its centre and correct reverse UV."""
    return box(
        [x - width / 2, y, z],
        [x + width / 2, y + height, z],
        key,
        ("north", "south"),
        {"north": [16, 0, 0, 16], "south": [0, 0, 16, 16]},
        shade=False,
        rot=turn("y", angle, [x, y, z]),
        tint=tint,
    )


def leaf_colours(tree):
    if tree == "birch":
        choices = GOLD
    elif tree == "cherry":
        choices = PINK
    elif "azalea" in tree:
        choices = LIME
    else:
        offset = {"spruce": -14, "dark_oak": -9, "jungle": 5, "acacia": 6}.get(tree, 0)
        return [
            (s + offset,) * 3 + (255,) for s in (80, 101, 121, 140, 154, 174, 190, 207)
        ]
    return [(*bytes.fromhex(c), 255) for c in choices]


def autumn_core(seed_index, *, palette=None):
    """An autumn birch with light on the leaf tips, shaded cavities and pinholes."""
    rng = random.Random(seed(f"birch{seed_index}"))
    palette = palette or leaf_colours("birch")
    im = Image.new("RGBA", (16, 16))
    for _ in range(37):
        x, y = rng.randrange(16), rng.randrange(16)
        shade = rng.choice([1, 2, 3, 3, 4, 4, 5])
        for dx, dy, tone in (
            (-1, 0, -1),
            (0, 1, -1),
            (1, 0, 0),
            (0, 0, 1),
            (0, -1, 2),
            (1, -1, 1),
        ):
            im.putpixel(((x + dx) % 16, (y + dy) % 16), palette[shade + tone])
    return im


def spray(tree, variant, *, palette=None):
    # A 32-pixel plane stretches across almost two blocks. Keep its pixel pitch
    # similar to the original leaf cube; avoid a flat halo of giant leaf pixels.
    rng = random.Random(seed(f"{tree}/outer/{variant}"))
    pal = palette or leaf_colours(tree)
    im = Image.new("RGBA", (32, 32))
    draw = ImageDraw.Draw(im)
    droop = tree in ("spruce", "mangrove")
    radius = 13 if tree == "spruce" else 12
    for side in (-1, 1):
        for y in (7, 14, 20, 24):
            x = 16 + side * rng.randint(7, 9)
            y += rng.randint(-2, 2)
            reach = 16 + side * (radius + rng.randint(-1, 3))
            dy = rng.choice([1, 2, 3, 4] if droop else [-3, -2, -1, 1, 2])
            draw.line((x, y, reach, y + dy), fill=pal[1])
            for i in range(3):
                u = round(x + (reach - x) * i / 2)
                v = y + round(dy * i / 2)
                tone = rng.randint(1, 4) + i // 2
                slope = 1 if droop else -1 if i % 2 else 1
                for du, dv, k in (
                    (0, 0, 0),
                    (0, slope, 1),
                    (1, slope, 1),
                    (1, 2 * slope, 2),
                    (2, 2 * slope, 1),
                    (2, 3 * slope, 2),
                ):
                    draw.point((u + side * du, v + dv), fill=pal[tone + k])
                if droop:
                    draw.line((u, v + 1, u, v + rng.randint(2, 5)), fill=pal[tone])
                if tree == "flowering_azalea" and rng.random() < 0.14:
                    draw.rectangle((u, v, u + 1, v + 1), fill="#cd6ba2")
                    draw.point((u, v), fill="#f6bad0")
        for x in (10, 16, 21):
            y = 16 + side * rng.randint(10, 12)
            for j in range(rng.randint(3, 5)):
                draw.line(
                    (x + j // 2, y + side * j, x + j // 2 + 1, y + side * j),
                    fill=pal[2 + j],
                )
    return im


def woodland(d):
    for tree in TREES:
        name = tree + "_leaves"
        tint = None if tree in ("birch", "cherry", "azalea", "flowering_azalea") else 0
        options = []
        for i in range(3):
            stem = name if i == 0 else f"grove/{name}_{i}"
            core = (
                texture(d, f"autumn_birch_{i}", autumn_core(i))
                if tree == "birch"
                else "block/" + name
            )
            edge = texture(d, f"spray_{tree}_{i}", spray(tree, i))
            tex = {"particle": "#all", "all": core, "outer": edge}
            parts = [box((0, 0, 0), (16, 16, 16), "#all", cull=True, tint=tint)]
            # Stagger opposing planes so equal neighbouring leaves cannot z-fight.
            for j, ang in enumerate(((-45, 45), (-22.5, 45), (-45, 22.5))[i]):
                parts.append(
                    card(
                        8,
                        -3.6 - j * 0.36,
                        7.79 + j * 0.41,
                        29.2 - 1.4 * j,
                        23.9,
                        ang,
                        "#outer",
                        tint,
                    )
                )
            if i != 1:
                parts.append(
                    box(
                        [-3.6, 11 + i * 0.45, -3.6],
                        [19.6, 11 + i * 0.45, 19.6],
                        "#outer",
                        ("up", "down"),
                        [0, 0, 16, 16],
                        False,
                        rot=turn("x", 22.5 if i == 0 else -22.5, [8, 10, 8]),
                        tint=tint,
                    )
                )
            options.append(
                block(d, stem, tex, parts, ao=True, gui=pose((30, 225, 0), s=0.42))
            )
        state(d, name, {"": options})
        # Keep the correct seasonal inventory leaf even if a lower pack replaces the parent.
        d[entry("item/" + name)] = jsbytes({"parent": "block/" + name})


def tuft(i, fern=False):
    rng = random.Random(seed(f"blades-{i}-{fern}"))
    im = Image.new("RGBA", (16, 16))
    draw = ImageDraw.Draw(im)
    for j in range(7 if not fern else 4):
        x = rng.randint(5, 10)
        target = round(1.6 + j * (12.5 / (6 if not fern else 3))) + rng.randint(-1, 1)
        y = rng.randint(2, 9) + int(abs(target - 8) / 3)
        if fern:
            y = rng.randint(1, 6)
        k = rng.randint(70, 107)
        prev = x
        for n in range(16 - y):
            t = n / (16 - y)
            u = round(x + (target - x) * t * t)
            v = 15 - n
            c = int(k + t * 80)
            draw.point((u, v), fill=(c,) * 3 + (255,))
            if n > 0 and prev != u:
                draw.point((prev, v), fill=(c - 14,) * 3 + (255,))
            if fern and n > 3 and n % 2:
                w = 2 if n < 11 else 1
                draw.line((u - w, v - 1, u, v), fill=(c,) * 3 + (255,))
                draw.line((u, v, u + w, v - 1), fill=(c + 12,) * 3 + (255,))
            prev = u
        draw.point((u, y - 1), fill=(196, 196, 196, 255))
    return im


def undergrowth(d):
    for name in ("short_grass", "fern"):
        options = []
        for i in range(6):
            im = tuft(i, name == "fern")
            tex = {
                "particle": "block/" + name,
                "front": texture(d, f"herb_{name}_{i}", im),
            }
            h = (10, 13, 15, 11, 14, 12)[i] + int(name == "fern")
            parts = [
                card(7.8, 0, 7.7, 16, h, 45, "#front", 0),
                card(8.2, 0, 8.1, 15, h + 0.36, -45, "#front", 0),
            ]
            if i in (1, 2, 4):
                parts.append(card(9.1, 0, 8.4, 14, h - 2, 0, "#front", 0))
            # A real central shoot prevents the crown from vanishing when viewed from above.
            for sign in (-1, 1):
                x = 8 + sign * 0.84
                parts.append(
                    box(
                        [x - 0.32, 0, 7.68],
                        [x + 0.32, h * 0.57, 8.32],
                        "#front",
                        uv=stem_uv(im),
                        tint=0,
                        rot=turn("z", sign * 22.5, [x, 0, 8]),
                        shade=False,
                    )
                )
            options.append(block(d, f"grove/{name}_{i}", tex, parts))
        state(d, name, {"": options})
    for name in ("tall_grass", "large_fern"):
        # Both halves share their physical stem positions; no independently randomized join.
        variants = {}
        for half, suffix in (("lower", "bottom"), ("upper", "top")):
            sprite = "block/" + name + "_" + suffix
            tex = {"particle": sprite, "all": sprite}
            parts = [
                card(8, 0, 8, 16.3, 16, 45, "#all", 0),
                card(8, 0, 8, 16.3, 16, -45, "#all", 0),
                card(8, 0, 7.58, 13.6, 16, 0, "#all", 0),
            ]
            if half == "lower":
                tex["tips"] = texture(d, "fern_" + name, tuft(3, name == "large_fern"))
                parts.append(card(8, 0, 10, 17, 12, -22.5, "#tips", 0))
            variants["half=" + half] = block(
                d, "grove/" + name + "_" + half, tex, parts
            )
        state(d, name, variants)


def stem_uv(im):
    for y in (10, 11, 12, 13):
        for x in range(16):
            if im.getpixel((x, y))[3] > 0:
                return [x + 0.1, y + 0.1, x + 0.9, y + 0.9]
    raise ValueError("missing blade")
