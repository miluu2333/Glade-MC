"""Carved pack integration. Parts supply depth, maps describe the material."""

import numpy as np
from PIL import Image

from benches import STOCK, STOCK_PATH, bench, stock
from cooperage import barrel
from local import base, paths
from metalwork import METALS, metalwork
from surfaces import FINISH
from terrain import natural_contacts
from trades import stations
from bookcase import shelves

TIMBER = (
    "barrel_",
    "crafting_table_",
    "fletching_table_",
    "smithing_table_",
    "cartography_table_",
    "loom_",
    "bookshelf",
    "chiseled_bookshelf_",
)


def carve(d, ledger):
    stock(d)
    metalwork(d, ledger)
    barrel(d, ledger)
    bench(d, ledger)
    stations(d, ledger)
    shelves(d, ledger)
    states = natural_contacts(d)
    for name, meta in states.items():
        ref = name.removeprefix("waxed_")
        if ref in ledger:
            meta["models"] = [ref]
    states["barrel"]["models"].append("barrel_open")
    states["chiseled_bookshelf"]["models"].extend(
        k for k in ledger if k.startswith("chiseled_bookshelf_occupied_slot_")
    )
    return states


def layout_source(path):
    """A constant guide preserves the distinction between structure and ink."""
    if not path.startswith(base) or path + ".mcmeta" in paths:
        return
    key = path[len(base) : -4]
    if key in METALS or key.startswith(TIMBER):
        colour = (
            (79, 151, 126)
            if key.startswith(("weathered_", "oxidized_"))
            else (126, 126, 126)
        )
        return Image.new("RGBA", (16, 16), (*colour, 255))


def material_label(path, default):
    if not path.startswith(base):
        return default
    key = path[len(base) : -4]
    if key.startswith(STOCK_PATH):
        return STOCK[key[len(STOCK_PATH) :]][1]
    if key in ("barrel_side", "barrel_top"):
        return "oak + wrought iron"
    if key.startswith("smithing_table_"):
        return "cast iron + wood"
    if key == "fletching_table_side":
        return "birch + linen"
    if key in ("bookshelf", "chiseled_bookshelf_occupied"):
        return "bindings + wood"
    if key in (
        "cartography_table_top",
        "cartography_table_side1",
        "cartography_table_side2",
    ):
        return "oak + paper"
    if key.startswith(TIMBER):
        return "cut wood"
    if key in METALS and "copper" in key:
        if key.startswith("oxidized_"):
            return "patina"
        if key.startswith(("weathered_", "exposed_")):
            return "copper + patina"
        return "copper"
    return default


def component_response(s, arr, m, v, height, power, R, G, B, A):
    """No repeated POM bevels on actual edge returns. Do not engrave glints."""
    if not s.startswith(base):
        return height, power
    key = s[len(base) : -4]
    if not (key.startswith((STOCK_PATH,) + TIMBER) or key in METALS):
        return height, power
    pixel = np.clip(v, -1, 1)
    A.fill(255)

    def paint(category, mask=True):
        gloss, f0, por, _, _ = FINISH[category]
        for out, value in ((R, gloss + pixel * 3), (G, f0), (B, por)):
            out[:] = np.where(mask, value, out)

    if key in METALS:
        if "copper" in key:
            r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
            paint("copper")
            if key.startswith(("weathered_", "exposed_")):
                R[:] -= 25 if key.startswith("weathered_") else 13
            oxide = (g > 1.04 * r) | (b > r + 6)
            paint("patina", True if key.startswith("oxidized_") else oxide)
        else:
            paint(
                {
                    "iron_block": "iron",
                    "gold_block": "gold",
                    "diamond_block": "diamond",
                    "emerald_block": "emerald",
                    "netherite_block": "black metal",
                }[key]
            )
        return np.full_like(v, 249), 0.14
    if key.startswith(STOCK_PATH):
        cat = STOCK[key[len(STOCK_PATH) :]][1]
        paint(cat)
        return 248 + pixel * min(1.25, FINISH[cat][3] * 0.24), 0.15
    h, w = m.shape[1:]
    y, x = np.indices((h, w))
    u, t = x * 16 // w, y * 16 // h
    paint("cut wood")
    if key == "barrel_side":
        paint("cast", np.isin(t, (3, 4, 11, 12)))
    if key == "barrel_top":
        paint("iron", (u >= 3) & (u < 5) & (t >= 8) & (t < 10))
    if key == "fletching_table_side":
        paint("fabric", (u >= 2) & (u < 10) & (t >= 4) & (t < 12))
    if key in ("bookshelf", "chiseled_bookshelf_occupied"):
        paint("hide", (u > 0) & (u < 15) & (t % 8 > 0) & (t % 8 < 7))
    if key == "cartography_table_top":
        paint(
            "paper",
            ((u >= 8) & (u < 15) & (t >= 2) & (t <= 10)) | ((u < 5) & (t >= 11)),
        )
    if key == "cartography_table_side1":
        paint("paper", (u < 5) & (t < 6))
    if key == "cartography_table_side2":
        paint("paper", (u >= 11) & (t < 6))
        paint("hide", (u >= 4) & (u < 12) & (t > 7) & (t < 15))
    if key.startswith("smithing_table_"):
        if key.endswith("_top"):
            paint("steel")
        elif not key.endswith("_bottom"):
            paint("cast", t < 4)
    return 248 + pixel * 1.05, 0.16
