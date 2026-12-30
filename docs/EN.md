# Glade · 林间微光

Glade is an offline resource pack builder for Minecraft Java Edition 1.21.1.

## 2.3 Carved · Alpha 3

The current development baseline on `main` is `2.3.0-alpha.3`. Run `python build.py --client inputs/1.21.1.jar` to build the public standalone pack **S1**. For the original [Alpha 3 snapshot](https://github.com/miluu2333/Glade-MC/tree/snapshot/carved-alpha3), specify `--style carved` explicitly. Please branch from the latest `main` and open pull requests against `main`. See the [contributor guide](../CONTRIBUTING.md).

Start with **S2** for an independent pack with locally computed surface maps. Run `python build.py --client inputs/1.21.1.jar --style carved-local --out dist/a3` and enable the resulting ZIP. The pack includes articulated doors, crystal tips, folded sugar cane leaves and growing crops. Geometry works with shaders off. A separate LabPBR shader can read the surface maps for wood, hardware, worn iron and armor.

The [pack guide](SAMPLES.md) lists all four main builds and 19 optional packs. Pick one main build. Put add-ons above it, with P4 above P3 and P3 above P2. Choose at most one glass finish, one signal display and one ore treatment. Extra connections use Continuity. By default, only natural terrain and five types of like masonry have connection rules. Keep locally computed packs and third-party dependencies on your own machine.

The [build checksums](carved-alpha3.sha256) cover 23 ZIP files. Alpha 3 fixes glowing light blue and light gray surfaces, separates iron straps from hanging sign boards and keeps fabric patterns on the textile layer. See the [night measurements](SAMPLES.md#夜间对照) for the shader setup and its limitations.

## 2.3 Carved · Alpha 2

The [close-up guide](CLOSEUPS.md) covers 76 block IDs, including ten pointed dripstone variants. The loom has seven bent warp threads. The cartography table carries a map that folds over two sides. The six chiseled bookshelf slots, brewing stand sockets and cauldron levels follow the game state. Eight bottle items have separate models. On the stand, bottle positions update while the liquid keeps a fixed color.

Build one main pack with `--style carved` or `--style carved-stack`. For an optional numerical overlay, build `--style carved-signals` with or without `--dual-signals`. Place one overlay above the main pack. The [Iris settings](../examples/Glade-Unbound-23.txt) target a separate copy of Complementary Unbound r5.8.1. Geometry works with shaders off.

## [2.3 Carved · Alpha 1](https://github.com/miluu2333/Glade-MC/tree/snapshot/carved-alpha1)

Use `--style carved` for a single ZIP. The [Carved guide](CARVING.md) also covers `--style carved-stack` and its separate `--plants-only` adapter. Use one main pack at a time. This build adds component models for 75 block IDs, including shared copper variants. Natural terrain has a 32-block allowlist. Only matching bricks, stone bricks, mossy stone bricks, deepslate bricks and mud bricks continue their mortar lines. Wood, metal, glass and workstations keep clean edges. The comparison views use the Java 1.21.1 client block renderer with shaders disabled.

## 2.2 Grove

Use `--style grove` to build the 2.2 standalone edition. It adds physical plank joints, tiered flowers, wheat, foliage and solid inventory items. Install just its ZIP. Dynamic connections require a CTM implementation such as Continuity. Material maps require a compatible LabPBR renderer. No shaders ship with the pack.

For original-style items use `--style grove-stack` above the four model packs listed in the [installation table](STACK.md). Only add `--models-dir inputs/stack` for a private build with locally derived maps. [Full build guide](GROVE.md) · [Version archive](https://github.com/miluu2333/Glade-MC/releases).

## 2.1 local build

Supply the original game JAR and download the pinned packs from their authors. Keep the outputs local. In the in-game list, use Glade, adapted Vervada 1.0.1, 3D Default 1.16.0, Classic 3D alpha 9, adapted MB-3D 1.6.0, then Default. Equipped 3D Armor is optional and needs compatible EMF and ETF. The tested stack resolved 603 originally flat icons to models with non-zero depth. The 1,332-item inventory also includes 308 changed 3D models, 358 models with vanilla inheritance only and 63 special renderers.

```sh
python -m pip install -r requirements.txt
python build.py --client inputs/1.21.1.jar --style vanilla
python compat_mb3d.py "inputs/MB-3D Items Pack 1.6.0.zip"
python compat_plants.py inputs/Vervada-s-enhanced-plants.zip --client inputs/1.21.1.jar
```

## 2.0 release archive

![Crafting table, furnace and bookshelf in the development build](workbench.png)

[Download 2.0](https://github.com/miluu2333/Glade-MC/releases/tag/v2.0.0) · [中文](../README.md) · [Item coverage](coverage.json)

### Install

Choose **one** resource pack. Keep the ZIP intact. Open **Options → Resource Packs → Open Pack Folder**, place the ZIP inside and enable it in the game.

- **Glade-MC-2.0.0.zip** runs on its own.
- **Glade-MC-2.0.0-StayTrue.zip** requires [Stay True 1.21 by HaiMcFly](https://www.curseforge.com/minecraft/texture-packs/stay-true/files/5493450). Put Glade above Stay True and select Fancy leaves. Some older connected texture rules in the base pack may produce warnings in Continuity.

The screenshots show a development build with Stay True, Complementary Unbound and locally generated material maps. Icons, geometry and redstone labels also work without shaders. For reflections and surface detail, select LabPBR in a compatible shader. [Example settings](../examples/Glade-Unbound.txt) target Complementary Unbound r5.8.1.

### Build from the v2.0.0 tag

Python 3.12 is recommended. Supply your own unmodified 1.21.1 client JAR. The generator reads the files locally and writes into `dist/`. The tests work without the game.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python build.py --client inputs/1.21.1.jar
python build.py --client inputs/1.21.1.jar --stay-true inputs/Stay_True_1.21.zip
```

Both public builds include 915 colour textures and 911 LabPBR pairs. Adding `--full-pbr` to either build also derives maps from local game and optional base-pack images. Keep the resulting `-local.zip` private. The generator checks all 1,332 non-empty vanilla item IDs, model references, texture dimensions and 1,296 redstone state combinations. Coverage includes model and display changes. Seven head types retain their underlying skin or native appearance. Modded items are outside this release.

Original code and artwork are [MIT licensed](../LICENSE). Third-party content remains subject to its own terms. See [credits](NOTICE.md).

NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.
