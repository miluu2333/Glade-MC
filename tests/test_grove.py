"""v2.2 depth, tint, generated geometry and CTM invariants. No client required."""

import io
import json
import sys
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from connections import BLEED
from blocks import Builder
from contacts import edge_mask, repeat_block, patch, ROOT, FIELDS
from courses import LAYOUTS, PLANKS, seam_mask, face, TIMBER
from grove import active, descriptor
from handcraft import small_goods
from inventory import relief_item
from local import a, base, ts
from meadow import harvest, small_flowers, FLOWERS
from models import entry, DIRS
from pbr import maps
from woodland import woodland, undergrowth, TREES


def read(name, basecolor=(125, 125, 125, 255), changes=None, folder=base):
    im = Image.new("RGBA", (16, 16), basecolor)
    for xy, rgba in (changes or {}).items():
        im.putpixel(xy, rgba)
    out = maps(folder + name + ".png", im, grove=True)
    return [
        np.array(Image.open(io.BytesIO(out[folder + name + "_" + i + ".png"]))).astype(
            int
        )
        for i in "ns"
    ]


class Depth(unittest.TestCase):
    def test_recessed_beds_have_four_inward_returns(self):
        for side in DIRS:
            for v0, v1 in ((0, 16), (0, 8), (8, 16)):
                b = Builder.__new__(Builder)
                b.es = []
                face(b, side, TIMBER, v0, v1)
                bed, *lips = b.es[:5]
                normals = set()
                for lip in lips:
                    normal, data = next(iter(lip["faces"].items()))
                    normals.add(normal)
                    self.assertEqual(data["cullface"], side)
                    axis = {
                        "north": 2,
                        "south": 2,
                        "up": 1,
                        "down": 1,
                        "west": 0,
                        "east": 0,
                    }[normal]
                    self.assertEqual(lip["from"][axis], lip["to"][axis])
                    toward_positive = normal in ("east", "up", "south")
                    self.assertEqual(
                        lip["from"][axis],
                        bed["from" if toward_positive else "to"][axis],
                    )
                self.assertEqual(len(normals), 4)
                self.assertNotIn(side, normals)

    def test_courses_keep_the_same_gap_across_tile_boundaries(self):
        b = Builder.__new__(Builder)
        b.es = []
        face(b, "south", TIMBER)
        rows = sorted(set((p["from"][1], p["to"][1]) for p in b.es[5:]))
        self.assertEqual(len(rows), 4)
        last = 0
        for lo, hi in rows:
            self.assertAlmostEqual(lo - last, TIMBER.width)
            last = hi
        self.assertEqual(last, 16)

    def test_dark_knot_and_light_mortar(self):
        n, s = read(
            "oak_planks",
            changes={(3, 1): (15, 15, 15, 255), (3, 3): (241, 226, 215, 255)},
        )
        self.assertGreater(n[1, 3, 3], n[3, 3, 3] + 16)
        self.assertLess(n[1, 15, 3], n[1, 14, 3])
        self.assertLess(n[5, 7, 3], n[5, 8, 3])
        self.assertGreater(n[1, 7, 3], n[5, 7, 3])
        self.assertLess(s[3, 3, 0], s[1, 3, 0])
        self.assertTrue((s[..., 1] < 20).all())
        n, s = read(
            "bricks", changes={(3, 2): (236, 236, 236, 255), (2, 1): (57, 15, 18, 255)}
        )
        self.assertLess(n[2, 3, 3], n[1, 2, 3] - 25)
        self.assertLess(n[3, 4, 3], n[1, 4, 3])
        self.assertGreater(n[2, 5, 1], 128)
        self.assertLess(n[4, 5, 1], 128)

    def test_mesh_and_depth_share_course_coordinates(self):
        y, x = np.indices((16, 16))
        self.assertEqual(len(PLANKS), 11)
        for name, bond in LAYOUTS.items():
            field = seam_mask(name, x, y)
            face = np.zeros((16, 16), int)
            for u, v, U, V in bond.panels():
                face[v:V, u:U] += 1
            self.assertTrue(np.array_equal(face, (~field).astype(int)), name)
            n, _ = read(name)
            self.assertLess(n[..., 3][field].max(), n[..., 3][~field].min(), name)

    def test_metal_glaze_and_porosity(self):
        def sample(k):
            return read(k)[1][6, 6]

        self.assertEqual(sample("iron_block")[1], 230)
        self.assertEqual(sample("gold_block")[1], 231)
        self.assertEqual(sample("copper_block")[1], 234)
        self.assertLess(sample("oxidized_copper")[1], 20)
        self.assertLess(sample("oxidized_copper")[0], sample("copper_block")[0] - 60)
        self.assertGreater(
            sample("cyan_glazed_terracotta")[0], sample("cyan_terracotta")[0] + 70
        )
        self.assertLess(sample("cyan_glazed_terracotta")[1], 16)
        self.assertLess(
            sample("cyan_glazed_terracotta")[2], sample("cyan_terracotta")[2]
        )
        self.assertGreater(sample("glass")[0], sample("iron_block")[0] + 45)
        self.assertLess(sample("stone")[0], sample("polished_andesite")[0])
        self.assertLess(sample("white_wool")[0], sample("oak_planks")[0])
        self.assertLess(sample("gold_block")[0], 216)
        self.assertEqual(sample("white_wool")[3], 255)

    def test_glaze_pattern_is_flat(self):
        n, s = read(
            "blue_glazed_terracotta",
            changes={(5, 5): (14, 0, 0, 255), (6, 5): (232, 239, 233, 255)},
        )
        self.assertLessEqual(abs(n[5, 5, 3] - n[5, 6, 3]), 2)
        self.assertLess(n[0, 0, 3], n[5, 5, 3])

    def test_oxide_and_rock_do_not_become_mirror(self):
        n, s = read(
            "exposed_copper", (206, 107, 77, 255), {(4, 4): (74, 149, 129, 255)}
        )
        self.assertEqual(s[2, 3, 1], 234)
        self.assertLess(s[4, 4, 0], 78)
        self.assertEqual(s[4, 4, 1], 11)
        n, s = read("gold_ore", changes={(3, 3): (227, 174, 56, 255)})
        self.assertEqual(s[3, 3, 1], 231)
        self.assertLess(s[4, 4, 1], 20)
        self.assertGreater(n[3, 3, 3], n[4, 4, 3])
        self.assertTrue((s[..., 3] == 255).all())

    def test_handle_and_cutting_edge(self):
        n, s = read(
            "iron_sword",
            (201, 201, 201, 255),
            {(2, 13): (110, 66, 24, 255)},
            ts + "item/",
        )
        self.assertLess(s[13, 2, 0], 81)
        self.assertEqual(s[13, 2, 1], 9)
        self.assertEqual(s[4, 12, 1], 230)
        self.assertGreater(n[4, 12, 0], 128)
        self.assertGreater(n[4, 12, 1], 128)
        self.assertTrue((n[..., 3] == 255).all())

    def test_alpha_and_meta(self):
        im = Image.new("RGBA", (16, 48), (40, 105, 55, 0))
        desc = {"animation": {"frametime": 4, "interpolate": True}}
        key = base + "sweet_berry_bush_stage3"
        d = maps(key + ".png", im, desc, grove=True)
        for ch in ("n", "s"):
            n = key + "_" + ch + ".png"
            self.assertEqual(json.loads(d[n + ".mcmeta"]), desc)
            self.assertEqual(Image.open(io.BytesIO(d[n])).size, (16, 48))


