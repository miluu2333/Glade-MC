"""Portable checks. These tests do not require a game installation or network."""

import hashlib
import io
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import local
from artcheck import get
from assemble import cover, export_zip
from compat import redwire
from models import DIRS, box, entry, resolve
from pbr import maps
from registry import meta
from relief import chamfer
from textiles import bed, shell
from validate import check, redstone


class PackTests(unittest.TestCase):
    def test_registry(self):
        data = meta()
        self.assertEqual(len(data), 1332)
        self.assertNotIn("air", data)
        self.assertEqual(sum(r["customRenderer"] == "true" for r in data.values()), 63)
        self.assertIn("diamond_sword", data)

    def test_item_art(self):
        seen = set()
        for name in [
            "diamond_sword",
            "diamond",
            "apple",
            "iron_ingot",
            "golden_axe",
            "compass_00",
            "clock_00",
            "clock_08",
            "golden_apple",
        ]:
            im = get(name)
            self.assertEqual(im.size, (16, 16), name)
            self.assertIsNotNone(im.getbbox())
            seen.add(im.tobytes())
        self.assertEqual(len(seen), 9)

    def test_redstone(self):
        output = {}
        redwire(output, dual=True)
        rules = json.loads(output[local.a + "blockstates/redstone_wire.json"])["multipart"]
        self.assertEqual(redstone(rules), 1296)
        for k in range(16):
            path = "block/glade/redstone_signal_" + str(k)
            self.assertIn(entry(path), output)
            with Image.open(io.BytesIO(output[local.ts + path + ".png"])) as im:
                self.assertEqual(im.tobytes(), im.transpose(Image.Transpose.ROTATE_180).tobytes())
        with self.assertRaises(ValueError):
            redstone(rules[:-1])

    def test_geometry(self):
        base = box([0, 0, 0], [16, 8, 16], "#oak", DIRS, tint=1)
        pieces = chamfer(base, "oak_slab")
        self.assertEqual(len(pieces), 6)
        for part in pieces:
            self.assertTrue(all(x < y for x, y in zip(part["from"], part["to"])))
            for f in part["faces"].values():
                self.assertEqual(f["tintindex"], 1)
                self.assertTrue(all(0 <= uv <= 16 for uv in f["uv"]))

    def test_model_cycles(self):
        models = {entry("a"): b'{"parent":"b"}', entry("b"): b'{"parent":"a"}'}
        with self.assertRaises(ValueError):
            resolve(models, "a")

    def test_material_animation(self):
        im = Image.new("RGBA", (16, 32), (174, 118, 43, 255))
        desc = {"animation": {"frametime": 7, "frames": [0, 1]}}
        out = maps("block/test.png", im, desc)
        for k in ("n", "s"):
            stem = "block/test_" + k + ".png"
            self.assertEqual(json.loads(out[stem + ".mcmeta"]), desc)
            with Image.open(io.BytesIO(out[stem])) as tile:
                self.assertEqual(tile.size, im.size)
                self.assertEqual(tile.mode, "RGBA")

    def test_entity_sheets(self):
        self.assertEqual(bed("blue").size, (64, 64))
        self.assertNotEqual(bed("blue").tobytes(), bed("red").tobytes())
        self.assertEqual(shell("").size, (64, 64))

    def test_reproducible_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            x = Path(tmp, "one.zip")
            y = Path(tmp, "two.zip")
            files = {"pack.png": cover(), "pack.mcmeta": b"{}"}
            export_zip(x, files)
            export_zip(y, dict(reversed(list(files.items()))))
            self.assertEqual(
                hashlib.sha256(x.read_bytes()).digest(), hashlib.sha256(y.read_bytes()).digest()
            )
            with zipfile.ZipFile(x) as z:
                self.assertIsNone(z.testzip())
            with self.assertRaises(ValueError):
                check(x)

    def test_wrong_client_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp, "sample.jar")
            f.write_bytes(b"not a client")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                local.checked_archive(f, local.CLIENT_SHA256, "client")


if __name__ == "__main__":
    unittest.main()
