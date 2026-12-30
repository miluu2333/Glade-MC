"""Resource priorities, blockstate matching, joint semantics and material boundaries."""

from __future__ import annotations

import io
import json
from itertools import product, combinations
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from connections import BORDERS, PREFIX, PATINA
from courses import PLANKS, seam_mask
from glazing import glass, pane_body, panes, GLASS, WINDS, lamps
from fretwork import grates, hole, returns, SIZE, DEPTH, wall
from kiln import kiln
from local import a, base
from models import entry, resolve
from options23 import OPTIONS, badge, borders, timber, gleam
from orchard import sparse, red_birch, senescence, side_grass
from outcrops import ORES
from pbr import maps
from flow import flow
from tuning import tuning, INSTRUMENTS, NOTES
from validate import matches
from woodland import TREES, woodland
from workshop import mineral_mask


def raster(raw):
    return np.asarray(Image.open(io.BytesIO(raw)).convert("RGBA"))


def states(d, key):
    return json.loads(d[a + "blockstates/" + key + ".json"])


def props(d):
    return [
        dict(row.split("=", 1) for row in text.decode("ascii").splitlines())
        for key, text in d.items()
        if key.endswith(".properties")
    ]


class StateSelection(unittest.TestCase):
    def test_dial_layers_follow_each_property_independently(self):
        d = {}
        tuning(d)
        layers = states(d, "note_block")["multipart"]
        self.assertEqual(len(layers), 51)
        self.assertEqual(len(INSTRUMENTS), 23)
        for n, inst, on in product(range(25), INSTRUMENTS, ("false", "true")):
            state = {"powered": on, "note": str(n), "instrument": inst}
            self.assertEqual(
                [
                    r["apply"]["model"]
                    for r in layers
                    if matches(r.get("when", {}), state)
                ],
                [
                    "block/note_block",
                    "block/glade/note_block_pitch_" + str(n),
                    "block/dial/" + inst,
                    "block/dial/power_" + on,
                ],
            )
        self.assertEqual(
            [NOTES[(6 + n) % 12] for n in (0, 6, 12, 24)], ["F#", "C", "F#", "F#"]
        )
        self.assertEqual(
            len({value for k, value in d.items() if k.endswith(".png")}), 50
        )

    def test_season_density_and_decay_compose(self):
        main, red, thin, wilt = {}, {}, {}, {}
        for job, target in [
            (woodland, main),
            (red_birch, red),
            (sparse, thin),
            (senescence, wilt),
        ]:
            job(target)
        for p, q in combinations((red, thin, wilt), 2):
            self.assertFalse(set(p) & set(q))
        self.assertEqual(len(red), 6)
        self.assertTrue(
            all("birch" in k and k in main and main[k] != v for k, v in red.items())
        )
        for tree in TREES:
            name = tree + "_leaves"
            variants = states(wilt, name)["variants"]
            self.assertEqual(len(variants), 14)
            for flags, selection in variants.items():
                dry = flags == "distance=7,persistent=false"
                self.assertEqual(len(selection), 3)
                for slot in selection:
                    self.assertEqual("/dry_" in slot["model"], dry)
                    for overhead in (thin, {}):
                        model = resolve(main | red | wilt | overhead, slot["model"])
                        self.assertEqual(len(model["elements"]) == 1, bool(overhead))
                        if dry:
                            self.assertIn("dry_leaf_", model["textures"]["all"])
                            self.assertFalse(
                                any(
                                    "tintindex" in f
                                    for el in model["elements"]
                                    for f in el["faces"].values()
                                )
                            )

    def test_turf_does_not_paint_the_snow_or_soil(self):
        d = {}
        side_grass(d)
        self.assertEqual(list(d), [base + "grass_block_side_overlay.png"])
        p = raster(next(iter(d.values())))
        self.assertTrue((p[:, :, :1] == p[:, :, :3]).all())
        self.assertTrue((p[:5, :, 3] == 255).all() and not p[9:, :, 3].any())
        self.assertGreater(np.ptp(np.count_nonzero(p[:, :, 3], axis=0)), 1)

    def test_faint_arrows_only_touch_flowing_sprites(self):
        d = {}
        flow(d, faint=True)
        self.assertEqual(len(d), 4)
        for k, n in (("water", 32), ("lava", 16)):
            key = base + k + "_flow.png"
            self.assertEqual(raster(d[key]).shape, (n * 32, 32, 4))
            self.assertIn("animation", json.loads(d[key + ".mcmeta"]))

    def test_every_card_has_its_own_identity(self):
        self.assertEqual(len(OPTIONS), len({v.name for v in OPTIONS}))
        stamps = {badge(v.family, v.glyph, v.priority).tobytes() for v in OPTIONS}
        self.assertEqual(len(stamps), len(OPTIONS))
        self.assertTrue(all(o.name.endswith("-local") == o.client for o in OPTIONS))
        self.assertEqual(len([o for o in OPTIONS if o.family == "glass"]), 3)


