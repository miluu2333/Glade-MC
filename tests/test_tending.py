"""Geometry, state changes and LabPBR frame isolation for the Alpha 3 line."""

from __future__ import annotations
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from PIL import Image
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from fittings import fittings, panels, FRAMES, reveals
from nursery import cultivate, ROOTS, MUSHROOMS
from local import a, base
from models import entry
from pbr import maps
from fireboxes import OVENS


class FieldTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = {}
        cultivate(cls.d)
        fittings(cls.d)

    def variants(self, name):
        return json.loads(self.d[a + "blockstates/" + name + ".json"])["variants"]

    def model(self, k):
        return json.loads(self.d[entry(k)])

    def test_crop_height_and_root_set_follow_age(self):
        roots = set()
        for name, (limit, *_) in ROOTS.items():
            states = self.variants(name)
            self.assertEqual(len(states), limit)
            prev = -1
            for age in range(limit):
                samples = states[f"age={age}"]
                self.assertEqual(len(samples), 2)
                for selection in samples:
                    model = self.model(selection["model"])
                    shapes = model["elements"]
                    self.assertLessEqual(min(e["from"][1] for e in shapes), -1)
                    self.assertLessEqual(max(e["to"][1] for e in shapes), 16)
                    self.assertEqual(
                        "bulb" in model["textures"], age / (limit - 1) > 0.44
                    )
                    top = max(e["to"][1] for e in shapes)
                    self.assertGreater(top, prev)
                    if age == limit - 1:
                        roots.add(model["textures"]["bulb"])
                prev = top
        self.assertEqual(len(roots), 3)

    def test_harvest_resets_fruit_and_mutable_vine(self):
        for k in ("cave_vines", "cave_vines_plant"):
            v = self.variants(k)
            bare, lit = (
                self.model(v["berries=" + s]["model"]) for s in ("false", "true")
            )
            self.assertNotIn("fruit", bare["textures"])
            self.assertEqual(lit["textures"]["leaf"], bare["textures"]["leaf"])
            self.assertEqual(lit["elements"][: len(bare["elements"])], bare["elements"])
        for name in ("nether_wart", "sweet_berry_bush"):
            variants = self.variants(name)
            self.assertEqual(len(variants), 4)
            heights = []
            for age in range(4):
                model = self.model(variants["age=" + str(age)]["model"])
                if name == "sweet_berry_bush":
                    self.assertEqual("berry" in model["textures"], age >= 2)
                    self.assertNotIn("stage3", model["textures"]["bush"])
                heights.append(max(e["to"][1] for e in model["elements"]))
            self.assertEqual(sorted(set(heights)), heights)

    def test_berry_glows_except_ordinary_leaves_and_roots(self):
        for name in ("lantern_berry", "vine_stem", "sweet_berry", "potatoes_skin"):
            p = base + "tending/" + name + ".png"
            asset = Image.open(io.BytesIO(self.d[p]))
            b = maps(p, asset, grove=True, carved=True)[p[:-4] + "_s.png"]
            pixels = np.asarray(Image.open(io.BytesIO(b)))
            self.assertEqual((pixels[..., 3] < 255).any(), name == "lantern_berry")
            self.assertLess(pixels[..., 1].max(), 230)

    def test_caps_have_four_contours(self):
        models = [self.model("block/" + k)["elements"] for k in MUSHROOMS]
        self.assertEqual(len({max(e["to"][1] for e in m) for m in models}), 4)
        for parts in models:
            self.assertEqual(min(e["from"][1] for e in parts), 0)
            self.assertTrue(
                all(all(b > a for a, b in zip(e["from"], e["to"])) for e in parts)
            )

    def test_only_recessed_fuel_changes_colour(self):
        for kind in OVENS:
            stem = base + "tending/" + kind + "_coals"
            arrays = []
            metas = []
            for suffix in ("", "_n", "_s"):
                path = stem + suffix + ".png"
                arrays.append(
                    np.asarray(Image.open(io.BytesIO(self.d[path]))).reshape(
                        12, 16, 16, 4
                    )
                )
                metas.append(self.d[path + ".mcmeta"])
            self.assertEqual(len(set(metas)), 1)
            colour, normal, gloss = arrays
            self.assertTrue((normal[0] == normal).all())
            self.assertTrue((gloss[0, :, :, :3] == gloss[..., :3]).all())
            self.assertGreater(len({frame.tobytes() for frame in colour}), 6)
            fire = gloss[..., 3] < 255
            self.assertTrue(fire.any(axis=(1, 2)).all())
            self.assertFalse(fire[:, :, :2].any())
            self.assertFalse(fire[:, :4, :].any())
            if kind == "blast_furnace":
                self.assertEqual(set(np.where(fire)[2]), {6, 8, 10})
            if kind == "furnace":
                self.assertFalse(fire[:, :12].any())

    def test_lantern_hanger_meets_chain(self):
        for key in ("lantern", "soul_lantern"):
            for hung in ("true", "false"):
                pieces = self.model(self.variants(key)["hanging=" + hung]["model"])[
                    "elements"
                ]
                self.assertEqual(min(e["from"][1] for e in pieces), int(hung == "true"))
                high = max(e["to"][1] for e in pieces)
                self.assertEqual(high == 16, hung == "true")
                self.assertEqual(
                    sum(e["faces"]["north"]["texture"] == "#lamp" for e in pieces), 1
                )

    def test_door_hardware_stays_with_the_hinge(self):
        fake = Image.new("RGBA", (16, 16), "white")
        fake.paste((0, 0, 0, 0), (5, 5, 11, 11))
        d = {}
        with patch("fittings.local.img", return_value=fake):
            panels(d)
        self.assertEqual(sum("/models/" in k for k in d), len(FRAMES) * 11)
        for texture in FRAMES:
            for kind in (
                [texture, "waxed_" + texture] if "copper" in texture else [texture]
            ):
                doors = json.loads(d[a + "blockstates/" + kind + "_door.json"])[
                    "variants"
                ]
                traps = json.loads(d[a + "blockstates/" + kind + "_trapdoor.json"])[
                    "variants"
                ]
                self.assertEqual((len(doors), len(traps)), (32, 16))
                self.assertTrue(
                    all(
                        entry(v["model"]) in d
                        for v in [*doors.values(), *traps.values()]
                    )
                )
                for yaw, facing in enumerate(("north", "east", "south", "west")):
                    for hand, turn in (("left", 90), ("right", 270)):
                        prefix = f"facing={facing},half=lower,hinge={hand},open="
                        self.assertEqual(
                            (doors[prefix + "true"]["y"] - doors[prefix + "false"]["y"])
                            % 360,
                            turn,
                        )
                    for half in ("top", "bottom"):
                        prefix = f"facing={facing},half={half},open="
                        self.assertEqual(traps[prefix + "false"]["y"], 90 * yaw)
                        opened = traps[prefix + "true"]
                        self.assertEqual(opened["x"], 180 if half == "top" else 0)
                        self.assertEqual((opened["y"] - opened["x"]) % 360, 90 * yaw)
        for species in FRAMES:
            for hand in ("left", "right"):
                starts = []
                for angle in ("", "_open"):
                    key = f"block/{species}_door_bottom_{hand}{angle}"
                    model = json.loads(d[entry(key)])
                    plates = [
                        e
                        for e in model["elements"]
                        if e["faces"].get("east", {}).get("texture") == "#latch"
                    ]
                    self.assertEqual(len(plates), 2)
                    starts.append(plates[0]["from"][2] + plates[0]["to"][2])
                self.assertAlmostEqual(sum(starts), 32.0)
            for pos in ("top", "bottom", "open"):
                model = json.loads(d[entry(f"block/{species}_trapdoor_{pos}")])
                edges = [
                    e
                    for e in model["elements"]
                    if all(f["texture"] == "#cut" for f in e["faces"].values())
                ]
                self.assertTrue(all(len(e["faces"]) == 1 for e in edges))
                window = [
                    e
                    for e in edges
                    if any(a == b and a in (5, 11) for a, b in zip(e["from"], e["to"]))
                ]
                self.assertEqual(len(window), 4)
                self.assertEqual(
                    {next(iter(e["faces"])) for e in window},
                    {"west", "east", "up", "down"}
                    if pos == "open"
                    else {"west", "east", "north", "south"},
                )

    def test_no_floating_returns_where_an_opening_crosses_a_rail(self):
        fields = [(0, 0, 3, 16, 0, 3), (3, 0, 16, 16, 0.4, 2.6)]
        hole = {(x, y) for x in range(2, 6) for y in range(5, 11)}
        sections = list(reveals(fields, hole))
        shoulder = [e[-1] for e in sections if e[0] == 0 and e[-1][0] == 3]
        self.assertEqual(len(shoulder), 4)
        self.assertTrue(all(v[3] <= 5 or v[1] >= 11 for v in shoulder))
        self.assertIn((0, True, 0, 3, (2, 5, 2, 11)), sections)
        self.assertIn((0, False, 0.4, 2.6, (6, 5, 6, 11)), sections)

    def test_rod_cap_samples_only_the_painted_square(self):
        for suffix in ("", "_on"):
            rod = self.model("block/lightning_rod" + suffix)
            caps = [
                f["uv"]
                for part in rod["elements"]
                for f in part["faces"].values()
                if f["texture"] == "#end"
            ]
            self.assertEqual(caps, [[0, 0, 4, 4]] * 6)


if __name__ == "__main__":
    unittest.main()
