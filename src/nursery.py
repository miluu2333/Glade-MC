"""Original growth models. A crown's anchor stays fixed as the age advances."""

from PIL import Image, ImageDraw
from local import base
from models import box
from pbr import jsbytes, png
from woodland import block, card, state, turn

GARDEN = "tending/"
UV = [0, 0, 16, 16]
ROOTS = {
    "carrots": (
        8,
        "467128 639b29 81bf26 a2d936 c8ed58",
        "9a3b12 d76010 f38a14 ffa321 ffca42",
    ),
    "potatoes": (
        8,
        "335522 507a23 74a730 99c246 b6d85c",
        "8a542b b77b38 d79d4c eac36d f9df91",
    ),
    "beetroots": (
        4,
        "354b22 567020 7e9625 9dbc31 b8d24b",
        "68172a 90212f bd2237 e34349 f67667",
    ),
}
CROWNS = ((3.65, 3.54), (11.44, 4.18), (4.75, 11.72), (12.28, 11.11))
MUSHROOMS = {
    "brown_mushroom": (
        "917355 c3a282 e7ccac f1dec4",
        "79543f 966f52 af896c c59e7b e5c2a3",
    ),
    "red_mushroom": (
        "876951 b99c81 dfc7ac f4e7d2",
        "86191d ab1c1c ce3028 e33927 f15237",
    ),
    "crimson_fungus": (
        "441727 631936 8a2240 9b2c46",
        "630e2c 8e1029 b8182d da2730 f03929",
    ),
    "warped_fungus": (
        "33162b 4e182d 682139 852d4c",
        "055350 077164 0d9380 11ab97 3dc5ab",
    ),
}


def image(d, key, im):
    name = GARDEN + key
    d[base + name + ".png"] = png(im)
    return "block/" + name


def tones(s):
    return ["#" + v for v in s.split()]


