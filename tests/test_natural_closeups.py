"""Continuity, PBR and solid-section tests for the natural close-ups."""

import io
import json
from pathlib import Path
import sys
import unittest

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from contacts import ROOT, patch, repeat_block
from karst import BANDS, dripstone
from models import entry
from partcheck import validate_shell
from pbr import maps
from sediment import STRATA, colour, deposits


class TerrainCloseups(unittest.TestCase):
    def test_match_all_ten_native_sections_without_changing_states(self):
        d, ledger = {}, {}
        self.assertEqual(len(dripstone(d, ledger)), 10)
        self.assertFalse(any("/blockstates/" in k for k in d))
        for shape in BANDS:
            up, down = [
                json.loads(d[entry("block/pointed_dripstone_" + axis + "_" + shape)])
                for axis in ("up", "down")
            ]
            for m in (up, down):
                validate_shell(m, solid=False)
                # All four horizontal silhouettes must agree with each
                # solid section. Missing returns are visible above eye level.
                for el in m["elements"]:
                    y = (el["from"][1] + el["to"][1]) / 2
                    same = [e for e in m["elements"] if e["from"][1] < y < e["to"][1]]
                    self.assertEqual(len(same), 5)
                    for axis, lo, hi in ((0, "west", "east"), (2, "north", "south")):
                        other = 2 - axis
                        edges = sorted(
                            {e[k][other] for e in same for k in ("from", "to")}
                        )
                        for a, b in zip(edges, edges[1:]):
                            ray = [
                                e
                                for e in same
                                if e["from"][other] < (a + b) / 2 < e["to"][other]
                            ]
                            self.assertIn(
                                lo, min(ray, key=lambda e: e["from"][axis])["faces"]
                            )
                            self.assertIn(
                                hi, max(ray, key=lambda e: e["to"][axis])["faces"]
                            )
            for a, b in zip(up["elements"], down["elements"], strict=True):
                self.assertAlmostEqual(a["from"][1] + b["to"][1], 16)
                self.assertAlmostEqual(a["to"][1] + b["from"][1], 16)
            self.assertEqual(
                max(e["to"][1] for e in up["elements"]), 11 if shape == "tip" else 16
            )
        for a, b in (
            ("base", "middle"),
            ("base", "frustum"),
            ("middle", "middle"),
            ("middle", "frustum"),
            ("frustum", "tip"),
            ("frustum", "tip_merge"),
        ):
            self.assertEqual(BANDS[a][-1][1], BANDS[b][0][1])

    def test_different_pigments_can_share_a_single_height(self):
        depth, tone = deposits("gravel")
        flat = depth == depth.max()
        self.assertGreater(tone[flat].max(), 0)
        self.assertLess(tone[flat].min(), 0)
        self.assertLess(np.ptp(deposits("snow")[0]), np.ptp(depth))

    def test_nine_tiles_reproduce_one_continuous_surface(self):
        for tile in STRATA:
            d = {}
            name = {"grass_block_top": "grass_block", "snow": "snow_block"}.get(
                tile, tile
            )
            repeat_block(d, name, tile, carved=True)
            directory = ROOT + "30_field/" + tile + "/"
            field = Image.fromarray(colour(tile, patch(tile)))
            channels = maps(directory + "0.png", field, grove=True, carved=True)
            for suffix in ("", "_s", "_n"):

                def read(blob):
                    return np.asarray(Image.open(io.BytesIO(blob)))

                pieces = [
                    read(d[directory + str(i) + suffix + ".png"]) for i in range(9)
                ]
                section = np.vstack([np.hstack(pieces[i : i + 3]) for i in (0, 3, 6)])
                truth = (
                    read(channels[directory + "0" + suffix + ".png"])
                    if suffix
                    else np.asarray(field)
                )
                np.testing.assert_array_equal(section, truth)
                if suffix == "_n":
                    np.testing.assert_array_equal(section[:, :, 3], deposits(tile)[0])
                if suffix == "_s":
                    self.assertTrue((section[:, :, 1] < 230).all())
                    self.assertTrue((section[:, :, 3] == 255).all())
