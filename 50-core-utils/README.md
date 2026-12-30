# 核心工具

[中文](README.md) | [English](README.en.md) | [返回根 README](../README.md)

`50-core-utils/` 保存十一个可跨项目复用的活动 Skill，以及一套不计入活动 Skill 的版本注册基础设施。这些组件不定义研究领域方法，也不替代 `20-project-build` 的项目治理所有权。

OpenUI 以固定版本受管快照收录；产品仓库为 MIT，独立 Skill 快照未附单独许可声明。来源与边界见 [UPSTREAM.md](openui/UPSTREAM.md)。

## 整体框架

```text
一次性框架生成完成
  ↓
neat-freak：重复维护项目信息与加载一致性
  ├─ skill-audit-refactor：审核或重构 Skill
  ├─ training-code-architecture：整理训练工程
  ├─ find-skills：发现并审查外部 Skill 候选
  └─ handoff：暂停、转交或切换会话

多 Agent 协作分析
  └─ agent-team：分工调查 → 反例挑战 → 核验证据与推断 → 汇总与复审

中央 Skill 版本治理
  └─ skill-registry：源码、不可变发布与消费关系

学习与概念解释
  └─ logic-chain-tutor：从当前卡点补齐逻辑链

公开网页设计
  └─ design-taste-frontend（taste-skill）：艺术方向、实现与视觉检查

生成式应用界面
  └─ openui：将模型回复渲染为可交互组件

交互式图解与解释
  └─ archify：系统、流程和关系的 HTML 图解与按需一页解释

文本表达润色
  └─ humanizer：保留原意，减少冗余、空泛拔高和模板化表达
```

## 组件职责

| 组件 | 性质 | 唯一职责 | 不负责 |
|---|---|---|---|
| [`neat-freak`](neat-freak/SKILL.md) | 活动 Skill | 在首次框架生成后重复审计和同步 README、`.agents`、长期知识与既有受管加载 | 首次生成框架、修改治理记录或解释科学结果 |
| [`handoff`](handoff/SKILL.md) | 活动 Skill | 生成紧凑、证据链接明确的后续任务交接 | 证明任务完成或扩大下一位 Agent 的授权 |
| [`agent-team`](agent-team/SKILL.md) | 活动 Skill | 调度真实子 Agent，核对证据和异议，交付一份报告及实际参与记录 | 代替专业审核、执行建议、模拟缺席成员或授予权限 |
| [`skill-audit-refactor`](skill-audit-refactor/SKILL.md) | 活动 Skill | 审核 Skill 的触发、范围、资源、重复和安全边界，并做最小重构 | 无依据地扩张能力或删除必要安全门 |
| [`training-code-architecture`](training-code-architecture-skill/SKILL.md) | 活动 Skill | 将已有训练脚本提炼为配置、factory、adapter、训练循环和可复现输出架构 | 把特定数据集、模型或指标硬编码为所有项目标准 |
| [`find-skills`](find-skills/SKILL.md) | 活动 Skill | 发现、检查并推荐外部 Skill；仅在用户明确同意后协助安装 | 自动安装候选、替代人工安全判断或把外部 Skill 纳入本 Hub |
| [`logic-chain-tutor`](logic-chain-tutor/SKILL.md) | 活动 Skill | 从当前卡点建立前置知识、推导、例子和理解检查 | 替代研究执行、科学结论审核或擅自修改外部学习画像 |
| [`design-taste-frontend`](taste-skill/SKILL.md) | 活动 Skill | Taste v2：公开网页艺术方向、版式、配图、动效和视觉检查 | 仪表盘、应用屏幕、通用设计标准或未经授权的素材下载与浏览器操作 |
| [`openui`](openui/SKILL.md) | 活动 Skill | OpenUI Lang、组件库、聊天界面、仪表盘与交互消息接入 | 通用网页设计、默认运行 CLI、调用云服务或部署 |
| [`archify`](archify/SKILL.md) | 活动 Skill | 由描述或代码证据生成交互式 HTML 图解及按需一页解释 | 科学事实认证、学术图件交付、自动全局安装或擅自修改全局规则 |
| [`humanizer`](humanizer/SKILL.md) | 活动 Skill | 在保留事实和作者声音的前提下减少模板化表达 | 科学审稿、作者身份判定、绕过检测保证或未经授权改稿 |
| [`skill-registry`](skill-registry/README.md) | 基础设施 | 维护可编辑源码、版本元数据、不可变发布快照和消费关系 | 计为活动 Skill 或覆盖项目拥有的 fork |

