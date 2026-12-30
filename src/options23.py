"""Build small, independently selectable layers for the Carved line."""

import io
import json
from dataclasses import dataclass
from functools import partial
from collections.abc import Callable

import numpy as np
from PIL import Image, ImageDraw

import local
from assemble import cover, export_zip, target
from benches import stock
from connections import BORDERS, marked
from contacts import fringe, link
from courses import PLANKS
from fittings import panels
from flow import flow
from glazing import glass, lamps, panes
from fretwork import grates
from grove import CARVED_VERSION, digest
from inlay import trims
from kiln import kiln
from orchard import red_birch, senescence, side_grass, sparse
from outcrops import ORES
from pbr import jsbytes, maps, png
from tuning import print_center
from validate import check
from woodland import woodland
from workshop import mineral_mask

BIND = local.a + "optifine/ctm/dovetail/"
COLOURS = {
    "copper": "df8659",
    "gold": "ffd568",
    "iron": "efbd96",
    "diamond": "78eae7",
    "coal": "727478",
    "emerald": "4fe68b",
    "lapis": "6699e0",
    "redstone": "f65a47",
    "quartz": "f3d7d2",
}


def timber(d):
    # No rule can reach a barrel, a slab, or any non-plank face.
    for i, key in enumerate(PLANKS):
        fringe(d, key, PLANKS[i + 1 :], "wood", "all", 12)


def borders(d):
    for name, kind in ORES.items():
        folder = BIND + name + "/"
        colour = bytes.fromhex(COLOURS[kind.removeprefix("nether_")])
        tiles = []
        for i, flags in enumerate(BORDERS):
            if flags == "-":
                tiles.append("<skip>")
                continue
            im = Image.new("RGBA", (16, 16))
            for x in range(16):
                for y in range(16):
                    if marked(flags, x, y):
                        im.putpixel((x, y), (*colour, 255))
            d[folder + str(i) + ".png"] = png(im)
            tiles.append(str(i))
        link(
            d,
            folder,
            "overlay_ctm",
            " ".join(tiles),
            dict(
                matchBlocks=name,
                matchTiles=name,
                connect="block",
                orient="NONE",
                layer="cutout",
                prioritize="true",
            ),
        )


def gleam(d):
    # Private map-only layer. Keep the same roughness, F0 and height as the main
    # pack; light only the mineral islands the main finish selected.
    for name, kind in ORES.items():
        p = local.base + name + ".png"
        im = local.img(p)
        channels = maps(p, im, grove=True, carved=True)
        key = p[:-4] + "_s.png"
        pixels = np.array(Image.open(io.BytesIO(channels[key])).convert("RGBA"))
        mask = mineral_mask(name, np.asarray(im))
        if not mask.any() or mask.all():
            raise ValueError("Indistinct mineral layer " + name)
        pixels[..., 3] = np.where(mask, 43 if kind == "coal" else 83, 255)
        channels[key] = png(Image.fromarray(pixels))
        d.update(channels)


@dataclass(frozen=True)
class Option:
    name: str
    glyph: str
    title: str
    artist: Callable
    family: str
    priority: int = 2
    continuity: bool = False
    client: bool = False


OPTIONS = (
    Option(
        "Glass-Speckled",
        "G1",
        "玻璃 · 点纹",
        partial(glass, finish="speckled"),
        "glass",
        3,
        True,
    ),
    Option(
        "Glass-Diagonal",
        "G2",
        "玻璃 · 对角点",
        partial(glass, finish="diagonal"),
        "glass",
        3,
        True,
    ),
    Option(
        "Glass-Clear",
        "G3",
        "玻璃 · 无点",
        partial(glass, finish="clear"),
        "glass",
        3,
        True,
    ),
    Option("Pane", "PN", "玻璃板 · 斜切弯角", panes, "pane"),
    Option("Joinery", "DO", "组合版 · 榫接门窗", panels, "doors"),
    Option("Inlay-local", "IN", "穿戴纹饰 · 镶嵌微光", trims, "inlay", 2, False, True),
    Option("Kiln-local", "KL", "红色下界砖 · 窑釉", kiln, "kiln", 2, False, True),
    Option("Grates", "CU", "铜格栅 · 同氧化等级", grates, "grate", 2, True),
    Option("Lamps", "ON", "红石灯 · 仅接亮灯", lamps, "lights", 2, True),
    Option("Timber", "WD", "木板 · 错缝拼接", timber, "timber", 2, True),
    Option("Sod", "SD", "草方块 · 垂草边", side_grass, "sod"),
    Option("Autumn", "RD", "白桦 · 枫红", red_birch, "birch", 4),
    Option("Wilt", "DR", "自然叶 · 枯萎提示", senescence, "wilt"),
    Option("Light-Leaves", "LT", "树冠 · 轻量模型", sparse, "sparse"),
    Option("Current", "FL", "水与熔岩 · 流向", partial(flow, faint=True), "current"),
    Option("Ore-Border", "O1", "矿石 · 矿脉外缘", borders, "ore", 2, True),
    Option("Ore-Gleam-local", "O2", "矿石 · 微光", gleam, "ore", 2, False, True),
)

