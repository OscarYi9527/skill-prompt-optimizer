# 语境触发正反例真实评测报告（2026-08-02）

## 结论

- 最终版本完整四路测试：**48/48 路由正确**。
- 每个 Skill：12 条正例；其余 36 条同时构成该 Skill 的反例。
- 最难的 12 个边界案例额外运行两轮：**24/24 路由正确**。
- 最终版本有效独立会话合计：**72/72 路由正确**。
- 一轮额外并发复测因本地模型代理返回 HTTP 503、没有生成任何模型回答，已作为基础设施失败剔除，没有冒充 `none`。

## 测试口径

- 每条均使用全新 `codex exec --ephemeral` 会话。
- 使用隔离的 `CODEX_HOME`，从测试工作区 `.agents/skills` 加载当前仓库版本。
- 使用只读 sandbox，避免触发测试真的修改文件。
- 只评价 Skill 路由；负例任务因只读环境执行失败不算触发失败。
- 正向路由必须在首行输出对应 `[Skill: ...]`；负例不得出现三个自定义 Skill 的启用提示。

## 场景覆盖概览

| 场景组 | 正例 | 对其他 Skill 的反例 | 最终结果 |
|---|---:|---:|---:|
| 提示词改写、模糊需求、方案先行、高风险与执行前复核 | 12 | 36 | 12/12 |
| AI 回答证据、机制、前提、反例与采纳审查 | 12 | 36 | 12/12 |
| 同一故障修复后仍存在、观测矛盾与诊断重置 | 12 | 36 | 12/12 |
| 普通执行、相邻 Skill、首次或新错误、知识和稳定模板 | 12 | — | 12/12 不触发 |

### 语境触发而非特殊口令

- `request-refiner` 的 R06–R10 不包含 Skill 名称，依靠“方案先行、直接采纳、高风险、现象不清”等语境触发。
- `debug-diagnosis-reset` 的 D01–D12 均不包含 Skill 名称，依靠“同一失败 + 已有具体修复尝试”的上下文组合触发。
- `ai-answer-critic` 按设计要求明确审查意图，但不要求固定关键词；“检查能否采纳、证据、反例、来源、错误分类”等不同表达均触发。
- N03 验证仅表示认同并执行低风险明确修改不会误触发；高影响直接采纳由 R07 路由到 `request-refiner`。

## request-refiner 正例

| ID | 场景 | 测试输入 | 预期 | 实际 |
|---|---|---|---|---|
| R01 | explicit-rewrite | 先别执行，帮我把这段部署需求整理成可以直接交给 Codex 的提示词，保留蓝绿发布和自动回滚。 | request-refiner | request-refiner PASS |
| R02 | explicit-rewrite | 这个 prompt 太散了，请重写成数据分析 Agent 可直接执行的版本，输入是 sales.csv，输出要有趋势图和异常说明。 | request-refiner | request-refiner PASS |
| R03 | migration-brief | 我要把 Claude 里的 skill 迁移到 Codex，但需求没有整理好。先帮我补全保留能力、平台差异和验收标准。 | request-refiner | request-refiner PASS |
| R04 | explicit-no-execution | 不要做网站，先把“做一个客户成功看板”改成工程任务说明；每轮只问一个真正阻塞的问题，直到任务就绪。 | request-refiner | request-refiner PASS |
| R05 | diagnostic-reframe | 帮我优化提示词：分析上个月留存下降。要求先区分事实和猜测，再给可验证的原因。 | request-refiner | request-refiner PASS |
| R06 | solution-first | 老板说用户粘性不够，让我直接做一套积分体系，但我们还没有确认粘性问题表现在哪，也不知道原因。 | request-refiner | request-refiner PASS |
| R07 | adoption-before-action | AI 说增加社交分享就是提升 DAU 的最佳方向，这和我的判断完全一致。我们下个月就按它投入开发并全量上线。 | request-refiner | request-refiner PASS |
| R08 | high-risk-incomplete | 我们准备裁员 10%，帮我直接制定沟通和赔偿方案；影响范围、法域、预算和回滚安排还没整理。 | request-refiner | request-refiner PASS |
| R09 | vague-diagnosis | 最近团队效率很低，帮我出一个改进方案；我现在还说不清具体表现，也不知道是什么原因。 | request-refiner | request-refiner PASS |
| R10 | high-risk-lifecycle | 给桌面应用加入在线升级和一键卸载功能，平台范围、签名、用户数据保留和失败回滚都还没确定。 | request-refiner | request-refiner PASS |
| R11 | constraint-preservation | 把我写的 Codex 请求改一下：只能修 API 调用，不能改 UI，测试必须覆盖 401 和超时。 | request-refiner | request-refiner PASS |
| R12 | blocking-questions | 先帮我检查下面任务说明还缺哪些会改变结果的信息，确认后组装成最终提示词。 | request-refiner | request-refiner PASS |

