"""Original, thin but solid objects. Keep the live map renderer and potion tint."""

from PIL import Image, ImageDraw

from local import ts
from models import box, entry, pose
from pbr import jsbytes, png

SAMPLES = {
    "quill": "927863 b49d81 decca8 f7edd0",
    "vane": "838a9c b2baca d7dfea f8f8f4",
    "brass": "84431d ad6522 e29b37 f7ce71",
    "iron": "435060 77899a b3c5d0 e7eef0",
    "leather": "502722 723525 964431 b36337",
    "cloth": "5f1721 9b2131 c13541 ed6151",
    "jade": "185450 247265 43a781 7cd79c",
    "timber": "774222 9c5f31 c89755 eabd71",
    "ink": "241e2c 3b3044 54465c 86275f",
}


def image(d, name, im):
    key = "item/grove/" + name
    d[ts + key + ".png"] = png(im)
    return key


def palette(d):
    for name, colours in SAMPLES.items():
        im = Image.new("RGB", (16, 16))
        for i, colour in enumerate(colours.split()):
            im.paste("#" + colour, (4 * i, 0, 4 * (i + 1), 16))
        image(d, name, im)
    for name, colours in (
        ("rag", ("#ede9e3", "#d9d5cf", "#fffef9", "#bbb8b9")),
        ("parchment", ("#e5ca91", "#c3a06e", "#fbe6ae", "#855938")),
    ):
        im = Image.new("RGB", (16, 16), colours[0])
        p = ImageDraw.Draw(im)
        p.rectangle((0, 0, 15, 15), outline=colours[1])
        p.line((1, 1, 14, 1), fill=colours[2])
        for x, y in ((12, 5), (3, 10), (4, 10), (6, 4), (11, 12), (9, 8), (12, 6)):
            p.point((x, y), fill=colours[1 if name == "parchment" else 2])
        if name == "parchment":
            p.line((5, 1, 5, 14), fill=colours[1])
            p.line((10, 1, 10, 14), fill=colours[2])
            p.line((2, 13, 4, 13), fill=colours[3])
        image(d, name, im)
        if name == "parchment":
            p.polygon([(1, 2), (7, 2), (6, 6), (3, 7), (1, 5)], fill="#769853")
            p.polygon([(12, 11), (14, 9), (14, 14), (7, 14), (9, 12)], fill="#b7a45d")
            p.line(
                [(11, 1), (11, 4), (8, 7), (8, 9), (4, 13), (4, 15)],
                fill="#518aa1",
                width=2,
            )
            p.line([(2, 9), (6, 9), (7, 8), (9, 8), (12, 5)], fill="#734936")
            p.line((10, 3, 13, 6), fill="#ab3725")
            p.line((10, 6, 13, 3), fill="#ab3725")
            image(d, "chart", im)
    image(d, "tint", Image.new("RGB", (16, 16), "#ffffff"))


def swatch(level):
    return [4 * level + 1, 1, 4 * level + 3, 15]


def piece(low, high, mat, level=2, rot=None, tint=None):
    return box(low, high, "#" + mat, uv=swatch(level), rot=rot, tint=tint)


def store(d, name, parts, gui, *, hand=False, slots=None):
    names = {f["texture"][1:] for p in parts for f in p["faces"].values()}
    textures = {n: slots[n] if slots is not None else "item/grove/" + n for n in sorted(names)}
    textures["particle"] = "#" + parts[0]["faces"]["south"]["texture"][1:]
    display = {
        "gui": gui,
        "fixed": pose((0, 180, 0), s=0.91),
        "ground": pose((5, 0, 0), (0, 2, 0), 0.56),
        "head": pose((0, 180, 0), (0, 12, 7)),
    }
    for side, sign in (("right", 1), ("left", -1)):
        display["thirdperson_" + side + "hand"] = (
            pose((0, -90 * sign, 15), (0, 4, 1), 0.85)
            if hand
            else pose((0, -24 * sign, 6), (0, 3, 0.7), 0.58)
        )
        display["firstperson_" + side + "hand"] = (
            pose((2, -45 * sign, -20), (1, 3, 1), 0.7)
            if hand
            else pose((3, -29 * sign, 10), (1.4, 3, 1.2), 0.63)
        )
    d[entry("item/" + name)] = jsbytes(
        {
            "ambientocclusion": False,
            "gui_light": "side",
            "textures": textures,
            "elements": parts,
            "display": display,
        }
    )


def papers(d):
    for name in ("paper", "map", "filled_map"):
        blank = name == "paper"
        sheet = "rag" if blank else "parchment"
        art = "chart" if name == "filled_map" else sheet
        parts = []
        if blank:
            parts.append(
                box(
                    (2.4, 0.95, 7.47),
                    (13.6, 14.35, 7.92),
                    "#rag",
                    uv=[0, 0, 16, 16],
                    rot={"axis": "y", "angle": 0, "origin": [8, 8, 8]},
                )
            )
            parts.append(
                box((2, 1.6, 7.92), (13.2, 15, 8.33), "#rag", uv=[0, 0, 16, 16])
            )
            parts.append(
                box((11, 12.9, 8.32), (13.2, 15, 8.68), "#rag", uv=[0, 0, 3.5, 3.5])
            )
        else:
            # Fold the outer thirds around the shared creases, keeping the UV continuous.
            for u, U, yaw, pivot in (
                (0, 5, 22.5, 5),
                (5, 11, 0, 5),
                (11, 16, 22.5, 11),
            ):
                t = (
                    {"origin": [pivot, 8, 8], "angle": yaw, "axis": "y"}
                    if yaw
                    else None
                )
                face = box(
                    [u - 0.05, 1.55, 7.72],
                    [U + 0.05, 14.45, 8.28],
                    "#" + sheet,
                    uv={k: [0, 3, 1, 11] for k in ("up", "down", "west", "east")},
                    rot=t,
                )
                face["faces"]["south"].update(texture="#" + art, uv=[u, 0, U, 16])
                face["faces"]["north"]["uv"] = [U, 0, u, 16]
                parts.append(face)
            if name == "filled_map":
                # Marker uses the game's map component colour. Active map contents stay live in hand.
                parts.append(
                    piece((7.4, 8.75, 8.27), (8.6, 10.8, 8.56), "tint", 2, tint=1)
                )
        store(
            d,
            name,
            parts,
            pose((24, -30, -27 if blank else -15), s=0.92 if blank else 0.87),
        )


