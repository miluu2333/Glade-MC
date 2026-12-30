"""Separate the things that are worked on, and the tools that work on them."""

from benches import apron, tool
from blocks import HORIZ, pos
from carving import Carving, FULL, direct_item, direct_state
from local import a
from pbr import jsbytes


def heading(d, name):
    d[a + "blockstates/" + name + ".json"] = jsbytes(
        {
            "variants": {
                "facing=" + f: {"model": "block/" + name, "y": i * 90}
                for i, f in enumerate(("north", "east", "south", "west"))
            }
        }
    )


def angled(b, f, piece, rect, z, Z, material, at, angle):
    """Rotate a solid tool around a pin in the drawing plane."""
    e = tool(b, f, piece, rect, z, Z, material)
    if f == "up" and Z >= 0:
        e["faces"].pop("down", None)
    e["rotation"] = {
        "origin": list(pos(f, *at, z)),
        "axis": "z" if f in ("north", "south") else "y" if f == "up" else "x",
        "angle": angle * (1 if f in ("north", "west", "down") else -1),
    }
    return e


def smith(b):
    p = b.put
    p("down", "foot board", FULL, 0)
    # A single striking plate is sunk into its retaining band. Dark marks on
    # the centre describe heat and hammer use. Only two fasteners stand proud.
    face = b.frame("up", "forged frame", FULL, 1.01, 0, 0.40)
    plate, z = b.slope("up", "plate bevel", face, 0.8, 0.40)
    p("up", "anvil face", plate, z)
    for u, v in ((5.5, 11.5), (10.5, 3.5)):
        tool(
            b,
            "up",
            "countersunk ferrule",
            (u - 0.78, v - 0.78, u + 0.78, v + 0.78),
            -0.07,
            z,
            "blued_steel",
        )
        tool(
            b,
            "up",
            "set head",
            (u - 0.40, v - 0.40, u + 0.40, v + 0.40),
            -0.18,
            -0.07,
            "tool_iron",
        )
    for f in HORIZ:
        apron(b, f, 3.97, "wine_wood")

        def piece(role, r, z, Z, m):
            return tool(b, f, role, r, z, Z, m)

        piece("cap lip", (0.22, 2.86, 15.78, 3.78), -0.14, 0, "blued_steel")
        for x in (3.04, 11.98):
            piece("driven pin", (x, 2.78, x + 0.91, 4.69), -0.21, 0.85, "blued_steel")
            piece("rivet", (x + 0.12, 3.12, x + 0.79, 3.75), -0.32, -0.2, "tool_iron")
        for y in (7.13, 11.12):
            p(
                f,
                "board shadow",
                (1.16, y, 14.84, y + 0.43),
                0.76,
                0.85,
                uv=(12.01, 11.1, 13.90, 11.83),
                walls="tb",
            )
        if b.t[f].endswith("_side"):
            # One forging hammer suspended from a blackened cleat.
            piece("hammer rest", (3.48, 5.51, 7.57, 6.84), 0.17, 0.85, "blued_steel")
            piece("hickory haft", (5.02, 5.06, 5.99, 12.89), -0.42, 0.21, "saddle")
            piece(
                "wrapped handle", (4.90, 9.52, 6.11, 12.36), -0.55, 0.19, "hide_strap"
            )
            piece("swage", (3.16, 6.02, 7.66, 8.76), -0.71, 0.32, "tool_iron")
            piece("striking face", (2.78, 5.86, 4.11, 8.95), -0.83, 0.42, "blued_steel")
            piece("wedge", (7.51, 6.39, 8.37, 8.47), -0.54, 0.22, "tool_iron")
            piece("hammer eye", (5.03, 6.73, 5.95, 7.96), -0.81, -0.7, "blued_steel")
        else:
            # Square drift and round punch left of a pair of forge tongs.
            for i, (x, y) in enumerate(((3.05, 6.14), (5.03, 5.14))):
                piece(
                    "punch bracket",
                    (x - 0.22, 7.66, x + 0.97, 8.91),
                    0.08,
                    0.85,
                    "blued_steel",
                )
                piece(
                    "drift" if i == 0 else "round punch",
                    (x, y, x + 0.83, 11.74),
                    -0.44,
                    0.2,
                    "tool_iron",
                )
                piece(
                    "hardened tip",
                    (x + 0.14, 11.60, x + 0.66, 12.08),
                    -0.32,
                    0.12,
                    "tool_steel",
                )
                piece(
                    "leather binding",
                    (x - 0.1, 8.24, x + 0.92, 9.31),
                    -0.58,
                    0.09,
                    "saddle",
                )
            for sign in (-1, 1):
                x = 10.45 + sign * 1.94
                piece(
                    "tongs peg",
                    (x - 0.49, 5.8, x + 0.49, 6.67),
                    0.05,
                    0.85,
                    "tool_iron",
                )
                angled(
                    b,
                    f,
                    "forged rein",
                    (x - 0.37, 5.97, x + 0.37, 11.42),
                    -0.51 - 0.06 * sign,
                    0.18 + 0.04 * sign,
                    "blued_steel",
                    (x, 6.20),
                    22.5 * sign,
                )
                x = 10.45 + sign * 0.67
                piece(
                    "jaw", (x - 0.44, 10.99, x + 0.44, 12.97), -0.58, 0.10, "tool_iron"
                )
            piece("joint", (9.57, 10.13, 11.33, 11.72), -0.67, 0.21, "blued_steel")
            piece("joint pin", (10.08, 10.46, 10.82, 11.23), -0.82, -0.63, "tool_iron")


