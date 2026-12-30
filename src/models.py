import json
import random
import re

import numpy as np
from PIL import Image, ImageDraw

import artcheck
import flora
import icons as ic
from local import a, orig, paths, ts
from pbr import jsbytes, match, png
from registry import meta as registry

DIRS = ("down", "up", "north", "south", "west", "east")


def entry(p):
    return a + "models/" + p.replace("minecraft:", "") + ".json"


def resolve(d, path):
    merged = {}
    layers = []
    while path:
        path = path.replace("minecraft:", "")
        if path.startswith("builtin/"):
            break
        if path in layers:
            raise ValueError(path)
        layers.append(path)
        key = entry(path)
        if key not in paths and key not in d:
            break
        obj = json.loads(d[key]) if key in d else orig(key)
        for k, v in obj.items():
            if k in ["textures", "display"]:
                merged[k] = {**v, **merged.get(k, {})}
            elif k not in merged:
                merged[k] = v
        path = obj.get("parent")
    merged["graph"] = layers
    return merged


def deref(tex, key):
    visited = set()
    while key.startswith("#"):
        if key in visited or key[1:] not in tex:
            break
        visited.add(key)
        key = tex[key[1:]]
    return key.replace("minecraft:", "")


def box(F, T, tex, faces=DIRS, uv=None, shade=True, cull=False, rot=None, tint=None):
    if type(tex) is not dict:
        tex = dict.fromkeys(faces, tex)
    obj = {"from": list(F), "to": list(T), "faces": {}}
    if not shade:
        obj["shade"] = False
    if rot:
        obj["rotation"] = rot
    for k in faces:
        if k not in tex:
            continue
        face = {"texture": tex[k]}
        if uv is not None:
            v = uv.get(k) if isinstance(uv, dict) else uv
            if v is not None:
                face["uv"] = list(v)
        if cull:
            face["cullface"] = k
        if tint is not None:
            face["tintindex"] = tint
        obj["faces"][k] = face
    return obj


def pose(r=(0, 0, 0), t=(0, 0, 0), s=1.0):
    return {
        "rotation": list(r),
        "translation": list(t),
        "scale": list(s) if isinstance(s, (tuple, list)) else [s, s, s],
    }


def cutcube(tex):
    # A cabinet-maker's stepped bevel. Its 6 square panels, not the thin edge rails, carry the full material.
    e = []
    u = 0.44
    v = 16 - u
    for axis in range(3):
        for side in range(2):
            f = [u] * 3
            t = [v] * 3
            f[axis] = 0 if not side else v
            t[axis] = u if not side else 16
            d = (("west", "east"), ("down", "up"), ("north", "south"))[axis]
            e.append(box(f, t, tex, [face for face in DIRS if face != d[1 - side]]))
    return e


def toolgeo(n, im):
    pix = np.asarray(im).astype(np.float32)
    valid = pix[..., 3] > 30
    val = pix[..., :3] @ np.array([0.3, 0.57, 0.13])
    deep = any(
        x in n
        for x in ("ingot", "emerald", "diamond", "pearl", "amethyst", "mace", "apple", "lantern", "bell")
    ) and "_" not in n.replace("_ingot", "").replace("_shard", "").replace("_pearl", "")
    weapon = any(n.endswith("_" + k) for k in ("sword", "axe", "hoe", "pickaxe", "shovel")) or n in [
        "mace",
        "stick",
        "blaze_rod",
        "breeze_rod",
    ]
    added = 1.12 if deep else 0.06
    halo = valid & ~(
        np.roll(valid, 1, 0) & np.roll(valid, -1, 0) & np.roll(valid, 1, 1) & np.roll(valid, -1, 1)
    )
    q = np.where(valid, np.where(halo, 1, np.where(val > 145, 3, 2)), 0)
    if n.endswith("_sword"):
        ygrid, xgrid = np.indices(valid.shape)
        # Layer the fuller, cutting edge and guard separately from the leather grip.
        q = np.where(valid & (xgrid - ygrid > -2), np.clip(3 - np.abs(xgrid + ygrid - 15), 1, 3), q)
        q = np.where(valid & (xgrid - ygrid >= -5) & (xgrid - ygrid <= -3), 4, q)
    elems = []
    seen = np.zeros_like(valid)
    for y in range(16):
        for x in range(16):
            tier = q[y, x]
            if seen[y, x] or not tier:
                continue
            u = x + 1
            v = y + 1
            while u < 16 and not seen[y, u] and q[y, u] == tier:
                u += 1
            while v < 16 and (q[v, x:u] == tier).all() and not seen[v, x:u].any():
                v += 1
            seen[y:v, x:u] = True
            z = [0, 0.43 + added * 0.6, 0.80 + added, 0.99 + added * 1.25, 1.46][tier]
            if weapon and x < 6 and y > 9:
                z *= 0.8
            uv = {
                "south": [x, y, u, v],
                "north": [u, y, x, v],
                "up": [x, y, u, y + 0.8],
                "down": [x, v - 0.8, u, v],
                "west": [x, y, x + 0.82, v],
                "east": [u - 0.82, y, u, v],
            }
            f = ["south", "north"]
            if x == 0 or (q[y:v, x - 1] < tier).any():
                f.append("west")
            if u == 16 or (q[y:v, u] < tier).any():
                f.append("east")
            if y == 0 or (q[y - 1, x:u] < tier).any():
                f.append("up")
            if v == 16 or (q[v, x:u] < tier).any():
                f.append("down")
            elems.append(
                box([x, 16 - v, round(8 - z, 3)], [u, 16 - y, round(8 + z, 3)], "#sprite", f, uv)
            )
    display = {
        "gui": pose((8, -13, -3) if deep else (7, -11, 0), s=0.98),
        "ground": pose((8, 0, 0), (0, 2, 0), 0.53),
        "fixed": pose((0, 180, 0)),
        "head": pose((0, 180, 0), (0, 12, 7), 1.0),
    }
    for side, sg in [("righthand", 1), ("lefthand", -1)]:
        display["thirdperson_" + side] = (
            pose((0, -90 * sg, 54 * sg), (0, 4, 0.4), 0.86)
            if weapon
            else pose((5, -10 * sg, 5), (0, 3, 0.8), 0.59)
        )
        display["firstperson_" + side] = (
            pose((1, -83 * sg, 26 * sg), (1.1, 3.3, 1.12), 0.69)
            if weapon
            else pose((2, -18 * sg, 14 * sg), (1.3, 3.1, 1.25), 0.62)
        )
    return {
        "gui_light": "front",
        "ambientocclusion": False,
        "textures": {"particle": "item/" + n, "sprite": "item/" + n},
        "display": display,
        "elements": elems,
    }


