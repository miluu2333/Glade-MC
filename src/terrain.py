"""Explicit 2.3 transition policy. Every source and target is on a short list.

There is no 'all opaque cubes' fallback. In particular, a slab, barrel, tool
station or metal block cannot receive a grass overlay just by having a full top.
"""

from collections import defaultdict

import numpy as np
from PIL import Image

from connections import BORDERS
from contacts import FIELDS, ROOT, fringe, full_faces, link, repeat_block
from courses import LAYOUTS
from pbr import png

TURF = ("snow_block", "grass_block", "moss_block", "podzol", "mycelium")
SOIL = (
    "rooted_dirt",
    "coarse_dirt",
    "dirt",
    "mud",
    "gravel",
    "sand",
    "red_sand",
    "clay",
)
ROCK = (
    "stone",
    "andesite",
    "diorite",
    "granite",
    "tuff",
    "calcite",
    "deepslate",
    "cobblestone",
    "cobbled_deepslate",
    "blackstone",
    "basalt",
    "sandstone",
    "red_sandstone",
)
UNDERGROUND = (
    "crimson_nylium",
    "warped_nylium",
    "netherrack",
    "soul_sand",
    "soul_soil",
    "end_stone",
)
TERRAIN = frozenset(TURF + SOIL + ROCK + UNDERGROUND)
# Join only matching masonry. The lime joints of clay bricks, the lower
# contrast bedding of dressed stones, and wet moss have very different edges.
BRICKS = {
    "bricks": ("b09c92", "9d887e"),
    "stone_bricks": ("525154", "605e5e"),
    "mossy_stone_bricks": ("4c4c3b", "5a5c44"),
    "deepslate_bricks": ("26262e", "303039"),
    "mud_bricks": ("5a402f", "694e3a"),
}


def bedding(name, boundary):
    """Carry actual bed joints across a join. Never smear pigment onto a brick face."""
    y, x = np.indices((16, 16))
    bond = LAYOUTS[name]
    seam = bond.joints(x, y)
    # CTM capitals describe an isolated inside corner. A corner does not
    # interrupt a straight bed that continues through the adjoining block.
    out = np.zeros((16, 16, 4), dtype=np.uint8)
    sides = (("l", x < 2), ("r", x >= 14), ("t", y == 0), ("b", y == 15))
    for letter, where in sides:
        if letter in boundary:
            continue
        # The lower edge is the bed itself. Only continue the heads of the
        # perpendicular joints, not a full horizontal stripe at every block.
        take = seam & where
        if letter == "b":
            take &= bond.joints(x, y - 1) | bond.joints(x, np.zeros_like(y))
        if letter in "lr":
            take &= np.isin(y, bond.beds)
        for i, rgb in enumerate(BRICKS[name]):
            dots = take & ((x + y) % 2 == i)
            out[dots, :3] = tuple(bytes.fromhex(rgb))
            out[dots, 3] = 255
    return out


def brickwork(d, name):
    path = ROOT + "22_mortar/" + name + "/"
    # Several CTM indices share a bed layout. Reference a single file rather
    # than packing an unused complete atlas for each masonry family.
    shared = {}
    tiles = []
    for boundary in BORDERS:
        rgba = bedding(name, boundary)
        if not rgba[..., 3].any():
            tiles.append("<skip>")
            continue
        data = png(Image.fromarray(rgba))
        token = shared.setdefault(data, str(len(shared)))
        d[path + token + ".png"] = data
        tiles.append(token)
    link(
        d,
        path,
        "overlay_ctm",
        " ".join(tiles),
        dict(
            matchBlocks=name,
            matchTiles=name,
            connect="block",
            orient="NONE",
            layer="cutout",
            prioritize="true",
        ),
    )


def natural_contacts(d, shapes=None):
    shapes = full_faces() if shapes is None else shapes
    notes = defaultdict(set)
    missing = (TERRAIN | set(BRICKS)) - shapes.keys()
    if missing:
        raise ValueError(
            f"Unrecognized block IDs in transition policy: {sorted(missing)}"
        )
    for tile in FIELDS:
        block = {"grass_block_top": "grass_block", "snow": "snow_block"}.get(tile, tile)
        if block not in TERRAIN:
            raise ValueError(block)
        repeat_block(d, block, tile)
        notes[block].add("continuous field")

    def contact(source, targets, kind, faces, level):
        targets = set(targets) - {source}
        if not targets:
            return
        if not ({source} | targets) <= TERRAIN:
            raise ValueError(source)
        fringe(d, source, targets, kind, faces, level)
        for name in {source} | targets:
            notes[name].add("natural ground")

    for i, key in enumerate(TURF):
        contact(
            key,
            TURF[i + 1 :] + SOIL + ROCK,
            "grass" if key in ("grass_block", "moss_block") else "soil",
            "top",
            i + 1,
        )
    for i, key in enumerate(SOIL):
        contact(key, SOIL[i + 1 :] + ROCK, "soil", "all", 7)
    for i, key in enumerate(ROCK):
        contact(key, ROCK[i + 1 :], "stone", "all", 9)
    for key in UNDERGROUND[:2]:
        contact(key, ("netherrack", "blackstone", "basalt"), "grass", "top", 5)
    contact(
        "netherrack",
        ("soul_sand", "soul_soil", "blackstone", "basalt"),
        "stone",
        "all",
        11,
    )
    for name in BRICKS:
        brickwork(d, name)
        notes[name].add("matching mortar")
    return {
        n: {
            "shape": form,
            "features": sorted(notes[n]) or ["native boundary"],
            "transition": "terrain"
            if n in TERRAIN
            else "bond"
            if n in BRICKS
            else "none",
        }
        for n, form in shapes.items()
    }