class PlantsAndItems(unittest.TestCase):
    def test_eight_stages_have_concrete_stems(self):
        d = {}
        harvest(d)
        s = json.loads(d[a + "blockstates/wheat.json"])["variants"]
        heights = []
        for age in range(8):
            keys = s["age=" + str(age)]
            self.assertEqual(len(keys), 5)
            tops = []
            for key in keys:
                model = json.loads(d[entry(key["model"])])
                closed = [p for p in model["elements"] if len(p["faces"]) == 6]
                self.assertGreaterEqual(len(closed), 2)
                self.assertEqual(min(p["from"][1] for p in closed), -1)
                tops.append(max(p["to"][1] for p in closed))
            heights.append(sum(tops) / len(tops))
        self.assertEqual(heights, sorted(heights))
        self.assertGreater(heights[-1], heights[-2] + 1)

    def test_no_orphan_plant_variants(self):
        d = {}
        woodland(d)
        undergrowth(d)
        small_flowers(d)
        self.assertEqual(len(TREES), 10)
        self.assertEqual(len(FLOWERS), 14)
        for k, v in d.items():
            if "/blockstates/" in k:
                for variants in json.loads(v)["variants"].values():
                    for ref in variants if isinstance(variants, list) else [variants]:
                        self.assertIn(entry(ref["model"]), d)
            if "/models/block/" in k:
                model = json.loads(v)
                for p in model["elements"]:
                    self.assertTrue(
                        all(
                            -16 <= lo <= hi <= 32 for lo, hi in zip(p["from"], p["to"])
                        ),
                        k,
                    )
                    self.assertIn(
                        p.get("rotation", {}).get("angle", 0), (-45, -22.5, 0, 22.5, 45)
                    )
        for tree in TREES:
            model = json.loads(d[entry("block/" + tree + "_leaves")])
            cube = model["elements"][0]
            self.assertTrue(all(f["cullface"] == k for k, f in cube["faces"].items()))
            self.assertGreaterEqual(len(model["elements"]), 3)
            tinted = tree not in ("birch", "cherry", "azalea", "flowering_azalea")
            self.assertEqual("tintindex" in cube["faces"]["up"], tinted)

    def test_legacy_items_have_real_edges(self):
        d = {}
        small_goods(d)
        for key in (
            "paper",
            "map",
            "filled_map",
            "feather",
            "arrow",
            "tipped_arrow",
            "name_tag",
            "book",
            "writable_book",
        ):
            item = json.loads(d[entry("item/" + key)])
            for p in item["elements"]:
                self.assertEqual(len(p["faces"]), 6)
                self.assertTrue(all(b > a for a, b in zip(p["from"], p["to"])), key)
            for name, ref in item["textures"].items():
                if name != "particle":
                    self.assertIn(ts + ref + ".png", d)
        for key, index in (("filled_map", 1), ("tipped_arrow", 0)):
            item = json.loads(d[entry("item/" + key)])
            self.assertTrue(
                any(
                    f.get("tintindex") == index
                    for p in item["elements"]
                    for f in p["faces"].values()
                )
            )

    def test_tint_and_overrides_survive_relief(self):
        im = Image.new("RGBA", (16, 16))
        im.paste("red", (4, 2, 11, 14))
        overlay = Image.new("RGBA", (16, 16))
        overlay.paste("blue", (4, 7, 10, 11))
        source = {"overrides": [{"predicate": {"pull": 0.6}, "model": "item/test"}]}
        result = relief_item(
            "item/foo", source, [("item/example", im), ("item/spot", overlay)]
        )
        self.assertEqual(result["overrides"], source["overrides"])
        self.assertEqual(
            {f["tintindex"] for p in result["elements"] for f in p["faces"].values()},
            {0, 1},
        )


