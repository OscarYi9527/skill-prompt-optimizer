# Request Refiner 质量复核（2026-08-02）

> 历史说明：本报告记录规范更新提交 `7d3821c` 时的运行时哈希。随后为改善真实
> Skill 路由，`request-refiner` 的 description 已在不改变多轮工作流的前提下压缩并
> 前置相邻 Skill 边界。当前真实触发结果以
> [《与 AI 高效交流规则手册》Skill 覆盖与真实触发报告](handbook-skill-coverage-2026-08-02.md)
> 为准。

## 目的

确认仓库规范和校验器更新不会改变 `request-refiner` 的运行时行为，并检查该 Skill
是否继续满足 Codex 官方文档中的 Skill 基线与质量建议。

“满足官方文档”表示符合公开格式要求和最佳实践，不表示 OpenAI 对该第三方 Skill
进行了认证或背书。

## 官方依据

- [Codex / ChatGPT：Build skills](https://learn.chatgpt.com/docs/build-skills)
- [OpenAI Plugins：Build skills](https://developers.openai.com/plugins/build/skills)
- [Agent Skills specification](https://agentskills.io/specification)

复核采用的官方要点：

1. Skill 目录包含带 `name` 和 `description` 的 `SKILL.md`。
2. description 围绕用户目标，说明触发条件，并保持清晰边界。
3. Skill 聚焦一个可识别的用户目标。
4. 正文明确输入、步骤、输出、不得臆测的事实，以及何时提问、停止或拒绝。
5. 详细材料通过 references、assets 或 scripts 渐进披露，并说明使用时机。
6. 测试覆盖直接、间接、不完整、负向和不支持操作等代表性请求，同时检查触发和输出。

## 运行时不变证明

本次只修改：

- `standards/skill-authoring-standard.md`
- `scripts/validate_skills.py`
- `AGENTS.md`
- `README.md`
- 本报告

`skills/request-refiner/` 未修改。复核时：

```text
git diff --exit-code HEAD -- skills/request-refiner
PASS: request-refiner runtime tree unchanged
```

关键哈希：

```text
SKILL.md SHA-256:
63ad8bb22c887b0e8b16260c1eda81050dcd80f2dd4eb503e4d27d67f1af93e7

request-refiner tree SHA-256:
dd7a3a49068ed80bd8d3b4f1ca4e884d11a4935ed77b96868c9b7adc023dcf85
```

`SKILL.md` 哈希与 2026-07-29 V3 质量测试记录中的被测哈希一致。

## 官方基线与最佳实践复核

| 官方要点 | 证据 | 结果 |
|---|---|---|
| `SKILL.md`、name、description | frontmatter 完整，name 与目录一致 | PASS |
| 清晰触发目标和边界 | description 区分未就绪任务、完整低风险任务和相邻 Skill | PASS |
| 聚焦一个用户目标 | 统一目标是把尚未就绪的请求或决策整理为可执行任务契约 | PASS |
| 明确工作流边界 | 正文定义输入检查、逐轮确认、就绪门禁、输出契约和停止条件 | PASS |
| 不臆测未知事实 | 明确区分事实、未知、假设；未知转为诊断步骤 | PASS |
| 渐进披露 | 方法、完整示例和评测位于 `references/` 并由正文链接 | PASS |
| 代表性触发测试 | 开发集包含正例、近邻负例；V3 保留集为 64/64 | PASS |
| 输出质量测试 | readiness 场景和独立前向测试覆盖多轮确认与最终审批 | PASS |

Codex 内置 `skill-creator` 结构校验：

```text
Skill is valid!
```

仓库校验：

```text
[PASS] ai-answer-critic
[PASS] debug-diagnosis-reset
[PASS] request-refiner
```

## 行为回归证据

由于运行时文件未改变，2026-07-29 V3 被测对象与当前对象相同。复核运行已有质量资产：

```text
质量语料结构：PASS
触发案例：128
正例 / 反例：64 / 64

触发评分：PASS
正确：128 / 128
准确率：1.0
正例召回率：1.0
反例特异度：1.0
```

已有独立前向测试还验证了：

- 模糊或方案先行请求触发；
- 每轮只问一个最高影响问题；
- 问题轮数由就绪程度决定，曾在五次必要确认后停止；
- 用户不知道的信息转为诊断或审计步骤；
- 最终契约区分事实、未知和假设；
- 执行前等待最终确认；
- 完整低风险任务、知识问答和精确计算不误触发。

## 结论与边界

本次规范更新没有修改 `request-refiner` 的 description、正文、UI metadata 或 references，
因此不会改变其触发或多轮确认行为。该 Skill 继续满足 Codex 官方公开的结构要求和
Skill 编写最佳实践，并保留了高于官方最低格式要求的触发与输出质量证据。

仍需区分：

- 官方文档没有“优质 Skill 认证”这一公开认证等级；
- `Skill is valid!` 证明官方结构合规，不单独证明行为质量；
- 行为质量由平衡触发集、readiness 场景和独立前向测试共同支持；
- 指定的 Torvye Code 团队知识库消息仍可在全新任务中作为最终用户验收，但它不影响
  本次“规范更新未改变运行时文件”的结论。
