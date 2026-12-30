import itertools
import math
import random

from PIL import Image

from icons import col, mix, seed
from local import base, paths
from models import DIRS, box, deref, entry, resolve
from pbr import jsbytes, png

HORIZ = ("north", "south", "west", "east")
oppo = {"up": "down", "down": "up", "north": "south", "south": "north", "west": "east", "east": "west"}
hardware = {
    "iron_rim": "iron",
    "steel_dark": "slate",
    "brass_pin": "gold",
    "copper_ring": "copper",
    "oak_wood": "wood",
    "walnut_wood": "bark",
    "ivory": "bone",
    "diamond_inset": "diamond",
    "redstone_pin": "redstone",
    "obsidian_stripe": "obsidian",
    "brick_clay": "clay",
    "coal_dark": "coal",
    "birch_wood": "birch",
    "thread_fabric": "parchment",
    "cherry_wood": "mangrove",
}


def grain(d):
    for h, c in hardware.items():
        rng = random.Random(seed(h))
        im = Image.new("RGBA", (16, 16))
        px = im.load()
        for y in range(16):
            k = rng.uniform(-0.19, 0.19)
            for x in range(16):
                f = rng.uniform(0.02, 0.17)
                t = col(
                    c, 3 if h not in ("walnut_wood", "steel_dark", "coal_dark", "obsidian_stripe") else 2
                )
                if "wood" in h:
                    f = abs(k + 0.10 * math.sin(x / 4 + y) + rng.uniform(-0.04, 0.04))
                    shade = 1 if k < 0 else 4
                else:
                    shade = 2 if (x + y * 2) % 7 < 4 else 4
                px[x, y] = (*mix(t, col(c, shade), f), 255)
        d[base + "glade/" + h + ".png"] = png(im)


def pos(face, u, v, z):
    return {
        "north": (16 - u, 16 - v, z),
        "south": (u, 16 - v, 16 - z),
        "west": (z, 16 - v, u),
        "east": (16 - z, 16 - v, 16 - u),
        "up": (u, 16 - z, v),
        "down": (u, z, 16 - v),
    }[face]


def uvnorm(x, y):
    return round(x, 4), round(y, 4)


