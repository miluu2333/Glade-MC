"""Prepare Vervada's 1.0.1 for the Java 1.21.1 stack, reusing Glade's inventory relief."""

import argparse
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

URL = "https://modrinth.com/resourcepack/3d-plants/version/pm2leIDD"
EXPECTED = "d8fbba4968caaae434d18976e0ea4a20e9f6d2e8a8d598a3fc68221e4a7d88c8"
TARGET = "Vervada-1.0.1-Glade-local.zip"
SCOPED_TARGET = "Vervada-1.0.1-Glade-Carved-local.zip"
NOTICE = f"""Vervada's enhanced plants 1.0.1 by Valdr687 / Vervada
{URL}
https://github.com/Valdr687/Vervada-s-enhanced-plants
Original pack and adaptation under CC BY-SA 4.0
https://creativecommons.org/licenses/by-sa/4.0/
Changes by miluu2333: fix legacy path references, skip an unused uppercase
sprite and five unrelated food skins, reframe small flower icons,
and add depth to 28 inventory models.
The game and all external works retain their respective rights.
For local use. No game sprites are included by the adapter.
"""

# The other 38 thin item models are already handled by Vervada. Keep those
# references intact. No extra geometry is applied to fields of placed grass.
RELIEF = frozenset(
    """crimson_roots fern glow_lichen hanging_roots kelp large_fern peony pink_petals
    pitcher_plant pointed_dripstone rose_bush sculk_vein seagrass short_grass
    spore_blossom tall_grass twisting_vines vine""".split()
) | {
    prefix + name + "_coral_fan"
    for prefix in ("", "dead_")
    for name in ("brain", "bubble", "fire", "horn", "tube")
}


def clean(source):
    if hashlib.sha256(source).hexdigest() != EXPECTED:
        raise ValueError(
            "Expected unmodified Vervada's enhanced plants 1.0.1 from " + URL
        )
    data = {}
    with zipfile.ZipFile(io.BytesIO(source)) as z:
        for path in z.namelist():
            if path.endswith("/") or path.startswith("assets/minecraft/textures/item/"):
                continue
            if path == "assets/minecraft/textures/block/azure_bluet_3D.png":
                continue
            raw = z.read(path)
            if path.endswith(".properties"):
                raw = raw.replace(b"grass_path", b"dirt_path")
            data[path] = raw
    data["Glade-credits.txt"] = NOTICE.encode("utf8")
    data["pack.mcmeta"] = json.dumps(
        {
            "pack": {
                "pack_format": 34,
                "description": "Vervada 1.0.1 · Valdr687\n§3Glade 植物兼容版 · 置于 3D Default 上方",
            }
        },
        ensure_ascii=False,
    ).encode("utf8")
    return data


def relief(name, sprite, image):
    from models import pose, toolgeo

    if image.width != 16 or image.height % 16:
        raise ValueError("Expected a 16px plant sprite: " + name)
    frame = image.crop((0, 0, 16, 16))
    for y in range(16, image.height, 16):
        other = image.crop((0, y, 16, y + 16))
        if other.getchannel("A").tobytes() != frame.getchannel("A").tobytes():
            raise ValueError("Animated silhouette changes: " + name)
    model = toolgeo(name, frame)
    model["textures"] = {"particle": sprite, "sprite": sprite}
    model["display"]["gui"] = pose((14, -26, 0), s=0.95)
    model["gui_light"] = "side"
    for part in model["elements"]:
        for face in part["faces"].values():
            face["tintindex"] = 0
    return model


