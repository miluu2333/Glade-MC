"""Small flowers with actual cup, ray and bell silhouettes and an eight-age crop."""

import random

from PIL import Image, ImageDraw

from icons import seed
from models import box
from woodland import block, card, state, texture, turn

# form, plant height, shadow, middle, sunlit rim, pollen
FLOWERS = {
    "poppy": ("cup", 9, "8e252b c7372b e95636 ff7955 332528"),
    "dandelion": ("disc", 7, "bc641b ed9922 f4c328 ffe95a f8be25"),
    "blue_orchid": ("orchid", 10, "1e7793 289fb7 4cd3ed 9cf6ff c92663"),
    "allium": ("globe", 12, "774799 9a62bb c594dc e3bdf2 f0d4ff"),
    "azure_bluet": ("sprig", 7, "a699ab ded3df f5f1ee fffdf2 eebc41"),
    "oxeye_daisy": ("rays", 10, "b7b0ab deded9 f6f3ea fffff6 edac2f"),
    "cornflower": ("rays", 11, "263584 344fc6 5676ea 779dff 273684"),
    "orange_tulip": ("tulip", 10, "a34121 da641d f88024 ffaf4d e5ad36"),
    "pink_tulip": ("tulip", 10, "ac4c6c d1678d f384b1 ffb6d3 ffe6a6"),
    "white_tulip": ("tulip", 10, "afa3a3 d6cccb f2ebea fffaf0 f4b644"),
    "red_tulip": ("tulip", 10, "852127 b92e29 e0443a ff6555 efb136"),
    "lily_of_the_valley": ("bell", 10, "a1ac9a c8d6b8 eef0de fffded e7c648"),
    "wither_rose": ("cup", 9, "181423 2a222e 3c3346 5a4a5e 200f27"),
    "torchflower": ("flame", 11, "9e3527 de4f1b f58013 ffb923 fffd79"),
}


def palette(colors):
    im = Image.new("RGB", (16, 16))
    for i, tone in enumerate(colors.split()):
        im.paste("#" + tone, (0, i * 3, 16, 16 if i == 4 else i * 3 + 3))
    return im


def coord(i):
    return [0.3, 3 * i + 0.3, 15.7, 3 * i + 2.7]


