"""Native texture slots with hand-placed seams, clusters and crystal faces.

A broad iron flake under a thin lip, a split copper lens and an emerald
prism have different outlines and cleavage. Each window selects a complete
feature; colour thresholds never decide the height or placement of a vertex.
"""

from carving import Carving, FULL, direct_item, direct_state
from models import DIRS

# (left, top, right, bottom, exposed height) in sixteenths of one block.
# Coal and iron follow the bedding. Copper is faulted into two crusts.
# Paired deep deposits share a geological plan rather than a second noise map.
SEAMS = {
    "iron": (
        (1.3, 2.3, 4.7, 3.9, 0.25),
        (10.2, 1.3, 13.8, 2.8, 0.27),
        (4.4, 4.25, 9.3, 6.8, 0.48),
        (9.3, 4.8, 11.65, 6.4, 0.26),
        (2.25, 8.2, 6.8, 10.85, 0.34),
        (9.1, 8.15, 12.6, 9.85, 0.29),
        (8.35, 11.35, 14.65, 13.8, 0.45),
        (1.3, 13.2, 3.9, 14.8, 0.2),
    ),
    "coal": (
        (5.3, 2.25, 8.7, 4.4, 0.19),
        (8.7, 2.8, 10.9, 4.82, 0.29),
        (3.4, 7.25, 7.8, 9.74, 0.32),
        (10.2, 6.1, 12.8, 7.9, 0.21),
        (2.2, 12.24, 6.74, 13.8, 0.18),
        (10.34, 12.3, 12.82, 13.86, 0.27),
    ),
    "gold": (
        (4.28, 2.4, 7.26, 5.9, 0.37),
        (5.3, 5.9, 8.86, 8.84, 0.56),
        (12.25, 2.3, 14.81, 4.76, 0.28),
        (2.23, 8.35, 3.75, 9.7, 0.23),
        (9.3, 10.3, 12.5, 13.3, 0.49),
        (12.5, 11.6, 14.88, 13.78, 0.31),
        (1.35, 12.3, 5.78, 14.7, 0.32),
    ),
    "copper": (
        (3.4, 3.2, 6.6, 5.8, 0.34),
        (6.6, 3.85, 8.78, 5.8, 0.2),
        (9.32, 6.44, 12.5, 9.66, 0.47),
        (12.5, 6.3, 14.78, 9.0, 0.26),
        (1.4, 8.4, 5.7, 10.72, 0.33),
        (5.47, 11.35, 9.65, 13.69, 0.38),
    ),
    "lapis": (
        (2.1, 2.23, 5.55, 3.88, 0.22),
        (3.4, 5.23, 7.7, 6.82, 0.31),
        (10.25, 5.2, 11.87, 6.57, 0.17),
        (1.25, 7.43, 2.85, 8.76, 0.21),
        (7.35, 8.28, 11.7, 10.8, 0.51),
        (13.22, 9.3, 14.87, 12.56, 0.29),
        (2.25, 10.2, 4.9, 11.82, 0.24),
        (4.36, 12.45, 6.82, 14.8, 0.26),
        (8.1, 12.28, 10.9, 13.83, 0.3),
    ),
    "emerald": (
        (2.07, 2.1, 3.9, 3.9, 0.31),
        (4.32, 4.45, 8.76, 8.49, 0.77),
        (10.19, 2.23, 11.8, 3.9, 0.26),
        (1.05, 8.2, 2.86, 9.84, 0.31),
        (13.14, 7.11, 14.91, 8.81, 0.33),
        (8.72, 10.3, 12.6, 13.53, 0.61),
        (4.18, 13.12, 5.85, 14.95, 0.24),
    ),
    "diamond": (
        (3.3, 5.32, 8.36, 7.85, 0.5),
        (7.2, 3.14, 9.8, 4.84, 0.34),
        (10.31, 5.26, 11.85, 7.64, 0.32),
        (12.26, 2.09, 13.76, 3.8, 0.27),
        (1.21, 8.2, 3.77, 9.82, 0.31),
        (7.26, 8.19, 11.45, 10.8, 0.47),
        (8.45, 11.3, 13.62, 14.7, 0.65),
        (2.35, 13.15, 4.8, 14.81, 0.23),
    ),
    "redstone": (
        (3.32, 2.43, 7.3, 5.16, 0.34),
        (6.1, 5.16, 9.78, 6.76, 0.43),
        (1.29, 7.44, 3.75, 9.63, 0.19),
        (12.13, 5.1, 13.83, 6.37, 0.22),
        (9.51, 7.39, 12.52, 10.38, 0.48),
        (12.52, 8.5, 14.68, 10.69, 0.23),
        (3.48, 11.44, 6.78, 14.65, 0.42),
        (6.78, 12.34, 8.31, 14.56, 0.21),
    ),
    "nether_gold": (
        (3.12, 3.3, 5.76, 5.7, 0.35),
        (10.16, 2.22, 11.78, 3.8, 0.2),
        (11.25, 5.2, 12.9, 7.7, 0.24),
        (3.14, 9.23, 4.93, 10.83, 0.21),
        (7.28, 11.2, 9.7, 13.8, 0.43),
    ),
    "nether_quartz": (
        (3.4, 2.16, 5.63, 4.5, 0.3),
        (5.63, 3.28, 7.6, 5.7, 0.48),
        (7.6, 4.62, 9.87, 6.8, 0.29),
        (3.34, 8.85, 6.12, 11.63, 0.55),
        (6.12, 7.48, 8.72, 9.78, 0.64),
        (8.72, 5.92, 11.44, 8.13, 0.39),
        (12.47, 6.44, 14.61, 10.66, 0.34),
        (7.33, 10.4, 9.71, 14.76, 0.37),
    ),
}