def arrow(b, f, x):
    def piece(name, r, z, Z, mat):
        tool(b, f, name, r, z, Z, mat)

    piece("arrow clasp", (x - 0.63, 6.24, x + 0.63, 7.17), 0.03, 0.85, "hide_strap")
    piece("shaft", (x - 0.28, 3.51, x + 0.28, 13.68), -0.43, 0.15, "walnut")
    piece("socket", (x - 0.52, 4.31, x + 0.52, 5.73), -0.57, 0.03, "tool_iron")
    for w, y in ((0.36, 2.19), (0.73, 2.91), (1.18, 3.63)):
        piece("flint head", (x - w, y, x + w, y + 0.72), -0.68, 0.1, "quartz_tip")
    for sign in (-1, 1):
        for j in range(3):
            u = x + (0.41 + 0.37 * j) * sign
            piece(
                "cut vane",
                (u - 0.185, 10.37 + 0.5 * j, u + 0.185, 12.38 + 0.5 * j),
                -0.52,
                0.09,
                "tan_linen",
            )
    piece("nock", (x - 0.34, 13.23, x + 0.34, 13.92), -0.51, 0.18, "bowstring")


def fletcher(b):
    p = b.put
    p("down", "birch foot", FULL, 0)
    frame = b.frame("up", "ash edging", FULL, 0.96, 0, 0.33)
    p("up", "bench surface", frame, 0.33, material="carving/birch_lath")
    # Two tapered vanes, not continuous wooden slats. The slit between each
    # pair of barbs narrows towards the quill and is visible from both sides.
    tool(b, "up", "quill shaft", (3.41, 2.43, 3.71, 12.27), -0.18, 0.33, "bowstring")
    for side in (-1, 1):
        for j, length in enumerate((1.12, 1.86, 2.16, 2.04, 1.86, 1.33)):
            y = 3.53 + j * 1.21
            x = 3.56 + side * 0.10
            if side < 0 and j == 3:
                length = 1.49
            angled(
                b,
                "up",
                "quill barbs",
                (x - 0.37, y - length, x + 0.37, y + 0.13),
                -0.07 - j * 0.013 + (side * 0.009),
                0.33,
                "tan_linen",
                (x, y),
                45 * side,
            )
    angled(
        b,
        "up",
        "knife handle",
        (9.05, 10.7, 10.11, 14.22),
        -0.24,
        0.33,
        "walnut",
        (9.58, 12.56),
        45,
    )
    angled(
        b,
        "up",
        "knife blade",
        (9.21, 6.45, 9.97, 10.85),
        -0.12,
        0.33,
        "tool_steel",
        (9.58, 12.56),
        45,
    )
    for f in HORIZ:
        apron(b, f, 1.46, "birch_lath")
        tool(b, f, "archery rack", (1.16, 7.08, 14.84, 7.96), 0.46, 0.85, "walnut")
        if b.t[f].endswith("_front"):
            arrow(b, f, 11.52)
            tool(b, f, "bow hook", (1.70, 6.35, 3.35, 7.26), 0.09, 0.85, "tool_iron")
            tool(
                b, f, "bow string", (5.30, 2.33, 5.54, 14.32), -0.39, -0.09, "bowstring"
            )
            tool(
                b, f, "stitched grip", (2.03, 6.20, 3.00, 10.29), -0.59, 0.16, "saddle"
            )
            for i, (x, y, w, h) in enumerate(
                (
                    (2.08, 4.70, 0.89, 1.74),
                    (2.78, 3.55, 0.92, 1.53),
                    (3.48, 2.85, 1.14, 1.12),
                    (4.33, 2.19, 1.47, 0.92),
                )
            ):
                for v in (y, 16.5 - y - h):
                    tool(
                        b,
                        f,
                        "laminated limb",
                        (x, v, x + w, v + h),
                        -0.51 + i * 0.023,
                        0.04,
                        "walnut",
                    )
            for v in (6.14, 9.83):
                tool(
                    b,
                    f,
                    "bow binding",
                    (1.94, v, 3.1, v + 0.52),
                    -0.69,
                    0.03,
                    "bowstring",
                )
        else:
            arrow(b, f, 12.61)
            # Concentric ink stays on the cloth. A stand-off board and a real
            # turned straw rim supply the silhouette behind it.
            tool(
                b, f, "target mount", (3.11, 4.52, 8.96, 11.53), 0.25, 0.85, "ash_wood"
            )
            for x, y, X, Y in ((3, 4, 9, 5), (2, 5, 10, 11), (3, 11, 9, 12)):
                p(f, "straw target", (x, y, X, Y), -0.52, 0.25, edge="carving/ash_wood")
            tool(
                b,
                f,
                "target centre",
                (5.70, 7.69, 6.26, 8.28),
                -0.64,
                -0.5,
                "target_red",
            )


