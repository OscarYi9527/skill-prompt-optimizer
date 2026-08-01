# Skill Authoring Standard

该标准以 Codex 官方 Skill 文档和开放 Agent Skills 规范为基线，再增加本仓库的
可测试质量门禁。仓库附加规则不得冒充官方硬性要求，也不得为了通过静态校验而破坏
已经通过行为评测的 Skill。

官方参考：

- [Codex / ChatGPT：Build skills](https://learn.chatgpt.com/docs/build-skills)
- [OpenAI Plugins：Build skills](https://developers.openai.com/plugins/build/skills)
- [Agent Skills specification](https://agentskills.io/specification)

## 1. 官方基线

一个合格 Skill 至少应满足：

- Skill 目录包含 `SKILL.md`，frontmatter 提供 `name` 和 `description`。
- description 说明用户目标以及何时应触发；关键用途和触发条件前置，避免宿主截断后
  丢失主要边界。
- Skill 聚焦一个可识别的用户目标。触发条件、输入或成功标准明显不同的工作流应拆分。
- 正文使用可执行步骤，明确输入、处理步骤、输出、不得臆测的事实，以及何时提问、
  停止或拒绝。
- `SKILL.md` 保持紧凑；详细政策、示例和背景放入 `references/`，确定性计算或文件处理
  才使用 `scripts/`，并说明何时读取或运行。
- 测试同时覆盖直接请求、间接表达、不完整输入、明确不应触发的请求，以及禁止臆测或
  不支持操作的边界情况；同时检查触发质量和输出质量。

## 2. 单一职责

- 一个 Skill 只服务一个主要用户意图。
- 如果两个场景的触发信号、工作流或输出契约不同，拆成两个 Skill。
- description 不得使用“只要用户提出任务就触发”之类的全局兜底规则。
- 专用 Skill 的边界必须说明与相邻 Skill、普通可直接执行任务的关系。

## 3. Description 契约

- 同时写清楚“做什么”“什么情况下使用”和“什么情况下不使用”。
- description 应尽量简洁并前置关键触发条件。本仓库静态检查使用 50–500 字符作为
  维护性门禁；该数值是仓库 lint 阈值，不是 Codex 官方限制。
- 排除边界按语义判断，可使用“不触发”“不适用”“不要用于”“Do not use”等清晰表达，
  不要求某个固定关键词。
- 普通请求可直接执行并验收时，不得用澄清型 Skill 阻塞。
- 不依赖正文补救触发规则；Codex 在隐式匹配阶段主要看到 name 和 description。
- 若修改 description，必须重新运行触发回归；不能只以字符数或静态校验通过作为质量证明。

## 4. 示例与评测

每个 Skill 必须同时提供三层示例：

1. **正文短例**：`SKILL.md` 的 `## Verified examples` 中包含：
   - `### Should trigger`
   - `### Should not trigger`
2. **完整行为例**：`references/examples.md` 至少两个 `## Example`，每个包含：
   - Input
   - Expected behavior 或 Output
   - 为什么符合该 Skill 边界
3. **开发触发集**：`references/trigger-evals.json`：
   - 至少 20 条。
   - 正例和负例各占至少 20%，避免只有单向证据。
   - 所有负例均标记 `near_miss: true`。
   - 使用真实、具体、长度不同的表达。

重大触发修改还必须使用与开发集分离的保留集。保留集应尽量平衡，正例比例保持
40%–60%，不得根据保留集失败逐条补关键词。开发集允许保留历史回归案例，因此不强制
机械达到 40%–60%。

示例不是装饰。正文例约束执行方式，完整例约束输出质量，触发评测约束 description。

## 5. 正文结构

每个 `SKILL.md` 必须包含：

- `## Activation notice`
- `## Workflow`
- `## Output contract`
- `## Verified examples`
- `## Gotchas`

`## Activation notice` 是本仓库的可观察性扩展，不是 Codex 官方文件格式要求。Skill
必须声明一条包含准确 Skill 名称的可见提示，并要求它在显式或隐式触发后的首个
用户可见行逐字输出。可以使用 Unicode 样式：

`🧩 已启用 Skill：<skill-name> — <当前动作>。`

也可以使用经过独立模型测试、更稳定的纯文本样式：

`[Skill: <skill-name>] 已启用，<当前动作>。`

不得仅为了统一外观替换已经通过前向测试的提示格式。正文不超过 200 行、12,000 字符；
详细知识和长示例移到 `references/`。

正文还应覆盖官方工作流边界：

- 期望输入和必要上下文；
- 可执行步骤与决策点；
- 用户得到的输出；
- 不得自行推断的事实；
- 何时提问、停止、拒绝或等待确认；
- 何时读取 supporting files。

## 6. 验收

发布前至少完成：

1. 运行 Codex `skill-creator` 的官方结构校验。
2. 运行 `python scripts/validate_skills.py`。
3. 用目标模型对开发触发集至少运行三次；同时报告逐轮结果和多数票结果。
4. 重大触发修改使用独立保留集，检查直接、间接、不完整、负向和边界请求。
5. 优先修复误触发；澄清型 Skill 的误触发会阻塞本可直接执行的任务。
6. 使用未参与编写的全新会话执行代表性任务，并与旧版或无 Skill 基线比较。
7. 校验内部链接、孤儿引用、正文体积和 `agents/openai.yaml` 的 `$skill-name`。
8. 校验启用提示包含准确 Skill 名称，并在独立正向测试中位于首个用户可见行。
9. 对行为敏感的修改记录变更前后 Skill 哈希；未修改运行时文件时应证明哈希不变，
   修改后则必须重新运行相关触发与行为评测。

澄清型 Skill 还必须验证：

- 模糊或方案先行请求能进入澄清流程，完整低风险任务不会被无故拦截；
- 每轮只问一个当前最高影响问题，轮数由就绪程度决定而非固定上限；
- 用户不知道的信息转成诊断或取证步骤，不强迫用户猜测；
- 最终契约区分事实、未知和假设，并在执行前等待明确确认；
- 高风险任务包含必要的备份、隔离、回滚和发布门禁。

## 7. 变更安全

- 规范或校验器调整不得自动重写 Skill 运行时文件。
- 纯 lint 调整应证明目标 Skill 的 `SKILL.md`、`agents/`、`references/` 和 `scripts/`
  内容未变。
- 修改 description、工作流、示例或 supporting files 都视为行为敏感修改，必须重新评测。
- 静态校验只能证明结构和仓库约束；“优质 Skill”还需要触发与输出行为证据。
- 官方最低格式合规不等于高质量；仓库附加门禁也不得与实测证据冲突。

## 8. 禁止项

- 不用关键词长清单代替意图边界。
- 不把“用户停止”“用户没有发消息”等不可观察事件写成触发条件。
- 不在同一个 Skill 中混合提示词改写、回答审查和 Debug。
- 不只提供正例。
- 不把 TODO、占位符或未验证命令交付为成品。
- 不通过放宽校验掩盖真实触发或输出回归。
