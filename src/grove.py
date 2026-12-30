"""Java 1.21.1 Grove build. Assemble public art and private pixel-aware maps separately."""

import hashlib
import io
import json
import zipfile
from collections import Counter
from pathlib import Path

from PIL import Image

import local
from assemble import cover, export_zip, target
from atelier import atelier
from contacts import contacts
from courses import construction
from garden import garden
from gear import materials
from handcraft import small_goods
from inventory import illustrated
from meadow import harvest, small_flowers
from pbr import carved_key, jsbytes, maps, png
from profiles import rails
from seasons import petals
from surfaces import name_and_category, finish
from validate import check
from woodland import undergrowth, woodland

VERSION = "2.2.0"
CARVED_VERSION = "2.3.0-alpha.3"
# Low to high. The two adapters deliberately precede any reads of the four packages.
STACK = {
    "MB-3D 1.6.0 Glade compat": "f70a4702cdeb1ef0ef2f47b24612b6b404ac4eb85ad71f4c8247e211efdbd2fe",
    "Classic 3D 2.0.0-a9": "54d0a13486593745aa68ce524edc981ee7434018d0eb77baaf0149650d139ce7",
    "3D Default 1.16.0": "bba6f1e688710540e912db13293f49ad23fcc2fd9d1e9f927bb3d9857dbfd047",
    "Vervada 1.0.1 Glade local": "5c121f854c7a9d0358c48cdfdedea11323296bf6923e1256c3bb384353318945",
}
CARVED_STACK = {k: v for k, v in STACK.items() if not k.startswith("Vervada ")}
CARVED_STACK["Vervada 1.0.1 Glade Carved plants only"] = (
    "491d9cfe6b4a3f0c049a5b8c6dbf89be38de01ae32bff779d3efd5c38f2bee80"
)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def active(formats):
    if isinstance(formats, int):
        return formats == 34
    if isinstance(formats, dict):
        return formats["min_inclusive"] <= 34 <= formats["max_inclusive"]
    return formats[0] <= 34 <= formats[1]


def read_bases(folder, *, stack=STACK):
    found = {
        digest(path): path
        for path in Path(folder).glob("*.zip")
        if path.stat().st_size < 16_000_000
    }
    layers = {}
    for label, expected in stack.items():
        if expected not in found:
            helpfile = (
                "CARVING.md (--plants-only)" if stack is CARVED_STACK else "GROVE.md"
            )
            raise ValueError(f"{label} missing in {folder}. See docs/" + helpfile)
        with zipfile.ZipFile(found[expected]) as z:
            mc = json.loads(z.read("pack.mcmeta").decode("utf-8-sig"))
            folders = [""] + [
                e["directory"] + "/"
                for e in mc.get("overlays", {}).get("entries", [])
                if active(e["formats"])
            ]
            for prefix in folders:
                for n in z.namelist():
                    if not n.startswith(prefix + local.ts) or not n.endswith(
                        (".png", ".png.mcmeta")
                    ):
                        continue
                    k = n[len(prefix) :]
                    if (
                        k.endswith(".png")
                        and k + ".mcmeta" in layers
                        and n + ".mcmeta" not in z.NameToInfo
                    ):
                        layers.pop(k + ".mcmeta")
                    layers[k] = z.read(n)
    return layers


def descriptor(style, private, *, carved=False):
    title = "林野 · 原色组合" if style == "grove-stack" else "林野 · 独立版"
    if carved:
        title = title.replace("林野", "雕刻")
    if private:
        title += " · 本地材质"
    desc = {
        "pack": {
            "pack_format": 34,
            "description": [
                "",
                {
                    "text": "林间微光 " + (CARVED_VERSION if carved else VERSION),
                    "color": "gold",
                    "bold": True,
                },
                {"text": "   Java 1.21.1\n", "color": "white"},
                {"text": title, "color": "green"},
            ],
        }
    }
    if carved:
        desc["pack"]["description"] = [
            "",
            {
                "text": title.replace("本地材质", "本机增强"),
                "color": "gold",
                "bold": True,
            },
            {"text": "\nP0 · Java 1.21.1 · 2.3 A3", "color": "aqua"},
        ]
    if style == "grove-stack":
        desc["filter"] = {
            "block": [
                {
                    "namespace": "minecraft",
                    "path": r"optifine/ctm/overlays/(?:coarse_dirt/coarse_dirt|dirt/dirt|grass_block/grassoverlay)\.properties",
                }
            ]
        }
    return jsbytes(desc)