class Builder:
    def __init__(self, n, orient=False):
        self.name = n
        self.es = []
        self.t = {}
        m = resolve({}, "block/" + n)
        self.bm = m
        self.ref = td = m.get("textures", {})
        self.model = m
        if len(m.get("elements", [])) > 0:
            el = m["elements"][0]
            for f, fa in el["faces"].items():
                self.t[f] = deref(td, fa["texture"])
        for k in DIRS:
            if k not in self.t:
                self.t[k] = td.get(k, td.get("side", td.get("all", "block/" + n)))
        self.t["particle"] = deref(td, "#particle") if "particle" in td else self.t["north"]
        self.block = {k: "#" + k for k in DIRS}

    def body(self, cut=(), height=16, sideuv=None):
        b = box((0, 0, 0), (16, height, 16), self.block, [k for k in DIRS if k not in cut], cull=True)
        if height != 16 and "up" in b["faces"]:
            b["faces"]["up"].pop("cullface", None)
        if self.name.startswith("observer"):
            if "up" in b["faces"]:
                b["faces"]["up"]["uv"] = [0, 16, 16, 0]
            if "down" in b["faces"]:
                b["faces"]["down"]["uv"] = [0, 0, 16, 16]
        self.es.append(b)

    def hw(self, k):
        if not k:
            return None
        if k.startswith("#"):
            return k
        if k in DIRS:
            return "#" + k
        p = "glade_" + k.replace("/", "_")
        self.t[p] = "block/glade/" + k if k in hardware else "block/" + k
        return "#" + p

    def panel(self, f, u, v, U, V, z, back=0, tex=None, edge=None, uv=None, shade=True):
        p, q = pos(f, u, v, z), pos(f, U, V, back)
        lo = [round(min(x, y), 4) for x, y in zip(p, q)]
        hi = [round(max(x, y), 4) for x, y in zip(p, q)]
        if not tex:
            tex = f
        tt = self.hw(tex)
        ee = self.hw(edge) if edge else tt
        faces = [k for k in DIRS if k != oppo[f]] if back != z else [f]
        if z >= 0:
            ix = {"east": 0, "west": 0, "north": 2, "south": 2, "up": 1, "down": 1}
            faces = [
                k
                for k in faces
                if k == f or (hi[ix[k]] < 16 if k in ("east", "up", "south") else lo[ix[k]] > 0)
            ]
        uv0 = {f: uv if uv is not None else [u, v, U, V]}
        for k in faces:
            if k == f:
                continue
            uv0[k] = (
                [1, 1, 1 + max(0.75, min(U - u, 12)), 1 + max(0.75, min(V - v, 12))]
                if edge
                else [u, v, U, V]
            )
        t = {k: tt if k == f else ee for k in faces}
        self.es.append(box(lo, hi, t, faces, uv0, shade))

    def rim(self, f, u, v, U, V, width, z, c="steel_dark", depth=0):
        for q in (
            (u, v, U, v + width),
            (u, V - width, U, V),
            (u, v + width, u + width, V - width),
            (U - width, v + width, U, V - width),
        ):
            self.panel(f, *q, z, depth, c)

    def pin(self, f, x, y, c="brass_pin", rad=0.46, z=-0.91, back=0):
        self.panel(f, x - rad, y - rad, x + rad, y + rad, z, back, c, "steel_dark")

    def posts(self, f, top=0, bot=16, c=None, z=-0.28):
        for u in (0.2, 13.9):
            self.panel(f, u, top, u + 1.9, bot, z, 0, c, "walnut_wood")

    def recess(self, f, holes, c="steel_dark"):
        # Split around the openings, then map each patch to the texture coordinates of its exact place.
        yy = sorted(set([0, 16] + [t for r in holes for t in [r[1], r[3]]]))
        for lo, hi in itertools.pairwise(yy):
            active = sorted([r for r in holes if r[1] <= lo and r[3] >= hi])
            left = 0
            for x, y, X, Y, dep in active:
                if x > left:
                    self.panel(f, left, lo, x, hi, 0, max(q[-1] for q in holes), edge=c)
                self.panel(f, x, lo, X, hi, dep, dep)
                left = X
            if left < 16:
                self.panel(f, left, lo, 16, hi, 0, max(q[-1] for q in holes), edge=c)

    def finish(self, d):
        assert all(not t.startswith("#") for t in self.t.values()), (self.name, self.t)
        obj = {"parent": "block/block", "textures": self.t, "elements": self.es}
        d[entry("block/" + self.name)] = jsbytes(obj)


