"""Isolate MB-3D item sprites so 3D Default can still read the client's native UVs.

Offline adapter for Java 1.21.1. No new textures or geometry. The pack itself
comes from mbanders, is MIT licensed and must be supplied separately.
"""

import argparse
import hashlib
import io
import json
import zipfile
from pathlib import Path

URL = "https://modrinth.com/resourcepack/mb3d-items-pack/version/1.6.0"
EXPECTED = "e7b177aa2c7ed902d73f8160696e61ad09feabaa16c7e0feb547e922263cec0b"
TARGET = "MB-3D-Items-1.6.0-Glade-compat.zip"
PREFIX = "assets/minecraft/textures/item/"


def decode(raw):
    s = raw.decode("utf-8-sig").strip()
    obj, end = json.JSONDecoder().raw_decode(s)
    # A few coral fan definitions have a redundant closing brace after the root.
    if s[end:].strip() not in ("", "}"):
        raise ValueError("Unexpected model data")
    return obj


def redirect(model, sprites):
    def ref(value):
        name = value.removeprefix("minecraft:")
        if name in sprites:
            return "item/mb3d/" + name.removeprefix("item/")
        return value

    slots = model.get("textures", {})
    for slot, value in slots.items():
        slots[slot] = ref(value)
    for element in model.get("elements", []):
        for face in element["faces"].values():
            face["texture"] = ref(face["texture"])
    return model


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf8")


def compatible(source):
    if hashlib.sha256(source).hexdigest() != EXPECTED:
        raise ValueError("Expected unmodified MB-3D Items Pack 1.6.0 from " + URL)
    with zipfile.ZipFile(io.BytesIO(source)) as src:
        data = {n: src.read(n) for n in src.namelist() if not n.endswith("/") and not n.endswith(".zip")}
    sprites = {"item/" + n[len(PREFIX) : -4] for n in data if n.startswith(PREFIX) and n.endswith(".png")}
    output = {}
    for key, raw in data.items():
        if key.startswith(PREFIX):
            key = PREFIX + "mb3d/" + key[len(PREFIX) :]
        elif "/models/" in key and key.endswith(".json"):
            model = redirect(decode(raw), sprites)
            if key == "assets/minecraft/models/item/debug_stick.json":
                if model["textures"].get("block") == "/":
                    model["textures"]["block"] = "#stick"
            raw = encode(model)
        elif key == "pack.mcmeta":
            obj = json.loads(raw)
            obj["pack"].update(
                pack_format=34,
                supported_formats=[34, 34],
                description="MB-3D Items 1.6.0 · mbanders\n§3Glade 兼容版 · 置于 3D Default 下方",
            )
            raw = encode(obj)
        if key in output:
            raise ValueError("Duplicate entry " + key)
        output[key] = raw
    mit = Path(__file__).with_name("LICENSE").read_text(encoding="utf8")
    output["MB-3D-LICENSE.txt"] = mit.replace("2026 miluu2333", "2024 mbanders").encode("utf8")
    output["Glade-adapter.txt"] = (
        "MB-3D Items Pack 1.6.0 by mbanders (MIT)\n" + URL + "\nOriginal credits in about.txt.\n"
        "Local 1.21.1 compatibility adjustment by miluu2333. Item sprites are namespaced. "
        "The original geometry and pixel data are unchanged. "
        "The separate VR patch is excluded. Use below 3D Default.\n"
    ).encode("utf8")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as dst:
        for name, payload in sorted(output.items()):
            dst.writestr(
                zipfile.ZipInfo(name), payload, compress_type=zipfile.ZIP_DEFLATED, compresslevel=8
            )
    return buf.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--out", type=Path, default=Path("dist"))
    args = parser.parse_args()
    payload = compatible(args.source.read_bytes())
    dest = args.out / TARGET
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.read_bytes() != payload:
        parser.error(f"Choose another --out to preserve {dest}")
    dest.write_bytes(payload)
    print(dest, hashlib.sha256(payload).hexdigest())


if __name__ == "__main__":
    main()