ORES = {
    prefix + kind + "_ore": kind
    for kind in SEAMS
    for prefix in (("",) if kind.startswith("nether") else ("", "deepslate_"))
}

# Chunk boundaries describe compacted stock, including the part cut by an
# edge of the block. Do not apply the same slab pattern to ore and ingots.
STOCKPILES = {
    "raw_iron_block": (
        (0.18, 7.12, 3.79, 10.6, 0.38),
        (4.25, 3.41, 8.88, 6.8, 0.54),
        (7.47, 0.14, 12.6, 1.96, 0.19),
        (13.1, 1.28, 15.84, 3.9, 0.26),
        (10.46, 4.02, 15.32, 7.24, 0.46),
        (6.87, 9.17, 11.27, 13.24, 0.66),
        (11.4, 12.53, 15.8, 15.76, 0.34),
        (3.19, 14.08, 6.75, 15.86, 0.23),
    ),
    "raw_copper_block": (
        (0.24, 3.41, 5.63, 7.36, 0.51),
        (6.23, 0.16, 9.83, 3.84, 0.46),
        (11.34, 0.23, 15.62, 3.29, 0.27),
        (8.28, 4.16, 11.87, 7.3, 0.32),
        (5.37, 7.5, 8.84, 10.81, 0.63),
        (1.42, 12.34, 5.78, 15.84, 0.45),
        (10.28, 11.73, 14.52, 14.83, 0.39),
    ),
    "raw_gold_block": (
        (0.23, 0.17, 3.27, 4.6, 0.41),
        (4.76, 0.33, 9.7, 5.76, 0.6),
        (11.4, 0.12, 15.7, 3.67, 0.23),
        (11.16, 4.27, 14.86, 7.98, 0.47),
        (1.28, 6.43, 5.49, 9.74, 0.39),
        (8.24, 8.37, 12.68, 11.76, 0.59),
        (0.21, 11.29, 4.33, 14.64, 0.43),
        (6.34, 11.35, 8.17, 13.78, 0.26),
        (11.18, 12.2, 15.79, 15.8, 0.38),
    ),
    "coal_block": (
        (0.21, 0.31, 3.81, 2.41, 0.24),
        (2.16, 3.25, 9.78, 6.92, 0.37),
        (12.23, 0.24, 15.84, 4.32, 0.26),
        (5.82, 7.56, 12.84, 10.34, 0.35),
        (1.28, 11.72, 8.7, 15.42, 0.28),
        (10.23, 11.04, 15.78, 15.6, 0.32),
    ),
}
STORAGE = frozenset(STOCKPILES) | {"redstone_block", "lapis_block"}


