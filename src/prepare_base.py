"""Optional local compatibility copy. The input pack stays byte-for-byte untouched."""

import hashlib
import zipfile

import local
from assemble import export_zip
from pbr import goodpath


def prepare(overlay):
    """Remove redundant declarations that some CTM loaders also read from lower packs."""
    target = local.work / "Stay_True_1.21-Glade-local.zip"
    with zipfile.ZipFile(overlay) as top:
        replaced = {
            p
            for p in top.namelist()
            if p.startswith(local.a + "optifine/ctm/") and p.endswith(".properties")
        }
    if not replaced or not replaced <= local.sets[0]:
        raise ValueError("Missing CTM declarations in the local source pack")
    assets = {}
    ignored = []
    for info in local.st.infolist():
        key = info.filename
        if info.is_dir() or key in replaced:
            continue
        if key.startswith("assets/") and not goodpath(key):
            ignored.append(key)
            continue
        assets[key] = local.st.read(info)
    # No image processing, renaming or substitution of the input pack's colour textures.
    temp = target.with_suffix(".tmp")
    export_zip(temp, assets)
    with zipfile.ZipFile(temp) as z:
        if z.testzip() is not None or set(z.namelist()) != set(assets):
            raise ValueError("Incomplete local base pack")
        for path in assets:
            if assets[path] != z.read(path):
                raise ValueError(f"Changed asset in local base: {path}")
    temp.replace(target)
    local.savejson(
        target.with_suffix(".summary.json"),
        {
            "source_sha256": local.STAY_TRUE_SHA256,
            "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
            "superseded_rules": sorted(replaced),
            "ignored_paths": sorted(ignored),
            "private": True,
        },
    )
    print(target.name, "local use only,", len(replaced), "overlapping CTM rules removed")
