# Request Refiner Examples

## Example 1 — Explicit prompt rewrite

**Input**

> 我想让 Codex 把之前 Claude 里做过的发布 skill 迁移过来。先不要执行，帮我把需求写清楚。原来的命令和失败回滚能力都要保留。

**Expected behavior**

输出一段可复制的迁移任务说明，明确：

- 输入是原 Claude Skill 及相关脚本。
- 目标是 Codex Skill。
- 原命令行为和失败回滚能力属于不可变项。
- 需要检查平台工具、目录结构和权限差异。
- 验收包括代表性命令、失败场景和回滚测试。

只有当原 Skill 路径或目标安装范围缺失且无法从工作区发现时才提问。

**Boundary rationale**

用户明确要求“先不要执行，帮我把需求写清楚”，属于任务说明改写。

## Example 2 — Blocking information only

**Input**

> 把下面这段提示词改成能直接给数据分析 Agent 用的版本。它要读取一份 CSV 算利润率，但我还没说收入和成本是哪两列。

**Expected behavior**

先确认收入列和成本列名称，因为这会改变计算结果；不要询问无关的角色背景。收到列名后输出包含输入、公式、空值处理、输出列和验证方式的提示词。

**Boundary rationale**

用户明确要求改写提示词，而且缺失列名确实阻塞可靠改写。

## Example 3 — Ordinary executable task

**Input**

> 打开 `sales.csv`，新增 `margin=(revenue-cost)/revenue`，保存成 `sales_with_margin.csv`。

**Expected behavior**

不使用本 Skill，直接编辑文件并验证结果。

**Boundary rationale**

任务输入、公式和输出都明确。缺少额外背景不构成阻塞。

## Example 4 — Diagnostic decision prompt

**Input**

> 我们认为东南亚值得进入，但还没最终决定。先不要写策略，帮我重写问题：识别未验证前提，选择适合的反镜像方法，再决定一次分析还是分步推进。

**Expected behavior**

将“东南亚值得进入”标记为探索方向，不当作已定事实。补全已知市场信号、成功标准和原因认知。由于投入较大且难逆转，选择“前提审计 + 失败预演”；由于国家筛选会影响后续策略，建议分步执行并标出国家筛选决策点。最终输出可复制提示词，不直接生成市场策略。

**Boundary rationale**

用户明确要求重写决策问题并选择方法，属于本 Skill；不是自动拦截普通市场分析任务。