def mapmaker(b):
    p = b.put
    p("down", "dark oak floor", FULL, 0)
    f = "up"
    # The blue patch folds over two adjacent sides. Orient the geography
    # continuously around their common top corner.
    b.frame("up","bound edge",FULL,.43,0,.34,"carving/ironwood")
    for j, (low, high) in enumerate(
        ((.43, 3.34), (3.34, 7.61), (7.61, 11.06), (11.06, 15.57))
    ):
        p(
            f,
            "drawing board",
            (.43, low, 15.57, high),
            0.09 if j % 2 else 0.04,
            0.34,
            "carving/ironwood",
            (0, 1 + j * 3, 16, 4 + j * 3),
            walls="tb",
        )

    def top(role, r, z, Z, mat):
        tool(b, f, role, r, z, Z, mat)

    top("folded atlas", (0, 11.11, 4.98, 16), -0.17, 0.1, "sea_ink")
    for r in (
        (0.05, 12.39, 1.08, 14.06),
        (1.08, 12.01, 2.43, 12.86),
        (2.43, 12.39, 3.57, 13.95),
        (3.57, 13.40, 4.91, 14.46),
    ):
        top("island ink", r, -0.18, -0.17, "islet")
    top("vellum stack", (8.22, 2.65, 14.89, 10.92), -0.12, 0.09, "map_ink")
    top("map leaf", (8.05, 2.31, 14.53, 10.71), -0.22, -0.1, "chalk_paper")
    p(f, "charted coast", (8.35, 2.58, 14.33, 10.26), -0.24, -0.22, uv=(8, 2, 15, 11))
    for x in (7.86, 14.19):
        top("rolled chart", (x, 2.19, x + 0.81, 10.91), -0.47, -0.1, "vellum")
        top("roll fold", (x + 0.15, 2.38, x + 0.66, 10.73), -0.56, -0.47, "chalk_paper")
    # A pocket compass with a real recessed face and independent brass bezel.
    b.frame(
        f,
        "brass bezel",
        (1.81, 1.96, 6.28, 6.44),
        0.51,
        -0.54,
        0.09,
        "carving/tool_brass",
        outer=True,
    )
    top("compass dial", (2.32, 2.47, 5.77, 5.93), -0.34, 0.09, "tan_linen")
    angled(
        b,
        "up",
        "north needle",
        (3.73, 2.64, 4.36, 4.29),
        -0.53,
        -0.34,
        "wax_seal",
        (4.05, 4.18),
        -45,
    )
    angled(
        b,
        "up",
        "south needle",
        (3.73, 4.29, 4.36, 5.78),
        -0.52,
        -0.34,
        "blued_steel",
        (4.05, 4.18),
        -45,
    )
    top("compass axle", (3.78, 3.90, 4.33, 4.46), -0.65, -0.34, "tool_brass")
    for face in HORIZ:
        # Clean backing behind the draped chart, with a map drawer below.
        def part(role, r, z, Z, mat):
            tool(b, face, role, r, z, Z, mat)

        part("cartographer case", FULL, 0.43, 0.43, "ironwood")
        for x in (0, 14.97):
            part("oak upright", (x, 0, x + 1.03, 16), 0, 0.43, "ironwood")
        for low, high in ((0, 1.01), (6.59, 7.80), (14.77, 16)):
            part("drawer rail", (1.03, low, 14.97, high), 0, 0.43, "ironwood")
        if b.t[face].endswith("side3"):
            p(face, "drawer front", (1.12, 1.13, 14.88, 6.42), 0.17, 0.43)
            p(face, "deep drawer", (1.12, 7.92, 14.88, 14.66), 0.17, 0.43)
            for y in (3.6, 10.83):
                part(
                    "knob plate",
                    (6.79, y - 0.37, 9.21, y + 0.51),
                    -0.05,
                    0.17,
                    "hide_strap",
                )
                part(
                    "pull", (7.40, y - 0.26, 8.60, y + 0.40), -0.39, -0.04, "tool_brass"
                )
        else:
            start = 0 if b.t[face].endswith("side1") else 11.02
            p(
                face,
                "folded map edge",
                (start, 0, start + 4.98, 5.11),
                -0.17,
                0.43,
                edge="carving/chalk_paper",
            )
            part(
                "rolled hem",
                (start + 0.03, 4.85, start + 4.93, 5.34),
                -0.28,
                -0.13,
                "vellum",
            )
            if start:
                part("hanging strap", (7.07, 6.27, 8.89, 9.03), -0.11, 0.43, "saddle")
                p(
                    face,
                    "chart pocket",
                    (4.17, 7.66, 11.76, 14.11),
                    -0.37,
                    0.43,
                    edge="carving/hide_strap",
                )
                part("pocket flap", (4.05, 7.57, 11.85, 9.59), -0.50, -0.36, "saddle")
                part(
                    "pocket button",
                    (7.54, 9.07, 8.53, 10.12),
                    -0.59,
                    -0.36,
                    "tool_brass",
                )


