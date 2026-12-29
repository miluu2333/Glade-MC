"""Item-form detailing. Keep placement states, GUI tints, predicates and native renderers intact."""

import json
import math

from models import box, entry, resolve
from pbr import jsbytes

axes = (("west", "east"), ("down", "up"), ("north", "south"))


def plane(face, p, q):
    x, y, z = p
    X, Y, Z = q
    return {
        "down": (x, 16 - Z, X, 16 - z),
        "up": (x, z, X, Z),
        "north": (16 - X, 16 - Y, 16 - x, 16 - y),
        "south": (x, 16 - Y, X, 16 - y),
        "west": (z, 16 - Y, Z, 16 - y),
        "east": (16 - Z, 16 - Y, 16 - z, 16 - y),
    }[face]


def cropface(face, f, lo, hi, P, Q):
    # Map a smaller surface into its parent's coordinate system, including flipped or rotated UVs.
    u, v, U, V = plane(face, lo, hi)
    l, t, r, b = plane(face, P, Q)
    l, t, r, b = (l - u) / (U - u), (t - v) / (V - v), (r - u) / (U - u), (b - v) / (V - v)
    for _ in range(f.get("rotation", 0) // 90):
        l, t, r, b = t, 1 - r, b, 1 - l
    x, y, X, Y = f.get("uv", [u, v, U, V])
    coords = (x + (X - x) * l, y + (Y - y) * t, x + (X - x) * r, y + (Y - y) * b)
    out = {k: v for k, v in f.items() if k != "cullface"}
    out["uv"] = [round(max(0, min(z, 16)), 4) for z in coords]
    return out


def chamfer(el, n):
    lo, hi = el["from"], el["to"]
    fs = el["faces"]
    w = [h - l for l, h in zip(lo, hi)]
    if "rotation" in el or min(w) <= 0.8 or len(fs) < 4:
        return [el]
    # Thin glass bevels leave the full outer border visible. Carpets are thickened at the binding.
    depth = 0.33 if n.endswith(("glass", "ice", "leaves")) or "grate" in n else 0.54
    margins = [min(depth, round(t * 0.14, 3)) for t in w]
    pieces = []
    for i, pair in enumerate(axes):
        for side, outer in enumerate(pair):
            if outer not in fs:
                continue
            p = [round(x + d, 4) for x, d in zip(lo, margins)]
            q = [round(x - d, 4) for x, d in zip(hi, margins)]
            if side:
                p[i], q[i] = q[i], hi[i]
            else:
                p[i], q[i] = lo[i], p[i]
            faces = {k: cropface(k, f, lo, hi, p, q) for k, f in fs.items() if k != pair[1 - side]}
            pieces.append(
                {
                    "from": p,
                    "to": q,
                    "faces": faces,
                    **({"shade": False} if not el.get("shade", True) else {}),
                }
            )
    return pieces


def accent(n, m, els):
    def add(p, q, tex, uv=None, tint=None):
        els.append(box(p, q, tex, uv=uv, tint=tint))

    if n.endswith("_carpet") and n != "moss_carpet":
        # Raised hem and evenly spaced short wrapped tassels.
        mat = m["elements"][0]["faces"]["up"]["texture"]
        for z in (0.4, 14.9):
            add([0.3, 0.88, z], [15.7, 1.33, z + 0.7], mat)
            for x in (1, 3, 5, 7, 9, 11, 13, 15):
                zz = z - 0.94 if z < 4 else z + 0.35
                add([x - 0.28, 0.32, zz], [x + 0.28, 1, zz + 1.28], mat, [4, 6, 5, 7])
    elif n == "cactus":
        for i in (0, 2):
            for t in (0, 1):
                for k in (3, 8, 12):
                    u = [(k * 3 + 2) % 12 + 1, k, (k * 3 + 2) % 12 + 1]
                    v = [x + 0.85 for x in u]
                    u[i] = 0.2 if not t else 14.7
                    v[i] = u[i] + 1.1
                    add(u, v, "#top", [1, 3, 3, 5])
    elif n in ("flowering_azalea", "azalea"):
        for x, z, y in [(3, 2, 17.8), (10, 5, 17.25), (6, 11, 18), (13, 10, 17.4)]:
            add((x, 15.68, z), (x + 2.8, y, z + 3), "#top", [x - 1, z - 1, x + 2, z + 2])
    elif n == "big_dripleaf":
        for x, z, t in [(5, 6, 2), (10, 3, 1.3), (8, 12, 1)]:
            add((x, 15.91, z), (x + t, 16 + t * 0.72, z + t), "block/blue_stained_glass", [0, 0, 4, 4])
    elif n == "mangrove_roots":
        for x, z, y in [(2, 4, 6), (9, 12, 7), (12, 6, 4)]:
            add([x, 0.27, z], [x + 1.65, y, z + 2], "block/mangrove_log")
            add([x - 1, y - 0.5, z - 1], [x + 1, y + 5, z + 1], "block/mangrove_log")
    elif n == "spore_blossom":
        for j in range(8):
            u = 7.5 + math.sin(j * math.pi / 4) * 3.15
            v = 7.5 + math.cos(j * math.pi / 4) * 3.15
            add([u, 12 + j % 3 * 0.5, v], [u + 1.1, 15.95, v + 1.1], "block/yellow_concrete")
    elif n.endswith(("_fence", "_fence_gate", "_wall")):
        mat = m["elements"][0]["faces"].get("up", {}).get("texture")
        if mat:
            for e in m["elements"][:2]:
                x, y, z = e["from"]
                X, Y, Z = e["to"]
                if Y - y >= 10 and X - x >= 3 and Z - z >= 3 and X - x <= 9 and Z - z <= 9:
                    add([x + 0.73, Y - 0.25, z + 0.73], [X - 0.73, Y + 0.72, Z - 0.73], mat)


def refine(d, details):
    revised = {}
    for n, t in list(details.items()):
        if t != "沿用方块造型与新材质":
            continue
        path = entry("item/" + n)
        o = json.loads(d[path])
        m = resolve(d, "item/" + n)
        els = [e for s in m["elements"] for e in chamfer(s, n)]
        num = len(els)
        accent(n, m, els)
        assert len(els) > len(m["elements"]), n
        # Keep the original parent and its display transforms for hands, ground and head.
        for piece in els:
            for f in piece["faces"].values():
                key = f["texture"]
                if key.startswith("#"):
                    continue
                if ":" in key or "/" in key:
                    o.setdefault("textures", {})["glade_accent"] = key
                    key = "glade_accent"
                f["texture"] = "#" + key
        o["elements"] = els
        revised[path] = jsbytes(o)
        details[n] = "方块物品附加细节" if len(els) > num else "方块物品边缘塑形"
    d.update(revised)
