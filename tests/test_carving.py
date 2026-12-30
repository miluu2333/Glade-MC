"""Checks of emitted models and material channels without game data."""

from collections import Counter
from pathlib import Path
import io
import json
import sys
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from benches import bench, stock, STOCK
from bookcase import shelves
from blocks import oppo
from fireboxes import ovens, cutter, OVENS
from trades import stations
from carving import sample
from cooperage import barrel
from local import a, base
from metalwork import metalwork, METALS
from outcrops import ORES, STORAGE, minerals
from masonry import DRESS, masonry, courses
from apothecary import apothecary, VESSELS, RACK, BOTTLES, SOCKETS
from terrain import BRICKS, turf_bed
from models import DIRS, entry
from partcheck import validate_shell, quads
from pbr import maps
from returns import remainder
from silhouette import oblique
from workshop import material_label


def fixture(d, path):
    name = path.split("/")[-1]
    slots = sample(name)
    if name == "crafting_table":
        slots.update(
            north="block/crafting_table_front",
            west="block/crafting_table_front",
            south="block/crafting_table_side",
            east="block/crafting_table_side",
        )
    if name in ("smithing_table", "fletching_table"):
        slots.update(
            north="block/" + name + "_front",
            south="block/" + name + "_front",
            east="block/" + name + "_side",
            west="block/" + name + "_side",
        )
    if name == "cartography_table":
        slots.update(
            north="block/cartography_table_side3",
            east="block/cartography_table_side3",
            south="block/cartography_table_side1",
            west="block/cartography_table_side2",
        )
    if name.startswith("barrel"):
        slots.update(
            up="block/barrel_top" + ("_open" if name.endswith("_open") else "")
        )
    return {"textures": slots}


def read(name, im=None):
    if im is None:
        im = Image.new("RGB", (16, 16), (127, 112, 96))
    p = base + name
    values = maps(p + ".png", im, grove=True, carved=True)
    return [
        np.asarray(Image.open(io.BytesIO(values[p + i + ".png"]))) for i in ("_n", "_s")
    ]


