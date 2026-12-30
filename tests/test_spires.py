"""Measure actual joint positions instead of trusting part counts alone."""

import io
import json
import sys
from pathlib import Path
import unittest
from unittest.mock import patch

from PIL import Image
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from local import base
from models import entry
from pbr import maps
from spires import BUDS, bloom, sugar, outlet, CANE


class StemsAndCrystals(unittest.TestCase):
    def test_stems_run_full_height_and_sheaths_are_folded_at_the_knee(self):
        d = {}
        with patch("spires.sample", return_value=[1, 0, 2, 16]):
            sugar(d)
        parts = json.loads(d[entry("block/sugar_cane")])["elements"]
        sticks = [e for e in parts if e["from"][1] == 0 and e["to"][1] == 16]
        self.assertEqual(
            [
                (
                    round(0.5 * (p["from"][0] + p["to"][0])),
                    round(0.5 * (p["from"][2] + p["to"][2])),
                )
                for p in sticks
            ],
            list(CANE),
        )
        blades = [e["rotation"] for e in parts if "rotation" in e]
        self.assertEqual(len(blades), 16)
        for a, b in zip(blades[::2], blades[1::2]):
            np.testing.assert_allclose(
                outlet(a["origin"], a["axis"], a["angle"], 1.78), b["origin"]
            )
            tip = outlet(b["origin"], b["axis"], b["angle"], 1.54)
            self.assertTrue(all(0.12 < x < 15.88 for x in tip), tip)
        for e in parts:
            self.assertTrue(all(f["tintindex"] == 0 for f in e["faces"].values()))

    def test_four_facets_share_one_apex_in_all_growth_stages(self):
        d = {}
        bloom(d)
        heights = []
        inventory = []
        for i, key in enumerate(BUDS):
            obj = json.loads(d[entry("block/" + key)])
            stem, *parts = obj["elements"]
            self.assertEqual(len(parts), 4 + 4 * i)
            tops = []
            for face in parts[:4]:
                pivot = face["rotation"]
                span = face["to"][1] - face["from"][1]
                top = outlet(pivot["origin"], pivot["axis"], pivot["angle"], span)
                np.testing.assert_allclose([top[0], top[2]], [8, 8], atol=1e-5)
                self.assertGreater(top[1], stem["to"][1])
                tops.append(top[1])
            self.assertLess(np.ptp(tops), 1e-5)
            heights.append(tops[0])
            inventory.append(tops[0] * obj["display"]["gui"]["scale"][0])
            for shaft, cap in zip(parts[4::2], parts[5::2]):
                start = shaft["rotation"]
                end = cap["rotation"]
                self.assertEqual(abs(start["angle"] - end["angle"]), 45)
                np.testing.assert_allclose(
                    outlet(
                        start["origin"], start["axis"], start["angle"], shaft["to"][1]
                    ),
                    end["origin"],
                )
        for seq in (heights, inventory):
            self.assertTrue((np.diff(seq) > 0).all())
        self.assertGreater(inventory[0], 6)
        self.assertLess(inventory[-1], 14)

    def test_tips_are_reflective_dielectrics_not_emitters(self):
        d = {}
        bloom(d)
        path = base + "tending/amethyst_tip.png"
        im = Image.open(io.BytesIO(d[path])).convert("RGBA")
        mask = np.asarray(im)[..., 3] > 0
        self.assertTrue(np.array_equal(mask, mask[:, ::-1]))
        self.assertTrue((np.diff(mask.sum(axis=1)) >= 0).all())
        data = maps(path, im, grove=True, carved=True)
        spec = np.asarray(Image.open(io.BytesIO(data[path[:-4] + "_s.png"])))
        self.assertTrue((spec[mask, 1] == 12).all())
        self.assertGreater(spec[mask, 0].min(), 175)
        self.assertTrue((spec[..., 3] == 255).all())


if __name__ == "__main__":
    unittest.main()
