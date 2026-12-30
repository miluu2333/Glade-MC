"""Per-material relief for a 3 by 3 terrain repeat. No block model extrusions."""

from functools import lru_cache

import numpy as np

from icons import seed

# area density, height of the bed, crest height, strength of the local normal
STRATA = {
    "gravel": (232, 199, 251, 0.97),
    "coarse_dirt": (151, 207, 250, 0.92),
    "dirt": (111, 219, 247, 0.72),
    "grass_block_top": (185, 230, 251, 0.66),
    "snow": (69, 234, 250, 0.48),
}


@lru_cache(maxsize=len(STRATA))
def deposits(tile):
    """Stamp overlapping pebbles, irregular clods, tufts and shallow snow pockets.

    Work on a torus. A cluster may cross any interior tile seam or the outer
    repeat seam. The albedo and the material maps use the same footprints.
    """
    count, bed, top, _ = STRATA[tile]
    rng = np.random.default_rng(seed("glade sediment " + tile))
    relief = np.zeros((48, 48), dtype=np.int16)
    grains = np.zeros_like(relief)
    for i in range(count):
        x, y = rng.integers(0, 48, 2)
        crown = top - bed - int(rng.integers(0, (top - bed) // 3))
        tone = rng.integers(-17, 20)
        if tile == "grass_block_top":
            offsets = ((0, 0), (0, 1), (1, 1), (0, 2))[: 2 + i % 3]
        elif tile == "snow":
            offsets = ((0, 0), (1, 0), (1, 1), (2, 1), (2, 2), (1, 2))[: 2 + i % 5]
        elif tile == "gravel":
            offsets = ((0, 0), (1, 0), (1, 1), (0, 1), (2, 0), (1, -1))[: 1 + i % 6]
        else:
            offsets = ((0, 0), (1, 0), (1, 1), (0, 1), (2, 1), (-1, 0), (1, -1))[
                : 2 + i % 6
            ]
        orient = rng.integers(0, 8)
        for j, (dx, dy) in enumerate(offsets):
            if orient & 1:
                dx, dy = dy, dx
            if orient & 2:
                dx = -dx
            if orient & 4:
                dy = -dy
            xx, yy = (x + dx) % 48, (y + dy) % 48
            lift = crown if j < 2 else int(crown * 0.79)
            if relief[yy, xx] < lift:
                relief[yy, xx] = lift
                grains[yy, xx] = tone
    if tile == "snow":
        # Wind-scoured dimples scattered in a mostly flat cap.
        relief = top - bed - relief
    result = (relief + bed, grains)
    for field in result:
        field.setflags(write=False)
    return result


def colour(tile, field):
    if tile not in STRATA:
        return field
    height, tone = deposits(tile)
    _, bed, _, _ = STRATA[tile]
    out = field.astype(float)
    if tile == "gravel":
        # A single clast can carry a dark or pale pigment. Keep both raised.
        pebble = (131 + tone)[..., None] + np.array([3, 0, -1])
        out = np.where((height > bed)[..., None], 0.34 * out + 0.66 * pebble, out - 11)
    elif tile in ("coarse_dirt", "dirt"):
        chips = 8 if tile == "coarse_dirt" else 4
        out += np.where(height > bed, tone * 0.30 + chips * 0.5, -chips)[..., None]
    elif tile == "grass_block_top":
        out += np.where(height > bed, 3, -4)[..., None]
    elif tile == "snow":
        out -= np.where(height < 246, 14, 5)[..., None]
    return np.clip(np.rint(out), 0, 255).astype("uint8")


def topography(path, height, power, gloss):
    if "/ctm/grove/30_field/" not in path:
        return height, power
    tile = path.split("/")[-2]
    if tile not in STRATA:
        return height, power
    _, bed, _, strength = STRATA[tile]
    levels, _ = deposits(tile)
    if levels.shape != gloss.shape[-2:]:
        raise ValueError(
            "Ground normals must be evaluated before slicing the 48x48 field"
        )
    if tile == "gravel":
        gloss[:] = np.where(levels > bed, 63, 32)
    if tile == "coarse_dirt":
        gloss[:] = np.where(levels > bed, 38, 22)
    return np.broadcast_to(levels, gloss.shape).astype(float), strength
