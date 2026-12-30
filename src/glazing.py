"""47-way block seams and thin pane contours. The two layers are independent."""

import math
from itertools import product

from PIL import Image, ImageDraw

from connections import BORDERS, DYES, PATINA, connected, marked, tint, PREFIX
from contacts import link
from local import base
from models import box
from pbr import png
from woodland import block, state, turn

GLASS = {
    "glass": "b1dae8",
    **{key + "_stained_glass": value for key, value in DYES.items()},
}
WINDS = ("north", "east", "south", "west")
SPOTS = {
    "speckled": (
        (3, 4),
        (5, 3),
        (10, 5),
        (12, 4),
        (3, 11),
        (5, 10),
        (10, 12),
        (12, 11),
    ),
    "diagonal": ((3, 4), (5, 3), (10, 12), (12, 11)),
    "clear": (),
}


def pane_body(key, colour, finish):
    clear = key == "glass"
    art = Image.new("RGBA", (16, 16), (0, 0, 0, 0) if clear else (*tint(colour, 0), 82))
    for x, y in SPOTS[finish]:
        art.putpixel((x, y), (*tint(colour, 31), 255 if clear else 152))
    return art


def glass(d, finish):
    for key, colour in GLASS.items():
        path = PREFIX + "windows/" + key + "/"
        transparent = key == "glass"
        link(
            d,
            path,
            "ctm",
            "0-46",
            dict(
                matchBlocks=key + " " + key + "_pane",
                matchTiles=key,
                connect="block",
                innerSeams="false",
            ),
        )
        inner = pane_body(key, colour, finish)
        # A strip with no built-in frame can be cut up and turned by the optional pane mesh.
        d[base + "glazing/" + key + ".png"] = png(inner)
        for i, flags in enumerate(BORDERS):
            im = inner.copy()
            for s in range(16):
                for x, y in ((s, 0), (s, 15), (0, s), (15, s)):
                    if marked(flags, x, y):
                        im.putpixel(
                            (x, y),
                            (
                                *tint(colour, 22 if x == 0 or y == 0 else -24),
                                255 if transparent else 167,
                            ),
                        )
            d[path + str(i) + ".png"] = png(im)


def grates(d):
    for kind, colour in PATINA.items():
        name = kind + "copper_grate"
        connected(d, name, colour, True)
        # Wax changes the block ID but not the metal finish. Same finish = same sprite.
        path = PREFIX + name + "/link.properties"
        d[path] = d[path].replace(b"connect=block", b"connect=tile")


def lamps(d):
    path = PREFIX + "lamps/"
    link(
        d,
        path,
        "ctm",
        "0-46",
        dict(
            matchBlocks="redstone_lamp:lit=true",
            matchTiles="redstone_lamp_on",
            connect="state",
            innerSeams="false",
        ),
    )
    for i, flags in enumerate(BORDERS):
        im = Image.new("RGB", (16, 16))
        for x, y in product(range(16), repeat=2):
            if marked(flags, x, y):
                c = "76452d" if x * y == 0 else "4f2c25"
            else:
                # Repeating four-pixel prisms carry across all adjoining lit tiles.
                a, b = x % 4, y % 4
                c = ("ed9d52", "ffc975", "ffe699", "ffdb80", "f3ac5b")[
                    min(4, abs(a - 1) + abs(b - 1))
                ]
            im.putpixel((x, y), tuple(bytes.fromhex(c)))
        name = path + str(i)
        d[name + ".png"] = png(im)
        d[name + "_n.png"] = png(Image.new("RGBA", im.size, (128, 128, 255, 250)))
        spec = Image.new("RGBA", im.size, (157, 13, 3, 144))
        for x, y in product(range(16), repeat=2):
            if marked(flags, x, y):
                spec.putpixel((x, y), (85, 11, 27, 255))
        d[name + "_s.png"] = png(spec)


def faces_line(a, b, face):
    """A vertical strip, cut from one region of the glazing and turned around its centre."""
    x, z = a
    X, Z = b
    if x == X:
        return box(
            [x, 0, min(z, Z)],
            [x, 16, max(z, Z)],
            "#window",
            [face],
            [min(z, Z), 0, max(z, Z), 16],
        )
    if z == Z:
        return box(
            [min(x, X), 0, z],
            [max(x, X), 16, z],
            "#window",
            [face],
            [min(x, X), 0, max(x, X), 16],
        )
    assert abs((X - x) - (Z - z)) < 1e-5
    u, v = (x + X) / 2, (z + Z) / 2
    length = math.hypot(X - x, Z - z)
    return box(
        [u - length / 2, 0, v],
        [u + length / 2, 16, v],
        "#window",
        [face],
        [8 - length / 2, 0, 8 + length / 2, 16],
        rot=turn("y", -45, [u, 8, v]),
    )


