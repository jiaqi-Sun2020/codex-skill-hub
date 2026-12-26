# 视觉计算

[English](README.en.md) | [仓库总览](../README.md)

`60-visual-computing` 保存可跨项目复用的网页实时图形和 Blender 科研绘图 Skill。
这些工具覆盖三维光路示意、GSAP 交互动画、性能和可复现验证；不替代天文学问答、物理仿真或
某个具体项目的领域结论，也不会未经项目选择而替换现有动画库。

## 当前 Skill

| Skill | 用途 | 边界 |
|---|---|---|
| `blender-optics` | 从论文图、草图或文字描述重建可编辑的三维光路，回读工程并渲染浅色或光学平台视图。 | 需本机 Blender；第三方元件库可选。几何检查不能证明实验结果。 |
| `celestial-body-formation-skill` | 从几何、能量、时间和采样出发，构建、改进或审核网页中的行星、恒星、中子星、黑洞及其表面与发射结构的实时视觉效果。 | 不用于纯天文学知识问答，也不把视觉近似表述为科学上的天体形成或演化模拟。 |
| `gsap-core` | 使用 GSAP 核心补间、缓动、交错、默认值与响应式动画。 | 只在项目选择或需要 GSAP 时使用，不替代已选动画库。 |
| `gsap-timeline` | 用时间线、位置参数、嵌套和播放控制编排多步骤动画。 | 不把多个独立延迟当成可靠的动画编排证据。 |
| `gsap-scrolltrigger` | 实现滚动触发、固定、scrub 和视差类动画。 | 只处理滚动交互；组件卸载与布局变化仍须在所属框架中处理。 |
| `gsap-plugins` | 注册并使用交互、SVG、文本、物理和缓动插件。 | 不生成私有 registry、`.npmrc` 或认证令牌。 |
| `gsap-utils` | 用 `gsap.utils` 映射、裁剪、插值、随机、吸附和处理集合。 | 工具函数不替代业务状态、可访问性或交互设计。 |
| `gsap-react` | 在 React 或 Next.js 中使用 `useGSAP`、引用、作用域和清理。 | 不把 React 生命周期模式套用到 Vue 或 Svelte。 |
| `gsap-performance` | 优先变换、批处理和受控 `will-change`，降低卡顿。 | 性能建议需要在目标设备和实际页面验证。 |
| `gsap-frameworks` | 在 Vue、Svelte 等非 React 框架中管理挂载、选择器作用域和卸载清理。 | React 应改用 `gsap-react`。 |

## 使用与边界

科研光路图直接读取 [`blender-optics/SKILL.md`](blender-optics/SKILL.md)。未提供独立科学依据时，只报告实际核对的内容，来源一致性保持未验证。

网页天体任务先读取 [`celestial-body-formation-skill/SKILL.md`](celestial-body-formation-skill/SKILL.md)。它要求把空间、能量、时间和采样关系与实际入口、设备和证据绑定；画质认可、运行证据和科学结论仍是独立事实。

天体 Skill 的通用参考资料说明渲染表示与对抗性验证。恒星日珥与中子星材料页只提供可复用的渲染表示、生成顺序与验证边界，不会把视觉参考升级为科学模型。GSAP Skill 按核心 API、时间线、滚动、插件、工具函数、框架和性能路由；它们不安装依赖、不改写打包配置，也不推翻用户已选的动画库。项目专属案例、机器路径、内部构建记录和会话信息不属于本分类，也不应补回公开仓库；需要追溯某个项目时，只能在获得授权的目标项目内读取其自身记录。

## Blender Optics 示例

| 场景 · 可编辑工程 | Scientific Light | Optical Bench |
|---|---|---|
| [元件图鉴](blender-optics/examples/sample/atlas/atlas.blend) · 4800 × 4457 | ![元件图鉴 · 浅色](blender-optics/examples/sample/atlas/light.png) | ![元件图鉴 · 深色](blender-optics/examples/sample/atlas/bench.png) |
| [共用波片与合束](blender-optics/examples/sample/shared/optics.blend) · 4800 × 2581 | ![共用波片与合束 · 浅色](blender-optics/examples/sample/shared/light.png) | ![共用波片与合束 · 深色](blender-optics/examples/sample/shared/bench.png) |
| [多点入射与支路省略](blender-optics/examples/sample/incidence/optics.blend) · 4800 × 3428 | ![多点入射与支路省略 · 浅色](blender-optics/examples/sample/incidence/light.png) | ![多点入射与支路省略 · 深色](blender-optics/examples/sample/incidence/bench.png) |

[输入、独立约束与核对方法](blender-optics/examples/sample/index.md)。在包外副本中编辑。图鉴不表示器件相连；光路是合成示意，不是实验或仿真。

## Blender Optics v2.0 科研绘图标准

新图与图鉴选 `--standard scientific_v2`。标准来自[参数预设](blender-optics/profiles/scientific_v2.json)、[器件定义](blender-optics/scripts/catalog.py)和[原生模型](blender-optics/scripts/hardware.py)。上方示例展示这套标准。绘图单位不等于毫米；尺寸按局部轴向 × 横向 × 高度给出，Ø 表示直径。下表给出建模名义尺寸，不把示意口径当作实验实测。

