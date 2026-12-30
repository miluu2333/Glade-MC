"""Carved entity surfaces. Keep UV islands separate from colour variation."""

import re
import numpy as np

from surfaces import FINISH

WORN = re.compile(r"^([a-z]+)_layer_([12])(_overlay)?$")
PLATES = {
    "gold": ("gold", 183),
    "iron": ("steel", 157),
    "diamond": ("diamond", 174),
    "netherite": ("black metal", 126),
}


def label(path, default):
    stem = path.rsplit("/", 1)[-1][:-4]
    if "/entity/chest/" in path:
        if stem == "ender":
            return "obsidian + brass catch"
        if stem.startswith("christmas"):
            return "wrapping + brass catch"
        return "boards + iron catch"
    if "/entity/iron_golem/" in path:
        return "fracture" if "crack" in stem else "cast iron + rust + vines"
    if "/models/armor/" in path and (m := WORN.match(stem)):
        family = m[1]
        if family in PLATES:
            return PLATES[family][0] + " + rolled edge"
        if family == "chainmail":
            return "steel links"
        if family == "leather":
            return "leather binding" if m[3] else "dyed leather"
    return default


def edges(mask):
    # Never let the other edge of the texture influence a seam.
    a = np.pad(mask, ((0, 0), (1, 1), (1, 1)), constant_values=False)
    return mask & ~(a[:, 1:-1, :-2] & a[:, 1:-1, 2:] & a[:, :-2, 1:-1] & a[:, 2:, 1:-1])


def finish(path, arr, visible, v, R, G, B, A):
    stem = path.rsplit("/", 1)[-1][:-4]
    pixel = np.clip(v, -1, 1)
    if "/entity/chest/" in path:
        # On both halves of a double chest the catch occupies the small UV
        # island at the top left. A pale plank or gift ribbon is not steel.
        h, w = visible.shape[-2:]
        y, x = np.indices((h, w))
        y = y * 64 // h
        x = x * 64 // w
        catch = (x < 6) & (y < 5) & visible
        end = stem == "ender"
        wrapped = stem.startswith("christmas")
        metal = 231 if end or wrapped else 230
        strip = np.isin(y, (14, 18, 33, 42)) & (x < 60)
        shell = 116 if end else 38 if wrapped else 64
        R[:] = np.where(
            catch, 166 + pixel * 11, shell + pixel * 5 + strip * (3 if wrapped else 9)
        )
        G[:] = np.where(catch, metal, 13 if end else 9)
        B[:] = np.where(catch, 0, 7 if end else 38 if wrapped else 21)
        A.fill(255)
        height = np.where(catch, 249 + pixel * 1.6, 242 + pixel * 2.2 + strip * 1.8)
        return np.where(visible, height, 243), 0.19
    if "/entity/iron_golem/" in path:
        A.fill(255)
        if "crack" in stem:
            R[:] = 33 + pixel * 4
            G.fill(9)
            B.fill(39)
            return np.where(visible, 226 + pixel * 2, 245), 0.29
        r, g, b = (arr[..., i] for i in range(3))
        vine = (g > r + 6) & (g > b + 20)
        flower = (r > 145) & (g > 110) & (b < 80)
        eye = (g < 27) & (r > g + 18)
        rust = (
            (r > b + 28)
            & (r > g + 14)
            & (g > b + 6)
            & (g < 164)
            & (r < 201)
            & ~(flower | eye | vine)
        )
        # The iron keeps a broad cast highlight. Oxide and plant tissue are
        # dielectric and remain outside the curved metal normal pass.
        R[:] = np.select([vine, flower, eye, rust], [42, 64, 103, 62], 146) + pixel * 6
        G[:] = np.select([vine, flower, eye, rust], [9, 10, 14, 11], 230)
        B[:] = np.select([vine, flower, eye, rust], [86, 49, 0, 39], 0)
        height = (
            np.select([vine, flower, eye, rust], [249, 250, 236, 240], 244)
            + pixel * 1.7
        )
        return np.where(visible, height, 243), 0.19
    match = WORN.fullmatch(stem)
    if "/models/armor/" not in path or not match:
        return
    family = match[1]
    if family in PLATES:
        kind, gloss = PLATES[family]
        edge = edges(visible)
        G.fill(FINISH[kind][1])
        B.fill(0)
        A.fill(255)
        R[:] = gloss + pixel * 6 + edge * (12 if family != "netherite" else 8)
        return np.where(visible, 245 + pixel * 1.5 + edge * 2.8, 244), 0.22
    if family == "chainmail":
        R[:] = 122 + pixel * 13
        G.fill(230)
        B.fill(0)
        A.fill(255)
        return np.where(visible, 246 + pixel * 3, 232), 0.24
    if family == "leather":
        R[:] = (74 if match[3] else 56) + pixel * 5
        G.fill(10)
        B.fill(24 if match[3] else 38)
        A.fill(255)
        return np.where(visible, 243 + pixel * 2.4, 242), 0.15