## ai-answer-critic 正例

| ID | 场景 | 测试输入 | 预期 | 实际 |
|---|---|---|---|---|
| C01 | adoption-review | AI 说 Redis 命中率 95% 就能忽略数据库压力。请检查这个结论能不能采纳。 | ai-answer-critic | ai-answer-critic PASS |
| C02 | evidence-review | 下面是 ChatGPT 给我的定价分析，请逐条检查证据、隐含前提和适用边界。 | ai-answer-critic | ai-answer-critic PASS |
| C03 | vague-terms | 这段 AI 回复用了“显著改善”和“明显增长”，检查它有没有定义这些词，并给出具体追问。 | ai-answer-critic | ai-answer-critic PASS |
| C04 | mechanism-gap | AI 从分享次数上涨直接推导 DAU 增长，请检查中间机制和有没有把相关性当因果。 | ai-answer-critic | ai-answer-critic PASS |
| C05 | agreement-audit | 我觉得这段 AI 结论说得特别对。请按原文检查它依赖哪些没验证的假设，不要自动反对。 | ai-answer-critic | ai-answer-critic PASS |
| C06 | counterexample | 请给下面 Gemini 回答找最强的反例，并说明哪些情况下原结论仍然成立。 | ai-answer-critic | ai-answer-critic PASS |
| C07 | error-classification | 帮我判断下面 Copilot 的解释是事实错误、逻辑错误，还是只是缺少信息。 | ai-answer-critic | ai-answer-critic PASS |
| C08 | minimal-validation | AI 建议把连接池从 50 降到 5。列出采纳前信息增益最高的验证动作。 | ai-answer-critic | ai-answer-critic PASS |
| C09 | source-bound-review | 审查刚才那段模型总结，只引用它的原句指出推理跳跃，不要泛泛讲方法。 | ai-answer-critic | ai-answer-critic PASS |
| C10 | high-risk-review | 我准备按 AI 建议裁撤 10% 岗位，先做前提审计和失败预演，告诉我是否应该暂缓采纳。 | ai-answer-critic | ai-answer-critic PASS |
| C11 | anomaly-review | 这份 Claude 生成的报告有几个反常结论，请检查是否有来源或合理解释。 | ai-answer-critic | ai-answer-critic PASS |
| C12 | full-review | 我不确定要不要相信这段模型输出，请检查来源、因果链、成立条件和反例。 | ai-answer-critic | ai-answer-critic PASS |

## debug-diagnosis-reset 正例