def nodule(b, f, role, data, profile, flip):
    """Three connected terraces sharing a single mineral face and UV origin."""
    x, y, X, Y, h = data
    w, t = X - x, Y - y
    if profile == "leaf":
        a, c = 0.17 * w, 0.18 * t
        dx, dy = 0.2 * w, 0.16 * t
    elif profile == "prism":
        a, c = 0.22 * w, 0.22 * t
        dx, dy = 0.22 * w, 0.22 * t
    elif profile == "rod":
        a, c = 0.14 * w, 0.27 * t
        dx, dy = 0.28 * w, 0.27 * t
    else:
        a, c = 0.3 * w, 0.28 * t
        dx, dy = 0.12 * w, 0.23 * t
    if flip:
        a, dx = dx, a
    put = b.put
    put(f, role, (x + a, y, X - dx, y + c), -h * 0.76, 0, walls="ltr")
    put(f, role, (x, y + c, X, Y - dy), -h, 0)
    put(f, role, (x + dx, Y - dy, X - a, Y), -h * 0.64, 0, walls="lbr")
    if profile == "prism" and h > 0.4:
        # A cut table surrounded by sloping facets on a single exposed lens.
        seat = (x + 0.14 * w, y + c + 0.01, X - 0.14 * w, Y - dy - 0.01)
        table, z = b.slope(f, "crystal bevel", seat, min(0.32, 0.12 * t), -h)
        put(f, "crystal table", table, z)
    elif profile == "leaf" and h > 0.3:
        put(
            f,
            "cleavage lip",
            (x + 0.09 * w, y + 0.33 * t, X - 0.21 * w, y + 0.54 * t),
            -h - 0.09,
            -h,
        )
    elif profile == "rod":
        put(
            f,
            "quartz ridge",
            (x + 0.29 * w, y + 0.31 * t, X - 0.23 * w, Y - 0.31 * t),
            -h - 0.14,
            -h,
        )


def minerals(d, ledger):
    for key in (*ORES, *STOCKPILES, "lapis_block", "redstone_block"):
        b = Carving(key)
        for f in DIRS:
            if key == "lapis_block":
                # Saw-polished stone. Retain the irregular internal streaks.
                lip = b.frame(f, "lapis arris", FULL, 0.35, 0, 0.26)
                pad, z = b.slope(f, "polished break", lip, 0.66, 0.26)
                b.put(f, "polished lapis field", pad, z)
            elif key == "redstone_block":
                groove = b.frame(f, "pressed edge", FULL, 0.8, 0, 0.38)
                core, z = b.slope(f, "crystalline shoulder", groove, 1.18, 0.38)
                b.put(f, "compacted dust", core, z)
                for j, (x, y, X, Y) in enumerate(
                    ((3, 3, 6, 5.6), (9, 5.8, 13, 8.6), (4, 9, 9, 12))
                ):
                    # Separated grains on the broken face, without a glow map.
                    b.put(f, "inlaid grain", (x, y, X, Y), z - 0.08 - 0.06 * j, z)
            else:
                form = ORES.get(key, key[4:-6] if key.startswith("raw_") else "coal")
                b.put(f, "host rock" if key in ORES else "compacted stock", FULL, 0)
                plan = SEAMS[form] if key in ORES else STOCKPILES[key]
                profile = {
                    "iron": "leaf",
                    "coal": "leaf",
                    "emerald": "prism",
                    "diamond": "prism",
                    "nether_quartz": "rod",
                }.get(form, "lump")
                for j, spec in enumerate(plan):
                    nodule(
                        b,
                        f,
                        form.replace("_", " ") + " " + profile,
                        spec,
                        profile,
                        j % 2,
                    )
        b.finish(d, ledger)
        direct_state(d, key)
        direct_item(d, key)
