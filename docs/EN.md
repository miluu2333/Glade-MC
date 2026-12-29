# Glade · 林间微光

Glade is a pixel-art resource pack and an offline Python generator for Minecraft Java Edition 1.21.1. It adds recessed furnaces, tools on crafting tables, layered bookshelves, carved item edges, woven bedspreads and redstone numbers you can read from either side.

![Crafting table, furnace and bookshelf in the development build](workbench.png)

[Download the latest release](https://github.com/miluu2333/Glade-MC/releases/latest) · [中文](../README.md) · [Item coverage](coverage.json)

## Install

Choose **one** resource pack. Keep the ZIP intact. Open **Options → Resource Packs → Open Pack Folder**, place the ZIP inside and enable it in the game.

- **Glade-MC-2.0.0.zip** runs on its own.
- **Glade-MC-2.0.0-StayTrue.zip** requires [Stay True 1.21 by HaiMcFly](https://www.curseforge.com/minecraft/texture-packs/stay-true/files/5493450). Put Glade above Stay True and select Fancy leaves. Some older connected texture rules in the base pack may produce warnings in Continuity.

The screenshots show a development build with Stay True, Complementary Unbound and locally generated material maps. Icons, geometry and redstone labels also work without shaders. For reflections and surface detail, select LabPBR in a compatible shader. [Example settings](../examples/Glade-Unbound.txt) target Complementary Unbound r5.8.1.

## Build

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
