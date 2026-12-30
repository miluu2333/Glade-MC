"""Jointed canes and four growth silhouettes for the Carved pack."""

from math import cos, radians, sin, sqrt
from PIL import Image
from garden import sample
from local import base
from models import box, pose
from pbr import png
from woodland import block, turn

BUDS = (
    "small_amethyst_bud",
    "medium_amethyst_bud",
    "large_amethyst_bud",
    "amethyst_cluster",
)
CANE = ((3, 4), (9, 3), (13, 7), (7, 8), (4, 12), (11, 13))
# Root / length / radius / inclination. Side shoots emerge in pairs.
SHOOTS = (
    (5.75, 7.23, 8.55, 1.42, "z", 22.5),
    (10.36, 8.32, 9.17, 1.57, "z", -22.5),
    (7.40, 10.19, 6.43, 1.13, "x", 22.5),
    (8.59, 5.63, 7.65, 1.28, "x", -22.5),
    (10.25, 10.06, 4.13, 0.89, "x", 22.5),
    (5.91, 5.51, 4.62, 0.87, "z", 22.5),
)


def outlet(anchor, axis, angle, length):
    x, y, z = anchor
    drift = sin(radians(angle)) * length
    return (
        x - drift if axis == "z" else x,
        y + cos(radians(angle)) * length,
        z + drift if axis == "x" else z,
    )


def sheath(parts, anchor, axis, direction):
    # A dark, folded base gives way to a slender blade. Put its second
    # pivot exactly at the end of the first so the crease stays closed.
    for i, (length, half, tilt) in enumerate(((1.78, 0.49, 22.5), (1.54, 0.25, 45))):
        x, y, z = anchor
        dx, dz = (half, 0.108) if axis == "x" else (0.108, half)
        part = box(
            [x - dx, y - 0.092, z - dz],
            [x + dx, y + length, z + dz],
            "#skin",
            uv=[1, 7, 2, 8],
            rot=turn(axis, direction * tilt, anchor),
            tint=0,
        )
        part["faces"].pop("down")
        if not i:
            part["faces"].pop("up")
        parts.append(part)
        anchor = outlet(anchor, axis, direction * tilt, length)


def sugar(d):
    parts = []
    for i, (x, z) in enumerate(CANE):
        u = 1 + (i % 4) * 4
        uv = sample("sugar_cane", (u, 0, min(16, u + 3), 16))
        shaft = box(
            [x - 0.78, 0, z - 0.78], [x + 0.78, 16, z + 0.78], "#skin", uv=uv, tint=0
        )
        parts.append(shaft)
        for j, y in enumerate((1 + i % 4, 9 + i % 4)):
            parts.append(
                box(
                    [x - 1.04, y, z - 1.04],
                    [x + 1.04, y + 0.62, z + 1.04],
                    "#skin",
                    uv=[1, 7, 2, 8],
                    tint=0,
                )
            )
            if (i + j) % 3 == 0:
                continue
            axis = "x" if (i + j) % 2 == 0 else "z"
            direction = 1 if i % 2 else -1
            if axis == "x":
                if z >= 12:
                    direction = -1
                if z <= 4:
                    direction = 1
            else:
                if x >= 12:
                    direction = 1
                if x <= 4:
                    direction = -1
            anchor = (
                (x, y + 0.42, z + 0.87 * direction)
                if axis == "x"
                else (x - 0.87 * direction, y + 0.42, z)
            )
            sheath(parts, anchor, axis, direction)
    block(d, "sugar_cane", {"particle": "#skin", "skin": "block/sugar_cane"}, parts)


def tip_texture():
    # A stepped, slightly generous half-pixel allowance closes the junction
    # between inclined faces at short mip levels.
    art = Image.new("RGBA", (32, 32))
    stops = "6e4da5 8761b8 9675cd af8deb cba8ff dfcbff f2eaff".split()
    for y in range(32):
        for x in range(32):
            inset = (y + 1) * 0.5 - abs(x - 15.5)
            if inset < -0.55:
                continue
            val = (
                1 + (31 - y) // 9 + (1 if x < 16 else 0) + int(inset < 1.2) + int(y < 4)
            )
            if 12 <= y <= 13 and x > 15:
                val += 1
            art.putpixel((x, y), (*bytes.fromhex(stops[min(6, val)]), 255))
    return art


def crown(x, z, y, r):
    # Four inclined, single-sided kites with their apex at (x,y+r,z).
    result = []
    for face, axis, angle, dx, dz in (
        ("north", "x", 45, 0, -r),
        ("south", "x", -45, 0, r),
        ("east", "z", 45, r, 0),
        ("west", "z", -45, -r, 0),
    ):
        u, v = x + dx, z + dz
        ex, ez = (r, 0) if axis == "x" else (0, r)
        result.append(
            box(
                [u - ex, y, v - ez],
                [u + ex, y + r * sqrt(2), v + ez],
                "#tip",
                [face],
                [0, 0, 16, 16],
                rot=turn(axis, angle, [u, y, v]),
            )
        )
    return result


def satellite(x, z, h, r, axis, angle, scale):
    x, z = 8 + (x - 8) * scale, 8 + (z - 8) * scale
    r, h = r * scale, h * scale
    pivot = (x, 0, z)
    stop = h - r
    stem = box(
        [x - r, -0.14, z - r],
        [x + r, stop, z + r],
        "#skin",
        uv=[8, 6, 10, 15],
        rot=turn(axis, angle, pivot),
    )
    # Spinning the cap by 45 degrees relative to the shaft keeps both rotations
    # in the engine's supported set. Sink it slightly to prevent coplanar faces.
    a = r / sqrt(2)
    cx, cy, cz = outlet(pivot, axis, angle, stop)
    rx, rz = (0.965 * r, a) if axis == "x" else (a, 0.965 * r)
    cap = box(
        [cx - rx, cy - a, cz - rz],
        [cx + rx, cy + a, cz + rz],
        "#skin",
        uv=[7, 3, 9, 6],
        rot=turn(axis, -angle, [cx, cy, cz]),
    )
    return stem, cap


def bloom(d):
    d[base + "tending/amethyst_tip.png"] = png(tip_texture())
    tex = {
        "skin": "block/amethyst_cluster",
        "particle": "#skin",
        "tip": "block/tending/amethyst_tip",
    }
    for idx, (key, scale) in enumerate(zip(BUDS, (0.36, 0.54, 0.73, 1))):
        r = 2.07 * scale
        shoulder = 11.91 * scale
        parts = [
            box(
                [8 - r, -0.11, 8 - r],
                [8 + r, shoulder, 8 + r],
                "#skin",
                uv=[6, 5, 10, 14],
            )
        ]
        parts.extend(crown(8, 8, shoulder, r))
        for params in SHOOTS[: 2 * idx]:
            parts.extend(satellite(*params, scale))
        zoom = round(0.56 + 0.30 / scale, 3)
        shift = round((8 - 7 * scale) * 0.866 * zoom, 3)
        block(d, key, tex, parts, ao=True, gui=pose((30, 225, 0), (0, shift, 0), zoom))