### 同规格硬件和口径

| 项目 | 标准尺寸与结构 | 允许变化与边界 |
|---|---|---|
| 全局 | 常规缩放 1.00，XY 平面，光心高 1.24；方件默认倒角 0.018、圆件 0.006 | 同规格保持统一。按已确认的规格等比缩放、按需改整面高度，重查杆长和孔径。不为排版缩小单件。 |
| 通用支架、位移台 | 黑底 0.82×0.81×0.09，倒角 0.036；银杆 Ø0.216；双导轨台 1.32×1.16×0.16，抬高 0.36 | `stage:true` 替代底板、缩短支杆，含测量 PBS；不暗示实际位移。 |
| Laser、APD、Detector | 黑机身分别为 1.92×1.15×0.78、0.99×0.89×0.78、同 APD；倒角 0.056；端面 Ø0.302、套筒净孔 Ø0.304 | 光源有警示牌，探测器有接头；APD 双金条。探测器是终端。 |
| Beam Dump / stop、Mirror | 消光筒 Ø0.82、八道肋、内孔 Ø0.518、吸收面中心深 0.58；镜 Ø0.954、厚 0.11、前框净孔 Ø0.906，三调节螺钉 | 吸收、反射和图形截断不可互换。第三方镜体另审。 |
| HWP、QWP、Polarizer、Filter、Lens | 共用圆框 Ø1.124、孔 Ø0.808、片 Ø0.828×0.058；银唇、深色隔离及双面识别环；透镜另加曲面 | 波片和偏振器有刻度；只有已知角度才有指针。无数据不画成 0°。 |
| Shared HWP / QWP | 一片连续膜 0.058×2a×0.74，净窗 2a×0.74，上下梁 0.24×(2a+0.32)×0.15，左右框宽 0.16，四条同色边条与单调节轮 | a 为局部半口径；多条平行轨迹共用一个设定。独立调节的片分别建模。 |
| BD、Relay | 宽 2a、高 0.74、深 d。BD 有侧夹与 (d+0.10)×(2a+0.20)×0.15 底托；Relay 用宽 2a+0.08 的平托 | d、a 由功能确定。入、出和内部轨迹一一登记；BD 按轨核对有符号位移，允许多轨共出口。横向偏移绝对值加局部束半径 < a，束半径 < 0.37。 |
| BBO、LiNbO₃、YVO₄、补偿晶体 | 0.37×0.86×0.74，托板 0.64×1.00×0.10；BBO 内膜，补偿晶体双夹、铜帽 | 材料、补偿量或作用未给定时不猜。 |
| BS、PBS、NPBS、PPBS、Prism | 共系列立方体边长 0.86，膜 0.018×1.206×0.852；边标宽依次 0.042、0.064、0.048、0.075。直角棱镜高 0.86，默认半斜边 0.61 | 膜面多入射按同一实体登记，偏移绝对值 + √2 × 局部束半径 < 0.59；棱镜配对按显式跨度。只画给定的共面传播。 |
| 标记 | Cut 为 Ø0.36 空心圈；scan / omission 为说明文字 | 无底座，无虚构接收器。省略、截断和扫描说明必须有独立依据。 |

### 材质、通道和出图

| 项目 | 标准值 | 用途与验收 |
|---|---|---|
| 机械件 | 阳极黑 #263342、枪灰 #637386、银 #CED9E2、铜 #DAA057；金属度/粗糙度分别 0.72/0.27、0.80/0.24、0.86/0.23、0.72/0.24 | 底座、托件、杆件、调节件；消光 #101420、高反镜 #E4F7FF。警示 #FFCC51，指示灯 #50FFBF。 |
| 通光与识别 | 玻璃 #8AD5EC、薄膜 #53BFD5；HWP #238BFF、QWP #14C784、偏振器 #F2B632、滤片 #A875F5、透镜 #C8D7E5 | 环、连续框同系列，非自发光。BS 黑边、PBS 蓝边 #287CF0；NPBS 银边膜 #91D5D0、PPBS 铜边膜 #FFBD72，另有双标记。 |
| 晶体 | BBO #BD97FF、LiNbO₃ #58DAEF、YVO₄ #FFAC36、补偿 #A7CFFF、BD #79DBB9 | 普通晶体透明混合 0.31；BD 0.58、粗糙度 0.21，减轻顶面高光掩盖内部轨迹。不是透过率。 |
| 光束 | 半径 0.053，光晕半径倍率 2.15，芯发光强度 2.12 | 芯线和箭头表示路径及方向，晕不计入净孔。只检查给定几何，不预测能量。 |
| 通道别名 | 泵浦 `@pump` #8940FA，信号 `@signal` #F32139，触发 `@trigger` #00A273，参考 `@reference` #008EF0，损耗 `@loss` #F77D0D，读出 `@readout` #C13BA5 | 布局也可显式给 RGB。颜色只供辨识；独立核对角色、波长、H/V 强度比例和损耗。 |
| 正交视角 | Scientific Light 基底 #F2F6FA，方位/仰角 8°/65°；Optical Bench 金属孔板 #25354A，15°/48° | 先定硬件与布局，再按投影遮挡与留白比较基准及方位 ±8°、仰角 ±6° 候选，记录 `view_choice`，最后按投影排字。图鉴为便于横向比较，固定 0°/41°，五排。 |
| 光照 | 四面柔光系数 7.7、9.8、3.6、3.6 乘布光尺度平方；深色再乘 0.77；环境强度浅/深 0.54/0.45 | 保留接触阴影、玻璃边缘和金属层次。色号是着色输入，不是成图像素承诺。 |
| 标注 | 无衬线，浅底 #152435、深底 #F6FBFF；光路名义字号为画宽 2.6%，超过 10 个节点取 2.0% | 数学字形按实际覆盖和大写高度校准，保留上下标及 θ。检查最终尺寸；正文主要标签建议可见字高 ≥12 px，缩小时无法辨读则放大或分组，不以色代字。 |
| 渲染 | Cycles、AgX Medium High Contrast、降噪；先实测 GPU，失败用 CPU。预览宽 1600、16 样本；正式宽 4800、128 样本起 | 正式长边至少 4800，按噪声增加；双图同源同精度。看原图、1280 和 680 像素副本。低分辨率或低采样对照不可替代正式图。 |