def furnace(d, n):
    b = Builder(n)
    f = "north"
    b.body([f])
    p = b.panel
    s = n.removesuffix("_on")
    if s == "furnace":
        b.recess(f, [(3, 4, 13, 7, 2.45), (3, 11, 13, 15, 1.30)])
        for y in (7, 15):
            p(f, 2.5, y, 13.5, y + 0.6, -0.52, 0, "iron_rim", "steel_dark")
        for x in (2.2, 13.8):
            b.pin(f, x, 9, "steel_dark", 0.37, -0.47)
        for x in (4.6, 7.8, 11):
            p(f, x, 13.75, x + 0.4, 15, -0.04, 1.5, "steel_dark")
    elif s == "blast_furnace":
        b.recess(f, [(4, 7, 12, 12, 1.55)])
        b.rim(f, 3.2, 6.1, 12.8, 12.9, 0.78, -0.7, "iron_rim")
        for x in (5.7, 7.7, 9.7):
            p(f, x, 6.84, x + 0.55, 12.2, -0.23, 0.38, "steel_dark", "iron_rim")
        for x in (2.5, 13.5):
            for y in (2.45, 13.5):
                b.pin(f, x, y, "iron_rim", 0.47, -0.43)
        p(f, 3.7, 4.2, 12.3, 4.98, -0.34, 0, "steel_dark")
    elif s == "smoker":
        b.recess(f, [(4, 4, 12, 8, 2.2), (3, 10, 13, 14, 1.7)], "walnut_wood")
        b.posts(f, 1, 15)
        b.rim(f, 3, 3, 13, 9, 0.9, -0.58, "steel_dark")
        p(f, 2.7, 9.95, 13.3, 10.5, -0.64, 0, "iron_rim")
        for x in (1.25, 14.75):
            for y in (2.1, 13.5):
                b.pin(f, x, y, "iron_rim", 0.44, -0.62)
        b.rim("up", 3.65, 3.65, 12.35, 12.35, 1, -0.44, "steel_dark")
    elif s in ("dispenser", "dropper"):
        if s == "dispenser":
            b.recess(f, [(6.1, 8, 10, 12, 2.55)])
        else:
            b.recess(f, [(5, 9, 11, 11, 1.9)])
        p(f, 2, 3, 14, 4, -0.5, 0, None, "steel_dark")
        for x in (4, 10):
            p(f, x, 5, x + 2, 7, -0.56, 0, None, "steel_dark")
        for x in (2, 14):
            b.pin(f, x, 13, "iron_rim", 0.51, -0.5)
    elif s == "observer":
        b.recess(f, [(3, 9, 6, 11, 1.23), (10, 9, 13, 11, 1.23)])
        p(f, 0, 5, 16, 7, -0.44, 0, None, "steel_dark")
        for x in (2, 9):
            p(f, x, 8, x + 5, 9, -0.62, 0, "steel_dark")
        b.rim("south", 5.55, 5.55, 10.45, 10.45, 0.6, -0.41, "steel_dark")
        p("south", 6.3, 6.3, 9.7, 9.7, -0.25, 0, None, "iron_rim")
    b.finish(d)


