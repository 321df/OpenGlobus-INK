# ИНК-2С 的球面地图

[打开观察位 04](https://321df.github.io/OpenGlobus-INK/Viewer/index.html#4) · [查看整张地图](https://github.com/321df/OpenGlobus-INK/blob/v0.9.1/Source/Ink/Globus_relief.jpg) · [俄文标注清单](https://github.com/321df/OpenGlobus-INK/blob/v0.9.1/Source/Ink/Typeset.csv) · [标记点清单](https://github.com/321df/OpenGlobus-INK/blob/v0.9.1/Source/Ink/Marks.csv)

![装配状态下的地图、观察罩与准线](../assets/04.jpg)

在三维模型中选择 **观察 → 准线 · 地表**。透明罩与准线保持固定，球面在下方转动。十字线交点表示模型计算的星下点。切到 07 号观察位可以绕球查看经线和赤道框的相对位置。

## 原图与推定

本项目用地理数据绘制了 8640 × 4320 像素的等距圆柱投影，横向每度 24 像素。原始 JPEG 的 SHA-256 为 `59c15cc1593b8035e3c34418aee970f48beca92bc7bc1c068914d0fd10fa00f5`。主模型、底稿、装配动画、落点回放与浏览器版均内嵌相同的图像。网页载入时会根据设备纹理上限缩小显示，窄屏和轻量预览上限为 4096 像素。

| 图层 | 来源与处理 |
| --- | --- |
| 高程设色 | NOAA National Geophysical Data Center (2006), [2-minute Gridded Global Relief Data (ETOPO2) v2](https://doi.org/10.7289/V5J1012Q), NOAA National Centers for Environmental Information。2026-12-14 核对。地形经过平滑、分层和印刷配色处理。[原始数据说明](https://www.ncei.noaa.gov/metadata/geoportal/rest/metadata/item/gov.noaa.ngdc.mgg.dem:301/html) |
| 自然地理 | [Natural Earth 1:50m](https://www.naturalearthdata.com/downloads/50m-physical-vectors/) 的陆地、湖泊、河道及地理线图层。[数据使用条款](https://www.naturalearthdata.com/about/terms-of-use/) |
| 经纬网与地名 | 根据[资料索引](../References/Index.csv)中 M00、M04、O03、O24 等图重排。每 15° 一条经线，每 10° 一条纬线。小字、配色、个别地名和边界为近似重绘。 |
| 台站与无线电标记 | 根据可见位置估计，数字与实际台站的对应关系尚未全部确认。 |

现代数据和历史标注混用，球面仅用于研究和演示。不能据此判定特定飞行日期的地图版本、精确边界或台站位置，不可用于实际导航。

## 复现制图

下载工程时已经包含贴图。仅在重新绘图时需要下列步骤。建议使用 Python 3.12 和单独的虚拟环境。

```sh
python -m pip install numpy scipy opencv-python-headless pyshp==2.3.1 Pillow
python Source/relief_data.py
python Source/cartography.py rebuild
```

下载器核对[五份数据包的 SHA-256](https://github.com/321df/OpenGlobus-INK/blob/v0.9.1/Source/relief_sha256.json)。默认缓存位于 `Temp/cartography`，地图与标注清单输出到其 `print` 子目录。上游文件可能发生变动，校验失败时请核对版次。设置 `ASCRATCH` 可切换临时目录。若只编辑文字或颜色，可使用现有底图缓存。

原图在本地使用 Arial、Arial Narrow 和 Times New Roman 系列排字，发布的 JPEG 为印刷成图，项目未分发这些字体文件。[字体输出说明](https://learn.microsoft.com/en-us/typography/fonts/font-faq)。可通过 `INK_FONTS` 指向本机已经安装并有权使用的字体目录。缺少对应字形文件时改用随库附带的 Liberation Sans。字体和软件版本的差异会改变字宽、避让排版及文件哈希。

要使用新图，请将确认后的 JPEG 和两个 CSV 复制到 `Source/Ink`，按[重建指南](build.md)重新构建主模型、衍生工程和网页。只替换硬盘上的 JPEG 不会改变已经打包的工程。若要同步修改底稿，还需在 Blender 中替换底稿里的同名图像并重新打包。