def shoot(p, x, z, h, s, form, i):
    def cub(u, y, v, w, H, d, j, tex="#flower", rot=None):
        lo = [x + s * (u - w / 2), y, z + s * (v - d / 2)]
        hi = [x + s * (u + w / 2), y + H, z + s * (v + d / 2)]
        p.append(box(lo, hi, tex, uv=coord(j), rot=rot, shade=False))

    cub(0, 0, 0, 0.78, h + 0.25, 0.78, 2, "#stem")
    for k, sign in enumerate((-1, 1)):
        y = h * (0.24 + 0.21 * k)
        ang = -sign * (22.5 if form in ("bell", "tulip") else 45)
        length = s * (4 if form in ("bell", "tulip") else 3.1)
        rot = turn("z" if (i + k) % 2 == 0 else "x", ang, [x, y, z])
        cub(
            0,
            y,
            0,
            0.79 if (i + k) % 2 == 0 else 1.36,
            length,
            1.36 if (i + k) % 2 == 0 else 0.79,
            2 + k,
            "#stem",
            rot,
        )
    if form in ("tulip", "cup", "flame"):
        wide = 1.37 if form == "cup" else 1.08
        rise = (0.87 if form == "cup" else 2.13) * s
        cub(0, h - 0.26, 0, 2.0, 0.68 * s, 2.0, 0)
        cub(0, h + 0.36 * s, 0, 1.65, 0.66 * s, 1.65, 4)
        for k, (u, v) in enumerate(((-1, 0), (0, 1), (1, 0), (0, -1))):
            angle = 45 if form == "cup" else 22.5
            rot = turn(
                "z" if u else "x",
                (v - u) * angle,
                [x + u * wide * s, h + 0.1 * s, z + v * wide * s],
            )
            cub(
                u * wide,
                h + 0.12 * s,
                v * wide,
                0.85 if u else 2.35,
                rise + 0.12 * k * s,
                2.35 if u else 0.85,
                1 + k % 2,
                rot=rot,
            )
            cub(
                u * wide,
                h + 0.09 * s + rise + 0.12 * k * s,
                v * wide,
                0.84 if u else 1.61,
                0.54 * s,
                1.61 if u else 0.84,
                2 + k % 2,
                rot=rot,
            )
        if form == "flame":
            cub(0, h + 0.79 * s, 0, 0.95, 3.34 * s, 0.95, 4)
    elif form == "globe":
        cub(0, h - 0.82 * s, 0, 2.73, 4.67 * s, 2.73, 2)
        cub(0, h - 0.14 * s, 0, 4.56, 3.26 * s, 3.29, 1)
        cub(0, h + 0.08 * s, 0, 3.18, 2.92 * s, 4.72, 2)
        for k, (u, v) in enumerate(((1, 1), (-1.2, -0.6), (0.7, -1.16), (-0.94, 1.24))):
            cub(u, h + 2.81 * s, v, 1.16, (0.88 + 0.33 * (k % 3)) * s, 1.16, 3 + k % 2)
    elif form in ("orchid", "bell"):
        for k in range(3):
            sign = (-1) ** k
            y = h - k * 1.97 * s
            cub(sign * 0.88, y, 0, 2.1, 0.5 * s, 0.48, 2, "#stem")
            u = 1.75 * sign
            if form == "bell":
                cub(u, y - 0.85 * s, 0, 1.03, 1.06 * s, 1.12, 2)
                cub(u, y - 1.23 * s, 0, 1.57, 0.62 * s, 1.56, 3)
            else:
                cub(u, y - 0.44 * s, 0, 2.61, 1.2 * s, 1.46, 2)
                cub(u, y + 0.45 * s, 0, 1.36, 0.81 * s, 0.97, 3)
                cub(u, y - 0.5 * s, 0.84, 0.89, 0.83 * s, 0.46, 4)
    else:
        reach = 2.56 if form == "rays" else 1.82
        cub(0, h - 0.2 * s, 0, 2.06, 0.73 * s, 2.06, 1)
        cub(0, h + 0.49 * s, 0, 1.66, 0.77 * s, 1.66, 4)
        for k, (u, v) in enumerate(((1, 0), (0, -1), (-1, 0), (0, 1))):
            rot = turn("z" if u else "x", (u - v) * 22.5, [x, h + 0.19 * s, z])
            cub(
                u * reach * 0.6,
                h + 0.13 * s,
                v * reach * 0.6,
                reach * 0.84 if u else 1.78,
                0.58 * s,
                1.78 if u else reach * 0.84,
                2 + k % 2,
                rot=rot,
            )


def small_flowers(d):
    stem = texture(d, "herb_stems", palette("224228 396329 549032 73ad45 9bc657"))
    for name, (form, base, palette5) in FLOWERS.items():
        flower = texture(d, "bloom_" + name, palette(palette5))
        tex = {"particle": "block/" + name, "stem": stem, "flower": flower}
        options = []
        for i in range(4):
            parts = []
            if form == "sprig":
                centres = [(4, 6, 0.73), (10.6, 6, 0.91), (7.2, 11, 0.68)]
            elif i == 3 and form not in ("globe", "orchid", "bell", "flame"):
                centres = [(4.92, 6.6, 0.79), (10.7, 9.6, 0.94)]
            else:
                centres = [(8, 8, 1 if i < 2 else 0.92)]
            for j, (x, z, scale) in enumerate(centres):
                h = (base + (0.25, 1.35, -0.65, 0.23)[i] + 0.48 * j) * scale
                shoot(parts, x, z, h, scale, form, i + j)
            variant = block(d, f"grove/{name}_{i}", tex, parts)
            variant["y"] = (i * 90) % 360
            variant["weight"] = (3, 2, 2, 1)[i]
            options.append(variant)
        state(d, name, {"": options})


