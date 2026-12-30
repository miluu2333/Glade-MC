"""Small joinery operations expressed in Minecraft's 0..16 face coordinates.

The default front UV is the original material slot. A cut returns to the same
piece of material at its edge. Only exposed planes are written to the model.
Numbers describe manufactured parts, not a luminance-to-height extrusion.
"""

from collections import Counter
import math

from blocks import Builder, pos, oppo
from returns import exposed
from models import DIRS, entry, box
from pbr import jsbytes

FULL = (0, 0, 16, 16)


def inset(uv, w):
    x, y, X, Y = uv
    return (x + w, y + w, X - w, Y - w)


def vector(a, b):
    return [s - t for s, t in zip(a, b)]


def side_axis(f, du, dv, sign=1):
    # Rotate the inward edge vector towards the viewer on all six faces.
    p = pos(f, 0, 0, 0)
    a = vector(pos(f, du, dv, 0), p)
    n = vector(pos(f, 0, 0, -sign), p)
    for i in range(3):
        v = a[i - 2] * n[i - 1] - a[i - 1] * n[i - 2]
        if v:
            return "xyz"[i], v
    raise ValueError("Failed to construct a tangent")


def orientation(f, du, dv):
    a = vector(pos(f, du, dv, 0), pos(f, 0, 0, 0))
    return ("west", "east", "down", "up", "north", "south")[
        next(i * 2 + int(v > 0) for i, v in enumerate(a) if v)
    ]


class Carving(Builder):
    def __init__(self, name, slots=None):
        if slots is None:
            super().__init__(name)
        else:
            self.name = name
            self.t = dict(slots)
            self.es = []
        self.parts = Counter()
        self.by_face = Counter()

    def texture(self, name):
        if name.startswith("#"):
            return name
        if name in self.t:
            return "#" + name
        ref = "m_" + name.replace("/", "_")
        self.t[ref] = "block/" + name
        return "#" + ref

    def put(
        self,
        f,
        role,
        rect,
        front,
        back=None,
        material=None,
        uv=None,
        *,
        walls="lrtb",
        cull=True,
        edge=None,
        rear=False,
    ):
        """One component. Smaller Z faces the observer. Negative Z projects."""
        u, v, U, V = rect
        if not (u < U and v < V):
            raise ValueError((role, rect))
        back = front if back is None else back
        if front > back + 1e-6:
            raise ValueError((role, front, back))
        p, q = pos(f, u, v, front), pos(f, U, V, back)
        lo = [round(min(a, b), 5) for a, b in zip(p, q)]
        hi = [round(max(a, b), 5) for a, b in zip(p, q)]
        tex = self.texture(material or f)
        slot = self.texture(edge) if edge else tex
        x, y, X, Y = uv or rect
        fa = {f: tex}
        coords = {f: [x, y, X, Y]}
        if back > front:
            if rear:
                fa[oppo[f]] = tex
                coords[oppo[f]] = [X, y, x, Y]
            h = min(0.46, (Y - y) * 0.42)
            w = min(0.46, (X - x) * 0.42)
            cuts = (
                ("l", -1, 0, [x, y, x + w, Y]),
                ("r", 1, 0, [X - w, y, X, Y]),
                ("t", 0, -1, [x, y, X, y + h]),
                ("b", 0, 1, [x, Y - h, X, Y]),
            )
            for letter, du, dv, sample in cuts:
                if letter in walls:
                    side = orientation(f, du, dv)
                    fa[side] = slot
                    coords[side] = sample if not edge else [2, 4, 13, 5]
        e = box(lo, hi, fa, list(fa), coords)
        for face in e["faces"].values():
            face["uv"] = [round(c, 5) for c in face["uv"]]
            if cull:
                face["cullface"] = f
        self.es.append(e)
        self.parts[role] += 1
        self.by_face[f] += len(fa)
        return e

    def frame(self, f, role, rect, w, z, back, material=None, outer=False, uv=None):
        x, y, X, Y = rect
        # The corner belongs to the horizontal rail. Keep its outside return
        # only when it is a freestanding rim, for example a book clasp.
        joins = (
            ((x, y, X, y + w), "b", "tlr"),
            ((x, Y - w, X, Y), "t", "blr"),
            ((x, y + w, x + w, Y - w), "r", "l"),
            ((X - w, y + w, X, Y - w), "l", "r"),
        )
        for q, inside, outside in joins:
            self.put(
                f,
                role,
                q,
                z,
                back,
                material,
                uv,
                walls=inside + (outside if outer else ""),
            )
        return inset(rect, w)

    def slope(self, f, role, rect, w, outer, angle=22.5, material=None, uv=None):
        """Cut a real face bevel. The four corner keys close the end grain."""
        x, y, X, Y = rect
        if angle not in (22.5, 45, -22.5, -45):
            raise ValueError(angle)
        run = w / math.cos(math.radians(angle))
        inner = round(outer - w * math.tan(math.radians(angle)), 5)
        edges = (
            ((x, y + w, x + run, Y - w), (x, y + w, x + w, Y - w), x, y, 1, 0),
            ((X - run, y + w, X, Y - w), (X - w, y + w, X, Y - w), X, y, -1, 0),
            ((x + w, y, X - w, y + run), (x + w, y, X - w, y + w), x, y, 0, 1),
            ((x + w, Y - run, X - w, Y), (x + w, Y - w, X - w, Y), x, Y, 0, -1),
        )
        for shape, coords, u, v, du, dv in edges:
            e = self.put(f, role, shape, outer, material=material, uv=uv or coords)
            axis, direction = side_axis(f, du, dv)
            e["rotation"] = {
                "axis": axis,
                "angle": direction * angle,
                "origin": list(pos(f, u, v, outer)),
            }
        for a, ws in ((x, "r"), (X - w, "l")):
            for b, vs in ((y, "b"), (Y - w, "t")):
                self.put(
                    f,
                    role,
                    (a, b, a + w, b + w),
                    min(outer, inner),
                    max(outer, inner),
                    material,
                    uv,
                    walls="lrtb" if inner < 0 else ws + vs,
                )
        return inset(rect, w), inner

    def support(self):
        """Back the shell at the far side, including its narrow corners.

        At a T junction a short edge can round one sample away from a long
        one. Each plane is an inward-facing lining on the opposite wall.
        Cull at its actual location, not its normal. For a row of abutting
        blocks it is the last block that has to retain the end wall.
        """
        for f in DIRS:
            face = self.put(f, "interior core", FULL, 15.99)
            face["faces"][f]["cullface"] = oppo[f]

    def finish(self, d, ledger, *, partial=False):
        self.es = exposed(self.es)
        if not partial:
            self.support()
        self.by_face = Counter(
            q.get("cullface", k) for e in self.es for k, q in e["faces"].items()
        )
        super().finish(d)
        ledger[self.name] = dict(
            components=dict(self.parts),
            quads=sum(self.by_face.values()),
            elements=len(self.es),
            face_quads=dict(self.by_face),
        )
        if partial:
            ledger[self.name]["partial"] = True


def direct_state(d, name, model=None):
    from local import a

    d[a + "blockstates/" + name + ".json"] = jsbytes(
        {"variants": {"": {"model": "block/" + (model or name)}}}
    )


def direct_item(d, name, model=None):
    d[entry("item/" + name)] = jsbytes({"parent": "block/" + (model or name)})


def sample(name):
    """Test fixture. No resource file or client is required to exercise the geometry."""
    return {**{f: "block/" + name for f in DIRS}, "particle": "block/" + name}