def synthetic(key):
    """Procedural public maps for structural materials. No RGB guide from the client."""
    if not key.startswith(local.base) or key + ".mcmeta" in local.paths:
        return
    name, category = name_and_category(key)
    mat = finish(name, category)
    if mat not in {
        "boards",
        "glaze",
        "porcelain",
        "fired brick",
        "mud brick",
        "dressed stone",
        "biscuit",
        "concrete",
        "sand",
        "stone",
        "polished",
        "cobble",
        "grass",
        "earth",
        "paper",
        "bark",
        "end grain",
        "powder",
        "snow",
        "fabric",
        "cut wood",
        "diamond",
        "emerald",
        "gold",
        "black metal",
        "copper",
        "iron",
        "glass",
        "cast",
        "ice",
        "coal",
        "chalk",
        "obsidian",
        "gem",
        "lapis",
        "foliage",
        "straw",
        "sponge",
        "moss",
        "gel",
    }:
        return
    if any(
        x in name
        for x in (
            "_ore",
            "lantern",
            "furnace",
            "_door",
            "_trapdoor",
            "anvil",
            "barrel",
            "piston",
            "smithing",
            "_table",
            "loom",
            "rail",
            "raw_",
            "iron_bars",
            "chain",
            "_bulb",
            "exposed_",
            "weathered_",
            "copper_grate",
            "_candle",
            "potted",
            "_on",
            "_light",
        )
    ):
        return
    # A constant guide means no height for decorative printing. Joints, panel
    # bevels and surface finishes are generated by the independent course rules.
    return Image.new(
        "RGBA",
        (16, 16),
        (76, 151, 125, 255) if name.startswith("oxidized_") else (126, 126, 126, 255),
    )


def generated(style, *, ledger=None):
    d = {}
    raised = 0
    if style == "grove":
        raised = illustrated(d)
        gear = {}
        materials(gear)
        d.update(
            {
                k: v
                for k, v in gear.items()
                if "/models/armor/" in k or "/shield_base" in k
            }
        )
    atelier(d)
    rails(d)
    garden(d)
    construction(d)
    woodland(d)
    undergrowth(d)
    small_flowers(d)
    harvest(d)
    petals(d)
    small_goods(d)
    if ledger is not None:
        from workshop import carve
        from fittings import fittings, panels

        blocks = carve(d, ledger)
        fittings(d)
        if style == "grove":
            panels(d)
    else:
        blocks = contacts(d)
    return d, blocks, raised


def material_input(key, data, layers, private, *, carved=False):
    if key in data:
        src = data
        source = "art"
    elif not private:
        im = synthetic(key)
        if carved and im is None:
            from workshop import layout_source

            im = layout_source(key)
        if im is not None:
            return im, None, "layout"
        return
    elif key in layers:
        src = layers
        source = "model pack"
    else:
        im = local.img(key)
        desc = (
            json.loads(local.src(key + ".mcmeta").decode("utf-8-sig"))
            if key + ".mcmeta" in local.paths
            else None
        )
        return im, desc, "local client"
    im = Image.open(io.BytesIO(src[key])).convert("RGBA")
    return im, json.loads(src.get(key + ".mcmeta", b"{}").decode("utf-8-sig")), source