def blossom():
    """A hanging blossom has four petals, not a single generated inventory sprite."""
    from models import box, pose

    parts = [box((1, 11, 1), (15, 12, 15), "#base", uv=(1, 1, 15, 15))]
    for axis, sign in (("x", 1), ("x", -1), ("z", 1), ("z", -1)):
        lower, upper = [2, 9.8, 2], [14, 11, 14]
        i = 2 if axis == "x" else 0
        lower[i], upper[i] = (8, 17) if sign > 0 else (-1, 8)
        rot = {
            "origin": [8, 11, 8],
            "axis": axis,
            "angle": sign * (45 if i == 2 else -45),
        }
        petal = box(lower, upper, "#flower", uv=(3, 8, 13, 15), rot=rot)
        for side in ("up", "down"):
            petal["faces"][side]["rotation"] = (0 if sign > 0 else 180) + (
                90 if i == 0 else 0
            )
        parts.append(petal)
    return {
        "parent": "block/block",
        "textures": {
            "particle": "block/spore_blossom",
            "base": "block/spore_blossom_base",
            "flower": "block/spore_blossom",
        },
        "elements": parts,
        "display": {"gui": pose((-24, 33, 0), s=0.76)},
    }


def plants_only(data):
    """Keep fixed biome plants. Remove exactly the three terrain donors and their tiles.

    Continuity scans the individual packs, including entries hidden by a
    higher pack's normal resource filter.
    """
    folder = "assets/minecraft/optifine/ctm/overlays/"
    legacy = {p for p in data if p.startswith(folder)}
    rules = {p[len(folder) :] for p in legacy if p.endswith(".properties")}
    if rules != {
        "dirt/dirt.properties",
        "grass_block/grassoverlay.properties",
        "coarse_dirt/coarse_dirt.properties",
    }:
        raise ValueError("Unexpected terrain rules in plant source")
    for path in legacy:
        del data[path]
    data["Glade-credits.txt"] += (
        b"Carved variant: omit three terrain overlays and their own tiles.\n"
    )
    meta = json.loads(data["pack.mcmeta"])
    meta["pack"]["description"] = (
        "Vervada 1.0.1 · Valdr687\n§3Glade 2.3 植物专用版 · 置于 3D Default 上方"
    )
    data["pack.mcmeta"] = json.dumps(meta, ensure_ascii=False).encode("utf8")


def build(source, out, *, scoped=False):
    import local
    from assemble import export_zip
    from models import entry, pose
    from pbr import jsbytes

    data = clean(source)
    for flower in ("poppy", "oxeye_daisy", "azure_bluet", "dandelion", "wither_rose"):
        key = entry("block/" + flower)
        model = json.loads(data[key])
        model.setdefault("display", {})["gui"] = pose((18, 205, 0), (0, 3.1, 0), 1.23)
        data[key] = jsbytes(model)
    for name in sorted(RELIEF):
        key = entry("item/" + name)
        if name == "spore_blossom":
            obj = blossom()
        else:
            sprite = local.orig(key)["textures"]["layer0"].removeprefix("minecraft:")
            path = local.ts + sprite + ".png"
            img = (
                Image.open(io.BytesIO(data[path])).convert("RGBA")
                if path in data
                else local.img(path)
            )
            obj = relief(name, sprite, img)
        if not obj["elements"]:
            raise ValueError("No geometry for " + name)
        data[key] = jsbytes(obj)
    if scoped:
        plants_only(data)
    payload = io.BytesIO()
    export_zip(payload, data)
    dest = out / (SCOPED_TARGET if scoped else TARGET)
    if dest.exists() and dest.read_bytes() != payload.getvalue():
        raise ValueError(f"Choose another --out to preserve {dest}")
    dest.write_bytes(payload.getvalue())
    print(
        dest,
        len(RELIEF),
        "inventory models",
        hashlib.sha256(payload.getvalue()).hexdigest(),
    )


if __name__ == "__main__":
    import local

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--client", type=Path, required=True)
    parser.add_argument(
        "--plants-only",
        action="store_true",
        help="Build the 2.3 Carved plant layer without terrain overlays",
    )
    parser.add_argument("--out", type=Path, default=Path("dist"))
    args = parser.parse_args()
    try:
        local.configure(args.client, out_dir=args.out)
        build(args.source.read_bytes(), local.work, scoped=args.plants_only)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    finally:
        local.close_archives()
