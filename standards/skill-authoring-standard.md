# Skill Authoring Standard

该标准补充官方 `skill-creator`，目标是防止“格式合规但触发失控”的 Skill。

## 1. 单一职责

- 一个 Skill 只服务一个用户意图。
- 如果两个场景的触发信号、工作流或输出契约不同，拆成两个 Skill。
- description 不得使用“只要用户提出任务就触发”之类的全局兜底规则。

## 2. Description 契约

- 同时写清楚“做什么”和“什么情况下使用”。
- 控制在 360 个字符以内。
- 明确至少一个相邻能力的排除边界。
- 普通请求可通过合理假设直接执行时，不得用澄清型 Skill 阻塞。
- 不依赖正文中的触发规则；正文只会在 Skill 已触发后加载。

## 3. 强制示例

每个 Skill 必须同时提供三层示例：

1. **正文短例**：`SKILL.md` 的 `## Verified examples` 中包含：
   - `### Should trigger`
   - `### Should not trigger`
2. **完整行为例**：`references/examples.md` 至少两个 `## Example`，每个包含：
   - Input
   - Expected behavior 或 Output
   - 为什么符合该 Skill 边界
3. **触发评测集**：`references/trigger-evals.json`：
   - 至少 20 条。
   - 正例比例 40%–60%。
   - 所有负例均标记 `near_miss: true`。
   - 使用真实、具体、长度不同的用户表达。

示例不是装饰。正文例约束执行方式，完整例约束输出质量，触发评测约束 description。

## 4. 正文结构

每个 `SKILL.md` 必须包含：

- `## Activation notice`
- `## Workflow`
- `## Output contract`
- `## Verified examples`
- `## Gotchas`

`## Activation notice` 必须规定：Skill 一旦触发，面向用户的回复首行显示
`🧩 已启用 Skill：<skill-name> — <当前动作>。`，包括隐式触发。Skill 名称必须与
frontmatter 的 `name` 完全一致；不得省略、改写或延后该提示。

正文不超过 200 行。详细知识和长示例移到 `references/`。

## 5. 验收

发布前至少完成：

1. 运行 `python scripts/validate_skills.py`。
2. 用目标模型对触发评测集至少运行三次；同时报告逐轮结果和多数票结果。
3. 开发集只用于改写 description；保留集只用于最终报告，避免根据保留集逐条补关键词。
4. 优先修复误触发；澄清型 Skill 的误触发比漏触发更会破坏正常执行。
5. 使用未参与编写的会话执行代表性任务，并与旧版或无 Skill 基线比较。
6. 校验内部链接、孤儿引用、正文体积和 `agents/openai.yaml` 的 `$skill-name`。
7. 校验启用提示包含准确 Skill 名称，并在独立正向测试中位于用户可见回复首行。

## 6. 禁止项

- 不用关键词长清单代替意图边界。
- 不把“用户停止”“用户没有发消息”等不可观察事件写成触发条件。
- 不在同一个 Skill 中混合提示词改写、回答审查和 Debug。
- 不只提供正例。
- 不把 TODO、占位符或未验证命令交付为成品。
