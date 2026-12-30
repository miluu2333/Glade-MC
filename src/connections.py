"""Procedurally drawn CTM edge tiles. Continuity is optional, no third-party inputs."""

from PIL import Image
from local import a
from pbr import png

# Exposed edges of the standard 47-way tile set. Capitals mark isolated internal corners.
BORDERS = """lrtb ltb tb rtb ltD rtC lBD tCD ACD ABC BD CD
lrt lt t rt lbB rbA bAB rAC BCD ABD AB AC
lr l - r lB tD lD tC D C AD BC
lrb lb b rb bA rC bB rA B A ABCD""".split()
BLEED = "D b C rb lb lrb ltb r lrtb l rt lt rtb lrt B t A".split()
PREFIX = a + "optifine/ctm/glade/"
DYES = {
    "white": "eeeeed",
    "orange": "ee7c27",
    "magenta": "bb51c4",
    "light_blue": "56b4e2",
    "yellow": "efd33b",
    "lime": "87bf23",
    "pink": "ed8daa",
    "gray": "4e5355",
    "light_gray": "a6a49c",
    "cyan": "24939e",
    "purple": "8d48c6",
    "blue": "474aa9",
    "brown": "845434",
    "green": "607931",
    "red": "b83330",
    "black": "292734",
}
PATINA = {"": "b96c52", "exposed_": "9d735c", "weathered_": "649080", "oxidized_": "4eac94"}


def tint(c, delta):
    return tuple(max(0, min(255, n + delta)) for n in bytes.fromhex(c))


def marked(edges, x, y):
    return (
        x == 0
        and "l" in edges
        or x == 15
        and "r" in edges
        or y == 0
        and "t" in edges
        or y == 15
        and "b" in edges
        or (x == 0 and y == 0 and "A" in edges)
        or (x == 15 and y == 0 and "B" in edges)
        or (x == 0 and y == 15 and "C" in edges)
        or (x == 15 and y == 15 and "D" in edges)
    )


def connected(d, key, colour, grate=False):
    path = PREFIX + key + "/"
    blocks = key + " " + ("waxed_" + key if grate else key + "_pane")
    d[path + "link.properties"] = (
        f"method=ctm\nmatchBlocks={blocks}\nmatchTiles={key}\n"
        "connect=block\ntiles=0-46\ninnerSeams=false\n"
    ).encode()
    clear = key == "glass"
    for i, edges in enumerate(BORDERS):
        im = Image.new("RGBA", (16, 16))
        px = im.load()
        for y in range(16):
            for x in range(16):
                if marked(edges, x, y):
                    px[x, y] = (
                        *tint(colour, 30 if y == 0 or x == 0 else -16),
                        255 if clear or grate else 154,
                    )
                elif grate:
                    # Four-pixel perforation repeat keeps the apertures continuous along joins.
                    if (
                        (x % 4 == 1 and y % 4 != 3)
                        or (y % 4 == 1 and x % 4 != 3)
                        or (x % 4 == 3 and y % 4 == 3)
                    ):
                        continue
                    px[x, y] = (
                        *tint(colour, 32 if (x + y) % 4 == 0 else -23 if (x + y) % 4 == 2 else 0),
                        255,
                    )
                elif not clear:
                    px[x, y] = (*tint(colour, 0), 90)
        d[path + str(i) + ".png"] = png(im)


def fringe(d, key, colour, neighbours):
    path = PREFIX + "terrain/" + key + "/"
    props = f"method=overlay\ntiles=0-16\nmatchBlocks={neighbours}\nconnectBlocks={key}\nfaces=top\nlayer=cutout\n"
    if key == "grass_block":
        props += "tintIndex=0\ntintBlock=grass_block\n"
    d[path + "edge.properties"] = props.encode()
    for i, edges in enumerate(BLEED):
        im = Image.new("RGBA", (16, 16))
        px = im.load()
        for y in range(16):
            for x in range(16):
                code = (x * 97 + y * 191 + x * y * 31) % 41
                h = 1 + int(code % 4 == 0) + int(code % 17 == 1)
                if any(k in edges and n < h for k, n in zip("lrtb", (x, 15 - x, y, 15 - y))) or any(
                    k in edges and n < 2
                    for k, n in zip("ABCD", (x + y, 15 - x + y, x + 15 - y, 30 - x - y))
                ):
                    px[x, y] = (*tint(colour, code - 20), 255)
        d[path + str(i) + ".png"] = png(im)


def connections(d):
    connected(d, "glass", "b8e2ec")
    for dye, colour in DYES.items():
        connected(d, dye + "_stained_glass", colour)
    for stage, colour in PATINA.items():
        connected(d, stage + "copper_grate", colour, True)
    fringe(
        d,
        "grass_block",
        "949494",
        "dirt coarse_dirt dirt_path gravel stone andesite sand podzol moss_block",
    )
    fringe(d, "gravel", "807e7d", "dirt coarse_dirt dirt_path stone andesite sand")
    fringe(d, "sand", "dacb97", "dirt coarse_dirt stone sandstone")
    fringe(d, "snow_block", "ecf4f9", "grass_block dirt gravel stone sand podzol")
