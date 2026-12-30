"""Recessed joinery and three-dimensional parts using the client's texture slots."""

import itertools

from blocks import Builder, HORIZ, pos
from models import box, entry
from pbr import jsbytes


def shelf(d):
    b = Builder("bookshelf")
    b.body(HORIZ)
    # Positions and UV samples are separated. This lets thin books lean without painting
    # a diagonal staircase or putting a second copy of the cover on the back panel.
    rows = (
        (
            (1.08, 1.45, 4.75, 1, 2),
            (2.60, 1.74, 4.12, 2, 4),
            (4.43, 1.48, 5.42, 4, 6),
            (6.02, 1.21, 3.1, 6, 7),
            (9.59, 1.41, 5.5, 9, 11),
            (11.08, 1.01, 4.78, 11, 12),
            (12.16, 1.45, 5.48, 12, 14),
            (13.71, 1.17, 4.58, 14, 15),
        ),
        (
            (1.09, 1.86, 5.48, 1, 3),
            (3.04, 1.0, 4.58, 3, 4),
            (4.14, 1.74, 4.93, 4, 6),
            (5.98, 1.74, 5.37, 6, 8),
            (7.82, 1.53, 4.33, 9, 11),
            (11.68, 1.12, 5.34, 11, 13),
            (12.89, 1.97, 4.82, 13, 15),
        ),
    )
    for side, f in enumerate(HORIZ):
        p = b.panel
        for y, Y in ((0, 1), (7, 9), (15, 16)):
            p(f, 0, y, 16, Y, 0, 1.56)
        for off, books in enumerate(rows):
            bottom = 7 + off * 8
            top = bottom - 6
            # Dark inset behind the books. The corners are solid wooden uprights.
            p(f, 1, top, 15, bottom, 1.51, 1.51, uv=[7.1, 4.1, 7.9, 4.9])
            for x in (0, 15):
                p(f, x, top, x + 1, bottom, 0, 1.51)
            for i, (x, w, h, u, U) in enumerate(books):
                dep = (0.13, 0.42, 0.25, 0.51, 0.31)[(side + off + i) % 5]
                v = top + (1 if h < 5 else 0)
                if off == 0 and u == 6:
                    v = 4
                p(f, x, bottom - h, x + w, bottom, dep, 1.51, uv=[u, v, U, bottom])
                for axis, fa in b.es[-1]["faces"].items():
                    if axis != f:
                        fa["uv"] = [u + 0.02, v + 0.04, U - 0.02, bottom - 0.05]
            # A short tilted book sits in a wider recess between the upright volumes.
            # The projection of a 0.84 x 3.66 book tilted at 22.5 degrees spans 2.18 units.
            x = 9.12 if off == 0 else 9.82
            y = bottom - 0.17
            p(f, x - 0.42, y - 3.66, x + 0.42, y, 0.27, 1.5, uv=[8, 2, 9, 7])
            sign = 1 if f in ("north", "west") else -1
            b.es[-1]["rotation"] = {
                "origin": pos(f, x, y, 0.27),
                "axis": "z" if f in ("north", "south") else "x",
                "angle": 22.5 * sign * (1 if off else -1),
            }
            for fa in b.es[-1]["faces"].values():
                fa["uv"] = [8.05, 2, 8.95, 7]
    b.finish(d)


def workbench(d):
    b = Builder("crafting_table")
    b.body()
    for x, z in itertools.product((4, 7, 10), repeat=2):
        b.panel("up", x - 0.04, z - 0.04, x + 2.04, z + 2.04, -0.38, uv=[x, z, x + 2, z + 2])
    for f in HORIZ:
        # Lift the tools directly from their native location. Their handles remain wooden.
        if b.t[f].endswith("_front"):
            for u, v, U, V, depth in (
                (3, 6, 4, 9, 0.43),
                (2, 9, 5, 11, 0.81),
                (11, 6, 14, 9, 0.68),
                (12, 9, 14, 11, 0.67),
                (13, 11, 14, 13, 0.62),
            ):
                b.panel(f, u, v, U, V, -depth)
        else:
            for u, v, U, V in (
                (3, 8, 4, 10),
                (4, 7, 5, 8),
                (5, 8, 6, 10),
                (10, 7, 12, 12),
                (9, 6, 13, 7),
            ):
                b.panel(f, u, v, U, V, -0.56)
    b.finish(d)


def loom(d):
    b = Builder("loom")
    b.body(["north", "up"])
    # Seven folded warp strips running across the top, around the roller and down.
    b.recess("north", [(1, 1, 15, 8, 1.72), (1, 11, 15, 14, 1.7)], "spruce_planks")
    b.recess("up", [(1, 1, 15, 13, 1.35)], "spruce_planks")
    for i in range(7):
        x = 1.48 + i * 2
        u = 1 + i * 2
        b.panel("north", x, 1.08, x + 1.04, 7.82, 0.18, 1.7, uv=[u, 1, u + 1, 8])
        b.panel("up", 15 - x, 1.1, 16 - x, 12.9, 0.2, 1.34, uv=[14 - 2 * i, 1, 15 - 2 * i, 13])
        b.es.append(
            box(
                [15 - x, 14.52, 0.25],
                [16 - x, 15.66, 1.55],
                "#up",
                uv=[14 - 2 * i, 3, 15 - 2 * i, 6],
                rot={"origin": [15.5 - x, 15.09, 0.9], "axis": "x", "angle": 45},
            )
        )
    b.panel("north", 1.16, 8.46, 14.84, 9.67, -0.36)
    for j, cloth in enumerate(("red", "orange", "yellow", "lime", "cyan", "blue", "purple")):
        b.panel("north", 2.36 + j * 1.62, 11.29, 3.98 + j * 1.62, 13.16, 1.05, 1.7, cloth + "_wool")
    b.finish(d)


