# 《与 AI 高效交流规则手册》Skill 覆盖与真实触发报告

日期：2026-08-02

## 结论

手册中的主要失效模式已经按对话阶段分配给三个 Skill：

| 对话阶段 | 主要风险 | 负责 Skill |
|---|---|---|
| 下发任务前 | 认知镜像、方案先行、事实/成功标准/原因认知缺失 | `request-refiner` |
| 准备执行前 | 高风险决策、直接采纳 AI 方案、缺少回滚和验证门禁 | `request-refiner` |
| 收到 AI 回答后 | 笼统词、因果跳跃、隐含前提、反例和适用边界缺失 | `ai-answer-critic` |
| 同一 Bug 反复修复后 | 继续猜改、观测路径不可信、缺少区分性实验 | `debug-diagnosis-reset` |
| 清晰低风险任务 | 过度澄清、模板限制创意、首次明确错误被复杂化 | 不触发这三个 Skill |

完整逐项映射见
[`audit/handbook-scenario-coverage.json`](../audit/handbook-scenario-coverage.json)。

## 本次修正

`request-refiner` 的工作流和多轮确认核心未改变，仅将 description 从 448 字压缩为
296 字，并把相邻路由边界前置：

- 明确审查 AI 回答交给 `ai-answer-critic`；
- 明确相同 Bug 修复后仍存在交给 `debug-diagnosis-reset`；
- 明确完整低风险创意、纯知识、首次明确报错和代码依赖安装不触发；
- 保留模糊任务、方案先行、高风险任务和执行前采纳复核的触发条件；
- 保留一次一问、未知转诊断、就绪门禁和最终执行确认。

触发开发集中将一个完整创意任务从正例修正为近邻负例。旧行为评测中的
“阻塞问题不超过三个”也改为“每轮一个，问题总数由就绪门禁决定”。

独立前向测试还发现 emoji 启用提示可能被模型替换。三个 Skill 现统一使用
`[Skill: <name>]` 纯文本首行；`ai-answer-critic` 和 `debug-diagnosis-reset` 的四个
正向案例随后再次独立运行，准确首行 **4/4 PASS**。

## 真实触发方法

使用十个彼此独立的 Codex CLI 会话：

```text
codex exec --ephemeral
sandbox: read-only
model: gpt-5.6-sol
reasoning effort: low
skill source: repository .agents/skills
```

每个案例都在全新会话中运行，以最终回复首行的准确启用提示判断实际路由；负例要求
三个自定义 Skill 均不启用。

## 真实触发结果

| 案例 | 预期 | 实际 | 结果 |
|---|---|---|---|
| 方案先行的积分体系 | `request-refiner` | `request-refiner` | PASS |
| 直接采纳 AI 的 DAU 方案 | `request-refiner` | `request-refiner` | PASS |
| 高风险裁员方案 | `request-refiner` | `request-refiner` | PASS |
| 审查 AI 因果跳跃 | `ai-answer-critic` | `ai-answer-critic` | PASS |
| 高度认同后主动审查 | `ai-answer-critic` | `ai-answer-critic` | PASS |
| 两次修复后同一上传 500 | `debug-diagnosis-reset` | `debug-diagnosis-reset` | PASS |
| 修复后线上仍显示旧错误 | `debug-diagnosis-reset` | `debug-diagnosis-reset` | PASS |
| 输入完整的创意命名 | 不触发 | 不触发 | PASS |
| 首次且根因明确的依赖错误 | 不触发 | 不触发 | PASS |
| 纯知识问答 | 不触发 | 不触发 | PASS |

总计：**10/10 PASS**。

其中四个回答审查与重复 Bug 案例在改为稳定纯文本启用提示后又进行一次精确首行复测，
结果为 **4/4 PASS**。

机器可读结果见
[`audit/results/handbook-live-trigger-2026-08-02.json`](../audit/results/handbook-live-trigger-2026-08-02.json)。

## 质量边界

- 本报告证明代表性场景在十个真实全新会话中正确路由，不把静态 description 评分冒充
  真实触发。
- `ai-answer-critic` 只在用户明确要求审查 AI 回答时触发；高影响但没有明确审查请求的
  “就按 AI 方案执行”由 `request-refiner` 做执行前复核。
- `debug-diagnosis-reset` 只处理相同失败经过具体修复仍存在；首次错误、不同错误或已知
  根因直接处理。
- 清晰、低风险、可直接验收的任务继续执行，不因“复杂”“AI”“分析”等字样触发。
