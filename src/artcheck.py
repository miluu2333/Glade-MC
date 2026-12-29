import math
import re

from PIL import Image

import icons as ic
from local import sets, ts


def get(n):
    if n.startswith("empty_"):
        return ic.empty(n) if hasattr(ic, "empty") else None
    if re.match(r"(wooden|stone|iron|golden|diamond|netherite)_(sword|axe|shovel|hoe|pickaxe)$", n):
        return ic.tool(n)
    if re.match(
        r"(chainmail|leather|turtle|iron|golden|diamond|netherite|wolf)_(helmet|chestplate|leggings|boots|horse_armor|armor)",
        n,
    ):
        return ic.armor(n)
    for f in [
        "mineral",
        "craft",
        "instrument",
        "food",
        "combat",
        "vessel",
        "page",
        "dress",
        "living",
        "trinket",
        "misc",
        "plants",
    ]:
        if not hasattr(ic, f):
            continue
        t = getattr(ic, f)(n)
        if t:
            return t


def make():
    names = sorted(
        n[len(ts + "item/") : -4] for n in sets[1] if n.startswith(ts + "item/") and n.endswith(".png")
    )
    result = {}
    missing = []
    for n in names:
        try:
            t = get(n)
            if t is None:
                missing.append(n)
            else:
                result[n] = t
        except:
            print(n)
            raise
    return result, missing


def contact(pic, out, k=18, mag=3):
    n = len(pic)
    im = Image.new("RGB", (k * 18, 18 * math.ceil(n / k)), "#3c4950")
    for i, (name, t) in enumerate(pic.items()):
        im.paste(t, (1 + i % k * 18, 1 + (i // k) * 18), t)
    im.resize((im.width * mag, im.height * mag), Image.Resampling.NEAREST).save(out)
