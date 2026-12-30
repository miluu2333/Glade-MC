"""A glass envelope and a separate, tintable liquid for the eight handheld bottles."""

from apothecary import billet, ring
from carving import Carving
from handcraft import store
from models import pose

# Body radius, shoulder height, displayed fill level, fluid, and stopper.
# The potion renderer applies its own colour to tint index zero.
FLASKS = {
    "glass_bottle": (4.58, 9.31, 0, None, None),
    "potion": (4.58, 9.31, 7.92, "draught", "stopper"),
    "splash_potion": (4.67, 8.95, 7.35, "draught", "stopper"),
    "lingering_potion": (4.87, 8.27, 6.77, "draught", "book_plum"),
    "experience_bottle": (4.54, 9.31, 7.99, "xp_green", "burnished"),
    "dragon_breath": (4.21, 10.14, 8.58, "raisin", "book_plum"),
    "honey_bottle": (5.07, 10.2, 9.36, "syrup", "flax"),
    "ominous_bottle": (4.19, 10.18, 9.41, "nightmist", "hoop_iron"),
}


def flask(d, key):
    radius, shoulder, fill, liquid, lid = FLASKS[key]
    b = Carving(key, {"particle": "block/carving/float_glass"})
    rim = "flask_empty" if liquid is None else "float_glass"

    def band(y, Y, r, stock, *, tint=None):
        billet(b, "bottle part", 8, 8, y, Y, r, r, stock, tint=tint)

    band(0.98, 1.44, radius - 0.56, rim)
    band(1.44, 2.12, radius, "bottle_shine")
    if liquid:
        tint = 0 if liquid == "draught" else None
        band(2.12, fill - 0.35, radius - 0.87, liquid, tint=tint)
        band(
            fill - 0.35,
            fill,
            radius - 0.81,
            "surface" if tint == 0 else liquid,
            tint=tint,
        )
    # Open space between liquid and glass is genuine air. No opaque full cube
    # covers the live tint or hides the empty vial's back edge at oblique angles.
    for sx in (-1, 1):
        for sz in (-1, 1):
            x = 8 + sx * (radius - 0.35)
            z = 8 + sz * (radius - 0.35)
            billet(
                b,
                "pillar",
                x,
                z,
                2.12,
                shoulder,
                0.35,
                0.35,
                "bottle_shine" if sx == sz else rim,
            )
    ring(b, "shoulder", 8, 8, shoulder, shoulder + 0.7, radius, 0.86, rim)
    ring(
        b,
        "bevel",
        8,
        8,
        shoulder + 0.7,
        shoulder + 1.19,
        radius - 0.76,
        radius - 2.19,
        "bottle_shine",
    )
    neck = shoulder + 1.19
    top = 13.26 if lid else 14.12
    wide = 2.36 if key == "honey_bottle" else 1.83
    # A thicker neck for honey, a bent neck for splash potions, and a brass
    # retaining collar on the low, broad lingering bottle.
    start = len(b.es)
    ring(b, "neck", 8, 8, neck, top, wide, 0.48, rim)
    ring(b, "mouth", 8, 8, top, top + 0.76, wide + 0.38, 0.88, "bottle_shine")
    if lid:
        band(top + 0.76, top + 1.79, wide - 0.17, lid)
        band(top + 1.79, top + 2.08, wide - 0.05, "ochre" if lid == "stopper" else lid)
    if key == "splash_potion":
        for e in b.es[start:]:
            e["rotation"] = {"axis": "z", "origin": [8, neck, 8], "angle": -22.5}
    if key in ("lingering_potion", "dragon_breath", "ominous_bottle", "honey_bottle"):
        accent = {
            "lingering_potion": "burnished",
            "dragon_breath": "book_plum",
            "ominous_bottle": "book_teal",
            "honey_bottle": "flax",
        }[key]
        ring(b, "seal", 8, 8, neck + 0.54, neck + 1.24, wide + 0.22, 0.25, accent)
    if key in ("experience_bottle", "ominous_bottle"):
        for x, y, z in (
            (6.81, 5.25, 1),
            (9.08, 3.82, -1),
            (8.51, 6.76, -1),
            (7.24, 6.01, 1),
        ):
            billet(
                b,
                "sparkle",
                x,
                8 + z * (radius - 0.75),
                y,
                y + 0.68,
                0.30,
                0.08,
                "burnished" if key == "experience_bottle" else "gauge_water",
            )
    store(d, key, b.es, pose((16, -31, 0), s=0.91), slots=b.t)


def glassware(d):
    for name in FLASKS:
        flask(d, name)
