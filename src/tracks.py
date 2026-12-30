"""Raised track beds. The game still selects shape, rotation and power state."""

import math

from models import box, entry
from pbr import jsbytes

ALLOYS = {
    "tie": "glade/walnut_wood",
    "rim": "glade/steel_dark",
    "iron": "glade/iron_rim",
    "gold": "glade/brass_pin",
    "red": "glade/redstone_pin",
    "off": "glade/redstone_lens",
    "on": "glade/redstone_lens_on",
    "particle": "rail",
}


def straight(kind, active=False, slope=0):
    parts = []

    def piece(x, z, X, Z, low, high, material):
        # Rescaling a 45 degree element doubles its visible vertical span at fixed Z.
        # Anchor the *top* edge to the join. Keep all flat and ascending rails aligned.
        rot = None
        if slope:
            high += 8
            low = high - (high - 8 - low) / 2
            rot = {"origin": [8, high, 8], "axis": "x", "angle": 45 * slope, "rescale": True}
        parts.append(box((x, low, z), (X, high, Z), "#" + material, uv=[0, 0, 16, 16], rot=rot))

    for z in (2, 8, 14):
        piece(0.7, z - 1.14, 15.3, z + 1.14, 0.03, 0.79, "tie")
        for x in (1.75, 14.25):
            piece(x - 0.42, z - 0.42, x + 0.42, z + 0.42, 0.79, 1.08, "rim")
    for x in (3, 13):
        piece(x - 1, 0, x + 1, 16, 0.79, 1.23, "rim")
        piece(x - 0.85, 0, x + 0.85, 16, 1.23, 1.94, "gold" if kind == "powered_rail" else "iron")
    signal = "on" if active else "off"
    if kind == "detector_rail":
        piece(5, 4.8, 11, 11.2, 0.79, 1.26, signal)
        piece(5.5, 5.3, 10.5, 10.7, 1.26, 1.68, "iron")
    if kind == "activator_rail":
        for z in (2, 8, 14):
            piece(4.25, z - 0.76, 11.75, z + 0.76, 0.79, 1.34, signal)
        piece(7.37, 0, 8.63, 16, 1.34, 1.7, signal)
    if kind == "powered_rail":
        for x in (5, 11):
            piece(x - 0.57, 0, x + 0.57, 16, 0.8, 1.33, signal)
        piece(5.6, 7.3, 10.4, 8.7, 0.79, 1.34, "gold")
    return parts


def corner():
    # The unrotated curve connects south and east. Adjacent tangents meet every 22.5°.
    parts = []

    def segment(x, z, l, w, h, H, angle, mat):
        rot = {"origin": [x, h, z], "axis": "y", "angle": angle}
        parts.append(
            box(
                [x - l / 2, h, z - w / 2],
                [x + l / 2, H, z + w / 2],
                "#" + mat,
                uv=[0, 0, 16, 16],
                rot=rot,
            )
        )

    segment(8, 14.8, 14.7, 1.9, 0.03, 0.79, 0, "tie")
    segment(14.8, 8, 1.9, 14.7, 0.03, 0.79, 0, "tie")
    segment(10.34, 10.34, 14.7, 2.2, 0.03, 0.79, -45, "tie")
    for radius in (3, 13):
        half = radius * math.tan(math.pi / 16)
        for i in range(5):
            theta = math.radians(i * 22.5)
            x = 16 - radius * math.cos(theta)
            z = 16 - radius * math.sin(theta)
            length = 2 * half + 0.34
            if i == 0:
                z -= (half + 0.17) / 2
                length = half + 0.17
            if i == 4:
                x -= (half + 0.17) / 2
                length = half + 0.17
            for low, high, width, mat in ((0.79, 1.23, 2, "rim"), (1.23, 1.94, 1.70, "iron")):
                # A minute vertical step prevents coincident faces where tangents overlap.
                high -= (i % 2) * 0.012
                if i <= 2:
                    segment(x, z, width, length, low, high, -i * 22.5, mat)
                else:
                    segment(x, z, length, width, low, high, 90 - i * 22.5, mat)
    return parts


def tracks(d):
    def emit(name, elements):
        textures = {k: "block/" + v for k, v in ALLOYS.items()}
        d[entry("block/" + name)] = jsbytes(
            {"ambientocclusion": False, "textures": textures, "elements": elements}
        )

    emit("rail_corner", corner())
    for kind in ("rail", "powered_rail", "detector_rail", "activator_rail"):
        for active in (False,) if kind == "rail" else (False, True):
            for suffix, slope in (("", 0), ("_raised_ne", 1), ("_raised_sw", -1)):
                emit(kind + ("_on" if active else "") + suffix, straight(kind, active, slope))
