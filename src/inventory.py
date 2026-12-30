"""Portable edition: give Glade's own illustrated sprites closed edges.

The optional external stack already supplies its own models. This pass runs
only in the standalone edition, never above a third-party tool, food or crop.
"""

import io
import re
from copy import deepcopy

from PIL import Image

import local
from models import deref, entry, make_items, pose, resolve, toolgeo
from pbr import jsbytes
from registry import meta


def forms(d):
    base = {"item/" + i for i in meta()}
    variants = {
        v["model"].removeprefix("minecraft:")
        for k in base
        for v in resolve(d, k).get("overrides", [])
    }
    return sorted(base | variants)


def rectangles(d, model):
    layers = []
    for slot in ("layer0", "layer1", "layer2", "layer3"):
        if slot not in model["textures"]:
            break
        ref = deref(model["textures"], model["textures"][slot])
        # The trim pattern is authored once. Game-generated recolours use its exact contour.
        filename = (
            re.sub(r"_trim_.*$", "_trim", ref)
            if ref.startswith("trims/items/")
            else ref
        )
        image = Image.open(io.BytesIO(d[local.ts + filename + ".png"])).convert("RGBA")
        if image.size != (16, 16):
            raise ValueError(ref)
        layers.append((ref, image))
    return layers


def relief_item(name, model, layers):
    n = name.split("/")[-1]
    shape = Image.new("RGBA", (16, 16))
    for _, im in layers:
        shape.alpha_composite(im)
    template = toolgeo(n, shape)
    if not template["elements"]:
        raise ValueError(f"Empty artwork for {n}")
    # Back, side and front share the same texture UV. Overlay tint follows
    # the live component (potions, leather, spawn eggs, wolf armour and trims).
    textures = {"particle": "#coat0"}
    parts = []
    for layer, (ref, image) in enumerate(layers):
        textures["coat" + str(layer)] = ref
        for el in template["elements"]:
            uv = el["faces"]["south"]["uv"]
            if image.crop(tuple(uv)).getchannel("A").getbbox() is None:
                continue
            e = deepcopy(el)
            x, y, X, Y = uv
            centre = (x + X) * 0.5
            mid = (y + Y) * 0.5
            egg = n.endswith("_spawn_egg")
            for side in ("from", "to"):
                z = e[side][2]
                if egg:
                    radius = max(
                        0.018, 1 - ((centre - 8) / 6.5) ** 2 - ((mid - 8) / 8.0) ** 2
                    )
                    z = 8 + (1 if side == "to" else -1) * (0.66 + 3.25 * radius**0.5)
                elif (
                    "chestplate" in n
                    or "helmet" in n
                    or "boots" in n
                    or "leggings" in n
                ):
                    z = 8 + (z - 8) * 1.43
                e[side][2] = round(z + (0.023 if side == "to" else -0.023) * layer, 4)
            for face in e["faces"].values():
                face.update(texture="#coat" + str(layer), tintindex=layer)
            parts.append(e)
    display = template["display"]
    for key, value in model.get("display", {}).items():
        if key != "gui":
            display[key] = value
    display["gui"] = pose((15, -28, -3), s=0.935)
    obj = {
        "ambientocclusion": False,
        "textures": textures,
        "elements": parts,
        "display": display,
        "gui_light": "side",
    }
    if model.get("overrides"):
        obj["overrides"] = model["overrides"]
    return obj


def illustrated(d):
    # Retain the established art path. Never sample or publish a client colour sprite.
    data = {}
    make_items(data, set())
    patches = {}
    for key in forms(data):
        model = resolve(data, key)
        if model.get("elements") or "layer0" not in model.get("textures", {}):
            continue
        layers = rectangles(data, model)
        patches[entry(key)] = jsbytes(relief_item(key, model, layers))
    data.update(patches)
    # Only use illustrated shapes for otherwise flat inventory entries and
    # their predicate variants. Standard 3D blocks keep their live block shapes.
    for n, info in meta().items():
        # Trident and spyglass are resolved to the special in-hand models
        # by ItemRenderer. Their inventory paths are independent generated icons.
        if info["gui3d"] == "true" and n not in {"spyglass", "trident"}:
            data.pop(entry("item/" + n), None)
    d.update(data)
    return len(patches)
