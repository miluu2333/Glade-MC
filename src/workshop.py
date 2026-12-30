"""Carved pack integration. Parts supply depth, maps describe the material."""

import numpy as np
from PIL import Image

from benches import ATLAS, STOCK, STOCK_PATH, bench, stock
from cooperage import barrel
from local import base, paths
from metalwork import METALS, metalwork
from surfaces import FINISH
from terrain import natural_contacts
from trades import stations
from bookcase import shelves
from fireboxes import OVENS, ovens, cutter
from outcrops import ORES, STORAGE, minerals
from masonry import masonry, DRESS
from apothecary import apothecary, VESSELS, RACK, BOTTLES
from glassware import glassware
from karst import dripstone
from sediment import topography
from nursery import cultivate
import patina
import household
from spires import bloom, sugar

FIRES = tuple(k + "_" for k in OVENS) + ("stonecutter_",)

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
    cultivate(d)
    sugar(d)
    bloom(d)
    metalwork(d, ledger)
    minerals(d, ledger)
    masonry(d, ledger)
    apothecary(d, ledger)
    glassware(d)
    barrel(d, ledger)
    bench(d, ledger)
    stations(d, ledger)
    shelves(d, ledger)
    ovens(d, ledger)
    cutter(d, ledger)
    states = natural_contacts(d)
    states["pointed_dripstone"]["models"] = dripstone(d, ledger)
    for name, meta in states.items():
        ref = name.removeprefix("waxed_")
        if ref in ledger:
            meta["models"] = [ref]
    states["barrel"]["models"].append("barrel_open")
    states[RACK]["models"].extend(BOTTLES)
    for key, suffixes in VESSELS.items():
        states[key]["models"] = [key + suffix for suffix in suffixes]
    for key in OVENS:
        states[key]["models"].append(key + "_on")
    states["chiseled_bookshelf"]["models"].extend(
        k for k in ledger if k.startswith("chiseled_bookshelf_occupied_slot_")
    )
    return states


def layout_source(path):
    """A constant guide preserves the distinction between structure and ink."""
    if not path.startswith(base) or path + ".mcmeta" in paths:
        return
    key = path[len(base) : -4]
    if key in METALS or key in STORAGE or key.startswith(TIMBER + FIRES):
        colour = (
            (79, 151, 126)
            if key.startswith(("weathered_", "oxidized_"))
            else (126, 126, 126)
        )
        return Image.new("RGBA", (16, 16), (*colour, 255))


def material_label(path, default):
    if material := household.stock(path):
        return material
    if not path.startswith(base):
        return patina.label(path, default)
    key = path[len(base) : -4]
    if key.startswith("lightning_rod"):
        return "copper tip" if key == "lightning_rod" else "charged copper tip"
    if key.startswith("tending/"):
        if key == "tending/amethyst_tip":
            return "crystal face"
        if key.endswith("lantern_glass"):
            return "lit glass"
        if key == "tending/lantern_berry":
            return "luminous fruit"
        if key.endswith("_skin") or key.endswith("sweet_berry"):
            return "fruit skin"
        return "vegetation"
    if key.startswith(STOCK_PATH):
        name = key[len(STOCK_PATH) :]
        return "paper" if name in ATLAS else STOCK[name][1]
    if key.startswith("cauldron_"):
        return "cast iron"
    if key in ORES:
        return "host + " + ORES[key].removeprefix("nether_")
    if key in STORAGE:
        return key.removesuffix("_block").replace("_", " ")
    if key == "mossy_stone_bricks":
        return "moss + ashlar + mortar"
    if key in DRESS:
        return DRESS[key].body + " + mortar"
    if key.startswith("smoker_"):
        return "cedar + iron + fireclay"
    if key.startswith("blast_furnace_"):
        return "cast iron + refractory"
    if key.startswith("furnace_"):
        return "refractory"
    if key.startswith("stonecutter_"):
        return "stone + steel"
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


