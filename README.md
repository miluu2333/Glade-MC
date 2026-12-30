<p align="center"><img src="docs/pack.png" width="96" height="96" alt="秋色白桦与草方块"></p>

<h1 align="center">林间微光 · Glade</h1>

<p align="center">Minecraft Java 版 1.21.1<br>原版配色 · 立体模型 · 金属反射 · LabPBR 表面细节</p>

<p align="center"><a href="docs/SAMPLES.md">雕刻安装指南</a>　·　<a href="docs/BUILD.md">从源码构建</a>　·　<a href="CONTRIBUTING.md">接手开发</a>　·　<a href="https://github.com/miluu2333/Glade-MC/releases">历史发布</a>　·　<a href="docs/EN.md">English</a></p>

## 2.3 雕刻 · Alpha 3

**当前开发主线为 `main`，版本为 `2.3.0-alpha.3`。** [验收快照](https://github.com/miluu2333/Glade-MC/tree/snapshot/carved-alpha3)保留了这一版的原始源码。后续改进请从最新的 `main` 新建分支，向 `main` 提交 PR。

在主线上运行 `python build.py --client inputs/1.21.1.jar` 默认生成 **S1 公开独立版**。旧版林野仍可用 `--style grove` 构建，见 [2.2 安装指南](docs/GROVE.md)。

甘蔗的折叶从茎节长出，紫水晶沿着附着面长出主晶和侧晶。门扇开合时，窗孔侧壁和铰链一起转动。箱子的木壳与锁扣分开处理，铁傀儡身上的藤蔓、铸铁和裂纹各有自己的粗糙度。

第一次使用建议选 **S2 本机增强独立版**。在本机用 `--style carved-local` 生成一个 ZIP 即可。关闭光影能看到模型厚度。支持 LabPBR 的光影可读取表面凹凸和反光。主包的衔接范围仍是自然地表和五种同类砌体，玻璃、铜格栅、异种木板等功能可以单独选装。

[主包与 19 个可选扩展](docs/SAMPLES.md) · [构建命令](docs/SAMPLES.md#构建) · [验证范围](docs/SAMPLES.md#验证范围) · [Alpha 2 源码](https://github.com/miluu2333/Glade-MC/tree/snapshot/carved-alpha2)

## 2.3 雕刻 · Alpha 2

制图台上的地图从台面垂到两侧，海岸线绕过折角。弓、箭羽和靶纸分别挂在制箭台上。织布机有七道绕过横梁的经线，木桶的铁箍与木板各有自己的反光。

[构建与安装方法](docs/CLOSEUPS.md) · [光影预设](examples/Glade-Unbound-23.txt) · [上一版源码](https://github.com/miluu2333/Glade-MC/tree/snapshot/carved-alpha1)

关掉光影仍可看到模型的厚度。主包内不含光影，红石读数可单独安装。

### Alpha 1 的边界与木作

![草地与泥土、石块、木板、铁块和工坊的交界](docs/carved-limits.png)

沿着第二排从左往右看。泥土、石头、花岗岩接住草边，从橡木板起就能看到清楚的切边。跨材质过渡只用于自然地表，五种指定砌体各自延续同种砖的灰缝。

![木桶的搭扣和工作台上独立的九块面板、手锤与锯齿](docs/carved-wood.png)

Alpha 1 给 **75 个方块 ID** 配了分部件模型，包含共用造型的氧化、涂蜡变体。上面两张图均在关闭光影时拍摄。[Alpha 1 安装、衔接范围与实测](docs/CARVING.md)保留在这里。Alpha 2 加入滴水石锥后，共 **76 个方块 ID**，沿用相同的衔接范围。

## 2.2 林野

![秋桦、绒球葱与郁金香，草地过渡到木板小径](docs/grove-blooms.png)

花丛有前后的层次，麦穗会随生长阶段变化。靠近木墙可以看见板缝凹进板面，木结仍留在表层。换个角度看，抛光金属、带釉陶瓦和风化铜的高光各不相同。

第一次使用可选 **Grove 独立版**。习惯原色物品的玩家可选 **Grove Stack 组合版**，按[林野说明](docs/GROVE.md)安装四个配套模型包。上图为本地组合版的游戏实拍，启用了 Continuity 和单独安装的 Complementary Unbound。资源包本身不含光影。

## [2.1 已发布版本](https://github.com/miluu2333/Glade-MC/releases/tag/v2.1.0) · 原色模型和独立绘制

2.1 的本地原色组合保留原版色图。Glade 提供木板与砖缝的起伏、金属反光、工坊细节和钢轨等模型。物品、建筑与植物分别复用 [MB-3D](https://modrinth.com/resourcepack/mb3d-items-pack/version/1.6.0)、[Classic 3D](https://modrinth.com/resourcepack/classic-3d/version/kxAXta7M)、[3D Default](https://modrinth.com/resourcepack/3d-default/version/ii4vkhQ0) 和 [Vervada](https://modrinth.com/resourcepack/3d-plants/version/pm2leIDD)。这些项目各自保留原有署名与许可。配套模型可能自带局部纹理。

实测 1,332 个非空物品，其中原本使用平面图标的 603 种均能解析到有厚度的模型。358 种沿用原版立体模型，63 种由游戏特殊渲染。详见[安装顺序、覆盖统计与测试边界](docs/STACK.md)。第三方包和本地生成的完整材质不会写进源码仓库。

---

## 2.0 已发布版本

以下下载、图示和覆盖表对应 2.0 的独立绘制路线。2.1 的默认外观以原色立体组合为准。

![工作台上的手锯、凿出的炉口和深浅不同的书脊](docs/workbench.png)

*开发版实机截图，使用 Stay True、Complementary Unbound 和本地生成的完整光影贴图。*

### 先选一个版本

| 使用环境 | 下载 | 启用顺序，从上往下 |
| --- | --- | --- |
| 只想装一个包 | [独立版 ZIP](https://github.com/miluu2333/Glade-MC/releases/download/v2.0.0/Glade-MC-2.0.0.zip) | 林间微光 → 默认 |
| 想要图中的秋色白桦和草木变化 | [适配版 ZIP](https://github.com/miluu2333/Glade-MC/releases/download/v2.0.0/Glade-MC-2.0.0-StayTrue.zip) 和 [Stay True 1.21 原包](https://www.curseforge.com/minecraft/texture-packs/stay-true/files/5493450) | 林间微光适配版 → Stay True → 默认 |

在游戏里打开 **选项 → 资源包 → 打开包文件夹**，放入所选的 ZIP，返回游戏并启用。保留压缩格式。两版选一，不要同时叠加，也不需要下载 GitHub 自动生成的 Source code 压缩包。

物品图标、功能方块模型和红石数字在关闭光影时也能显示。使用 Stay True 时把树叶调到高品质。需要额外的连接纹理时，可另配兼容当前加载器的 [Continuity](https://modrinth.com/mod/continuity)。

### 游戏里的变化

工作台侧面挂着立体工具，炉口向内凹，书架上的书脊有前后层次。打开背包还能看到宝石切面、金属镶边、床品上的星纹和潜影盒的锁饰。

![游戏物品渲染器画出的工具、矿物、食物、盔甲和功能方块](docs/items.png)

红石粉的信号强度从 0 到 15。沿线的两侧各有一组朝向自己的数字，转到对面也能读。显示层只改变外观。

![俯看红石线上的双向信号强度](docs/signal.png)

![橙色白桦树冠下的麦田与花丛](docs/meadow.png)

上图是适配版开发过程中的实机画面。树叶、花丛与作物变化来自独立安装的 [Stay True](https://www.curseforge.com/minecraft/texture-packs/stay-true)，光照来自 [Complementary Unbound](https://modrinth.com/shader/complementary-unbound)。截图中的开发版本和发布版在部分盔甲、箱子和物品边缘上有差异。

### 覆盖范围

构建器按 Java 版 1.21.1 注册表核对 **1,332 个非空物品 ID**。这里统计的是物品类型。药水效果、染色组合、地图内容、第三方模组和自定义皮肤不会被另算成新物品。

| 处理方式 | 数量 |
| --- | ---: |
| 原创物品贴图、独立图标、刷怪蛋斑纹、立体手持模型、三叉戟及望远镜 | 605 |
| 切角、边缘塑形和附加几何细节的方块物品 | 646 |
| 工作台、炉子、书架等功能方块 | 19 |
| 床、旗帜、潜影盒、箱子等特殊渲染物品，含保留皮肤或原外观的 7 种头颅 | 62 |

覆盖方式包括重绘、模型、材质和显示调整。每个 ID 的处理方式都可在[清单](docs/coverage.json)中搜索。方块物品的背包造型和放置后的方块模型分别处理。

两种发布包均含 **915 张彩色贴图与 911 对材质贴图**。其余 4 张为物品盔甲纹饰调色遮罩。要复现开发截图中更多石材、木材与矿物的表面起伏，可按[构建说明](docs/BUILD.md)从自己的客户端和底包计算额外的材质贴图。

## 光影与授权

需要材质反射和凹凸效果时，使用支持 [LabPBR](https://shaderlabs.org/wiki/LabPBR_Material_Standard) 的光影。可参考 [Complementary Unbound r5.8.1 设置](examples/Glade-Unbound.txt)，将资源包支持设为 **labPBR**。若出现掉帧，可先关闭视差遮蔽映射（POM）。

原创生成器、文档和原创资源采用 [MIT 许可](LICENSE)。游戏、第三方素材、光影与截图中呈现的第三方内容保留各自权利，详见[来源与范围](docs/NOTICE.md)。欢迎通过 [Issues](https://github.com/miluu2333/Glade-MC/issues) 提交物品 ID、游戏版本、资源包顺序和问题截图。

**非官方 Minecraft 项目，未经 Mojang 或 Microsoft 批准，与二者无关联。**

NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.
