from pathlib import Path

import icons as ic
from blocks import HORIZ
from icons import Sprite
from local import a, base, sets, st, ts
from models import box, entry
from pbr import jsbytes, png


def compatibility(d):
    # Rebuild the invalid connection declarations with current registry IDs.
    reg = {Path(p).stem for p in sets[1] if p.startswith(a + "blockstates/") and p.endswith(".json")} - {
        "item_frame",
        "glow_item_frame",
    }
    aliases = {
        "chiseled_sanstone": "chiseled_sandstone",
        "_sand": "sand",
        "farmland_moist": "farmland",
        "black_terracottaterracotta": "black_terracotta terracotta",
        "mossy_block": "moss_block",
        "planks": "oak_planks spruce_planks birch_planks jungle_planks acacia_planks dark_oak_planks mangrove_planks cherry_planks bamboo_planks crimson_planks warped_planks",
        "light_glazed_terracotta": "light_gray_glazed_terracotta",
        "hardened_clay": "terracotta",
        "hay_bale_side": "hay_block",
        "pumking": "pumpkin",
        "predodzol": "podzol",
        "basalt_top": "basalt",
        "deepslate_emerald": "deepslate_emerald_ore",
        "bed_rock": "bedrock",
        "infested_cracked_stone_brick": "infested_cracked_stone_bricks",
        "infested_stonebrick": "infested_stone_bricks",
        "netherrack_gold_ore": "nether_gold_ore",
        "grass_path": "dirt_path",
        "stained_hardened_clay": "terracotta",
        "jack_o'lantern": "jack_o_lantern",
        "bone_blok": "bone_block",
        "silver_glazed_terracotta": "light_gray_glazed_terracotta",
    }
    count = 0

    def ids(val):
        vals = set()
        for name in val.replace("minecraft:", "").strip().split():
            for v in aliases.get(name, name).split(" "):
                if v in reg:
                    vals.add(v)
        return " ".join(sorted(vals))

    for key in sorted(sets[0]):
        if not key.startswith(a + "optifine/ctm/") or not key.endswith(".properties"):
            continue
        if "leaves/birch_leaves/" in key:
            kind = key.split("/")[-2]
            tile = Path(key).stem
            biomes = (
                "flower_forest cherry_grove snowy_plains ice_spikes frozen_river grove snowy_beach snowy_taiga"
                if kind == "cherry_blossom"
                else "plains sunflower_plains birch_forest old_growth_birch_forest dark_forest meadow"
            )
            d[key] = (
                "method=fixed\nmatchTiles="
                + tile
                + "\ntiles="
                + tile
                + "\nbiomes="
                + " ".join("minecraft:" + x for x in biomes.split())
                + "\n"
            ).encode()
            continue
        lines = [
            s.strip()
            for s in st.read(key).decode(errors="ignore").splitlines()
            if "=" in s and not s.strip().startswith("#")
        ]
        kv = {s.split("=", 1)[0].strip(): s.split("=", 1)[1].strip() for s in lines}
        if kv.get("tiles") != "0-16" or "connectBlocks" not in kv or "matchBlocks" not in kv:
            continue
        bad = (
            any(
                name not in reg
                for name in (kv["matchBlocks"] + " " + kv["connectBlocks"])
                .replace("minecraft:", "")
                .split()
            )
            or "_ore" in kv["matchBlocks"]
            or "ancient_debris" in kv["matchBlocks"]
            or not kv.get("tintIndex", "0").isdigit()
            or not kv.get("method")
        )
        if not bad:
            continue
        # Retain the transition onto stone, but keep all four edges of an ore face intact.
        targets = " ".join(
            v for v in ids(kv["matchBlocks"]).split() if not v.endswith("_ore") and v != "ancient_debris"
        )
        connect = ids(kv["connectBlocks"])
        if not targets or not connect:
            continue
        config = [
            "method=overlay",
            "tiles=0-16",
            "connectBlocks=" + connect,
            "matchBlocks=" + targets,
            "layer=" + kv.get("layer", "cutout"),
        ]
        for k in ["faces", "tintBlock", "tintIndex", "biomes", "heights"]:
            if k in kv and (k != "tintIndex" or kv[k].isdigit()):
                config.append(k + "=" + (ids(kv[k]) if k == "tintBlock" else kv[k]))
        d[key] = ("\n".join(config) + "\n").encode()
        count += 1
    # Avoid a bad particle texture name by inheriting the unmodified grass model geometry.
    d[entry("block/grass_block1")] = jsbytes(
        {
            "parent": "block/grass_block",
            "textures": {"particle": "block/dirt", "top": "block/grass_block_top1"},
        }
    )
    d[a + "blockstates/cut_sandstone.json"] = jsbytes(
        {"variants": {"": {"model": "block/cut_sandstone"}}}
    )
    return count


