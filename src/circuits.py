"""Recessed redstone tracks, indicator caps and pitch readouts for Java 1.21.1."""

from icons import Sprite, digits
from local import a, base
from models import box, entry
from pbr import jsbytes, png


def lamps(d):
    for lit, colors in (
        (False, ("50151d", "712126", "9d3032", "cb4b41")),
        (True, ("c93130", "ff5240", "ff8056", "ffebbd")),
    ):
        tex = Sprite()
        tex.R("#" + colors[0], 0, 0, 15, 15)
        tex.R("#" + colors[1], 1, 1, 14, 13)
        tex.R("#" + colors[2], 2, 2, 13, 12)
        tex.R("#" + colors[3], 4, 4, 11, 10)
        tex.R("#" + colors[2], 3, 3, 5, 5)
        d[base + "glade/redstone_lens" + ("_on" if lit else "") + ".png"] = png(tex.im)


def component(d, name, on, delay=None, locked=False, subtract=False):
    parts = []
    textures = {
        "particle": "block/smooth_stone",
        "base": "block/smooth_stone",
        "cap": "block/glade/redstone_lens",
        "hot": "block/glade/redstone_lens_on",
        "rim": "block/glade/iron_rim",
        "handle": "block/glade/oak_wood",
        "lock": "block/bedrock",
        "trace": "block/glade/redstone_pin" if on else "block/glade/redstone_lens",
    }

    def add(lo, hi, mat, uv=None):
        parts.append(box(lo, hi, "#" + mat, uv=uv))

    def diode(x, z, h, lit):
        add([x - 1.18, 2, z - 1.18], [x + 1.18, 2.45, z + 1.18], "rim")
        add([x - 0.8, 2.45, z - 0.8], [x + 0.8, h - 2.6, z + 0.8], "handle")
        add(
            [x - 1.49, h - 2.6, z - 1.49],
            [x + 1.49, h, z + 1.49],
            "hot" if lit else "cap",
            [0, 0, 16, 16],
        )

    add([0, 0, 0], [16, 1.72, 16], "base")
    add([0.18, 1.72, 0.18], [15.82, 2, 15.82], "base")
    add([7, 2, 0], [9, 2.16, 16], "trace", [3, 1, 4, 15])
    if delay is not None:
        offset = 5 + delay * 2
        for x in (5.8, 9.7):
            for z in (7, 9, 11, 13):
                add([x, 2, z - 0.22], [x + 0.5, 2.12, z + 0.22], "rim")
        diode(8, 3, 7.4, on)
        if locked:
            add([2, 2.19, offset - 1], [14, 4.4, offset + 1], "lock")
        else:
            diode(8, offset, 7.4, on)
    else:
        add([4, 2, 11.3], [12, 2.17, 12.7], "trace", [3, 1, 4, 15])
        for x in (5, 11):
            diode(x, 12, 7.4, on)
        diode(8, 3, 6.1 if subtract else 5.25, subtract)
    d[entry("block/" + name)] = jsbytes(
        {"ambientocclusion": False, "textures": textures, "elements": parts}
    )


def note_faces(d):
    rules = [{"apply": {"model": "block/note_block"}}]
    for n in range(25):
        panel = Sprite(16)
        panel.R("#48261b", 1, 1, 14, 14)
        panel.R("#633623", 2, 2, 13, 13)
        panel.L("#855132", 2, 13, 13, 13)
        width = len(str(n)) * 4 - 1
        for i, char in enumerate(str(n)):
            for j, bit in enumerate(digits[int(char)]):
                if bit == "1":
                    x = 8 - width + 8 * i + 2 * (j % 3)
                    y = 3 + 2 * (j // 3)
                    panel.R("#ffebc4", x, y, x + 1, y + 1)
        key = "glade/note_block_pitch_" + str(n)
        d[base + key + ".png"] = png(panel.im)
        panels = []
        for face, lo, hi in (
            ("south", [4, 4, 16.04], [12, 12, 16.04]),
            ("north", [4, 4, -0.04], [12, 12, -0.04]),
            ("west", [-0.04, 4, 4], [-0.04, 12, 12]),
            ("east", [16.04, 4, 4], [16.04, 12, 12]),
        ):
            panels.append(box(lo, hi, "#pitch", [face], [0, 0, 16, 16], cull=True))
        d[entry("block/" + key)] = jsbytes(
            {"textures": {"pitch": "block/" + key, "particle": "block/note_block"}, "elements": panels}
        )
        rules.append({"when": {"note": str(n)}, "apply": {"model": "block/" + key}})
    d[a + "blockstates/note_block.json"] = jsbytes({"multipart": rules})


def circuits(d):
    lamps(d)
    for on in (False, True):
        suffix = "_on" if on else ""
        for ticks in range(1, 5):
            for locked in (False, True):
                name = f"repeater_{ticks}tick" + suffix + ("_locked" if locked else "")
                component(d, name, on, ticks, locked)
        for subtract in (False, True):
            name = "comparator" + suffix + ("_subtract" if subtract else "")
            component(d, name, on, subtract=subtract)
    note_faces(d)
