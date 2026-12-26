# 共享器件与多轨光路 / Shared optics and multiple paths

| 场景 / Scene | Scientific Light | Optical Bench | 可编辑工程 / Editable |
|---|---|---|---|
| 元件图鉴 / Atlas · 4800 × 4457 | [浅色](atlas/light.png) | [深色](atlas/bench.png) | [atlas.blend](atlas/atlas.blend) |
| 共用波片与合束 / Recombination · 4800 × 2581 | [浅色](shared/light.png) | [深色](shared/bench.png) | [optics.blend](shared/optics.blend) |
| 多点入射 / Offset incidence · 4800 × 3428 | [浅色](incidence/light.png) | [深色](incidence/bench.png) | [optics.blend](incidence/optics.blend) |

用 Blender 4.5 LTS 打开副本，切换 `light` / `bench`。三份工程均为原生模型；图鉴展示外观，不表示连接。两条光路均为合成示意，不代表实测、物理仿真或特定实验。颜色用于辨识，不能据此确定波长。

- [合束布局](../shared.json) · [独立约束](../shared.constraints.json)：两路光通过同一片 HWP，在 BD₂ 合至同一出口。θ 为扫描变量，不是零度。PPBS 的透射支路通往 D₁，反射支路通往 Dump。深色图中 BD₂ 标在晶体下方。
- [入射布局](../incidence.json) · [独立约束](../incidence.constraints.json)：两路光共用 17° QWP，在同一 PBS 的不同位置入射，各省略一个输出。NPBS 另有侧入射；“Path / omitted” 是截断符号，不是接收器。浅色 BD 内下支路对比较弱，核对时请放大并参照轨道定义。

Open a copy and switch scenes in Blender 4.5 LTS. The atlas illustrates parts, not connections. Both diagrams are synthetic, not simulations or measurements. In **shared**, θ is symbolic; two paths share one plate and merge at one exit. In **incidence**, one PBS receives two offset inputs; the cut is not a detector. Inspect the faint lower path inside the light-view BD at full size. Use the linked constraints for the declared mappings, not color or miniature labels.

## 复核 / Verify

从 `blender-optics` 根目录按[运行说明](../../references/runtime.md#run)设置 PowerShell 的 `$bl`、`$base` 和包外输出位置 `$out`。以下命令只读取示例，报告写到新目录。Use the runtime variables above from the skill root; keep output outside the package.

```powershell
foreach ($case in 'shared','incidence') {
    & $bl @base verify --file "examples/sample/$case/optics.blend" --layout "examples/$case.json" --constraints "examples/$case.constraints.json" --out $out
    if ($LASTEXITCODE) { throw "Verification failed: $case" }
}
```

图鉴不使用光路约束。图鉴及两条光路均以 `--standard scientific_v2 --no-assets`、Cycles 128 样本渲染。来源核对只覆盖声明的字段，工程绑定约束文件的原始字节。验证方法见[验证边界](../../references/validation.md)。微型图例请放大阅读。

校验前保留约束文件的 UTF-8、LF 原字节。若检出时被转为 CRLF，请核对同版本原件，不要关闭摘要检查。The following SHA-256 values bind the original LF files, not a reformatted copy:

- `shared.constraints.json`: `84a9fb9b2b530e4e00f4deb1b7e936ed63ab7b11e68106bcedd982e8fa152cc5`
- `incidence.constraints.json`: `2ecb959f6126bc940e293742a5593b66cda0f1384c2c4f5fcb74899f76de7b44`

The scenes use native components and Cycles at 128 samples. Verify only the listed evidence against the original constraint bytes. The atlas has no optical graph. The shared scene embeds Blender’s Noto Sans Math for θ; see its `Noto-Sans-Math-OFL.txt` text block.
