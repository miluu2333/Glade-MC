"""Fired red clay. Glaze ends at the edge of each brick."""

import numpy as np
from PIL import Image

import local
from carving import Carving, FULL, direct_item, direct_state
from courses import seam_mask
from models import DIRS
from pbr import png


def kiln(d):
    name = "red_nether_bricks"
    b = Carving(name, {k: "block/" + name for k in (*DIRS, "particle")})
    y, x = np.indices((16, 16))
    mortar = seam_mask(name, x, y)
    for face in DIRS:
        b.put(face, "mortar", FULL, 0.33, material="glazing/grout")
        for row in range(4):
            v = 4 * row
            gap = np.where(mortar[v + 1])[0].tolist()
            for a, z in zip([-1, *gap], [*gap, 16]):
                if z - a < 2:
                    continue
                # The light upper lip is fired with the brick. Recess the
                # mortar only, retaining the original staggered ends.
                left = a + 0.77 if a >= 0 else 0
                right = z + 0.23 if z < 16 else 16
                b.put(
                    face,
                    "glazed clay",
                    (left, v + 0.56, right, v + 4),
                    0.014,
                    0.33,
                    uv=[a + 1, v + 1, z, v + 4],
                    edge="glazing/grout",
                )
    b.finish(d, {})
    direct_state(d, name)
    direct_item(d, name)
    grout = Image.new("RGB", (16, 16))
    for i, j in np.ndindex(16, 16):
        k = (i * 11 + j * 7 + i * j) % 9
        grout.putpixel((i, j), (49 + k, 14 + k // 3, 21 + k // 2))
    d[local.base + "glazing/grout.png"] = png(grout)
    d[local.base + "glazing/grout_s.png"] = png(
        Image.new("RGBA", (16, 16), (36, 10, 47, 255))
    )
    d[local.base + "glazing/grout_n.png"] = png(
        Image.new("RGBA", (16, 16), (128, 128, 253, 250))
    )
    # Match the existing local pigment. Glaze is dielectric, never a metal.
    root = local.base + name
    luma = np.array(local.img(root + ".png").convert("L"), dtype=np.float32)
    variation = np.clip((luma - luma[~mortar].mean()) * 0.45, -9, 9)
    spec = np.zeros((16, 16, 4), dtype=np.uint8)
    spec[:] = (196, 11, 1, 255)
    spec[..., 0] = 196 + variation
    spec[mortar] = (36, 10, 47, 255)
    normal = np.zeros_like(spec)
    normal[:] = (128, 128, 254, 251)
    normal[..., 1] = np.where(y % 4 == 1, 118, np.where(y % 4 == 3, 137, 128))
    normal[mortar] = (128, 128, 248, 246)
    d[root + "_s.png"] = png(Image.fromarray(spec))
    d[root + "_n.png"] = png(Image.fromarray(normal))
