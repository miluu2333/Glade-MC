"""Freestanding brewing equipment. All item slots and fill states are native."""

from carving import Carving
from local import a
from models import DIRS, box
from pbr import jsbytes


SOCKETS = ((13.04, 8), (4, 4), (4, 12))
RACK = "brewing_stand"
BOTTLES = tuple(RACK + "_bottle" + str(i) for i in range(3))


def piece(b, role, lo, hi, mat, faces=DIRS, *, uv=None, rot=None, tint=None):
    def tex(k):
        return k if k.startswith("#") else b.texture("carving/" + k)

    t = {k: tex(v) for k, v in mat.items()} if isinstance(mat, dict) else tex(mat)
    lo, hi = ([round(value, 5) for value in point] for point in (lo, hi))
    if not uv:
        x, y, z = lo
        X, Y, Z = hi
        uv = {
            "up": (x, z, X, Z),
            "down": (x, 16 - Z, X, 16 - z),
            "north": (16 - X, 16 - Y, 16 - x, 16 - y),
            "south": (x, 16 - Y, X, 16 - y),
            "west": (z, 16 - Y, Z, 16 - y),
            "east": (16 - Z, 16 - Y, 16 - z, 16 - y),
        }
        uv = {k: [round(q, 5) for q in row] for k, row in uv.items()}
    e = box(lo, hi, t, faces, uv, rot=rot, tint=tint)
    b.es.append(e)
    b.parts[role] += 1
    return e


def billet(b, role, x, z, y, Y, rx, rz, mat, **kwargs):
    return piece(b, role, (x - rx, y, z - rz), (x + rx, Y, z + rz), mat, **kwargs)


def ring(b, role, x, z, y, Y, r, t, mat, *, edge=None):
    # Four mitred rails make an actual opening. Suppress internal end faces.
    for s in (-1, 1):
        out, inside = ("north", "south") if s < 0 else ("south", "north")
        skin = {k: mat for k in DIRS}
        skin[inside] = edge or mat
        billet(b, role, x, z + s * (r - t / 2), y, Y, r, t / 2, skin)
        out, inside = ("west", "east") if s < 0 else ("east", "west")
        skin = {k: mat for k in ("up", "down", out, inside)}
        skin[inside] = edge or mat
        billet(
            b, role, x + s * (r - t / 2), z, y, Y, t / 2, r - t, skin, faces=tuple(skin)
        )


def bottle(d, ledger, index):
    name = BOTTLES[index]
    x, z = SOCKETS[index]
    b = Carving(name, {"particle": "block/carving/bottle_edge"})

    # A glass foot and the shoulder contain the liquid. Air separates the four
    # clear struts; opaque cutout renderers therefore retain a visible gap.
    def band(role, y, Y, r, mat):
        billet(b, role, x, z, y, Y, r, r, mat)

    band("glass foot", 2.35, 2.66, 1.47, "bottle_edge")
    band("lower curve", 2.66, 3.03, 1.98, "bottle_shine")
    band("potion", 3.03, 5.37, 1.52, "tincture")
    band("meniscus", 5.37, 5.68, 1.54, "meniscus")
    for sx in (-1, 1):
        for sz in (-1, 1):
            billet(
                b,
                "glass silhouette",
                x + sx * 1.78,
                z + sz * 1.78,
                3.03,
                6.27,
                0.20,
                0.20,
                "bottle_shine" if sx == sz else "float_glass",
            )
    ring(b, "glass shoulder", x, z, 6.27, 6.64, 1.98, 0.82, "float_glass")
    ring(b, "glass bevel", x, z, 6.64, 7.02, 1.29, 0.56, "bottle_shine")
    ring(b, "hollow neck", x, z, 7.02, 9.32, 0.77, 0.23, "bottle_edge")
    band("neck finish", 9.32, 9.74, 1.03, "bottle_shine")
    band("cork", 9.74, 10.38, 0.84, "ochre")
    b.finish(d, ledger, partial=True)


