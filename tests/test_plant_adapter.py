"""Tests of the adapter use small synthetic assets and no game data."""

import json
import sys
import unittest
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from compat_plants import RELIEF, blossom, clean, plants_only, relief
from garden import crystals
from models import entry


class PlantAdapterTests(unittest.TestCase):
    def test_only_carved_omits_legacy_terrain(self):
        prefix = "assets/minecraft/optifine/ctm/"
        data = {
            "pack.mcmeta": b'{"pack":{"pack_format":34}}',
            "Glade-credits.txt": b"Author\n",
            prefix + "cattails/0.properties": b"method=fixed\n",
        }
        with self.assertRaises(ValueError):
            plants_only(data)
        for key in ("dirt/dirt", "coarse_dirt/coarse_dirt", "grass_block/grassoverlay"):
            data[prefix + "overlays/" + key + ".properties"] = b"method=overlay\n"
            data[prefix + "overlays/" + key.rsplit("/", 1)[0] + "/4.png"] = b"test"
        plants_only(data)
        self.assertIn(prefix + "cattails/0.properties", data)
        self.assertFalse(any("/overlays/" in k for k in data))
        self.assertTrue(data["Glade-credits.txt"].startswith(b"Author\n"))

    def test_source_is_pinned(self):
        with self.assertRaises(ValueError):
            clean(b"unsupported pack")
        self.assertEqual(len(RELIEF), 28)
        self.assertEqual(sum(name.endswith("coral_fan") for name in RELIEF), 10)

    def test_inventory_keeps_slot_tint_and_depth(self):
        tile = Image.new("RGBA", (16, 16))
        tile.paste((93, 133, 74, 255), (6, 1, 9, 16))
        obj = relief("fern", "block/fern", tile)
        self.assertEqual(set(obj["textures"].values()), {"block/fern"})
        self.assertTrue(obj["elements"])
        for part in obj["elements"]:
            self.assertTrue(all(b > a for a, b in zip(part["from"], part["to"])))
            self.assertTrue(
                all(face["tintindex"] == 0 for face in part["faces"].values())
            )

    def test_reject_silhouette_change(self):
        tile = Image.new("RGBA", (16, 32), "#888888")
        self.assertEqual(
            relief("sculk_vein", "block/sculk_vein", tile),
            relief("sculk_vein", "block/sculk_vein", tile.crop((0, 0, 16, 16))),
        )
        tile.putpixel((2, 18), (0, 0, 0, 0))
        with self.assertRaises(ValueError):
            relief("sculk_vein", "block/sculk_vein", tile)
        with self.assertRaises(ValueError):
            relief("fern", "block/fern", Image.new("RGBA", (16, 9)))

    def test_blossom_and_crystal_scaling(self):
        self.assertEqual(len(blossom()["elements"]), 5)
        data = {}
        crystals(data)
        placed, icon = [], []
        for n in (
            "small_amethyst_bud",
            "medium_amethyst_bud",
            "large_amethyst_bud",
            "amethyst_cluster",
        ):
            model = json.loads(data[entry("block/" + n)])
            placed.append(max(p["to"][1] for p in model["elements"]))
            self.assertEqual(list(model["display"]), ["gui"])
            icon.append(placed[-1] * model["display"]["gui"]["scale"][1])
        self.assertTrue(
            all(a < b for seq in (placed, icon) for a, b in zip(seq, seq[1:]))
        )
        self.assertGreater(icon[0], 6)
        self.assertLess(icon[-1], 14)
