"""Brass-edged tuning dial. The three layers follow block properties independently."""

from PIL import Image, ImageDraw
from blocks import HORIZ, pos
from local import a, base
from models import box, entry
from pbr import jsbytes, png

# A small fixed bitmap alphabet keeps the pack independent of system fonts.
ROWS = dict(
    zip(
        "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ#-",
        (
            "75557",
            "26227",
            "71747",
            "71717",
            "55711",
            "74717",
            "74757",
            "71122",
            "75757",
            "75717",
            "25755",
            "65656",
            "74447",
            "65556",
            "74647",
            "74644",
            "74557",
            "55755",
            "72227",
            "11152",
            "55655",
            "44447",
            "57755",
            "57775",
            "75557",
            "75744",
            "75573",
            "75655",
            "74717",
            "72222",
            "55557",
            "55552",
            "55775",
            "55255",
            "55222",
            "71247",
            "57575",
            "00700",
        ),
        strict=True,
    )
)
NOTES = "C C# D D# E F F# G G# A A# B".split()
# The display reports the block's pitch index. Instrument-specific sample
# registers and the head sounds do not imply any single absolute octave.
INSTRUMENTS = dict(
    zip(
        "harp basedrum snare hat bass flute bell guitar chime xylophone iron_xylophone cow_bell didgeridoo bit banjo pling zombie skeleton creeper dragon wither_skeleton piglin custom_head".split(),
        "HARP KICK SNARE HAT BASS FLUTE BELL GUITAR CHIME XYLO IRON COWBELL DIDGE BIT BANJO PLING ZOMBIE BONE CREEPER DRAGON WITHER PIGLIN HEAD".split(),
        strict=True,
    )
)
COLORS = "f59177 f9ae61 f0c357 e9dc6d b8da5a 85d884 5fd7b3 70dae0 90b7f6 a490ed cf95ea f698bf".split()


def print_center(draw, text, cx, y, scale, color):
    x = cx - (4 * len(text) - 1) * scale // 2
    for c in text:
        for j, r in enumerate(ROWS[c]):
            for offset, bit in enumerate((4, 2, 1)):
                if int(r) & bit:
                    u = x + offset * scale
                    v = y + j * scale
                    draw.rectangle((u, v, u + scale - 1, v + scale - 1), color)
        x += 4 * scale


def dial(n):
    im = Image.new("RGB", (64, 64), "#2c1817")
    brush = ImageDraw.Draw(im)
    brush.rectangle((1, 1, 62, 62), outline="#bc8653", width=2)
    brush.rectangle((3, 3, 60, 60), outline="#55311f", fill="#2a1a1b", width=2)
    pitch = (6 + n) % 12
    colour = "#" + COLORS[pitch]
    brush.rectangle((6, 17, 57, 45), fill="#3c2623")
    print_center(brush, str(n), 23, 20, 5, "#ffe5b4")
    print_center(brush, NOTES[pitch], 48, 26, 2, colour)
    for i in range(25):
        x = 7 + 2 * i
        brush.line(
            (x, 49, x, 47 if i % 6 == 0 else 48), colour if i <= n else "#6c4934"
        )
    return im


def inscription(title):
    plate = Image.new("RGB", (64, 64), "#2a1a1b")
    print_center(ImageDraw.Draw(plate), title, 32, 7, 2, "#f8d39a")
    return plate


def plate(d, name, im, rect, depth, uv, rim=False):
    panels = []
    for face in HORIZ:
        u, v, U, V = rect
        p, q = pos(face, u, v, -depth), pos(face, U, V, 0 if rim else -depth)
        sides = ("up", "down") + (
            ("west", "east") if face in ("north", "south") else ("north", "south")
        )
        faces = [face, *sides] if rim else [face]
        el = box(
            [min(x, y) for x, y in zip(p, q)],
            [max(x, y) for x, y in zip(p, q)],
            "#dial",
            faces,
            {face: uv, **{f: [0, 0, 16, 0.59] for f in sides}},
        )
        for side in el["faces"].values():
            side["cullface"] = face
        panels.append(el)
    d[base + name + ".png"] = png(im)
    d[entry("block/" + name)] = jsbytes(
        {
            "textures": {"particle": "block/note_block", "dial": "block/" + name},
            "elements": panels,
        }
    )
    return {"model": "block/" + name}


def tuning(d):
    rules = [{"apply": {"model": "block/note_block"}}]
    for n in range(25):
        ref = plate(
            d,
            "glade/note_block_pitch_" + str(n),
            dial(n),
            (1.5, 1.5, 14.5, 14.5),
            0.54,
            [0, 0, 16, 16],
            True,
        )
        rules.append({"when": {"note": str(n)}, "apply": ref})
    for instrument, word in INSTRUMENTS.items():
        ref = plate(
            d,
            "dial/" + instrument,
            inscription(word),
            (2.3125, 2.71875, 13.6875, 4.953125),
            0.58,
            [1, 1.5, 15, 4.25],
        )
        rules.append({"when": {"instrument": instrument}, "apply": ref})
    for powered in (False, True):
        value = str(powered).lower()
        tex = Image.new("RGB", (16, 16), "#ff5b32" if powered else "#5a3431")
        p = ImageDraw.Draw(tex)
        for x in (0, 4, 8, 12):
            p.rectangle((x, 3, x + 2, 11), "#ffdf89" if powered else "#8f5940")
        ref = plate(
            d,
            "dial/power_" + value,
            tex,
            (4.75, 12.56, 11.25, 13.22),
            0.58,
            [0, 0, 16, 16],
        )
        rules.append({"when": {"powered": value}, "apply": ref})
    d[a + "blockstates/note_block.json"] = jsbytes({"multipart": rules})