def cap(y, face):
    return box(
        [0, y, 0],
        [16, y, 16],
        "#rim",
        [face],
        [0, 0, 16, 16] if y else [0, 16, 16, 0],
        cull=True,
    )


def elbow():
    # The two parallel 45 degree returns stay a full two texels apart.
    d = math.sqrt(2) - 1
    outer = ((7, 0), (7, 5 + d), (11 - d, 9), (16, 9))
    inner = ((9, 0), (9, 5 - d), (11 + d, 7), (16, 7))
    parts = [cap(0, "down"), cap(16, "up")]
    for line, dirs in (
        (outer, ("west", "south", "south")),
        (inner, ("east", "north", "north")),
    ):
        for a, b, side in zip(line, line[1:], dirs):
            parts.append(faces_line(a, b, side))
    return parts


def plain(bits):
    # Long strips share the same UV origin across a straight seam. At the free
    # end there is an edge face, never a post in the middle of a run.
    parts = [cap(0, "down"), cap(16, "up")]
    for i, joined in enumerate(bits):

        def rot(x, z):
            for _ in range(i):
                x, z = 16 - z, x
            return x, z

        if joined:
            for x, j in ((7, 3), (9, 1)):
                parts.append(faces_line(rot(x, 0), rot(x, 7), WINDS[(j + i) % 4]))
        else:
            face = WINDS[i]
            panel = faces_line(rot(7, 7), rot(9, 7), face)
            if sum(bits) == 0 or (sum(bits) == 1 and bits[(i + 2) % 4]):
                panel["faces"][face] = {"texture": "#edge", "uv": [0, 0, 2, 16]}
            parts.append(panel)
    return parts


def rim(bits, colour):
    """Sample coverage at pixel centres, so open connections reach the tile boundary."""
    size = 64
    art = Image.new("RGBA", (size, size))
    corner = bits == (1, 1, 0, 0)
    for i, j in product(range(size), repeat=2):
        x, z = (i + 0.5) / 4, (j + 0.5) / 4
        if corner:
            inside = (
                x >= 7
                and z <= 9
                and x - z >= 3 - math.sqrt(2)
                and (x <= 9 or z >= 7 or x - z <= 3 + math.sqrt(2))
            )
        else:
            inside = 7 <= x <= 9 and (
                7 <= z <= 9 or bits[0] and z <= 7 or bits[2] and z >= 9
            )
            inside = (
                inside or 7 <= z <= 9 and (bits[1] and x >= 9 or bits[3] and x <= 7)
            )
        if inside:
            art.putpixel((i, j), (*tint(colour, 18 if (i + j) % 23 <= 4 else -7), 255))
    return art


def panes(d):
    # One canonical model per rotational class. Six single-block meshes cover
    # all 16 neighbor configurations, including the unjoined free-standing pane.
    for key, colour in GLASS.items():
        kind = key + "_pane"
        rules = {}
        d[base + "glazing/" + key + ".png"] = png(pane_body(key, colour, "speckled"))
        edge = Image.new("RGB", (16, 16), "#" + colour)
        ImageDraw.Draw(edge).line((0, 0, 0, 15), fill=tint(colour, 32))
        d[base + "glazing/" + kind + "_edge.png"] = png(edge)
        for index, bits in enumerate(
            (
                (0, 0, 0, 0),
                (1, 0, 0, 0),
                (1, 1, 0, 0),
                (1, 0, 1, 0),
                (1, 1, 1, 0),
                (1, 1, 1, 1),
            )
        ):
            name = "glazing/" + kind + "_" + str(index)
            d[base + name + ".png"] = png(rim(bits, colour))
            parts = elbow() if index == 2 else plain(bits)
            mat = {
                "particle": "block/" + key,
                "window": "block/glazing/" + key,
                "rim": "block/" + name,
                "edge": "block/glazing/" + kind + "_edge",
            }
            block(d, name, mat, parts, ao=False)
            for t in range(4):
                rotated = bits[-t:] + bits[:-t]
                fields = ",".join(
                    k + "=" + ("true" if on else "false")
                    for k, on in zip(WINDS, rotated)
                )
                rules.setdefault(fields, {"model": "block/" + name, "y": t * 90})
        assert len(rules) == 16
        state(d, kind, rules)