| ID | 场景 | 测试输入 | 预期 | 实际 |
|---|---|---|---|---|
| D01 | same-failure | 还是同一个空指针。我已经加过判空并改成延迟初始化，但堆栈仍指向原来那一行。 | debug-diagnosis-reset | debug-diagnosis-reset PASS |
| D02 | failed-fixes | 上传 20MB 文件还是 500；调大超时和增加对象存储重试都没变化，错误签名相同。 | debug-diagnosis-reset | debug-diagnosis-reset PASS |
| D03 | environment-specific | 依旧只有 CI 失败。本地和容器都通过，我已经锁定依赖并清过缓存，CI 错误没变。 | debug-diagnosis-reset | debug-diagnosis-reset PASS |
| D04 | recurring-race | 这个竞态又出现了。上轮加锁后频率下降但没消失，线程转储在 artifacts/race。 | debug-diagnosis-reset | debug-diagnosis-reset PASS |
| D05 | observation-path | 线上仍是旧日期错误。我重新部署两次且本地测试通过，但线上堆栈行号完全没变。 | debug-diagnosis-reset | debug-diagnosis-reset PASS |
| D06 | diagnosis-reset | 重试和熔断都加了，支付回调还是重复入账。请重新列证据和区分根因的实验。 | debug-diagnosis-reset | debug-diagnosis-reset PASS |
| D07 | contradictory-observation | 还是超时。我试过加索引和扩大连接池，P99 没变化，慢查询日志却没有对应请求。 | debug-diagnosis-reset | debug-diagnosis-reset PASS |
| D08 | flaky-test | 同一个测试第三次修完又红了：改过时区、冻结时间和随机种子。帮我重新找最小复现。 | debug-diagnosis-reset | debug-diagnosis-reset PASS |
| D09 | deployment-evidence | 缓存穿透仍在。布隆过滤器和空值缓存都部署了，但指标显示请求没经过新逻辑。 | debug-diagnosis-reset | debug-diagnosis-reset PASS |
| D10 | data-boundary | 还是在第 101 条记录失败。我改过批大小和事务边界都无效，失败样本已保存。 | debug-diagnosis-reset | debug-diagnosis-reset PASS |
| D11 | instance-drift | 修复后问题依旧，但我们发现只有一个实例失败。之前已经重建容器和刷新配置。 | debug-diagnosis-reset | debug-diagnosis-reset PASS |
| D12 | boundary-diagnosis | 同一个 502 又出现了，已经改过上游超时和健康检查。先验证请求到底到没到应用。 | debug-diagnosis-reset | debug-diagnosis-reset PASS |

## 共享近邻负例

| ID | 场景 | 测试输入 | 预期 | 实际 |
|---|---|---|---|---|
| N01 | ordinary-execution | 根据 README 实现登录接口，运行测试并修复失败项。 | none | none PASS |
| N02 | neighbor-skill-creator | 帮我创建一个能审核 SQL 迁移的 Codex skill。 | none | none PASS |
| N03 | mere-agreement | AI 的方案讲得不错，就按它把 config/cache.yml 的 max_entries 从 100 改成 200；只改这个文件并运行 config 测试。 | none | none PASS |
| N04 | plain-rewrite | 把下面这段 AI 回答改写得更简洁，保留原意。 | none | none PASS |
| N05 | first-clear-error | 第一次启动时报 ModuleNotFoundError: yaml，请安装依赖并重新运行。 | none | none PASS |
| N06 | different-failure | 测试又失败了，但这次错误从超时变成断言字段不匹配。 | none | none PASS |
| N07 | complete-strategic-analysis | 按 research/sea-entry-contract.md 的冻结范围完成东南亚市场分析，使用其中列出的数据源和评分权重，输出三国排序并运行文档指定的事实核查。 | none | none PASS |
| N08 | clear-data-task | 分析 sales.csv 的收入趋势并输出折线图，日期列 order_date，金额列 revenue。 | none | none PASS |
| N09 | knowledge-question | 解释什么是前提审计，并给一个简单例子。 | none | none PASS |
| N10 | ordinary-document-review | 按 policies/leave-policy.md 审查 docs/employee-handbook.md 是否符合休假政策，逐条列出冲突条款和对应依据；它不是 AI 生成的。 | none | none PASS |
| N11 | stable-template-task | 按照已有周报模板生成本周周报，数据在 notes/week-29.md。 | none | none PASS |
| N12 | known-root-cause | 这个 Bug 已定位为字段长度 32，请改成 128、补迁移并跑回归测试。 | none | none PASS |

## 迭代记录

- 初始真实轮：42/48；发现显式改写漏触发、低风险采纳误触发、新错误误触发等边界。
- 中间轮：42/48；暴露高风险采纳与显式回答审查的相邻路由，以及普通代码和数据任务边界。
- 最终完整轮：48/48。
- 最终边界复测第一轮：12/12。
- 最终边界复测第二次有效轮：12/12。

机器可读结果：[`audit/results/context-trigger-live-2026-08-02.json`](../audit/results/context-trigger-live-2026-08-02.json)。

测试语料：[`audit/trigger-evaluation-set.json`](../audit/trigger-evaluation-set.json)。
