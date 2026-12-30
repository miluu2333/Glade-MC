"""Tests use small synthetic masks and geometry. They require no game installation."""

import io
import json
import sys
import unittest
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from atelier import hardware
from circuits import gauges
from connections import BORDERS, BLEED, connected, fringe
from flow import flow
from garden import berries
from local import a, base, ts
from models import entry
from pbr import maps
from profiles import rails
from validate import matches


def pair(key, colour, spot):
    im = Image.new("RGBA", (16, 16), colour)
    im.putpixel((7, 7), spot)
    data = maps(key + ".png", im, natural=True)
    return [Image.open(io.BytesIO(data[key + f"_{ch}.png"])).convert("RGBA") for ch in "ns"]


class SurfaceTests(unittest.TestCase):
    def test_metal_only_on_ore(self):
        n, s = pair(base + "gold_ore", (101, 101, 101, 255), (253, 205, 61, 255))
        self.assertEqual(s.getpixel((7, 7))[1:], (231, 0, 255))
        self.assertEqual(s.getpixel((6, 6))[1:], (10, 32, 255))
        self.assertGreater(n.getpixel((7, 7))[3] - n.getpixel((6, 6))[3], 30)

    def test_patina_is_diffuse(self):
        n, s = pair(base + "exposed_copper", (206, 107, 77, 255), (74, 149, 129, 255))
        self.assertLess(s.getpixel((7, 7))[0], 125)
        self.assertEqual(s.getpixel((5, 5))[1], 234)

    def test_iron_and_vines(self):
        n, s = pair(ts + "entity/iron_golem/iron_golem", (177, 175, 172, 255), (89, 126, 32, 255))
        self.assertEqual(s.getpixel((7, 7))[1], 10)
        self.assertEqual(s.getpixel((5, 5))[1], 230)

    def test_cast_faces_and_edges(self):
        key = ts + "entity/iron_golem/iron_golem"
        im = Image.new("RGBA", (128, 128), (181, 177, 166, 255))
        im.putpixel((12, 52), (100, 132, 51, 255))
        data = maps(key + ".png", im, natural=True)
        n, s = [Image.open(io.BytesIO(data[key + f"_{ch}.png"])) for ch in "ns"]
        self.assertGreater(n.getpixel((20, 51))[1], 150)
        self.assertLess(n.getpixel((20, 62))[1], 106)
        self.assertLess(n.getpixel((11, 57))[0], 110)
        self.assertGreater(n.getpixel((28, 57))[0], 146)
        self.assertEqual(s.getpixel((12, 52))[1], 10)
        self.assertLess(s.getpixel((12, 52))[0], 70)
        self.assertTrue(all(abs(v - 128) < 7 for v in n.getpixel((12, 52))[:2]))
        self.assertEqual(n.getpixel((11, 51))[3], 255)

    def test_blade_and_grip(self):
        n, s = pair(ts + "item/iron_sword", (177, 175, 172, 255), (211, 208, 203, 255))
        self.assertEqual(s.getpixel((2, 13))[1], 10)
        self.assertEqual(s.getpixel((10, 5))[1], 230)
        self.assertLess(n.getpixel((9, 5))[0], 128)
        self.assertGreater(n.getpixel((11, 5))[0], 128)

    def test_all_display_states(self):
        d = {}
        gauges(d)
        for name, count, prop in (
            ("composter", 9, "level"),
            ("target", 16, "power"),
            ("water_cauldron", 4, "level"),
            ("powder_snow_cauldron", 4, "level"),
            ("lava_cauldron", 1, None),
            ("cauldron", 1, None),
        ):
            rules = json.loads(d[a + "blockstates/" + name + ".json"])["multipart"]
            for value in range(int(count == 4), count):
                active = [
                    r["apply"]["model"] for r in rules if matches(r.get("when", {}), {prop: str(value)})
                ]
                meters = [k for k in active if "_meter_" in k]
                self.assertEqual(len(meters), 1)
                self.assertIn(entry(meters[0]), d)
                self.assertEqual(len(active), 3 if name == "composter" and value else 2)

    def test_berries_attach_to_both_diagonals(self):
        d = {}
        berries(d)
        self.assertEqual(len(d), 2)
        for age, expected in ((2, 6), (3, 17)):
            data = json.loads(d[entry(f"block/sweet_berry_bush_stage{age}")])
            self.assertEqual(len(data["elements"]), 2 + expected)
            for v in data["elements"]:
                if len(v["faces"]) == 6:
                    self.assertLess(v["from"][2], 8)
                    self.assertGreater(v["to"][2], 8)
                    self.assertLess(v["from"][1], v["to"][1])

    def test_flow_markers_are_stable(self):
        d = {}
        flow(d)
        self.assertEqual(len(d), 4)
        for kind, frames in (("water", 32), ("lava", 16)):
            im = Image.open(io.BytesIO(d[base + kind + "_flow.png"]))
            self.assertEqual(im.size, (32, 32 * frames))
            self.assertEqual(len({im.getpixel((15, i * 32 + 19)) for i in range(frames)}), 1)
            self.assertGreater(len({im.getpixel((7, i * 32 + 6)) for i in range(frames)}), 2)
            self.assertGreater(im.getpixel((15, 19))[1], im.getpixel((12, 19))[1])

    def test_joins(self):
        d = {}
        connected(d, "glass", "aadaff")
        fringe(d, "snow_block", "efefef", "dirt grass_block")
        self.assertEqual(len(set(BORDERS)), 47)
        self.assertEqual(len(set(BLEED)), 17)
        self.assertEqual(sum(k.endswith(".png") for k in d), 64)
        self.assertIsNone(
            Image.open(io.BytesIO(next(v for k, v in d.items() if k.endswith("/26.png")))).getbbox()
        )

    def test_rail_and_iron_fit(self):
        d = {}
        rails(d)
        self.assertEqual(len(d), 22)
        hardware(d)
        rules = json.loads(d[a + "blockstates/iron_bars.json"])["multipart"]
        self.assertEqual(len(rules), 5)
        for k, v in d.items():
            if "/models/" not in k:
                continue
            for e in json.loads(v)["elements"]:
                self.assertTrue(all(a < b for a, b in zip(e["from"], e["to"])), k)
                self.assertTrue(e["faces"], k)
