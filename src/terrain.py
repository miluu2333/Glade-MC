"""Explicit 2.3 transition policy. Every source and target is on a short list.

There is no 'all opaque cubes' fallback. In particular, a slab, barrel, tool
station or metal block cannot receive a grass overlay just by having a full top.
"""

from collections import defaultdict
import re
import json
from zipfile import ZipFile

import numpy as np
from PIL import Image

from connections import BORDERS
from contacts import FIELDS, ROOT, fringe, full_faces, link, repeat_block
from courses import LAYOUTS
from pbr import png, jsbytes
from shore import contact_pixels

TURF = ("snow_block", "grass_block", "moss_block", "podzol", "mycelium")
SOIL = (
    "rooted_dirt",
    "coarse_dirt",
    "dirt",
    "gravel",
    "sand",
    "red_sand",
    "clay",
    "mud",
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
# Texture names differ from the corresponding block IDs in two cases.
FIELDS_BY_BLOCK = {
    {"grass_block_top": "grass_block", "snow": "snow_block"}.get(tile, tile): tile
    for tile in FIELDS
}


def borders():
    """Source, eligible neighbours, contour, visible faces and priority."""
    for i, key in enumerate(TURF):
        kind = "grass" if key in ("grass_block", "moss_block") else "soil"
        yield key, TURF[i + 1 :] + SOIL + ROCK, kind, "top", i + 1
    for i, key in enumerate(SOIL):
        # In 1.21.1 mud can receive a Continuity overlay but cannot emit it.
        if key != "mud":
            yield key, SOIL[i + 1 :] + ROCK, "soil", "all", 7
    for i, key in enumerate(ROCK):
        yield key, ROCK[i + 1 :] + ("mud",), "stone", "all", 9
    for key in UNDERGROUND[:2]:
        yield key, ("netherrack", "blackstone", "basalt"), "grass", "top", 5
    yield (
        "netherrack",
        ("soul_sand", "soul_soil", "blackstone", "basalt"),
        "stone",
        "all",
        11,
    )


def check_contacts(path):
    """Audit the finished archive in both directions, including stack filters."""
    expected = {src: (set(targets), faces) for src, targets, _, faces, _ in borders()}
    reached = set()
    edges = set()
    walls = set()
    regional = set()
    with ZipFile(path) as pack:
        for name in pack.namelist():
            if "/ctm/" not in name or not name.endswith(".properties"):
                continue
            rule = dict(
                line.split("=", 1)
                for line in pack.read(name).decode("ascii").splitlines()
                if line
            )
            targets = set(rule.get("matchBlocks", "").split())
            if not targets or not name.startswith(ROOT):
                raise ValueError(name)
            method = rule["method"]
            faces = rule.get("faces", "all")
            if method == "overlay":
                source = rule.get("connectBlocks")
                if (
                    source not in TERRAIN
                    or not targets <= TERRAIN
                    or source in targets
                    or expected.pop(source, None) != (targets, faces)
                    or "matchTiles" in rule
                    or "connectTiles" in rule
                    or rule.get("tiles") != "0-16"
                ):
                    raise ValueError(name)
                edges.update((source, t) for t in targets)
                reached.update(targets | {source})
            elif method == "overlay_ctm":
                if (
                    len(targets) != 1
                    or not targets <= BRICKS.keys()
                    or walls & targets
                    or faces != "all"
                    or rule.get("connect") != "block"
                    or "connectBlocks" in rule
                    or "connectTiles" in rule
                    or len(rule.get("tiles", "").split()) != 47
                    or rule["tiles"].split()[0] != "<skip>"
                ):
                    raise ValueError(name)
                if rule.get("matchTiles") != rule["matchBlocks"]:
                    raise ValueError(name)
                walls.update(targets)
            elif method == "repeat":
                block = rule["matchBlocks"]
                if (
                    block not in FIELDS_BY_BLOCK
                    or block in regional
                    or block not in TERRAIN
                    or rule.get("matchTiles") != FIELDS_BY_BLOCK[block]
                    or "connectBlocks" in rule
                    or "connectTiles" in rule
                    or faces != ("top" if block == "grass_block" else "all")
                    or (rule.get("width"), rule.get("height")) != ("3", "3")
                    or rule.get("tiles") != "0-8"
                ):
                    raise ValueError(name)
                regional.update(targets)
            else:
                raise ValueError((name, method))
        if (
            expected
            or regional != FIELDS_BY_BLOCK.keys()
            or walls != BRICKS.keys()
            or reached | regional != TERRAIN
        ):
            raise ValueError("Incomplete transition inventory")
        if any((b, a) in edges for a, b in edges):
            raise ValueError("Two competing donors")
        rules = json.loads(pack.read("pack.mcmeta")).get("filter", {}).get("block", [])
        for entry in rules:
            re.compile(entry["path"])
    return dict(
        terrain=len(reached | regional),
        linked_pairs=len(edges),
        fields=len(regional),
        mortar=sorted(walls),
    )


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
    from carving import direct_item, direct_state

    # Mud bricks normally pick a mirrored variant. Its different UV origin
    # would break both the joint bed and the recessed geometry in courses.py.
    direct_state(d, name)
    direct_item(d, name)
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


def turf_bed(d):
    """A soil bed just below the sod, inset one eighth of a texel.

    The grass colour and the biome overlay remain on the outer face.
    This single upward-facing return only catches a grazing sample at the
    border of two separate meshes. No side wall crosses into the neighbour.
    """
    from models import entry

    path = entry("block/grass_block")
    if path not in d:
        return
    turf = json.loads(d[path])
    turf["elements"].append(
        {
            "from": [0, 15.875, 0],
            "to": [16, 15.875, 16],
            "faces": {
                "up": {"texture": "#soil", "uv": [0, 0, 16, 16], "cullface": "up"}
            },
        }
    )
    d[path] = jsbytes(turf)


def natural_contacts(d, shapes=None):
    turf_bed(d)
    shapes = full_faces() if shapes is None else shapes
    notes = defaultdict(set)
    missing = (TERRAIN | set(BRICKS)) - shapes.keys()
    if missing:
        raise ValueError(
            f"Unrecognized block IDs in transition policy: {sorted(missing)}"
        )
    for block, tile in FIELDS_BY_BLOCK.items():
        if block not in TERRAIN:
            raise ValueError(block)
        repeat_block(d, block, tile, carved=True)
        notes[block].add("continuous field")

    relations = {}
    for source, adjacent, kind, faces, level in borders():
        targets = set(adjacent)
        if not targets or source in targets or not ({source} | targets) <= TERRAIN:
            raise ValueError(source)
        fringe(d, source, targets, kind, faces, level, draw=contact_pixels)
        relations[source] = {"faces": faces, "onto": sorted(targets)}
        for name in {source} | targets:
            notes[name].add("natural ground")
    for name in BRICKS:
        brickwork(d, name)
        notes[name].add("matching mortar")
        relations[name] = {"faces": "all", "onto": [name]}
    return {
        n: {
            "shape": "entity" if n in ("item_frame", "glow_item_frame") else form,
            "features": sorted(notes[n]) or ["native boundary"],
            **({"border": relations[n]} if n in relations else {}),
            "transition": "terrain"
            if n in TERRAIN
            else "bond"
            if n in BRICKS
            else "none",
        }
        for n, form in shapes.items()
    }