ACCENT = {
    "core": "efca80",
    "glass": "77d7e4",
    "pane": "8ed9cb",
    "doors": "dfb37b",
    "inlay": "ab99e5",
    "kiln": "e67662",
    "grate": "c58b5e",
    "lights": "ffc279",
    "timber": "d1a471",
    "sod": "aaca68",
    "birch": "ff8664",
    "wilt": "caa679",
    "sparse": "91ba70",
    "current": "7bb3e9",
    "ore": "eac175",
    "signal": "fc7770",
}


def badge(family, code, rank):
    art = Image.open(io.BytesIO(cover())).convert("RGB")
    pen = ImageDraw.Draw(art)
    c = "#" + ACCENT[family]
    pen.rectangle((0, 35, 63, 63), fill="#162328")
    pen.rectangle((0, 34, 63, 36), fill=c)
    print_center(pen, code, 20, 41, 4, c)
    pen.rectangle((40, 40, 59, 60), fill=c)
    print_center(pen, str(rank), 49, 43, 3, "#162328")
    return art


def filenames(option):
    return f"Glade-MC-{CARVED_VERSION}-{option.name}.zip"


def art(d, option):
    option.artist(d)
    for name, raw in sorted(d.copy().items()):
        if not target(name) or name.endswith(("_s.png", "_n.png")):
            continue
        if name[:-4] + "_s.png" in d:
            continue
        im = Image.open(io.BytesIO(raw)).convert("RGBA")
        anim = json.loads(d.get(name + ".mcmeta", b"{}"))
        if option.family in ("glass", "pane"):
            # Sheet edges remain transparent away from the contour.
            alpha = np.asarray(im)[..., 3] > 0
            spec = np.zeros((im.height, im.width, 4), dtype=np.uint8)
            spec[:] = (0, 10, 0, 255)
            spec[alpha] = (208, 11, 1, 255)
            d[name[:-4] + "_s.png"] = png(Image.fromarray(spec))
            d[name[:-4] + "_n.png"] = png(
                Image.new("RGBA", im.size, (128, 128, 255, 254))
            )
        else:
            d.update(maps(name, im, anim, grove=True, carved=True))


def build_options():
    foundation = {}
    woodland(foundation)
    stock(foundation)
    records = []
    for option in OPTIONS:
        d = {}
        art(d, option)
        requirements = ["P" + str(option.priority)]
        if option.family == "glass":
            requirements.append("三选一")
        if option.family == "ore":
            requirements.append("二选一")
        if option.continuity:
            requirements.append("Continuity")
        if option.client:
            requirements.append("LabPBR")
            requirements.append("仅本机")
        d["pack.mcmeta"] = jsbytes(
            {
                "pack": {
                    "pack_format": 34,
                    "description": [
                        "",
                        {
                            "text": option.title + "  2.3 A3",
                            "color": "gold",
                            "bold": True,
                        },
                        {"text": "\n" + " · ".join(requirements), "color": "aqua"},
                    ],
                }
            }
        )
        d["pack.png"] = png(badge(option.family, option.glyph, option.priority))
        d["license.txt"] = (local.ROOT / "LICENSE").read_bytes()
        d["credits.txt"] = (
            f"Glade {CARVED_VERSION} / {option.name} / Java 1.21.1\n"
            "https://github.com/miluu2333/Glade-MC\nOriginal code and art by miluu2333, MIT.\n"
            "NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.\n"
            + (
                "Local derived material maps. Do not redistribute.\n"
                if option.client
                else ""
            )
        ).encode("utf8")
        path = local.work / filenames(option)
        temp = path.with_suffix(".tmp")
        export_zip(temp, d)
        checks = check(
            temp,
            option.client,
            profile="extensions",
            layers=foundation if option.family in ("sparse", "wilt", "doors") else {},
        )
        if path.exists() and digest(path) != digest(temp):
            raise ValueError("Select a fresh --out to preserve " + str(path))
        temp.replace(path)
        report = dict(
            version=CARVED_VERSION,
            style="carved-extras",
            file=path.name,
            family=option.family,
            title=option.title,
            priority=option.priority,
            private=option.client,
            continuity=option.continuity,
            sha256=digest(path),
            checks=checks,
            rules=sum(k.endswith(".properties") for k in d),
        )
        local.savejson(path.with_suffix(".summary.json"), report)
        records.append(report)
        print(path.name, len(d), report["sha256"][:12], flush=True)
    local.savejson(
        local.work / ("Glade-MC-" + CARVED_VERSION + "-Options.json"), records
    )
    return records
