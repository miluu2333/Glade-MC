"""Optional growing-season cues. A tree's colour, state and density are orthogonal."""

import json
from PIL import Image
from woodland import TREES, autumn_core, spray, state, texture, woodland
from local import a, base
from pbr import png, jsbytes
from models import entry

COPPER = "5c2920 853329 a43b29 ba412b d4532d e96a37 f39245 f9b55d"
PARCHED = "4d392a 705233 876a47 9d7956 b28d65 c4a478 d8ba89 e5cf9c"


def colours(s):
    return [(*bytes.fromhex(v), 255) for v in s.split()]


def red_birch(d):
    for i in range(3):
        palette = colours(COPPER)
        texture(d, "autumn_birch_" + str(i), autumn_core(i, palette=palette))
        texture(d, "spray_birch_" + str(i), spray("birch", i, palette=palette))


def sparse(d):
    generated = {}
    woodland(generated)
    for key, payload in generated.items():
        if "/models/block/" not in key:
            continue
        model = json.loads(payload)
        model["elements"] = model["elements"][:1]
        model["textures"].pop("outer")
        d[key] = jsbytes(model)


def senescence(d):
    generated = {}
    woodland(generated)
    # Untinted parents retain the geometry of the active canopy setting.
    untinted = json.loads(generated[a + "blockstates/birch_leaves.json"])["variants"][
        ""
    ]
    palette = colours(PARCHED)
    for i in range(3):
        texture(d, "dry_leaf_" + str(i), autumn_core(i + 9, palette=palette))
    for tree in TREES:
        k = tree + "_leaves"
        healthy = json.loads(generated[a + "blockstates/" + k + ".json"])["variants"][
            ""
        ]
        dry = []
        for i, ref in enumerate(untinted):
            im = spray(tree, i, palette=palette)
            # Shed a few tips; leave all central faces cullable.
            for y in range(im.height):
                for x in range(im.width):
                    if (x * 17 + y * 3 + i) % 7 == 0:
                        im.putpixel((x, y), (0, 0, 0, 0))
            high = texture(d, "dry_" + tree + "_" + str(i), im)
            m = {
                "parent": ref["model"],
                "textures": {"all": "block/grove/dry_leaf_" + str(i), "outer": high},
            }
            key = f"block/grove/dry_{tree}_{i}"
            d[entry(key)] = jsbytes(m)
            dry.append({"model": key})
        variants = {}
        for distance in range(1, 8):
            for persistent in ("false", "true"):
                flags = "distance=" + str(distance) + ",persistent=" + persistent
                variants[flags] = (
                    dry if distance == 7 and persistent == "false" else healthy
                )
        state(d, k, variants)


def side_grass(d):
    # Biome tint is still supplied by the original model. Snow uses a
    # separate model whose texture slots are not changed by this extension.
    im = Image.new("RGBA", (16, 16))
    for x, h in enumerate((6, 7, 8, 5, 5, 6, 8, 9, 7, 5, 6, 7, 6, 9, 8, 6)):
        for y in range(h):
            light = (
                147
                + ((3 * x + 5 * y + x * y) % 7) * 5
                - (17 if y in (h - 1, h - 2) else 0)
                + (14 if y == 0 else 0)
            )
            im.putpixel((x, y), (light, light, light, 255))
    d[base + "grass_block_side_overlay.png"] = png(im)