def stations(d):
    b = Builder("cartography_table")
    b.body()
    b.panel("up", 2, 2, 6, 6, -0.55)
    b.panel("up", 8, 1, 15, 8, -0.34)
    b.panel("up", 0, 11, 5, 16, -0.46)
    for face in HORIZ:
        if b.t[face].endswith("side2"):
            b.panel(face, 4, 3, 11, 10, -0.36)
        elif b.t[face].endswith("side3"):
            b.panel(face, 1, 11, 15, 13, -0.28)
    b.finish(d)
    b = Builder("enchanting_table")
    b.body(height=12)
    for f in HORIZ:
        for x in (0, 12):
            b.panel(f, x, 4, x + 4, 7, -0.41)
        b.panel(f, 4, 4, 12, 6, -0.2)
    for x, z in itertools.product((0, 12), repeat=2):
        b.panel("up", x, z, x + 4, z + 4, 3.55, 4)
    b.finish(d)
    for n in ("furnace", "blast_furnace", "smoker"):
        for suffix in ("", "_on"):
            b = Builder(n + suffix)
            b.body(["north"])
            if n == "furnace":
                holes = [(3, 4, 13, 7, 1.65), (3, 11, 13, 15, 1.21)]
            elif n == "smoker":
                holes = [(4, 2, 12, 6, 1.49), (3, 9, 13, 13, 1.17)]
            else:
                holes = [(4, 2, 12, 4, 0.6), (5, 5, 11, 12, 1.36)]
            b.recess("north", holes, "smooth_stone" if n != "smoker" else "spruce_planks")
            if n == "blast_furnace":
                for x in (5, 7, 9):
                    b.panel("north", x, 5, x + 1, 12, 0.07, 1.35)
            b.finish(d)
    b = Builder("stonecutter")
    b.body(height=9)
    b.t["saw"] = "block/stonecutter_saw"
    b.es.append(
        box(
            [1, 9, 7.71],
            [15, 16, 8.29],
            "#saw",
            ["north", "south"],
            {"north": [1, 9, 15, 16], "south": [15, 9, 1, 16]},
            shade=False,
        )
    )
    for y, x in enumerate((1, 1, 1, 2, 2, 3, 5), 9):
        b.es.append(
            box([x, y, 7.74], [16 - x, y + 1, 8.26], "#saw", ["up", "west", "east"], [6, 14, 10, 15])
        )
    b.finish(d)


def custom(d, name, texture, boxes, *, gui=None):
    d[entry("block/" + name)] = jsbytes(
        {
            "parent": "block/block",
            "textures": {"particle": "#skin", "skin": "block/" + texture},
            "elements": boxes,
            **({"display": {"gui": gui}} if gui is not None else {}),
        }
    )


def hardware(d):
    pieces = []
    for x in (2, 12):
        pieces.append(box([x, 0, 14.62], [x + 2, 16, 15.98], "#skin", uv=[x, 0, x + 2, 16]))
    for y in (1, 5, 9, 13):
        pieces.append(box([1, y, 13.5], [15, y + 2, 14.62], "#skin", uv=[1, 14 - y, 15, 16 - y]))
    custom(d, "ladder", "ladder", pieces)
    # Interleaving links, with the axis set by the existing blockstate.
    pieces = []
    for i in range(4):
        y = i * 4

        def link(u, v, U, V):
            lo, hi = [u, y + v, 7.52], [U, y + V, 8.48]
            if i % 2:
                lo, hi = lo[::-1], hi[::-1]
            pieces.append(box(lo, hi, "#skin", uv=[0.05, 2.05, 0.95, 2.95]))

        for x in (6.49, 8.62):
            link(x, 0.45, x + 0.89, 4.68)
        link(6.49, -0.27, 9.51, 0.45)
        link(6.49, 4.68, 9.51, 5.38)
    custom(d, "chain", "chain", pieces)
    post = box([7, 0, 7], [9, 16, 9], "#skin", uv=[7, 0, 9, 16])
    custom(d, "glade/iron_post", "iron_bars", [post])
    rules = [{"apply": {"model": "block/glade/iron_post"}}]
    for side, offset in enumerate((12, 2)):
        bars = [
            box([7, 0, 2], [9, 16, 4], "#skin", uv=[2, 0, 4, 16]),
            box([7.05, 7, 0], [8.95, 9, 2], "#skin", uv=[0, 7, 2, 9]),
            box([7.05, offset, 4], [8.95, offset + 2, 7], "#skin", uv=[4, 2, 7, 4]),
        ]
        name = "glade/iron_span_" + str(side)
        custom(d, name, "iron_bars", bars)
        for a in (0, 1):
            turns = 2 * side + a
            rules.append(
                {
                    "when": {("north", "east", "south", "west")[turns]: "true"},
                    "apply": {"model": "block/" + name, "y": turns * 90},
                }
            )
    from local import a as prefix

    d[prefix + "blockstates/iron_bars.json"] = jsbytes({"multipart": rules})


def atelier(d):
    shelf(d)
    workbench(d)
    loom(d)
    stations(d)
    hardware(d)
