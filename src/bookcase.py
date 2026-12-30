"""Volumes, fore-edges and bindings. Chiseled shelves use the game's six real slots."""

from blocks import HORIZ
from carving import Carving, FULL, direct_item, direct_state, sample
from local import a
from pbr import jsbytes
from trades import angled

NAME = "chiseled_bookshelf"
COLUMNS = ("left", "mid", "right")


def case(b, f, depth):
    # The centre shelf is two pixels thick. Its bottom remains visible when
    # looking up into a bay. A dark backboard closes the entire recess.
    for start, stop, edges in ((0, 1, "b"), (7, 9, "tb"), (15, 16, "t")):
        b.put(f, "shelf rail", (0, start, 16, stop), 0, depth, walls=edges)
    for low in (1, 9):
        for x, w in ((0, "r"), (15, "l")):
            b.put(f, "post", (x, low, x + 1, low + 6), 0, depth, walls=w)
        b.put(
            f,
            "backboard",
            (1, low, 15, low + 6),
            depth,
            uv=(1, low, 15, low + 6) if b.name == NAME else (7.09, 3.07, 7.94, 3.90),
        )


def volume(b, f, rect, front, depth, uv, *, large=False):
    """Two covers flank a page block. The binding wraps the *outside*."""
    x, y, X, Y = rect
    u, v, U, V = uv
    tab = 0.28 if large else 0.16
    fold = front + (0.43 if large else 0.22)
    b.put(f, "spine", (x, y, X, Y), front, fold, uv=uv, walls="lrt")
    for lo, hi, edges, s, t in (
        (x, x + tab, "lt", u, u + 0.39),
        (X - tab, X, "rt", U - 0.39, U),
    ):
        panel = b.put(
            f, "board cover", (lo, y, hi, Y), fold, depth, uv=(s, v, t, V), walls=edges
        )
        del panel["faces"][f]  # attached to the back of the spine
    pages = b.put(
        f,
        "paper block",
        (x + tab, y + 0.12, X - tab, Y - 0.05),
        fold,
        depth,
        "carving/vellum",
        uv=(1, 4, 9, 11),
        walls="t",
    )
    del pages["faces"][f]
    if large:
        for w, W, z in ((0, 0.39, v), (Y - y - 0.34, Y - y, V - 0.4)):
            b.put(
                f,
                "leather endcap",
                (x + 0.06, y + w, X - 0.06, y + W),
                front - 0.12,
                front,
                uv=(u, z, U, z + 0.31),
                walls="lrtb",
            )


def chiseled(d, ledger):
    slots = sample(NAME + "_side")
    slots.update(
        north="block/" + NAME + "_empty",
        up="block/" + NAME + "_top",
        down="block/" + NAME + "_top",
        particle="block/" + NAME + "_top",
    )
    shell = Carving(NAME, slots)
    case(shell, "north", 3.28)
    for f in ("east", "west", "south"):
        recess = shell.frame(f, "case edge", FULL, 1.03, 0, 0.39)
        shell.put(f, "case back", recess, 0.39)
        for y, Y in ((1.03, 5.22), (5.49, 10.61), (10.87, 14.97)):
            shell.put(f, "oak panel", (1.03, y, 14.97, Y), 0.13, 0.39, walls="tb")
    for f in ("up", "down"):
        lip = shell.frame(f, "mitred cap", FULL, 1, 0, 0.33)
        lip = shell.frame(f, "oak fillet", lip, 4, 0.14, 0.33)
        shell.put(f, "central inlay", lip, 0.28)
    shell.finish(d, ledger)
    direct_item(d, NAME)
    inserts = []
    for j in range(6):
        row, col = divmod(j, 3)
        slot = (
            NAME + "_occupied_slot_" + ("bottom" if row else "top") + "_" + COLUMNS[col]
        )
        inserts.append(slot)
        s = Carving(slot, sample(NAME + "_occupied"))
        x = 1 + 5 * col
        y = 1 + 8 * row
        level = (0.04, -0.18, 0.18, 0.22, -0.07, 0.11)[j]
        rect = (
            x + 0.06,
            y + (0.85, 0.4, 0.76, 0.38, 0.65, 0.50)[j],
            x + 3.94,
            y + 5.98,
        )
        volume(s, "north", rect, level, 3.26, (x, y, x + 4, y + 6), large=True)
        if j in (0, 1, 3, 5):
            band = (4.36, 3.28, 3.12, 3.18)[(0, 1, 3, 5).index(j)]
            s.put(
                "north",
                "gilt label",
                (x + 0.83, y + band - 0.51, x + 3.17, y + band + 0.49),
                level - 0.13,
                level,
                "carving/tool_brass",
                uv=(3, 4, 8, 6),
            )
        s.finish(d, ledger)
        ledger[slot]["partial"] = True
    variants = []
    for index, f in enumerate(("north", "east", "south", "west")):

        def apply(name):
            return {"model": "block/" + name, "y": index * 90}

        variants.append({"when": {"facing": f}, "apply": apply(NAME)})
        for j, name in enumerate(inserts):
            variants.append(
                {
                    "when": {"facing": f, "slot_" + str(j) + "_occupied": "true"},
                    "apply": apply(name),
                }
            )
    d[a + "blockstates/" + NAME + ".json"] = jsbytes({"multipart": variants})