class Seams(unittest.TestCase):
    def test_glass_modes_are_distinct_and_keep_tint(self):
        for name, colour in GLASS.items():
            dots = []
            for finish in ["speckled", "diagonal", "clear"]:
                im = np.array(pane_body(name, colour, finish))
                self.assertEqual(im[8, 8, 3], 0 if name == "glass" else 82)
                dots.append(set(zip(*np.where(im[..., 3] > im[8, 8, 3]))))
            self.assertTrue(dots[2] < dots[1] < dots[0])
            self.assertEqual([len(q) for q in dots], [8, 4, 0])
        d = {}
        glass(d, "clear")
        self.assertEqual(len(props(d)), 17)
        for i, flags in enumerate(BORDERS):
            im = raster(d[PREFIX + "windows/glass/" + str(i) + ".png"])
            self.assertFalse(im[1:15, 1:15, 3].any())
            self.assertEqual(bool(im[8, 0, 3]), "l" in flags)
            self.assertEqual(bool(im[8, 15, 3]), "r" in flags)
            self.assertEqual(bool(im[0, 8, 3]), "t" in flags)
            self.assertEqual(bool(im[15, 8, 3]), "b" in flags)

    def test_panels_are_capped_at_exactly_the_open_neighbors(self):
        d = {}
        panes(d)
        for key in GLASS:
            rules = states(d, key + "_pane")["variants"]
            self.assertEqual(len(rules), 16)
            self.assertEqual(len({r["model"] for r in rules.values()}), 6)
            for mask in product([0, 1], repeat=4):
                flags = ",".join(
                    k + "=" + str(bool(bit)).lower() for k, bit in zip(WINDS, mask)
                )
                ref = rules[flags]
                obj = json.loads(d[entry(ref["model"])])
                rim = d[base + obj["textures"]["rim"][6:] + ".png"]
                rotated = np.rot90(raster(rim)[:, :, 3], -ref["y"] // 90)
                actual = tuple(
                    np.count_nonzero(s)
                    for s in (
                        rotated[0, :],
                        rotated[:, -1],
                        rotated[-1, :],
                        rotated[:, 0],
                    )
                )
                self.assertEqual(actual, tuple(8 * bit for bit in mask))
                corner = sum(mask) == 2 and mask[0] != mask[2]
                self.assertEqual(
                    sum("rotation" in p for p in obj["elements"]), 2 * int(corner)
                )
                caps = sum(
                    f["texture"] == "#edge"
                    for p in obj["elements"]
                    for f in p["faces"].values()
                )
                self.assertEqual(caps, {0: 4, 1: 1}.get(sum(mask), 0))
        # Both strips must land on the ends of the same diagonal as the top cap.
        tile = raster(d[base + "glazing/glass_pane_2.png"])[..., 3]
        self.assertTrue(tile[22, 31] and tile[31, 41])
        self.assertFalse(tile[34, 29] or tile[21, 41])

    def test_light_wall_and_grates_use_only_matching_neighbors(self):
        d = {}
        lamps(d)
        self.assertEqual(props(d)[0]["matchBlocks"], "redstone_lamp:lit=true")
        self.assertEqual(props(d)[0]["connect"], "state")
        spec = raster(d[PREFIX + "lamps/0_s.png"])
        self.assertEqual(spec[0, 0, 3], 255)
        self.assertLess(spec[8, 8, 3], 255)
        d = {}
        grates(d)
        self.assertEqual(len(props(d)), 4)
        for kind, p in zip(PATINA, props(d)):
            key = kind + "copper_grate"
            self.assertEqual(p["matchBlocks"].split(), [key, "waxed_" + key])
            self.assertEqual(p["connect"], "tile")

    def test_perforations_are_open_front_to_back_in_every_ctm_state(self):
        data = {}
        grates(data)
        open_pixels = np.array([[hole(x, y) for x in range(SIZE)] for y in range(SIZE)])
        self.assertTrue(0 < DEPTH < 16 / SIZE)
        self.assertEqual(int(open_pixels.sum()), 512)
        for kind in PATINA:
            key = kind + "copper_grate"
            model = json.loads(data[entry("block/" + key)])
            self.assertEqual(len(model["elements"]), 199)
            names = [base + key + ".png", base + "glazing/" + key + "_rear.png"] + [
                PREFIX + key + "/" + str(k) + ".png" for k in range(47)
            ]
            for name in names:
                self.assertTrue(
                    np.array_equal(raster(data[name])[..., 3] == 0, open_pixels)
                )
            for el in model["elements"][1:]:
                self.assertEqual(len(el["faces"]), 1)
                self.assertIn("cullface", next(iter(el["faces"].values())))
        for cut, sign, rows in returns():
            self.assertEqual(
                rows,
                tuple(np.flatnonzero(open_pixels[:, cut - 1] ^ open_pixels[:, cut])),
            )
            self.assertTrue(all(bool(open_pixels[y, cut]) == (sign == 1) for y in rows))
            for vertical in (True, False):
                mask = np.array(wall("a68144", rows, vertical))[..., 3] > 0
                self.assertEqual(
                    tuple(np.flatnonzero(mask.any(axis=1 if vertical else 0))), rows
                )

    def test_wood_is_scoped_and_not_applied_twice(self):
        d = {}
        timber(d)
        pairs = [
            (r["connectBlocks"], k) for r in props(d) for k in r["matchBlocks"].split()
        ]
        self.assertEqual(sorted(pairs), sorted(combinations(PLANKS, 2)))
        self.assertFalse(any(k for k in d if "barrel" in k or "slab" in k))


class MineralSelection(unittest.TestCase):
    def test_kiln_excludes_every_mortar_pixel_and_recesses_the_bed(self):
        d = {}
        name = "red_nether_bricks"
        with patch("kiln.local.img", return_value=Image.new("RGB", (16, 16), "maroon")):
            kiln(d)
        y, x = np.indices((16, 16))
        m = seam_mask(name, x, y)
        spec = raster(d[base + name + "_s.png"])
        self.assertLess(spec[m, 0].max(), spec[~m, 0].min())
        self.assertLess(spec[..., 1].max(), 18)
        self.assertFalse(base + name + ".png" in d)
        obj = json.loads(d[entry("block/" + name)])
        front = [
            e
            for e in obj["elements"]
            if "north" in e["faces"]
            and e["from"][2] < 1
            and e["faces"]["north"].get("cullface") == "north"
        ]
        grout = [e for e in front if e["faces"]["north"]["texture"].endswith("grout")]
        tile = [e for e in front if e["faces"]["north"]["texture"] == "#north"]
        self.assertEqual(len(grout), 1)
        self.assertEqual(len(tile), 13)
        self.assertLess(max(e["from"][2] for e in tile), grout[0]["from"][2])
        for el in tile:
            u, v, U, V = el["faces"]["north"]["uv"]
            self.assertFalse(m[int(v) : int(V), int(u) : int(U)].any())

    def test_full_connect_has_no_internal_ore_border(self):
        d = {}
        borders(d)
        self.assertEqual(len(props(d)), 18)
        for r in props(d):
            self.assertEqual(r["matchTiles"], r["matchBlocks"])
            self.assertIn(r["matchBlocks"], ORES)
            self.assertEqual(r["tiles"].split()[BORDERS.index("-")], "<skip>")
        self.assertTrue(
            all(
                not raster(raw)[1:-1, 1:-1, 3].any()
                for k, raw in d.items()
                if k.endswith(".png")
            )
        )

    def test_repainted_quartz_highlights_cannot_move_the_crystal_edge(self):
        path = base + "nether_quartz_ore.png"
        samples = []
        for shade in ("#ad716c", "#eee5de"):
            im = Image.new("RGB", (16, 16), "#713132")
            im.paste(shade, (4, 3, 9, 12))
            im.paste("#af9582", (7, 5, 13, 9))
            samples.append(maps(path, im, grove=True, carved=True))
        self.assertEqual(*samples)
        spec = raster(samples[0][base + "nether_quartz_ore_s.png"])
        self.assertGreater(spec[7, 6, 0], spec[3, 4, 0])
        self.assertLess(spec[4, 3, 0], spec[3, 4, 0])

    def test_optional_glow_changes_only_the_ore_emission_channel(self):
        def sample(p):
            name = p[len(base) : -4]
            kind = ORES[name]
            host = (85, 38, 40) if kind.startswith("nether_") else (117, 114, 116)
            mineral = (29, 30, 32) if kind == "coal" else (181, 126, 67)
            im = Image.new("RGB", (16, 16), host)
            im.paste(mineral, (5, 2, 12, 9))
            return im

        d = {}
        with patch("options23.local.img", side_effect=sample):
            gleam(d)
        self.assertEqual(len(d), 2 * len(ORES))
        for k in ORES:
            image = sample(base + k + ".png")
            mask = mineral_mask(k, np.array(image))
            self.assertEqual(int(mask.sum()), 49)
            original = maps(base + k + ".png", image, grove=True, carved=True)
            n, s = [base + k + suffix for suffix in ("_n.png", "_s.png")]
            self.assertEqual(original[n], d[n])
            spec = raster(d[s])
            self.assertTrue(np.array_equal(spec[..., :3], raster(original[s])[..., :3]))
            self.assertTrue(np.array_equal(spec[..., 3] < 255, mask))


if __name__ == "__main__":
    unittest.main()
