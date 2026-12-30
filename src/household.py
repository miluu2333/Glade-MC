"""Physical finishes for dyed surfaces, hanging hardware and small fire sources.

Routes are specific to Carved. Keep the prior Grove builds byte-for-byte stable.
"""

import re

import numpy as np

from surfaces import FINISH


def stock(path):
    """The name of a dye, heraldic motif or flower cannot specify its substrate."""
    stem = path.rsplit("/", 1)[-1][:-4]
    if "/entity/" in path:
        if "/signs/hanging/" in path:
            return "boards + iron strap"
        if "/signs/" in path or "/boat/" in path:
            return "cut wood"
        if "/chest_boat/" in path:
            return "cut wood"
        if "/bed/" in path:
            return "bedding + timber"
        if "/banner/" in path or "/shield/" in path:
            return "fabric"
        if "/decorated_pot/" in path:
            return "burnished clay"
        if "/shulker/" in path:
            return "shell"
        if "/conduit/" in path and stem in (
            "base",
            "cage",
            "closed_eye",
            "break_particle",
        ):
            return "dressed stone"
        return None
    if stem == "shulker_box" or stem.endswith("_shulker_box"):
        return "shell"
    if stem.endswith("_dye"):
        return "powder"
    if "torchflower" in stem:
        return "straw" if "seeds" in stem else "foliage"
    if stem in ("spider_eye", "fermented_spider_eye"):
        return "food"
    if "/block/" in path and re.fullmatch(r"(?:\w+_)?candle(?:_lit)?", stem):
        return "beeswax + wick"
    if "/block/" in path and stem in (
        "campfire_log",
        "campfire_log_lit",
        "soul_campfire_log_lit",
    ):
        return "charred wood" if stem.endswith("_lit") else "bark"
    return None


def finish(kind, path, arr, visible, v, R, G, B, A):
    """Respect UV islands and leave the face pigment out of the height profile."""
    pixel = np.clip(v, -1, 1)
    h, w = visible.shape[-2:]
    A.fill(255)

    def coat(mask, smooth, f0, porosity):
        for dest, value in ((R, smooth), (G, f0), (B, porosity)):
            dest[:] = np.where(mask, value, dest)

    if kind in FINISH:
        gloss, f0, porosity, gain, power = FINISH[kind]
        coat(visible, gloss + 4 * pixel, f0, porosity)
        if kind == "fabric":
            # A shield carrying a brick motif is still covered by fabric.
            return np.full_like(pixel, 247), 0.1
        return np.where(visible, 246 + gain * pixel, 246), power
    if kind == "shell":
        coat(visible, 82 + pixel * 5, 11, 15)
        return np.where(visible, 246 + 2 * pixel, 246), 0.16

    y, x = np.indices((h, w))
    if kind == "boards + iron strap":
        # The long and short UV islands wrap the horizontal beam differently.
        # Chains on the two alternative hanging layouts share rows 6 through 11.
        u, t = 64 * x // w, 32 * y // h
        bands = ((t < 4) & np.isin(u, (6, 7, 16, 17, 22, 23, 32, 33))) | (
            (t >= 4) & (t < 6) & np.isin(u, (6, 7, 16, 17, 26, 27, 36, 37))
        )
        iron = visible & (bands | ((t >= 6) & (t < 12) & (u < 26)))
        coat(visible, 62 + 4 * pixel, 9, 20)
        coat(iron, 142 + 10 * pixel, 230, 0)
        return np.where(visible, 245 + 1.8 * pixel + 3 * bands, 245), 0.19
    if kind == "bedding + timber":
        # Feet are a separate strip on the right. The two bed halves repeat
        # their side unwrap 22 texels apart. The head includes a fabric pillow.
        u, t = 64 * x // w, 64 * y // h
        strips = ((6 <= t) & (t < 22)) | ((28 <= t) & (t < 44))
        frame = visible & (
            ((u >= 50) & (t < 24)) | (strips & ((u < 2) | ((26 <= u) & (u < 44))))
        )
        coat(visible, 31 + 3 * pixel, 8, 40)
        coat(frame, 67 + 4 * pixel, 9, 17)
        return np.where(visible, 247 + np.where(frame, 2.1, 1.3) * pixel, 247), 0.16
    if kind == "burnished clay":
        # The painted pattern lies flat under a thin slip. The pot's top
        # lip is hand-burnished and the porous underside is left unpolished.
        base = path.endswith("/decorated_pot_base.png")
        rim = (32 * y // h) < 11 if base else (16 * y // h) < 2
        coat(visible, 61 + 4 * pixel, 10, 35)
        coat(visible & rim, 104 + 3 * pixel, 11, 14)
        return np.where(visible, 247 + 0.7 * pixel + 1.6 * rim, 247), 0.14
    if kind == "beeswax + wick":
        t = 16 * y // h
        coat(visible, 82 + 4 * pixel, 10, 91)
        coat(visible & (t == 5), 31, 8, 28)
        # The wick and warm pool are at the top, regardless of the dye.
        if path.endswith("_lit.png"):
            for row, energy in ((5, 119), (6, 85), (7, 69), (8, 39), (9, 16)):
                A[:] = np.where(visible & (t == row), energy, A)
        return np.where(visible, 246 + 0.8 * pixel, 246), 0.11
    if kind == "charred wood":
        r, g, b = (arr[..., i] for i in range(3))
        ash = (
            ((g > 120) & (b > 136) & (b - r > 29))
            if "soul_" in path
            else ((r > 177) & (r - b > 63) & (g > 56) & (g - b > 26))
        )
        coat(visible, 35 + 4 * pixel, 9, 39)
        A[:] = np.where(ash & visible, np.clip(g * 0.64, 28, 153), 255)
        # Preserve the same wood fibres while the embers change each frame.
        return 245 + 2.5 * pixel.mean(axis=0, keepdims=True), 0.18
    raise ValueError(kind)
