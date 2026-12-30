"""Hot and cold work. Keep the animated heat *behind* the grille."""

from benches import tool
from blocks import HORIZ
from carving import Carving, FULL, direct_item
from local import a
from pbr import jsbytes
from trades import heading

OVENS = ("furnace", "blast_furnace", "smoker")


def firebox(b):
    f = "north"
    p = b.put
    # The flue and the firebox each widen by two stones towards the floor.
    # Reveals use fireclay. Only the recessed fuel uses animated artwork.
    p(
        f,
        "rear firebrick",
        FULL,
        2.16,
        material="fuel",
    )
    for y, Y in ((0, 3), (7, 11), (15.60, 16)):
        p(f, "stone bar", (0, y, 16, Y), 0, 2.16, walls="tb", edge="carving/fireclay")
    for y, Y, x in (
        (3, 4, 5),
        (4, 5, 4),
        (5, 7, 3),
        (11, 12, 5),
        (12, 13, 4),
        (13, 15.6, 3),
    ):
        for u, U in ((0, x), (16 - x, 16)):
            p(
                f,
                "voussoir",
                (u, y, U, Y),
                0,
                2.16,
                walls="rtb" if u == 0 else "ltb",
                edge="carving/fireclay",
            )
    p(f, "hearth shelf", (2.55, 7.02, 13.45, 8.21), -0.26, 0)
    p(f, "keystone", (6.91, 1.4, 9.09, 3.18), -0.15, 0)
    for y, Y in ((3.34, 3.72), (4.61, 4.96)):
        tool(b, f, "flue baffle", (5.00, y, 11.00, Y), 0.9, 2.16, "slag")
    for x in (4.06, 6.46, 8.86, 11.26):
        tool(b, f, "fire dog", (x, 14.67, x + 0.57, 15.61), -0.21, 2.16, "blued_steel")
    p(f, "ash lip", (2.68, 15.52, 13.32, 15.94), -0.23, 0.04, uv=(3, 7, 13, 8))


def blast(b):
    f = "north"
    p = b.put
    p(
        f,
        "red hot core",
        FULL,
        1.95,
        material="fuel",
    )
    for x, X, y, Y in (
        (0, 16, 0, 7.08),
        (0, 16, 12.03, 16),
        (0, 4, 7.08, 12.03),
        (12.15, 16, 7.08, 12.03),
    ):
        p(f, "outer casting", (x, y, X, Y), 0, 1.95, walls="lrtb")
    p(f, "forge lintel", (3.89, 7.08, 12.26, 8), -0.33, 1.95)
    # Columns 6, 8 and 10 are the only three emitting slits.
    for x, X in ((4, 6), (7, 8), (9, 10), (11, 12.15)):
        p(
            f,
            "grate bar",
            (x, 8, X, 12.03),
            -0.19,
            1.95,
            edge="carving/blued_steel",
            walls="lr",
        )
    tool(b, f, "iron sill", (3.92, 11.74, 12.23, 12.64), -0.39, 0, "tool_iron")
    for x in (1, 12.92):
        p(f, "door hinge", (x, 7.73, x + 2.08, 11.05), -0.18, 0)
        tool(
            b,
            f,
            "hinge spindle",
            (x + 0.74, 7.64, x + 1.34, 11.20),
            -0.42,
            -0.18,
            "blued_steel",
        )
    p(f, "feed hatch", (3.24, 1.73, 12.76, 5.59), -0.15, 0)
    for x in (4.15, 11.29):
        tool(b, f, "hatch lug", (x, 3.21, x + 0.56, 4.23), -0.55, -0.14, "tool_iron")
    tool(b, f, "hatch pull", (4.38, 3.44, 11.51, 4.04), -0.71, -0.49, "blued_steel")


def smoke(b):
    f = "north"
    p = b.put
    p(
        f,
        "smoke chamber",
        FULL,
        2.33,
        material="fuel",
    )
    for y, Y in ((0, 3.95), (8, 9.21), (14.45, 16)):
        p(f, "smoker rail", (0, y, 16, Y), 0, 2.33, walls="tb", edge="carving/fireclay")
    for x, X in ((0, 5), (12, 16)):
        p(
            f,
            "hearth jamb",
            (x, 3.95, X, 8),
            0,
            2.33,
            edge="carving/fireclay",
            walls="r" if x == 0 else "l",
        )
    for x, X in ((0, 2), (14, 16)):
        p(f, "wooden foot", (x, 9.21, X, 14.45), 0, 2.33, walls="r" if x == 0 else "l")
    for x in (2.05, 5.12, 8.21, 11.15, 13.15):
        p(
            f,
            "charcoal grate",
            (x, 9.21, x + 0.71, 14.45),
            0.12,
            2.33,
            "carving/blued_steel",
            walls="lr",
        )
    p(f, "griddle", (2.14, 8.02, 13.88, 8.89), -0.37, 0)
    for x in (2.85, 12.20):
        tool(
            b, f, "griddle rivet", (x, 8.14, x + 0.66, 8.70), -0.51, -0.37, "tool_iron"
        )
    p("up", "soot", FULL, 3.55, material="carving/slag")
    for y, Y, x in (
        (0, 4, 8),
        (4, 5, 6),
        (5, 6, 5),
        (6, 10, 4),
        (10, 11, 5),
        (11, 12, 6),
        (12, 16, 8),
    ):
        for u, U in ((0, 16),) if x == 8 else ((0, x), (16 - x, 16)):
            p(
                "up",
                "flue ring",
                (u, y, U, Y),
                0,
                3.55,
                edge="carving/fireclay",
                walls="lrtb",
            )
    for x in (6.20, 9.19):
        tool(
            b, "up", "smoke baffle", (x, 4.2, x + 0.59, 11.8), 1.14, 3.55, "blued_steel"
        )