def brewing(d, ledger):
    slots = {"base": "block/brewing_stand_base", "particle": "block/brewing_stand_base"}
    b = Carving(RACK, slots)
    billet(b, "stand foot", 8, 8, 0, 1.86, 1.26, 1.26, "#base")
    billet(b, "iron boss", 8, 8, 1.86, 2.65, 1.47, 1.47, "blued_steel")
    billet(b, "blaze core", 8, 8, 2.65, 15.12, 0.76, 0.76, "blaze")
    for y in (3.18, 8.53, 13.68):
        billet(b, "shaft collar", 8, 8, y, y + 0.66, 1.04, 1.04, "tool_brass")
    billet(b, "head", 8, 8, 15.12, 15.76, 0.88, 0.88, "tool_iron")
    for index, (x, z) in enumerate(SOCKETS):
        billet(b, "stone pad", x, z, 0, 1.6, 2.71, 2.71, "#base")
        billet(b, "raised pad", x, z, 1.6, 2.14, 2.44, 2.44, "#base")
        billet(b, "socket", x, z, 2.14, 2.35, 2.06, 2.06, "cast_wall")
        if index == 0:
            piece(b, "fork", (8.76, 11.02, 7.69), (12.36, 11.53, 8.31), "blued_steel")
        else:
            piece(
                b,
                "fork",
                (3.28, 11.02, 7.69),
                (7.04, 11.53, 8.31),
                "blued_steel",
                rot={
                    "axis": "y",
                    "angle": -45 if index == 1 else 45,
                    "origin": [8, 8, 8],
                },
            )
        # Suspend each neck ring from an iron drop. The cork clears the
        # bridge whether that socket is occupied or not.
        dx, dz = ((-1.05, 0), (0.99, 0.99), (0.99, -0.99))[index]
        billet(b, "drop", x + dx, z + dz, 9.12, 11.02, 0.255, 0.255, "blued_steel")
        billet(b, "fork tip", x + dx, z + dz, 11.53, 11.87, 0.27, 0.27, "tool_brass")
        ring(b, "clamp", x, z, 8.58, 9.12, 1.18, 0.32, "tool_brass")
        bottle(d, ledger, index)
    b.finish(d, ledger, partial=True)
    parts = [{"apply": {"model": "block/" + RACK}}]
    for j, slot in enumerate(BOTTLES):
        parts.append(
            {
                "when": {"has_bottle_" + str(j): "true"},
                "apply": {"model": "block/" + slot},
            }
        )
    d[a + "blockstates/" + RACK + ".json"] = jsbytes({"multipart": parts})


VESSELS = {
    "cauldron": ("",),
    "water_cauldron": ("_level1", "_level2", "_full"),
    "powder_snow_cauldron": ("_level1", "_level2", "_full"),
    "lava_cauldron": ("",),
}
FILL = {
    "water_cauldron": "water_still",
    "powder_snow_cauldron": "powder_snow",
    "lava_cauldron": "lava_still",
}


