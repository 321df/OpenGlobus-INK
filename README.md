# OpenGlobus-INK · ИНК-2С

一台机械计算机怎样用齿轮追踪飞船的位置？在浏览器中拆开苏联 Globus ИНК-2С，沿着电磁铁、棘轮和差速器，找到每秒一次的电脉冲如何传到地球仪。

**[打开预览](https://321df.github.io/OpenGlobus-INK/)**　·　[交互三维](https://321df.github.io/OpenGlobus-INK/Viewer/index.html#2)　·　[传动实验台](https://321df.github.io/OpenGlobus-INK/Viewer/bench.html)　·　[下载 Blender 工程](https://github.com/321df/OpenGlobus-INK/releases/latest)

[![点击转入三维拆解视图。前面板与罩壳分离，球架和机芯留在中间。](assets/02.jpg)](https://321df.github.io/OpenGlobus-INK/Viewer/index.html#2)

| [去壳 · 查看机芯](https://321df.github.io/OpenGlobus-INK/Viewer/index.html#1) | [球内 · 追踪极轴](https://321df.github.io/OpenGlobus-INK/Viewer/index.html#6) | [局部 · 差速器](https://321df.github.io/OpenGlobus-INK/Viewer/index.html#15) |
|:--:|:--:|:--:|
| [![裸机](assets/01.jpg)](https://321df.github.io/OpenGlobus-INK/Viewer/index.html#1) | [![剖面](assets/06.jpg)](https://321df.github.io/OpenGlobus-INK/Viewer/index.html#6) | [![差速器](assets/15.jpg)](https://321df.github.io/OpenGlobus-INK/Viewer/index.html#15) |

### 球面地图

[![隔着观察罩看分层设色地形、俄文地名和十字准线](assets/04.jpg)](https://321df.github.io/OpenGlobus-INK/Viewer/index.html#4)

[进入地图近景](https://321df.github.io/OpenGlobus-INK/Viewer/index.html#4) · [查看原始贴图](https://github.com/321df/OpenGlobus-INK/blob/v0.9.1/Source/Ink/Globus_relief.jpg) · [制图依据和局限](docs/map.md)

## 动手看一遍

- 在 **观察** 里拖动「分层拆装」，找到球架背后的传动机架。切到 [12 号观察位](https://321df.github.io/OpenGlobus-INK/Viewer/index.html#12)，沿双孔梁找到横轴。点选零件可查看配合关系和资料编号。
- 在 **驱动** 里选手动，单步加脉冲，再看 [电磁铁](https://321df.github.io/OpenGlobus-INK/Viewer/index.html#45) 和 [计数机构](https://321df.github.io/OpenGlobus-INK/Viewer/index.html#25)。网页按运动关系更新机构。
- 在 **实验台** 选择 12 V 往返工况，拖过 32 秒换向点。比较摆臂回零时球架和极轴的读数。这里回放 C++ 计算轨迹。[实验条件与局限](docs/experiments.md)

## 装配与试车

[![从机芯封装到地球仪试转。点击播放高清片段。](assets/assembly.gif)](https://321df.github.io/OpenGlobus-INK/#demo)

上图节选自 80 秒装配工程。首屏和图版均由公开模型实渲。打开三维需加载约 85 MB 的本地几何与贴图，建议使用支持 WebGL 2 的桌面浏览器。网速较慢时可先看[高清短片](https://321df.github.io/OpenGlobus-INK/#demo)。

| 下载 | 打开方法 |
| --- | --- |
| [离线交互版](https://github.com/321df/OpenGlobus-INK/releases/latest/download/OpenGlobus-Viewer.zip) | 解压后双击目录中的 `index.html`，保留相邻文件夹。 |
| [Globus-Atlas.blend](https://github.com/321df/OpenGlobus-INK/releases/latest/download/Globus-Atlas.blend) | 可编辑主模型。109 个观察位，4,759 个零件对象，含铭文、线股和子形体。 |
| [Globus-Assembly.blend](https://github.com/321df/OpenGlobus-INK/releases/latest/download/Globus-Assembly.blend) | 装配、去壳运行、合盖及整机试车。时间轴 1–1920，24 fps。 |
| [Globus-Bench.blend](https://github.com/321df/OpenGlobus-INK/releases/latest/download/Globus-Bench.blend) | 标称落点往返。时间轴 1–3841，60 fps，64 秒。 |

工程用 Blender 5.2.4 LTS 制作。源码仓库含可编辑底稿和重建脚本。完整工程与离线网页在 [Releases](https://github.com/321df/OpenGlobus-INK/releases) 中另行提供。[从源文件重建](docs/build.md)

## 哪些能从实物中确认？

以 Ken Shirriff [拆解研究](https://www.righto.com/2023/03/reverse-engineering-globus-ink-soviet.html)中的 ИНК-2С 为基准。地球仪使用项目原绘的 8640 × 4320 地形图。地名、着色及台站位置含推定。资料索引提供原作链接，未打包参考照片、视频、手册或游戏资源。

[零件清单](Checks/Parts.csv)记录父级、安装位置、传动关系和证据。A 表示有直接依据的特征，B 表示可辨外形或布局，H 表示含工程推定。按对象主标记计，A 为 40，B 为 435，H 为 4,284。同一个件上可以同时有可见外形和推定尺寸。尤其是梁后连接、球内支架、齿数和载荷，仍需更多实物证据。请勿将模型用于实际导航或作为原厂加工图。

[资料索引](References/Index.csv) · [配对关系](Checks/Pairs.csv) · [其他接触](Checks/Contact_links.csv) · [装配检查](Assembly/Checks/Rig.json) · [模型统计](Checks/Model.json)

## 许可与贡献

代码采用 [GPL-3.0-only](LICENSE)。项目模型、自制渲染、自编文字与原创数据采用 [CC BY-SA 4.0](LICENSE-ASSETS.txt)。署名、字体和网页依赖见 [NOTICE](NOTICE.md)。欢迎通过 Issues 提供照片出处、时间码、观察位及零件编号，尤其是被夹板遮挡的传动路径。

**English** · An independent reconstruction of the Soviet Globus INK-2S electromechanical navigation display. [Explore in 3D](https://321df.github.io/OpenGlobus-INK/Viewer/index.html#2), [replay the landing drive](https://321df.github.io/OpenGlobus-INK/Viewer/bench.html) or [download editable Blender files](https://github.com/321df/OpenGlobus-INK/releases/latest). Concealed geometry and physical parameters include engineering hypotheses.