def build(style, folder=None, *, carved=False, client_only=False):
    if client_only and (folder or not carved or style != "grove"):
        raise ValueError("Client-only maps require the standalone Carved build")
    stack = CARVED_STACK if carved else STACK
    layers = read_bases(folder, stack=stack) if folder else {}
    private = bool(layers) or client_only
    suffix = ("-Stack" if style == "grove-stack" else "") + (
        "-local" if private else ""
    )
    version = CARVED_VERSION if carved else VERSION
    edition = "Carved" if carved else "Grove"
    ledger = {} if carved else None
    path = local.work / f"Glade-MC-{version}-{edition}{suffix}.zip"
    d, states, count = generated(style, ledger=ledger)
    d["pack.mcmeta"] = descriptor(style, private, carved=carved)
    d["pack.png"] = cover()
    if carved:
        from options23 import badge

        code = ("C" if style == "grove-stack" else "S") + ("2" if private else "1")
        d["pack.png"] = png(badge("core", code, 0))
    d["license.txt"] = (local.ROOT / "LICENSE").read_bytes()
    d["credits.txt"] = (
        f"Glade {edition} {version} / miluu2333\nhttps://github.com/miluu2333/Glade-MC\n"
        "Original art, models and code: MIT. External works retain their own rights.\n"
        "Resource pack for Java 1.21.1. Connected surfaces use the Continuity/OptiFine CTM format.\n"
        "NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.\n"
        + (
            (
                "Stack build. Use the separate plants-only adapter. See docs/CARVING.md.\n"
                if carved
                else "Stack build. Install compatible packs separately. See docs/GROVE.md.\n"
            )
            if style == "grove-stack"
            else ""
        )
        + (
            "Local material maps derived from the user's game and locally installed packs. Do not redistribute.\n"
            if private
            else ""
        )
    ).encode("utf8")
    counts, groups = Counter(), Counter()
    records = {}
    for key in sorted(local.paths | set(layers) | set(d)):
        name = target(key)
        if (
            not name
            and key.startswith((local.ts + "classic-3d/", local.ts + "sprite/"))
            and key.endswith(".png")
        ):
            name = "model"
        if not name or key.endswith(("_n.png", "_s.png", "_e.png")):
            continue
        entry = material_input(key, d, layers, private, carved=carved)
        if entry is None:
            continue
        im, desc, source = entry
        if not all(key[:-4] + channel in d for channel in ("_n.png", "_s.png")):
            d.update(maps(key, im, desc, grove=True, carved=carved))
        counts[source] += 1
        groups[name] += 1
        lookup = carved_key(key) if carved else key
        records[key] = [source, finish(*name_and_category(lookup))]
        if carved:
            from workshop import material_label

            records[key][1] = material_label(lookup, records[key][1])
    temp = path.with_suffix(".tmp")
    export_zip(temp, d)
    info = check(temp, True, profile=style, layers=layers)
    if carved:
        from terrain import check_contacts
        from silhouette import verify_models

        info["contacts"] = check_contacts(temp)
        info["parts"] = verify_models(temp, ledger)
    if path.exists() and digest(path) != digest(temp):
        raise ValueError("Select a fresh --out to preserve " + str(path))
    temp.replace(path)
    report = dict(
        version=version,
        style="carved-local"
        if client_only
        else style.replace("grove", "carved")
        if carved
        else style,
        sha256=digest(path),
        bytes=path.stat().st_size,
        private=private,
        inputs=stack if layers else {},
        maps=dict(counts),
        categories=dict(groups),
        checks=info,
        connections=sum(k.endswith(".properties") for k in d),
        geometry_from_illustrations=count,
        blockstates=len(states),
    )
    if carved:
        report["carved_models"] = len(ledger)
        report["transitions"] = dict(Counter(r["transition"] for r in states.values()))
        local.savejson(path.with_suffix(".parts.json"), ledger)
    local.savejson(path.with_suffix(".summary.json"), report)
    local.savejson(path.with_suffix(".surfaces.json"), records)
    local.savejson(path.with_suffix(".blocks.json"), states)
    print(path.name, report, flush=True)
    return path
