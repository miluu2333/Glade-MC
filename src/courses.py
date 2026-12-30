"""Construction layouts shared by actual mesh cuts and LabPBR depth channels.

Units are source pixels. A board end is at the end of a course even when the
grain is darker. A light mortar line and a dark mortar line have the same sign.
"""

from dataclasses import dataclass

import numpy as np

from blocks import Builder, pos
from models import DIRS, box, entry
from pbr import jsbytes

WOODS = "oak spruce birch jungle acacia dark_oak mangrove cherry bamboo crimson warped".split()
PLANKS = tuple(w + "_planks" for w in WOODS)


@dataclass(frozen=True)
class Bond:
    beds: tuple
    ends: tuple
    depth: float
    width: float

    def joints(self, x, y):
        out = np.zeros_like(x + y, dtype=bool)
        start = 0
        for row, seams in zip(self.beds, self.ends, strict=True):
            out |= (y == row) | ((y >= start) & (y < row) & np.isin(x, seams))
            start = row + 1
        return out

    def panels(self):
        v = 0
        for bed, ends in zip(self.beds, self.ends, strict=True):
            u = 0
            for joint in (*ends, 16):
                if u < joint:
                    yield u, v, joint, bed
                u = joint + 1
            v = bed + 1


TIMBER = Bond((3, 7, 11, 15), ((15,), (7,), (15,), (7,)), 0.115, 0.47)
BAMBOO = Bond((3, 7, 11, 15), ((), (), (), ()), 0.085, 0.42)
STONE = Bond((7, 15), ((15,), (7,)), 0.17, 0.72)
BRICK = Bond((3, 7, 11, 15), ((3, 11), (7, 15), (3, 11), (7, 15)), 0.155, 0.72)
LAYOUTS = {k: (BAMBOO if k == "bamboo_planks" else TIMBER) for k in PLANKS}
LAYOUTS.update(
    {
        "bricks": BRICK,
        "stone_bricks": STONE,
        "mossy_stone_bricks": STONE,
        "cracked_stone_bricks": STONE,
        "deepslate_bricks": STONE,
        "cracked_deepslate_bricks": STONE,
        "polished_blackstone_bricks": STONE,
        "cracked_polished_blackstone_bricks": STONE,
        "tuff_bricks": STONE,
        "quartz_bricks": Bond((7, 15), ((15,), (3, 11)), 0.09, 0.55),
        "end_stone_bricks": Bond((7, 15), ((15,), (8,)), 0.15, 0.66),
        "mud_bricks": Bond((7, 15), ((0, 8), (4, 12)), 0.18, 0.82),
        "cut_copper": Bond((7, 15), ((7, 15), (7, 15)), 0.095, 0.52),
    }
)