def redwire(d, dual=False):
    """Build a continuous six-pixel wire with a separately tinted core and inlaid digits."""
    for which in ("line0", "line1", "dot"):
        o = Sprite()
        o.R("#efefef", 0, 0, 15, 15)
        if which != "dot":
            for x, shade in (
                (0, "#bebebe"),
                (1, "#dedede"),
                (2, "#ffffff"),
                (14, "#dadada"),
                (15, "#b8b8b8"),
            ):
                o.L(shade, x, 0, x, 15)
        d[base + "redstone_dust_" + which + ".png"] = png(o.im)
    sw = "side|up"
    parts = []

    def part(cond, name, y=0):
        target = {"model": "block/glade/" + name}
        if y:
            target["y"] = y
        parts.append({"when": cond, "apply": target})

    def wire(name, start, stop, faces, material="line0"):
        tex = "block/redstone_dust_" + material
        obj = {
            "ambientocclusion": False,
            "textures": {"particle": tex, "wire": tex},
            "elements": [box(start, stop, "#wire", faces, [0, 0, 16, 16], tint=0)],
        }
        d[entry("block/glade/" + name)] = jsbytes(obj)

    wire("trace", (5, 0.025, 0), (11, 0.92, 5), ("west", "east", "up", "down"))
    wire("trace_up", (5, 0.92, 0.012), (11, 16.03, 0.89), ("west", "east", "south", "north", "up"))
    wire("trace_cap", (5, 0.025, 5), (11, 0.92, 5), ("north",), "dot")
    # Suppress internal faces between the central piece and its neighbours.
    for i, face in enumerate(("north", "east", "south", "west")):
        part({face: sw}, "trace", i * 90)
        part({face: "none"}, "trace_cap", i * 90)
        part({face: "up"}, "trace_up", i * 90)
    for k in range(16):
        o = Sprite(32)
        text = str(k)
        scale = 2 if dual else 4
        start = (32 - (len(text) * 4 - 1) * scale) // 2
        ink = "#ce9883" if k == 0 else "#fff7e6"
        # A centred readout by default. The optional pair is readable from either side.
        for i, c in enumerate(text):
            for idx, bit in enumerate(ic.digits[int(c)]):
                if bit == "1":
                    x = start + scale * (4 * i + idx % 3)
                    y = (18 if dual else 6) + scale * (idx // 3)
                    o.R(ink, x, y, x + scale - 1, y + scale - 1)
                    if dual:
                        o.R(ink, 30 - x, 30 - y, 31 - x, 31 - y)
        name = "redstone_signal_" + str(k)
        key = "block/glade/" + name
        d[ts + key + ".png"] = png(o.im)
        d[entry(key)] = jsbytes(
            {
                "ambientocclusion": False,
                "textures": {
                    "particle": "block/redstone_dust_dot",
                    "wire": "block/redstone_dust_dot",
                    "readout": key,
                },
                "elements": [
                    box((5, 0.025, 5), (11, 0.92, 11), "#wire", ("up", "down"), [0, 0, 16, 16], tint=0),
                    box((5, 0.958, 5), (11, 0.958, 11), "#readout", ["up"], [0, 0, 16, 16], False),
                ],
            }
        )
        part(
            {
                "AND": [
                    {"power": str(k)},
                    {"OR": [{"east": sw}, {"west": sw}, dict.fromkeys(HORIZ, "none")]},
                ]
            },
            name,
        )
        part(
            {
                "AND": [
                    {"power": str(k), "east": "none", "west": "none"},
                    {"OR": [{"north": sw}, {"south": sw}]},
                ]
            },
            name,
            90,
        )
    d[a + "blockstates/redstone_wire.json"] = jsbytes({"multipart": parts})