GRAIN = [
    "2e4e1d 487e22 60a82c 88c43a b2d74f",
    "31501d 4a7a24 62a030 88be39 b2db59",
    "374e1d 537825 669631 8bb63b a9cf4a",
    "3c511b 608024 789b2b 96b936 bbd860",
    "4a551c 728523 909f31 adb93b ccd461",
    "58571e 878629 a1a038 c6bc47 e0d373",
    "645520 93812c bca03e dbbf56 f4dc7e",
    "7e461e a96922 cd8b29 e9aa3c fbd370",
]


def stalks(age, index):
    rng = random.Random(seed(f"field/{age}/{index}"))
    im = Image.new("RGBA", (16, 16))
    p = ImageDraw.Draw(im)
    colors = ["#" + s for s in GRAIN[age].split()]
    for j in range(8):
        x = rng.randrange(16)
        y = rng.randint(1, 7)
        u = x + rng.choice((-2, -1, 0, 1, 2))
        if age < 3:
            y += 3
        p.line((x, 15, u, y), fill=colors[rng.choice((1, 2, 2, 3))])
        p.line((x, 13, x + rng.choice((-3, 3)), 10), fill=colors[rng.choice((1, 2, 3))])
        p.point((u, y), fill=colors[3])
        if age >= 5 and j % 3 == index % 3:
            p.line((u, y + 1, u, y - 1), fill=colors[3])
            p.point((u + 1, y), fill=colors[4])
    return im


def harvest(d):
    variants = {}
    for age in range(8):
        choices = []
        grain = texture(d, f"grain_husk_{age}", palette(GRAIN[age]))
        for i in range(5):
            rng = random.Random(seed(f"ears-{i}"))
            blade = texture(d, f"grain_stalk_{age}_{i}", stalks(age, i))
            tex = {"particle": blade, "blade": blade, "grain": grain}
            height = (3.8, 5.5, 7.4, 9.1, 11, 12.8, 14.8, 16.7)[age] + (i - 2) * 0.39
            parts = []
            for j, (x, z, yaw) in enumerate(
                ((4, 8, 0), (11, 8, 0), (8, 4, 45), (8, 12, -45))
            ):
                if j < 2:
                    # X planes leave room for a seed head in each quadrant.
                    parts.append(
                        box(
                            (x, -1, 0),
                            (x, height - 1, 16),
                            "#blade",
                            ("east", "west"),
                            {"east": [0, 0, 16, 16], "west": [16, 0, 0, 16]},
                            False,
                        )
                    )
                else:
                    parts.append(card(x, -1, z, 14, height, yaw, "#blade"))
            for j, (x, z) in enumerate(
                ((3.8, 3.4), (11.2, 11.4), (4.5, 11.8), (12, 4.2), (8, 7.8))
            ):
                if age < 3 and j >= 2:
                    break
                x += rng.uniform(-1.15, 1.15)
                z += rng.uniform(-1.15, 1.15)
                y = height * (0.64 + 0.19 * rng.random()) - 1

                def stalk(lo, hi, wide, tone, rot=None):
                    parts.append(
                        box(
                            (x - wide, lo, z - wide),
                            (x + wide, hi, z + wide),
                            "#grain",
                            uv=coord(tone),
                            shade=False,
                            rot=rot,
                        )
                    )

                stalk(-1, y + 0.18, 0.28 if age < 4 else 0.33, 1 + j % 2)
                if age < 5:
                    continue
                length = (2.27, 3.31, 4.76)[age - 5] * rng.uniform(0.84, 1.13)
                rot = turn(
                    "x" if (i + j) % 2 else "z", (-1) ** (j + i) * 22.5, [x, y, z]
                )
                stalk(y - 0.13, y + length * 0.24, 0.51, 2, rot)
                stalk(y + length * 0.24, y + length * 0.83, 0.72, 3, rot)
                stalk(y + length * 0.83, y + length, 0.43, 4, rot)
                if age == 7 and j % 2 == 0:
                    stalk(y + length, y + length + 0.92, 0.17, 4, rot)
            ref = block(d, f"grove/wheat_{age}_{i}", tex, parts)
            ref["y"] = 90 * (i % 4)
            choices.append(ref)
        variants[f"age={age}"] = choices
    state(d, "wheat", variants)
