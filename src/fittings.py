"""Joinery for the single-pack line and shared lantern hardware.
Door panels reference the installed game's faces. Only their structural rails,
backings, setbacks, cut-through reveals and hardware are generated here.
"""

from PIL import Image
import local
from local import base
from models import box
from pbr import png
from woodland import block, state

WOODS = "oak spruce birch jungle acacia dark_oak mangrove cherry bamboo crimson warped".split()
METALS = "iron copper exposed_copper weathered_copper oxidized_copper".split()
FRAMES = WOODS + METALS
UV = [0, 0, 16, 16]


def fittings(d):
    for kind, cold in (("lantern", False), ("soul_lantern", True)):
        light = "tending/" + kind + "_glass"
        # Warm glass and blue soul glass share a silhouette, not an emission colour.
        palette = (
            "176479 25a4ad 50d9d3 8ef6e2 d6fff1"
            if cold
            else "b64817 e0781a ffac2f ffd363 fff5b0"
        ).split()
        face = Image.new("RGB", (16, 16))
        spec = Image.new("RGBA", face.size)
        for y in range(16):
            for x in range(16):
                s = round(4 - (abs(x - 7.5) * 0.25 + abs(y - 8) * 0.22))
                if y < 4 and x in (2, 3):
                    s += 1
                i = min(4, max(0, s))
                face.putpixel((x, y), tuple(bytes.fromhex(palette[i])))
                spec.putpixel((x, y), (157, 11, 0, 54 + 38 * i))
        for suffix, im in (
            ("", face),
            ("_s", spec),
            ("_n", Image.new("RGBA", face.size, (128, 128, 255, 251))),
        ):
            d[base + light + suffix + ".png"] = png(im)
        for hung in (False, True):
            parts = []

            def add(x, y, z, X, Y, Z, slot="iron", cross=False):
                xyz = [x, y + hung, z]
                end = [X, Y + hung, Z]
                if cross:
                    xyz.reverse()
                    end.reverse()
                parts.append(box(xyz, end, "#" + slot, uv=UV))

            add(4.95, 0, 4.95, 11.05, 0.91, 11.05)
            add(5.30, 0.91, 5.30, 10.70, 1.37, 10.70, "lip")
            add(5.58, 1.37, 5.58, 10.42, 6.28, 10.42, "lamp")
            for x in (5.06, 10.33):
                for z in (5.06, 10.33):
                    add(x, 1.37, z, x + 0.61, 6.28, z + 0.61)
            add(4.85, 6.28, 4.85, 11.15, 7.14, 11.15)
            add(5.42, 7.14, 5.42, 10.58, 8, 10.58, "lip")
            add(6.35, 8, 6.35, 9.65, 8.84, 9.65)
            # Two real loops. The last one reaches the lower link of the block above.
            for i, (y, Y) in enumerate(
                ((8.84, 11.13), (10.18, 15.0)) if hung else ((8.84, 11.18),)
            ):
                if i:
                    add(6.59, y, 7.67, 9.41, y + 0.55, 8.33, cross=True)
                for x in (6.59, 8.81):
                    add(x, y + 0.55 * i, 7.67, x + 0.60, Y - 0.61, 8.33, cross=i == 1)
                add(6.59, Y - 0.61, 7.67, 9.41, Y, 8.33, cross=i == 1)
            name = kind + ("_hanging" if hung else "")
            block(
                d,
                name,
                {
                    "iron": "block/carving/hoop_iron",
                    "lip": "block/carving/" + ("rim_iron" if cold else "burnished"),
                    "particle": "block/" + kind,
                    "lamp": "block/" + light,
                },
                parts,
            )
        state(
            d,
            kind,
            {
                f"hanging={v}": {"model": "block/" + kind + suffix}
                for v, suffix in (("false", ""), ("true", "_hanging"))
            },
        )
    lightning(d)


def lightning(d):
    for active in (False, True):
        key = "lightning_rod" + ("_on" if active else "")
        pieces = []
        for y, Y, r, tex in (
            (0, 0.96, 3.02, "#rim"),
            (0.96, 2, 2.42, "#copper"),
            (2, 11.45, 1, "#copper"),
            (11.45, 12.34, 1.56, "#rim"),
            (12.34, 15.19, 2.06, "#end"),
            (15.19, 16, 1.52, "#copper"),
        ):
            # The idle cap occupies only the upper-left 4 x 4 texels.
            uv = [0, 0, 4, 4] if tex == "#end" else [3, 4, 8, 12]
            pieces.append(box([8 - r, y, 8 - r], [8 + r, Y, 8 + r], tex, uv=uv))
        block(
            d,
            key,
            {
                "particle": "block/copper_block",
                "rim": "block/carving/tool_brass",
                "copper": "block/copper_block",
                "end": "block/" + key,
            },
            pieces,
            ao=True,
        )