def table(d, n):
    b = Builder(n)
    b.body()
    p = b.panel
    for f in HORIZ:
        b.posts(f, 2.2, 15.9, z=-0.35)
        p(f, 0.05, 0.1, 15.95, 2.2, -0.54, 0, None, "walnut_wood")
        for x in (1.1, 14.9):
            b.pin(f, x, 1.2, "brass_pin" if n != "smithing_table" else "iron_rim", 0.36, -0.83, -0.45)
        if n == "crafting_table":
            if f in ("north", "west"):
                # A chisel and a saw. Their cutting edges project beyond the plank face.
                p(f, 2.9, 5.1, 4, 11.1, -0.88, 0, "walnut_wood")
                p(f, 2.15, 9.2, 5.05, 11.2, -1.25, 0, "iron_rim", "steel_dark")
                p(f, 3, 4, 4.05, 6.45, -1.09, 0, "oak_wood")
                b.pin(f, 3.5, 5.3, "brass_pin", 0.32, -1.21)
                p(f, 10.8, 3.15, 14.05, 6.05, -0.88, 0, "walnut_wood")
                p(f, 11.55, 3.85, 13.4, 5.15, -0.97, -0.83, "brass_pin")
                p(f, 11, 5.88, 14, 8.05, -1.06, 0, "iron_rim", "steel_dark")
                p(f, 12, 8, 14, 10.1, -1.06, 0, "iron_rim")
                p(f, 13, 10, 14, 13, -1.07, 0, "iron_rim")
                for y, x in [(7.4, 10.68), (8.8, 11.7), (9.8, 11.75), (11.1, 12.7)]:
                    p(f, x, y, x + 0.47, y + 0.56, -0.93, 0, "iron_rim")
            else:
                p(f, 3.15, 6.3, 4.9, 13, -0.79, 0, "oak_wood", "walnut_wood")
                p(f, 2.15, 5, 6.05, 7.2, -1.19, 0, "steel_dark", "iron_rim")
                p(f, 2.04, 5.02, 3.08, 7.19, -1.29, -0.85, "iron_rim")
                p(f, 10.8, 4, 12.2, 12, -0.88, 0, "iron_rim", "steel_dark")
                p(f, 10.35, 9.5, 12.65, 13, -1.08, 0, "walnut_wood")
                b.pin(f, 11.5, 11, "brass_pin", 0.35, -1.18)
        elif n == "smithing_table":
            if f in ("north", "south"):
                p(f, 3, 5, 4, 12, -0.82, 0, "iron_rim")
                p(f, 5, 5, 6, 12, -0.82, 0, "iron_rim")
                for x in (8, 13):
                    p(f, x, 6, x + 1, 9, -0.74, 0, "iron_rim")
                p(f, 9, 5, 13, 6, -0.74, 0, "iron_rim")
                p(f, 9, 9, 13, 10, -0.74, 0, "iron_rim")
                p(f, 10, 9.8, 12, 13, -0.83, 0, "iron_rim")
                b.pin(f, 11, 10, "copper_ring", 0.54, -1.07)
            else:
                p(f, 5, 4, 6, 13, -0.71, 0, "oak_wood")
                p(f, 3, 6, 8, 9, -1.22, 0, "iron_rim", "steel_dark")
        elif n == "fletching_table":
            p(f, 2, 6.99, 14, 8, -0.51, 0, None, "walnut_wood")
            for x in [3.2, 12.2]:
                p(f, x, 3, x + 0.61, 12, -0.8, 0, "oak_wood")
                p(f, x - 0.44, 3, x + 1.01, 5.45, -0.79, 0, "ivory")
                p(f, x - 0.4, 11, x + 1.1, 12.7, -0.85, 0, "steel_dark")
        elif n == "cartography_table":
            p(f, 2, 12.1, 14, 13, -0.54, 0, None, "walnut_wood")
            if f in ("north", "east"):
                p(f, 2.4, 5.05, 13.65, 10.57, -0.3, 0, None, "walnut_wood")
                p(f, 6, 6.4, 10, 7.05, -0.93, 0, "brass_pin")
    if n == "crafting_table":
        b.rim("up", 0.31, 0.31, 15.69, 15.69, 0.57, -0.33, "walnut_wood")
        for x in (1.48, 14.52):
            for y in (1.48, 14.52):
                b.pin("up", x, y, "brass_pin", 0.5, -0.33)
        for x in (5.89, 9.87):
            p("up", x, 2.4, x + 0.36, 13.6, -0.17, 0, "walnut_wood")
            p("up", 2.4, x, 13.6, x + 0.36, -0.22, 0, "walnut_wood")
    elif n == "smithing_table":
        b.rim("up", 0.35, 0.35, 15.65, 15.65, 0.7, -0.47, "steel_dark")
        for x in (1.6, 14.4):
            for y in (1.6, 14.4):
                b.pin("up", x, y, "iron_rim", 0.43, -0.31)
    elif n == "cartography_table":
        p("up", 8, 2, 15, 11, -0.2, 0, None, "ivory")
        p("up", 2, 2, 6, 6, -0.68, 0, None, "brass_pin")
        p("up", 8, 2, 8.63, 11, -0.52, 0, "ivory")
        p("up", 14.38, 2, 15, 11, -0.53, 0, "ivory")
    else:
        p("up", 0.5, 1, 15.5, 2, -0.36, 0, "birch_wood")
        p("up", 0.5, 14, 15.5, 15, -0.36, 0, "birch_wood")
    b.finish(d)


