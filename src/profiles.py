"""Original-colour profiles, minimal optional extensions, and local package checks."""

import hashlib
import io
import json
from collections import Counter

from PIL import Image

import local
from assemble import VERSION, cover, export_zip, manifest, payload, source_metadata, target
from atelier import atelier
from blocks import grain
from circuits import circuits, gauges
from compat import redwire
from flow import flow
from garden import garden
from minerals import minerals
from models import entry
from pbr import jsbytes, maps, png
from seasons import seasons
from tracks import tracks
from validate import check


def rails(d):
    # Geometry is shared with Studio. The wood, rail head, base and powered indicator
    # use separate texture slots, so the material maps stay aligned at bends and ramps.
    pieces = {}
    tracks(pieces)
    for key, raw in pieces.items():
        obj = json.loads(raw)
        active = "_on" in key
        obj["textures"] = {
            "tie": "block/spruce_planks",
            "rim": "block/polished_deepslate",
            "iron": "block/iron_block",
            "gold": "block/gold_block",
            "red": "block/redstone_block",
            "off": "block/nether_wart_block",
            "on": "block/redstone_block",
            "particle": "block/rail",
        }
        for part in obj["elements"]:
            for fa in part["faces"].values():
                mat = fa["texture"]
                if mat in ("#gold", "#iron"):
                    fa["uv"] = [1, 1, 5, 15]
                elif mat == "#tie":
                    fa["uv"] = [0, 4, 16, 7]
                elif active and mat == "#on":
                    fa["uv"] = [2, 2, 8, 8]
        d[key] = jsbytes(obj)


def signals(d, dual, *, carved=False):
    redwire(d, dual)
    circuits(d, carved=carved)
    gauges(d, carved=carved)
    helpers = {}
    grain(helpers)
    for suffix in ("iron_rim", "oak_wood", "redstone_pin"):
        path = local.base + "glade/" + suffix + ".png"
        d[path] = helpers[path]


def deposit_light(d):
    for key, raw in list(d.items()):
        if not key.endswith("_s.png") or not ("_ore" in key or "ancient_debris" in key):
            continue
        im = Image.open(io.BytesIO(raw)).convert("RGBA")
        p = im.load()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = p[x, y]
                if x in (0, 15) or y in (0, 15):
                    p[x, y] = r, g, b, 109
                elif r > 130:
                    p[x, y] = r, g, b, 64
        d[key] = png(im)


def package(style, dual=False, *, carved=False):
    version = VERSION
    if carved:
        from grove import CARVED_VERSION

        if style != "signals":
            raise ValueError("Only the signal readout has a Carved-specific overlay")
        version = CARVED_VERSION
    d = {}
    natural = style in ("vanilla", "fusion")
    title = {
        "vanilla": "原色 · 原版植被",
        "fusion": "原色 · 秋林与麦田",
        "minerals": "扩展 · 发光矿框",
        "signals": "扩展 · 红石读数" + ("（双向）" if dual else "（单向）"),
        "connections": "扩展 · 连接纹理",
        "flow": "扩展 · 水与熔岩流向",
    }[style]
    if natural:
        atelier(d)
        rails(d)
        garden(d)
        if style == "fusion":
            seasons(d, False)
            d.pop(entry("item/birch_leaves"))
    elif style == "signals":
        signals(d, dual, carved=carved)
    elif style == "minerals":
        minerals(d)
    elif style == "flow":
        flow(d)
    elif style == "connections":
        from connections import connections

        connections(d)
    suffix = style.capitalize() + ("-local" if natural else "") + ("-dual" if dual else "")
    path = local.work / f"Glade-MC-{version}-{suffix}.zip"
    meta = manifest(False, natural)
    if carved:
        heading = "红石与音符 · " + ("双向" if dual else "单向")
        meta["pack"]["description"] = [
            "",
            {"text": heading + "  2.3 A3", "color": "gold", "bold": True},
            {"text": "", "color": "aqua"},
        ]
        title = "P3 · 二选一 · 置于主包上方"
    meta["pack"]["description"][-1]["text"] = "\n" + title
    d["pack.mcmeta"] = jsbytes(meta)
    d["pack.png"] = cover()
    if carved:
        from options23 import badge

        d["pack.png"] = png(badge("signal", "R2" if dual else "R1", 3))
    d["license.txt"] = (local.ROOT / "LICENSE").read_bytes()
    d["credits.txt"] = (
        f"Glade {version} / {title}\nhttps://github.com/miluu2333/Glade-MC\n"
        "Original code and artwork by miluu2333, MIT. External works retain their own rights.\n"
        "NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.\n"
        + (
            "This private build contains material maps calculated from local inputs. Do not redistribute.\n"
            if natural
            else ""
        )
    ).encode("utf8")
    counts = Counter()
    anim = Counter()
    colours = []
    for key in sorted((local.paths if natural else set()) | set(d)):
        group = target(key)
        if not group:
            continue
        if key in d:
            colours.append(key)
        with Image.open(io.BytesIO(payload(key, d))) as im:
            desc = source_metadata(key, d)
            d.update(maps(key, im.convert("RGBA"), desc, natural=natural))
        counts[group] += 1
        if desc and desc.get("animation"):
            anim[group] += 1
    if style == "minerals":
        deposit_light(d)
    temp = path.with_suffix(".tmp")
    export_zip(temp, d)
    info = check(temp, natural, profile=style)
    if carved and path.exists() and hashlib.sha256(path.read_bytes()).digest() != hashlib.sha256(temp.read_bytes()).digest():
        raise ValueError("Select a fresh --out to preserve " + str(path))
    temp.replace(path)
    report = {
        "version": version,
        "style": "carved-signals" if carved else style,
        "checks": info,
        "maps": dict(counts),
        "animated": dict(anim),
        "local_maps": natural,
        "models": sorted(p for p in d if p.startswith(local.a + "models/block/")),
        "colour_assets": colours,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "bytes": path.stat().st_size,
    }
    local.savejson(path.with_suffix(".summary.json"), report)
    print(path.name, info, "colour assets", len(colours), report["sha256"], flush=True)
    return path


def build_profile(style, dual=False):
    if style == "carved-signals":
        package("signals", dual, carved=True)
    elif style == "addons":
        package("signals", dual)
        package("minerals")
        package("connections")
        package("flow")
    else:
        package(style)
