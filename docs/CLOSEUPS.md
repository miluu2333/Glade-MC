# 雕刻 · Alpha 2

本页保留第二版的构建方式和验证记录。复现这版请使用 [Alpha 2 源码快照](https://github.com/miluu2333/Glade-MC/tree/snapshot/carved-alpha2)。当前版本见 [Alpha 3 安装与选项](SAMPLES.md)。

[首页](../README.md) · [Alpha 1 安装与底包准备](CARVING.md) · [来源与许可](NOTICE.md)

面向 Minecraft Java 版 1.21.1。参考[零雾05_Fogg05 的公开演示](https://www.bilibili.com/video/BV1UJn2zmEWh/)中工位和器具的分件方式。模型、零件贴图与材质参数由本项目生成。视频、第三方资源、光影和本机派生文件均不随源码分发。

## 主包三选一

| 文件名末尾 | 用途 |
| --- | --- |
| `-Carved.zip` | 独立版，单独启用，附独立绘制的物品与装备 |
| `-Carved-Stack.zip` | 公开组合主包，需四个底包 |
| `-Carved-Stack-local.zip` | 本地组合主包，在相同四个底包之上增加本机生成的材质通道，仅供本机使用 |

组合版的已选资源包从上至下依次为雕刻主包、Vervada 1.0.1 雕刻植物适配版、3D Default 1.16.0、Classic 3D 2.0.0-a.9、MB-3D 1.6.0 适配版、默认资源。底包适配与前版一致。旧主包可以留在未启用列表中。

数值显示按需安装。把本版 `-Signals.zip` 或 `-Signals-dual.zip` 中的一个放在主包上方。它们保留雕刻版炼药锅的分格观察窗。旧版通用读数包会覆盖锅体，不要混用。

## 构建

使用 Python 3.12，依照[构建指南](BUILD.md)准备本机客户端。先安装依赖和测试，再按需要选下方命令。传入 `--models-dir` 时，该目录要包含按[上一版说明](CARVING.md#构建)准备的四个底包。

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python build.py --client inputs/1.21.1.jar --style carved --out dist/alpha2
python build.py --client inputs/1.21.1.jar --style carved-stack --out dist/alpha2
python build.py --client inputs/1.21.1.jar --style carved-stack --models-dir inputs/carved-stack --out dist/alpha2
python build.py --client inputs/1.21.1.jar --style carved-signals --out dist/alpha2
python build.py --client inputs/1.21.1.jar --style carved-signals --dual-signals --out dist/alpha2
```

Alpha 2 快照默认构建林野。复现 Alpha 1 请从 [snapshot/carved-alpha1](https://github.com/miluu2333/Glade-MC/tree/snapshot/carved-alpha1) 单独取源码。

## 方块变化

- 织布机的七道经线在前沿折回，下面是独立的彩色线轴。制图台的地图绕过两个相邻侧面，罗盘和纸卷单独建模。锻造台保留整块金属板，只有扣件凸起。桶箍、铆钉和木条使用不同的材质参数。
- 普通书架增加斜放书籍。雕纹书架以原版六个槽位决定书本出现的位置。书脊、纸芯、封皮、缎带和金属扣分别成形。
- 八种瓶类物品拆出玻璃和瓶内物。普通、喷溅和滞留药水只给液体染色。酿造台按三个瓶位的占用情况显示瓶子，方块状态没有药水种类，瓶内示意色固定。
- 空锅、三档水、三档细雪、熔岩共八种状态。锅体前后各三格观察窗，亮格随实际液位自下而上变化。滴水石锥保留原生上下方向和五种段型。
- 草、泥土、砂土、沙砾与雪先生成连续的 48×48 高度场，再切为九片。50 份连接规则与 Alpha 1 逐字节一致。只对 32 种自然地表和 5 种同类砌体启用过渡。

## 实测范围

独立版、公开组合和本地组合分别在 Java 1.21.1 客户端的独立测试环境中核验。资源与相邻面测试使用客户端实际渲染器。搭配 Fabric API 0.116.4、Continuity 3.0.0、Iris 1.8.8、Sodium 0.6.13。以下数量为每个方案单独的实测数。

| 检查 | 结果 |
| --- | --- |
| 方块清单 | 1,062 项中 76 个 ID 指向分件模型，含共用的铜材变体。90 份模型含局部构件，70 种不同几何结构 |
| 状态 | 322 组通过，包含书架四向六槽全部 256 种组合、8 种瓶位、8 种锅体和 10 种滴水石锥 |
| 物品 | 1,332 个非空物品各绘制三个角度。1,269 个普通模型三轴有投影，63 件走专用渲染，未发现空白或缺失。这里不代表逐件人工重制 |
| 相邻规则 | 235,320 次六向检查中 1,798 次应触发并触发。302,808 次名单外接触均未触发。3,584 种八邻域排列中 2,160 种触发 |
| 关闭 Continuity | 额外用本地组合复测，六向和八邻域过渡均未触发 |

完整材质显示需要支持 LabPBR 的光影。另在集成世界中核对了本地组合与单向读数。使用单独安装的 Complementary Unbound r5.8.1 和[实测预设](../examples/Glade-Unbound-23.txt)，本地组合在未加读数时载入了 3,678 张法线和 3,730 张高光贴图。光影有版本相关的生物群系、末地变量、台阶属性与编译警告。测试场景能正常载入，未验证所有环境和整合包性能。