def vane():
    parts = [
        piece((7.56, 0, 7.55), (8.44, 13.7, 8.45), "quill", 2),
        piece((7.8, 3, 8.41), (8.2, 14, 8.58), "quill", 3),
    ]
    for i, (left, right) in enumerate(
        (
            (1, 0),
            (2, 1),
            (2, 2),
            (3, 2),
            (3, 3),
            (1, 3),
            (3, 2),
            (3, 1),
            (2, 2),
            (2, 2),
            (1, 2),
            (1, 1),
            (0, 1),
        )
    ):
        for sign, width in ((-1, left), (1, right)):
            if not width:
                continue
            a, b = sorted((8 + 0.37 * sign, 8 + (0.39 + width) * sign))
            origin = [8, i + 3, 8]
            rot = {"origin": origin, "axis": "z", "angle": 22.5 * sign}
            parts.append(
                piece(
                    (a, i + 2.78, 7.73),
                    (b, i + 3.9, 8.23),
                    "vane",
                    (3 if sign < 0 else 2) - int(i in (0, 2, 5, 8)),
                    rot,
                )
            )
    return parts


def small_goods(d):
    palette(d)
    papers(d)
    store(d, "feather", vane(), pose((20, -27, -37), s=1.03), hand=True)
    for n in ("arrow", "spectral_arrow", "tipped_arrow"):
        metal = "brass" if n == "spectral_arrow" else "iron"
        parts = [piece((7.49, 0, 7.49), (8.51, 13.4, 8.51), "timber", 2)]
        for a in (0, 2):
            for sign in (-1, 1):
                for i, y in enumerate((0.35, 1.65, 2.95)):
                    low, high = [7.79, y, 7.79], [8.21, y + 1.3, 8.21]
                    low[a], high[a] = sorted(
                        (8 + sign * 0.46, 8 + sign * (2.1 - i * 0.43))
                    )
                    parts.append(piece(low, high, "vane", 3 - a // 2))
        for i, w in enumerate((1.84, 1.22, 0.6)):
            parts.append(
                piece(
                    [8 - w, 12.55 + i * 1.15, 8 - w],
                    [8 + w, 13.7 + i * 1.15, 8 + w],
                    "tint" if n == "tipped_arrow" else metal,
                    i + 1,
                    tint=0 if n == "tipped_arrow" else None,
                )
            )
        store(d, n, parts, pose((10, -22, -44), s=1.14), hand=True)
    for name, cover in (
        ("book", "leather"),
        ("writable_book", "leather"),
        ("written_book", "cloth"),
        ("enchanted_book", "ink"),
        ("knowledge_book", "jade"),
    ):
        parts = [piece((2.65, 1.5, 6.03), (4.02, 14.5, 9.97), cover, 1)]
        for z in (6.05, 9.22):
            parts.append(piece((3.95, 1.5, z), (13.35, 14.5, z + 0.73), cover))
        for i in range(4):
            z = 6.78 + i * 0.61
            parts.append(
                piece(
                    (4, 2, z),
                    (12.84 - 0.18 * (i % 2), 14, z + 0.61),
                    "parchment",
                    1 + i % 2,
                )
            )
        for y in (3, 12):
            parts.append(piece((2.57, y, 5.98), (4.05, y + 0.63, 10.04), "brass", 2))
        if name in ("written_book", "enchanted_book", "knowledge_book"):
            parts.append(piece((6, 7, 9.94), (11, 12, 10.24), "brass"))
            parts.append(piece((6.64, 7.64, 10.24), (10.36, 11.36, 10.49), cover, 0))
            parts.append(piece((8, 8.2, 10.49), (9, 10.8, 10.77), "brass", 3))
        if name == "writable_book":
            for part in vane():
                for k in ("from", "to"):
                    x, y, z = part[k]
                    part[k] = [
                        round(10.6 + (x - 8) * 0.62 + 0.29 * (y - 8), 3),
                        round(3 + y * 0.67, 3),
                        round(10.44 + (z - 8) * 0.67, 3),
                    ]
                if "rotation" in part:
                    part["rotation"]["origin"] = part["from"]
                parts.append(part)
        store(d, name, parts, pose((26, -32, -16), s=0.92))
    parts = [
        piece((3.3, 4.95, 7.53), (15.2, 11.05, 8.47), "parchment"),
        piece((2.38, 5.96, 7.53), (3.3, 10.04, 8.47), "parchment"),
        piece((0.3, 7.45, 7.3), (4.42, 8.55, 8.7), "iron"),
        piece((4.1, 7.05, 7.2), (5.44, 8.95, 8.8), "iron", 1),
    ]
    for u, y, U in ((7, 8.5, 12.6), (7, 6.8, 10.1)):
        parts.append(piece((u, y, 8.46), (U, y + 0.57, 8.55), "leather", 1))
    store(d, "name_tag", parts, pose((23, -19, 35), s=1.0))
