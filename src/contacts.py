"""Joined edges for Java 1.21.1. Reuse the CTM, pane and grate code from 2.1.

A joint is local to the visible face. No world shader, lighting hook, or mod
code ships in a pack. Optional Continuity rules are ordered before replacements.
"""

import io
from collections import defaultdict
from functools import lru_cache

import numpy as np
from PIL import Image

import local
from connections import BLEED, BORDERS, DYES, PATINA, connected, marked
from courses import LAYOUTS, PLANKS
from icons import seed
from models import resolve
from pbr import jsbytes, maps, png
from validate import refs

ROOT = local.a + "optifine/ctm/grove/"
# Palette centre, grain amplitude, and predominant direction. The 48px patch
# wraps in both directions before subdivision, not within individual blocks.
FIELDS = {
    "grass_block_top": ("959595", 17, "turf"),
    "stone": ("7e7e7e", 10, "ledge"),
    "andesite": ("88888a", 15, "stone"),
    "diorite": ("bfbdbe", 29, "crystal"),
    "granite": ("966856", 20, "crystal"),
    "tuff": ("6d6e68", 17, "stone"),
    "dirt": ("866044", 21, "soil"),
    "coarse_dirt": ("77563b", 23, "soil"),
    "sand": ("dbcfa3", 8, "sand"),
    "red_sand": ("be6824", 8, "sand"),
    "gravel": ("837e7c", 17, "crystal"),
    "mud": ("3d3a3e", 6, "stone"),
    "clay": ("a1a6b3", 7, "stone"),
    "moss_block": ("596f2d", 12, "turf"),
    "snow": ("f6fbfd", 3, "sand"),
    "netherrack": ("632627", 14, "stone"),
    "end_stone": ("dddf9f", 15, "stone"),
}
WOOD = dict(
    zip(
        PLANKS,
        "a2824e 745431 c1ae78 a17450 a85932 422b16 783732 e4b3af c1a14b 663047 2b6863".split(),
        strict=True,
    )
)
TRIM = {
    "smooth_stone": "a5a5a5",
    "polished_andesite": "848688",
    "polished_diorite": "c1c1c3",
    "polished_granite": "9b6a59",
    "polished_tuff": "6b6f6b",
    "polished_deepslate": "494951",
}
ADDITIONAL = {
    "podzol_top": "61421d",
    "mycelium_top": "706566",
    "deepslate": "505054",
    "blackstone": "2a242a",
    "cobblestone": "7e7e7e",
    "cobbled_deepslate": "4c4c51",
    "sandstone": "dacf9e",
    "red_sandstone": "b86220",
    "calcite": "dedede",
    "basalt": "48494d",
    "stone_bricks": "777774",
    "bricks": "9b6353",
    "packed_mud": "8e6a50",
    "mossy_cobblestone": "6e795c",
    "mud_bricks": "876750",
    "rooted_dirt": "8f674b",
    "soul_sand": "503c31",
    "soul_soil": "49362c",
    "deepslate_bricks": "45454b",
    "crimson_nylium": "842227",
    "warped_nylium": "167f84",
    "dirt_path_top": "947043",
    "terracotta": "985e44",
}
BY_BLOCK = {
    "grass_block": "grass_block_top",
    "snow_block": "snow",
    "podzol": "podzol_top",
    "mycelium": "mycelium_top",
    "dirt_path": "dirt_path_top",
}


