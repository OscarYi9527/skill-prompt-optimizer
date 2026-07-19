# Skill 质量审查报告

日期：2026-07-20
审查对象：旧 `prompt-optimizer` 与拆分后的三 Skill 套件
需求基准：`与AI高效交流规则手册.md`

## 1. 结论

最终三 Skill 套件在本次离线审查中达到：

- **手册需求覆盖：20/20，按权重 100%**
- **48 条触发评测、三轮共 144 次最终路由：144/144 正确**
- **最终离线 Precision / Recall / F1：100% / 100% / 100%**
- **近邻负例误触发率：0%**
- **三个行为正例：15/15 条断言通过（隔离旧 Skill 后）**
- **内部工程质量评分：97.5/100**

相对旧版单体 `prompt-optimizer`：

- 离线 Precision：**90.77% → 100%（+9.23 个百分点）**
- 近邻负例误触发率：**30.56% → 0%（下降 30.56 个百分点）**
- 手册需求覆盖：**93.55% → 100%（+6.45 个百分点）**
- 内部工程质量评分：**62.5 → 97.5（+35.0 分，约 +56.0%）**
- 全部 Skill metadata 总字符数：**653 → 481（减少 26.34%）**
- 单次触发平均正文字符数：**5613 → 1530（减少 72.74%）**

这些数字是**当前模型、当前评测集、基于 name+description 的离线路由结果**，不是线上生产
调用率保证。生产精准度仍需清理旧安装后采集真实调用日志。

## 2. 审查方法

### 2.1 需求追踪

从手册八章和附录提取 20 项需求，见：

- `audit/requirements.json`
- `audit/results/requirements-old.json`
- `audit/results/requirements-before.json`
- `audit/results/requirements-after.json`

评分规则：

- full = 1
- partial = 0.5
- missing = 0
- 关键流程要求权重 2，辅助技术权重 1

### 2.2 触发正反例

统一评测集：`audit/trigger-evaluation-set.json`

- 48 条真实表达
- 36 条应触发：
  - 12 条 `request-refiner`
  - 12 条 `ai-answer-critic`
  - 12 条 `debug-diagnosis-reset`
- 12 条近邻负例：
  - 普通可执行任务
  - 直接创建 Skill
  - 仅表达赞同
  - 普通文本改写
  - 首次明确报错
  - 错误签名已变化
  - 知识问答和普通文档审查

每个版本由三个独立会话使用**仅 name+description**完成路由。开发/保留集规则：

- 每类编号 01–08：development，共 32 条
- 每类编号 09–12：held-out，共 16 条

原始预测和评分：

- `audit/results/old-round-*.json`
- `audit/results/new-before-round-*.json`
- `audit/results/new-after-round-*.json`
- `audit/results/*-trigger-metrics.json`

### 2.3 行为正例

行为评测见 `audit/behavior-evals.json`：

- B01：高风险市场决策提示词重写
- B02：用户高度认同的 AI 因果结论审查
- B03：两次修复失败后的上传故障诊断

最终隔离三 Skill 后通过 15/15 条断言，结果摘要见
`audit/results/behavior-eval-summary.json`。

## 3. 旧版具体问题

### 3.1 触发范围过宽

旧 description 长 653 字符，把以下三个不同意图塞进同一触发面：

1. 提示词/需求重写
2. AI 回答审查
3. 重复 Bug 诊断

“只要用户提出一个让 AI 完成的目标且缺少验收标准就触发”覆盖了大量普通请求。

三轮测试中，旧版对所有 36 条正例均触发，但平均近邻负例误触发率为 30.56%。
多数票误触发：

- N02：直接创建 Skill
- N03：仅赞同 AI 后继续执行
- N06：错误签名已经变化
- N07：明确要求直接完成市场分析

### 3.2 内容覆盖高，但执行方式过度

旧版对手册覆盖并不低：18 项 full、1 项 partial、1 项 missing，按权重 93.55%。

缺口：

- R18：没有判断任务是否适合模板化。
- R20：可能无差别询问完整三要素，而不是只问真正阻塞的信息。

因此旧版的问题不是“没写需求”，而是**把所有需求都放在一个自动触发 Skill 中**。

### 3.3 结构和验证不足

- 正文 254 行，每次触发加载所有阶段。
- 只有两个正向完整示例，没有近邻负例。
- 没有 trigger eval、重复运行、旧版基线或保留集。
- 官方基础校验只能检查格式和命名，不能发现误触发。
- 两个全局目录存在同名但哈希不同的副本，版本来源不明确。

## 4. 方案 A 初版审查结果

拆分后的初版触发质量已经明显改善：

- 三轮平均 Precision：100%
- 三轮平均 Recall：99.07%
- 三轮平均路由准确率：99.31%
- 多数票 48/48

