"""Local LabPBR masks for the sprites in the worn trim atlas.

The atlas makes new sprite ids at runtime. Generate only the associated maps.
The host armour, palette PNGs and item icons remain untouched.
"""

from collections import defaultdict

import numpy as np

import local
from pbr import enc
from surfaces import FINISH

INLAYS = {
    "quartz": "porcelain",
    "iron": "steel",
    "gold": "gold",
    "diamond": "diamond",
    "netherite": "black metal",
    "redstone": "redstone",
    "copper": "copper",
    "emerald": "emerald",
    "lapis": "lapis",
    "amethyst": "gem",
}
LIGHT = {"redstone": 47, "lapis": 27, "amethyst": 36, "emerald": 31}


def permutations(source):
    if source["type"] != "paletted_permutations":
        raise ValueError("Expected the Java armor trim palette atlas")
    table = {}
    for stem in source["textures"]:
        if not stem.startswith("trims/models/armor/") or ".." in stem:
            raise ValueError(stem)
        for tone in source["permutations"]:
            if tone.removesuffix("_darker") not in INLAYS:
                raise ValueError(tone)
            name = local.ts + stem + "_" + tone
            if name in table:
                raise ValueError("Duplicate trim " + name)
            table[name] = (local.ts + stem + ".png", tone)
    return table


def inventory():
    (source,) = local.orig(local.a + "atlases/armor_trims.json")["sources"]
    table = permutations(source)
    if len(table) != 504:
        raise ValueError("Unexpected trim inventory")
    return table


def relief(image):
    a = np.asarray(image.convert("RGBA"), dtype=np.float32)
    mask = a[..., 3] > 24
    if not mask.any():
        raise ValueError("Empty trim")
    light = a[..., :3].mean(-1)
    low = light[mask].min()
    value = np.where(mask, (light - low) / max(1, light[mask].max() - low), 0)
    # Pad instead of wrapping, so the left and right islands cannot touch.
    pad = np.pad(mask * (0.7 + value * 0.3), 1)
    normal = np.zeros_like(a)
    normal[:] = (128, 128, 255, 255)
    normal[..., 0] += mask * (pad[1:-1, :-2] - pad[1:-1, 2:]) * 13
    normal[..., 1] += mask * (pad[:-2, 1:-1] - pad[2:, 1:-1]) * 13
    return mask, value, enc(normal)


def finish(mask, value, tone):
    kind = tone.removesuffix("_darker")
    gloss, code, porosity, *_ = FINISH[INLAYS[kind]]
    satin = 18 if kind != tone else 0
    spec = np.empty((*mask.shape, 4), dtype="f4")
    spec[:] = (0, 10, 0, 255)
    spec[..., 0] = np.where(mask, gloss - satin - 9 + 14 * value, 0)
    spec[..., 1] = np.where(mask, code, 10)
    spec[..., 2] = np.where(mask, porosity, 0)
    if kind in LIGHT:
        spec[..., 3] = np.where(mask, LIGHT[kind] * (0.2 + 0.8 * value**1.6), 255)
    return enc(spec)


def trims(d):
    grouped = defaultdict(list)
    for sprite, (path, tone) in inventory().items():
        grouped[path].append((sprite, tone))
    for path, variations in grouped.items():
        mask, value, normal = relief(local.img(path))
        for sprite, tone in variations:
            d[sprite + "_n.png"] = normal
            d[sprite + "_s.png"] = finish(mask, value, tone)
