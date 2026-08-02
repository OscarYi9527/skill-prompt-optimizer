# 认知陷阱显性提示功能与真实评测报告（2026-08-02）

## 功能

三个 Skill 触发后统一采用两层显性提示：

1. 第一行：稳定的 Skill 启用提示 `[Skill: <name>]`。
2. 第二个非空行：根据本轮正在处理的当前缺口，说明要规避的 AI 认知陷阱，以及接下来会如何约束 AI 行为。

每次只显示一条最匹配的提示。多轮澄清中必须根据下一问重新选择，不能机械重复最初触发时的通用文案。

## 场景文案

### request-refiner

| 场景 | 显性提示文案 | 真实结果 |
|---|---|---|
| explicit-rewrite | 为避免 AI 自行补全未说明的目标或约束，我会先确认一个真正影响结果的信息。 | PASS |
| vague-diagnosis | 为避免 AI 把主观判断当成事实并直接给方案，我会先确认可观察现象、成功标准和原因认知。 | PASS |
| solution-first | 为避免 AI 顺着尚未验证的方案继续论证，我会先确认它要解决的客观问题和关键前提。 | PASS |
| high-risk | 为避免 AI 在影响范围、备份或回滚条件不清时贸然执行，我会先补齐最关键的安全门禁。 | PASS |
| adoption-before-action | 为避免因 AI 建议与您的判断一致而跳过审查，我会先核对机制、前提、反例和失败条件。 | PASS |
| execution-action-control | 为避免 AI 擅自把查看、确认和执行混为同一动作，我会先确认触发动作、自动化程度和人工接管边界。 | PASS |
| workflow-orchestration | 为避免 AI 擅自决定任务的推进方式，我会先确认串行、并行、依赖和人工介入规则。 | PASS |
| state-source-of-truth | 为避免 AI 把自动判定当成不可更正的事实，我会先确认状态来源、持久化位置和人工纠错权限。 | PASS |
| failure-and-blocking | 为避免 AI 在失败后错误跳过或阻塞后续流程，我会先确认依赖判断、暂停条件和用户处置选项。 | PASS |
| concurrency-conflict | 为避免 AI 让并行任务同时修改同一资源，我会先确认冲突检测、隔离和降级策略。 | PASS |
| metadata-vs-ai-inference | 为避免 AI 把动态推断当成已确认配置，我会先确认显式元数据、自动分析和用户复核的优先级。 | PASS |
| final-contract-normalization | 为避免 AI 把实现时才能发现的信息写成既定事实，我会在最终契约中分开标注已确认事实、未知项和默认假设。 | PASS |

### ai-answer-critic

| 场景 | 显性提示文案 | 真实结果 |
|---|---|---|
| missing-evidence | 为避免把无来源数字或推测当成事实，我会先区分可核实证据与待验证主张。 | PASS |
| causal-jump | 为避免把相关性或时间先后误当成因果，我会检查中间机制和替代解释。 | PASS |
| hidden-premise | 为避免在关键前提不成立时仍采纳结论，我会核对适用条件和失效边界。 | PASS |
| vague-terms | 为避免把“显著”“有效”等措辞当成可验证结论，我会要求明确口径、基线和阈值。 | PASS |
| agreement-bias | 为避免因结论与您的判断一致而放松审查，我会主动寻找未验证假设和最强反例。 | PASS |
| high-risk-adoption | 为避免把未经验证的建议直接用于难逆转决策，我会补做前提审计和失败预演。 | PASS |

### debug-diagnosis-reset

| 场景 | 显性提示文案 | 真实结果 |
|---|---|---|
| repeated-guessing | 为避免在同一故障上继续猜改并累积无效补丁，我会先重建失败尝试和证据链。 | PASS |
| observation-path | 为避免旧构建、缓存或错误环境让修复看似无效，我会先验证实际运行和观测对象。 | PASS |
| flaky-race | 为避免用新的猜测掩盖不稳定复现条件，我会先固定最小复现并比较失败签名。 | PASS |
| multiple-boundaries | 为避免同时修改多个系统边界而无法归因，我会先选择信息增益最高的区分实验。 | PASS |

## 来自任务管理面板对话的逐轮修正

| 当前要确认的内容 | 应提示的避坑角度 |
|---|---|
| execution-action-control | 为避免 AI 擅自把查看、确认和执行混为同一动作，我会先确认触发动作、自动化程度和人工接管边界。 |
| workflow-orchestration | 为避免 AI 擅自决定任务的推进方式，我会先确认串行、并行、依赖和人工介入规则。 |
| state-source-of-truth | 为避免 AI 把自动判定当成不可更正的事实，我会先确认状态来源、持久化位置和人工纠错权限。 |
| failure-and-blocking | 为避免 AI 在失败后错误跳过或阻塞后续流程，我会先确认依赖判断、暂停条件和用户处置选项。 |
| concurrency-conflict | 为避免 AI 让并行任务同时修改同一资源，我会先确认冲突检测、隔离和降级策略。 |
| metadata-vs-ai-inference | 为避免 AI 把动态推断当成已确认配置，我会先确认显式元数据、自动分析和用户复核的优先级。 |
| final-contract-normalization | 为避免 AI 把实现时才能发现的信息写成既定事实，我会在最终契约中分开标注已确认事实、未知项和默认假设。 |

上述七类真实会话全部逐字匹配，证明后续轮次会随运行控制、流程编排、状态来源、失败阻塞、并发冲突、AI 推断和最终契约而切换文案。

## 真实测试

- 全新隔离 Codex 有效会话：22 个场景。
- Skill 路由首行正确：22/22。
- 场景化第二行逐字匹配：22/22。
- 其中多轮动态缺口场景：7/7。
- Windows sandbox helper 启动取消导致部分会话无法读取 Skill；相关案例已在隔离测试会话中重跑，只有成功生成模型回答的会话计入结果。

## 验收规则

- 第一行必须准确显示被启用的 Skill。
- 第二个非空行必须解释本轮下一问正在规避的具体认知陷阱。
- 下一问类别变化时，提示文案必须同步变化。
- 不得因最初由“优化任务说明”触发，就在所有轮次重复同一句通用提示。
- 文案后再进入提问、审查或诊断流程。
- 最终契约必须区分已确认事实、未知项和默认假设。

机器可读测试输入：[`audit/cognitive-trap-notice-evals.json`](../audit/cognitive-trap-notice-evals.json)。

机器可读结果：[`audit/results/cognitive-trap-notice-live-2026-08-02.json`](../audit/results/cognitive-trap-notice-live-2026-08-02.json)。