def kettle(b):
    # Four broad feet and a stepped cast bowl. The inside stays at 2..14
    # across the opening, keeping every contents model at its native level.
    for x in (2.65, 13.35):
        for z in (2.65, 13.35):
            billet(b, "cast foot", x, z, 0, 1.14, 1.78, 1.78, "cast_rim")
            billet(b, "leg", x, z, 1.14, 3.16, 1.48, 1.48, "#wall")
    billet(
        b,
        "floor",
        8,
        8,
        3.16,
        4,
        7.17,
        7.17,
        {k: "#inside" if k == "up" else "#wall" for k in DIRS},
    )
    ring(b, "lower casting", 8, 8, 4, 4.86, 7.34, 1.34, "cast_wall", edge="#inside")
    ring(b, "cast belly", 8, 8, 4.86, 13.03, 7.46, 1.46, "#wall", edge="#inside")
    ring(b, "lip rebate", 8, 8, 13.03, 13.34, 7.40, 1.40, "blued_steel", edge="#inside")
    ring(b, "lip bead", 8, 8, 13.34, 13.73, 7.57, 1.57, "worn_cast", edge="#inside")
    ring(b, "under lip", 8, 8, 13.73, 14.64, 7.72, 1.72, "cast_wall", edge="#inside")
    ring(b, "rolled edge", 8, 8, 14.64, 15.72, 8, 2, "cast_rim", edge="#inside")
    ring(b, "rim crest", 8, 8, 15.72, 16, 7.81, 1.81, "#top", edge="#inside")
    # The native rim texture is hollow in its centre. Project it only on
    # the four horizontal edges, never onto a vertical side.
    for e in b.es[-4:]:
        for face, data in e["faces"].items():
            if face != "up" and data["texture"] == "#top":
                data["texture"] = b.texture("carving/cast_rim")
    for f in ("west", "east"):

        def part(role, rect, z, Z, mat):
            b.put(f, role, rect, z, Z, "carving/" + mat, cull=False, rear=Z < 0.54)

        for x in (5.1, 10.9):
            part("handle lug", (x - 0.7, 3.2, x + 0.7, 5.08), 0.22, 0.54, "blued_steel")
            part(
                "handle pivot",
                (x - 0.34, 3.75, x + 0.34, 4.57),
                0.05,
                0.22,
                "tool_iron",
            )
            part("bail", (x - 0.36, 4.84, x + 0.36, 7.31), 0.025, 0.195, "cast_rim")
        part("handle grip", (4.74, 7.31, 11.26, 8.13), 0.015, 0.23, "tool_iron")


def sight_glass(b, kind, level):
    """An inset three-window gauge. Read only the vanilla contents state."""
    colour = {
        "water_cauldron": "gauge_water",
        "powder_snow_cauldron": "gauge_ice",
        "lava_cauldron": "gauge_lava",
    }.get(kind)
    for f in ("north", "south"):

        def cast(name, rect, front, rear, stock):
            b.put(f, name, rect, front, rear, "carving/" + stock, cull=False)

        cast("gauge bed", (5.87, 3.55, 10.13, 11.78), 0.33, 0.54, "blued_steel")
        for x in (5.65, 9.91):
            cast("gauge stanchion", (x, 3.48, x + 0.44, 11.80), 0.07, 0.50, "tool_iron")
        for j in range(4):
            y = 11.31 - 2.57 * j
            cast("gauge retainer", (5.48, y, 10.52, y + 0.48), 0.016, 0.31, "rim_iron")
            if j == 3:
                continue
            lit = j < level
            cast(
                "gauge contents" if lit else "gauge void",
                (6.22, y - 1.94, 9.78, y - 0.16),
                0.18,
                0.33,
                colour if lit else "slag",
            )
            if lit:
                cast(
                    "gauge highlight",
                    (6.38, y - 1.91, 6.75, y - 0.55),
                    0.135,
                    0.18,
                    "flax" if kind == "lava_cauldron" else "float_glass",
                )


def cauldrons(d, ledger):
    for key, suffixes in VESSELS.items():
        states = {}
        for i, suffix in enumerate(suffixes):
            name = key + suffix
            slots = {
                "wall": "block/cauldron_side",
                "inside": "block/cauldron_inner",
                "top": "block/cauldron_top",
                "particle": "block/cauldron_side",
            }
            if key in FILL:
                slots["content"] = "block/" + FILL[key]
            b = Carving(name, slots)
            kettle(b)
            sight_glass(b, key, i + 1 if suffix else 3 if key == "lava_cauldron" else 0)
            if key in FILL:
                h = (9, 12, 15)[i] if suffix else 15
                piece(
                    b,
                    "contents",
                    (2, h, 2),
                    (14, h, 14),
                    "#content",
                    faces=("up",),
                    tint=0 if key == "water_cauldron" else None,
                )
            b.finish(d, ledger, partial=True)
            states["level=" + str(i + 1) if suffix else ""] = {"model": "block/" + name}
        d[a + "blockstates/" + key + ".json"] = jsbytes({"variants": states})


def apothecary(d, ledger):
    brewing(d, ledger)
    cauldrons(d, ledger)
