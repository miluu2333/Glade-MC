# 从 main 接手林间微光

当前开发基线为 **2.3.0-alpha.3**，面向 Minecraft Java 1.21.1，资源包格式 34。后续工作从最新的 `main` 分支开始，PR 的目标也选 `main`。旧分支和标签用于查阅与复现。

## 先跑通一遍

在已克隆的仓库根目录执行。示例采用 Python 3.12，分支名按改动内容替换。

```sh
git switch main
git pull --ff-only origin main
git switch -c feature/barrel-rims
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

单元测试无需游戏文件。构建时用自己的 1.21.1 原始客户端，示例路径可替换。两条命令各生成一个独立包，游戏中只启用其中一个。

```sh
# S1 公开独立版，主线上等同于 --style carved
python build.py --client inputs/1.21.1.jar --out dist/check
# S2 本机增强版，推荐在本机验收材质细节
python build.py --client inputs/1.21.1.jar --style carved-local --out dist/check
```

[安装和组合顺序](docs/SAMPLES.md)列出了全部 4 个主包和 19 个可选包。公开提交前检查 `git diff --cached --stat`。客户端、底包、光影、由本机素材推导的贴图及成品 ZIP 留在本地。来源及再分发边界见[许可说明](docs/NOTICE.md)。

## 从哪里改

| 目标 | 入口 |
| --- | --- |
| 命令、主包组装和版本号 | [build.py](build.py)、[grove.py](src/grove.py) 的 `CARVED_VERSION`。同文件的 `VERSION` 属于林野 2.2 |
| 工位、木桶、金属和砌体 | [workshop.py](src/workshop.py)、[benches.py](src/benches.py)、[cooperage.py](src/cooperage.py)、[metalwork.py](src/metalwork.py)、[masonry.py](src/masonry.py) |
| 生长阶段、甘蔗与晶簇、门窗 | [nursery.py](src/nursery.py)、[spires.py](src/spires.py)、[fittings.py](src/fittings.py) |
| 表面、实体与盔甲纹饰 | [household.py](src/household.py)、[patina.py](src/patina.py)、[inlay.py](src/inlay.py) |
| 主包衔接、额外选项 | [terrain.py](src/terrain.py)、[options23.py](src/options23.py)、[glazing.py](src/glazing.py)、[fretwork.py](src/fretwork.py) |

## 改完如何验收

- 保留原版配色与轮廓。先关光影，从正面和斜侧观察部件的高低关系。木板高于拼缝，铁箍包在桶壁外，门的开合、朝向和铰链要一起检查。
- 再用相同机位和光照查看 LabPBR。木纹、釉面和金属分别判断粗糙度，避免整块镜面或亮色误发光。光影单独配置。
- 主包衔接限定在 32 种自然方块和 5 种各自同类相接的砌体。检查应连接和应断开的两侧。附加衔接保留为可选包。
- 在 [tests](tests) 补上对应状态的回归测试。PR 写清受影响的方块或物品 ID、使用的主包和选项、实际做过的测试和未验证的部分。
- [Alpha 3 验收记录](docs/SAMPLES.md#验证范围)区分了索引、模型和材质覆盖。1,062 个方块 ID 中，238 个涉及包内模型、父模型或自定义状态，包含共用构件。1,332 个物品中有 63 个走特殊渲染路径。新增覆盖时按同一口径记录，特殊渲染单独检查。

## 回到验收版

[林野 2.2](https://github.com/miluu2333/Glade-MC/tree/snapshot/grove-2.2.0) · [雕刻 Alpha 1](https://github.com/miluu2333/Glade-MC/tree/snapshot/carved-alpha1) · [Alpha 2](https://github.com/miluu2333/Glade-MC/tree/snapshot/carved-alpha2) · [Alpha 3](https://github.com/miluu2333/Glade-MC/tree/snapshot/carved-alpha3)

需要对照原版时，可用 `git worktree add --detach ../Glade-A3 snapshot/carved-alpha3` 单独展开。快照上显式指定 `--style carved` 才会生成 S1。主线上仍可用 `--style grove` 和 `--style grove-stack` 构建 2.2。

复现 Alpha 3 时，按[构建命令](docs/SAMPLES.md#构建)准备相同输入，用 [SHA-256 清单](docs/carved-alpha3.sha256)核对对应文件。比如在 PowerShell 中执行 `Get-FileHash dist/check/Glade-MC-2.3.0-alpha.3-Carved.zip -Algorithm SHA256`。后续有意改变成品时请为新版本另存清单，保留本次记录。
