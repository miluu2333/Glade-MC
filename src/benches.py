"""Hand-built silhouettes for the tools on each individual work station."""

import random
from itertools import product

from PIL import Image

from blocks import HORIZ
from carving import Carving, FULL, direct_item, direct_state
from icons import seed
from local import base
from pbr import png

# Small independent stock textures. They colour the cut ends of the geometry
# without sampling the shafts, boards and paper as if they were all metal.
STOCK = {
    "flowstone": ("624437 825749 a87460 be866a d19b77", "chalk"),
    "flowstone_shadow": ("583a34 794d43 936254 a9775e ba8768", "chalk"),
    "calcite_tip": ("7f5143 a67560 bd8b6e d3a380 ecc8a3", "chalk"),
    # Planed edges, quartersawn panels and darker endgrain each have their own value range.
    "maple_rail": ("986334 b08046 d2a163 eabf80 f6d699", "cut wood"),
    "maple_face": ("ad7645 c88f53 e3b373 eec588 ffe2ab", "cut wood"),
    "maple_tip": ("9c6536 b37748 c28950 d9a76b ecbc7b", "end grain"),
    "red_oak": ("4f2718 743923 8c462a a75b35 bd7542", "cut wood"),
    "oiled_oak": ("603219 804824 995a2c b36e38 d08b4e", "cut wood"),
    "canvas": ("947254 c1a17f e1c69f f2d8b2 ffedcf", "woven"),
    "linen": ("ad8b6e d9bfa6 f6e5cb fff1e3 fff8e8", "woven"),
    "white_paper": ("9c8064 cbb392 ead8b6 f6e4c4 fff3d8", "paper"),
    "hoop_iron": ("131822 273043 41465a 5e697a 8491a3", "steel"),
    "rim_iron": ("36404b 626b79 88929e b7c1c7 e0e4e0", "steel"),
    "burnished": ("78421b b97a29 e6a938 f6c955 ffe792", "brass"),
    "oxblood": ("661c26 921f2c bc2736 d44446 f0755c", "hide"),
    "amber_hide": ("7b260d a44219 cc6124 da7e33 eea955", "hide"),
    "azure_hide": ("133766 1f4b85 2b6bac 3f84c1 59a7d8", "hide"),
    "bottle_green": ("124339 17613a 21854b 35a564 59bc71", "hide"),
    "pea_green": ("3a491c 6e811a 95ad1e b7cc41 cddc60", "hide"),
    "book_plum": ("49214c 622265 932780 b14691 d076b9", "hide"),
    "book_saffron": ("714510 97671c c38d1f dea739 f1c562", "hide"),
    "book_teal": ("0e4258 14697c 178ea2 39adad 51c7bb", "hide"),
    "tool_steel": ("6d7478 969b9c babfc0 d4d7d4 f6f6e9", "steel"),
    "tool_iron": ("25272b 414549 595b61 777b80 989c9e", "cast"),
    "tool_brass": ("724427 93622d be8c45 dfb660 f3d783", "brass"),
    "walnut": ("321b11 482817 62391c 81512c 9d6d38", "cut wood"),
    "hide_strap": ("2a1811 432318 6a3a26 92512e a66941", "hide"),
    "tan_linen": ("aa8f68 caac80 e5d7ba f4eed9 fffcf4", "fabric"),
    "target_red": ("641f21 8e2422 ad3325 c34830 e6683c", "fabric"),
    "madder": ("482127 69272f 952939 b03b41 d45549", "woven"),
    "ochre": ("582010 7f3417 ac5422 c87432 d99242", "woven"),
    "flax": ("71501d 94682e b88939 d5ac53 e6c36c", "woven"),
    "olive": ("223517 345120 587e31 69973b 89ae5c", "woven"),
    "indigo": ("112137 1f3850 26526a 39728c 47889f", "woven"),
    "warp_plum": ("491857 652b70 974489 b24ea8 e480cf", "woven"),
    "warp_lime": ("3a491c 6e811a 95ad1e b7cc41 cddc60", "woven"),
    "warp_jade": ("103839 185951 228974 3aab96 69c993", "woven"),
    "chalk_paper": ("bbab8b d0be99 e0d4ad f0e4c9 f8edd6", "paper"),
    "wine_wood": ("271517 391918 59241f 712e25 833b2e", "cut wood"),
    "ash_wood": ("785a34 927649 ac8a50 c59f66 eac18a", "cut wood"),
    "birch_lath": ("826437 a48a5d cbb478 dac88d e9d79b", "cut wood"),
    "ironwood": ("150e0a 27170e 3e2917 51391f 604728", "cut wood"),
    "blued_steel": ("14151a 202226 32333b 393b45 505064", "cast"),
    "fireclay": ("1f1b19 2f2b28 49413c 584e46 71645b", "fired brick"),
    "slag": ("0c0e0f 171819 202020 28282a 393839", "coal"),
    "wax_seal": ("4e1818 7b241a 943127 b54230 ca503c", "resin"),
    "map_ink": ("544423 664e2f 877246 a29255 b79e57", "paper"),
    "sea_ink": ("192066 29279a 3a3ab7 444ac3 5166bf", "paper"),
    "islet": ("374224 565623 747334 94a45c b9bf89", "paper"),
    "bowstring": ("76644d 91816d ac9f89 d3cab3 eee4ca", "woven"),
    "blue_binding": ("12283c 223a52 31566c 436e7c 6098a1", "hide"),
    "red_binding": ("492022 6b282b 913c31 ab4b3b d07252", "hide"),
    "moss_binding": ("283a2a 374d31 4f6b41 6c894b 90a865", "hide"),
    "saddle": ("422624 60392a 7c4530 97563a b87c52", "hide"),
    "vellum": ("ab9475 cdb089 dfc99d f0ddae f5ecc9", "paper"),
    "quartz_tip": ("909193 b9b9b1 d4d7cb e7e8df fbfaf3", "porcelain"),
    "bottle_edge": ("364554 607e95 9bc0d2 d4eef0 f2fcff", "glass"),
    "bottle_shine": ("92aec0 cce2eb e0f4f7 eaf9fc f7fcff", "glass"),
    "tincture": ("56101f 951326 ca263e eb3d53 f47f83", "gel"),
    "meniscus": ("a53759 d75372 e77891 f4a7a6 ffd8c9", "gel"),
    "stopper": ("432820 714027 8e5132 b37243 d79557", "bark"),
    "blaze": ("a14311 ce631f f19928 fabe45 ffe372", "brass"),
    "cast_rim": ("23232b 313137 46464c 5b5b62 717177", "cast"),
    "worn_cast": ("32343d 50525d 73767f 9397a6 b2bbc6", "steel"),
    "cast_wall": ("19191e 212129 313136 414146 4d4d53", "cast"),
    "gauge_water": ("172866 275ebe 4d96ef 8acffe bdeaff", "glass"),
    "gauge_ice": ("5e899e 85b7d0 bbe7fc d4f8fa f4ffff", "porcelain"),
    "gauge_lava": ("9d341b e05414 ffa126 ffc654 fffd93", "glass"),
    "float_glass": ("5184a2 91bad2 b5d8e9 d9eef6 f7fdff", "glass"),
    "flask_empty": ("6c97a8 a5c6d0 c1e1e6 daf3f5 f5ffff", "glass"),
    "draught": ("92a7b1 b8cad1 e0edf2 effbff ffffff", "gel"),
    "surface": ("dde2eb e8edf6 ffffff ffffff ffffff", "gel"),
    "xp_green": ("155029 36894a 7dbf45 bee762 cff7bc", "gel"),
    "raisin": ("3d174f 5f207f ac49c6 c87bda ebaefa", "gel"),
    "syrup": ("934210 bf6422 e3901a ffc434 ffe673", "gel"),
    "nightmist": ("172239 242949 3e5273 596384 768fb2", "gel"),
}
STOCK_PATH = "carving/"
ATLAS = {
    # Each eight-pixel piece meets its neighbour at the fold. North is up.
    "coast_top": (
        "bbbbllll",
        "blllbbsb",
        "blggllbb",
        "llgggglb",
        "lgggffgl",
        "lgggggll",
        "llgglllb",
        "bllllbbb",
    ),
    "coast_south": (
        "bllllbbb",
        "bbbllbbt",
        "bblllttt",
        "bllggstt",
        "blggggst",
        "llggggll",
        "glggllbb",
        "gllbbbbb",
    ),
    "coast_west": (
        "bbbllllb",
        "blblgglb",
        "bbltgsbb",
        "bttttslb",
        "ttttlggb",
        "ttslglll",
        "ttslgggg",
        "bllllggg",
    ),
}
INK = {
    "b": "344baf",
    "l": "4872d1",
    "g": "468d35",
    "f": "247543",
    "s": "c8ca89",
    "t": "f6e5b7",
}