例外优先级：明确任务 > 项目配置 > 私人偏好 > 上述标准。写明变更及理由，保留同规格和两视图一致性；旧 CLI 不带标准参数时沿用原默认值。缺证据要注明；科学事实、拓扑、单位和端口不能靠偏好覆盖。

### 运行与验证

从本分类的 `blender-optics` 目录运行 PowerShell，使用可信 Blender 及已授权的独立输出父目录。每次在新的 `optics-*` 子目录交付。

```powershell
$bl = Read-Host 'Blender executable'
$out = Read-Host 'Existing output directory outside this package'
$base = @('-b','--factory-startup','--disable-autoexec','--python-exit-code','1','-P','scripts/optics.py','--')
& $bl @base probe --out $out
if ($LASTEXITCODE) { throw 'Probe failed' }
& $bl @base atlas --standard scientific_v2 --no-assets --out $out
if ($LASTEXITCODE) { throw 'Atlas failed' }
& $bl @base build --standard scientific_v2 --preview --no-assets --layout examples/shared.json --constraints examples/shared.constraints.json --out $out
if ($LASTEXITCODE) { throw 'Build failed' }
$file = Read-Host 'Full path of the new optics.blend'
& $bl @base verify --file $file --layout examples/shared.json --constraints examples/shared.constraints.json --out $out
if ($LASTEXITCODE) { throw 'Verification failed' }
```

用 [incidence](blender-optics/examples/incidence.json) 和[对应约束](blender-optics/examples/incidence.constraints.json)替换后两条命令中的成对输入，可检查共享 PBS 和侧入射；正式重建去掉 `--preview`。真实任务先独立转录原始依据，不从布局反推答案。核对 `report.json` 的来源覆盖、缺项、视图、光束、实体、材质和文字回读，再看成图；未检查的字段仍未验证。图鉴用于选型，不含实验关系。见[建模约定](blender-optics/references/modeling.md)与[回归方法](blender-optics/references/validation.md)。

## 来源与许可

`blender-optics` 的公开示例使用原生模型，不包含可选的 Ryo Mizuta Graphics 元件包。含 θ 的光路工程内嵌 Blender 随附的 Noto Sans Math，字体通知保留在工程文本数据块中；详见示例说明。

天体 Skill 由用户从本地 Codex Skill 导入。`references/` 中的说明引用 [PBRT](https://www.pbr-book.org/) 与 [WGSL 规范](https://www.w3.org/TR/WGSL/) 作为方法依据，但未复制其实现或文档。

八个 GSAP Skill 经用户确认从 [GreenSock 的官方 `gsap-skills` 项目](https://github.com/greensock/gsap-skills)导入，仅保留其 `SKILL.md` 执行契约。该上游项目声明 MIT；本分类保留其 [MIT 通知](GSAP_SKILLS_LICENSE)。这不改变或替代 GSAP 运行库自身的许可与依赖要求。

仓库中可再许可的内容适用根目录 [MIT License](../LICENSE)；外部资料继续遵守其自身条款。

## 验证

从仓库根目录运行：

```powershell
$skills = @('blender-optics', 'celestial-body-formation-skill', 'gsap-core', 'gsap-timeline', 'gsap-scrolltrigger', 'gsap-plugins', 'gsap-utils', 'gsap-react', 'gsap-performance', 'gsap-frameworks')
foreach ($skill in $skills) {
  python -X utf8 -B "$env:CODEX_HOME\skills\.system\skill-creator\scripts\quick_validate.py" ".\60-visual-computing\$skill"
  if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
```

无 Blender 依赖的语义回归也从仓库根目录运行：

```powershell
python -X utf8 -B ".\60-visual-computing\blender-optics\tests\semantics_test.py"
```

Blender 回读、渲染和开发回归的运行条件见该 Skill 的运行与验证参考。远程 CI 的离线语义检查不替代 Blender 或图像验收。
