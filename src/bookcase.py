"""Volumes, fore-edges and bindings. Chiseled shelves use the game's six real slots."""

from blocks import HORIZ
from carving import Carving, FULL, direct_item, direct_state, sample
from local import a
from pbr import jsbytes
from trades import angled

NAME = "chiseled_bookshelf"
COLUMNS = ("left", "mid", "right")
BINDINGS = (
    (
        "bottle_green",
        "oxblood",
        "azure_hide",
        "amber_hide",
        "pea_green",
        "azure_hide",
        "bottle_green",
        "book_teal",
    ),
    (
        "oxblood",
        "azure_hide",
        "amber_hide",
        "bottle_green",
        "book_saffron",
        "azure_hide",
        "book_teal",
    ),
)


def case(b, f, depth):
    # The sawn ends are lighter than the inset boards, especially under side light.
    for start, stop, edges in ((0, 1, "b"), (7, 9, "tb"), (15, 16, "t")):
        b.put(
            f,
            "shelf rail",
            (0, start, 16, stop),
            0,
            depth,
            "carving/maple_rail",
            (0, 4, 16, 6),
            walls=edges,
            edge="carving/maple_face",
        )
        b.put(
            f,
            "shelf nosing",
            (0.03, start + 0.05, 15.97, start + 0.29),
            -0.085,
            0,
            "carving/maple_face",
            (0, 7, 16, 8),
            walls="tb",
        )
    for low in (1, 9):
        for x, w in ((0, "r"), (15, "l")):
            b.put(
                f,
                "post",
                (x, low, x + 1, low + 6),
                0,
                depth,
                "carving/maple_rail",
                (3, 0, 5, 12),
                walls=w,
            )
        b.put(f, "backboard", (1, low, 15, low + 6), depth, material="carving/walnut")


def volume(b, f, rect, front, depth, cloth, *, large=False):
    """Each binding encloses a light, recessed paper core, including its fore-edge."""
    x, y, X, Y = rect
    width = 0.265 if large else 0.155
    fold = front + (0.32 if large else 0.23)
    material = "carving/" + cloth
    b.put(f, "spine", (x, y, X, Y), front, fold, material, (2, 2, 9, 14), walls="lrt")
    for lo, hi, edges in ((x, x + width, "lt"), (X - width, X, "rt")):
        cover = b.put(
            f,
            "board cover",
            (lo, y, hi, Y),
            fold,
            depth,
            material,
            (1, 2, 4, 14),
            walls=edges,
        )
        del cover["faces"][f]
    pages = b.put(
        f,
        "paper block",
        (x + width, y + 0.087, X - width, Y - 0.07),
        fold,
        depth - 0.01,
        "carving/white_paper",
        (1, 3, 10, 13),
        walls="t",
    )
    del pages["faces"][f]
    if not large:
        return
    # The transverse book belt stands proud of the spine and turns both corners.
    mid = y + (Y - y) * 0.53
    bound = cloth in ("book_teal", "azure_hide")
    belt = "carving/red_binding" if bound else "carving/burnished"
    b.put(
        f,
        "gilt label",
        (x - 0.065, mid - 0.39, X + 0.065, mid + 0.39),
        front - 0.225,
        front,
        belt,
        (1, 3, 14, 7),
    )
    for left, right, sides in ((x - 0.065, x, "ltb"), (X, X + 0.065, "rtb")):
        b.put(
            f,
            "strap return",
            (left, mid - 0.39, right, mid + 0.39),
            front,
            depth - 0.27,
            belt,
            (4, 2, 7, 12),
            walls=sides,
        )
    if bound:
        c = (x + X) / 2
        b.put(
            f,
            "book clasp",
            (c - 0.59, mid - 0.47, c + 0.59, mid + 0.47),
            front - 0.34,
            front - 0.225,
            "carving/burnished",
            (1, 0, 14, 16),
        )
        b.put(
            f,
            "clasp pin",
            (c - 0.13, mid - 0.13, c + 0.13, mid + 0.13),
            front - 0.399,
            front - 0.34,
            "carving/tool_brass",
            (3, 5, 9, 11),
        )
    # A contrasting silk bookmark lies on the paper, away from the gilded spine.
    b.put(
        f,
        "ribbon",
        (X - width - 0.68, y + 0.053, X - width - 0.39, y + 0.087),
        fold + 0.002,
        depth - 0.08,
        "carving/madder",
        (3, 2, 5, 8),
        walls="lrt",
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
    case(shell, "north", 4.22)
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
        level = (0.06, -0.87, 0.29, -0.14, -1.29, 0.06)[j]
        rect = (
            x + 0.17,
            y + (1.07, 0.88, 0.46, 0.75, 1.15, 0.64)[j],
            x + 3.83,
            y + 5.98,
        )
        binding = (
            "book_teal",
            "pea_green",
            "book_plum",
            "oxblood",
            "amber_hide",
            "azure_hide",
        )[j]
        volume(s, "north", rect, level, 4.19, binding, large=True)
        s.finish(d, ledger, partial=True)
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
        case(b, f, 2.38)
        for row, books in enumerate(
            (
                (
                    (1.12, 2.22, 4.70),
                    (2.5, 3.94, 4.19),
                    (4.08, 5.89, 5.29),
                    (6.02, 6.94, 3.34),
                    (9.85, 11.09, 5.25),
                    (11.17, 12.01, 4.13),
                    (12.11, 13.65, 5.46),
                    (13.84, 14.87, 4.89),
                ),
                (
                    (1.15, 2.82, 5.61),
                    (2.92, 4.06, 4.58),
                    (4.17, 5.73, 5.02),
                    (5.87, 7.62, 5.48),
                    (7.89, 9.40, 4.08),
                    (12.04, 13.08, 5.39),
                    (13.24, 14.92, 4.29),
                ),
            )
        ):
            bottom = 6.97 + row * 8
            for i, (x, X, h) in enumerate(books):
                front = (0.19, 0.61, -0.27, 0.09, 0.33)[(row + i) % 5]
                book = BINDINGS[row][i]
                volume(
                    b,
                    f,
                    (x, bottom - h, X, bottom),
                    front,
                    2.37,
                    book,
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
            mat = "pea_green" if row else "book_saffron"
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