def panels(d):
    """Independent line. Let the four installed model packs own doors in Stack."""
    for kind in FRAMES:
        for side in ("bottom", "top"):
            for hand in ("left", "right"):
                for opened in (False, True):
                    key = (
                        kind
                        + "_door_"
                        + side
                        + "_"
                        + hand
                        + ("_open" if opened else "")
                    )
                    door(d, key, kind, side, flip=(hand == "right") != opened)
        for side in ("bottom", "top", "open"):
            door(d, kind + "_trapdoor_" + side, kind, side, trap=True)
        pivots(d, kind, kind)
        if "copper" in kind:
            pivots(d, "waxed_" + kind, kind)


def pivots(d, name, kind):
    """Own the entire binding so lower packs cannot redirect the hardware.

    Even a symmetric hatch has directional hinges. Keep the upper hinge at
    the ceiling, and spin a closed hatch around the same axis as an open one.
    """
    doors, hatches = {}, {}
    for i, direction in enumerate(("north", "east", "south", "west")):
        for opened in (False, True):
            value = str(opened).lower()
            for high in (False, True):
                half = "upper" if high else "lower"
                panel = "top" if high else "bottom"
                for hand, arc in (("left", 1), ("right", -1)):
                    flags = f"facing={direction},half={half},hinge={hand},open={value}"
                    source = f"block/{kind}_door_{panel}_{hand}" + (
                        "_open" if opened else ""
                    )
                    doors[flags] = {
                        "model": source,
                        "y": 90 * ((i - 1 + arc * opened) % 4),
                    }
                flags = f"facing={direction},half={panel},open={value}"
                invert = opened and high
                hatches[flags] = {
                    "model": f"block/{kind}_trapdoor_" + ("open" if opened else panel),
                    "x": 180 * invert,
                    "y": 90 * ((i + 2 * invert) % 4),
                }
    state(d, name + "_door", doors)
    state(d, name + "_trapdoor", hatches)


def reveals(fields, clear):
    """Join the two skins at real openings and at the shoulders of a recess.

    A window that cuts across a stile must not leave a strip of timber hanging
    in the air. Trace only changes in occupied depth, merging successive runs.
    """
    u = sorted(set(range(17)) | {k[i] for k in fields for i in (0, 2)})
    v = sorted(set(range(17)) | {k[i] for k in fields for i in (1, 3)})

    def depth(x, y):
        if (int(x), int(y)) in clear:
            return None
        return next((p, q) for a, b, A, B, p, q in fields if a <= x < A and b <= y < B)

    def sides(before, after):
        if before == after:
            return ()
        if after is None or before is None:
            return ((before is not None, *(before or after)),)
        return tuple(
            (positive, min(p, q), max(p, q))
            for positive, p, q in (
                (before[0] < after[0], before[0], after[0]),
                (before[1] > after[1], before[1], after[1]),
            )
            if p != q
        )

    for axis, (parallel, span) in enumerate(((u, v), (v, u))):
        for cut in parallel:
            runs = {}
            for j, begin in enumerate(span):
                here = ()
                if j + 1 < len(span):
                    mid = (begin + span[j + 1]) / 2

                    def lookup(t):
                        if not 0 <= t < 16:
                            return None
                        return depth(mid, t) if axis else depth(t, mid)

                    here = sides(lookup(cut - 0.001), lookup(cut + 0.001))
                for band in tuple(runs):
                    if band not in here:
                        first = runs.pop(band)
                        bounds = (
                            (first, cut, begin, cut)
                            if axis
                            else (cut, first, cut, begin)
                        )
                        yield axis, *band, bounds
                for band in here:
                    runs.setdefault(band, begin)