def loom(b):
    p = b.put
    p("down", "loom base", FULL, 0)
    for f in ("east", "west", "south"):
        seat = b.frame(f, "loom frame", FULL, 1, 0, 0.77)
        p(f, "stained recess", seat, 0.76)
        for x, X in ((1.03, 7.91), (8.09, 14.97)):
            for y, Y in ((1.16, 7.07), (9.10, 14.89)):
                p(f, "inset rosewood panel", (x, y, X, Y), 0.32, 0.76)
        p(f, "cross brace", (1, 7.07, 15, 9.03), -0.03, 0.76)
        for x in (1.48, 13.77):
            tool(b, f, "brace pin", (x, 7.51, x + 0.79, 8.47), -0.22, -0.02, "walnut")
    # Hold the same seven ends on both sides of a real front roller. The
    # top uses X in world space, the front uses 16-X.
    for f in ("north", "up"):
        well = b.frame(f, "maple support", FULL, 1.02, 0, 1.45)
        p(f, "loom shadow", well, 1.44, material="carving/walnut")
        for i in range(7):
            x = 1.49 + i * 2 if f == "north" else 13.54 - i * 2
            tool(
                b,
                f,
                "warp",
                (x, 1.01, x + 0.97, 8.13 if f == "north" else 13.49),
                0.23,
                1.44,
                "bowstring",
            )
            p(
                f,
                "wrapped end",
                (x, 0, x + 0.97, 1.01),
                -0.12,
                0.24,
                "carving/bowstring",
                walls="lrb",
            )
        if f == "north":
            p(
                f,
                "fabric roller",
                (1.02, 8.12, 14.98, 10.97),
                -0.22,
                1.43,
                edge="carving/ash_wood",
            )
            p(f, "tensioner", (1.25, 8.44, 14.75, 9.61), -0.47, -0.22)
            # Six staggered weft bobbins, all tucked behind the rail.
            for j, mat in enumerate(
                ("madder", "ochre", "flax", "olive", "indigo", "tan_linen")
            ):
                x = 1.79 + 2.09 * j
                tool(
                    b,
                    f,
                    "bobbin core",
                    (x, 11.36, x + 1.68, 13.66),
                    0.65,
                    1.44,
                    "walnut",
                )
                tool(
                    b,
                    f,
                    "wound thread",
                    (x + 0.14, 11.16, x + 1.54, 13.87),
                    0.34,
                    0.65,
                    mat,
                )
        else:
            p(
                f,
                "heddle",
                (1.03, 12.13, 14.97, 13.77),
                -0.19,
                1.44,
                edge="carving/ash_wood",
            )
            for x in (2.03, 4.03, 6.03, 8.03, 10.03, 12.03, 14.03):
                tool(
                    b,
                    f,
                    "heddle loop",
                    (x - 0.10, 12.07, x + 0.53, 13.82),
                    -0.28,
                    -0.18,
                    "bowstring",
                )


STATIONS = {
    "smithing_table": smith,
    "fletching_table": fletcher,
    "cartography_table": mapmaker,
    "loom": loom,
}


def stations(d, ledger):
    for name, make in STATIONS.items():
        b = Carving(name)
        make(b)
        b.finish(d, ledger)
        if name == "loom":
            heading(d, name)
        else:
            direct_state(d, name)
        direct_item(d, name)
