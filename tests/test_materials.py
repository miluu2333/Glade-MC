"""Regression checks for features that need both custom geometry and texture data."""

import io
import itertools
import json
import sys
import unittest
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from circuits import circuits
from compat import redwire
from gear import materials
from kilns import kilns
from local import a, base, ts
from minerals import minerals
from models import entry
from seasons import seasons
from pbr import maps
from tracks import tracks
from validate import matches


def tile(buf):
    return Image.open(io.BytesIO(buf)).convert("RGBA")


class VisualTests(unittest.TestCase):
    def test_no_detached_hand_and_head_caps(self):
        values = {}
        materials(values)
        for kind in ("diamond", "gold", "iron", "netherite", "leather", "chainmail"):
            sheet = tile(values[ts + "models/armor/" + kind + "_layer_1.png"])
            self.assertEqual(sheet.size, (64, 32))
            for rect in [(48, 16, 52, 20), (16, 0, 24, 8), (40, 28, 56, 32)]:
                self.assertIsNone(sheet.crop(rect).getbbox(), (kind, rect))
            self.assertIsNotNone(sheet.crop((8, 16, 12, 20)).getbbox(), kind)
            self.assertIsNotNone(sheet.crop((20, 20, 28, 27)).getbbox(), kind)

    def test_pitches_and_components(self):
        d = {}
        circuits(d)
        rules = json.loads(d[a + "blockstates/note_block.json"])["multipart"]
        self.assertEqual([int(r["when"]["note"]) for r in rules[1:]], list(range(25)))
        for name, expected in (("repeater_", 16), ("comparator", 4)):
            self.assertEqual(
                len([key for key in d if key.startswith(entry("block/" + name)[:-5])]), expected
            )

    def test_conductor_ends(self):
        d = {}
        redwire(d)
        rules = json.loads(d[a + "blockstates/redstone_wire.json"])["multipart"]
        for values in itertools.product(("none", "side", "up"), repeat=4):
            state = dict(zip(("north", "east", "south", "west"), values), power="12")
            models = [r["apply"] for r in rules if matches(r["when"], state)]
            for i, v in enumerate(values):
                ends = [
                    m["model"].split("/")[-1]
                    for m in models
                    if m.get("y", 0) == 90 * i and "/trace" in m["model"]
                ]
                self.assertCountEqual(
                    ends, {"none": ["trace_cap"], "side": ["trace"], "up": ["trace", "trace_up"]}[v]
                )
        for k in range(16):
            model = json.loads(d[entry("block/glade/redstone_signal_" + str(k))])
            wire, text = model["elements"]
            self.assertGreater(wire["to"][1] - wire["from"][1], 0.6)
            self.assertLess(wire["to"][1], text["from"][1])
            for axis in (0, 2):
                self.assertLessEqual(wire["from"][axis], text["from"][axis])
                self.assertGreaterEqual(wire["to"][axis], text["to"][axis])

    def test_single_readout(self):
        values = {}
        redwire(values)
        seen = set()
        for k in range(16):
            im = tile(values[base + "glade/redstone_signal_" + str(k) + ".png"])
            x, y, x2, y2 = im.getbbox()
            self.assertEqual((y, y2), (6, 26))
            self.assertGreaterEqual(x, 2)
            self.assertLessEqual(x2, 30)
            seen.add(im.tobytes())
        self.assertEqual(len(seen), 16)

    def test_shaped_normals(self):
        values = {}
        materials(values)
        for k in ("diamond", "gold", "iron", "netherite"):
            path = ts + "models/armor/" + k + "_layer_1"
            im = tile(values[path + ".png"])
            output = maps(path + ".png", im, None)
            n = tile(output[path + "_n.png"])
            self.assertLess(n.getpixel((20, 24))[0], 115)
            self.assertGreater(n.getpixel((27, 24))[0], 141)
            self.assertEqual(n.getpixel((22, 20))[:2], (128, 128))
            self.assertEqual(n.getchannel("A").getextrema(), (255, 255))

    def test_tracks(self):
        d = {}
        tracks(d)
        self.assertEqual(len(d), 22)
        for path, buf in d.items():
            elems = json.loads(buf)["elements"]
            self.assertGreater(len(elems), 4)
            for e in elems:
                self.assertTrue(all(l < h for l, h in zip(e["from"], e["to"])), path)
                if "_raised_" in path:
                    r = e["rotation"]
                    self.assertEqual(r["angle"], 45 if path.endswith("_ne.json") else -45)
                    self.assertTrue(r["rescale"])

    def test_veins_and_edges(self):
        d = {}
        minerals(d)
        states = [path for path in d if "/blockstates/" in path]
        self.assertEqual(len(states), 18)
        for path in states:
            tiles = []
            for variant in json.loads(d[path])["variants"][""]:
                model = json.loads(d[entry(variant["model"])])
                tex = tile(d[ts + model["textures"]["all"] + ".png"])
                self.assertEqual(tex.getchannel("A").getextrema(), (255, 255))
                tiles.append(tex.tobytes())
            self.assertEqual(len(set(tiles)), 3, path)

    def test_burn_cycle(self):
        d = {}
        kilns(d)
        for stem in ("furnace_front", "blast_furnace_front"):
            face = tile(d[base + stem + "_on.png"])
            frames = [face.crop((0, y, 16, y + 16)) for y in range(0, 128, 16)]
            self.assertGreaterEqual(len({x.tobytes() for x in frames}), 5)
            self.assertEqual(len({x.crop((0, 0, 16, 6)).tobytes() for x in frames}), 1)
            self.assertNotIn(base + stem + ".png.mcmeta", d)

    def test_botany_and_biomes(self):
        for overlay in (True, False):
            d = {}
            seasons(d, overlay)
            self.assertEqual(base + "birch_leaves.png" in d, not overlay)
            if overlay:
                self.assertFalse(any("cherry_blossom" in p for p in d))
            for age in (6, 7):
                models = [
                    json.loads(v)
                    for k, v in d.items()
                    if k.startswith(entry("block/wheat_stage" + str(age))[:-5])
                ]
                self.assertEqual(len(models), 5)
                self.assertGreaterEqual(len({model["elements"][0]["to"][1] for model in models}), 4)
            for i in range(1, 5):
                self.assertIn(entry("block/pink_petals_" + str(i)), d)