def shell(b, kind):
    b.put("down", "base", FULL, 0)
    if kind != "smoker":
        top = b.frame("up", "top corner band", FULL, 1.09, 0, 0.29)
        b.put("up", "upper casing", top, 0.18)
    for f in ("west", "east", "south"):
        if kind == "smoker":
            for x in (0, 14):
                b.put(
                    f,
                    "timber upright",
                    (x, 0, x + 2, 16),
                    0,
                    0.66,
                    walls="r" if x == 0 else "l",
                )
            b.put(f, "smoker side", (2, 0, 14, 16), 0.6)
            for y, Y in ((0, 1), (3, 9), (11, 16)):
                b.put(f, "firebrick wrap", (2, y, 14, Y), 0, 0.6, walls="tb")
            for y in (1, 9):
                for x in (2.84, 5.82, 8.80, 11.78):
                    b.put(
                        f,
                        "cedar slat",
                        (x, y, min(13.74, x + 2.42), y + 2),
                        0.27,
                        0.60,
                        walls="lr",
                    )
        else:
            shell = b.frame(f, "side margin", FULL, 1, 0, 0.49)
            b.put(f, "backing", shell, 0.49)
            if kind == "blast_furnace":
                for y, Y in ((1, 4.86), (5.23, 8.79), (9.06, 15)):
                    b.put(f, "armoured band", (1, y, 15, Y), 0.2, 0.49, walls="tb")
                for x in (1.34, 13.63):
                    for v in (1.29, 13.67):
                        tool(
                            b,
                            f,
                            "bolt",
                            (x, v, x + 1.03, v + 1.03),
                            -0.13,
                            0.20,
                            "tool_iron",
                        )
            else:
                for x, y, X, Y in (
                    (1, 1, 6.4, 5.17),
                    (6.72, 1, 15, 5.17),
                    (1, 5.46, 11.23, 9.73),
                    (11.5, 5.46, 15, 9.73),
                    (1, 10, 5.28, 15),
                    (5.57, 10, 15, 15),
                ):
                    b.put(f, "masonry block", (x, y, X, Y), 0.14, 0.49)


def ovens(d, ledger):
    for name, front in zip(OVENS, (firebox, blast, smoke), strict=True):
        variants = {}
        for lit in (False, True):
            k = name + ("_on" if lit else "")
            b = Carving(k)
            b.t["fuel"] = "block/tending/" + name + "_coals" if lit else b.t["north"]
            shell(b, name)
            front(b)
            b.finish(d, ledger)
            for i, face in enumerate(("north", "east", "south", "west")):
                variants[f"facing={face},lit={str(lit).lower()}"] = {
                    "model": "block/" + k,
                    "y": 90 * i,
                }
        d[a + "blockstates/" + name + ".json"] = jsbytes({"variants": variants})
        direct_item(d, name)


def cutter(d, ledger):
    b = Carving("stonecutter")
    b.put("down", "bed", FULL, 0)
    for f in HORIZ:
        b.put(f, "mortar body", (0, 7, 16, 16), 0.48)
        for y, Y in ((7, 8.92), (14.17, 16)):
            b.put(f, "guide rail", (0, y, 16, Y), 0, 0.48, walls="b" if y == 7 else "t")
        for x in (0, 13.07):
            b.put(
                f,
                "foot",
                (x, 8.92, x + 2.93, 14.17),
                0,
                0.48,
                walls="r" if x == 0 else "l",
            )
        b.put(f, "slide", (3.18, 9.18, 12.82, 13.88), 0.14, 0.48)
    # The saw is mobile. Two animated faces share a hub and a submerged
    # steel core. An empty slot in the bed leaves the teeth free to turn.
    b.put("up", "saw slot", FULL, 8.35, material="carving/slag", cull=False)
    for y, Y in ((0, 7.27), (8.73, 16)):
        b.put(
            "up",
            "feed table",
            (0, y, 16, Y),
            7,
            8.35,
            walls="b" if y == 0 else "t",
            cull=False,
        )
    for x in (0, 15):
        b.put(
            "up",
            "slot end",
            (x, 7.27, x + 1, 8.73),
            7,
            8.35,
            walls="r" if x == 0 else "l",
            cull=False,
        )
    for f in ("north", "south"):
        b.put(
            f,
            "saw teeth",
            (1, 0, 15, 7),
            7.74,
            material="stonecutter_saw",
            uv=(1, 9, 15, 16) if f == "north" else (15, 9, 1, 16),
            cull=False,
        )
        for x, y, X, Y in (
            (6.47, 1.63, 9.53, 2.42),
            (4.48, 2.42, 11.52, 3.43),
            (3.43, 3.43, 12.57, 4.69),
            (2.69, 4.69, 13.31, 7.65),
        ):
            b.put(
                f,
                "disc core",
                (x, y, X, Y),
                7.78,
                8,
                material="carving/tool_iron",
                walls="lrt",
                cull=False,
            )
        b.put(
            f,
            "axle",
            (6.73, 5.03, 9.27, 7.28),
            7.23,
            7.78,
            material="carving/tool_steel",
            cull=False,
        )
        b.put(
            f,
            "nut",
            (7.43, 5.61, 8.57, 6.75),
            7.05,
            7.23,
            material="carving/blued_steel",
            cull=False,
        )
    b.finish(d, ledger, partial=True)
    heading(d, b.name)
    direct_item(d, b.name)
