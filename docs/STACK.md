# 原色立体组合 · Java 1.21.1

[返回首页](../README.md) · [构建命令](BUILD.md) · [作者与许可](NOTICE.md)

先保持原版配色，再做物体轮廓和表面反光。Glade 默认不覆盖基础彩色 PNG。其它模型包会自带少量纹理，花草、宝石和食物等外观会随之变化。只使用 Glade 时得到材质图和部分场景模型，完整的背包效果需要下面的组合。

## 资源包列表从上到下

| 顺序 | 来源 | 放入资源包目录的文件 |
| --- | --- | --- |
| 可选 | [3D Armor 0.9.4.2](https://modrinth.com/mod/armor-3d/version/ap0X7Uod) · AvatarKage | 实验环境使用其纯资源内容配合 EMF 和 ETF。选用作者的模组方式时遵循原项目说明，不要重复启用。 |
| 01 | Glade 原版色图和 LabPBR | `Glade-MC-2.1.0-Vanilla-local.zip` |
| 02 | [Vervada 1.0.1](https://modrinth.com/resourcepack/3d-plants/version/pm2leIDD) · Valdr687 | 用 `compat_plants.py` 生成的 `Vervada-1.0.1-Glade-local.zip` |
| 03 | [3D Default 1.16.0](https://modrinth.com/resourcepack/3d-default/version/ii4vkhQ0) · GeForceLegend | 作者原包 |
| 04 | [Classic 3D 2.0.0-a.9](https://modrinth.com/resourcepack/classic-3d/version/kxAXta7M) · ThePinkHacker | 作者原包，Alpha 版 |
| 05 | [MB-3D 1.6.0](https://modrinth.com/resourcepack/mb3d-items-pack/version/1.6.0) · mbanders | 用 `compat_mb3d.py` 生成的 `MB-3D-Items-1.6.0-Glade-compat.zip` |
| 底部 | 默认资源 | 游戏自带 |

在游戏资源包列表里手动排好顺序。原版色图组合不需要 Stay True、旧版 Glade 和上述两个适配包的未处理原件。MB-3D 的一部分物品贴图与 3D Default 的模型坐标不匹配。适配器把这些贴图移入独立路径，保留其原有模型。植物适配器修复旧路径，调整花卉图标大小，对仍然只由薄片组成的 28 个背包物品补充几何厚度，沿用现有造型工具。世界中密集的草、藤与叶片仍会使用薄片。

## 光影与显示

实测使用 Fabric 0.16.14、Iris 1.8.8、Sodium 0.6.13、Continuity 3.0.0、EMF 3.2.4 和 ETF 7.1。装备扩展按需启用。默认的木板接缝、金属高光和矿石凹凸需要支持 LabPBR 的光影。几何造型可在关闭光影后显示。

[实测预设](../examples/Glade-Unbound-21.txt) 适用于 [Complementary Unbound r5.8.1](https://modrinth.com/shader/complementary-unbound)。先备份现有设置，再在光影菜单中导入。卡顿时可先关闭 POM。四个扩展默认关闭，按需放在 01 上方。Signals 显示红石读数，Connections 提供连接纹理，Flow 标识流向，Minerals 突出矿石边框。连接纹理需要相应渲染支持。实测光影下水面箭头很淡，熔岩更清晰。

## 实测覆盖

原版基线和五包组合分别由游戏物品渲染器绘制 8 页。逐项按标识核对，排除 air。下表以模型继承链分类，一个物品只计一次。

| 类型 | 数量 |
| --- | ---: |
| 原版平面图标，现可解析出三轴尺寸非零且带面的模型元素 | 603 |
| 原版已有几何模型，组合替换了模型或父模型 | 308 |
| 模型及父模型沿用原版，可能仍有材质或光影变化 | 358 |
| 游戏特殊渲染，如旗帜、床、箱子和头颅 | 63 |

共 1,332 个非空 ID，未发现空白格或缺失模型。888 格的实拍像素有变化，其余 444 格在这次正面背包视角下与基线一致。部分工具从正面看保留原轮廓。纸张、玻璃、箭羽和部分植物依然很薄。三轴尺寸检查不能证明每个面都封闭，也不代表所有放置方块、穿戴动作、动画帧和模组物品均逐项验证。

另外检查了 423 条附加模型状态引用，422 条解析到模型、1 条走游戏特殊渲染。Glade 原色包内有 1,866 对材质图，包含 1,012 对方块、605 对物品、234 对实体和 15 对穿戴盔甲贴图。贴图对数不能当成物品数量。实测用独立的 Java 客户端，不保证其它加载器和整合包完全一致。
