# 从底稿重建

推荐使用干净的仓库副本。脚本将覆盖根目录的同名输出、部分检查表和本地网页，改过的工程请另存。只想查看模型可以直接使用 [Releases](https://github.com/321df/OpenGlobus-INK/releases/latest)。

## Blender 与网页

测试环境为 Windows x64、Blender 5.2.4 LTS（Python 3.13）、外部 Python 3.12、Node.js 与 npm。几何内核依赖 Shapely、mapbox-earcut 和 Blender 自带的 NumPy。以下从仓库根目录执行。用匹配 Blender Python 版本的解释器为原生扩展安装 wheel。

```powershell
py -3.13 -m pip install --target Source/Deps --no-deps shapely==2.2.0 mapbox-earcut==2.1.0
npm ci --prefix Source/Web
python tools/rebuild.py --blender "blender"
python tools/site.py
```

若 Blender 不在 PATH，把最后一项 `"blender"` 换为程序的完整路径。可用环境变量 `INK_DEPS` 指定其他依赖目录。先检查 Blender 的 Python 版本，其他平台需选择对应的原生包。

| 单独执行 | 依赖与输出 |
| --- | --- |
| `python tools/rebuild.py --only atlas` | 从 `Source/Base/Globus-Landing.blend` 可编辑底稿生成主模型与登记表。 |
| `python tools/rebuild.py --only assembly` | 读取主模型，提取静止姿态，按 `Assembly/Source/score.json` 生成场景并复查 1,920 帧。 |
| `python tools/rebuild.py --only bench` | 从主模型提取惯量，匹配基线并制作回放。 |
| `python tools/rebuild.py --only web` | 从主模型导出网页几何，打包并比较 Blender 和 JS 的运动结果。需先运行 npm ci。 |
| `python tools/rebuild.py --only pictures` | 使用主模型与装配工程渲染十张图和 98 帧预览，需 FFmpeg 或 imageio-ffmpeg。 |

默认执行前四项。设置 `BLENDER` 环境变量或追加 `--blender` 可以指定 Blender。已有发布版主模型时可直接重建网页。网页导出保留 `Source/Web/fixtures/landing.js` 中的实验轨迹。离线包输出到 `build/OpenGlobus-Viewer.zip`，静态站点位于 `build/site`。打包脚本按本版的 33 个几何块和 7 张贴图整理，改变模型后请核对块数。

球面使用 [8640 × 4320 地形贴图](https://github.com/321df/OpenGlobus-INK/blob/v0.9.1/Source/Ink/Globus_relief.jpg)。底稿和发布工程均已内嵌。重建主模型时会读取并核对该图。更改贴图请参阅[制图说明](map.md)。`tools/grid.py` 仅输出 `build/UV-test.jpg` 用于排查坐标方向。重建从现有网格开始，包含手工构造和早期迭代保留的结构。输出文件的二进制哈希可能因软件版本、路径和运行环境变化。

## C++ 数值回归

需要支持 C++20 的编译器、CMake 3.18 或以上和 Python 3。测试时使用 MSVC x64。在配置好编译器的终端执行以下命令。

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
ctest --test-dir build -C Release --output-on-failure
```

测试由 `tools/test_drives.py` 启动两个算例，结果写入临时目录。运行参数、断言和数据入口都在该文件中。[实验说明](experiments.md)给出数值含义。仓库包含复核用的输入和预计算结果。修改 C++ 之后，需要重新核对轨迹才能同步到网页或 Blender。
