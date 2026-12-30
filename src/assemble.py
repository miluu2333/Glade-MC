"""Build Glade v2. Source colour art is generated locally, the dependency is a separate pack."""

import hashlib
import io
import json
import re
import zipfile
from collections import Counter

from PIL import Image, ImageDraw

from blocks import build_blocks
from circuits import circuits
from compat import compatibility, redwire
from tracks import tracks
from gear import materials
from joinery import joinery
from kilns import kilns
from local import ROOT, a, base, first, paths, savejson, src, st, ts, work
from minerals import minerals
from models import make_items
from pbr import goodpath, group, jsbytes, maps, png
from relief import refine
from seasons import seasons
from textiles import textiles


def cover():
    im = Image.new("RGB", (64, 64), "#20323c")
    g = ImageDraw.Draw(im)

    def boxc(x, y, X, Y, c):
        g.rectangle((x, y, X, Y), fill=c)

    def poly(points, c):
        g.polygon(points, fill=c)

    for j, c in enumerate(["#243849", "#29515b", "#366c6e", "#589281", "#86b789", "#eec17a"]):
        boxc(0, j * 6, 63, j * 6 + 5, c)
    for j, r in enumerate([10, 8, 6]):
        g.ellipse((44 - r, 15 - r, 44 + r, 15 + r), fill=["#acb87d", "#fad47d", "#fff1aa"][j])
    for x, y in [(8, 6), (31, 13), (16, 16), (58, 3)]:
        boxc(x, y, x + 1, y + 1, "#f9edbb")
    for x in [1, 8, 17, 35, 44, 53, 61]:
        y = 14 + (x * 17) % 10
        for j in [0, 4, 8, 12]:
            poly([(x, y + j), (x - 3 - j // 3, y + j + 7), (x + 3 + j // 3, y + j + 7)], "#24474b")
    poly([(4, 35), (31, 22), (59, 35), (31, 49)], "#9bc469")
    poly([(4, 35), (31, 49), (31, 63), (4, 49)], "#694231")
    poly([(59, 35), (31, 49), (31, 63), (59, 49)], "#423343")
    for i in range(27):
        h = 36 + i // 2
        depth = [3, 3, 4, 3, 6, 5, 6, 4, 3][(i // 2) % 9]
        boxc(4 + i, h, 4 + i, h + depth, "#5a8747")
        boxc(59 - i, h, 59 - i, h + depth, "#386d50")
        if i % 5 in (0, 1):
            boxc(4 + i, h + 8, 4 + i, h + 9, "#99633d")
            boxc(59 - i, h + 7, 59 - i, h + 8, "#79544d")
    boxc(20, 14, 25, 36, "#e9e0b9")
    boxc(24, 14, 26, 36, "#8f8262")
    for x, y in [(20, 20), (22, 27), (20, 33), (24, 23), (23, 31)]:
        boxc(x, y, x + 2, y + 1, "#53413b")
    for x, y, w, h, c in [
        (9, 12, 25, 10, "#9b4435"),
        (5, 14, 18, 6, "#cd5425"),
        (11, 7, 22, 10, "#df6928"),
        (18, 4, 10, 6, "#f39731"),
        (15, 8, 11, 6, "#ffb839"),
        (10, 11, 7, 6, "#ffbe4f"),
        (27, 13, 9, 6, "#c54423"),
        (5, 18, 6, 5, "#ee8425"),
        (25, 18, 5, 6, "#e3682b"),
    ]:
        boxc(x, y, x + w, y + h, c)
    for x, y in [(9, 13), (17, 8), (21, 5), (14, 12), (20, 14), (31, 13), (29, 20)]:
        boxc(x, y, x + 3, y + 1, "#ffcf61")
    for x, y in [(11, 35), (15, 32), (30, 39), (40, 33), (24, 42), (47, 36)]:
        boxc(x, y, x, y + 3, "#36613c")
        boxc(x - 1, y - 1, x + 1, y, "#fcf5c9")
        boxc(x, y, x, y, "#ffc146")
    for x, y in [(44, 28), (34, 36), (52, 20)]:
        r = 4 if x == 44 else 2
        boxc(x - r, y, x + r, y, "#fff2ad")
        boxc(x, y - r, x, y + r, "#fff2ad")
        boxc(x - 1, y - 1, x + 1, y + 1, "#fff8ce")
    return png(im.resize((128, 128), Image.Resampling.NEAREST))


def payload(n, d):
    return d[n] if n in d else src(n)


def source_metadata(n, d):
    if n in d:
        return json.loads(d[n + ".mcmeta"]) if n + ".mcmeta" in d else None
    z = first(n)
    if n + ".mcmeta" not in z.NameToInfo:
        return None
    return json.loads(z.read(n + ".mcmeta").decode("utf-8-sig"))


def target(n):
    if not (n.endswith(".png") and goodpath(n)):
        return None
    if n.startswith(base):
        return "block"
    if n.startswith(ts + "item/"):
        return "item"
    if n.startswith(ts + "models/armor/"):
        return "armor"
    if n.startswith(a + "optifine/ctm/"):
        return "ctm"
    if n.startswith(ts + "entity/"):
        name = n[len(ts + "entity/") :]
        if name.startswith(
            (
                "banner/",
                "banner_base",
                "bed/",
                "chest/",
                "conduit/",
                "decorated_pot/",
                "shield/",
                "shield_base",
                "shulker/",
                "trident",
                "horse/armor/",
                "wolf/wolf_armor",
                "elytra",
                "signs/",
                "boat/",
                "chest_boat/",
                "minecart",
                "bell/",
                "enchanting_table_book",
                "armorstand/",
                "iron_golem/",
                "lead_knot",
                "end_crystal/",
            )
        ) or name in {
            "creeper/creeper.png",
            "skeleton/skeleton.png",
            "skeleton/wither_skeleton.png",
            "zombie/zombie.png",
            "enderdragon/dragon.png",
            "piglin/piglin.png",
        }:
            return "entity"
    return None


VERSION = "2.1.0"


def manifest(overlay, full):
    line = "放在 Stay True 1.21 上方" if overlay else "独立版 · 放在默认资源包上方"
    if full:
        line += " · 本地全材质"
    return {
        "pack": {
            "pack_format": 34,
            "description": [
                "",
                {"text": "林间微光 V" + VERSION, "color": "gold", "bold": True},
                {"text": "   Java 1.21.1", "color": "white"},
                {"text": "\n" + line, "color": "gray"},
            ],
        }
    }


def export_zip(name, d):
    # Stable order, permissions, platform and timestamps keep identical inputs reproducible.
    with zipfile.ZipFile(name, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=7) as z:
        for path, b in sorted(d.items()):
            info = zipfile.ZipInfo(path, date_time=(2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, b, compress_type=zipfile.ZIP_DEFLATED, compresslevel=7)


def bundle(full=False, dual=False):
    overlay = bool(st)
    suffix = ("-StayTrue" if overlay else "") + ("-local" if full else "")
    if dual:
        suffix += "-dual"
    name = f"Glade-MC-{VERSION}{suffix}"
    target_path = work / (name + ".zip")
    d = {"pack.png": cover()}
    minerals(d)
    kilns(d)
    decor = build_blocks(d)
    details = make_items(d, decor)
    if len(details) != 1332:
        raise ValueError("Item registry mismatch")
    refine(d, details)
    textiles(d, details)
    joinery(d, details)
    materials(d)
    ct = compatibility(d) if overlay else 0
    redwire(d, dual=dual)
    circuits(d)
    tracks(d)
    seasons(d, overlay)
    meta = manifest(overlay, full)
    if overlay:
        overrides = [re.escape(n[len(a) :]) for n in sorted(d) if n.endswith(".properties")]
        meta["filter"] = {
            "block": [
                {"namespace": "minecraft", "path": r"blockstates/cut_sandstone\.json"},
                {"namespace": "minecraft", "path": "(?:" + "|".join(overrides) + ")"},
            ]
        }
    d["pack.mcmeta"] = jsbytes(meta)
    stats = Counter()
    an = Counter()
    mats = Counter()
    # Only local builds use third-party colour data to derive material maps.
    for key in sorted((paths if full else set()) | set(d)):
        typ = target(key)
        if not typ:
            continue
        im = Image.open(io.BytesIO(payload(key, d))).convert("RGBA")
        desc = source_metadata(key, d)
        if desc and "animation" in desc:
            an[typ] += 1
        stats[typ] += 1
        mats[group(key)] += 1
        d.update(maps(key, im, desc))
    d["license.txt"] = (ROOT / "LICENSE").read_bytes()
    d["credits.txt"] = (
        "Glade / 林间微光   " + VERSION + "\nhttps://github.com/miluu2333/Glade-MC\n"
        "Original source and artwork by miluu2333, MIT. Third-party works retain their own rights.\n"
        "NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.\n"
        + (
            "Requires Stay True 1.21 by HaiMcFly (haimcyfly), distributed separately.\nhttps://www.curseforge.com/minecraft/texture-packs/stay-true/files/5493450\n"
            if overlay
            else ""
        )
        + (
            "Local material maps were calculated from external inputs. For local use only.\n"
            if full
            else ""
        )
    ).encode("utf8")
    for path in d:
        if not goodpath(path) or path.startswith("/") or ".." in path.split("/"):
            raise ValueError(path)
    summary = {
        "version": VERSION,
        "mode": "stay-true" if overlay else "standalone",
        "local_maps": full,
        "signals": "dual" if dual else "single",
        "models": sorted(decor),
        "categories": dict(Counter(details.values())),
        "maps": dict(stats),
        "animated": dict(an),
        "materials": dict(mats),
        "ctm": ct,
        "color": sum(
            1
            for n in d
            if n.startswith(ts) and n.endswith(".png") and not n.endswith(("_n.png", "_s.png"))
        ),
    }
    temp = work / (name + ".tmp")
    export_zip(temp, d)
    from validate import check

    summary["checks"] = check(temp, full)
    print(summary["checks"])
    temp.replace(target_path)
    summary.update(
        entries=len(d),
        size=target_path.stat().st_size,
        sha256=hashlib.sha256(target_path.read_bytes()).hexdigest(),
    )
    savejson(work / (name + ".coverage.json"), details)
    savejson(work / (name + ".summary.json"), summary)
    print(
        target_path.name,
        len(details),
        "items,",
        summary["color"],
        "colour textures,",
        sum(stats.values()),
        "map pairs",
    )
    print("SHA-256", summary["sha256"])
    return target_path