class Parts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d, ledger = {}, {}
        with patch("blocks.resolve", fixture):
            stock(d)
            metalwork(d, ledger)
            minerals(d, ledger)
            masonry(d, ledger)
            apothecary(d, ledger)
            barrel(d, ledger)
            bench(d, ledger)
            stations(d, ledger)
            shelves(d, ledger)
            ovens(d, ledger)
            cutter(d, ledger)
        cls.d = d
        cls.l = ledger

    def model(self, name):
        return json.loads(self.d[entry("block/" + name)])

    def test_solid_shells_and_cull_direction(self):
        for name, data in self.l.items():
            if name.startswith(("exposed_", "weathered_", "oxidized_")):
                continue
            with self.subTest(block=name):
                model = self.model(name)
                partial = data.get("partial", False)
                self.assertEqual(
                    validate_shell(model, solid=not partial), data["quads"]
                )
                faces = Counter(
                    face.get("cullface", normal)
                    for e in model["elements"]
                    for normal, face in e["faces"].items()
                )
                self.assertEqual(
                    set(faces),
                    {"north"}
                    if name.startswith("chiseled_bookshelf_occupied_slot")
                    else set(DIRS),
                )
                self.assertEqual(faces, data["face_quads"])
                self.assertLess(max(faces.values()), 220)
                if partial:
                    self.assertNotIn("interior core", data["components"])
                if not partial:
                    self.assertEqual(data["components"]["interior core"], 6)
                    for face in model["elements"][-6:]:
                        ((f, q),) = face["faces"].items()
                        self.assertEqual(q["cullface"], oppo[f])
                    del model["elements"][-6:]
                    validate_shell(model)
                    self.assertEqual(oblique(model), [0, 0, 0, 0])

    def test_missing_return_is_visible_only_obliquely(self):
        m = self.model("gold_block")
        del m["elements"][-6:]
        for e in m["elements"]:
            if "north" in e["faces"] and e["faces"]["north"].get("cullface") == "north":
                e["faces"] = {"north": e["faces"]["north"]}
        validate_shell(m)
        self.assertGreater(sum(oblique(m)), 0)

    def test_four_actual_bevels_on_each_gold_face(self):
        m = self.model("gold_block")
        tilted = [
            (f, vs) for i, f, fa, vs in quads(m) if "rotation" in m["elements"][i]
        ]
        self.assertEqual(Counter(k for k, p in tilted), dict.fromkeys(DIRS, 4))
        for f, v in tilted:
            self.assertTrue(
                np.allclose(sorted(np.ptp(v, axis=0))[:2], [0.38936, 0.94], atol=0.0001)
            )
        self.assertEqual(self.l["iron_block"]["components"]["folded sheet 5"], 18)

    def test_wax_and_oxidation_keep_fasteners_aligned(self):
        for name in METALS:
            if "copper" not in name:
                continue
            state = json.loads(self.d[a + "blockstates/waxed_" + name + ".json"])
            self.assertEqual(state["variants"][""]["model"], "block/" + name)
            self.assertEqual(
                json.loads(self.d[entry("item/waxed_" + name)])["parent"],
                "block/" + name,
            )
        ref = self.model("copper_block")["elements"]
        for name in ("exposed_copper", "weathered_copper", "oxidized_copper"):
            self.assertEqual(ref, self.model(name)["elements"])

    def test_barrel_opens_on_every_axis(self):
        states = json.loads(self.d[a + "blockstates/barrel.json"])["variants"]
        self.assertEqual(len(states), 12)
        for face in DIRS:
            pair = [states[f"facing={face},open={flag}"] for flag in ("false", "true")]
            self.assertEqual(
                [m["model"] for m in pair], ["block/barrel", "block/barrel_open"]
            )
            self.assertEqual(len({(p["x"], p["y"]) for p in pair}), 1)
        self.assertEqual(self.l["barrel"]["components"]["wrought iron hoop"], 8)
        self.assertNotIn("metal stopper", self.l["barrel_open"]["components"])
        self.assertIn("inside base", self.l["barrel_open"]["components"])

    def test_hanging_tools_have_separate_parts(self):
        p = self.l["crafting_table"]["components"]
        self.assertEqual(
            (p["work pad"], p["hammer eye"], p["saw tooth"], p["plier jaw"]),
            (9, 2, 18, 4),
        )

    def test_all_bookcase_combinations(self):
        name = "chiseled_bookshelf"
        rules = json.loads(self.d[a + "blockstates/" + name + ".json"])["multipart"]
        self.assertEqual(len(rules), 28)
        for index, direction in enumerate(("north", "east", "south", "west")):
            distinct = set()
            for mask in range(64):
                state = {
                    "facing": direction,
                    **{
                        f"slot_{i}_occupied": str(bool(mask & (1 << i))).lower()
                        for i in range(6)
                    },
                }
                parts = [
                    p["apply"] for p in rules if state.items() >= p["when"].items()
                ]
                self.assertEqual(len(parts), mask.bit_count() + 1)
                self.assertEqual({i["y"] for i in parts}, {index * 90})
                self.assertTrue(all(entry(q["model"]) in self.d for q in parts))
                distinct.add(tuple(i["model"] for i in parts))
            self.assertEqual(len(distinct), 64)

    def test_independent_station_tools(self):
        self.assertEqual(self.l["fletching_table"]["components"]["bow string"], 2)
        self.assertEqual(self.l["smithing_table"]["components"]["forged rein"], 4)
        self.assertEqual(self.l["cartography_table"]["components"]["rolled chart"], 2)
        self.assertEqual(self.l["loom"]["components"]["warp"], 14)

    def test_clip_subtracts_only_the_overlap(self):
        pieces = list(remainder((0, 0, 3, 5), (1, 1, 2, 3)))
        self.assertEqual(sum((X - x) * (Y - y) for x, y, X, Y in pieces), 13)

    def test_fire_and_draft_do_not_change_the_shell(self):
        for key in OVENS:
            states = json.loads(self.d[a + "blockstates/" + key + ".json"])["variants"]
            self.assertEqual(len(states), 8)
            self.assertEqual(
                self.model(key)["elements"], self.model(key + "_on")["elements"]
            )
        self.assertEqual(self.l["stonecutter"]["components"]["saw teeth"], 2)
        self.assertNotIn("interior core", self.l["stonecutter"]["components"])

    def test_veins_are_hand_placed_and_bound_to_the_host(self):
        self.assertEqual(len(ORES), 18)
        self.assertEqual(len(STORAGE), 6)
        for key in ORES:
            parts = self.l[key]["components"]
            self.assertEqual(parts["host rock"], 6)
            self.assertEqual(
                "crystal table" in parts, ORES[key] in {"emerald", "diamond"}
            )
            for piece in self.model(key)["elements"]:
                self.assertGreaterEqual(min(piece["from"]), -1)
                self.assertLessEqual(max(piece["to"]), 17)
            if key.startswith("deepslate_"):
                twin = self.model(key.removeprefix("deepslate_"))
                self.assertEqual(self.model(key)["elements"], twin["elements"])
                self.assertNotEqual(self.model(key)["textures"], twin["textures"])

    def test_masonry_staggered_courses_are_flush_across_edges(self):
        self.assertEqual(set(DRESS), set(BRICKS))
        for key in BRICKS:
            head, tail = {}, {}
            for face, uv, top, skin, h in courses(key):
                x, y, X, Y = face
                if x == 0 and top[0] == 0:
                    head[y] = h
                if X == 16 and top[2] == 16:
                    tail[y] = h
                self.assertGreater(h, 0.18)
                self.assertTrue(0 <= x < X <= 16 and 0 <= y < Y <= 16)
            self.assertEqual(head, tail, key)
            self.assertTrue(head)
            self.assertEqual(set(head.values()), {DRESS[key].depth})
            self.assertLessEqual(max(self.l[key]["face_quads"].values()), 64)
            for e in self.model(key)["elements"]:
                self.assertGreaterEqual(min(e["from"]), 0)
                self.assertLessEqual(max(e["to"]), 16)

    def test_turf_has_one_recessed_soil_bed(self):
        name = entry("block/grass_block")
        pack = {name: b'{"elements":[]}'}
        turf_bed(pack)
        (layer,) = json.loads(pack[name])["elements"]
        self.assertEqual(set(layer["faces"]), {"up"})
        self.assertEqual(layer["faces"]["up"]["texture"], "#soil")
        self.assertTrue(15.8 < layer["to"][1] < 16)

    def test_bottles_have_independent_support_and_do_not_overlap(self):
        parts = json.loads(self.d[a + "blockstates/" + RACK + ".json"])["multipart"]
        self.assertEqual(len(parts), 4)
        for i, (key, (x, z)) in enumerate(zip(BOTTLES, SOCKETS)):
            self.assertEqual(parts[i + 1]["when"], {f"has_bottle_{i}": "true"})
            self.assertEqual(parts[i + 1]["apply"]["model"], "block/" + key)
            model = self.model(key)
            vertices = np.concatenate([v for _, _, _, v in quads(model)])
            self.assertAlmostEqual(vertices[:, 1].min(), 2.35)
            for axis, c in ((0, x), (2, z)):
                self.assertLessEqual(np.max(np.abs(vertices[:, axis] - c)), 2)
            self.assertEqual(self.l[key]["components"]["hollow neck"], 4)

    def test_cauldron_content_heights_and_tints(self):
        for key, suffixes in VESSELS.items():
            states = json.loads(self.d[a + "blockstates/" + key + ".json"])["variants"]
            self.assertEqual(len(states), len(suffixes))
            for i, suffix in enumerate(suffixes):
                name = key + suffix
                self.assertEqual(
                    states[f"level={i + 1}" if suffix else ""]["model"], "block/" + name
                )
                liquid = [
                    (face, v)
                    for _, normal, face, v in quads(self.model(name))
                    if face["texture"] == "#content"
                ]
                self.assertEqual(len(liquid), int(key != "cauldron"))
                if liquid:
                    face, v = liquid[0]
                    self.assertEqual(
                        face.get("tintindex"), 0 if key == "water_cauldron" else None
                    )
                    self.assertEqual(set(v[:, 1]), {(9, 12, 15)[i] if suffix else 15})
                    self.assertEqual(set(v[:, 0]), {2, 14})
                    self.assertEqual(set(v[:, 2]), {2, 14})

    def test_detect_duplicate_front(self):
        m = self.model("gold_block")
        m["elements"].append(m["elements"][0])
        with self.assertRaisesRegex(ValueError, "overlapping planes"):
            validate_shell(m)