def print_atlas(label):
    rows = ATLAS[label]
    im = Image.new("RGB", (16, 16))
    for y in range(16):
        for x in range(16):
            key = rows[y // 2][x // 2]
            col = tuple(bytes.fromhex(INK[key]))
            brightness = (3, -2, 0, 1)[(x + 3 * y) % 4]
            im.putpixel((x, y), tuple(v + brightness for v in col))
    return png(im)


def stock(d):
    for key in ATLAS:
        d[base + STOCK_PATH + key + ".png"] = print_atlas(key)
    for name, (colours, category) in STOCK.items():
        rng = random.Random(seed("joiner:" + name))
        im = Image.new("RGB", (16, 16))
        palette = [tuple(bytes.fromhex(x)) for x in colours.split()]
        for y in range(16):
            line = rng.choice((1, 2, 2, 2, 3)) if "wood" in category else 2
            for x in range(16):
                level = line + rng.choice([-1, 0, 0, 0, 0, 0, 1])
                if category in ("steel", "cast", "brass"):
                    level = (
                        3
                        if y == 0
                        else 1
                        if y == 15
                        else 2 + (x + 2 * y in (13, 14, 29))
                    )
                if name in ("vellum", "chalk_paper", "white_paper"):
                    level = (
                        1 if y % 5 == 4 and x not in (0, 15) else (3 if y % 2 else 2)
                    )
                if name in ("maple_face", "maple_rail", "oiled_oak", "red_oak"):
                    # Short grain streaks with quiet, full-value middle boards.
                    level = (
                        1
                        if y in (1, 7, 14) and (x + 3 * y) % 16 < 6
                        else 3
                        if y in (2, 9, 12) and (x - y) % 16 < 7
                        else 2
                    )
                if name in ("canvas", "linen"):
                    level = 1 if x % 7 == 0 else 3 if x % 4 == 0 else 2
                if name == "hoop_iron":
                    level = 4 if y == 0 else 3 if y in (1, 13) else 1 if y >= 14 else 2
                if category == "gel":
                    # A shallow falloff at the wall, with one reflected
                    # streak to keep the centre of the draught readable.
                    level = 1 if x in (2, 4, 11, 13) or y >= 13 else 2
                    if x in (5, 6, 9) and y in (8, 9, 10):
                        level = 3
                    if x == 6 and y in (7, 8):
                        level = 4
                if name == "wine_wood":
                    level = (
                        1
                        if y in (1, 8, 14) and x > 2
                        else 3
                        if y == 3 and x < 10
                        else 2
                    )
                if category == "chalk":
                    # Deposits streak down the shaft, accumulating under each ledge.
                    level = (1, 2, 3, 3, 2, 1, 2, 2, 3, 3, 1, 2, 2, 3, 2, 2)[x]
                    if (y + x // 3) % 8 == 5 and level > 1:
                        level -= 1
                if category == "hide" and name != "hide_strap":
                    # A blind-tooled leather board, with broad value steps at
                    # the fold. Avoid a field of random pixels on a narrow spine.
                    value = 9 if x in (2, 3) else -8 if x in (7, 8, 13) else 0
                    value += -10 if y in (12, 13) else 5 if y == 2 else 0
                    level = 2
                else:
                    value = 0
                rgb = palette[max(0, min(4, level))]
                im.putpixel((x, y), tuple(max(0, min(255, k + value)) for k in rgb))
        d[base + STOCK_PATH + name + ".png"] = png(im)


def tool(b, f, part, rect, level, base_z, material, uv=None, walls="lrtb"):
    # Keep the enamel, steel edge or timber grain aligned with the long axis.
    if uv is None:
        x, y, X, Y = rect
        uv = (1.1, 1.1, 1.1 + min(13.8, 2.1 * (X - x)), 1.1 + min(13.8, 2.1 * (Y - y)))
    return b.put(
        f,
        part,
        rect,
        level,
        base_z,
        STOCK_PATH + material,
        uv,
        walls=walls,
        rear=base_z < 0.8,
    )


def apron(b, f, top, wood=None, light=False):
    # A load-bearing top rail and legs enclose two lower bays. The wooden
    # boards between them use clean native swatches, not the printed tools.
    put = b.put
    put(f, "counter edge", (0, 0, 16, top), 0, 0.9, walls="b")
    for x, X in ((0, 1.16), (14.84, 16)):
        put(f, "leg", (x, top, X, 16), 0, 0.90, walls="r" if not x else "l")
    put(f, "low rail", (1.16, 14.84, 14.84, 16), 0, 0.9, walls="t")
    if wood:
        tool(
            b,
            f,
            "wooden panel",
            (1.16, top, 14.84, 14.84),
            0.85,
            0.85,
            wood,
            uv=(1, 2, 15, 13),
        )
    else:
        clean = (9.03, 12.06, 12.93, 14.93) if not light else (6.08, 8.11, 9.94, 11.94)
        for x, X in ((1.16, 7.98), (7.98, 14.84)):
            for y, Y in ((top, 7), (7, 11), (11, 14.84)):
                put(f, "board", (x, y, X, Y), 0.85, uv=clean)
        for v in (7, 11):
            put(
                f,
                "panel overlap",
                (1.16, v, 14.84, v + 0.42),
                0.69,
                0.85,
                uv=(5.08, 3.08, 6.4, 3.86),
                walls="tb",
            )


def craft_front(b, f):
    p = lambda role, r, z, Z, m: tool(b, f, role, r, z, Z, m)
    # Hammer. The handle enters the eye. The cheek, peen and face have
    # different widths, so there is a silhouette even in a side-on view.
    p("hammer peg", (3.08, 4.93, 3.94, 5.89), 0.03, 0.85, "tool_brass")
    p("hammer haft", (3.12, 5.52, 3.90, 9.52), -0.42, 0.13, "walnut")
    p("leather hanger", (2.93, 5.33, 4.10, 6.06), -0.52, 0.11, "hide_strap")
    p("hammer cheek", (2.28, 9.02, 4.74, 10.77), -0.84, 0.28, "tool_steel")
    p("hammer poll", (1.79, 8.88, 2.40, 10.96), -0.96, 0.36, "tool_iron")
    p("hammer peen", (4.68, 9.19, 5.34, 10.30), -0.69, 0.23, "tool_steel")
    p("hammer eye", (3.28, 9.46, 3.76, 10.17), -0.91, -0.84, "tool_iron")
    # D-shaped grip with an actual opening and a tapering, separately toothed saw.
    p("saw peg", (12.12, 3.59, 12.83, 4.48), -0.12, 0.85, "tool_brass")
    for rect in (
        (10.78, 3.34, 14.08, 4.02),
        (10.78, 4.02, 11.39, 5.36),
        (13.48, 4.02, 14.08, 5.36),
        (10.78, 5.36, 14.08, 6.23),
    ):
        p("saw grip", rect, -0.64, 0.21, "walnut")
    p("saw spine", (13.08, 6.20, 13.87, 12.91), -0.45, -0.04, "tool_iron")
    for j, (y, x) in enumerate(((6.16, 11.27), (8.35, 11.94), (10.54, 12.56))):
        p("saw blade", (x, y, 13.12, y + 2.19), -0.40, -0.09, "tool_steel")
        for k in range(3):
            v = y + 0.17 + k * 0.72
            p(
                "saw tooth",
                (x - 0.35, v, x + 0.04, v + 0.38),
                -0.36,
                -0.14,
                "tool_steel",
            )
    for u in (11.31, 13.24):
        p("brass pin", (u, 5.56, u + 0.34, 5.94), -0.71, -0.63, "tool_brass")


def craft_flank(b, f):
    # A single pair of nippers, with empty space between the two gripping arms.
    for side in (-1, 1):

        def r(u, v, U, V):
            return (
                (4.48 + u, v, 4.48 + U, V) if side == 1 else (4.48 - U, v, 4.48 - u, V)
            )

        tool(b, f, "plier peg", r(0.54, 5.15, 1.46, 6.01), 0, 0.85, "tool_iron")
        tool(b, f, "plier grip", r(0.66, 5.30, 1.35, 7.07), -0.57, 0.16, "hide_strap")
        tool(b, f, "plier arm", r(0.19, 6.83, 0.96, 7.72), -0.64, 0.02, "tool_iron")
        tool(b, f, "plier jaw", r(0.33, 7.77, 1.29, 9.63), -0.69, 0.03, "tool_steel")
        tool(b, f, "plier tip", r(0.12, 9.53, 0.91, 9.97), -0.55, 0.02, "tool_steel")
    tool(b, f, "plier hinge", (3.84, 7.06, 5.13, 8.17), -0.81, 0.14, "tool_steel")
    tool(b, f, "axle", (4.20, 7.35, 4.76, 7.92), -0.96, -0.76, "tool_iron")


def bench(d, ledger):
    b = Carving("crafting_table")
    p = b.put
    p("down", "base", FULL, 0)
    # Nine inlaid end-grain pads, with a continuous low cross under the gaps.
    seat = b.frame("up", "table edging", FULL, 1.02, 0, 0.82)
    seat = b.frame("up", "apron shoulders", seat, 1.95, 0.13, 0.82)
    p("up", "scored underlay", seat, 0.8, material="carving/walnut")
    for x, y in product((4, 7, 10), repeat=2):
        p(
            "up",
            "work pad",
            (x - 0.27, y - 0.27, x + 2.27, y + 2.27),
            -0.36,
            0.80,
            uv=(x, y, x + 2, y + 2),
            edge="carving/red_oak",
        )
    for x, y in product((0, 1), repeat=2):

        def corner(v, w):
            return (
                16 - v - w if x else v,
                16 - v - w if y else v,
                16 - v if x else v + w,
                16 - v if y else v + w,
            )

        p("up", "exposed tenon", corner(0.74, 1.71), -0.09, 0.10, uv=corner(1.08, 0.77))
        tool(b, "up", "peg end", corner(1.29, 0.61), -0.17, -0.07, "walnut")
    for f in HORIZ:
        apron(b, f, 2.07)
        for x in (1.33, 9.08):
            tool(
                b,
                f,
                "tenoned runner",
                (x, 3.81, x + 5.59, 4.47),
                0.33,
                0.85,
                "oiled_oak",
                walls="tb",
            )
            tool(
                b,
                f,
                "foot brace",
                (x, 13.52, x + 5.59, 14.67),
                0.28,
                0.85,
                "maple_tip",
                walls="tb",
            )
        for x in (1.51, 13.85):
            tool(
                b, f, "shoulder pin", (x, 3.89, x + 0.52, 4.39), 0.08, 0.33, "burnished"
            )
        p(f, "middle stile", (7.03, 2.07, 8.97, 14.84), 0.06, 0.85)
        p(f, "joinery block", (6.48, 1.72, 9.52, 3.39), -0.08, 0.13)
        if b.t[f].endswith("_front"):
            craft_front(b, f)
        else:
            craft_flank(b, f)
    b.finish(d, ledger)
    direct_state(d, b.name)
    direct_item(d, b.name)