def door(d, key, kind, side, flip=False, trap=False):
    texture = kind + ("_trapdoor" if trap else "_door_" + side)
    edge = (
        kind + "_planks"
        if kind in WOODS
        else (
            "iron_block"
            if kind == "iron"
            else ("copper_block" if kind == "copper" else kind)
        )
    )
    slot = {
        "particle": "block/" + texture,
        "panel": "block/" + texture,
        "cut": "block/" + edge,
        "hinge": "block/carving/hoop_iron",
        "latch": "block/carving/" + ("rim_iron" if kind in METALS else "burnished"),
    }
    parts, fields = [], []

    # Local panel coordinates are measured left-to-right, top-to-bottom and
    # through the thickness. The same stock can swing open without flipping its latch.
    def rect(u, v, U, V, p, q, colour="panel", normal=None):
        left, right = (16 - U, 16 - u) if flip else (u, U)
        face = [u, v, U, V]
        back = [U, v, u, V]
        if flip:
            face, back = back, face
        if not trap:
            lo, hi = [p, 16 - V, left], [q, 16 - v, right]
            pair = ("west", "east")
        elif side == "open":
            lo, hi = [16 - right, 16 - V, 13 + p], [16 - left, 16 - v, 13 + q]
            pair = ("north", "south")
        else:
            h = 13 if side == "top" else 0
            lo, hi = [left, h + p, v], [right, h + q, V]
            pair = ("up", "down")
            back = [face[0], V, face[2], v]
        if normal:
            uv = [1, 0, 1 + q - p, max(U - u, V - v)]
            if normal in ("up", "down") and not trap:
                uv = [0, 1, U - u, 1 + q - p]
            parts.append(box(lo, hi, "#cut", [normal], uv))
            return
        if colour != "panel":
            parts.append(box(lo, hi, "#" + colour, uv=UV))
            return
        fields.append((u, v, U, V, p, q))
        parts.append(box(lo, hi, "#panel", pair, {pair[0]: face, pair[1]: back}))

    # A closed perimeter, with an unbroken mortise across the two halves.
    rail = 2 if kind in ("bamboo", "cherry", "acacia") else 2.5
    lo = rail if trap or side == "top" else 0
    hi = 16 - rail if trap or side == "bottom" else 16
    rect(0, 0, rail, 16, 0, 3)
    rect(16 - rail, 0, 16, 16, 0, 3)
    if lo:
        rect(rail, 0, 16 - rail, lo, 0, 3)
    if hi < 16:
        rect(rail, hi, 16 - rail, 16, 0, 3)
    # Recess the fields. Through windows retain their native transparency.
    if (
        not trap
        and side == "bottom"
        and kind in ("oak", "iron", "birch", "dark_oak", "spruce", "mangrove")
    ):
        rect(rail, lo, 16 - rail, 5.7, 0.48, 2.52)
        rect(rail, 5.7, 16 - rail, 7.3, 0.13, 2.87)
        rect(rail, 7.3, 16 - rail, hi, 0.48, 2.52)
    else:
        rect(rail, lo, 16 - rail, hi, 0.44, 2.56)

    # Use the alpha channel only to detect the sides of apertures. A vertical
    # return spans each contiguous run. No base image bytes enter the pack.
    source = local.img(base + texture + ".png")
    clear = {
        (x, y) for x in range(16) for y in range(16) if source.getpixel((x, y))[3] < 128
    }
    if not trap:
        directions = (
            ("south", "north") if flip else ("north", "south"),
            ("up", "down"),
        )
    elif side == "open":
        directions = (("east", "west"), ("up", "down"))
    else:
        directions = (("west", "east"), ("north", "south"))
    for axis, positive, p, q, bounds in reveals(fields, clear):
        rect(*bounds, p, q, normal=directions[axis][positive])
    if trap:
        for u in (1.48, 11.72):
            rect(u, 14.08, u + 2.8, 15.18, -0.16, 0, "hinge")
            rect(u, 14.08, u + 2.8, 15.18, 3, 3.16, "hinge")
    else:
        y = 11.5 if side == "bottom" else 2.74
        for p, q in ((-0.22, 0), (3, 3.22)):
            rect(0.14, y, 1.62, y + 1.45, p, q, "hinge")
        if side == "bottom":
            for p, q in ((-0.22, 0), (3, 3.22)):
                rect(13.78, 0.31, 15.46, 2.62, p, q, "hinge")
            for p, q in ((-0.81, -0.22), (3.22, 3.81)):
                rect(12.54, 0.93, 14.93, 1.76, p, q, "latch")
    block(d, key, slot, parts, ao=True)
