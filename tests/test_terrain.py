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

    def test_border_manifest_freezes_each_pair_and_face(self):
        # Independent reference matrix. Mud receives every other overworld
        # ground material. End stone only carries its own continuous field.
        caps = "snow_block grass_block moss_block podzol mycelium".split()
        sediment = "rooted_dirt coarse_dirt dirt gravel sand red_sand clay".split()
        rocks = (
            "stone andesite diorite granite tuff calcite deepslate cobblestone "
            "cobbled_deepslate blackstone basalt sandstone red_sandstone"
        ).split()
        overworld = caps + sediment + rocks + ["mud"]
        beyond = {
            "crimson_nylium",
            "warped_nylium",
            "netherrack",
            "soul_sand",
            "soul_soil",
            "end_stone",
        }
        self.assertEqual(TERRAIN, set(overworld) | beyond)
        wanted = {
            (a, b): "top" if a in caps else "all"
            for i, a in enumerate(overworld)
            for b in overworld[i + 1 :]
        }
        for source in ("crimson_nylium", "warped_nylium"):
            for target in ("netherrack", "blackstone", "basalt"):
                wanted[source, target] = "top"
        for target in ("blackstone", "basalt", "soul_sand", "soul_soil"):
            wanted["netherrack", target] = "all"
        for brick in BRICKS:
            wanted[brick, brick] = "all"
        current = {
            (key, target): row["border"]["faces"]
            for key, row in self.states.items()
            for target in row.get("border", {}).get("onto", [])
        }
        self.assertEqual(current, wanted)
        self.assertEqual(len(wanted), 340)
        self.assertEqual(sum(v == "top" for v in current.values()), 121)

    def test_reject_changes_even_when_both_ids_are_allowed(self):
        def archive(key, old, new):
            out = io.BytesIO()
            with ZipFile(out, "w") as z:
                z.writestr("pack.mcmeta", descriptor("grove-stack", True, carved=True))
                for path, value in self.d.items():
                    if path == key:
                        if old is None:
                            continue
                        self.assertIn(old, value)
                        value = value.replace(old, new)
                    if path.endswith(".properties"):
                        z.writestr(path, value)
            return out

        for suffix, old, new in (
            ("02_top/grass_block_top", b"faces=top", b"faces=all"),
            ("02_top/grass_block_top", b" granite ", b" end_stone "),
            ("02_top/grass_block_top", b" dirt ", b" "),
            ("22_mortar/bricks", b"connect=block", b"connect=tile"),
            ("22_mortar/bricks", b"orient=NONE", b"connectTiles=stone_bricks"),
            ("22_mortar/bricks", b"<skip>", b"0"),
            ("30_field/grass_block_top", b"faces=top", b"faces=all"),
            ("30_field/stone", b"matchTiles=stone", b"matchTiles=oak_planks"),
            ("30_field/stone", None, None),
            ("30_field/mud", b"height=3", b"height=2"),
        ):
            with self.subTest(path=suffix, option=old):
                path = next(
                    k
                    for k in self.d
                    if k.endswith("/" + suffix + "/surface.properties")
                )
                with self.assertRaises(ValueError):
                    check_contacts(archive(path, old, new))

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
