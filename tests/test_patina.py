"""Small original fixtures for entity and runtime trim map regression checks."""

import io
import sys
from pathlib import Path
from itertools import product
from unittest.mock import patch
import unittest

from PIL import Image
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from inlay import permutations, relief, finish, INLAYS, LIGHT, trims
from local import ts
from pbr import pbr
from patina import edges


def read(p):
    return np.array(Image.open(io.BytesIO(p)).convert("RGBA"))


def channels(name, im):
    return tuple(
        read(data) for data in pbr(ts + name + ".png", im, grove=True, carved=True)
    )


class Wear(unittest.TestCase):
    def test_brushed_highlights_are_confined_to_the_catch(self):
        for suffix in ("", "_left", "_right"):
            im = Image.new("RGBA", (64, 64), (169, 169, 169, 255))
            _, spec = channels("entity/chest/normal" + suffix, im)
            self.assertTrue((spec[:5, :6, 1] == 230).all())
            self.assertFalse((spec[:, 6:, 1] >= 230).any())
            self.assertFalse((spec[5:, :, 1] >= 230).any())
        _, ender = channels("entity/chest/ender", im)
        self.assertEqual(ender[3, 3, 1], 231)
        self.assertEqual(ender[18, 16, 1], 13)
        self.assertTrue((ender[..., 3] == 255).all())

    def test_oxide_vines_and_cracks_stay_nonconductive(self):
        im = Image.new("RGBA", (128, 128), (193, 193, 182, 255))
        for i, rgb in enumerate(
            ((112, 144, 45), (142, 108, 88), (249, 202, 48), (123, 7, 36))
        ):
            im.putpixel((15 + i, 12), (*rgb, 255))
        _, spec = channels("entity/iron_golem/iron_golem", im)
        self.assertEqual(spec[12, 15:20, 1].tolist(), [9, 11, 10, 14, 230])
        self.assertLess(int(spec[12, 16, 0]), int(spec[12, 19, 0]))
        for kind in ("low", "medium", "high"):
            _, crack = channels("entity/iron_golem/iron_golem_crackiness_" + kind, im)
            self.assertTrue((crack[..., 1] < 20).all())
            self.assertLess(crack[..., 0].max(), 44)

    def test_rolled_plate_edges_surround_the_opening_only(self):
        im = Image.new("RGBA", (64, 32), (140, 145, 151, 255))
        im.paste((0, 0, 0, 0), (6, 1, 9, 4))
        rim = edges(np.array(im)[None, ..., 3] > 0)[0]
        self.assertTrue(rim[2, 5] and rim[2, 9] and rim[31, 31])
        self.assertFalse(rim[2, 6] or rim[2, 4])
        for family, code in (
            ("netherite", 255),
            ("iron", 230),
            ("gold", 231),
            ("diamond", 44),
        ):
            for layer in (1, 2):
                normals, spec = channels(f"models/armor/{family}_layer_{layer}", im)
                self.assertEqual(spec[2, 5, 1], code)
                self.assertGreater(spec[2, 5, 0], spec[2, 4, 0])
                self.assertEqual(spec[2, 7].tolist(), [0, 10, 0, 255])
                self.assertTrue((spec[..., 3] == 255).all())
                self.assertTrue((normals[..., 3] == 255).all())

    def test_dyed_leather_keeps_a_matte_body_and_a_waxed_binding(self):
        im = Image.new("RGBA", (64, 32), (146, 89, 55, 255))
        for i in (1, 2):
            main = "models/armor/leather_layer_" + str(i)
            _, shell = channels(main, im)
            _, rim = channels(main + "_overlay", im)
            self.assertEqual(shell[0, 0, 1], 10)
            self.assertLess(shell[0, 0, 0], rim[0, 0, 0])
            self.assertLess(rim[0, 0, 0], 100)

    def test_lightning_tip_only_responds_to_power(self):
        im = Image.new("RGBA", (16, 16), (188, 129, 92, 255))
        for on in (True, False):
            _, spec = channels("block/lightning_rod" + ("_on" if on else ""), im)
            self.assertTrue((spec[..., 1] == 234).all())
            self.assertEqual((spec[..., 3] < 255).all(), on)


class TrimTests(unittest.TestCase):
    @staticmethod
    def fixture():
        im = Image.new("RGBA", (64, 32))
        im.paste((73, 73, 73, 255), (0, 3, 4, 10))
        im.paste((223, 223, 223, 255), (3, 6, 17, 8))
        return im

    def test_non_emissive_materials_and_clear_space_are_completely_dark(self):
        m, l, n = relief(self.fixture())
        self.assertTrue((read(n)[~m, :2] == 128).all())
        for tint in INLAYS:
            spec = read(finish(m, l, tint))
            self.assertTrue((spec[~m, 3] == 255).all())
            if tint in LIGHT:
                self.assertLess(spec[3, 2, 3], spec[6, 6, 3])
                self.assertEqual(spec[m, 3].max(), LIGHT[tint])
            else:
                self.assertTrue((spec[..., 3] == 255).all())

    def test_palette_keys_and_leggings_both_select_paired_data_only(self):
        items = ("motif", "motif_leggings")
        tones = ("redstone", "iron", "iron_darker")
        source = dict(
            type="paletted_permutations",
            textures=["trims/models/armor/" + a for a in items],
            permutations=dict.fromkeys(tones),
        )
        refs = permutations(source)
        self.assertEqual(len(refs), 6)
        d = {}
        with (
            patch("inlay.inventory", return_value=refs),
            patch("inlay.local.img", return_value=self.fixture()),
        ):
            trims(d)
        self.assertEqual(
            set(d),
            {
                ts + "trims/models/armor/" + a + "_" + tone + channel + ".png"
                for a, tone, channel in product(items, tones, ("_n", "_s"))
            },
        )
        for name in items:
            path = ts + "trims/models/armor/" + name
            self.assertEqual(d[path + "_iron_n.png"], d[path + "_iron_darker_n.png"])
            self.assertNotEqual(d[path + "_iron_s.png"], d[path + "_iron_darker_s.png"])
        with self.assertRaises(ValueError):
            permutations(source | dict(textures=["../bogus"]))
        with self.assertRaises(ValueError):
            permutations(source | dict(permutations={"incorrect": "missing"}))


if __name__ == "__main__":
    unittest.main()