## 何时使用

- 项目已经存在 Agent 框架，代码、目录或决定发生变化：使用 `neat-freak`。
- 需要判断一个 Skill 是否过长、职责重叠或缺少验证：使用 `skill-audit-refactor`。
- 需要把现有机器学习训练代码整理为可复用模板：使用 `training-code-architecture`。
- 需要寻找、检查或比较外部 Skill：使用 `find-skills`；它读取本机、AI Roasting 目录、skills.sh 与 GitHub，安装候选前必须取得明确授权。
- 任务暂停、压缩上下文或交给后续会话：使用 `handoff`。
- 明确需要团队分析时，在允许原生委派的会话中读取 `agent-team/SKILL.md`。已可发现时可直接请求：“使用 $agent-team，20 个 Agent（含主协调者），仅依据所给材料比较两种方案，寻找反例并交一份只读报告。”中央源码不等于全局安装。
- 学习陌生概念、符号、公式或论文方法：`logic-chain-tutor` 可独立讲解，无需项目框架或论文流水线。缺原文时可讲一般原理，涉及该文的判断等补充相关片段后再做。明确请求完整推导时，一次讲完并解释每一步；引导练习则只提示尚缺的一步。判断答案时同时检查结论与理由，不把未展示的推理判错或当作已掌握。
- 设计或改进公开网页：读取 `taste-skill/SKILL.md`，调用名为 `design-taste-frontend`；准备、许可和固定版本见 [来源记录](taste-skill/UPSTREAM.md)。本仓库只保存中央源码，与 `find-skills` 一样不自动全局加载。
- 希望模型回复直接呈现为控件、图表或卡片：读取 [OpenUI](openui/SKILL.md)。例如：“请用 OpenUI 分析如何把现有聊天应用的回复显示为可筛选的表格。只给接入方案，不安装依赖或调用云服务。”
- 解释系统、流程、关系、状态或代码架构，或明确要求一页解释：读取 `archify/SKILL.md`；固定版本、运行边界及许可见 [来源记录](archify/UPSTREAM.md)。不替代论文分类的 `academic-figure-workflow`。
- 需要检查、发布或同步 Registry 管理的版本：使用 `skill-registry` 工具。
- 文本需要减少冗余或模板化表达：读取 `humanizer/SKILL.md`，调用名 `humanizer`；版本及写入边界见 [来源记录](humanizer/UPSTREAM.md)。仅收录中央源码，不自动全局安装。

`logic-chain-tutor` 会保留学习者已确认清楚的开头，从指定段落或第一处缺失推理继续。初学者讲解每小节围绕一个问题，带一个具体输入走到输出，再引入术语；选择表按实际规则演示，不强行编造分数，也不把“选中了什么”混同于“观测能证明什么”。

首次缺失 `.agents` 框架时，应使用 `20-project-build/project-agent-generator-skill`，而不是让 Neat-Freak 重新生成框架。提交前变更面审核属于 `20-project-build/project-submission-audit`，不属于 Handoff。

## 边界与安全

- “audit / check / review” 默认只读；写入需要明确的初始化、同步、修复或维护请求。
- 保留用户改动和脏工作区；不使用整仓库回退清理不相关内容。
- `agent-team` 的完整团队为 1 主 + 19 个不同子 Agent，可分批，不保证同时运行。不能委派时停止；未完成时披露缺口，不用角色扮演或票数代替证据。联网、写入和执行不因组队而获准。
- Registry 的 `releases/` 是不可变快照，不直接编辑。
- 项目拥有的 fork 不从中央历史发布静默覆盖。
- Handoff 默认写到系统临时目录，不把敏感信息或完整聊天复制进去。
- 训练架构只抽取稳定接口；具体数据、损失、形状和领域规则留在项目 Adapter。
- Find Skills 区分检索、推荐、项目安装和用户全局安装。未明确安装范围时不默认全局安装。
- Taste 的纯审核使用现有材料，未见的视觉效果标为未验。实际截图需要授权、Node 22+ 和浏览器；按本次报告定位输出，保留历史。截图不授权改页面。
- OpenUI 收录为中央源码，不自动全局安装。向 Gateway 发送项目数据、配置密钥或部署需要相应授权。
- Archify 生成页面、浏览器检查与联网各受实际权限约束。主动模式偏好、拒绝建议和项目授权均不批准修改全局规则。

Humanizer 仅在明确授权的范围内写回；给路径、征求意见或请求候选只返回建议。其标点和措辞偏好不是通用科学标准；保留论文限定、数字、术语和引用，不将润色当作 `paper-audit` 的科学预审。

