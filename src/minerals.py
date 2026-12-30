"""Original 16 px mineral seams. Three layouts per ore, independent of the base pack."""

import random

from PIL import Image

from icons import mix, rgb, seed
from local import a, base
from models import entry
from pbr import jsbytes, png

# Rim, shadow, midtone, lit plane, glint. Rims are deliberately quieter than inclusions.
VEINS = {
    "coal": "37343b 19171e 2d2930 48464b 615e61",
    "iron": "bf9177 8f6554 bf9077 e0b69b f5dbc1",
    "gold": "edba38 b26719 eb9e1a ffda42 fff5a2",
    "copper": "bc7150 8f4934 bf6441 ec8f5c ffc89b",
    "redstone": "dc3438 84152b c42330 ff3831 ff8c65",
    "lapis": "315fae 162e68 244d9d 416fce 79b5fe",
    "emerald": "30b66e 127454 14af68 39e481 99ffce",
    "diamond": "48c7ca 177e8c 29bebd 62e6de c2fff7",
    "quartz": "ddcac0 a68980 d7bfb0 f7e6d6 fff9ef",
}
ROCKS = {
    "stone": "696767 777676 858383 908e8b 999895",
    "slate": "302e36 393941 47464d 57575c 68676a",
    "nether": "522326 622c2f 763335 88433f 975049",
}
LAYOUTS = (
    ((3, 3), (9, 2), (12, 5), (6, 7), (2, 10), (11, 11), (6, 13)),
    ((6, 2), (12, 3), (2, 5), (9, 7), (4, 10), (12, 12), (7, 13)),
    ((2, 2), (8, 3), (13, 3), (4, 6), (11, 8), (3, 12), (9, 12)),
)
SHAPES = (
    ((0, 0), (1, 0), (1, 1), (0, 1), (-1, 1)),
    ((0, 0), (-1, 0), (1, 0), (0, 1)),
    ((0, 0), (1, -1), (0, 1), (-1, 1), (1, 0)),
    ((0, 0), (0, -1), (1, -1), (1, 0), (0, 1), (-1, 1)),
)


def ore_tile(kind, host, variant):
    rng = random.Random(seed(f"{host}/{kind}/{variant}"))
    seam = list(map(rgb, VEINS[kind].split()))
    stone = list(map(rgb, ROCKS[host].split()))
    im = Image.new("RGB", (16, 16), stone[2])
    px = im.load()
    # The host rock is laid in small runs, with long horizontal flakes in deep slate.
    for y in range(1, 15):
        x = 1
        while x < 15:
            k = rng.choice((0, 1, 1, 2, 2, 2, 3, 3, 4))
            length = rng.randint(2, 6) if host == "slate" else rng.randint(1, 3)
            for u in range(x, min(x + length, 15)):
                px[u, y] = mix(stone[k], stone[2], 0.18 if host == "slate" else 0.45)
            x += length
    rim = mix(seam[0], stone[2], 0.12)
    for j in range(16):
        for x, y, edge in ((j, 0, 4), (0, j, 3), (j, 15, 1), (15, j, 2)):
            px[x, y] = mix(rim, seam[edge], rng.uniform(0.18, 0.42))
    # Keep the identifying outline continuous even beside another ore.
    for i, (u, v) in enumerate(LAYOUTS[variant]):
        shape = rng.choice(SHAPES)
        colors = seam
        if kind == "copper" and i in (1, 3, 6):
            colors = list(map(rgb, "3c9282 255d5d 348d83 52b29b 9ad5ba".split()))
        if kind == "quartz":
            shape = ((1, -1), (0, 0), (1, 0), (-1, 1), (0, 1), (-1, 2))
        if kind == "emerald" and i % 3 == 0:
            shape = ((0, -1), (-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1), (1, 1), (0, 2))
        cluster = {(u + x, v + y) for x, y in shape if 1 <= u + x <= 14 and 1 <= v + y <= 14}
        for x, y in sorted(cluster):
            if y < 14 and (x, y + 1) not in cluster:
                px[x, y + 1] = mix(px[x, y + 1], stone[0], 0.85)
            index = 3 if (x, y - 1) not in cluster else 2
            if (x + 1, y) not in cluster and (x, y - 1) in cluster:
                index = 1
            px[x, y] = colors[index]
        px[u, v] = colors[4 if (i + variant) % 3 != 0 else 3]
    return im.convert("RGBA")


def debris(top):
    """Basalt-glazed bands with an oxidised lip on the ancient metal."""
    rng = random.Random(seed("coil" + str(top)))
    im = Image.new("RGB", (16, 16))
    browns = list(map(rgb, "38222a 58352e 74473b 926655 b48c79".split()))
    for y in range(16):
        for x in range(16):
            if x in (0, 15) or y in (0, 15):
                color = mix("307e82", "83d3c4", rng.random())
            else:
                stripe = max(abs(8 - x), abs(8 - y)) if top else y + (x // 5 % 2)
                color = browns[(1, 3, 2, 0, 2, 4, 1)[stripe % 7]]
                color = mix(color, rng.choice(browns), 0.22)
            im.putpixel((x, y), color)
    return im.convert("RGBA")


def minerals(d):
    for kind in VEINS:
        hosts = [("nether_", "nether")] if kind == "quartz" else [("", "stone"), ("deepslate_", "slate")]
        if kind == "gold":
            hosts.append(("nether_", "nether"))
        for prefix, host in hosts:
            name = prefix + kind + "_ore"
            choices = []
            for i in range(3):
                key = name if not i else f"glade/{name}_{i}"
                d[base + key + ".png"] = png(ore_tile(kind, host, i))
                d[entry("block/" + key)] = jsbytes(
                    {"parent": "block/cube_all", "textures": {"all": "block/" + key}}
                )
                choices.append({"model": "block/" + key})
            d[a + "blockstates/" + name + ".json"] = jsbytes({"variants": {"": choices}})
    for side in ("top", "side"):
        d[base + "ancient_debris_" + side + ".png"] = png(debris(side == "top"))
