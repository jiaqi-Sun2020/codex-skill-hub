# 样例 1 · 三维元件图鉴与多支路光路

| 内容 | Scientific Light | Optical Bench | 可编辑工程 |
|---|---|---|---|
| 元件图鉴 · 3840 × 2853 | [浅色](atlas/light.png) | [深色](atlas/bench.png) | [atlas.blend](atlas/atlas.blend) |
| 合成光路 · 3200 × 1821 | [浅色](optics/light.png) | [深色](optics/bench.png) | [optics.blend](optics/optics.blend) |

用 Blender 4.5 LTS 打开工程，在场景选择器切换 `light` / `bench`。请在包外副本上编辑。图鉴展示外观，不表示器件相连；光路是合成示意，不是测量结果。颜色、位置、角度与元件次序不是其他实验的默认值。

对照图鉴第一排和光路图：蓝色识别环对应半波片（HWP），绿色对应四分之一波片（QWP），金色对应偏振片，紫色对应滤光片，银灰色对应透镜。每件有一个侧环和两个端环。两种视图共享同一组器件；工程记录了环的安装位置、尺寸和支杆长度，供保存后回读。图鉴和光路分别使用 Cycles 24 和 16 样本渲染。

光路工程绑定[独立的合成约束](optics/study.constraints.json)。从 Skill 根目录按[运行说明](../../references/runtime.md#run)调用 `verify` 时，同时传入 `--file examples/sample-01/optics/optics.blend --constraints examples/sample-01/optics/study.constraints.json`。来源检查仅覆盖声明的条件；识别环外观另行核对。图鉴不走光路验证，可用 [Studio 回归](../../tests/studio_regression.py) 检查两份公开工程。

读图时，沿上支路依次查看晶体上方的 BBO、LiNbO₃ 和 YVO₄；Polarizer 标在金色偏振片左侧。下排 HWP 的 θ 是未赋值的角度参数，QWP 的角度则指定为 30°。两种风格使用相同的标注位置。

两份工程使用原生模型。光路工程内嵌 Blender 随附的 Noto Sans Math，用于 HWP θ；字体声明见工程内的文本数据块 `Noto-Sans-Math-OFL.txt`。PNG 保留原渲染像素，已去除源文件路径。