def customgui(n):
    if n.endswith("_bed"):
        return pose((26, 149, 0), (1.7, 3.2, 0), 0.558)
    if n.endswith("_banner"):
        return pose((17, 29, 0), (0, -3.2, 0), 0.555)
    if n.endswith(("_head", "_skull")):
        return pose((21, 30, 0), (0, 3, 0), 1.055 if n != "dragon_head" else 0.91)
    if n == "conduit":
        return pose((22, 32, 0), s=1.10)
    if n == "shield":
        return pose((10, -17, -9), (1, 2.8, 0), 0.684)
    if n == "decorated_pot":
        return pose((23, 35, 0), s=0.66)
    return pose((24, 34, 0), s=0.656)


def special(n, d, m):
    # Preserve Minecraft's live entity renderers and NBT, including user skin, banner patterns and shield blocking.
    o0 = orig(entry("item/" + n))
    p = o0.get("parent", "")
    if not p.startswith("builtin"):
        obj = {"parent": p, "display": {"gui": customgui(n)}}
        if o0.get("textures"):
            obj["textures"] = o0["textures"]
    else:
        # These four base entities have no model template and need their own item transforms.
        obj = {
            "parent": "builtin/entity",
            "display": {"gui": customgui(n)},
            "textures": o0.get("textures", {}),
        }
        for k, v in o0.get("display", {}).items():
            if k != "gui":
                obj["display"][k] = v
        if "overrides" in o0:
            obj["overrides"] = o0["overrides"]
    d[entry("item/" + n)] = jsbytes(obj)


def eggs(d, key):
    o = ic.Sprite()
    rand = random.Random(ic.seed(key))
    positions = [
        (x, y)
        for x in range(4, 12)
        for y in range(4, 13)
        if (x - 7.5) ** 2 + ((y - 8) * 0.81) ** 2 < 15.8
    ]
    rand.shuffle(positions)
    dots = []
    for x, y in positions:
        if any((x - i) ** 2 + (y - j) ** 2 < 8 for i, j in dots):
            continue
        dots.append((x, y))
        if len(dots) == 7:
            break
    for z, (x, y) in enumerate(dots):
        if z % 2 == 0:
            o.cross(x, y, "graymap:4", "graymap:5")
        else:
            o.R("graymap:4", x, y, x + 1, y + 1)
            o.dot(x + 1, y + 1, "graymap:2")
    tex = "item/glade/egg/" + key[:-10]
    d[ts + tex + ".png"] = png(o.im)
    d[entry("item/" + key)] = jsbytes(
        {"parent": "minecraft:item/template_spawn_egg", "textures": {"layer1": tex}}
    )