@lru_cache(None)
def patch(tile):
    if tile in FIELDS:
        color, contrast, kind = FIELDS[tile]
    else:
        color = (WOOD | TRIM | ADDITIONAL)[tile]
        kind = "wood" if tile in WOOD else "stone"
        contrast = 8 if tile not in ADDITIONAL else 13
    rng = np.random.default_rng(seed("glade_terrace_" + tile))

    def noise():
        return rng.normal(size=(48, 48))

    def smooth(arr, axis):
        return (np.roll(arr, -1, axis) + np.roll(arr, 1, axis) + arr * 2) * 0.25

    raw = noise()
    field = smooth(smooth(noise(), 0), 1)
    if kind == "ledge":
        detail = smooth(smooth(noise(), 1), 1) + field * 0.76 + raw * 0.25
    elif kind == "turf":
        detail = smooth(noise(), 0) * 0.62 + field * 0.91 + raw * 0.51
    elif kind == "soil":
        detail = field + raw * 0.59
    elif kind == "wood":
        detail = smooth(raw, 1) * 0.64 + smooth(field, 1) * 0.36
    elif kind == "sand":
        detail = raw * 0.62 + field * 0.55
    else:
        detail = raw * (0.6 if kind == "crystal" else 0.35) + field
    # Fewer value steps than a photograph. Clusters retain the original pixel pitch.
    noise_level = np.clip(np.round(detail / np.std(detail) * 1.27) / 1.27, -2.2, 2.2)
    offset = noise_level * contrast
    if kind == "wood":
        offset += np.take([8, 2, -3, -27], np.indices((48, 48))[0] % 4)
    col = np.array(list(bytes.fromhex(color)))
    rgb = col + offset[:, :, None]
    if kind == "soil":
        stone = (noise() > 1.84) & (noise_level > -0.7)
        rgb = np.where(stone[:, :, None], (113 + noise_level * 21)[:, :, None], rgb)
    if tile == "granite":
        rgb[:, :, 0] -= np.maximum(0, noise_level) * 9
        rgb[:, :, 2] += np.maximum(0, noise_level) * 14
    if tile == "moss_block":
        rgb[:, :, 2] -= np.maximum(0, noise_level) * 6
    return np.clip(np.rint(rgb), 0, 255).astype("uint8")


def full_faces():
    """Distinguish full occluders, full states of slabs, and special/partial shapes."""

    @lru_cache(None)
    def complete(ref):
        m = resolve({}, ref)
        return any(
            e.get("from") == [0, 0, 0]
            and e.get("to") == [16, 16, 16]
            and len(e.get("faces", {})) == 6
            for e in m.get("elements", ())
        )

    out = {}
    for p in sorted(local.paths):
        if not p.startswith(local.a + "blockstates/") or not p.endswith(".json"):
            continue
        key = p.rsplit("/", 1)[-1][:-5]
        hits = [complete(k) for k in set(refs(local.orig(p)))]
        out[key] = "cube" if hits and all(hits) else "partial" if any(hits) else "other"
    return out


def link(d, directory, method, tiles, options):
    d[directory + "surface.properties"] = (
        f"method={method}\ntiles={tiles}\n"
        + "".join(f"{k}={v}\n" for k, v in options.items())
    ).encode("ascii")


def repeat_block(d, block, tile, *, carved=False):
    path = ROOT + "30_field/" + tile + "/"
    options = dict(
        matchBlocks=block,
        matchTiles=tile,
        orient="NONE",
        width=3,
        height=3,
        prioritize="false",
    )
    if block == "grass_block":
        options["faces"] = "top"
        d[local.a + "blockstates/grass_block.json"] = jsbytes(
            {
                "variants": {
                    "snowy=false": {"model": "block/grass_block"},
                    "snowy=true": {"model": "block/grass_block_snow"},
                }
            }
        )
    # Vanilla rotates grass, dirt and stone randomly. A continuous material has
    # one UV frame, otherwise the nine related tiles turn in nine directions.
    elif block != "snow_block":
        d[local.a + "blockstates/" + block + ".json"] = jsbytes(
            {"variants": {"": {"model": "block/" + block}}}
        )
    link(d, path, "repeat", "0-8", options)
    rgb = patch(tile)
    if carved:
        from sediment import colour

        rgb = colour(tile, rgb)
    field = Image.fromarray(rgb)
    # Derivatives at a join depend on the actual pixel in the next tile. A
    # per-tile wrap or per-tile contrast stretch would put a line in the light.
    channels = {"": field}
    for name, raw in maps(path + "0.png", field, grove=True, carved=carved).items():
        channels[name[len(path) + 1 : -4]] = Image.open(io.BytesIO(raw)).convert("RGBA")
    for index in range(9):
        y, x = divmod(index, 3)
        for suffix, pixels in channels.items():
            d[path + str(index) + suffix + ".png"] = png(
                pixels.crop((x * 16, y * 16, x * 16 + 16, y * 16 + 16))
            )


