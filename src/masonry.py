"""Raised individual stones over one flush mortar bed per exterior face.

A cut through the middle of a long brick is not a joint. Both halves keep
their full height and UV at that cut, including at the end of a block.
"""

from dataclasses import dataclass

from carving import Carving, FULL
from courses import LAYOUTS, returns
from models import DIRS


@dataclass(frozen=True)
class Dressing:
    body: str
    depth: float
    shoulder: float
    gap: float
    # Left and right pieces of a split course intentionally have equal heights.
    levels: tuple


DRESS = {
    "bricks": Dressing(
        "fired stretcher",
        0.32,
        0.115,
        0.78,
        ((1, 0.96, 1), (1, 0.94), (1, 0.91, 1), (0.94, 1)),
    ),
    "stone_bricks": Dressing("ashlar", 0.42, 0.23, 0.74, ((0.98,), (1, 1))),
    "mossy_stone_bricks": Dressing(
        "weathered ashlar", 0.43, 0.32, 0.82, ((0.93,), (1, 1))
    ),
    "deepslate_bricks": Dressing("slate course", 0.36, 0.18, 0.68, ((0.95,), (1, 1))),
    "mud_bricks": Dressing(
        "earthen brick", 0.46, 0.41, 0.9, ((1, 0.9), (1, .96, 1))
    ),
}


def courses(key):
    bond = LAYOUTS[key]
    profile = DRESS[key]
    v = 0
    for row, (bed, ends) in enumerate(zip(bond.beds, bond.ends, strict=True)):
        u = 0
        segments = []
        for joint in (*ends, 16):
            if u < joint:
                segments.append((u, v, joint, bed))
            u = joint + 1
        for uv, level in zip(segments, profile.levels[row], strict=True):
            x, y, X, Y = uv
            gap = profile.gap
            # A seam can straddle the boundary, e.g. the first head joint
            # in a course of adobe. Leave equal spacing there too.
            if x == 1 and ends and ends[0] == 0:
                x = gap
            if X != 16:
                X += 1 - gap
            Y += 1 - gap
            width = profile.shoulder
            a = width if x != 0 or (ends and ends[-1] == 15) else 0
            z = width if X != 16 or (ends and ends[0] == 0) else 0
            bed_rect = (x, y, X, Y)
            face = (x + a, y + width, X - z, Y - width)
            # Resample only the fired/stone part of the source window.
            face_uv = (uv[0] + a, uv[1] + width, uv[2] - z, uv[3] - width)
            yield bed_rect, uv, face, face_uv, round(level * profile.depth, 5)
        v = bed + 1


def masonry(d, ledger):
    def walls(rect):
        x, y, X, Y = rect
        return "".join(k for k, v in zip("lrtb", (x, 16 - X, y, 16 - Y)) if v > 0)

    for name, profile in DRESS.items():
        b = Carving(name)
        bed = profile.depth
        for f in DIRS:
            b.put(f, "mortar", FULL, bed)
            # Carry the bed to the corner but keep all the relief inside
            # this cell. Return clipping assigns each corner only once.
            returns(b, f, 0, 16, 0, bed, True)
            b.parts["corner return"] += 4
            for bounds, uv, pad, skin, h in courses(name):
                level = round(bed - h, 5)
                # A fired stretcher has a hard square edge. Ten units per
                # face need only a single step, even at the cut ends.
                if name == "bricks":
                    b.put(
                        f, profile.body, bounds, level, bed, uv=uv, walls=walls(bounds)
                    )
                    continue
                seat = round(bed - h * 0.63, 5)
                b.put(f, "arris", bounds, seat, bed, uv=uv, walls=walls(bounds))
                b.put(f, profile.body, pad, level, seat, uv=skin, walls=walls(pad))
        b.finish(d, ledger)
