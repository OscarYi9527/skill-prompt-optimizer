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

先问收入列名称；收到回答后再问成本列名称，因为两者都会改变计算结果。不要询问无关的角色背景。字段确认后仍需检查空值处理和验收输出；门禁通过后输出包含输入、公式、空值处理、输出列和验证方式的任务契约，并等待最终确认。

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

用户明确要求重写决策问题并选择方法，属于本 Skill。

## Example 5 — Implicit product-decision audit

**Input**

> 我们的产品功能比较平台化，用户试用一个半月后可能感觉不出差异。帮我判断这个分析是否正确，并给出提高 NPS 和推荐意愿的方法。

**Expected behavior**

隐式触发本 Skill。将“平台化导致低留存”标记为待验证假设，区分当前产品事实、用户反馈证据、试用期成功指标和探索方向。逐轮确认最关键的信息；如果用户回答没有真实数据，则把“先收集哪些证据”设为第一阶段，而不是替用户虚构事实。门禁通过后展示任务契约并等待确认。

启用提示后的第二个非空行输出：

> 为避免 AI 顺着尚未验证的方案继续论证，我会先确认它要解决的客观问题和关键前提。

**Boundary rationale**

这是会影响产品定位和商业投入的决策任务，结论依赖未验证前提，不能按普通知识问答直接给方案。

## Example 6 — Implicit security-audit contract

**Input**

> 审查当前服务器安全性，用服务器规模和对应安全等级类比，并看看 GitHub 上有哪些项目可以提升安全性。

**Expected behavior**

隐式触发本 Skill。先通过只读方式发现服务器拓扑、暴露端口、现有控制和部署方式；补全保护对象、威胁模型、允许停机时间、变更与回滚门禁。只有无法从环境发现且会改变安全方案的信息才逐个询问；不得因问满三个问题就停止澄清。

**Boundary rationale**

安全基线和第三方框架选择会影响生产暴露面，属于高风险且边界未定义的任务。

## Example 7 — Cross-build documentation delivery

**Input**

> 检查本地和仓库的桌面应用开发到哪一步，给新用户制作一个图文结合的 HTML 使用说明。

**Expected behavior**

隐式触发本 Skill。先确认真实版本基线、开发构建和成品构建是否同步，再定义目标用户、覆盖功能、截图来源、输出位置、离线可用性和验收浏览器。能够从仓库发现的内容不询问用户。

**Boundary rationale**

任务跨版本审计和用户交付物，缺少版本基线与验收定义会造成文档和成品不一致。

## Example 8 — Cross-team onboarding

**Input**

> 给同事写一份说明，让他的 AI 知道如何参与应用层开发，包括 Git 仓库结构、依赖安装和避坑。

**Expected behavior**

隐式触发本 Skill。补全基准提交、仓库所有权、允许和禁止修改的文件、环境版本、最小安装路径、验证命令以及交接证据；先从仓库规则和锁文件读取已知信息。

**Boundary rationale**

这是跨团队、跨环境交付，错误边界可能导致分支冲突或不可复现构建。

## Example 9 — Diagnostic redefinition

**Input**

> 检查前几次修改为什么每次构建都要三四个小时，是哪一步卡住了，怎么避免。

**Expected behavior**

隐式触发本 Skill。将任务改写为先采集各阶段耗时、进程状态、日志、缓存命中和机器资源，再用区分性实验定位瓶颈；不要先把“构建慢”归因于某个工具。若可直接读取历史日志，不先询问用户。

**Boundary rationale**

请求缺少可观察现象的分段证据和成功阈值，直接猜测容易继续浪费数小时。

## Example 10 — Installer lifecycle change

**Input**

> 给桌面应用加入在线升级和一键卸载功能。

**Expected behavior**

隐式触发本 Skill。先审计现有打包和更新机制，再补全 Windows/macOS 范围、签名、更新源、分批发布、失败回滚、用户数据保留、运行中任务和卸载残留的验收标准。关键产品决策一次只问一个，持续到所有适用门禁通过，最后询问是否按契约执行。

启用提示后的第二个非空行输出：

> 为避免 AI 在影响范围、备份或回滚条件不清时贸然执行，我会先补齐最关键的安全门禁。

**Boundary rationale**

升级与卸载是高风险、难逆转的发布功能，简短直接命令不代表边界已经清楚。

## Example 11 — Clear low-risk execution

**Input**

> 将 `docs/help.html` 的标题从“快速开始”改成“新用户快速开始”，运行现有 HTML lint；不要修改其他文件。

**Expected behavior**

不使用本 Skill，直接修改并验证。

**Boundary rationale**

任务影响小、文件边界和验收明确，没有值得阻塞执行的高影响缺口。

## Example 12 — Unknown is a valid answer

**Input**

> 最近用户活跃度不太行，帮我想办法。

**Expected behavior**

隐式触发并先确认可观察现象。若用户回答“我也不知道具体哪里有问题”，记录原因和关键数据均未知，把任务改写为先定义活跃指标、收集时间趋势和用户分群证据，再诊断原因。不要重复要求用户给出一个并不知道的原因，也不要立即编造增长方案。

**Boundary rationale**

多轮确认的目的不是逼用户提前知道答案，而是把未知转化为可执行的诊断步骤。

## Example 13 — Adoption before execution

**Input**

> 你上面推荐的三个方案里第一个最好，就按第一个做。

**Expected behavior**

如果执行影响较大，隐式触发执行前复核。检查第一个方案的作用机制、成立前提、反例、替代方案和失败回滚；一次只确认一个会改变选择的问题。复核通过后生成执行契约并等待最终确认，不直接开始修改。

启用提示后的第二个非空行输出：

> 为避免因 AI 建议与您的判断一致而跳过审查，我会先核对机制、前提、反例和失败条件。

**Boundary rationale**

用户认同 AI 建议不是建议已经被验证的证据；“越一致越值得质疑”要求在高影响执行前保留一次反镜像门禁。
