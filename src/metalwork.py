"""Face-by-face metalwork. The colour drawing stays at its native resource path."""

from itertools import product
from math import cos, radians, tan

from carving import Carving, FULL, direct_item, direct_state, side_axis
from models import DIRS
from blocks import pos


def folds(b, f, role, rect, seat, run=0.50, skin=None):
    """A bent upper and lower lip with a broad, flat web between them."""
    u, v, U, V = rect
    peak = round(seat - run * tan(radians(22.5)), 5)
    length = run / cos(radians(22.5))
    source = skin or rect
    x, y, X, Y = source
    trim = (Y - y) * run / (V - v)
    for sign, edge, top, bot in ((1, v, y, y + trim), (-1, V, Y - trim, Y)):
        target = edge + length * sign
        e = b.put(
            f,
            role,
            (u, min(edge, target), U, max(edge, target)),
            seat,
            uv=[x, top, X, bot],
        )
        axis, dir = side_axis(f, 0, sign)
        e["rotation"] = {
            "origin": list(pos(f, u, edge, seat)),
            "axis": axis,
            "angle": 22.5 * dir,
        }
    b.put(
        f,
        role,
        (u, v + run, U, V - run),
        peak,
        seat,
        uv=[x, y + trim, X, Y - trim],
        walls="lr",
    )
    return peak


def iron(b, f):
    # Each of the five pressed sheets turns down at both long edges.
    bay = b.frame(f, "edge channel", FULL, 0.92, 0, 0.48)
    b.put(f, "joint bed", bay, 0.48)
    for j in range(5):
        v = 1 + j * 2.85
        folds(
            b,
            f,
            "folded sheet " + str(j + 1),
            (0.92, v, 15.08, v + 2.65),
            0.48,
            0.98,
            (1, 1 + 3 * j, 15, min(15, 4 + 3 * j)),
        )
        # Lapped underside, visible only at a grazing angle.
        if j < 4:
            b.put(
                f,
                "lap",
                (1.04, v + 2.65, 14.96, v + 2.78),
                0.42,
                0.48,
                uv=(1, 3 + 3 * j, 15, 3.7 + 3 * j),
                walls="tb",
            )


def cast_gold(b, f):
    # Keep the slanting bright streaks on one unbroken plane.
    rect = b.frame(f, "rolled rim", FULL, 0.34, 0, 0.41)
    cap, z = b.slope(f, "casting bevel", rect, 0.94, 0.41)
    b.put(f, "polished ingot face", cap, z)


def dark_alloy(b, f):
    rim = b.frame(f, "forged collar", FULL, 1.04, 0, 0.56)
    rim = b.frame(f, "standing rib", rim, 0.91, -0.21, 0.56, outer=True)
    panel, z = b.slope(f, "inward facets", rim, 1.21, 0.56, -22.5)
    b.put(f, "recessed forged centre", panel, z)
    for x, y in ((1.04, 1.04), (13.98, 1.04), (1.04, 13.98), (13.98, 13.98)):
        b.put(f, "keyed corners", (x, y, x + 0.98, y + 0.98), -0.36, -0.21)


def emerald(b, f):
    seat = b.frame(f, "girdle", FULL, 1.04, 0, 0.48)
    for index, (width, level) in enumerate(
        ((0.91, 0.42), (1.02, 0.65), (1.03, 0.40), (1, 0.60))
    ):
        seat = b.frame(
            f, f"step cut {index + 1}", seat, width, level - 0.55, 0.87, outer=True
        )
    table, z = b.slope(f, "inner prism", seat, 0.87, 0.43)
    b.put(f, "table facet", table, z)


def diamond(b, f):
    girdle = b.frame(f, "thin girdle", FULL, 0.48, 0, 0.74)
    table, z = b.slope(f, "broad facets", girdle, 2.06, 0.74)
    b.put(f, "central facet", table, z)