def clay(palette, seed=3):
    """Lighter top roll, a thin dark underside and broken pigment islands."""
    ramp = tones(palette)
    im = Image.new("RGB", (16, 16))
    for y in range(16):
        for x in range(16):
            fleck = ((x // 3) * 13 + (y // 2) * 17 + seed * 7 + x * y // 9) % 13
            n = 2 + (y < 4) - (y > 11) - (y == 15) + (fleck <= 1) - (fleck >= 11)
            im.putpixel(
                (x, y), tuple(bytes.fromhex(ramp[min(len(ramp) - 1, max(0, n))][1:]))
            )
    return im


def body(x, z, y, Y, rx, rz, tex, ends="both", **kwargs):
    faces = ["north", "south", "east", "west"]
    if ends in ("top", "both"):
        faces.append("up")
    if ends in ("bottom", "both"):
        faces.append("down")
    return box([x - rx, y, z - rz], [x + rx, Y, z + rz], tex, faces, UV, **kwargs)


def tuft(kind, stage, shape):
    """Build leaflets on a central vein. Carrots fork, potatoes fan, beets curl."""
    c = tones(ROOTS[kind][1])
    im = Image.new("RGBA", (16, 16))
    p = ImageDraw.Draw(im)
    mid = "#a43841" if kind == "beetroots" else c[1]
    p.line((7, 15, 7, 6, 8, 2), fill=mid, width=2)
    for side in (-1, 1):
        # Each branch touches the petiole. The second card has a lower right leaf.
        for n in range(1 + (stage > 0) + (stage > 1)):
            x = 7 if side < 0 else 8
            y = 14 - 3 * n
            step = 6 - n - (1 if stage < 2 else 0)
            top = y - 7 + ((side == 1) ^ (shape == 1)) - n
            a = x + side * step
            if kind == "carrots":
                p.line((x, y, a, top), fill=c[1 + n % 2], width=2)
                for i in (2, 4, 6):
                    u = round(x + side * step * i / 7)
                    v = round(y + (top - y) * i / 7)
                    p.line((u, v, u + side * 2, v - 1), c[3 + n % 2])
                    p.line((u, v - 1, u, v - 3), c[2 + (i // 2) % 3])
            else:
                p.line((x, y, a, top), mid, width=1)
                u = x + 2 * side
                p.polygon(
                    [
                        (u, y - 2),
                        (a, y - 4),
                        (a + side, top + 1),
                        (a, top - 1),
                        (u, top + 1),
                        (u - side, y - 4),
                    ],
                    c[1 + n % 2],
                )
                p.line((u, y - 3, a, top), mid if kind == "beetroots" else c[3])
                p.line((a, top - 1, u, top + 1), c[4], width=2)
                p.point((a, y - 4), c[2])
    p.line((8, 7, 9 - shape, 0), c[3], width=2)
    return im


def roots(d):
    for name, (steps, _, pigment) in ROOTS.items():
        bulb = image(d, name + "_skin", clay(pigment))
        leaves = [
            [image(d, f"{name}_leaf_{n}_{i}", tuft(name, n, i)) for i in range(2)]
            for n in range(3)
        ]
        variants = {}
        for age in range(steps):
            progress = age / (steps - 1)
            stage = 0 if progress < 0.28 else 1 if progress < 0.62 else 2
            ripeness = max(0.0, (progress - 0.44) / 0.56)
            options = []
            for v in range(2):
                tex = {
                    "first": leaves[stage][0],
                    "second": leaves[stage][1],
                    "particle": "#first",
                }
                if ripeness:
                    tex["bulb"] = bulb
                parts = []
                # Farmland stops a texel below a full cube. Keep both variants rooted.
                for j, (cx, cz) in enumerate(CROWNS):
                    x, z = (16 - cz, cx) if v else (cx, cz)
                    h = (2.9 + progress * 9.6) * (1 - 0.055 * ((j + v) % 3))
                    top = -1.025
                    if ripeness:
                        r = (0.63 + 1.2 * ripeness) * (1 - 0.045 * j)
                        high = (
                            (
                                {"carrots": 2.14, "potatoes": 1.75, "beetroots": 3.05}[
                                    name
                                ]
                            )
                            * ripeness
                        )
                        top = -1 + high
                        rim = top - high * 0.26
                        wide = r * (1.22 if name == "potatoes" else 1)
                        parts.append(
                            body(x, z, -1.12, rim, wide, r * 0.91, "#bulb", "top")
                        )
                        parts.append(
                            body(x, z, rim, top, wide * 0.69, r * 0.65, "#bulb", "top")
                        )
                        if name == "potatoes" and progress > 0.8 and j in (0, 3):
                            shift = 2.72 if not v else -2.72
                            parts.append(
                                body(
                                    x + shift,
                                    z + 0.76,
                                    -1.12,
                                    -1 + high * 0.58,
                                    r * 0.49,
                                    r * 0.55,
                                    "#bulb",
                                    "top",
                                )
                            )
                    width = min(8.45, 3.8 + progress * 4.7)
                    for i, yaw in enumerate(
                        ((-45, 45), (22.5, -45), (-22.5, 45), (0, -45))[(j + v) % 4]
                    ):
                        parts.append(
                            card(
                                x,
                                top - 0.07,
                                z,
                                width * (1 - i * 0.13),
                                h * (1 - i * 0.11),
                                yaw,
                                ("#first", "#second")[i],
                            )
                        )
                model = f"{GARDEN}{name}_{age}_{v}"
                options.append(block(d, model, tex, parts))
            variants[f"age={age}"] = options
        state(d, name, variants)


def vines(d):
    glow = image(d, "lantern_berry", clay("9a3e18 e0661a ff9920 ffcb42 fff79f"))
    stalk = image(d, "vine_stem", clay("284826 3c612a 567c2d 779632 9eb73f"))
    # Upper and lower attachments meet on every tile, even at the fruiting tip.
    for key in ("cave_vines", "cave_vines_plant"):
        segment = key.endswith("plant")
        for berries in (False, True):
            name = key + ("_lit" if berries else "")
            tex = {"particle": "#leaf", "leaf": "block/" + key, "stem": stalk}
            parts = [card(8, 0, 8, 20.7, 16, yaw, "#leaf") for yaw in (-45, 45)]
            parts.append(
                body(
                    8,
                    8,
                    0 if segment else 4.0,
                    16,
                    0.51,
                    0.51,
                    "#stem",
                    "none" if segment else "bottom",
                )
            )
            if berries:
                tex["fruit"] = glow
                for x, z, y in (
                    (5.06, 5.64, 10.25),
                    (11.33, 5.0, 5.72),
                    (9.0, 10.8, 8.25),
                ):
                    parts.extend(
                        (
                            box(
                                [min(x, 8) - 0.26, y, 7.74],
                                [max(x, 8) + 0.26, y + 0.58, 8.30],
                                "#stem",
                                uv=UV,
                            ),
                            box(
                                [x - 0.28, y - 0.58, min(z, 8) - 0.29],
                                [x + 0.28, y + 0.57, max(z, 8) + 0.29],
                                "#stem",
                                uv=UV,
                            ),
                            body(
                                x, z, y - 2.62, y - 0.35, 1.13, 1.15, "#fruit", "both"
                            ),
                            body(
                                x, z, y - 3.2, y - 2.62, 0.69, 0.68, "#fruit", "bottom"
                            ),
                        )
                    )
            block(d, name, tex, parts)
        state(
            d,
            key,
            {
                "berries=false": {"model": "block/" + key},
                "berries=true": {"model": "block/" + key + "_lit"},
            },
        )


def harvests(d):
    stem = image(d, "thorn", clay("384422 455529 5c732e 79933e 91b649"))
    red = image(d, "sweet_berry", clay("6f1522 9e142d c6243a ec3240 ff7153"))
    for age in range(4):
        name = "sweet_berry_bush_stage" + str(age)
        # Fruitless leaves stay fruitless after the player harvests a full bush.
        tex = {
            "particle": "#bush",
            "bush": "block/sweet_berry_bush_stage" + str(min(1, age)),
            "stem": stem,
        }
        height = (5.6, 10.3, 13, 15.7)[age]
        # The original early stage has a large empty area at the top.
        parts = [body(8, 8, 0, height * 0.7, 0.52, 0.52, "#stem", "top")]
        for i, yaw in enumerate((-45, 45, 0)):
            if age < 2 and i == 2:
                break
            plane = card(
                8,
                0,
                8,
                (10.2, 16, 18.5, 19.8)[age] - (1.6 * i),
                height * (1 - i * 0.04),
                yaw,
                "#bush",
            )
            for f in plane["faces"].values():
                f["uv"][1] = (10, 5, 5, 5)[age]
            parts.append(plane)
        if age >= 2:
            tex["berry"] = red
            for i, (x, z, h) in enumerate(
                (
                    (4.5, 4.7, 0.55),
                    (11.5, 11.56, 0.52),
                    (12.6, 4.2, 0.76),
                    (5.58, 10.3, 0.85),
                    (2.91, 8, 0.39),
                    (13.79, 8, 0.38),
                    (8.88, 7.03, 0.89),
                )[: (3 if age == 2 else 7)]
            ):
                y = h * height
                s = 0.90 if age == 2 else 1.14
                parts.append(
                    body(
                        x,
                        z,
                        y - s,
                        y + s,
                        s,
                        s,
                        "#berry",
                        rot=turn("y", 22.5 * (-1) ** i, [x, y, z]),
                    )
                )
                parts.append(
                    body(x, z, y + s, y + s + 0.42, 0.44, 0.44, "#stem", "top")
                )
        block(d, name, tex, parts)
    state(
        d,
        "sweet_berry_bush",
        {
            f"age={i}": {"model": "block/sweet_berry_bush_stage" + str(i)}
            for i in range(4)
        },
    )
    fruit = image(d, "wart_bulb", clay("450f25 75152e a81729 d52230 f44944"))
    stalk = image(d, "wart_stem", clay("391327 59132a 7c1f32 921826 ab1b2e"))
    for age in range(4):
        parts = []
        for i, (x, z) in enumerate(
            ((4.2, 3.9), (11.71, 10.8), (4.5, 12.3), (12, 4), (8.01, 7.54))[: age + 2]
        ):
            peak = (3.36, 6.58, 9.96, 13.06)[age] * (1 - 0.124 * ((i + 1) % 3))
            r = (1.03 + 0.32 * age) * (1 - 0.05 * (i % 3))
            joint = peak * 0.49
            parts.extend(
                [
                    body(x, z, 0, joint, r * 0.54, r * 0.54, "#stem", "none"),
                    body(x, z, joint, peak - 0.71, r, r * 0.89, "#fruit"),
                    body(x, z, peak - 0.71, peak, 0.63 * r, 0.61 * r, "#fruit", "top"),
                ]
            )
            if age >= 2:
                parts.append(
                    body(
                        x + 0.48 * r,
                        z - 0.81 * r,
                        joint + 0.35,
                        peak - 0.98,
                        0.24 * r,
                        r * 0.22,
                        "#fruit",
                    )
                )
        block(
            d,
            "nether_wart_stage" + str(age),
            {"particle": "#fruit", "fruit": fruit, "stem": stalk},
            parts,
        )
    state(
        d,
        "nether_wart",
        {f"age={i}": {"model": f"block/nether_wart_stage{i}"} for i in range(4)},
    )


def caps(d):
    ivory = image(d, "spore_white", clay("9d8776 cbb9a3 e9dace fdf2da fff8ed"))
    amber = image(d, "spore_ochre", clay("a64220 d56424 e88624 fba331 ffe06e"))
    for key, (stipe, cap) in MUSHROOMS.items():
        tex = {
            "stipe": image(d, key + "_stem", clay(stipe)),
            "cap": image(d, key + "_pileus", clay(cap)),
            "particle": "#cap",
        }
        h, r, depth = {
            "brown_mushroom": (3.55, 4.09, 1.04),
            "red_mushroom": (3.1, 4.05, 1.95),
            "crimson_fungus": (4.45, 4.87, 2.35),
            "warped_fungus": (5.9, 4.71, 1.88),
        }[key]
        parts = [
            body(8, 8, 0, h, 1.12, 1.09, "#stipe", "none"),
            body(8, 8, h - 0.42, h, r * 0.82, r * 0.8, "#stipe", "bottom"),
            body(8, 8, h, h + depth, r, r * 0.95, "#cap"),
        ]
        y = h + depth
        profile = {
            "brown_mushroom": ((0.79, 0.76), (0.44, 0.31)),
            "red_mushroom": ((0.73, 1.62), (0.51, 0.48)),
            "crimson_fungus": ((0.6, 2.57), (0.48, 0.75)),
            "warped_fungus": ((0.86, 0.5),),
        }[key]
        for size, t in profile:
            parts.append(body(8, 8, y, y + t, r * size, r * size * 0.93, "#cap", "top"))
            y += t
        if key != "brown_mushroom":
            tex["dot"] = ivory if key == "red_mushroom" else amber
            for x, z in ((-2.14, 1.94), (1.35, -1.6), (-1, -2.2), (0.92, 2.53)):
                # Pick the ledge beneath each spot, so it sits flush on the cap.
                rise = h + depth
                for size, t in profile:
                    if abs(x) + 0.39 > r * size or abs(z) + 0.36 > r * size * 0.93:
                        break
                    rise += t
                parts.append(
                    body(8 + x, 8 + z, rise, rise + 0.16, 0.39, 0.36, "#dot", "top")
                )
            for x in (6.18, 9.54):
                parts.append(
                    box(
                        [x - 0.42, h + depth * 0.24, 8 - r * 0.95 - 0.1],
                        [x + 0.42, h + depth * 0.68, 8 - r * 0.95],
                        "#dot",
                        uv=UV,
                    )
                )
        block(d, key, tex, parts)
        state(d, key, {"": {"model": "block/" + key}})


def animate_embers(d):
    from fireboxes import OVENS
    import math

    for oven in OVENS:
        mask = {
            "furnace": ((4, 12, 12, 16),),
            "blast_furnace": ((6, 8, 7, 12), (8, 8, 9, 12), (10, 8, 11, 12)),
            "smoker": ((5, 4, 11, 8), (2, 10, 14, 15)),
        }[oven]
        palette = tones("241b20 49201c 952718 c74215 eb6716 fda126 ffd348 fff2a1")
        path = base + GARDEN + oven + "_coals"
        cols = Image.new("RGBA", (16, 16 * 12))
        relief = Image.new("RGBA", cols.size, (128, 128, 255, 252))
        spec = Image.new("RGBA", cols.size, (53, 10, 36, 255))
        for frame in range(12):
            phase = frame * math.pi / 6
            for y in range(16):
                for x in range(16):
                    i = 0
                    for u, v, U, V in mask:
                        if not (u <= x < U and v <= y < V):
                            continue
                        # The shoulder of each flame lags the hot bed. In the smoker,
                        # the top window only sees reflected warmth.
                        s = math.sin(phase + x * 2.04) + 0.72 * math.sin(
                            2 * phase - x * 0.89 + 0.31 * y
                        )
                        level = (y - v + 0.5) / (V - v)
                        i = max(0, min(7, round(1.2 + 5.5 * level + s * 1.7)))
                        if oven == "smoker" and y < 8:
                            i = min(3, i // 2)
                        if oven == "blast_furnace":
                            i = min(7, i + 1)
                    xy = x, frame * 16 + y
                    cols.putpixel(xy, (*bytes.fromhex(palette[i][1:]), 255))
                    if i >= 2:
                        spec.putpixel(
                            xy, (53, 10, 36, (0, 0, 34, 63, 97, 136, 182, 221)[i])
                        )
        timing = jsbytes(
            {
                "animation": {
                    "frametime": 3 if oven == "smoker" else 2,
                    "interpolate": False,
                }
            }
        )
        for suffix, im in (("", cols), ("_n", relief), ("_s", spec)):
            d[path + suffix + ".png"] = png(im)
            d[path + suffix + ".png.mcmeta"] = timing


def cultivate(d):
    roots(d)
    harvests(d)
    vines(d)
    caps(d)
    animate_embers(d)
