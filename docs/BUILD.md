# 从源码构建

[返回首页](../README.md) · [2.1 依赖和启用顺序](STACK.md) · [已发布的 2.0](https://github.com/miluu2333/Glade-MC/releases/tag/v2.0.0)

## 2.3 雕刻 · Alpha 3

在 `main` 上准备 Python 3.12 和本机 Java 版 1.21.1 原始客户端。把示例中的路径换成本机 JAR 的位置。在仓库根目录安装依赖，下面两条构建命令任选一条。

```sh
python -m pip install -r requirements.txt
# S1 公开独立版，主线默认等同于 --style carved
python build.py --client inputs/1.21.1.jar --out dist/a3
# S2 本机增强独立版，推荐个人使用
python build.py --client inputs/1.21.1.jar --style carved-local --out dist/a3
```

单独启用所选的 ZIP 即可。组合版需另行准备四个底包。[接手开发](../CONTRIBUTING.md)列出了测试步骤和各阶段源码快照。

[主包、扩展构建与叠放顺序](SAMPLES.md) · [Alpha 2 源码](https://github.com/miluu2333/Glade-MC/tree/snapshot/carved-alpha2) · [Alpha 2 说明](CLOSEUPS.md)

## 2.3 雕刻 · Alpha 1

复现 Alpha 1 请在 [Alpha 1 快照](https://github.com/miluu2333/Glade-MC/tree/snapshot/carved-alpha1)上使用 `--style carved`。组合包改用 `--style carved-stack` 和专用的 `--plants-only` 适配结果，详见[雕刻版安装与验证](CARVING.md)。将两个版本的输入目录分开，避免混入旧版草地过渡。

## 2.2 林野

在主线上显式选择 `--style grove` 或 `--style grove-stack`。Python 3.11 或以上，建议使用 3.12。下载、验证、组合版的准备步骤和各类输出见[林野指南](GROVE.md)。

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python build.py --client inputs/1.21.1.jar --style grove --out dist/grove
python build.py --client inputs/1.21.1.jar --style grove-stack --out dist/grove
```

## 2.1 历史构建

准备 Java 1.21.1 原始客户端。按[依赖表](STACK.md)下载指定版本，将构建需要读取的三个文件放在 `inputs/`。原版色图模式已包含本地材质贴图。适配器只在本机读取原始文件，写入 `dist/`，保留作者原包。

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python build.py --client inputs/1.21.1.jar --style vanilla
python compat_mb3d.py "inputs/MB-3D Items Pack 1.6.0.zip"
python compat_plants.py inputs/Vervada-s-enhanced-plants.zip --client inputs/1.21.1.jar
```

| 参数 | 用途 |
| --- | --- |
| `--style vanilla` | 生成 Glade-MC-2.1.0-Vanilla-local.zip，保留原版色图 |
| `--style addons` | 分别生成 Signals、Connections、Flow、Minerals，可按需单选 |
| `--style fusion` | 另一种秋桦与麦田配色，替换 Vanilla，未纳入当前组合验收 |
| `--style studio` | 独立重绘路线，另可搭配 `--stay-true` 或 `--full-pbr` |

仅原版色图方案使用本次测试的五包顺序。所有命令支持 `--out`。构建旧版本应先切换到 `v2.0.0` 标签，使用独立的源码目录与输出目录。

---

## 2.0 历史构建说明

以下命令、文件名和统计只适用于 `v2.0.0` 标签。

### 准备输入

使用 Python 3.11 或更新版本，建议使用已验证的 Python 3.12。先在自己的启动器中安装原版 Java 1.21.1。创建 `inputs` 目录，放入该版本的原始客户端 JAR 并命名为 `1.21.1.jar`。构建适配版还需放入 [Stay_True_1.21.zip](https://www.curseforge.com/minecraft/texture-packs/stay-true/files/5493450)。也可以直接把命令中的文件名换成现有文件的绝对路径。

构建器只读这两类输入，启动时核对 SHA-256。它不启动游戏，不读取账号、启动器配置或玩家世界。安装依赖后，可全程离线构建。

| 输入 | SHA-256 |
| --- | --- |
| Java 版 1.21.1 原始客户端 | `499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99` |
| Stay True 1.21，CurseForge 文件 5493450 | `4ba60e5e757d90386f94a37964fef50b1d02bc4987d8cbeb77f47c0f1eeadf4c` |

### 生成

在仓库根目录执行。推荐在 Python 虚拟环境中安装依赖。

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python build.py --client inputs/1.21.1.jar
```

独立版在 `dist/Glade-MC-2.0.0.zip`。如需适配版，执行下面的命令。

```sh
python build.py --client inputs/1.21.1.jar --stay-true inputs/Stay_True_1.21.zip
```

输出 ZIP 可直接放进游戏的资源包目录。旁边的 `*.coverage.json` 逐项说明物品改动，`*.summary.json` 记录检查结果、贴图类型和 ZIP 校验值。用 `--out` 可更改输出目录。

### 完整材质模式

公开 ZIP 只给本项目自行绘制的贴图生成材质图。在任一命令后加 `--full-pbr`，还会从本机客户端及所选底包的颜色、亮度和透明度计算额外的法线、粗糙度相关通道和高度信息。示例使用开发截图的组合。

```sh
python build.py --client inputs/1.21.1.jar --stay-true inputs/Stay_True_1.21.zip --full-pbr
```

| 生成模式 | 材质贴图对数 | 启用方法 |
| --- | ---: | --- |
| 公开独立版 | 911 | 单独使用 |
| 公开适配版 | 911 | 放在 Stay True 上方 |
| 本地独立版 | 2,070 | 用 `-local.zip` 替换公开独立版 |
| 本地适配版 | 3,997 | 用 `-StayTrue-local.zip` 替换公开适配版，保留 Stay True |

每对由法线图 `_n.png` 和材质图 `_s.png` 组成。统计包含动画、变体和可能未被当前渲染器选用的图像，不能用它推算物品数量。含外部输入计算结果的 `-local.zip` 仅供本机使用。提交代码或发版时请保留 `dist/` 和 `inputs/` 的忽略规则。

### 验证和修改

- `src/icons.py`、`src/flora.py` 定义像素绘制方法和调色板。
- `src/models.py`、`src/relief.py` 生成物品模型。`src/blocks.py` 处理放置后的功能方块。
- `src/gear.py`、`src/textiles.py`、`src/joinery.py` 负责装备、织物与容器。
- `src/compat.py` 生成红石读数和 Stay True 连接规则。`src/pbr.py` 生成材质图。
- `data/items-1.21.1.tsv` 是干净客户端导出的物品标识与渲染标志，含空物品 `air`。换游戏版本时应重新测量这份表并更新模型解析器。
- `src/validate.py` 在输出 ZIP 前核对归档、引用、尺寸、材质图配对和动画元数据，逐一检查 16 档信号强度与 81 种方向组合。它还会拒绝与输入资源同路径且像素完全相同的彩色图片。
- `tests/` 的 9 项测试无需客户端，覆盖图标、渲染标志、几何、材质图、双向读数和错误输入。

构建器固定条目顺序、时间戳和压缩参数。发布文件用 Python 3.12 验证过，跨平台时底层压缩库的版本仍可能影响 ZIP 校验值。

### 已知边界

- 仅支持 Java 版 1.21.1，资源包格式为 34。未覆盖模组注册的物品。
- 适配版和独立版都通过了静态检查。实机截图来自开发阶段的独立测试环境，不代表所有模组、光影、动画帧和物品组件组合都经过实测。
- 使用 Continuity 时，底包里部分旧连接规则会在日志中报告未知方块或蘑菇柄覆盖规则错误。适配版增加了修正规则，某些加载器仍会读取底包的原始规则。遇到局部接缝，可先用独立版排除底包冲突。
- 本地完整模式需要兼容的光影才能显示额外的材质通道。预设针对 Complementary Unbound r5.8.1，其他光影请按其文档设置。