def seam_mask(key, x, y):
    if key in LAYOUTS:
        return LAYOUTS[key].joints(x, y)
    if key.endswith("cut_copper"):
        return LAYOUTS["cut_copper"].joints(x, y)
    if key in {"nether_bricks", "cracked_nether_bricks", "red_nether_bricks"}:
        return (
            ((y % 4) == 0)
            | (((y // 4) == 0) & (x % 8 == 4))
            | (((y // 4) == 1) & (x % 8 == 0))
            | (((y // 4) == 2) & (x % 4 == 2))
            | (((y // 4) == 3) & (x % 8 == 4))
        )
    if key in {"deepslate_tiles", "cracked_deepslate_tiles"}:
        return (
            np.isin(y, (0, 5, 9, 13))
            | (x == 15)
            | ((y >= 1) & (y < 5) & (x == 3))
            | ((y >= 6) & (y < 9) & (x == 8))
            | ((y >= 10) & (y < 13) & (x == 4))
            | ((y >= 14) & (x == 7))
        )
    if key == "bamboo_mosaic":
        return (
            np.where((x < 8) == (y < 8), x % 4 == 3, y % 4 == 3)
            | (x % 8 == 7)
            | (y % 8 == 7)
        )
    return None


def returns(b, direction, start, stop, plane, z, cull):
    """Close the rebate from the inside even when a neighbour culls the bottom face."""
    centre = pos(direction, 8, (start + stop) / 2, plane)
    for u, v, U, V, uv in (
        (0, start, 0, stop, [0, start, 0.48, stop]),
        (16, start, 16, stop, [15.52, start, 16, stop]),
        (0, start, 16, start, [0, start, 16, start + 0.48]),
        (0, stop, 16, stop, [0, stop - 0.48, 16, stop]),
    ):
        p, q = pos(direction, u, v, plane), pos(direction, U, V, z)
        lo = [min(a, b) for a, b in zip(p, q)]
        hi = [max(a, b) for a, b in zip(p, q)]
        axis = next(i for i in range(3) if lo[i] == hi[i])
        inside = (("west", "east"), ("down", "up"), ("north", "south"))[axis][
            centre[axis] > lo[axis]
        ]
        lip = box(lo, hi, b.hw(direction), [inside], uv)
        if cull:
            lip["faces"][inside]["cullface"] = direction
        b.es.append(lip)


def face(b, direction, bond, start=0, stop=16, plane=0, cull=True):
    """Leave clearance for a connected overlay and recess the joint bed further."""
    front = plane + 0.035
    z = front + bond.depth
    b.panel(direction, 0, start, 16, stop, z, z)
    if cull:
        b.es[-1]["faces"][direction]["cullface"] = direction
    returns(b, direction, start, stop, plane, z, cull)
    gap = bond.width
    for u, v, U, V in bond.panels():
        if v < start or V >= stop:
            continue
        # Continue boards through an edge when there is no joint in this course.
        # UV sampling stays inside the plank; no dark stripe on the side walls.
        # Keep the last joint exactly as wide as the other three. Splitting the
        # extra half-pixel at the opposite end produced a grid every four rows.
        x = U + 1 - gap if U < 16 else 16
        y = V + 1 - gap
        b.panel(direction, u, v, x, y, front, z, uv=[u, v, U, V])
        for side, data in b.es[-1]["faces"].items():
            if cull:
                data["cullface"] = direction
            if side != direction:
                data["uv"] = [u + 0.07, v + 0.18, U - 0.07, min(v + 0.85, V)]


def construction(d):
    for name, bond in LAYOUTS.items():
        b = Builder(name)
        for direction in DIRS:
            face(b, direction, bond)
        b.finish(d)

    # The face on the cut half-block must align with a full course next to it.
    for material in WOODS:
        bond = LAYOUTS[material + "_planks"]
        for high in (False, True):
            name = material + "_slab" + ("_top" if high else "")
            b = Builder(name)
            for direction in DIRS:
                if direction in ("up", "down"):
                    outer = high == (direction == "up")
                    face(b, direction, bond, plane=0 if outer else 8, cull=outer)
                else:
                    face(b, direction, bond, 0 if high else 8, 8 if high else 16)
            b.finish(d)
    # No extra uncoloured shell may cover an overlay on a grass block from below.
    d[entry("block/grass_block")] = jsbytes(
        {
            "parent": "block/block",
            "textures": {
                "top": "block/grass_block_top",
                "soil": "block/dirt",
                "side": "block/grass_block_side",
                "edge": "block/grass_block_side_overlay",
                "particle": "#soil",
            },
            "elements": [
                {
                    "from": [0, 0, 0],
                    "to": [16, 16, 16],
                    "faces": {
                        **{
                            f: {"texture": "#side", "cullface": f}
                            for f in ("north", "east", "south", "west")
                        },
                        "up": {"texture": "#top", "cullface": "up", "tintindex": 0},
                        "down": {"texture": "#soil", "cullface": "down"},
                    },
                },
                {
                    "from": [0, 0, 0],
                    "to": [16, 16, 16],
                    "faces": {
                        f: {"texture": "#edge", "tintindex": 0, "cullface": f}
                        for f in ("north", "east", "south", "west")
                    },
                },
            ],
        }
    )
