"""Regression checks for the scoped transitions of the next design."""

import io
from pathlib import Path
import sys
import unittest

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from courses import LAYOUTS
from terrain import BRICKS, TERRAIN, bedding, natural_contacts


class TransitionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = {}
        cls.forbidden = set(
            "barrel oak_slab oak_planks iron_block crafting_table glass glass_pane copper_grate diamond_ore furnace ice polished_andesite".split()
        )
        cls.states = natural_contacts(
            cls.d, dict.fromkeys(TERRAIN | set(BRICKS) | cls.forbidden, "cube")
        )

    def test_actual_ctm_files_stay_in_scope(self):
        used = set()
        for k, v in self.d.items():
            if not k.endswith(".properties"):
                continue
            rules = dict(row.split("=", 1) for row in v.decode().splitlines())
            applies = set(rules["matchBlocks"].split()) | set(
                rules.get("connectBlocks", "").split()
            )
            self.assertTrue(
                applies <= TERRAIN or (len(applies) == 1 and applies <= BRICKS.keys()),
                k,
            )
            used.update(applies)
            if rules["method"] == "overlay_ctm":
                files = rules["tiles"].split()
                self.assertEqual(len(files), 47)
                self.assertEqual(files[0], "<skip>")
                for token in set(files) - {"<skip>"}:
                    data = self.d[k.rsplit("/", 1)[0] + "/" + token + ".png"]
                    self.assertEqual(Image.open(io.BytesIO(data)).size, (16, 16))
        self.assertEqual(used, TERRAIN | set(BRICKS))
        for block in self.forbidden:
            self.assertEqual(self.states[block]["transition"], "none")

    def test_only_matching_mortar_receives_colour(self):
        y, x = np.indices((16, 16))
        self.assertEqual(
            set(BRICKS),
            {
                "stone_bricks",
                "bricks",
                "mossy_stone_bricks",
                "deepslate_bricks",
                "mud_bricks",
            },
        )
        for key in BRICKS:
            self.assertFalse(bedding(key, "lrtb").any())
            ink = bedding(key, "-")[:, :, 3] > 0
            self.assertTrue(ink.any())
            self.assertFalse((ink & ~LAYOUTS[key].joints(x, y)).any())
            self.assertFalse(ink[2:14, 2:14].any())
            self.assertFalse(bedding(key, "ltb")[:, :2].any())
