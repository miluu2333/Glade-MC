"""Checks against emitted JSON, not just the model-building inputs."""

from collections import defaultdict
import math

import numpy as np

from blocks import pos
from models import DIRS

CORNERS = (
    np.asarray(
        [
            [pos(f, u, v, 0) for u, v in ((0, 0), (16, 0), (16, 16), (0, 16))]
            for f in DIRS
        ],
        float,
    )
    / 16
)
NORMAL = np.asarray([np.subtract(pos(f, 0, 0, 0), pos(f, 0, 0, 1)) for f in DIRS])


def quads(model):
    """Actual projected bounds after the Java model's rotation around its pivot."""
    for i, e in enumerate(model["elements"]):
        lo = np.asarray(e["from"])
        hi = np.asarray(e["to"])
        if (hi < lo).any():
            raise ValueError((i, lo, hi))
        rot = e.get("rotation")
        if rot:
            angle = math.radians(rot["angle"])
            c, s = math.cos(angle), math.sin(angle)
            a = "xyz".index(rot["axis"])
            ij = [(a + 1) % 3, (a + 2) % 3]
            pivot = np.asarray(rot["origin"])
            matrix = np.eye(3)
            matrix[np.ix_(ij, ij)] = np.array([[c, -s], [s, c]]) / (
                c if rot.get("rescale") else 1
            )
        for k, face in e["faces"].items():
            vertices = lo + (hi - lo) * CORNERS[DIRS.index(k)]
            if rot:
                vertices = (vertices - pivot) @ matrix.T + pivot
            yield i, k, face, vertices


def separated(first, second):
    """AABB overlap need not mean two rotated rectangles actually touch."""
    for polygon in (first, second):
        for i in (1, 3):
            edge = polygon[i] - polygon[0]
            axis = edge / np.linalg.norm(edge)
            a = first @ axis
            b = second @ axis
            if min(a.max(), b.max()) - max(a.min(), b.min()) < 1e-4:
                return True
    return False


def validate_shell(model, *, solid=True):
    """Reject a non-area plane or overlapping axis-aligned coplanar fronts.

    Also test the projected centre of every half texel on all six sides. Open
    meshes (e.g. shelf slot inserts) can opt out of that last test.
    """
    planes = defaultdict(list)
    cover = np.zeros((6, 32, 32), bool)
    seen = 0
    for i, k, face, vs in quads(model):
        seen += 1
        if not np.isfinite(vs).all() or vs.min() < -16 or vs.max() > 32:
            raise ValueError((i, "extent"))
        area = np.cross(vs[3] - vs[0], vs[1] - vs[0])
        if np.linalg.norm(area) < 1e-6:
            raise ValueError((i, k, "zero area"))
        x, y, X, Y = face["uv"]
        if min(x, y, X, Y) < 0 or max(x, y, X, Y) > 16 or x == X or y == Y:
            raise ValueError((i, k, "UV", face["uv"]))
        axis = np.flatnonzero(np.ptp(vs, axis=0) < 1e-6)
        if len(axis) == 1:
            d = axis[0]
            key = (k, round(vs[0, d], 4))
            others = [0, 1, 2]
            others.remove(d)
            a, b = vs[:, others].min(axis=0)
            c, e = vs[:, others].max(axis=0)
            for A, B, C, E, j, corners in planes[key]:
                if min(c, C) - max(a, A) > 1e-4 and min(e, E) - max(b, B) > 1e-4:
                    if separated(corners, vs[:, others]):
                        continue
                    raise ValueError(
                        (
                            i,
                            j,
                            k,
                            key,
                            "overlapping planes",
                            tuple(round(float(q), 3) for q in (a, b, c, e, A, B, C, E)),
                        )
                    )
            planes[key].append((a, b, c, e, i, vs[:, others]))
        # Each cut rotates around a face tangent. Its footprint on the
        # original plane is still an axis-aligned rectangle.
        side = DIRS.index(k)
        if solid and area @ NORMAL[side] > 1e-8 and face.get("cullface", k) == k:
            m = vs[:, np.abs(NORMAL[side]) < 0.1]
            start = np.maximum(0, np.ceil(m.min(axis=0) * 2 - 0.5001).astype(int))
            stop = np.minimum(32, np.floor(m.max(axis=0) * 2 - 0.4999).astype(int) + 1)
            if (stop > start).all():
                cover[side, start[0] : stop[0], start[1] : stop[1]] = True
    if solid and not cover.all():
        f, i, j = np.argwhere(~cover)[0]
        raise ValueError(("open projection", DIRS[f], i * 0.5 + 0.25, j * 0.5 + 0.25))
    return seen
