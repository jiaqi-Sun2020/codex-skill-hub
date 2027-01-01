# Codex Skill Hub

[中文](README.md) | [English](README.en.md)

`codex-skill-hub` 是可复用 Codex Skill 的中央源码与导航仓库。它把项目治理、论文交付、跨项目工具（包括逻辑链教学）和视觉计算能力分开维护，使每项能力只有一个正式源码位置，同时让使用者能够从一个简洁入口找到正确流程。

本仓库当前直接维护 41 个活动 Skill：`10-paper-build` 13 个、`20-project-build` 7 个、`50-core-utils` 11 个、`60-visual-computing` 10 个。版本注册基础设施、外部项目快捷入口、暂存区和归档区不计入活动 Skill。

论文 Skill 按用途分为工作流工具、研究与证据、图件与报告、稿件与审稿四组；可从[论文分类索引](10-paper-build/README.md)直达各入口。分组不改变调用名或论文阶段。

> 仓库可以公开可复用指令、脚本、测试、模板和文档。论文原文、实验数据、学习画像、会话记录、凭据、令牌及机器私有状态不属于公开内容。

## 整体框架

```text
首次项目接入与持续治理   → 20-project-build
研究成果到论文交付       → 10-paper-build
跨项目维护与质量工具     → 50-core-utils
模型回复生成交互界面     → 50-core-utils/openui
网页动画与三维光路图     → 60-visual-computing
学习与逻辑链教学         → 50-core-utils/logic-chain-tutor
外部与兼容入口           → 30-papertrace / 40-skill-registry
待审核与历史材料         → 98-inbox / 99-archive
```

