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
            or not kv.get("tintIndex", "0").isdigit()
            or not kv.get("method")
        )
        if not bad:
            continue
        targets = ids(kv["matchBlocks"])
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


def redwire(d):
    # Keep all connection states, including climbing and dots, while adding one of sixteen signal plates.
    for which in ("line0", "line1", "dot"):
        o = Sprite()
        if which == "dot":
            o.R("#a7a7a7", 5, 5, 10, 10)
            o.R("#ffffff", 6, 6, 9, 9)
        else:
            o.R("#a4a4a4", 6, 0, 9, 15)
            o.R("#ffffff", 7, 0, 8, 15)
            for y in (2, 12):
                o.L("#c0c0c0", 7, y, 8, y)
        d[base + "redstone_dust_" + which + ".png"] = png(o.im)
    state = {"multipart": []}
    parts = state["multipart"]

    def part(cond, n, y=0):
        apl = {"model": n if n.startswith("block/") else "block/" + n}
        if y:
            apl.update(y=y)
        parts.append({"when": cond, "apply": apl})

    # The two independent sides join exactly at the centre.
    sw = "side|up"
    part(
        {
            "OR": [dict.fromkeys(HORIZ, "none")]
            + [{x: sw, z: sw} for x in ("east", "west") for z in ("north", "south")]
        },
        "redstone_dust_dot",
    )
    for idx, face in enumerate(["north", "east", "south", "west"]):
        part({face: sw}, "redstone_dust_side0", idx * 90)
        part({face: "up"}, "redstone_dust_up", idx * 90)
    for k in range(16):
        o = Sprite(32)
        text = str(k)
        xx = 14 if len(text) == 1 else 12
        # Mirrored viewing positions, upright numbers on either side of a trace.
        ink = "#f3b291" if k == 0 else "#fff6cd" if k < 15 else "#fffadc"
        bkg = "#412428" if k == 0 else "#5e1424" if k < 9 else "#9c1725"
        for side in range(2):

            def xy(x, y, side=side):
                return (x, y) if not side else (31 - x, 31 - y)

            glyph = [
                xy(xx + 4 * i + j % 3, 18 + j // 3)
                for i, c in enumerate(text)
                for j, t in enumerate(ic.digits[int(c)])
                if t == "1"
            ]
            for x, y in glyph:
                o.R(bkg, x - 1, y - 1, x + 1, y + 1)
            for x, y in glyph:
                o.dot(x, y, ink)
        key = "block/glade/redstone_signal_" + str(k)
        d[ts + key + ".png"] = png(o.im)
        d[entry(key)] = jsbytes(
            {
                "ambientocclusion": False,
                "textures": {"particle": "block/redstone_dust_dot", "readout": key},
                "elements": [
                    box((0, 0.32, 0), (16, 0.32, 16), "#readout", ["up"], [0, 0, 16, 16], False)
                ],
            }
        )
        part(
            {
                "power": str(k),
                "OR": [
                    {"east": sw},
                    {"west": sw},
                    {"east": "none", "west": "none", "north": "none", "south": "none"},
                ],
            },
            key,
        )
        part(
            {"power": str(k), "east": "none", "west": "none", "OR": [{"north": sw}, {"south": sw}]},
            key,
            90,
        )
    # The multipart language requires AND/OR nodes to be stand-alone expressions.
    for row in parts:
        w = row["when"]
        if "OR" in w and len(w) > 1:
            other = w.pop("OR")
            row["when"] = {"AND": [w, {"OR": other}]}
    d[a + "blockstates/redstone_wire.json"] = jsbytes(state)