def library(d, ledger):
    b = Carving("bookshelf")
    for f in ("up", "down"):
        b.put(f, "oak", (0, 0, 16, 16), 0)
    for f in HORIZ:
        case(b, f, 1.90)
        for row, books in enumerate(
            (
                (
                    (1.12, 2.22, 4.70, 1, 2),
                    (2.5, 3.94, 4.19, 2, 4),
                    (4.08, 5.89, 5.29, 4, 6),
                    (6.02, 6.94, 3.34, 6, 7),
                    (9.85, 11.09, 5.25, 9, 11),
                    (11.17, 12.01, 4.13, 11, 12),
                    (12.11, 13.65, 5.46, 12, 14),
                    (13.84, 14.87, 4.89, 14, 15),
                ),
                (
                    (1.15, 2.82, 5.61, 1, 3),
                    (2.92, 4.06, 4.58, 3, 4),
                    (4.17, 5.73, 5.02, 4, 6),
                    (5.87, 7.62, 5.48, 6, 8),
                    (7.89, 9.40, 4.08, 9, 11),
                    (12.04, 13.08, 5.39, 11, 13),
                    (13.24, 14.92, 4.29, 13, 15),
                ),
            )
        ):
            bottom = 6.97 + row * 8
            for i, (x, X, h, u, U) in enumerate(books):
                front = (0.07, 0.47, 0.17, 0.27, -0.06)[(row + i) % 5]
                v = 1 + 8 * row + (1 if h < 5 else 0)
                volume(
                    b,
                    f,
                    (x, bottom - h, X, bottom),
                    front,
                    1.89,
                    (u, v, U, 7 + 8 * row),
                )
                if i == 2 or row == 0 and i == 5:
                    y = bottom - h * 0.37
                    b.put(
                        f,
                        "library label",
                        (x + 0.11, y - 0.27, X - 0.11, y + 0.23),
                        front - 0.08,
                        front,
                        "carving/chalk_paper",
                        uv=(1, 2, 4, 3),
                    )
            x = 11.54 if row else 7.47
            off = bottom - 0.27
            mat = "blue_binding" if row else "moss_binding"
            angle = -22.5 if row else 22.5
            angled(
                b,
                f,
                "leaning volume",
                (x - 0.36, off - 4, x + 0.36, off),
                0.08,
                1.86,
                mat,
                (x, off),
                angle,
            )
            angled(
                b,
                f,
                "turned pages",
                (x - 0.25, off - 4.06, x + 0.25, off - 4),
                0.29,
                1.77,
                "vellum",
                (x, off),
                angle,
            )
    b.finish(d, ledger)
    direct_item(d, b.name)
    direct_state(d, b.name)


def shelves(d, ledger):
    library(d, ledger)
    chiseled(d, ledger)