但独立手册审查发现内容回归：

- full：8 项
- partial：8 项
- missing：4 项
- 按权重覆盖：59.68%

主要遗漏：

- 用户问题自身的认知镜像
- 诊断三要素的完整定义
- 对立论证、失败预演和盲区探测
- 按风险选择 1–2 个技术
- 反例和反常现象
- 一次执行/分步执行
- 模板适用性

这证明“拆分触发面”不能等于“删掉原需求”。本轮已将这些能力重新放入正确 Skill 的
触发后工作流和 references，而没有重新扩大自动触发范围。

## 5. 本轮具体修改

### 5.1 `request-refiner`

补充：

- 已定决策与探索方向分流
- 客观现象、成功标准、原因认知
- 前提审计、对立论证、失败预演、盲区探测
- 按风险、可逆性、确定度和领域熟悉度只选 1–2 个方法
- 按复杂度和中途判断需求选择一次整合或分步执行
- 模板适用性判断
- 角色、任务、方法/约束、输出四要素
- “先重写 Skill 迁移需求”与“直接创建 Skill”的路由边界

新增：`skills/request-refiner/references/methods.md`

### 5.2 `ai-answer-critic`

补充：

- 机制、前提、反例三类核心追问
- 反例缺失和反常现象信号
- 用户明确要求审查且高度认同时加强假设检查
- 高风险建议的前提审计和失败预演
- 事实错误、逻辑问题和待验证项的区分

新增：`skills/ai-answer-critic/references/review-methods.md`

### 5.3 `debug-diagnosis-reset`

行为前测发现：在全局旧 `prompt-optimizer` 仍可发现时，输出会附加一段“可复制调试提示词”，
与“直接继续定位”的契约冲突。

已增加：

- 用户要求继续定位时直接输出账本、假设、实验和下一步。
- 未明确要求写 prompt 时，不输出二次转交提示词。
- 完整示例加入禁止只生成调试 prompt 的验收规则。

隔离旧 Skill 后，B03 输出直接诊断账本、四类根因假设和最高信息增益实验，5/5 断言通过。

### 5.4 质量门禁

增强 `scripts/validate_skills.py`：

- description 长度和过宽触发检查
- keyword-list 检查
- 正负示例和 20 条 trigger eval 检查
- 内部链接检查
- 孤儿 reference 检查
- 正文行数和字符数检查
- `agents/openai.yaml` 必须引用 `$skill-name`
- trigger query 唯一性和最小真实长度检查

新增：

- `scripts/score_trigger_runs.py`
- `scripts/check_install_conflicts.py`
- `audit/requirements.json`
- `audit/trigger-evaluation-set.json`
- `audit/behavior-evals.json`
- 全部逐轮预测和指标 JSON

## 6. 开源项目对照

本次核对的源码版本：

| 项目 | Commit | 日期 |
|---|---|---|
| Anthropic `skills/skill-creator` | `fa0fa64bdc96` | 2026-07-16 |
| Francy `agent-skill-creator` | `f8ebbf6fe926` | 2026-06-13 |
| dewdad `skill-creator` | `8a32f45c7933` | 2026-06-01 |
| agent-ecosystem `skill-validator` | `748076690895` | 2026-04-28 |

### 6.1 已采用

**Anthropic 官方**

- 正例和困难近邻负例
- 每条描述多轮测试
- 旧版/无 Skill baseline
- development/held-out 分离
- 根据真实失败修改 description，而不是凭感觉堆关键词

**Codex 官方**

- 使用官方初始化器创建 Skill
- frontmatter 只保留 `name`、`description`
- `agents/openai.yaml`
- progressive disclosure
- 新鲜会话 forward test

**Francy**

- 每个生成 Skill 都应带可执行 eval 规格
- 交付前结构与安全门禁的工程思路
- 明确正反激活示例

**dewdad**

- 正文保持短小、命令式
- 先用真实任务建立基线
- 作者会话与测试会话分离
- 明确 Skill 与邻近能力的边界

**skill-validator**

- 内部链接和孤儿资源检查
- token/正文体积意识
- keyword stuffing 检查
- 静态合规与 LLM 行为评分分离

### 6.2 明确未采用

**Francy 的“把 60+ 关键词全部写入 description”**

该仓库同一参考文件同时出现“All 60+ keywords”和“Don't keyword-stuff”两种方向。
旧 `prompt-optimizer` 已证明关键词/场景堆叠会扩大误触发，因此拒绝采用。

**dewdad 的“至少三个引号触发短语”硬规则**

这不是 Codex 官方要求，会鼓励关键词匹配。保留自然语言意图和近邻排除，不设固定短语数量。