def cabinet(d, n):
    b = Builder(n)
    p = b.panel
    if "bookshelf" in n:
        b.body(HORIZ)
        rng = random.Random(seed(n))
        for f in HORIZ:
            for y, Y in [(0, 1.1), (7.12, 8.88), (14.92, 16)]:
                p(f, 0, y, 16, Y, 0, 1.25, None, "walnut_wood")
            for lo, hi in [(1.1, 7.12), (8.88, 14.92)]:
                p(f, 0, lo, 16, hi, 1.39, 1.39, None)
                for x in (0, 15.1):
                    p(f, x, lo, x + 0.9, hi, 0, 1.41, "oak_wood", "walnut_wood")
                x = 0.9
                while x < 15.08:
                    end = min(15.1, x + rng.choice([1.35, 1.75, 2.05, 2.75, 3.05]))
                    dep = rng.choice([0.19, 0.32, 0.54, 0.87])
                    top = lo + rng.choice([0.03, 0.18, 0.4, 0.58])
                    p(f, x + 0.045, top, end - 0.045, hi - 0.04, dep, 1.39, None, "walnut_wood")
                    x = end
            p(f, 0.12, 7.12, 15.88, 7.5, -0.31, 0, "oak_wood", "walnut_wood")
    elif n == "loom":
        f = "north"
        b.body([f])
        b.recess(f, [(1, 1, 15, 8, 1.5), (1, 11, 15, 14, 1.56)], "walnut_wood")
        for x in range(2, 15, 2):
            p(f, x - 0.36, 0.72, x + 0.32, 8.13, -0.23, 1, "thread_fabric", "oak_wood")
        p(f, 0.5, 8, 15.5, 9.08, -0.63, 0, "oak_wood", "walnut_wood")
        p(f, 1, 13.01, 15, 14, -0.36, 0.93, "walnut_wood")
        for x in (1.3, 14.7):
            b.pin(f, x, 8.55, "brass_pin", 0.39, -0.92)
        for x in range(2, 15, 2):
            p("up", x - 0.33, 0.16, x + 0.26, 15.2, -0.27, 0, "thread_fabric", "walnut_wood")
    elif n.startswith("beehive"):
        b.body(["north"])
        b.recess("north", [(6, 10, 10, 11, 2.1)], "walnut_wood")
        p("north", 5.28, 11, 10.72, 11.6, -1.1, 0, "oak_wood", "walnut_wood")
        for x in (1.5, 14.5):
            b.pin("north", x, 4.9, "walnut_wood", 0.45, -0.47)
        for f in HORIZ:
            for y in (3, 13):
                p(f, 0.1, y, 15.9, y + 0.72, -0.2, 0, None, "walnut_wood")
    elif n.startswith("barrel"):
        b.body(["up"] if n == "barrel_open" else [])
        if n.endswith("open"):
            b.recess("up", [(3, 3, 13, 13, 2.6)], "walnut_wood")
        else:
            b.rim("up", 1, 1, 15, 15, 0.87, -0.36, "walnut_wood")
            p("up", 3, 9, 5, 11, -0.69, 0, "steel_dark")
            b.pin("up", 4, 10, "iron_rim", 0.54, -0.96, -0.64)
        for f in HORIZ:
            for y in (3, 11):
                p(f, 0.03, y, 15.97, y + 2, -0.31, 0, None, "steel_dark")
                for x in (2.8, 13.2):
                    b.pin(f, x, y + 0.87, "iron_rim", 0.37, -0.53, -0.3)
    elif n in ("jukebox", "note_block"):
        if n == "jukebox":
            b.body(["up"])
            b.recess("up", [(7, 3, 9, 13, 2.35)], "coal_dark")
            b.rim("up", 5.93, 1.98, 10.05, 14.05, 0.63, -0.21, "walnut_wood")
            b.pin("up", 12.65, 12.54, "redstone_pin", 0.62, -0.49)
        else:
            b.body()
        for f in HORIZ:
            b.rim(f, 0.06, 0.08, 15.94, 15.92, 0.83, -0.38, "walnut_wood")
            if n == "jukebox":
                b.rim(f, 3.2, 3.2, 12.8, 12.8, 0.46, -0.25, "walnut_wood")
                for x in (1.7, 14.3):
                    for y in (1.7, 14.3):
                        b.pin(f, x, y, "brass_pin", 0.39, -0.49)
            else:
                for x, y in ((2, 2), (14, 14)):
                    b.pin(f, x, y, "copper_ring", 0.55, -0.44)
    elif n == "enchanting_table":
        b.body(height=12)
        for f in HORIZ:
            for x in (0, 12):
                p(f, x, 4, x + 4, 7, -0.33, 0, None, "diamond_inset")
            p(f, 4, 4, 12, 6, -0.21, 0, None, "cherry_wood")
            b.pin(f, 8, 6.38, "brass_pin", 0.6, -0.53)
            p(f, 0.06, 14.9, 15.94, 15.8, -0.18, 0, "obsidian_stripe")
        for x, y in itertools.product((0, 12), repeat=2):
            p("up", x, y, x + 4, y + 4, 3.51, 4, None, "diamond_inset")
            p("up", x + 0.9, y + 0.86, x + 3.1, y + 3.14, 3.23, 3.52, "diamond_inset")
    elif n == "stonecutter":
        b.body(height=9)
        b.t["saw"] = b.ref["saw"]
        b.es.append(
            box(
                (1, 9, 7.78),
                (15, 16, 8.22),
                "#saw",
                ["north", "south"],
                {"north": [1, 9, 15, 16], "south": [15, 9, 1, 16]},
                shade=False,
            )
        )
        # The saw sprite covers its faces. A stepped steel spine and teeth give it an edge-on profile.
        for x, y, end in ((1.2, 9, 11), (2, 11, 13), (3.4, 13, 14), (5, 14, 15)):
            b.es.append(box([x, y, 7.82], [16 - x, end, 8.18], b.hw("steel_dark")))
        for x, y in ((1.5, 11), (3, 13), (4.5, 14), (6.5, 15)):
            for left in (x, 15 - x):
                b.es.append(box([left, y - 0.12, 7.75], [left + 1, y + 0.68, 8.25], b.hw("iron_rim")))
        for x in (0.2, 13.8):
            for z in (0.2, 13.8):
                p("up", x, z, x + 2, z + 2, 6.62, 7, "walnut_wood")
        for z in (6.23, 8.59):
            p("up", 0.5, z, 15.5, z + 1.2, 6.64, 7, "iron_rim", "steel_dark")
        for f in HORIZ:
            p(f, 0.2, 9.15, 15.8, 10.8, -0.37, 0, None, "walnut_wood")
            for x in (1.56, 14.44):
                b.pin(f, x, 10.01, "iron_rim", 0.44, -0.64)
    elif n == "redstone_lamp" or n == "redstone_lamp_on":
        b.body()
        for f in HORIZ + ("up",):
            b.rim(f, 0.12, 0.12, 15.88, 15.88, 0.66, -0.18, "walnut_wood")
            for x, y in ((8, 1.36), (8, 14.64), (1.36, 8), (14.64, 8)):
                b.pin(f, x, y, "copper_ring", 0.52, -0.39)
    else:
        raise ValueError(n)
    b.finish(d)


def build_blocks(d):
    grain(d)
    names = []
    fns = ["furnace", "blast_furnace", "smoker", "observer"]
    for n in fns + [n + "_on" for n in fns] + ["dispenser", "dropper"]:
        furnace(d, n)
        names.append(n)
    for n in ["crafting_table", "smithing_table", "fletching_table", "cartography_table"]:
        table(d, n)
        names.append(n)
    for n in (
        ["bookshelf"]
        + [
            "bookshelf/bookshelf" + str(i)
            for i in range(1, 8)
            if entry("block/bookshelf/bookshelf" + str(i)) in paths
        ]
        + [
            "loom",
            "beehive",
            "beehive_honey",
            "barrel",
            "barrel_open",
            "jukebox",
            "note_block",
            "enchanting_table",
            "stonecutter",
            "redstone_lamp",
            "redstone_lamp_on",
        ]
    ):
        cabinet(d, n)
        names.append(n)
    return {"block/" + k for k in names}
