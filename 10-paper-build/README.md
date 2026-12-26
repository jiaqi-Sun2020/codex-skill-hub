# 论文构建框架

[中文](README.md) | [English](README.en.md) | [返回根 README](../README.md)

`10-paper-build/` 按四个源码目录维护十三个 Skill，用于把研究问题、证据和分析组织成可审核的图件、中文作者审阅稿及最终投稿材料。本目录是论文构建分类的人类入口；每个 Skill 的正式执行规则仍以其 `SKILL.md` 为准。

> 论文 Pipeline 管理研究论证和交付物，不执行具体研究任务，不虚构数据，也不会因为图件、编译或润色通过而宣告科学主张成立。

## 整体框架

**这篇论文要回答什么？什么证据足以回答？** 阶段 1 定问题，阶段 2 定所需证据，阶段 3 检查实际结果支持什么。能回答的部分进入写稿与审核；还不能回答的，只回到需要补的那一步。已有项目不必从 0 重来。[查看八个阶段的负责人、产物与退出条件](#stage-guide)。

```mermaid
---
config:
  htmlLabels: false
  flowchart:
    nodeSpacing: 14
    rankSpacing: 34
    padding: 8
---
flowchart TD
    accTitle: 论文阶段 0–7：从工作目标、研究问题和证据到作者审定的稿件
    accDescr: 常规主线为 0、1、2、3、5、6、7。阶段 4 是可选的研究简报。阶段 3 发现数据或代码存疑，留在 3；缺计划外对照，回 2；可靠反证只重开 1 的相关假设，再到 2 设计判别检验。原方案、预算和授权已覆盖的对照留在 3。英文润色须经作者批准。
    s0["0 · 接收与盘点"]
    s1["1 · 研究逻辑与<br/>可选文献支线"]
    s2["2 · 实验与证据设计<br/>主张 → 所需证据"]
    s3["3 · 研究执行与分析"]
    verify["数据/代码存疑<br/>留在 3 核查"]
    s4["4 · 研究简报<br/>可选 HTML"]
    s5["5 · 图件与中文稿"]
    s6["6 · 整稿预审与<br/>作者审核"]
    s7["7 · 英文润色与<br/>投稿检查"]
    s0 --> s1
    s1 --> s2
    s2 --> s3
    s3 -.-> verify
    s3 -.->|缺计划外对照| s2
    s3 -.->|可靠反证<br/>只重审该假设| s1
    s2 -.-> s4
    s3 -.-> s4
    s3 -->|证据足以作答| s5
    s5 --> s6
    %% 仅用于布局：两个侧注上下错开，不新增流程箭头。
    verify ~~~ s4
    s6 -->|作者批准| s7
    classDef stage fill:#EAF0F1,stroke:#546A70,color:#182C32
    classDef focus fill:#115852,stroke:#115852,color:#FFFFFF
    classDef optional fill:#F8FAFA,stroke:#65787D,color:#33484D,stroke-dasharray:4 3
    class s0,s1,s2,s5,s6,s7,verify stage
    class s3 focus
    class s4 optional
```

**阶段 2 交付的是证据计划，不是实验结果。** 在 `experiment_plan.md` 中，把每项主张连到已有证据或具体缺口：要比较哪些条件、需要什么对照、推导或来源，什么结果会迫使作者收窄主张？若是从阶段 3 带着可靠反证回来，先在 1 重审受影响的假设，再在 2 设计能区分候选解释的检验。若只是缺对照，且原方案、预算和授权已经覆盖，直接留在 3 补证。

- **文献（1）**按需发现或比对。核查未改变问题、假设或贡献边界，就回发起核查的阶段。
- **简报（4）**可以分享阶段 2 的计划，也可以分享阶段 3 的进展。它不是审批门，写稿不必经过 4。
- **图件（2 → 5）**按需规划和制作：先决定图要回答什么；证据就绪后，`academic-figure-workflow` 将可编辑源、导出、图注、来源和 QA 交给中文稿。

### 分析结束后，从哪里接续？

假如「A 在大规模输入上的优势接近零」，这个数字本身并不告诉你该不该换假设。**先查结果是否可信，再分清：缺一个对照，还是关键预测确实落空？**

| 你已经知道什么 | 下一步 |
| :--- | :--- |
| **结果还不可靠**：样本、代码版本或统计口径存疑。 | **留在 3 核查。** 暂不解释该异常；若代码偏离设计，修正并复验。若代码无误、比较本身不公平，回 2 修设计。 |
| **缺一个对照**：问题没变，已有结果也没推翻假设。 | **回 2 补设计。** 只补缺的比较与判据。若已在原方案、预算和授权内，直接接 3，不重开选题。 |
| **关键预测落空**：证据可靠，且反证落在假设声称的适用范围内。 | **回 1 重审该假设，再到 2 设计检验。** 保留原问题，设计能区分候选解释的证据；获准后接 3。仅仅“不显著”不属于这种情形。 |

**再做一轮，还是停下？** 新证据到手，就按同一[回看规则](workflow-tools/latex-paper-build-skill/references/paper-pipeline.md#after-analysis)判断。已有明确范围的答案就进 5，负结果也可以写；证据不足且无可行检验，就暂停这条支线，保留未知。补证也可以是推导或核对文献，不一定要做实验。作者另提新问题可从 1 开始，但提出问题不等于授权执行。

### 写稿时如何交回证据缺口

先记下**原主张和出处**（稿件版本、段落、图号或审稿意见 ID），再问：支持这句话，究竟缺什么？

| 手头的证据 | 最小下一步 |
|---|---|
| 已有有效分析回答了这个问题 | 留在论文端，引用对应版本，在证据支持的范围内表述；不重算。 |
| 旧数据能回答，但尚未做这个比较 | 把问题、数据版本和所缺比较交给分析负责人；只补这项分析，不开新实验。 |
| 需要新观测、对照或正式实验代码变更 | 把原主张、位置、缺口及判定条件交给[项目研究管理端](../20-project-build/README.md#如何接收论文端的补证请求)，或直接交给项目授权执行者。提出请求不等于批准开跑。 |

**例：同一种选点规则，不一定选中同一批位置。** 如果论文只需说明两组用了相同规则，引用已有方法即可。若论文声称“两组在同一批位置比较”，则先查实际位置记录能否配对；只有现有材料答不了、且这项主张仍有必要时，才提出补采请求。

**回到主张，不是回到旧页码。** 若原句从旧稿 P4 移到新稿 P6，用原主张及上下文、图号或意见 ID 确认 P6 是唯一对应处。找不到或有两处都像，就请作者定位，不改稿、不关单。即使找到 P6，也要核对回传的证据版本、结果和范围：若只支持“规则相同”，则“位置相同”仍待核，或提请作者收窄表述。

### 从研究日志组织论文论证

写提纲、段落或安排图表阅读顺序时，可参考项目内已获准使用的研究日志；手写“实验随记”没有 RQ 编号也能使用。只读与当前问题有关的条目；没有日志时继续使用已提供的证据，不新建日志、不搜索其他项目。构建或排版任务不需要日志。

- 用日志交代为何选择某个对照、为何调整解释，以及负结果意味着什么；按研究问题组织论证，不照抄记录时间线。发现时间、记录时间和实验执行时间分别判断。
- 将想法、计划、观察与已核实结果分开。数字、性能、显著性和因果主张回到推导、数据、图件或运行记录；只有日志记载时，标为记录中的观察或保留待核，不能当成独立验证。
- 论文工作交接可按标题、时间戳、原句或 RQ 回链；正式论文引用支持证据，不自动公开私人日志路径、问题编号或个人备注。

正式边界见[论文端日志使用规则](workflow-tools/latex-paper-build-skill/references/paper-pipeline.md#using-a-research-diary-in-the-manuscript)；记录端提供[可填写模板](../20-project-build/research-management-pipeline/references/research_log.md)和[通用教学案例](../20-project-build/research-management-pipeline/references/research-log-examples-public.md)。

调用示例：“使用 `latex-paper-build-skill`，参考现有研究日志解释这一段的对照选择；区分当时的想法与已核实证据，不按日志时间线照搬，也不修改日志。”

## 可重复调用的目标澄清回路

任一阶段都可按需进入：已有材料与决定 → 当前阻塞问题 → 最小下一动作 → 返回原阶段。默认先轻量检查，目标清楚时不强制访谈；不是新增阶段或 Skill。

`latex-paper-build-skill` 负责触发、范围和返回路由，`research-logic` 只处理科学问题。唯一执行协议见[目标澄清参考](workflow-tools/latex-paper-build-skill/references/goal-clarification.md)，这里不复制提问规则。

- 工作目标、科学问题、验收条件与行动权限分别判断；负结果和证据不足也是允许的研究结果。
- 重入复用可定位的已有决定，只重开变化影响的分支；聊天新目标与正式合同冲突时先确认，不同时执行两套目标。
- `intake.md` 保存工作目标或正式合同指针，`research_logic.md` 保存科学问题，阶段产物保存局部决定；`pipeline_context.md` 只导航。
- 普通聊天未经授权不保存，也不保证跨会话恢复；旧工作区缺少新字段不自动重生成或补写。

调用示例：“使用 `latex-paper-build-skill`，在当前图件阶段只澄清尚未确定的图件信息，复用已确认目标和权限，然后返回图件工作流；不要重建工作区。”

## 第一性原理

1. **先有主张，再设计证据。**不能从已有图表或方便运行的实验反推更强结论。
2. **研究执行不属于论文 Skill。**计算、现场、实验室、定性或其他研究工作由项目代码、领域 Skill 或人工专家完成。
3. **数据分析与作图分工。**`data-analysis` 判断数据、统计和不确定性是否可信；`academic-figure-workflow` 把获准材料转成图件。
4. **图件是证据表达，不是证据本身。**视觉和结构 QA 通过不能提升科学主张状态。
5. **中文内容先审核，英文润色后执行。**除非用户明确覆盖，先确认科学内容、边界和图表意图，再翻译和适配期刊。
6. **简单项目保持简单。**没有图件、统计或 HTML 报告需求时，不生成空目录、空 manifest 或形式化占位物。

## 十三个 Skill 的唯一职责

四个目录只用于找到 Skill；不是四个执行阶段。调用名、独立使用方式和生成的论文项目目录均不变。

| 源码分组 | Skill | 负责 | 不负责 |
|---|---|---|---|
| `workflow-tools` | [`latex-paper-build-skill`](workflow-tools/latex-paper-build-skill/SKILL.md) | Pipeline 编排、LaTeX 架构、图件装配、交叉引用和编译 | 重复实现统计分析或制图逻辑 |
| `workflow-tools` | [`paper-project-initializer`](workflow-tools/paper-project-initializer/SKILL.md) | 发现、预览、受控初始化最小入口并交接阶段 | 完整研究规划、默认启用 Hook 或重建已有项目 |
| `workflow-tools` | [`interactive-skill-builder`](workflow-tools/interactive-skill-builder/SKILL.md) | 通过访谈、规格确认、审批门和验证创建 Skill | 绕过作者确认生成最终 Skill |
| `research-cycle` | [`research-logic`](research-cycle/research-logic-skill/SKILL.md) | 问题构思、逻辑挑战和条件性方法融合 | 自动选出获胜方案、实现代码或验证假设 |
| `research-cycle` | [`literature-review`](research-cycle/literature-review/SKILL.md) | 文献发现、筛选、来源评价与主题综合 | 把有限搜索、DOI 注册或综述完成当成科学批准 |
| `research-cycle` | [`literature-triage-matrix`](research-cycle/literature-triage-matrix/SKILL.md) | 已知集合的跨论文矩阵、来源与待核验项 | 宣称搜索完整或把相关性当成研究质量 |
| `research-cycle` | [`experiment-design`](research-cycle/experiment-design-skill/SKILL.md) | 研究问题、证据缺口、对照、消融、指标和 claim boundary | 执行实验、实现运行器或授予执行权限 |
| `research-cycle` | [`data-analysis`](research-cycle/data-analysis/SKILL.md) | 数据完整性、统计检验、效应量、区间、不确定性和可复核解释 | 把缺失或不可靠数据包装成肯定结论 |
| `figures-and-reports` | [`research-html-report`](figures-and-reports/research-html-report/SKILL.md) | 独立 HTML 简报、证据与风险展示，以及指定范围修订 | 替代研究设计或制造证据 |
| `figures-and-reports` | [`academic-figure-workflow`](figures-and-reports/academic-figure-workflow/SKILL.md) | 图件论点、可编辑源、样式、导出、图注、证据追踪和渲染 QA | 虚构数据、机制、模块或科学支持 |
| `manuscript-review` | [`paper-audit`](manuscript-review/paper-audit/SKILL.md) | 完整稿件的模拟审稿与修订回审，一份证据定位报告 | 自动改稿、执行研究、替代作者批准或真实编辑决定 |
| `manuscript-review` | [`paper-polishing-skill`](manuscript-review/paper-polishing-skill/SKILL.md) | 中英文局部润色、经授权的结构修订及获批内容的期刊英文定稿 | 发明数据、引用或更强主张 |
| `manuscript-review` | [`prl-manuscript-polisher`](manuscript-review/prl-manuscript-polisher/SKILL.md) | 技术完整物理稿件的 PRL 压缩、适配和证据校准 | 用措辞掩盖证据不足 |

`latex-paper-build-skill` 是论文 Pipeline 的编排入口，但不拥有其他 Skill 的专业能力。`interactive-skill-builder` 是同级辅助工具，不是论文生命周期的强制阶段。

<a id="stage-guide"></a>

## 阶段 0–7

| 阶段 | 何时进入 | 负责人 | 核心产物 | 退出条件 |
|---|---|---|---|---|
| 0 接收与盘点 | 初始化或接入已有论文 | 初始化器 → LaTeX Pipeline | intake／context 或既有等价入口；配置按需 | 目标来源、权限、缺项和下一阶段可见 |
| 1 研究逻辑与可选文献支线 | 问题、贡献、研究现状或组合关系不清 | logic / review / matrix | `research_logic.md`、按需文献产物 | 问题、来源边界、候选与未决事项明确 |
| 2 实验与证据设计 | 主张已知但证据计划不足 | `experiment-design` | `experiment_plan.md`、可选 Figure Evidence Plan | 每个主张映射到证据或明确 TODO |
| 3 研究执行与分析 | 需要产生或核验结果 | 项目/领域执行者 + `data-analysis` | 原始结果、分析代码、统计与解释 | 来源、单位、变换、不确定性和边界可审查 |
| 4 研究简报 | 需要共享或打印计划或结果 | `research-html-report` | 独立 HTML 报告 | 结论、依据和必要限制清楚，按交付格式核对公式 |
| 5 图件与中文稿 | 需要正式图件或论文结构 | 图件 Skill + LaTeX Pipeline | 图件包、`caption.md`、中文 LaTeX 稿件 | 路径解析、图注、正文解读和编译关系成立 |
| 6 整稿预审与作者审核 | 完整稿件和适用图件已形成 | paper-audit → 作者/领域专家 | 适用预审报告、作者决定和未决项 | 版本、覆盖和意见可核；科学批准仍由作者决定 |
| 7 英文润色与投稿检查 | 作者已批准科学内容 | polishing / PRL Skill | 英文稿、构建与投稿检查 | PDF、引用、图件、匿名和期刊约束通过或列明缺口 |

阶段完成只表示该阶段的合同满足。工作完成、数据可信、图件合格、稿件编译、主张获支持和获得发布授权必须分别判断。

## HTML 报告与局部修订

`research-html-report` 可独立呈现研究计划、推导或已有结果。口头汇报按每屏一个问题和视觉焦点组织；流程图只在确实需要解释过程时使用。比较图说明共同条件、差异、尺度和单位，区分教学例子、理论计算、观测结果与待核方案；负结果仍可报告，缺失值不借用示例数值。

一项负结果可单独成篇，无需补贡献或状态卡。读者在离线页面和所需打印件上应看到排版后的公式。可用[自包含示例](figures-and-reports/research-html-report/SKILL.md#standalone-example)检查分式、上下标、矩阵和条件。

只修改某一段或图时，保留其余内容、导航和已有笔记功能。若改动涉及共享样式或脚本，先说明影响范围；交互仍正常的结论须通过适用的导航、保存、重载、汇总和导出检查，不能仅凭 HTML 标记判断。正式执行边界见 [Skill 的输出要求](figures-and-reports/research-html-report/SKILL.md#output-requirements)。

调用示例：“只修改报告中的这幅比较图，标明可比条件和证据来源；保留其他段落与笔记功能，并在隔离副本中检查受影响的交互。”

## 整稿模拟审稿与修订回审

[paper-audit](manuscript-review/paper-audit/SKILL.md) 可独立调用，不依赖 Pipeline、配置或兄弟 Skill。只有摘要时可提供有限意见，但不能冒充整稿预审。默认只读、聊天交付一份报告；保存需授权，不自动修改论文、补实验或投稿。

```text
完整稿件 → 理解论证 → 模拟审稿 → 反审自己的意见 → 一份报告 → 作者决定
修订稿＋可定位旧报告 → 核对关闭条件与关联影响 → 回审报告 → 作者决定
```

报告区分科学有效性、贡献、表达和内部一致性；不凑问题数量，不要求负结果变成功，也不以流畅叙事替代证据。作者说“已修复”不足以关闭问题，必须对照新稿；缺历史则保留未知。模拟建议不是实际编辑决定。

涉及公式或计算步骤时，通过[技术一致性](manuscript-review/paper-audit/references/technical-consistency.md)核对对象、参数归属、首次定义和正文／公式／算法之间的对应；图件承载方法或证据时，通过[图件审查](manuscript-review/paper-audit/references/figure-review.md)核对双向图文关系及最终 PDF 放置尺寸下的可读性。提供双语版本时核对科学含义。问题报告应给出定位、读者疑问、影响、最小修复及可观察的关闭条件；具体执行规则仍以 Skill 为准。

`paper-polishing-skill` 和 `prl-manuscript-polisher` 可按各自范围独立使用。局部修改、译文草稿和明确待审的版本无需整稿预审；PRL 纯语言模式仍以结构和证据达标为前提。

Stage 6 把报告交回作者。Stage 7 快捷入口和两个润色入口交付最终整稿前，均核对预审版本、覆盖范围、未决项与作者意见。缺少 `paper-audit` 时可复用可核实的等价人工审查，否则保持待审。润色后复核语义影响，方法、数据、证据、公式、图义或主张强度改变时重开相关部分。授权继续工作不等于预审通过。

中文初稿与中英文润色共用[学术表达参考](manuscript-review/paper-polishing-skill/references/academic-expression.md)和[主张安全参考](manuscript-review/paper-polishing-skill/references/claim-safety.md)。先找出读者可能误解的对象、比较或推断，再做最小修改。保留作者判断、术语、数值、否定和不确定性。纯编译不改文字，纯翻译保持论证顺序。审稿交接区分已确认问题、待核风险与可选建议；可选实验留在报告或作者笔记中。局部润色默认在聊天中提出措辞，文件输出按实际授权执行，作者锁定文字原样保留。

生成器只增加导航，不执行审稿或生成空报告。授权保存且没有已有位置时，可使用 `06_review_gate/paper_audit_report.md`；旧工作区与既有报告优先复用，不新增台账。只复制独立 Skill 包不会自动全局安装或验证宿主自动发现。

## 可选文献支线与科学检查

- 研究背景未知：进入 `literature-review`；已有明确论文集合：进入 `literature-triage-matrix`。
- `research-logic` 支持通用构思、方法融合和逻辑挑战，不将融合深度当成贡献等级。文献核查未改变问题、假设或贡献边界时，带着核查结果回原阶段，不重开选题。
- Brainstorming 的假设、替代解释、反证与决策方法融入 logic；Critical Thinking 按阶段进入文献评价、证据设计和实际数据分析，不另建重复 Skill。
- DOI 注册、引文内容支持、搜索覆盖、独立研究数量和作者批准分别判断。摘要或 AI 总结不能冒充全文审核；单代理多轮不冒充双人独立评审。
- 保留反证、负结果、重叠样本、版本修订、未获取全文及未核验主张。简单方案可成立；理论与定性研究不强制训练、seed、统计或图件。

只在启用时使用 `00_research_logic/literature/`：

| 产物 | 用途 | 创建条件 |
|---|---|---|
| `literature_matrix.md` | 已知文献比较，保留用户指定列 | 请求矩阵时 |
| `review_protocol.md` | 检索、筛选、研究与报告关联、评价、修订及缺口 | 需要可追溯综述时 |
| `literature_review.md` | 按问题或主题综合 | 请求综述正文时 |

不机械创建三份文件，不增加隐藏 `.research/`，独立调用可输出聊天或复用指定目录。稿件已有活动 `.bib` 保留引文键；来源段落和审核记录不等于第二份书目。

记录处理工具不搜索数据库，默认 stdout；文件输出必须显式指定且不能覆盖。年份未知为待审核，去重保留重复版本线索。DOI 工具只做可选注册与元数据检查，不自动装依赖、上传稿件或删除服务未解析的引用。具体命令见 [literature-review](research-cycle/literature-review/SKILL.md)。

## 可选图件证据支线

先按[读者要完成的任务](figures-and-reports/academic-figure-workflow/references/figure-method-selection.md)选短句、表格、数据图或示意图。逐图按需[检查成品](figures-and-reports/academic-figure-workflow/references/rendered-figure-qa.md#reader-checks)。缩览约三秒能否辨出主线？去掉长句后关系是否清楚？运算是否忠实？颜色有何作用，灰度下还能否辨认？公式在交付版面是否完整？结构校验、渲染观察和真人试读分别说明。

实验设计阶段只规划图件要回答的问题，不直接画图。交给 `academic-figure-workflow` 前，最小输入包括：

- figure ID 和目标稿件章节；
- primary claim anchor；
- 数据、代码、公式、文本或用户批准事实的来源；
- evidence readiness：`unavailable / unreviewed / verified_for_figure`；
- statistics readiness：`not_applicable / unreviewed / verified_for_figure`；
- 每个面板的非重复职责；
- 目标期刊、最终物理尺寸、可编辑源和导出格式；
- 尚未解决的科学决定。

图件输出包包括可编辑源、SVG/PDF/PNG 等导出、`caption.md`、放置建议、证据追踪、相关 claim anchor、渲染/结构 QA 和未解决问题。证据不足时只能交付规格、故事板或明确标记的草稿。

生成式论文 Pipeline 的唯一图件根是：

```text
05_manuscript_zh/figures/
├── style/                 # 仅在需要共享视觉系统时创建
└── figNN_<slug>/          # 仅在该图件存在时创建
    ├── source/
    ├── exports/
    ├── caption.md
    └── manifest
```

在 Pipeline 内，不得另建根级 `figures/`，也不向 `04_reports/` 或 `07_polished_submission/` 复制第二份图件包。独立调用 `academic-figure-workflow` 可自选图件根，无需论文工作区。按交付格式选用绘图、导出与检查工具；缺少所需工具可先给方案，未实际导出或核验的部分不得标为就绪。

## 最小初始化

使用 [paper-project-initializer](workflow-tools/paper-project-initializer/SKILL.md) 处理开始、接入检查与同一计划续补。默认只有 `00_research_logic/intake.md`、`pipeline_context.md`，不生成配置或空阶段。已有规则与目标优先引用、不覆盖；Agent／记忆基线和持久 Hook 分别披露并取得授权，入口完成不代表研究授权。交接到选定阶段；普通修改留在当前阶段。

单独使用时，`inspect` 可只读检查已有目录。`preview` 和 `apply` 都要读取相邻 `latex-paper-build-skill` 的 `scripts/create_paper_pipeline.py` 和 `references/goal-clarification.md`；缺任一项就停在检查结果。写入还需已核对的预览及明确授权。只有另需创建 Agent 框架时才调用 `project-agent-generator-skill`。

## 显式完整工作区

```text
paper_pipeline/
├── paper_config.json
├── 00_research_logic/     # literature/ 只在实际启用文献工作时创建
├── 01_experiment_design/
├── 02_training_code/      # 仅在项目确有训练或分析代码时使用
├── 03_results/
├── 04_reports/            # 可选
├── 05_manuscript_zh/
│   ├── main.tex
│   ├── preamble.tex
│   ├── frontmatter.tex
│   ├── sections/
│   ├── figures/           # 有图件时创建
│   └── references/
├── 06_review_gate/
├── 07_polished_submission/
└── pipeline_context.md
```

目录编号为兼容合同，不因新增图件支线而重新编号。`02_training_code/` 也是兼容位置，不意味着所有研究都必须训练模型。

## 按当前状态选择入口

| 当前状态 | 起点 |
|---|---|
| 只有研究想法 | Stage 1：logic 通用构思 |
| 不清楚研究现状 | literature-review；核查未改变原判断时回到提出需求的阶段 |
| 已有论文集合，需要比较 | literature-triage-matrix |
| 主张清楚但缺少证据计划 | Stage 2 |
| 已有结果但数据、统计或不确定性未核验 | Stage 3 |
| 这一轮已分析，想补实验或寻找下一方向 | 从 Stage 3 出口回看原问题；不先重建项目，也不要求 HTML |
| 需要可分享研究简报 | Stage 4 |
| 需要图件、图注、风格锁定或图件 QA | 可选图件支线，然后返回 Stage 5 |
| 已有 `.tex`，需要重组或接入配置 | Stage 5 |
| 只需修改一段中文或英文表达 | `paper-polishing-skill` 沿用原文语言，整稿英文定稿另行处理 |
| 完整稿件需模拟审稿，或修订后需回审 | paper-audit；可独立调用，Pipeline 中返回 Stage 6 作者门禁 |
| 中文科学内容等待作者决定 | Stage 6 |
| 内容已经批准，需要英文稿或 PRL 适配 | 核对适用预审后进入 Stage 7；未核版本只作为待审核稿 |

不要求小修改从 Stage 0 重跑。任何缺失证据、未批准决定或失败门禁都应返回最早受影响阶段，而不是靠润色绕过。

## 使用与验证

整稿起草前后可用[全文主线检查](workflow-tools/latex-paper-build-skill/references/paper-pipeline.md#whole-paper-argument-check)核对问题和结论。作者指定样稿时再做[写作风格对照](manuscript-review/paper-polishing-skill/references/academic-expression.md#voice-comparison)。对[复杂图件](figures-and-reports/academic-figure-workflow/references/figure-method-selection.md#complex-comparisons)，从证据追踪到成品中的具体标记。[24 项对抗用例](workflow-tools/latex-paper-build-skill/tests/communication-cases.md)区分了需要阅读判断的内容和程序能复查的事实。

只有明确要求完整八阶段时，才从仓库根目录生成：

```powershell
python -X utf8 -B ".\10-paper-build\workflow-tools\latex-paper-build-skill\scripts\create_paper_pipeline.py" `
  --project "D:\path\to\paper_pipeline" `
  --title "Paper Title"
```

接入已有 LaTeX 稿件时，可以增加 `--latex-source`、`--bib` 和 `--copy-figures`。生成器只创建框架与路由，两个文献 Skill 由代理按需调用，不自动执行检索或文献评价；也不会自动执行实验、生成科学结论或批准投稿。DOI 注册、元数据匹配、来源内容支持、撤稿检查与科学质量分别记录，未检查的保持未检查。

从仓库根目录在 PowerShell 中执行。论文初始化器需要 Python 3.11 以上版本，Skill Creator 校验器还需要 PyYAML。如果 `python` 未指向该环境，把 `$pythonExe` 设为相应解释器的完整路径。
两组测试涵盖写作与公式样例，以及图中运算被改动的反例。Matplotlib 或 PPT 后端不可用时，部分导出检查会跳过。跳过项须单列，实际渲染效果另行检查。

```powershell
$pythonExe = 'python'
$codexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$validator = Join-Path $codexHome 'skills\.system\skill-creator\scripts\quick_validate.py'
if (-not (Test-Path -LiteralPath $validator -PathType Leaf)) { throw "Missing validator: $validator" }
$paperGroups = 'workflow-tools', 'research-cycle', 'figures-and-reports', 'manuscript-review'
$entries = @(foreach ($group in $paperGroups) {
    Get-ChildItem -Path ".\10-paper-build\$group\*\SKILL.md" -File -ErrorAction Stop
})
if ($entries.Count -ne 13) { throw "Expected 13 paper Skills, found $($entries.Count)" }
foreach ($entry in $entries) {
    & $pythonExe -X utf8 -B $validator $entry.DirectoryName
    if ($LASTEXITCODE -ne 0) { throw "Validation failed: $entry" }
}
$suites = @(
    '.\10-paper-build\workflow-tools\latex-paper-build-skill\tests'
    '.\10-paper-build\figures-and-reports\academic-figure-workflow\tests'
)
foreach ($suite in $suites) {
    & $pythonExe -X utf8 -B -m unittest discover -s $suite -p 'test_*.py'
    if ($LASTEXITCODE -ne 0) { throw "Tests failed: $suite" }
}
```

## 迁移、来源与许可

表达检查借鉴 [AIScientists-Dev 的 Academic Humanizer](https://github.com/AIScientists-Dev/academic-humanizer)（MIT）对作者语气与证据的处理。制图选例参考 [daydayup-xq 维护的 CNS Paper Figure Gallery](https://daydayup-xq.github.io/cns-paper-figure-gallery/)（项目代码为 MIT，原图权利另计）中 Nature、Science、Cell 的构图、配色角色与信息层级。只借鉴方法，不引入外部 Skill 或图件。详见[来源记录](THIRD_PARTY_NOTICES.md#academic-expression-and-figure-exemplars)。

2026-11-24，13 个 Skill 包从本目录下移一层至上表的四组。外部脚本若写死旧源码路径，请按表更新；已有论文工作区不用迁移。初始化预览绑定工具路径，迁移前未执行完的预览不要直接重放：先检查现状，再重新预览并核对授权。

2026-09-24，本目录从已退役的 `jiaqi-Sun2020/S_paper_skills` 仓库 `main` 快照导入八个 Skill（源提交 `dcd573b1768e48e794975100f8548dc0f1bcb50e`），与既有 `academic-figure-workflow` 共同构成九个同级 Skill。旧目录 `data-analsys-skill/` 当时规范为 `data-analysis/`；旧 wrapper、`util_skills/` 层和快捷方式不再使用。原仓库 MIT 声明保存在 [`S_PAPER_SKILLS_LICENSE`](S_PAPER_SKILLS_LICENSE)。

图件工作流借鉴了 [`nature-figure`](https://github.com/Yuan1z0825/nature-skills/tree/main/skills/nature-figure) 的论点驱动多面板、语义配色和投稿 QA 思路，以及 [`scipilot-figure-skill`](https://github.com/Haojae/scipilot-figure-skill) 的数据先行可视化顾问思路。它的可选 Apple-inspired 学术图件参考仅在用户明确选择时才生效，独立改编自两个固定 MIT 来源；不使用 Apple 资产，不改变现有 Style Manifest、科学保护或 QA 门禁。另附 PLOS 的 CC0 `Ten Simple Rules for Better Figures` 作为通用设计阅读材料，而非期刊要求或科学证据。具体出版规范来源记录在 [`publisher-visual-source-map.md`](figures-and-reports/academic-figure-workflow/references/publisher-visual-source-map.md)。借鉴不表示原作者对本项目背书，第三方材料继续遵守其原始许可证和通知要求。

文献、科学推理、整稿预审和图件工作流的固定上游提交、适配范围及 MIT、Apache-2.0、CC0 来源说明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。本分类现为 13 个 Skill；历史八项导入加图件仍是原来的九项来源，不改写历史记录。