class Surfaces(unittest.TestCase):
    def test_brick_depth_is_not_double_counted(self):
        im = Image.new("RGB", (16, 16), (96, 95, 91))
        im.putpixel((3, 4), (86, 106, 58))
        n, s = read("mossy_stone_bricks", im)
        self.assertLessEqual(np.ptp(n[..., 3]), 5)
        self.assertLess(s[4, 3, 0], s[4, 4, 0])

    def test_unrefined_metals_and_rock_are_separate(self):
        im = Image.new("RGB", (16, 16), (95, 95, 95))
        im.putpixel((3, 2), (203, 113, 65))
        im.putpixel((4, 2), (53, 121, 104))
        for key in ("raw_copper_block", "copper_ore", "deepslate_copper_ore"):
            n, s = read(key, im)
            self.assertEqual(int(s[2, 3, 1]), 234)
            self.assertEqual(int(s[2, 4, 1]), 11)
            if key != "raw_copper_block":
                self.assertEqual(int(s[2, 1, 1]), 10)
            self.assertTrue((s[:, :, 3] == 255).all())

    def test_dark_coal_retains_cleavage_without_glowing(self):
        im = Image.new("RGB", (16, 16), (98, 98, 98))
        im.putpixel((4, 2), (27, 24, 24))
        for key in ("coal_ore", "deepslate_coal_ore"):
            _, s = read(key, im)
            self.assertGreater(int(s[2, 4, 0]), int(s[3, 4, 0]))
            self.assertEqual(int(s[2, 4, 1]), 14)
            self.assertTrue((s[:, :, 3] == 255).all())

    def test_iron_does_not_emit_when_the_grate_is_hot(self):
        im = Image.new("RGBA", (16, 16), (241, 136, 62, 255))
        _, s = read("blast_furnace_front_on", im)
        y, x = np.indices((16, 16))
        heat = (y >= 8) & (y < 12) & np.isin(x, (6, 8, 10))
        self.assertTrue(np.array_equal(s[..., 3] < 255, heat))
        self.assertTrue((s[heat, 1] < 230).all())
        cold = read("blast_furnace_front", im)[1]
        self.assertTrue((cold[..., 3] == 255).all())
        _, smoker = read("smoker_front_on", im)
        self.assertTrue((smoker[:, :2, 3] == 255).all())

    def test_iron_stays_on_the_hoop_and_bung(self):
        for name in ("barrel_side", "barrel_top", "barrel_top_open", "barrel_bottom"):
            _, s = read(name)
            y, x = np.indices((16, 16))
            steel = (
                np.isin(y, (3, 4, 11, 12))
                if name == "barrel_side"
                else ((x >= 3) & (x < 5) & (y >= 8) & (y < 10) & (name == "barrel_top"))
            )
            self.assertTrue(np.array_equal(s[:, :, 1] == 230, steel))
            self.assertTrue((s[~steel, 1] == 9).all())

    def test_do_not_engrave_a_specular_highlight(self):
        im = Image.new("RGB", (16, 16), (96, 78, 27))
        for j in range(16):
            im.putpixel((j, j), (239, 222, 197))
        n, s = read("gold_block", im)
        self.assertTrue((n[..., :2] == 128).all())
        self.assertTrue((s[..., 1] == 231).all())
        self.assertEqual(np.ptp(n[..., 3]), 0)
        im.putpixel((3, 3), (81, 161, 121))
        _, s = read("weathered_copper", im)
        self.assertEqual((s[3, 3, 1], s[0, 0, 1]), (11, 234))

    def test_minor_parts_keep_own_surface(self):
        for k, (palette, category) in STOCK.items():
            p = "carving/" + k
            self.assertEqual(material_label(base + p + ".png", "base"), category)
            _, s = read(p)
            self.assertEqual(
                bool(s[0, 0, 1] >= 230), category in ("steel", "brass", "cast")
            )