def mineral_mask(key, arr):
    """Locate the mineral before surface shading. Host rock never lights up."""
    rgb = np.asarray(arr[..., :3], dtype=np.float32)
    r, g = rgb[..., 0], rgb[..., 1]
    kind = ORES[key]
    if kind == "coal":
        return rgb.mean(axis=-1) < (46 if key.startswith("deepslate") else 84)
    if kind == "nether_gold":
        return (g > 78) & (r > 125)
    if kind == "nether_quartz":
        return (g > 83) & (r > 105)
    return np.ptp(rgb, axis=-1) > 22


def component_response(s, arr, m, v, height, power, R, G, B, A):
    """No repeated POM bevels on actual edge returns. Do not engrave glints."""
    if material := household.stock(s):
        return household.finish(material, s, arr, m, v, R, G, B, A)
    if not s.startswith(base):
        if "/entity/" in s or "/models/armor/" in s:
            distinct = patina.finish(s, arr, m, v, R, G, B, A)
            if distinct is not None:
                return distinct
        return topography(s, height, power, R)
    key = s[len(base) : -4]
    if key in ("lightning_rod", "lightning_rod_on"):
        R[:] = 163 + np.clip(v, -1, 1) * 4
        G.fill(234)
        B.fill(0)
        A.fill(125 if key == "lightning_rod_on" else 255)
        return 247 + np.clip(v, -1, 1) * 1.8, 0.16
    if key in (
        "tending/amethyst_tip",
        "amethyst_cluster",
        "small_amethyst_bud",
        "medium_amethyst_bud",
        "large_amethyst_bud",
    ):
        R[:] = (187 if key.endswith("_tip") else 161) + 5 * np.clip(v, -1, 1)
        G.fill(12)
        B.fill(0)
        A.fill(255)
        return 250 + np.clip(v, -1, 1) * 0.65, 0.10
    if key.startswith("tending/"):
        pixel = np.clip(v, -1, 1)
        fruit = key.endswith("_skin") or key.endswith(("sweet_berry", "lantern_berry"))
        R[:] = (99 if fruit else 45) + 4 * pixel
        G.fill(11)
        B.fill(15 if fruit else 53)
        A.fill(255)
        if key == "tending/lantern_berry":
            A[:] = np.clip(37 + arr[..., 1] * 0.56, 45, 179)
        return 248 + 1.8 * pixel, 0.13
    if not (
        key.startswith((STOCK_PATH,) + TIMBER + FIRES)
        or key in METALS
        or key in ORES
        or key in STORAGE
        or key in DRESS
        or key.startswith("cauldron_")
    ):
        return height, power
    pixel = np.clip(v, -1, 1)
    A.fill(255)

    def paint(category, mask=True):
        gloss, f0, por, _, _ = FINISH[category]
        for out, value in ((R, gloss + pixel * 3), (G, f0), (B, por)):
            out[:] = np.where(mask, value, out)

    if key.startswith("cauldron_"):
        paint("cast")
        if key == "cauldron_inner":
            R[:] -= 21
        elif key == "cauldron_top":
            R[:] = 165 + 3 * pixel
        else:
            R[:] = 123 + 4 * pixel
        return 246 + pixel * 1.7, 0.19
    if key in DRESS:
        # The complete height of the bed is now in the mesh. Keep the dry
        # mortar response from Grove, adding matte moss on green stone only.
        if key == "mossy_stone_bricks":
            r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
            paint("moss", (g > r + 5) & (g > b + 10))
        return 246 + pixel * 1.6, 0.18
    if key in ORES:
        # Broken coal is dark and glossy even though its host is rough grey.
        # Test pigment rather than smoothness to keep very dull ore distinct.
        r, g = arr[..., 0], arr[..., 1]
        kind = ORES[key]
        ore = mineral_mask(key, arr)
        paint("stone")
        paint(
            "polished" if kind == "nether_quartz" else kind.removeprefix("nether_"), ore
        )
        if kind == "copper":
            paint("patina", ore & (g > r * 1.04))
        if kind == "coal":
            R[:] = np.where(ore, 82 + pixel * 4, R)
        if kind == "nether_quartz":
            # The compatible stack repaints a few quartz highlights without
            # moving the vein. A highlight is neither a hole nor a bevel.
            # Measure the shoulder inside the vein. Sample the host directly
            # so bright crystals cannot change its average roughness.
            u = np.pad(ore.astype("f4"), ((0, 0), (1, 1), (1, 1)))
            width = u[:, :-2, 1:-1] + u[:, 2:, 1:-1] + u[:, 1:-1, :-2] + u[:, 1:-1, 2:]
            host = np.clip((r - 97) / 43, -1, 1)
            R[:] = np.where(ore, 129 + 3 * width, 49 + 5 * host)
            return np.where(ore, 246 + width * 0.6, 240 + 3 * host), 0.26
        return np.where(ore, 246 + pixel * 1.4, 240 + pixel * 3), 0.26
    if key in STORAGE:
        raw = key.startswith("raw_")
        mat = key.removeprefix("raw_").removesuffix("_block")
        paint(mat)
        if raw:
            # Fresh fracture planes are conductive. Adhering earth, copper
            # salts and crushed fines in the recesses are not.
            r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
            R[:] -= 36
            paint(
                "earth", (r + g + b) / 3 < {"iron": 107, "copper": 91, "gold": 121}[mat]
            )
            if mat == "copper":
                paint("patina", g > r * 1.04)
        return 244 + pixel * (2.2 if raw or mat == "coal" else 0.95), 0.21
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
        part = key[len(STOCK_PATH) :]
        cat = "paper" if part in ATLAS else STOCK[part][1]
        paint(cat)
        if part == "gauge_lava":
            A.fill(126)
        polished = {
            "hoop_iron": 137,
            "rim_iron": 184,
            "burnished": 172,
            "cast_rim": 153,
            "worn_cast": 181,
        }
        if part in polished:
            gloss = polished[part]
            R[:] = gloss + 4 * pixel
        return 248 + pixel * min(1.25, FINISH[cat][3] * 0.24), 0.15
    h, w = m.shape[1:]
    y, x = np.indices((h, w))
    u, t = x * 16 // w, y * 16 // h
    paint("cut wood")
    if key.startswith(FIRES):
        paint("dressed stone")
        if key.startswith("blast_furnace_"):
            paint("cast")
            if "front" in key:
                paint("coal", np.isin(u, (6, 8, 10)) & (t >= 8) & (t < 12))
                paint("steel", (u >= 4) & (u < 12) & (t == 7))
        if key.startswith("smoker_"):
            if "side" in key:
                paint("cut wood", (u < 2) | (u > 13) | np.isin(t, (1, 2, 9, 10)))
            if "front" in key:
                paint("cut wood", (u < 2) | (u > 13))
                paint("cast", (u >= 2) & (u <= 13) & (t >= 8) & (t <= 14))
            if key.endswith("_top"):
                paint("end grain", ((u < 2) | (u >= 14)) & ((t < 2) | (t >= 14)))
        if key.startswith("stonecutter_"):
            if key.endswith("_saw"):
                paint("steel")
            elif key.endswith("_top"):
                paint("cut wood", ((u < 3) | (u >= 13)) & ((t < 3) | (t >= 13)))
        if key.endswith("_front_on"):
            # Only glowing embers inside the opening. Never illuminate posts,
            # bright metal edges or the warm pixels on the smoker's wood.
            red, green, blue = arr[..., 0], arr[..., 1], arr[..., 2]
            if key.startswith("blast_"):
                slot = np.isin(u, (6, 8, 10)) & (t >= 8) & (t < 12)
            elif key.startswith("smoker"):
                slot = ((t >= 4) & (t < 8) & (u >= 5) & (u < 12)) | (
                    (t >= 9) & (t < 15) & (u >= 2) & (u < 14)
                )
            else:
                slot = (t >= 11) & (u >= 3) & (u < 13)
            heat = slot & (red >= 125) & (red > blue * 1.5) & (red > green * 0.96)
            paint("coal", heat)
            A[:] = np.where(heat, np.clip(28 + green * 0.61, 32, 186), 255)
        return 247 + pixel * 1.13, 0.21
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
