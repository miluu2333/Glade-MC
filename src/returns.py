"""Cull concealed side walls of joinery without changing an exterior profile.

Clipping only touches axis-aligned returns. A neighbour's face culling is
independent of this pass. Each surviving rectangle keeps its own original UVs.
"""

from blocks import pos
from models import DIRS


def axes(f):
    start = pos(f, 0, 0, 0)

    def direction(q):
        i = next(i for i in range(3) if start[i] != q[i])
        return i, q[i] - start[i]

    return (
        direction(pos(f, 0, 0, -1)),
        direction(pos(f, 1, 0, 0)),
        direction(pos(f, 0, 1, 0)),
    )


AXES = {f: axes(f) for f in DIRS}


def remainder(a, b):
    """a minus b in face space. Common borders have zero area."""
    x, y, X, Y = a
    u, v, U, V = b
    l, t, r, m = max(x, u), max(y, v), min(X, U), min(Y, V)
    if l >= r or t >= m:
        yield a
        return
    if y < t:
        yield x, y, X, t
    if m < Y:
        yield x, m, X, Y
    if x < l:
        yield x, t, l, m
    if r < X:
        yield r, t, X, m


def exposed(elements, *, join=False):
    """Discard sides inside adjacent solids and trim intersecting edge strips."""
    boxes = [
        (j, e["from"], e["to"], e["faces"])
        for j, e in enumerate(elements)
        if "rotation" not in e
    ]
    out = []
    shared = set()
    copies = []
    for i, e in enumerate(elements):
        if "rotation" in e:
            out.append(e)
            continue
        keep = {}
        L, H = e["from"], e["to"]
        for f, fa in e["faces"].items():
            # The material face itself must survive. E.g. the panels behind
            # an iron hoop, or a continuous sheet behind a narrow joint.
            if fa.get("cullface", f) == f:
                keep[f] = fa
                continue
            (n, d), (u, du), (v, dv) = AXES[f]
            level = (H if d > 0 else L)[n]
            whole = L[u], L[v], H[u], H[v]
            pieces = [whole]
            coplanar = []
            for j, lo, hi, fs in boxes:
                if i == j or level < lo[n] or level > hi[n]:
                    continue
                if H[u] <= lo[u] or L[u] >= hi[u] or H[v] <= lo[v] or L[v] >= hi[v]:
                    continue
                if not join and next(iter(fs.values())).get("cullface") != fa.get(
                    "cullface"
                ):
                    continue
                # If two strips terminate in the same plane, the earlier one
                # owns it. A main face always wins over a return.
                if (hi if d > 0 else lo)[n] == level:
                    if f not in fs or (j > i and fs[f].get("cullface", f) != f):
                        continue
                    if fs[f].get("cullface", f) not in (f, fa.get("cullface")):
                        shared.add(id(fs[f]))
                    coplanar.append((lo[u], lo[v], hi[u], hi[v]))
                elif join:
                    # The intersecting part belongs to another face. Once a
                    # neighbour hides that face its apparent "solid" vanishes.
                    # Its side must never shorten this return.
                    continue
                clip = lo[u], lo[v], hi[u], hi[v]
                pieces = [r for rect in pieces for r in remainder(rect, clip)]
                if not pieces:
                    break
            # A single rectangle may safely bridge a part hidden inside a
            # solid. Splitting every concealed notch costs more than it saves.
            if len(pieces) > 1:
                pieces = [
                    tuple(
                        fn(p[ix] for p in pieces)
                        for ix, fn in enumerate((min, min, max, max))
                    )
                ]
                for clip in coplanar:
                    pieces = [r for rect in pieces for r in remainder(rect, clip)]
            if pieces == [whole]:
                keep[f] = fa
                continue

            def tex(axis, val, sign, idx):
                a, b = fa["uv"][idx], fa["uv"][idx + 2]
                fraction = (val - L[axis]) / (H[axis] - L[axis])
                return round(a + (b - a) * (fraction if sign > 0 else 1 - fraction), 5)

            for x, y, X, Y in pieces:
                lo, hi = list(L), list(H)
                lo[n] = hi[n] = level
                lo[u], lo[v], hi[u], hi[v] = x, y, X, Y
                if du < 0:
                    x, X = X, x
                if dv < 0:
                    y, Y = Y, y
                uv = [
                    tex(u, x, du, 0),
                    tex(v, y, dv, 1),
                    tex(u, X, du, 0),
                    tex(v, Y, dv, 1),
                ]
                piece = {**fa, "uv": uv}
                copies.append((id(fa), piece))
                out.append({"from": lo, "to": hi, "faces": {f: piece}})
        if keep:
            out.append({**e, "faces": keep})
    # Flush returns at the same corner may be owned by either of two
    # independently hidden faces. Keep one copy when either neighbour is present.
    for e in out:
        for face in e["faces"].values():
            if id(face) in shared:
                face.pop("cullface", None)
    for key, face in copies:
        if key in shared:
            face.pop("cullface", None)
    return out if join else exposed(out, join=True)