def make_items(d, decor):
    items, missing = artcheck.make()
    assert not missing and len(items) == 605
    for n, im in items.items():
        d[ts + "item/" + n + ".png"] = png(im)
    # Palette indices are the swap keys used by the game for dynamically selected trim materials.
    for which, spans in {
        "helmet": [(4, 5, 11, 5), (4, 9, 4, 10), (11, 9, 11, 10), (8, 5, 8, 7)],
        "chestplate": [(3, 5, 5, 5), (10, 5, 12, 5), (5, 11, 10, 11), (6, 6, 8, 8), (8, 8, 10, 6)],
        "leggings": [(4, 4, 11, 4), (4, 9, 5, 9), (10, 9, 11, 9), (5, 5, 5, 6), (10, 5, 10, 6)],
        "boots": [(3, 6, 6, 6), (9, 6, 12, 6), (2, 10, 4, 10), (11, 10, 13, 10)],
    }.items():
        im = Image.new("RGBA", (16, 16))
        dr = ImageDraw.Draw(im)
        for x, y, u, v in spans:
            dr.line((x, y, u, v), fill=(128, 128, 128, 255))
            dr.point((x, y), fill=(224, 224, 224, 255))
            dr.point((u, v), fill=(64, 64, 64, 255))
        d[ts + "trims/items/" + which + "_trim.png"] = png(im)
    statuses = {}
    for n, row in registry().items():
        pname = "item/" + n
        path = entry(pname)
        bm = orig(path)
        model = resolve(d, pname)
        if n in ("bow", "crossbow"):
            # Preserve all predicate thresholds and attach matching geometry for every draw state.
            variants = [pname] + [v["model"].removeprefix("minecraft:") for v in bm["overrides"]]
            for variant in variants:
                tex = variant.split("/")[-1]
                if tex == "crossbow":
                    tex = "crossbow_standby"
                geom = toolgeo(tex, items[tex])
                for key, transform in model["display"].items():
                    if "person_" in key:
                        geom["display"][key] = transform
                if variant == pname:
                    geom["overrides"] = bm["overrides"]
                d[entry(variant)] = jsbytes(geom)
            statuses[n] = "原创图标与立体模型"
            continue
        if n == "trident":
            statuses[n] = "三叉戟图标与手持材质"
            continue
        if n == "spyglass":
            statuses[n] = "望远镜图标与手持材质"
            continue
        if row["customRenderer"] == "true":
            special(n, d, model)
            statuses[n] = "特殊渲染保留皮肤" if n == "player_head" else "特殊渲染与材质"
            continue
        if n.endswith("_spawn_egg"):
            eggs(d, n)
            statuses[n] = "蛋壳与独立斑纹"
            continue
        if row["gui3d"] == "false":
            if n in items and (
                re.fullmatch(
                    "(wooden|stone|iron|golden|diamond|netherite)_(sword|axe|shovel|hoe|pickaxe)", n
                )
                or n
                in [
                    "diamond",
                    "emerald",
                    "amethyst_shard",
                    "netherite_ingot",
                    "iron_ingot",
                    "gold_ingot",
                    "copper_ingot",
                    "mace",
                    "apple",
                    "golden_apple",
                    "ender_pearl",
                    "blaze_rod",
                    "breeze_rod",
                    "lantern",
                    "soul_lantern",
                    "bell",
                ]
            ):
                assert "overrides" not in bm
                d[path] = jsbytes(toolgeo(n, items[n]))
                statuses[n] = "原创图标与立体模型"
            elif any("item/" in v for v in model.get("textures", {}).values()) or n.startswith("waxed_"):
                statuses[n] = "原创物品贴图"
            else:
                im = flora.extra(n)
                if im is None:
                    raise ValueError("unmapped " + n)
                tex = "item/glade/botany/" + n
                d[ts + tex + ".png"] = png(im)
                d[path] = jsbytes({"parent": "item/generated", "textures": {"layer0": tex}})
                statuses[n] = "独立物品图标"
            continue
        e = model.get("elements", [])
        td = model.get("textures", {})
        gui = model.get("display", {}).get("gui", pose((30, 225, 0), s=0.625))
        rot = gui.get("rotation", [30, 225, 0])
        tr = gui.get("translation", [0, 0, 0])
        size = gui.get("scale", [0.625] * 3)
        newgui = pose(
            (max(-80, rot[0] - 4), rot[1] - 10, rot[2]), tr, [round(v * 1.022, 4) for v in size]
        )
        obj = {"parent": bm.get("parent", "block/" + n), "display": {"gui": newgui}}
        if "textures" in bm:
            obj["textures"] = bm["textures"]
        is_decor = any(k in decor for k in model["graph"]) or n in decor
        if is_decor:
            statuses[n] = "功能方块立体结构"
        elif (
            len(e) == 1
            and e[0].get("from") == [0, 0, 0]
            and e[0].get("to") == [16, 16, 16]
            and "rotation" not in e[0]
            and len(e[0]["faces"]) == 6
            and all("tintindex" not in f and f.get("rotation", 0) == 0 for f in e[0]["faces"].values())
            and not match(
                n,
                r"glass|_ice|leaves|slime|_coral|spawner|honey_block|beacon|magma|fire|cactus|_grate|_lamp|_bulb|scaffolding",
            )
        ):
            tex = {direction: deref(td, face["texture"]) for direction, face in e[0]["faces"].items()}
            if any(v.startswith("#") for v in tex.values()):
                raise ValueError(n)
            obj = {
                "parent": "block/block",
                "textures": {**tex, "particle": tex["north"]},
                "display": {"gui": newgui},
                "elements": cutcube({k: "#" + k for k in tex}),
            }
            statuses[n] = "切角方块模型与材质"
        else:
            statuses[n] = "沿用方块造型与新材质"
        d[path] = jsbytes(obj)
    return statuses