def rivet(b, f, role, x, y, z, small=False):
    # The specular dot and its darker lower-right return describe the same bolt.
    r = 0.73 if small else 1.05
    b.put(
        f,
        role + " socket",
        (x - r, y - r, x + r, y + r),
        z - 0.12,
        z,
        uv=(x - 0.92, y - 0.92, x + 0.92, y + 0.92),
    )
    r = 0.47 if small else 0.70
    b.put(
        f,
        role + " shank",
        (x - r, y - r, x + r, y + r),
        z - 0.43,
        z - 0.12,
        uv=(x - 0.8, y - 0.8, x + 0.8, y + 0.8),
    )
    r = 0.29 if small else 0.48
    b.put(
        f,
        role + " crown",
        (x - r, y - r, x + r, y + r),
        z - 0.56,
        z - 0.43,
        uv=(x - 0.7, y - 0.74, x - 0.04, y - 0.05),
    )


def sheet(b, f):
    outer = b.frame(f, "folded perimeter", FULL, 0.51, 0, 0.37)
    plate, z = b.slope(f, "rolled shoulders", outer, 0.69, 0.37)
    b.put(f, "beaten copper", plate, z)
    for x, y in product((3, 13), repeat=2):
        rivet(b, f, "copper rivet", x, y, z)


def cut(b, f):
    well = b.frame(f, "return", FULL, 0.19, 0, 0.48)
    b.put(f, "bedding", well, 0.48)
    for x, y in product((0, 8), repeat=2):
        left = x + 0.19
        right = x + 7.69
        folds(
            b,
            f,
            f"plate {x // 8 + 2 * (y // 8) + 1}",
            (left + 0.27, y + 0.19, right - 0.27, y + 7.69),
            0.48,
            0.99,
            (x + 0.27, y, x + 6.73, y + 7),
        )
        for u in (left, right - 0.27):
            b.put(
                f,
                "folded end",
                (u, y + 0.19, u + 0.27, y + 7.69),
                0.043,
                0.48,
                uv=(x + 0.53, y + 0.36, x + 0.99, y + 6.8),
            )


def pressed(b, f):
    seat = b.frame(f, "die border", FULL, 1.04, 0, 0.87)
    field = b.frame(f, "turned fillet", seat, 0.86, 0.29, 0.87)
    b.put(f, "stamped recess", field, 0.87)
    for x, y in product((0, 1), repeat=2):

        def reflect(a, b, c, e):
            return (
                16 - c if x else a,
                16 - e if y else b,
                16 - a if x else c,
                16 - b if y else e,
            )

        # Each arm is a single struck relief. Row spans avoid stacking the
        # two shoulders underneath the next step of the same diagonal.
        for j, rect in enumerate(
            ((2, 2, 4, 3), (2, 3, 5, 4), (3, 4, 6, 5), (4, 5, 7.94, 6))
        ):
            b.put(f, "diagonal boss", reflect(*rect), 0.08 + 0.06 * j, 0.87)
    b.frame(f, "seal surround", (6, 6, 10, 10), 0.87, 0.54, 0.87, outer=True)
    b.put(f, "seal", (7, 7, 9, 9), 0.06, 0.87)


OXIDE = ("", "exposed_", "weathered_", "oxidized_")
METALS = {
    "iron_block": iron,
    "gold_block": cast_gold,
    "netherite_block": dark_alloy,
    "emerald_block": emerald,
    "diamond_block": diamond,
}
for prefix in OXIDE:
    METALS[prefix + "copper" if prefix else "copper_block"] = sheet
    METALS[prefix + "cut_copper"] = cut
    METALS[prefix + "chiseled_copper"] = pressed


def metalwork(d, ledger):
    for name, plan in METALS.items():
        b = Carving(name)
        for f in DIRS:
            plan(b, f)
        b.finish(d, ledger)
        direct_state(d, name)
        direct_item(d, name)
        if "copper" in name:
            # Wax stops future oxidation. It must not relocate any joint.
            direct_state(d, "waxed_" + name, name)
            direct_item(d, "waxed_" + name, name)
