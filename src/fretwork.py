"""Punched copper vanes. The holes and their return strips use the same layout."""

from itertools import product
from PIL import Image

from blocks import oppo, pos
from carving import orientation
from connections import PATINA, PREFIX, BORDERS, marked, tint
from contacts import link
from local import base
from models import box, DIRS
from pbr import png
from woodland import block

DEPTH = 0.48
SIZE = 32


def hole(x, y):
    # Four octagonal punches per row. The exposed rolled edge occupies the
    # first half texel. No CTM state crosses the boundary of an aperture.
    i, j = x % 8, y % 8
    return 1 <= i <= 6 and 1 <= j <= 6 and not (i in (1, 6) and j in (1, 6))


def plate(colour, flags, rear=False):
    art = Image.new("RGBA", (SIZE, SIZE))
    for x, y in product(range(SIZE), repeat=2):
        if hole(x, y):
            continue
        # A lighter top edge and a cooler lower return make the punch
        # legible at a distance, where individual side walls disappear.
        depth = (
            -21
            if hole(x, y + 1)
            else 22
            if hole(x, y - 1)
            else 7
            if hole(x - 1, y)
            else -5
        )
        if x % 8 in (0, 7) and y % 8 in (0, 7):
            depth = 20 if (x + y) % 2 else -12
        if marked(flags, x // 2, y // 2):
            depth = 34 if x == 0 or y == 0 else -29
        art.putpixel((x, y), (*tint(colour, depth - (34 if rear else 0)), 255))
    return art


def returns():
    # Each row of these narrow strips spans all four matching openings.
    # Mark whether the positive or negative side of the cut faces air.
    for start in range(1, SIZE):
        on = [j for j in range(SIZE) if hole(start, j) != hole(start - 1, j)]
        if not on:
            continue
        sign = 1 if hole(start, on[0]) else -1
        assert all(hole(start, j) == (sign == 1) for j in on)
        yield start, sign, tuple(on)


def wall(colour, rows, vertical):
    art = Image.new("RGBA", (SIZE, SIZE))
    for i, j in product(range(SIZE), rows):
        c = tint(colour, -17 - 23 * int(8 <= i < 24))
        art.putpixel((i, j) if vertical else (j, i), (*c, 255))
    return art


def return_face(face, axis, position, sign, slot):
    p = pos(face, *((position, 0) if axis == 0 else (0, position)), 0)
    q = pos(face, *((position, 16) if axis == 0 else (16, position)), DEPTH)
    side = orientation(face, *((sign, 0) if axis == 0 else (0, sign)))
    lo, hi = [min(a, b) for a, b in zip(p, q)], [max(a, b) for a, b in zip(p, q)]
    # Vanilla UV V increases along Z on horizontal faces, and along Y on walls.
    index = 2 if side in ("up", "down") else 1
    orientation_id = "v" if hi[index] - lo[index] == 16 else "h"
    el = box(lo, hi, "#" + slot + orientation_id, [side], [0, 0, 16, 16])
    el["faces"][side]["cullface"] = face
    return el


def grates(d):
    for kind, colour in PATINA.items():
        name = kind + "copper_grate"
        path = PREFIX + name + "/"
        link(
            d,
            path,
            "ctm",
            "0-46",
            dict(
                matchBlocks=name + " waxed_" + name,
                matchTiles=name,
                connect="tile",
                innerSeams="false",
            ),
        )
        for i, flags in enumerate(BORDERS):
            d[path + str(i) + ".png"] = png(plate(colour, flags))
        d[base + name + ".png"] = d[path + "0.png"]
        reverse = "glazing/" + name + "_rear"
        d[base + reverse + ".png"] = png(plate(colour, "-", True))
        tex = dict(
            particle="block/" + name, sheet="block/" + name, back="block/" + reverse
        )
        unique = {}
        parts = [box([0] * 3, [16] * 3, "#sheet", cull=True)]
        for face in DIRS:
            p, q = pos(face, 0, 0, DEPTH), pos(face, 16, 16, DEPTH)
            lo, hi = (
                [min(a, b) for a, b in zip(p, q)],
                [max(a, b) for a, b in zip(p, q)],
            )
            el = box(lo, hi, "#back", [oppo[face]], [0, 0, 16, 16])
            el["faces"][oppo[face]]["cullface"] = face
            parts.append(el)
            for cut, sign, rows in returns():
                if rows not in unique:
                    key = "reveal" + str(len(unique))
                    unique[rows] = key
                    for axis in ("h", "v"):
                        root = "glazing/" + name + "_" + key + axis
                        d[base + root + ".png"] = png(wall(colour, rows, axis == "v"))
                        tex[key + axis] = "block/" + root
                for axis in (0, 1):
                    parts.append(return_face(face, axis, cut * 0.5, sign, unique[rows]))
        block(d, name, tex, parts, ao=True)
