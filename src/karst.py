"""Ten native pointed-dripstone states built from courses of deposited calcite."""

from carving import Carving
from models import box, entry, pose
from pbr import jsbytes

NAME = "pointed_dripstone"

# Distances run outwards from the bedrock in both orientations. Each course
# gives its height and half-width. Adjoining states share a complete section.
BANDS = {
    "base": ((0, 5.45), (2.8, 5.11), (6.8, 4.70), (10.7, 4.37), (14, 4.0)),
    "middle": ((0, 4.0), (3.6, 3.79), (7.2, 3.83), (12, 4.0)),
    "frustum": (
        (0, 4.0),
        (2.6, 3.74),
        (5.3, 3.45),
        (9, 3.10),
        (12.4, 2.71),
        (14.7, 2.42),
    ),
    "tip": ((0, 2.42), (2.4, 2.04), (5.1, 1.56), (7.4, 1.09), (9.65, 0.59)),
    "tip_merge": ((0, 2.42), (3.1, 2.14), (7.45, 1.82), (12.04, 1.53)),
}


def band(b, y, top, radius, down, i):
    """Join five ribs, retaining the returns exposed at every change of width."""
    lo, hi = (16 - top, 16 - y) if down else (y, top)
    neck = round(radius * 0.43, 4)
    ridge = round(radius * 0.80, 4)
    main = "calcite_tip" if radius < 1.7 else "flowstone"
    ledge = "flowstone_shadow" if radius > 2 else "flowstone"
    offset = (0, 4, 1, 5, 2, 3)[i]

    def layer(a, c, x, z, sides, stock):
        skin = b.texture("carving/" + stock)
        slope = b.texture("carving/" + ("calcite_tip" if radius < 1.7 else "flowstone"))
        cap = "down" if down else "up"
        covers = (cap, "up" if down else "down")
        t = {f: skin for f in (*sides, *covers)}
        t[cap] = slope
        uv = {f: [offset, 16 - hi, offset + 10, 16 - lo] for f in sides}
        uv.update({f: [8 + a, 8 + c, 8 + x, 8 + z] for f in covers})
        b.es.append(box([8 + a, lo, 8 + c], [8 + x, hi, 8 + z], t, tuple(t), uv))
        b.parts["fluted band"] += 1

    layer(-radius, -neck, radius, neck, ("west", "east", "north", "south"), main)
    for face, z, Z, v, V in (
        ("north", -ridge, -neck, -radius, -ridge),
        ("south", neck, ridge, ridge, radius),
    ):
        # The outward face extends past the next, narrower rib on both
        # sides. Omitting it exposes the background through the stone.
        sides = ("west", "east", face)
        layer(-ridge, z, ridge, Z, sides, ledge)
        layer(-neck, v, neck, V, sides, main)


def dripstone(d, ledger):
    names = []
    for direction in ("up", "down"):
        for shape, sections in BANDS.items():
            name = f"{NAME}_{direction}_{shape}"
            names.append(name)
            b = Carving(name, {"particle": "block/" + name})
            end = 11 if shape == "tip" else 16
            for i, (y, radius) in enumerate(sections):
                top = sections[i + 1][0] if i + 1 < len(sections) else end
                band(b, y, top, radius, direction == "down", i)
            b.finish(d, ledger, partial=True)
    # Keep the game's blockstate table, position jitter, waterlogging and drops.
    d[entry("item/" + NAME)] = jsbytes(
        {
            "parent": "block/" + NAME + "_up_tip",
            "display": {
                "gui": pose((15, -29, 0), (0, 2.5, 0), 1.12),
                "fixed": pose((0, 180, 0), (0, 2.5, 0), 1.06),
            },
        }
    )
    return names
