"""Contract tests with synthetic models only."""

import copy
import unittest
from compat_mb3d import compatible, decode, redirect


class Adapter(unittest.TestCase):
    def test_isolation(self):
        source = {
            "parent": "item/rod",
            "textures": {
                "head": "item/axe",
                "handle": "minecraft:item/rod",
                "particle": "#head",
                "unchanged": "minecraft:block/stone",
            },
            "elements": [
                {
                    "from": [1, 3, 2],
                    "to": [12, 14, 5],
                    "faces": {
                        "up": {"texture": "#head", "uv": [1, 2, 3, 4]},
                        "east": {"texture": "item/rod"},
                    },
                }
            ],
            "overrides": [{"predicate": {"angle": 0}, "model": "item/rod"}],
        }
        during = redirect(copy.deepcopy(source), {"item/rod", "item/axe"})
        self.assertEqual(during["textures"]["head"], "item/mb3d/axe")
        self.assertEqual(during["textures"]["handle"], "item/mb3d/rod")
        self.assertEqual(during["elements"][0]["faces"]["east"]["texture"], "item/mb3d/rod")
        self.assertEqual(during["textures"]["particle"], "#head")
        self.assertEqual(during["textures"]["unchanged"], "minecraft:block/stone")
        for key in ("parent", "overrides"):
            self.assertEqual(source[key], during[key])
        for key in ("from", "to"):
            self.assertEqual(source["elements"][0][key], during["elements"][0][key])
        self.assertEqual(source["elements"][0]["faces"]["up"], during["elements"][0]["faces"]["up"])

    def test_only_known_footer(self):
        self.assertEqual(decode(b'{"elements":[]}\n\n}'), {"elements": []})
        with self.assertRaises(ValueError):
            decode(b'{"elements":[]}{}')

    def test_reject_wrong_source(self):
        with self.assertRaises(ValueError):
            compatible(b"not MB-3D 1.6.0")
