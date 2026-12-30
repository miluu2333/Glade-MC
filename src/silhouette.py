"""Project emitted front-facing geometry with neighbours masking each hidden side."""

import numpy as np
from zipfile import ZipFile
import json

from partcheck import DIRS, NORMAL, quads, CORNERS
from partcheck import validate_shell
from models import entry


def coverage(polygons, scale):
    side = round(30 * scale)
    ink = np.zeros((side, side), bool)
    for vs in polygons:
        vs = vs * scale + side * 0.5 - 0.5
        a, b = vs[1] - vs[0], vs[3] - vs[0]
        det = a[0] * b[1] - a[1] * b[0]
        if abs(det) < 1e-7:
            continue
        left, top = np.maximum(0, np.ceil(vs.min(0) - 0.0001).astype(int))
        right, bottom = np.minimum(side, np.floor(vs.max(0) + 0.0001).astype(int) + 1)
        if right <= left or bottom <= top:
            continue
        x = np.arange(left, right)[None, :] - vs[0, 0]
        y = np.arange(top, bottom)[:, None] - vs[0, 1]
        u = (x * b[1] - y * b[0]) / det
        v = (y * a[0] - x * a[1]) / det
        ink[top:bottom, left:right] |= (
            (u >= -0.00005) & (v >= -0.00005) & (u <= 1.00005) & (v <= 1.00005)
        )
    return ink


def oblique(
    model,
    eyes=((0.53, 0.68, -1), (-1, 0.54, -0.39), (-0.57, -0.39, 1), (1, -0.68, 0.53)),
    *,
    scale=6,
    margin=0.02,
):
    """Count holes inside the cube in multiple three-quarter directions.

    No light, AO, texture alpha or backfaces can hide a missing triangle.
    Apply a small tolerance only to the outside edge of the footprint.
    """
    mesh = list(quads(model))
    vs = np.asarray([q[3] for q in mesh])
    cull = np.array([NORMAL[DIRS.index(q[2].get("cullface", q[1]))] for q in mesh])
    normals = np.cross(vs[:, 3] - vs[:, 0], vs[:, 1] - vs[:, 0])
    result = []
    for direction in eyes:
        look = np.asarray(direction, dtype=float)
        look /= np.linalg.norm(look)
        right = np.cross(look, (0, 1, 0))
        right /= np.linalg.norm(right)
        camera = np.array([right, np.cross(right, look)]).T
        visible = (cull @ look > 0) & (normals @ look > 0)
        expected = coverage(
            (CORNERS[NORMAL @ look > 0] - 0.5) * (16 - 2 * margin) @ camera, scale
        )
        actual = coverage((vs[visible] - 8) @ camera, scale)
        result.append(int((expected & ~actual).sum()))
    return result


def verify_models(pack, ledger):
    """Re-open the ZIP and test the exact models that will be installed."""
    seen = set()
    solids = partial = 0
    with ZipFile(pack) as z:
        for name, row in ledger.items():
            model = json.loads(z.read(entry("block/" + name)))
            solid = not row.get("partial", False)
            solids += int(solid)
            partial += int(not solid)
            if sum(len(e["faces"]) for e in model["elements"]) != row["quads"]:
                raise ValueError((name, "face count"))
            signature = (solid, json.dumps(model["elements"], sort_keys=True))
            if signature in seen:
                continue
            seen.add(signature)
            try:
                validate_shell(model, solid=solid)
                if solid:
                    # The geometry must also stand up without the raster backstop.
                    count = row["components"].get("interior core", 0)
                    shell = (
                        {**model, "elements": model["elements"][:-count]}
                        if count
                        else model
                    )
                    validate_shell(shell, solid=True)
                    gaps = oblique(shell)
                    if any(gaps):
                        raise ValueError(("oblique gaps", gaps))
            except ValueError as exc:
                raise ValueError((name, exc.args)) from exc
    return dict(
        shells=solids, partial=partial, distinct_geometry=len(seen), oblique_views=4
    )
