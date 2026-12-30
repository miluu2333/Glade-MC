# 林野 2.2 · Minecraft Java 1.21.1

[首页](../README.md) · [构建](BUILD.md) · [四个模型包与可选穿戴扩展](STACK.md) · [来源与许可](NOTICE.md)

## 选一种玩法

| 版本 | 放进资源包列表 | 外观 |
| --- | --- | --- |
| 独立版 | `Glade-MC-2.2.0-Grove.zip` | 单包使用，配绘制物品与立体模型 |
| 公开组合版 | `Glade-MC-2.2.0-Grove-Stack.zip` 放在四个配套模型包上方 | 沿用配套模型，加入植物、板材、纸张、书本、羽毛和结构材质 |
| 本地组合版 | 用带 `-Stack-local` 的 ZIP 替换公开组合版 | 另按自己客户端和四个模型包的实际贴图计算材质通道 |

在游戏中打开 **选项 → 资源包 → 打开包文件夹**，按所选方案放入 ZIP，保持压缩。组合版列表从上到下依次为林野、适配后的 Vervada、3D Default、Classic 3D、适配后的 MB-3D、默认资源。四个底包的版本和作者链接在[依赖表](STACK.md)。只启用一个林野主包。2.2 已集成连接规则，旧版 Connections 及旧主包请移到未启用一侧。

![第二轮板面、拼缝与砖墙底部的近景](grove-boards.png)

图为本地组合的实际游戏画面。测试环境使用 Fabric、Continuity、Iris、Sodium 和另行安装的 Complementary Unbound r5.8.1。单独加载资源包就有模型厚度，跨块贴图按邻居切换需要 Continuity 或兼容实现，材质通道的高度与反光需要支持 LabPBR 的渲染器。光照、阴影和环境倒影由玩家选择的渲染环境决定。

## 构建本地组合

先按[构建指南](BUILD.md)准备依赖和客户端。将 3D Default 1.16.0 和 Classic 3D 2.0.0-a.9 原包放在 `inputs/stack/`，再将对应版本的 MB-3D、Vervada 交给兼容脚本。将下方命令中的文件名换成自己的文件名。

```sh
python compat_mb3d.py "inputs/MB-3D Items Pack 1.6.0.zip" --out inputs/stack
python compat_plants.py inputs/Vervada-s-enhanced-plants.zip --client inputs/1.21.1.jar --out inputs/stack
python build.py --client inputs/1.21.1.jar --style grove-stack --models-dir inputs/stack --out dist/grove-private
```

构建器核对四个文件的 SHA-256，依照 1.21.1 使用的覆盖目录读取纹理。将私用产物和第三方文件留在本机。公开组合不带这些文件，也不含基于它们生成的逐像素材质。

## 如何检查

- 横向铺十块木板，墙脚转九十度。贴近观察板面、窄缝和切断端，木纹不会随明暗变成横沟。剖面回边用于遮住相邻方块剔除底面后留下的空隙。
- 在草、石、泥土和砾石之间走动。连续地表按 3×3 整体计算高度和法线，随后切成九片。玻璃、铜格栅与部分磨制石另用 47 种框边。对非整面状态、活动部件和透明面保留适合其形状的边界。
- 对照 10 种树叶、14 种小花、8 个小麦阶段。树冠和密集叶片沿用部分双面薄片。花朵和麦秆有独立体积。麦田和花海的面数会上升。
- 在物品栏和展示框检查纸、空地图、已写入地图、羽毛与箭。游戏在手持时仍可使用专用地图、盾牌、三叉戟等渲染方式。

## 覆盖范围

构建报告在 ZIP 同一目录。`.blocks.json` 列出 1,062 个方块状态文件及其处理方式，包含保留原有边界的条目。这里统计文件名，每个文件还可包含多种朝向和状态。91 条 CTM 规则覆盖按材质选择的接缝，未对每一对方块进行视觉验收。`.surfaces.json` 列出各材质图来源和分类，`.summary.json` 记录文件摘要、注册表和地图通道计数。

首轮在独立版和本地组合版各绘制 1,332 个非空物品。1,269 个常规模型的烘焙面在三个主轴均有投影，63 个由游戏专门绘制。此项检查不能代替逐个造型审美或所有染色、纹饰与动画状态的人工验收。后续板缝、草石、花瓣与麦粒调整在本地组合复拍 20 个机位。实际正式整合包、其他游戏版本及其模组物品不在本次验证内。

## 归档

[2.1 原色模型及绘制版](https://github.com/miluu2333/Glade-MC/releases/tag/v2.1.0) 和 [2.0 独立及 Stay True 版](https://github.com/miluu2333/Glade-MC/releases/tag/v2.0.0) 仍可分别使用。源码标签 `snapshot/grove-pass1` 对应最初的林野实拍，包含修正前的墙脚与麦穗。
