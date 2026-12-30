# OpenUI 上游来源与受管快照

本目录保存 [thesysdev/skills 的 OpenUI Skill](https://github.com/thesysdev/skills/tree/5e5ff43cb69752fbbd930f81325b678a87f93a63/skills/openui)，调用名为 `openui`，用于在应用中把模型输出渲染成交互界面。

## 固定来源与许可

- 上游提交：[5e5ff43cb69752fbbd930f81325b678a87f93a63](https://github.com/thesysdev/skills/commit/5e5ff43cb69752fbbd930f81325b678a87f93a63)。
- 上游指南自标日期：2026-12-15；其中提到的 CLI 0.6.4 是上游核对版本，不是本仓库的安装记录。
- 保留 `skills/openui/` 下的 [SKILL.md](SKILL.md) 和 `references/` 下 24 份文档，导入时逐文件核对 SHA-256，未改写上游文件。本地仅增加本说明。未纳入上游仓库级安装说明、Git 元数据、运行库或凭据。
- 该提交的仓库根目录和 Skill 子目录均未附许可文件，[上游 README](https://github.com/thesysdev/skills/blob/5e5ff43cb69752fbbd930f81325b678a87f93a63/README.md) 也未列出再分发许可。不将本 Hub 或另一 OpenUI 代码仓库的许可套用于此快照；保留这一来源与许可状态说明。

## OpenUI 产品与 Skill 来源

感谢 Thesys 的两个项目：[OpenUI 产品框架](https://github.com/thesysdev/openui)与 [OpenUI Skill 仓库](https://github.com/thesysdev/skills)。产品仓库的 [LICENSE](https://github.com/thesysdev/openui/blob/main/LICENSE) 明确为 MIT，版权声明为 Thesys Inc.；该事实与独立 Skills 仓库固定快照的再分发许可分别记录，不把二者合并标为同一授权。

The OpenUI product repository is MIT licensed. The separate Skills snapshot supplies this guidance and includes no individual license statement at the pinned revision. Both projects are credited in the bilingual root README.

## 使用与更新

从本目录的 [SKILL.md](SKILL.md) 进入，按任务读取相应参考。源码收录不等于用户级安装或自动加载。仅解释或评估时无需创建应用。安装或执行 CLI、向 Gateway 发送项目数据、配置密钥、消费额度、部署、发送反馈和修改项目指令均须有对应授权，不在聊天或仓库中记录密钥值。

更新时先选定具体上游提交，复核许可、文件差异、外部调用及本地链接，再同步这个子目录和来源记录。不自动跟踪 `main`，不以 `setup-agent` 修改宿主项目。
