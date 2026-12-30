"""One barrel shell, four staves per side and two genuinely different openings."""

from blocks import HORIZ
from carving import Carving, FULL, direct_item
from local import a
from pbr import jsbytes


def coopers_side(b, f):
    # Oak end grain remains visible at the top and foot. The two straps
    # return round each corner, in front of (never beneath) the recessed staves.
    for lo, hi in ((0, 0.71), (15.29, 16)):
        b.put(f, "chime", (0, lo, 16, hi), 0, 0.88, walls="b" if lo == 0 else "t")
    for lo, hi in ((0.71, 3), (5, 11), (13, 15.29)):
        b.put(
            f, "stave backing", (0.62, lo, 15.38, hi), 0.88, material="carving/walnut"
        )
        for x, X in ((0, 0.62), (15.38, 16)):
            b.put(
                f, "corner post", (x, lo, X, hi), 0, 0.88, walls="r" if x == 0 else "l"
            )
        for j, (x, X) in enumerate(
            ((0.62, 1.28), (1.72, 5.28), (5.72, 9.28), (9.72, 13.28), (13.72, 15.38))
        ):
            # The first and last fragments form a stave across the corner.
            front = (0.36, 0.27, 0.11, 0.24, 0.37)[j]
            b.put(
                f,
                "oak stave",
                (x, lo, X, hi),
                front,
                0.88,
                uv=(max(x, 0.16), lo, X, hi),
                walls="lr",
            )
    for y in (3, 11):
        # The thin rolled edge catches the sky. A separate blue-black iron band
        # continues around the corner without picking up any of the oak pixels.
        b.put(
            f,
            "wrought iron hoop",
            (0, y, 16, y + 2),
            0,
            0.88,
            "carving/hoop_iron",
            FULL,
            walls="tb",
        )
        b.put(
            f,
            "rolled edge",
            (0.04, y + 0.21, 15.96, y + 1.77),
            -0.18,
            0,
            "carving/hoop_iron",
            (1, 0.18, 15, 15.42),
        )
        b.put(
            f,
            "worn edge",
            (0.11, y + 0.18, 15.89, y + 0.33),
            -0.21,
            -0.15,
            "carving/rim_iron",
            (2, 2, 14, 3),
            walls="tb",
        )
        b.put(
            f,
            "strap overlap",
            (6.57, y + 0.13, 9.43, y + 1.87),
            -0.31,
            -0.15,
            "carving/hoop_iron",
            uv=(1.1, 1.07, 13.9, 14.7),
        )
        for x in (7.28, 8.72):
            b.put(
                f,
                "hoop stud",
                (x - 0.27, y + 0.62, x + 0.27, y + 1.26),
                -0.53,
                -0.30,
                "carving/rim_iron",
                uv=(4, 4, 8, 8),
            )


def mouth(b, opened):
    f = "up"
    # A stepped round chase inside a square chime. All the way down to the
    # dark floor a visible lip has a return. The opening never exposes sky.
    floor = 6.72 if opened else 1.02
    well = b.frame(f, "top chime", FULL, 1, 0, floor)
    b.put(
        f,
        "inside base" if opened else "lid bedding",
        well,
        floor,
        uv=(6, 6, 10, 10) if opened else (1.12, 1.12, 14.88, 14.88),
    )
    for y, Y, left in ((1, 2, 6), (2, 3, 4), (3, 4, 3), (4, 6, 2)):
        for v, V in ((y, Y), (16 - Y, 16 - y)):
            for x, X in ((1, left), (16 - left, 15)):
                b.put(
                    f,
                    "stepped mouth",
                    (x, v, X, V),
                    0.13,
                    floor,
                    edge="carving/walnut" if opened else None,
                    walls=("r" if x == 1 else "l") + ("b" if v < 8 else "t"),
                )
    if opened:
        # Follow every step of the rim, keeping the opening clear.
        for y, Y, x in ((1, 2, 6), (2, 3, 4), (3, 4, 3), (4, 6, 2), (6, 10, 1)):
            for v, V in ((y, Y), (16 - Y, 16 - y)) if y != 6 else ((y, Y),):
                for u, U in ((x, x + 0.27), (15.73 - x, 16 - x)):
                    b.put(
                        f,
                        "inner lining",
                        (u, v, U, V),
                        0.48,
                        floor,
                        edge="carving/walnut",
                        walls=("r" if u < 8 else "l") + "tb",
                    )
        for y, Y in ((1, 1.27), (14.73, 15)):
            b.put(
                f,
                "inner lining",
                (6.27, y, 9.73, Y),
                0.48,
                floor,
                edge="carving/walnut",
                walls="b" if y == 1 else "t",
            )
        return
    # Separate lid boards fit *inside* the rebate. Their overhanging ends
    # disappear behind the lip, as they would in a real coopered head.
    for i, (x, X) in enumerate(((1, 5.19), (5.46, 10.31), (10.58, 15))):
        b.put(
            f,
            "inset lid",
            (x, 1.01, X, 14.99),
            (0.60, 0.49, 0.57)[i],
            floor,
            walls="lr",
        )
    # The grey two-by-two island marks the offset stopper and its socket.
    b.put(f, "bung seat", (2.85, 7.84, 5.12, 10.16), 0.30, 0.60, uv=(3, 8, 5, 10))
    b.put(f, "metal stopper", (3.15, 8.13, 4.87, 9.87), -0.34, 0.30, uv=(3, 8, 5, 10))
    b.put(
        f,
        "stopper crown",
        (3.32, 8.28, 4.68, 9.72),
        -0.48,
        -0.34,
        uv=(3.12, 9.03, 3.92, 9.83),
    )


def barrel(d, ledger):
    for opened in (False, True):
        name = "barrel_open" if opened else "barrel"
        b = Carving(name)
        for f in HORIZ:
            coopers_side(b, f)
        mouth(b, opened)
        bay = b.frame("down", "foot", FULL, 1.0, 0, 0.58)
        b.put("down", "floor bedding", bay, 0.58)
        for v, V in ((1, 3.32), (3.66, 7.32), (7.66, 11.32), (11.66, 15)):
            b.put("down", "bottom boards", (1, v, 15, V), 0.28, 0.58, walls="tb")
        b.finish(d, ledger)
    states = {}
    for direction, rx, ry in (
        ("up", 0, 0),
        ("down", 180, 0),
        ("north", 90, 0),
        ("south", 90, 180),
        ("west", 90, 270),
        ("east", 90, 90),
    ):
        for opened in (True, False):
            model = "block/barrel_open" if opened else "block/barrel"
            states[f"facing={direction},open={str(opened).lower()}"] = {
                "model": model,
                "x": rx,
                "y": ry,
            }
    d[a + "blockstates/barrel.json"] = jsbytes({"variants": states})
    direct_item(d, "barrel")