## 验证

从仓库根目录运行：

```powershell
python -X utf8 -B ".\50-core-utils\neat-freak\scripts\manage_project_knowledge.py" "." audit
python -X utf8 -B ".\50-core-utils\skill-registry\tools\skill_registry.py" registry-check --registry ".\50-core-utils\skill-registry"
python -X utf8 -B -m unittest discover -s ".\50-core-utils\neat-freak\tests" -p "test_*.py"
python -X utf8 -B ".\50-core-utils\skill-registry\tests\test_skill_registry.py"
```

具体命令、审批门和输入输出以相应 `SKILL.md` 或 Registry README 为准。

## 来源与许可

`agent-team` 为本地原创指令，借鉴 [VoltAgent](https://github.com/VoltAgent/awesome-codex-subagents) 的职责分工、[Weizhena](https://github.com/Weizhena/Deep-Research-skills) 的分批调查、[SwarmResearch](https://github.com/SwarmResearch/SwarmResearch) 的多方向探索、[Andrej Karpathy](https://github.com/karpathy/llm-council) 的互评、[LangChain](https://github.com/langchain-ai/open_deep_research) 的并发管理及 [OpenAI](https://github.com/openai/openai-agents-python/tree/main/examples/financial_research_agent) 的有限修订与复核思路。不包含上游代码、模板或运行依赖。

[`Humanizer`](https://github.com/blader/humanizer) 由 Siqi Chen（blader）维护，MIT 许可，版本 `3.1.0`，固定提交 `8c307f367c91bd974002f10f2be2965d642c13df`。从用户提供的本地副本选取9个执行、说明、许可及离线校验文件，全部与固定提交比对；本地清理 README 行尾空格并适配文件写回规则，详见 [来源记录](humanizer/UPSTREAM.md)。保留插件 JSON 供原版校验器读取，不安装插件、全局 Skill 或导入外部论文材料。

[Thesys OpenUI](https://github.com/thesysdev/openui) 是生成式 UI 框架，产品仓库采用 [MIT](https://github.com/thesysdev/openui/blob/main/LICENSE)。[OpenUI Skill](https://github.com/thesysdev/skills/tree/5e5ff43cb69752fbbd930f81325b678a87f93a63/skills/openui) 是本地入口与 24 份参考文档的固定来源，原文保持不变；该独立 Skills 版本未附单独许可声明，详见 [UPSTREAM.md](openui/UPSTREAM.md)。

[`Archify`](https://github.com/tt-a1i/archify) 是 tt-a1i 维护、源自 Cocoon AI 的图解 Skill，固定提交 `81c6be8d87090670c45d08a8f97f9d29c5af0bec`（v3.2.0）。保留单个 `archify/` 目录的206个文件，本地适配持久化授权规则；采用 Apache-2.0，历史 MIT 授权、字体与图标的独立许可继续有效。许可证、NOTICE 和第三方声明均保留，详见 [UPSTREAM.md](archify/UPSTREAM.md)。未导入网站、仓库开发工具或全局集成。

[`Taste Skill`](https://github.com/Leonxlnx/taste-skill) 是 Leonxlnx 的 MIT 许可默认 v2 Skill，固定提交 `f624f37a8c650b9cc550253104925efe4c8de246`。完整导入其单个 Skill 目录，本地适配只读审核与截图保护；许可证和纳入范围见 [UPSTREAM.md](taste-skill/UPSTREAM.md)。未导入其他风格 Skill、插件或桌面应用。

本地 `neat-freak` 借鉴了 KKKKhazix 的 [`neat-freak`](https://github.com/KKKKhazix/khazix-skills/blob/main/neat-freak/SKILL.md)（MIT）对知识整理和工作区一致性的思路，并扩展了 `.agents/memory/`、哈希绑定更新和 Codex 启动加载审计。本地 `handoff` 借鉴了 Matt Pocock 的 [`handoff`](https://github.com/mattpocock/skills/tree/main/skills/productivity/handoff)（MIT）关于临时目录、现有证据引用和敏感信息清理的原则。[`find-skills`](https://github.com/airoasting/find-skills) 是 AI ROASTING 的 MIT 许可固定快照（v1.2.1，提交 `55aba1789fe0504734964d98ae1ccd39e2fefea0`），本地适配安装范围和终端说明，保留许可证和来源记录；本地只纳入 Codex 所需的执行与离线回归文件。借鉴不表示原作者对本项目背书，第三方义务继续有效。
