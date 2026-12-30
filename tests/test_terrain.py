"""Regression checks for the scoped transitions of the next design."""

import io
import json
import re
from zipfile import ZipFile
from pathlib import Path
import sys
import unittest

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from courses import LAYOUTS
from connections import BLEED
from shore import KINDS, contact_pixels
from grove import descriptor
from local import a
from models import entry
from terrain import BRICKS, TERRAIN, bedding, natural_contacts, check_contacts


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
            if rules["method"] == "overlay":
                self.assertNotEqual(rules["connectBlocks"], "mud")
                if rules["connectBlocks"] in {"sand", "stone", "red_sandstone", "clay"}:
                    self.assertIn("mud", rules["matchBlocks"].split())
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

    def test_placement_and_inventory_use_the_same_joint_bed(self):
        for name in BRICKS:
            states = json.loads(self.d[a + "blockstates/" + name + ".json"])
            item = json.loads(self.d[entry("item/" + name)])
            self.assertEqual(states["variants"][""]["model"], "block/" + name)
            self.assertEqual(item["parent"], "block/" + name)

    def test_contact_pixel_contours_never_paint_the_centre(self):
        rgb = np.full((16, 16, 3), 124, dtype=np.uint8)
        for name in KINDS:
            self.assertIn(name, TERRAIN)
            for shape in BLEED:
                band = contact_pixels(name, shape, rgb)
                self.assertFalse(band[5:-5, 5:-5, 3].any(), (name, shape))
                self.assertTrue(band[..., 3].any())
                self.assertEqual(set(np.unique(band[..., 3])), {0, 255})
            left = contact_pixels(name, "l", rgb)[..., 3]
            both = contact_pixels(name, "lr", rgb)[..., 3]
            self.assertTrue(np.array_equal(left[:, :8], both[:, :8]))
            self.assertFalse(left[:, 5:].any())

    def test_finished_pack_and_legacy_overlay_filter(self):
        desc = descriptor("grove-stack", True, carved=True)
        spec = json.loads(desc)["filter"]["block"][0]
        for pair in (
            "coarse_dirt/coarse_dirt",
            "dirt/dirt",
            "grass_block/grassoverlay",
        ):
            self.assertRegex(
                "optifine/ctm/overlays/" + pair + ".properties",
                re.compile(spec["path"]),
            )
        self.assertIsNone(
            re.fullmatch(spec["path"], "optifine/ctm/cattails/0.properties")
        )
        pack = io.BytesIO()
        with ZipFile(pack, "w") as z:
            z.writestr("pack.mcmeta", desc)
            for k, v in self.d.items():
                z.writestr(k, v)
        result = check_contacts(pack)
        self.assertEqual(result["linked_pairs"], 335)
        self.assertEqual(result["terrain"], 32)
        self.assertEqual(result["fields"], 17)
        self.assertEqual(result["mortar"], sorted(BRICKS))
        with ZipFile(pack, "a") as z:
            z.writestr(
                a + "optifine/ctm/test/bad.properties",
                "method=overlay\nmatchBlocks=oak_planks\nconnectBlocks=dirt",
            )
        with self.assertRaisesRegex(ValueError, "bad.properties"):
            check_contacts(pack)
