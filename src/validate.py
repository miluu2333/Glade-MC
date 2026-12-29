"""Static release checks. Read the assembled bytes with the selected dependency stack."""

import io
import itertools
import json
import zipfile
from pathlib import PurePosixPath

from PIL import Image

import local
from models import deref, entry, resolve
from registry import meta


def require(ok, what):
    if not ok:
        raise ValueError(str(what))


def matches(condition, state):
    if "OR" in condition:
        return any(matches(o, state) for o in condition["OR"])
    if "AND" in condition:
        return all(matches(o, state) for o in condition["AND"])
    return all(state[k] in v.split("|") for k, v in condition.items())


def redstone(parts):
    # Every directional state, even normally unreachable ones, must have exactly one signal readout.
    variants = 0
    for values in itertools.product(("none", "side", "up"), repeat=4):
        state = dict(zip(("north", "east", "south", "west"), values))
        for power in range(16):
            state["power"] = str(power)
            targets = [
                p["apply"]
                for p in parts
                if "glade/redstone_signal_" in p["apply"]["model"] and matches(p["when"], state)
            ]
            require(
                len(targets) == 1 and targets[0]["model"] == f"block/glade/redstone_signal_{power}", state
            )
            rotate = (
                90
                if values[1] == values[3] == "none" and (values[0] != "none" or values[2] != "none")
                else 0
            )
            require(targets[0].get("y", 0) == rotate, state)
            variants += 1
    return variants


def refs(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "model" and isinstance(v, str):
                yield v
            else:
                yield from refs(v)
    elif isinstance(obj, list):
        for x in obj:
            yield from refs(x)


def check(path, full=False):
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        require(len(names) == len(z.infolist()) and z.testzip() is None, "ZIP consistency")
        require(
            {"pack.mcmeta", "pack.png", "license.txt", "credits.txt"} <= names, "Incomplete pack root"
        )
        require(json.loads(z.read("pack.mcmeta"))["pack"]["pack_format"] == 34, "Expected Java 1.21.1")
        d = {n: z.read(n) for n in names if n.endswith(".json")}
        dimensions = {}
        for n in names:
            p = PurePosixPath(n)
            require(not p.is_absolute() and ".." not in p.parts and "\\" not in n, n)
            require(
                n in {"pack.mcmeta", "pack.png", "license.txt", "credits.txt"}
                or (n.startswith(local.a) and p.suffix in {".json", ".mcmeta", ".properties", ".png"}),
                n,
            )
            if n.endswith((".json", ".mcmeta")):
                json.loads(z.read(n))
            if n.endswith(".png"):
                with Image.open(io.BytesIO(z.read(n))) as im:
                    dimensions[n] = im.size
                    im.load()
                    if n.startswith(local.ts) and not n.endswith(("_s.png", "_n.png")):
                        # Neither a copied source PNG nor an unchanged image in a new encoding belongs here.
                        for src in (local.jar, local.st):
                            if src and n in src.NameToInfo:
                                with Image.open(io.BytesIO(src.read(n))) as old:
                                    require(
                                        im.size != old.size
                                        or im.convert("RGBA").tobytes() != old.convert("RGBA").tobytes(),
                                        f"Repeated colour image: {n}",
                                    )
            if n.endswith(".png.mcmeta"):
                require(n[:-7] in names, n)
        for s in ("_s.png", "_n.png"):
            group = {n[:-6] for n in names if n.endswith(s)}
            if s == "_s.png":
                specs = group
            else:
                require(specs == group, "Unpaired material maps")
        for prefix in sorted(specs):
            source = prefix + ".png"
            normal = prefix + "_n.png"
            spec = prefix + "_s.png"
            if source in names:
                size = dimensions[source]
                desc = json.loads(z.read(source + ".mcmeta")) if source + ".mcmeta" in names else {}
            else:
                require(full and source in local.paths, source)
                with Image.open(io.BytesIO(local.src(source))) as im:
                    size = im.size
                owner = local.first(source)
                desc = (
                    json.loads(owner.read(source + ".mcmeta").decode("utf-8-sig"))
                    if source + ".mcmeta" in owner.NameToInfo
                    else {}
                )
            require(dimensions[normal] == dimensions[spec] == size, source)
            for p in [normal, spec]:
                side = json.loads(z.read(p + ".mcmeta")) if p + ".mcmeta" in names else {}
                require(side.get("animation") == desc.get("animation"), p)
        sprites = {n for n in local.sets[1] if n.startswith(local.ts + "item/") and n.endswith(".png")}
        require(len(sprites) == 605 and sprites <= names, "Incorrect vanilla item texture coverage")
        available = local.paths | names
        todo = {"item/" + i for i in meta()} | {
            p[len(local.a + "models/") : -5] for p in d if p.startswith(local.a + "models/")
        }
        for n, b in d.items():
            if "/blockstates/" in n:
                todo.update(refs(json.loads(b)))
        checked = set()
        while todo:
            name = todo.pop().removeprefix("minecraft:")
            if name in checked:
                continue
            checked.add(name)
            m = resolve(d, name)
            for part in m["graph"]:
                require(entry(part) in available, f"Missing model: {name} → {part}")
            textures = m.get("textures", {})
            lookups = {f["texture"] for el in m.get("elements", []) for f in el["faces"].values()}
            lookups.update(textures.values())
            for value in lookups:
                tex = deref(textures, value)
                # 1.21.1 generates armour trims at atlas stitch time, not as individual PNGs.
                if tex.startswith("trims/items/") and "_trim_" in tex:
                    continue
                require(
                    not tex.startswith("#") and local.ts + tex + ".png" in available,
                    f"Unknown texture {tex} in {name}",
                )
            for override in m.get("overrides", []):
                todo.add(override["model"])
        states = redstone(json.loads(d[local.a + "blockstates/redstone_wire.json"])["multipart"])
        return {
            "registry": len(meta()),
            "models_checked": len(checked),
            "item_images": len(sprites),
            "map_pairs": len(specs),
            "redstone_states": states,
        }