def dressed(d, key):
    path = ROOT + "40_dressed/" + key + "/"
    link(
        d,
        path,
        "ctm",
        "0-46",
        dict(matchBlocks=key, matchTiles=key, connect="block", prioritize="false"),
    )
    for i, edges in enumerate(BORDERS):
        p = patch(key)[:16, :16].astype("i2")
        for y in range(16):
            for x in range(16):
                if marked(edges, x, y):
                    p[y, x] += -17 if x == 15 or y == 15 else 13
        d[path + str(i) + ".png"] = png(
            Image.fromarray(np.clip(p, 0, 255).astype("uint8"))
        )


def edge_mask(edges, kind, key):
    y, x = np.indices((16, 16))
    rng = np.random.default_rng(seed("grove-contact:" + key))
    mask = np.zeros((16, 16), bool)
    for side, dist, axis in zip("lrtb", (x, 15 - x, y, 15 - y), (y, y, x, x)):
        if side not in edges:
            continue
        line = rng.integers(0, 17, 16)
        if kind == "wood":
            # A board end interleaves by a few pixels, exactly level with the course.
            # Never brush a wooden fuzz across a horizontal bed.
            width = (
                (1 + ((axis // 4 + int(side == "r")) % 2) * 2) if side in "lr" else 0
            )
        elif kind == "grass":
            width = (1 + (line > 4) + (line > 10) + (line > 14))[axis]
        elif kind == "stone":
            width = ((line > 3).astype(int) + (line > 10) + (line > 14))[axis]
        else:
            width = (1 + (line > 7) + (line > 14))[axis]
        mask |= dist < width
    for corner, dist in zip("ABCD", (x + y, 15 - x + y, x + 15 - y, 30 - x - y)):
        if corner in edges and kind != "wood":
            mask |= dist < (4 if kind == "grass" else 2)
    return mask


def fringe(d, key, targets, kind, faces="all", priority=15, *, draw=None):
    targets = sorted(set(targets) - {key})
    if not targets:
        return
    tile = BY_BLOCK.get(key, key)
    path = ROOT + f"{priority:02d}_{faces}/" + tile + "/"
    options = dict(
        matchBlocks=" ".join(targets),
        connectBlocks=key,
        faces=faces,
        layer="cutout",
        prioritize="true",
    )
    if key == "grass_block":
        options.update(tintIndex=0, tintBlock="grass_block")
    link(d, path, "overlay", "0-16", options)
    rgb = patch(tile)[:16, :16]
    for i, edges in enumerate(BLEED):
        if draw is not None:
            d[path + str(i) + ".png"] = png(Image.fromarray(draw(key, edges, rgb)))
            continue
        m = edge_mask(edges, kind, key)
        z = np.zeros((16, 16, 4), dtype="uint8")
        z[m, :3] = rgb[m]
        z[m, 3] = 255
        d[path + str(i) + ".png"] = png(Image.fromarray(z))


def contacts(d):
    data = full_faces()
    annotated = defaultdict(set)

    def mark(names, reason):
        for n in names:
            if n not in data:
                raise ValueError(f"Unknown contact block {n}")
            annotated[n].add(reason)

    connected(d, "glass", "b8e2ec")
    for dye, color in DYES.items():
        connected(d, dye + "_stained_glass", color)
    for kind, color in PATINA.items():
        connected(d, kind + "copper_grate", color, True)
    glass = {"glass", *(c + "_stained_glass" for c in DYES)}
    grate = {pre + kind + "copper_grate" for pre in ("", "waxed_") for kind in PATINA}
    mark(glass | {c + "_pane" for c in glass} | grate, "47-way frame")
    for name in TRIM:
        dressed(d, name)
    mark(TRIM, "47-way dressed stone")
    mark(LAYOUTS, "course mesh")
    mark({w.removesuffix("_planks") + "_slab" for w in PLANKS}, "course mesh")
    for tile in FIELDS:
        key = {"grass_block_top": "grass_block", "snow": "snow_block"}.get(tile, tile)
        repeat_block(d, key, tile)
        mark([key], "3x3 field")
    # Never stamp full-face overlays through glass, foliage, emissive openings or moving parts.
    skip = (
        glass
        | grate
        | {
            "tinted_glass",
            "beacon",
            "spawner",
            "trial_spawner",
            "vault",
            "slime_block",
            "honey_block",
            "ice",
            "frosted_ice",
            "sea_lantern",
            "glowstone",
            "shroomlight",
        }
    )
    full = {k for k, v in data.items() if v == "cube"}
    earth = (
        full
        - skip
        - {k for k in full if k.endswith(("_leaves", "_bulb", "_froglight"))}
    )
    doubling = {k for k, v in data.items() if v == "partial" and k.endswith("_slab")}
    # Full double slabs have the same top plane as full blocks.
    doubles = {k + ":type=double" for k in doubling}
    mark(doubling, "double slab ground contact")
    mark(earth, "natural ground contact")
    for order, block in enumerate(
        ("snow_block", "grass_block", "moss_block", "podzol", "mycelium")
    ):
        fringe(
            d,
            block,
            (
                earth
                - set(
                    ("snow_block", "grass_block", "moss_block", "podzol", "mycelium")[
                        :order
                    ]
                )
            )
            | doubles,
            "grass" if block in ("grass_block", "moss_block") else "soil",
            "top",
            1 + order,
        )
    grounds = [
        "rooted_dirt",
        "coarse_dirt",
        "dirt",
        "mud",
        "gravel",
        "sand",
        "red_sand",
        "clay",
        "packed_mud",
    ]
    # Edges on a vertical cut use sediment. Grass on a side is already built into the block.
    rocks = """stone andesite diorite granite tuff calcite deepslate cobblestone cobbled_deepslate
             blackstone basalt sandstone red_sandstone""".split()
    walls = """bricks stone_bricks mossy_stone_bricks cracked_stone_bricks mud_bricks mossy_cobblestone
             terracotta deepslate_bricks smooth_stone polished_deepslate polished_tuff""".split()
    mine = {k for k in full if k.endswith("_ore") or k.startswith("infested_")}
    mark(mine, "rock contact")
    for i, key in enumerate(grounds):
        fringe(
            d, key, grounds[i + 1 :] + rocks + walls + list(PLANKS), "soil", "all", 7
        )
    for i, key in enumerate(rocks):
        fringe(d, key, set(rocks[i + 1 :] + walls) | mine, "stone", "all", 9)
    for i, key in enumerate(walls):
        if key in ADDITIONAL:
            fringe(d, key, walls[i + 1 :], "stone", "all", 11)
    mark(grounds + rocks + walls, "sediment / masonry contact")
    for i, key in enumerate(PLANKS):
        fringe(d, key, PLANKS[i + 1 :], "wood", "all", 12)
    mark(PLANKS, "staggered end joints")
    for key in ("warped_nylium", "crimson_nylium"):
        fringe(
            d,
            key,
            [
                "netherrack",
                "basalt",
                "blackstone",
                "nether_quartz_ore",
                "nether_gold_ore",
            ],
            "grass",
            "top",
            5,
        )
    fringe(
        d,
        "netherrack",
        [
            "soul_sand",
            "soul_soil",
            "blackstone",
            "basalt",
            "nether_bricks",
            "nether_quartz_ore",
            "nether_gold_ore",
        ],
        "stone",
    )
    fringe(
        d, "end_stone", ["end_stone_bricks", "purpur_block", "purpur_pillar"], "stone"
    )
    mark(
        {
            "end_stone",
            "end_stone_bricks",
            "purpur_block",
            "purpur_pillar",
            "warped_nylium",
            "crimson_nylium",
            "netherrack",
            "soul_sand",
            "soul_soil",
            "nether_bricks",
        },
        "dimension terrain",
    )
    for n in data:
        if n.endswith("_leaves"):
            annotated[n].add("canopy overlap")
        if n.endswith(("_stairs", "_wall", "_fence", "_fence_gate", "_pane", "_rail")):
            annotated[n].add("native connected states")
        if not annotated[n]:
            annotated[n].add("preserve shape / native boundary")
    return {n: {"shape": data[n], "features": sorted(annotated[n])} for n in data}
