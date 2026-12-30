"""Colour names and graphic motifs must not change physical properties."""

import io
from pathlib import Path
import sys
import unittest

import numpy as np
from PIL import Image


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from local import ts
from pbr import carved_key, pbr
from household import stock


def maps(name, image=None, *, animated=False):
    if image is None:
        image = Image.new("RGBA", (16, 16), (197, 159, 90, 255))
    return tuple(
        np.array(Image.open(io.BytesIO(data)).convert("RGBA"))
        for data in pbr(ts + name + ".png", image, animated, grove=True, carved=True)
    )


class Colour(unittest.TestCase):
    def test_light_is_a_dye_adjective_only_for_two_families(self):
        for name in [
            "block/light_00",
            "block/redstone_lamp_on",
            "block/lightning_rod_on",
            "item/light_15",
            "block/light_blueprint",
            "block/blue_candle_lit",
        ]:
            self.assertEqual(carved_key(name + ".png"), name + ".png")
        for dye in ("blue", "gray"):
            for ext in ("_wool.png", ".png"):
                self.assertEqual(
                    carved_key("block/light_" + dye + ext), "block/" + dye + ext
                )

    def test_decorative_blocks_do_not_emit_when_dyed(self):
        for dye in ("blue", "gray"):
            for suffix in (
                "wool",
                "shulker_box",
                "concrete",
                "concrete_powder",
                "terracotta",
                "glazed_terracotta",
                "stained_glass",
                "stained_glass_pane_top",
                "candle",
            ):
                stem = dye + "_" + suffix
                with self.subTest(stem=stem):
                    plain = maps("block/" + stem)
                    pale = maps("block/light_" + stem)
                    self.assertTrue((pale[1][..., 3] == 255).all())
                    np.testing.assert_array_equal(plain, pale)
        for folder in ("item/", "item/mb3d/", "sprite/unused/"):
            _, colour = maps(folder + "light_blue_dye")
            self.assertEqual(colour[0, 0, 2], 49)
            self.assertTrue((colour[..., 3] == 255).all())
        _, lamp = maps("item/light_09")
        self.assertTrue((lamp[..., 3] < 255).any())

    def test_pigment_and_pattern_stay_on_their_substrate(self):
        for kind in ("shield", "banner"):
            for design in ("flower", "bricks", "cross"):
                prefix = f"entity/{kind}/{design}"
                n, s = maps(prefix)
                self.assertEqual(stock(ts + prefix + ".png"), "fabric")
                self.assertTrue((s[..., 0] < 45).all())
                self.assertTrue((n[..., :2] == 128).all())
        for motif in ("blade", "angler", "heart"):
            _, pot = maps(f"entity/decorated_pot/{motif}_pottery_pattern")
            self.assertTrue((pot[..., 1] < 20).all())
            self.assertLess(pot[9, 4, 0], pot[0, 4, 0])
            self.assertLess(pot[0, 4, 0], 120)

    def test_heads_and_feet_share_wood_and_the_cloth_stays_matte(self):
        for dye in ("light_blue", "light_gray", "red"):
            for size in (64, 128):
                im = Image.new("RGBA", (size, size), (242, 237, 169, 255))
                n, s = maps("entity/bed/" + dye, im)
                r = size // 64
                self.assertTrue((s[..., 3] == 255).all())
                self.assertTrue((n[..., 3] == 255).all())
                for y in (14, 34):
                    self.assertLess(s[y * r, 12 * r, 0], 40)
                    self.assertGreater(s[y * r, 30 * r, 0], 60)
                    self.assertGreater(s[y * r, 0, 0], 60)
                self.assertGreater(s[5 * r, 55 * r, 0], 60)
                self.assertLess(s[4 * r, 12 * r, 0], 40)

    def test_only_the_hanging_straps_and_links_use_iron(self):
        for wood in ("oak", "warped", "bamboo", "cherry"):
            for r in (1, 2):
                im = Image.new("RGBA", (64 * r, 32 * r), (121, 128, 141, 255))
                _, simple = maps("entity/signs/" + wood, im)
                self.assertTrue((simple[..., 1] == 9).all())
                _, hanging = maps("entity/signs/hanging/" + wood, im)
                for x, y in ((7, 3), (22, 1), (26, 5), (1, 7), (18, 6)):
                    self.assertEqual(hanging[y * r, x * r, 1], 230)
                for x, y in ((8, 3), (26, 2), (22, 5), (1, 13), (18, 15)):
                    self.assertEqual(hanging[y * r, x * r, 1], 9)
                self.assertTrue((hanging[..., 3] == 255).all())


class Heat(unittest.TestCase):
    def test_petals_and_seeds_are_not_torches(self):
        for asset in (
            "block/torchflower",
            "block/torchflower_crop_stage1",
            "block/grove/bloom_torchflower",
            "item/glade/botany/torchflower",
            "item/torchflower_seeds",
            "item/spider_eye",
            "item/fermented_spider_eye",
        ):
            self.assertTrue((maps(asset)[1][..., 3] == 255).all(), asset)
        self.assertTrue((maps("block/torch")[1][..., 3] < 255).any())

    def test_wax_is_cool_below_the_wick_and_bright_when_lit(self):
        for prefix in ("", "light_blue_", "light_gray_", "black_", "red_"):
            stem = f"block/{prefix}candle"
            plain = maps(stem)[1]
            lit = maps(stem + "_lit")[1]
            self.assertTrue((plain[..., 3] == 255).all())
            self.assertTrue((lit[5:10, :, 3] < 255).all())
            self.assertTrue((lit[10:, :, 3] == 255).all())
            self.assertGreater(lit[5, 0, 3], lit[9, 0, 3])
            np.testing.assert_array_equal(plain[..., :3], lit[..., :3])

    def test_campfire_light_follows_hot_embers_without_warping_the_grain(self):
        im = Image.new("RGBA", (16, 32), (143, 111, 65, 255))
        im.putpixel((2, 4), (233, 178, 48, 255))
        im.putpixel((3, 4), (45, 196, 201, 255))
        self.assertTrue(
            (maps("block/campfire_log", im, animated=True)[1][..., 3] == 255).all()
        )
        for kind, spark in (("", 2), ("soul_", 3)):
            n, s = maps("block/" + kind + "campfire_log_lit", im, animated=True)
            self.assertEqual(np.count_nonzero(s[..., 3] < 255), 1)
            self.assertLess(s[4, spark, 3], 255)
            np.testing.assert_array_equal(n[:16], n[16:])
