"""Regression tests for folded paper, timber, dyed fluids and signal overlays."""

from collections import Counter
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from apothecary import VESSELS, cauldrons
from benches import ATLAS, stock
from bookcase import shelves
from glassware import FLASKS, glassware
from local import a, ts
from models import entry
from partcheck import validate_shell
from profiles import signals
from test_carving import fixture, read
from trades import stations
from validate import redstone


class Closeups(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d, cls.ledger = {}, {}
        with patch("blocks.resolve", fixture):
            stock(cls.d)
            stations(cls.d, cls.ledger)
            shelves(cls.d, cls.ledger)
            cauldrons(cls.d, cls.ledger)
            glassware(cls.d)

    def parts(self, key):
        return self.ledger[key]["components"]

    def model(self, key):
        return json.loads(self.d[entry(key)])

    def test_loom_wraps_seven_separate_warp_runs(self):
        parts = self.parts("loom")
        self.assertEqual(parts["warp"], 14)
        self.assertEqual(parts["wrapped end"], 14)
        self.assertEqual(parts["warp return"], 7)
        self.assertEqual(parts["wound thread"], 7)
        angles = [
            e["rotation"]
            for e in self.model("block/loom")["elements"]
            if "rotation" in e
        ]
        self.assertEqual(len(angles), 14)
        self.assertTrue(
            all(v["axis"] == "x" and abs(v["angle"]) in (22.5, 45) for v in angles)
        )

    def test_map_folds_share_both_art_and_physical_edges(self):
        west, south, top = (ATLAS["coast_" + side] for side in ("west", "south", "top"))
        self.assertEqual(top[-1], south[0])
        self.assertEqual("".join(row[0] for row in top), west[0])
        self.assertEqual([r[-1] for r in west], [r[0] for r in south])
        m = self.model("block/cartography_table")
        corners = {}
        for e in m["elements"]:
            for f, face in e["faces"].items():
                tex = m["textures"][face["texture"][1:]]
                if tex.startswith("block/carving/coast_"):
                    self.assertEqual(face["uv"], [0, 0, 16, 16])
                    corners[f] = (e["from"][0], e["to"][1], e["to"][2])
        self.assertEqual(set(corners), {"up", "south", "west"})
        self.assertEqual(len(set(corners.values())), 1)
        x, y, z = corners["up"]
        self.assertTrue(x < 0 and y > 16 and z > 16)
        self.assertEqual(self.parts("cartography_table")["map binding"], 4)

    def test_covers_enclose_recessed_paper_and_straps_wrap_around(self):
        main = self.parts("bookshelf")
        self.assertEqual(main["board cover"], 2 * main["spine"])
        self.assertEqual(main["spine"], main["paper block"])
        self.assertEqual(main["leaning volume"], main["turned pages"])
        slots = [
            k for k in self.ledger if k.startswith("chiseled_bookshelf_occupied_slot_")
        ]
        self.assertEqual(len(slots), 6)
        self.assertNotIn("paper block", self.parts("chiseled_bookshelf"))
        projections = {}
        for key in slots:
            parts = self.parts(key)
            self.assertEqual(
                [
                    parts[name]
                    for name in (
                        "board cover",
                        "paper block",
                        "gilt label",
                        "strap return",
                        "ribbon",
                    )
                ],
                [2, 1, 1, 2, 1],
            )
            elements = self.model("block/" + key)["elements"]
            pages = [
                e
                for e in elements
                if e["faces"].get("up", {}).get("texture") == "#m_carving_white_paper"
            ]
            self.assertEqual(len(pages), 1)
            projections[key] = min(e["from"][2] for e in elements)
            self.assertGreater(pages[0]["from"][2], projections[key])
        self.assertTrue(min(projections, key=projections.get).endswith("bottom_mid"))

    def test_all_eight_kettles_track_native_levels_from_bottom(self):
        levels = {}
        for kind, suffixes in VESSELS.items():
            rules = json.loads(self.d[a + "blockstates/" + kind + ".json"])["variants"]
            self.assertEqual(len(rules), len(suffixes))
            for i, suffix in enumerate(suffixes):
                key = kind + suffix
                level = i + 1 if suffix else (3 if kind == "lava_cauldron" else 0)
                self.assertEqual(
                    rules["level=" + str(i + 1) if suffix else ""]["model"],
                    "block/" + key,
                )
                p = self.parts(key)
                self.assertEqual(p.get("gauge contents", 0), 2 * level)
                self.assertEqual(p.get("gauge void", 0), 2 * (3 - level))
                self.assertEqual(p.get("gauge highlight", 0), 2 * level)
                m = self.model("block/" + key)
                heights = Counter(
                    e["from"][1]
                    for e in m["elements"]
                    if any(
                        f["texture"].startswith("#m_carving_gauge_")
                        for f in e["faces"].values()
                    )
                )
                self.assertTrue(all(v == 2 for v in heights.values()))
                self.assertEqual(len(heights), level)
                if level in levels:
                    self.assertEqual(heights, levels[level])
                levels[level] = heights
        self.assertEqual(set(levels), {0, 1, 2, 3})
        self.assertEqual(
            [sorted(levels[i]) for i in range(4)],
            [sorted(levels[3])[:i] for i in range(4)],
        )

    def test_only_liquid_and_meniscus_take_the_potion_colour(self):
        self.assertEqual(len(FLASKS), 8)
        for name in FLASKS:
            m = self.model("item/" + name)
            self.assertGreater(validate_shell(m, solid=False), 0)
            tinted = Counter()
            for e in m["elements"]:
                for f in e["faces"].values():
                    tex = m["textures"][f["texture"][1:]]
                    self.assertIn(ts + tex + ".png", self.d)
                    if "tintindex" in f:
                        self.assertEqual(f["tintindex"], 0)
                        tinted[tex.split("/")[-1]] += 1
            dyeable = name in ("potion", "splash_potion", "lingering_potion")
            self.assertEqual(tinted, {"draught": 6, "surface": 6} if dyeable else {})
            self.assertEqual(
                any("rotation" in e for e in m["elements"]), name == "splash_potion"
            )

    def test_only_lava_emits_and_only_metal_conducts(self):
        def surface(name):
            return tuple(int(c) for c in read("carving/" + name)[1][0, 0])

        for name in (
            "linen",
            "coast_top",
            "book_teal",
            "float_glass",
            "gauge_ice",
            "gauge_water",
        ):
            _, f0, _, alpha = surface(name)
            self.assertLess(f0, 230)
            self.assertEqual(alpha, 255)
        self.assertLess(surface("gauge_lava")[3], 255)
        self.assertLess(surface("hoop_iron")[0], surface("rim_iron")[0])
        self.assertEqual(surface("hoop_iron")[1], 230)
        self.assertEqual(surface("burnished")[1], 231)

    def test_readouts_cannot_replace_the_kettle_models(self):
        for dual in (False, True):
            d = {}
            signals(d, dual, carved=True)
            self.assertFalse(any("cauldron" in key for key in d))
            self.assertFalse(
                any("/optifine/" in key or "/shaders/" in key for key in d)
            )

            def parts(name):
                return json.loads(d[a + "blockstates/" + name + ".json"])["multipart"]

            self.assertEqual(redstone(parts("redstone_wire")), 1296)
            # A raised centre in the supported stack projects a little
            # under half a texel. The display must clear it on all sides.
            for value in range(16):
                plate = json.loads(d[entry(f"block/glade/target_meter_{value}")])
                validate_shell(plate, solid=False)
                outside = {
                    "south": (2, 1),
                    "north": (2, -1),
                    "east": (0, 1),
                    "west": (0, -1),
                }
                for e in plate["elements"]:
                    normal = {f["cullface"] for f in e["faces"].values()}
                    self.assertEqual(len(normal), 1)
                    axis, sign = outside[normal.pop()]
                    position = e["to" if sign == 1 else "from"][axis]
                    self.assertGreater((position - 8) * sign, 8.50)
            for name, prop, count in (
                ("composter", "level", 9),
                ("target", "power", 16),
                ("note_block", "note", 25),
            ):
                values = [
                    int(p["when"][prop])
                    for p in parts(name)
                    if p.get("when") and p["apply"]["model"].startswith("block/glade/")
                ]
                self.assertEqual(sorted(values), list(range(count)))
        legacy = {}
        signals(legacy, False)
        self.assertTrue(
            all(a + "blockstates/" + k + ".json" in legacy for k in VESSELS)
        )
