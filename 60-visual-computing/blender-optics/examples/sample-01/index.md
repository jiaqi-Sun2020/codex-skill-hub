# 样例 1 · 三维元件图鉴与多支路光路

| 内容 | Scientific Light | Optical Bench | 可编辑工程 |
|---|---|---|---|
| 元件图鉴 · 3840 × 2853 | [浅色](atlas/light.png) | [深色](atlas/bench.png) | [atlas.blend](atlas/atlas.blend) |
| 合成光路 · 3200 × 1821 | [浅色](optics/light.png) | [深色](optics/bench.png) | [optics.blend](optics/optics.blend) |

用 Blender 4.5 LTS 打开工程，在场景选择器切换 `light` / `bench`。请在包外副本上编辑。图鉴展示外观，不表示器件相连；光路是合成示意，不是测量结果。颜色、位置、角度与元件次序不是其他实验的默认值。

光路工程保留[独立的合成约束](optics/study.constraints.json)绑定。从 Skill 根目录按[运行说明](../../references/runtime.md#run)调用 `verify` 时，同时传入 `--file examples/sample-01/optics/optics.blend --constraints examples/sample-01/optics/study.constraints.json`。图鉴不走光路验证。

两份工程使用原生模型。光路工程内嵌 Blender 随附的 DejaVu Sans Mono 以保留 θ 字形；字体声明随工程保存在文本数据块中。PNG 保留原渲染像素，已去除源文件路径。