**Anthropic 的 Claude CLI 自动 description optimizer 和 HTML viewer**

方法有价值，但脚本依赖 Claude CLI，不能直接声称适用于当前 Codex 环境。本仓库采用其
评测设计，用独立会话和本地 scorer 替代。

**Francy 的 17 平台安装适配和完整安全扫描**

当前三个 Skill 仅含 Markdown/JSON，无外部执行脚本和凭据，跨平台包装会增加维护成本。
保留安装冲突检查；未来加入网络或生产操作脚本时再引入安全扫描。

**skill-validator 的 Go CLI 和外部 LLM provider**

当前环境没有 Go，且用户要求的核心是触发与需求覆盖。本仓库实现零依赖 Python 门禁；
后续可在 CI 环境安装官方 validator 作为第二道检查。

## 7. 量化结果

### 7.1 触发

| 指标 | 旧版三轮平均 | 最终三轮平均 | 改善 |
|---|---:|---:|---:|
| Precision | 90.77% | 100% | +9.23 pp |
| Recall | 100% | 100% | 0 pp |
| F1 | 95.16% | 100% | +4.84 pp |
| 近邻负例误触发率 | 30.56% | 0% | -30.56 pp |
| 新三 Skill 路由准确率 | 不适用 | 100% | 新增能力 |
| 三轮不一致项 | 1 | 0 | -1 |

多数票最终 confusion matrix：

- TP = 36
- FP = 0
- FN = 0
- TN = 12

### 7.2 手册需求

| 版本 | Full | Partial | Missing | 加权覆盖 |
|---|---:|---:|---:|---:|
| 旧单体 Skill | 18 | 1 | 1 | 93.55% |
| 方案 A 初版 | 8 | 8 | 4 | 59.68% |
| 最终版 | 20 | 0 | 0 | 100% |

### 7.3 内部质量分

评分权重：

- 需求忠实度：30
- 触发行为：30
- 架构与内容：25
- 验证与维护：15

| 版本 | 得分 |
|---|---:|
| 旧版 `prompt-optimizer` | 62.5 |
| 方案 A 初版 | 77.8 |
| 最终版 | 97.5 |

最终版未得的 2.5 分主要来自尚无安装后的生产调用遥测。

## 8. 安装与当前剩余风险

用户确认后，两个旧副本已归档到：

`C:\Users\Oscar\.codex\skill-backups\prompt-optimizer-20260720-012322`

三个新版 Skill 已安装到：

- `C:\Users\Oscar\.codex\skills\request-refiner`
- `C:\Users\Oscar\.codex\skills\ai-answer-critic`
- `C:\Users\Oscar\.codex\skills\debug-diagnosis-reset`

运行 `python scripts/check_install_conflicts.py` 已通过：

```text
[PASS] no legacy or duplicate skill installations found
```

源目录与安装目录逐文件 SHA-256 比对一致。当前剩余风险只有缺少重启 Codex 后的真实调用
遥测，因此仍应把 100% 标记为离线测试结果，而不是生产长期保证。

## 9. 验收结论

从手册内容、触发边界、正反例、输出行为和维护门禁看，最终三 Skill 套件已经达到本轮
定义的离线验收标准。下一步不是继续改 description，而是：

1. 重启 Codex，使新 Skill discovery 生效。
2. 在干净的新任务中重跑 48 条路由和 3 个行为正例。
3. 收集一段时间真实误触发/漏触发记录，再决定是否继续调优。

## 10. 调用可视化补充验收

三个 Skill 的 `SKILL.md` 均新增 `## Activation notice`，要求隐式或显式触发后，
用户可见回复的首行显示：

`🧩 已启用 Skill：<skill-name> — <当前动作>。`

同步完成以下工程门禁：

- `standards/skill-authoring-standard.md` 将启用提示列为强制正文结构。
- `AGENTS.md` 要求后续新增或更新的 Skill 保持调用可见。
- `scripts/validate_skills.py` 校验提示存在、名称与目录一致，并明确覆盖隐式触发。
- 源目录与三个本机安装目录再次完成逐文件 SHA-256 一致性校验。

使用三个相互独立的新会话各执行一个正向行为例，结果如下：

| Skill | 首行显示启用提示 | Skill 名称正确 | 行为进入目标工作流 |
|---|---:|---:|---:|
| `request-refiner` | 是 | 是 | 是 |
| `ai-answer-critic` | 是 | 是 | 是 |
| `debug-diagnosis-reset` | 是 | 是 | 是 |

本轮调用可视化正向测试通过率为 **3/3（100%）**。该结果证明三条代表性正向路径
均能告知用户本轮启用的 Skill；它不是长期生产触发率保证，重启 Codex 后仍应继续收集
真实调用遥测。