**选入口，看你要交付什么。** 要判断实验结果是否可信、是否需要补对照，用 [20：研究项目管理](20-project-build/README.md#如何接收论文端的补证请求)；要判断现有证据能让论文写到哪一步，用 [10：论文写作与交付](10-paper-build/README.md#写稿时如何交回证据缺口)。两套都能独立使用。写稿发现缺口时，只把**原主张、位置和缺什么证据**交给实验端；结果回来后对照当前稿件的同一主张，不因换了流程就重做分析。

**从研究日志接到论文。** `research-management-pipeline` 可按明确请求复用项目已有日志，或创建一份手动可编辑的 `.agents/research_log.md`：日常随记不用编号，持续追踪的问题使用稳定 RQ 编号。[日志模板与案例入口](20-project-build/README.md#如何接收论文端的补证请求)解释具体用法；`latex-paper-build-skill` 则按需参考日志来组织研究动机、对照与图表阅读顺序，科学主张仍须核对原始证据。日志不是 Agent 指令、授权或实验执行证明，构建与排版任务不要求提供日志。

三层文档各有唯一职责：

1. 本 README 解释仓库级框架、分类和入口选择。
2. 编号分类 README 解释本分类的组件、流程、边界与验证方法。
3. 每个 Skill 的 `SKILL.md` 是正式执行契约；README 不复制其完整规则。

## 分类导航

| 分类 | 性质 | 用途 | 详细说明 |
|---|---|---|---|
| `10-paper-build` | 活动源码 | 从研究逻辑、证据设计和分析走向图件、中文稿、审核与投稿 | [论文构建框架](10-paper-build/README.md) |
| `20-project-build` | 活动源码 | 项目首次接入、治理合同、持续研究管理、协议审核和提交审计 | [项目构建框架](20-project-build/README.md) |
| `30-papertrace` | 外部导航 | 指向 PaperTrace 项目拥有的阅读、教学和资讯 Skill | [PaperTrace 入口](30-papertrace/README.md) |
| `40-skill-registry` | 兼容导航 | 指向仓库内唯一 Skill Registry 源码 | [Registry 入口](40-skill-registry/README.md) |
| `50-core-utils` | 活动源码与基础设施 | 项目信息维护与交接、Skill 发现与审计、训练代码架构、逻辑链教学、网页设计、生成式界面与版本治理 | [核心工具](50-core-utils/README.md) |
| `60-visual-computing` | 活动源码 | 网页实时图形、GSAP 交互动画、性能验证与 Blender 科研光路图 | [视觉计算](60-visual-computing/README.md) |
| `98-inbox` | 未审核暂存 | 保存尚未批准应用的补丁、计划和候选文档 | [暂存规则](98-inbox/README.md) |
| `99-archive` | 历史归档 | 保存不参与当前发现和运行的历史材料 | [归档规则](99-archive/README.md) |

`.agents/` 保存项目 Agent 上下文与长期知识，`.codex/` 保存项目级启动加载。二者不是人类总览的替代品，也不会在根目录生成另一份 `AGENTS.md`。

## 41 个活动 Skill

| 分类 | Skill | 一句话职责 |
|---|---|---|
| 论文构建 | `paper-project-initializer` | 预览并在授权内初始化最小论文入口 |
| 论文构建 | `literature-review` | 发现、筛选、评价和主题综合文献，披露覆盖与证据边界 |
| 论文构建 | `literature-triage-matrix` | 对已有文献集合建立来源可追踪的比较矩阵 |
| 论文构建 | `research-logic` | 形成研究问题、挑战逻辑并按需分析方法融合 |
| 论文构建 | `experiment-design` | 从主张推导证据缺口、对照、消融和结论边界 |
| 论文构建 | `data-analysis` | 检查数据完整性并给出统计、区间和可复核解释 |
| 论文构建 | `research-html-report` | 生成标明证据边界的独立 HTML 报告，支持指定范围的局部修订 |
| 论文构建 | `academic-figure-workflow` | 制作可编辑、可追溯并经过渲染 QA 的学术图件 |
| 论文构建 | `latex-paper-build-skill` | 编排 LaTeX 论文交付，按需参考研究日志组织论证并核对证据 |
| 论文构建 | `paper-audit` | 独立进行整稿模拟审稿与修订回审，只交付有依据的报告 |
| 论文构建 | `paper-polishing-skill` | 在内容获批后完成翻译、结构修订和期刊风格润色 |
| 论文构建 | `prl-manuscript-polisher` | 对技术完整稿件进行 PRL 适配、压缩和证据校准 |
| 论文构建 | `interactive-skill-builder` | 通过访谈、规格和审批门创建或更新 Skill |
| 项目构建 | `project-agent-generator-skill` | 一次性创建缺失的 `.agents` 框架与启动加载 |
| 项目构建 | `research-project-pipeline` | 一次性编排项目发现、接入、验证和交接 |
| 项目构建 | `research-workspace-governance` | 管理研究合同、状态、证据、迁移和追踪关系 |
| 项目构建 | `research-management-pipeline` | 接入后汇总状态、路由最小下一动作，并按请求维护研究随记与问题日志 |
| 项目构建 | `research-direction-audit` | 校准研究主线，诊断阻塞，比较继续、转向、暂缓或结束的依据 |
| 项目构建 | `experiment-protocol-audit` | 只读审核显式 Profile、Protocol、清单和运行证据 |
| 项目构建 | `project-submission-audit` | 在提交或交付前只读审核实际变更面 |
| 核心工具 | `neat-freak` | 重复维护 README、Agent 文档和长期知识的一致性 |
| 核心工具 | `handoff` | 生成紧凑、证据链接明确的后续任务交接 |
| 核心工具 | `agent-team` | 调度真实子 Agent 分工调查、反驳和核验，汇总一份有证据的报告 |
| 核心工具 | `skill-audit-refactor` | 审核、精简、拆分或重构已有 Skill |
| 核心工具 | `training-code-architecture` | 将训练脚本提炼为配置驱动的可复用工程架构 |
| 核心工具 | `find-skills` | 从本机、受管目录与公开生态发现候选 Skill，先审查，再在用户许可时协助安装 |
| 核心工具 | `logic-chain-tutor` | 从指定卡点补齐逻辑链，支持完整推导、初学者演示和引导练习 |
| 核心工具 | `design-taste-frontend` | Taste v2：为公开网页提供艺术方向、版式、配图、动效与视觉检查 |
| 核心工具 | `openui` | 用 OpenUI 将模型回复渲染为交互式聊天界面、仪表盘或消息卡片 |
| 核心工具 | `archify` | 将描述或代码证据转为可交互的独立 HTML 图解及按需的一页解释 |
| 核心工具 | `humanizer` | 在保留原意和事实的前提下减少模板化表达，按授权润色文本 |
| 科研三维绘图 | `blender-optics` | 用 Blender 构建、核对和渲染可编辑的光路示意图 |
| 实时视觉计算 | `celestial-body-formation-skill` | 构建、改进或审核网页中的实时天体视觉效果 |
| 实时视觉计算 | `gsap-core` | 使用 GSAP 核心补间、缓动、交错和响应式动画 API |
| 实时视觉计算 | `gsap-timeline` | 用 GSAP 时间线编排多步骤动画与播放控制 |
| 实时视觉计算 | `gsap-scrolltrigger` | 构建滚动触发、固定和 scrub 驱动的动画 |
| 实时视觉计算 | `gsap-plugins` | 注册和使用 GSAP 的交互、SVG、文本与缓动插件 |
| 实时视觉计算 | `gsap-utils` | 使用 `gsap.utils` 完成值映射、随机、吸附与集合处理 |
| 实时视觉计算 | `gsap-react` | 在 React 或 Next.js 中安全使用 GSAP、作用域与清理 |
| 实时视觉计算 | `gsap-performance` | 优化 GSAP 动画的布局、绘制与批处理开销 |
| 实时视觉计算 | `gsap-frameworks` | 在 Vue、Svelte 等非 React 框架中处理生命周期与清理 |

## 我应该从哪里开始

| 当前目标 | 入口 |
|---|---|
| 初始化或检查论文项目入口 | 使用 [paper-project-initializer](10-paper-build/workflow-tools/paper-project-initializer/SKILL.md)；Agent／记忆／Hook 需专项授权 |
| 新研究项目或尚未接入的遗留项目 | 从 [20-project-build](20-project-build/README.md) 的一次性接入流程开始 |
| 已接入项目的合同、证据或状态发生变化 | 使用项目构建框架中的重复研究管理流程 |
| 实验后决定是否值得继续追查异常 | 独立使用 [研究主线校准](20-project-build/research-direction-audit/SKILL.md)，或从持续研究管理进入 |
| 寻找研究背景或比较已有文献 | 使用 [10-paper-build](10-paper-build/README.md) 的文献发现或矩阵入口 |
| 把已有研究成果整理成论文 | 从 [10-paper-build](10-paper-build/README.md) 当前最早缺失的阶段进入 |
| 更新已初始化项目的 README、`.agents` 或长期知识 | 使用 [50-core-utils](50-core-utils/README.md) 中的持续维护工具 |
| 论文写完，需要模拟审稿或修订回审 | 使用 [paper-audit](10-paper-build/manuscript-review/paper-audit/SKILL.md)；默认只读报告，不自动改稿 |
| 审核一个 Skill 或整理训练代码 | 从核心工具分类选择对应 Skill |
| 需要多名 Agent 分工分析同一问题并交叉核验 | 在允许委派的会话中使用 [agent-team](50-core-utils/agent-team/SKILL.md)，默认只读 |
| 需要寻找、核验或比较外部 Skill | 使用 [50-core-utils](50-core-utils/README.md) 中的 `find-skills`；安装候选仍须先取得明确授权 |
| 设计或改进落地页、作品集、品牌或产品展示页 | 使用 [Taste Skill](50-core-utils/taste-skill/SKILL.md)；仪表盘和应用屏幕不属于其默认范围 |
| 为聊天应用、仪表盘或消息机器人接入生成式界面 | 使用 [OpenUI](50-core-utils/openui/SKILL.md)；配置或部署前核对[来源与授权](50-core-utils/openui/UPSTREAM.md) |
| 将系统、流程、关系或代码架构解释为交互图，或明确要求一页解释 | 使用 [Archify](50-core-utils/archify/SKILL.md)；中央快照不等于全局安装或运行授权 |
| 去除文本中的冗余、空泛拔高或模板化表达 | 使用 [Humanizer](50-core-utils/humanizer/SKILL.md)；文件改写需授权，不替代科学审稿 |
| 从装置草图或元件清单生成可编辑的三维光路图 | 使用 [blender-optics](60-visual-computing/blender-optics/SKILL.md)，不用于光学物理仿真 |
| 构建实时网页图形，或用 GSAP 实现交互、滚动和框架动画 | 使用 [60-visual-computing](60-visual-computing/README.md) 的图形与动画入口 |
| 准备提交、交付或换会话 | 分别使用提交审计与任务交接，不把二者视为自动提交授权 |
| 学习陌生概念、公式或论文方法 | 使用核心工具中的 [logic-chain-tutor](50-core-utils/logic-chain-tutor/SKILL.md) |

## 示例展示：Blender Optics

| 共享波片与合束 · Optical Bench | 元件图鉴 · Scientific Light |
|---|---|
| ![两路光穿过同一片半波片后合束，分至读出和损耗端](60-visual-computing/blender-optics/examples/sample/shared/bench.png) | ![单通道与共享光学元件三维图鉴](60-visual-computing/blender-optics/examples/sample/atlas/light.png) |

[正式样例：六张高清图、三份可编辑工程与独立约束](60-visual-computing/blender-optics/examples/sample/index.md)。对照两种光路，查看共用波片、多点入射和省略支路如何表达。颜色用于辨识，合成示意不代表实测或物理仿真。

## 快速开始

```powershell
git clone https://github.com/jiaqi-Sun2020/codex-skill-hub.git
Set-Location .\codex-skill-hub
```

让 Codex 读取目标目录的 `SKILL.md`，或安装整个 Skill 目录。不要只复制 `SKILL.md`，因为 `scripts/`、`references/`、`assets/` 和 `templates/` 也可能属于执行契约。

最小仓库检查均从仓库根目录运行：

```powershell
git diff --check
python -X utf8 -B ".\50-core-utils\neat-freak\scripts\manage_project_knowledge.py" "." audit
```

分类级命令和测试见相应分类 README；具体执行语义以各 Skill 的 `SKILL.md` 为准。

## 致谢

感谢以下项目的作者与维护者。这里汇总已记录的源码引入、局部改编、方法借鉴和随附工具；具体用途逐项标注。致谢不表示全部项目都是运行依赖，也不表示上游为本项目背书。

| 项目 | 简介与本仓库用途 |
|---|---|
| [Thesys OpenUI](https://github.com/thesysdev/openui) | 生成式 UI 框架，OpenUI Skill 对应的产品；[MIT](https://github.com/thesysdev/openui/blob/main/LICENSE)。 |
| [Thesys OpenUI Skill](https://github.com/thesysdev/skills/tree/5e5ff43cb69752fbbd930f81325b678a87f93a63/skills/openui) | `openui` 入口与 24 份参考的固定来源；该版本未附单独许可声明。 |
| [KKKKhazix / neat-freak](https://github.com/KKKKhazix/khazix-skills/blob/main/neat-freak/SKILL.md) | 借鉴知识整理与工作区一致性思路，用于本地 Neat-Freak。 |
| [Matt Pocock / skills](https://github.com/mattpocock/skills) | 借鉴 handoff 的证据交接，以及 grill-me / grilling 的目标澄清。 |
| [AI ROASTING / find-skills](https://github.com/airoasting/find-skills) | 引入并适配外部 Skill 的发现、审查与安装范围控制。 |
| [Leonxlnx / taste-skill](https://github.com/Leonxlnx/taste-skill) | 引入网页艺术方向、布局和视觉检查，适配本地授权边界。 |
| [tt-a1i / Archify · Cocoon AI](https://github.com/tt-a1i/archify) | 引入交互式架构图与一页解释，保留上游来源和通知。 |
| [Siqi Chen / Humanizer](https://github.com/blader/humanizer) | 引入文本润色，并借鉴去除空泛表达和保留科学含义的方法。 |
| [K-Dense / scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) | 文献综述源码，以及科学构思和批判性思考的方法来源。 |
| [Wen-Yu Chang / Research Hub](https://github.com/WenyuChiou/research-hub) | 文献筛选矩阵的固定来源，本地适配论文工作流。 |
| [研究主线校准的方法来源](20-project-build/README.md#研究主线校准的方法来源) | 研究层次切换、竞争解释与停止条件的设计参考，未引入第三方运行器。 |
| [AIScientists-Dev / Academic Humanizer](https://github.com/AIScientists-Dev/academic-humanizer) | 借鉴作者语气、表达诊断和主张与证据一致性检查。 |
| [daydayup-xq / CNS Paper Figure Gallery](https://github.com/daydayup-xq/cns-paper-figure-gallery) | 科研图件选例、层级与配色角色参考；不复制论文原图。 |
| [Yuan1z0825 / nature-skills](https://github.com/Yuan1z0825/nature-skills) | 借鉴 nature-figure 的论点驱动图件与 nature-reviewer 的一致性检查。 |
| [Haojae / scipilot-figure-skill](https://github.com/Haojae/scipilot-figure-skill) | 借鉴数据先行的可视化顾问思路。 |
| [Connor / academic-paper-writing-skill](https://github.com/xcl2005/academic-paper-writing-skill) | 模拟审稿中区分评审与回复、定位问题和定义闭环。 |
| [Yiran Wang / paperjury-codex](https://github.com/Spark-To-Paper-Skills/paperjury-codex) | 借鉴审稿误读反证、问题去重与关闭条件。 |
| [Stephen D. Turner / skill-peer-review-assistant](https://github.com/stephenturner/skill-peer-review-assistant) | 借鉴有证据的优点陈述与检索覆盖边界。 |
| [GeoGeekLab / scientific-storytelling-skill](https://github.com/GeoGeekLab/scientific-storytelling-skill) | 借鉴反向提纲和问题—答案对齐；不转载其教学材料。 |
| [kangning-huang / science_narrative_skills](https://github.com/kangning-huang/science_narrative_skills) | 借鉴可选的背景、问题与回应叙事视角。 |
| [naplesblue / apple-design-skill](https://github.com/naplesblue/apple-design-skill) | 可选学术图件风格的层级、留白与克制配色参考。 |
| [2TheFar / apple-inspired-design-skill](https://github.com/2TheFar/apple-inspired-design-skill) | 可选图件风格的语义色、可访问性与实渲核验参考。 |
| [Rougier, Droettboom & Bourne / Ten Simple Rules for Better Figures](https://doi.org/10.1371/journal.pcbi.1003833) | 保留 CC0 通用科研作图阅读材料。 |
| [VoltAgent / awesome-codex-subagents](https://github.com/VoltAgent/awesome-codex-subagents) | agent-team 的角色职责划分参考。 |
| [Weizhena / Deep-Research-skills](https://github.com/Weizhena/Deep-Research-skills) | agent-team 的分批调查参考。 |
| [SwarmResearch](https://github.com/SwarmResearch/SwarmResearch) | agent-team 的多方向探索参考。 |
| [Andrej Karpathy / llm-council](https://github.com/karpathy/llm-council) | agent-team 的互评与交叉核对参考。 |
| [LangChain / Open Deep Research](https://github.com/langchain-ai/open_deep_research) | agent-team 的并发研究管理参考。 |
| [OpenAI / Financial Research Agent](https://github.com/openai/openai-agents-python/tree/main/examples/financial_research_agent) | agent-team 的有限修订与复核参考。 |
| [GreenSock / gsap-skills](https://github.com/greensock/gsap-skills) | 引入八个官方动画 Skill 契约，运行库许可另计。 |
| [Blender](https://www.blender.org/) | 光路与元件图鉴的建模、工程回读和 Cycles 渲染工具。 |
| [Noto Fonts](https://github.com/googlei18n/noto-fonts) | 公开光路工程内嵌的 Blender 随附 Noto Sans Math；保留 OFL 通知。 |
| [PBRT](https://www.pbr-book.org/) | 天体视觉 Skill 的渲染方法参考。 |
| [W3C / WGSL](https://www.w3.org/TR/WGSL/) | 天体视觉 Skill 的着色语言规范参考。 |
| [Simple Icons](https://github.com/simple-icons/simple-icons) | Archify 图标来源；各品牌标记的条款见其第三方声明。 |
| [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) | Archify 独立导出中的内嵌字体，保留 OFL 通知。 |
| [kepano / Pele](https://github.com/obsidianmd/pele) | Archify 一页解释中 Mermaid 图表的构建期 SVG 渲染。 |
| [Ryo Mizuta Graphics / Optical Components Pack V1](https://ryomizutagraphics.gumroad.com/l/OpticalComponentsV1) | 可选镜体适配来源；元件包不随本仓库分发，公开样例使用原生模型。 |

完整的固定版本、改动范围与许可通知见[论文来源](10-paper-build/THIRD_PARTY_NOTICES.md)、[核心工具来源](50-core-utils/README.md#来源与许可)、[视觉计算来源](60-visual-computing/README.md#来源与许可)及 [Archify 第三方声明](50-core-utils/archify/THIRD_PARTY_NOTICES.md)。

## 外部项目、来源与许可

PaperTrace 的项目专属 Skill 由其[独立仓库](https://github.com/jiaqi-Sun2020/PaperTrace/tree/main/skills)维护，本仓库只提供导航，不复制其当前源码。Skill Registry 的唯一源码位于 [`50-core-utils/skill-registry/`](50-core-utils/skill-registry/README.md)。

各分类 README 记录与该分类直接相关的迁移来源、开源借鉴和许可证。新增借鉴时，应记录作者或维护者、项目链接、借鉴范围和许可证，不得只在提交信息中留下来源。

本仓库中由 `jiaqi-Sun2020` 原创或有权再许可的内容采用 [MIT License](LICENSE)。第三方来源或衍生部分继续遵守其原始许可证、版权声明和通知要求；根 MIT License 不覆盖或取消这些义务。

[OpenUI 快照](50-core-utils/openui/UPSTREAM.md)的上游提交未附单独许可声明；OpenUI 产品仓库的 MIT 与此快照的许可状态分别记录。
