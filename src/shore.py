"""Contact pixels. Each material has its own way of crossing a boundary."""

import numpy as np

from icons import seed

# Outer → inner. Entries are widths in pixels, not brightness. The different
# footprints stay at 16px resolution including at the centre of a long beach.
PROFILES = {
    "blade": (2, 2, 3, 2, 4, 2, 1, 2, 3, 3, 2, 1, 2, 3, 2, 1),
    "moss": (1, 2, 3, 3, 2, 2, 3, 4, 4, 3, 2, 1, 1, 2, 2, 1),
    "powder": (1, 1, 2, 3, 3, 3, 2, 2, 1, 1, 1, 2, 2, 2, 1, 1),
    "needle": (1, 1, 1, 2, 1, 1, 1, 1, 3, 1, 2, 2, 1, 1, 1, 2),
    "root": (2, 2, 1, 2, 3, 2, 2, 2, 1, 1, 3, 2, 1, 1, 2, 2),
    "pebble": (1, 1, 2, 2, 1, 2, 1, 1, 1, 2, 2, 1, 1, 2, 2, 1),
    "grain": (1, 2, 1, 1, 1, 1, 2, 1, 2, 1, 1, 2, 2, 1, 1, 1),
    "clump": (1, 2, 2, 1, 1, 2, 3, 2, 1, 1, 2, 2, 2, 1, 2, 1),
    "scree": (0, 1, 1, 1, 0, 0, 2, 2, 2, 1, 0, 1, 1, 2, 2, 0),
    "vein": (1, 1, 2, 1, 1, 1, 0, 1, 2, 2, 0, 0, 1, 1, 0, 1),
    "bed": (0, 0, 1, 1, 1, 2, 2, 1, 1, 0, 0, 1, 1, 1, 1, 0),
}

KINDS = {
    "grass_block": "blade",
    "moss_block": "moss",
    "snow_block": "powder",
    "mycelium": "needle",
    "podzol": "needle",
    "crimson_nylium": "root",
    "warped_nylium": "root",
    "coarse_dirt": "pebble",
    "dirt": "clump",
    "rooted_dirt": "root",
    "gravel": "pebble",
    "sand": "grain",
    "red_sand": "grain",
    "clay": "powder",
    "stone": "bed",
    "andesite": "scree",
    "granite": "vein",
    "diorite": "vein",
    "tuff": "scree",
    "calcite": "vein",
    "cobblestone": "scree",
    "cobbled_deepslate": "scree",
    "deepslate": "bed",
    "blackstone": "bed",
    "basalt": "vein",
    "sandstone": "bed",
    "red_sandstone": "bed",
    "netherrack": "scree",
}


def contact_pixels(name, edges, rgb):
    """The same contour must survive adding a neighbour on a different side."""
    kind = KINDS[name]
    profile = np.asarray(PROFILES[kind])
    y, x = np.indices((16, 16))
    hit = np.zeros((16, 16), bool)
    tip = np.zeros_like(hit)
    grain = np.zeros_like(hit)
    for side, distance, along in zip("lrtb", (x, 15 - x, y, 15 - y), (y, y, x, x)):
        if side not in edges:
            continue
        phase = seed("glade:bank:" + name + side)
        w = np.roll(profile if phase % 2 else profile[::-1], phase % 16)[along]
        hit |= distance < w
        tip |= (distance == w - 1) & (w >= 2)
        if name == "snow_block":
            # Leave a few flecks beyond a wind-broken edge. A continuous
            # white strip hides the meeting of the two underlying soils.
            along_bank = (along + phase) % 16
            grain |= np.isin(along_bank,(2,6,7,12)) & (distance == np.minimum(4,w+1))
        elif kind == "blade":
            grain |= ((along+phase)%9==2) & (distance==np.minimum(4,w+1))
        if kind in ("pebble", "grain", "needle", "root", "scree", "clump"):
            # A few individual grains ahead of the bank, with clean space
            # between them. Keep compact angular stone edges mostly straight.
            trail = (along + phase % 13) % 13
            dots = (trail == 2) | (trail == (8 if kind in ("grain", "pebble") else 2))
            grain |= dots & (distance == np.minimum(4, w + 1))
    for corner, distance in zip("ABCD", (x + y, 15 - x + y, x + 15 - y, 30 - x - y)):
        if corner in edges:
            hit |= distance < (3 if kind in ("blade", "moss", "root", "powder") else 2)
    # Muted contact edge, retaining biome tint for grass. No alpha blend or
    # coloured glow; use an actual cutout that survives the default renderer.
    delta = np.zeros((16, 16), int)
    if kind in ("blade", "moss", "root"):
        delta[tip] = 9
    if kind in ("scree", "bed", "clump", "pebble", "vein"):
        delta[tip] = -6
    delta[grain & ~hit] = 7
    hit |= grain
    ink = np.zeros((16, 16, 4), dtype=np.uint8)
    ink[hit, :3] = np.clip(rgb.astype(int) + delta[..., None], 0, 255)[hit]
    ink[hit, 3] = 255
    return ink