class Adjacency(unittest.TestCase):
    def test_field_maps_are_cut_after_shading(self):
        for tile in FIELDS:
            d = {}
            repeat_block(d, tile, tile)
            path = ROOT + "30_field/" + tile + "/"
            source = Image.fromarray(patch(tile))
            reference = maps(path + "0.png", source, grove=True)
            for suffix in ("_n.png", "_s.png"):
                merged = Image.new("RGBA", source.size)
                for j in range(9):
                    raw = d[path + str(j) + suffix]
                    merged.paste(Image.open(io.BytesIO(raw)), (j % 3 * 16, j // 3 * 16))
                self.assertEqual(
                    merged.tobytes(),
                    Image.open(io.BytesIO(reference[path + "0" + suffix])).tobytes(),
                    tile,
                )

    def test_connected_grass(self):
        for edges in BLEED:
            m = edge_mask(edges, "grass", "grass_block")
            for side, band in zip(
                "lrtb", (m[5:11, 0], m[5:11, 15], m[0, 5:11], m[15, 5:11])
            ):
                self.assertEqual(side in edges, band.any(), edges)
            self.assertFalse(m[6:10, 6:10].any())
        self.assertEqual(edge_mask("t", "wood", "oak_planks").sum(), 0)

    def test_repeat_matches_before_subdivision(self):
        d = {}
        repeat_block(d, "stone", "stone")
        out = np.empty((48, 48, 3), dtype="uint8")
        for i in range(9):
            x, y = i % 3 * 16, i // 3 * 16
            k = ROOT + "30_field/stone/" + str(i) + ".png"
            out[y : y + 16, x : x + 16] = np.array(Image.open(io.BytesIO(d[k])))
        self.assertTrue(np.array_equal(out, patch("stone")))
        self.assertGreater(np.std(out), 5)
        self.assertNotEqual(out[:16, :16].tobytes(), out[:16, 16:32].tobytes())
        self.assertIn(
            b"prioritize=false", d[ROOT + "30_field/stone/surface.properties"]
        )

    def test_stack_input_and_filters(self):
        self.assertTrue(active(34))
        self.assertTrue(active({"min_inclusive": 30, "max_inclusive": 34}))
        self.assertFalse(active([35, 55]))
        meta = json.loads(descriptor("grove-stack", True))
        self.assertIn("filter", meta)
        self.assertNotIn("filter", json.loads(descriptor("grove", False)))
