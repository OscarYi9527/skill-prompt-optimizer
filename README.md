# prompt-optimizer for Codex

Codex 对话质量优化 skill。在提问前和拿到 AI 回答后两个节点介入，帮你避开认知镜像陷阱，把模糊需求变成高效提示词。

## 安装

```bash
# 方式一：克隆到 Codex skills 目录
git clone -b codex https://github.com/OscarYi9527/skill-prompt-optimizer.git ~/.codex/skills/prompt-optimizer

# 方式二：直接复制文件
mkdir -p ~/.codex/skills/prompt-optimizer/references
cp SKILL.md ~/.codex/skills/prompt-optimizer/
cp -r references/ ~/.codex/skills/prompt-optimizer/
```

Windows PowerShell：

```powershell
git clone -b codex https://github.com/OscarYi9527/skill-prompt-optimizer.git "$env:USERPROFILE\.codex\skills\prompt-optimizer"
```

安装后重启 Codex 会话即可生效。

## 它做什么

两个时机自动介入，**每一步给出可直接复制的追问或提示词**：

### 提问前 — 从执行层到诊断层

当你带着模糊任务或锁定方案来找 AI 时，帮你：

1. **识别隐藏前提** — 你的问题里有哪些你没质疑过的假设？
2. **三要素补全** — 你观察到的事实 / 成功标准 / 你知不知道原因
3. **推荐执行模式** — 先拆后给一次搞定，还是分步推进逐步判断
4. **推荐反认知镜像技术** — 前提审计、对立论证、失败预演、盲区探测
5. **组装优化提示词** — 按"我是谁→做什么→怎么做→给我什么"骨架输出

### 拿到回答后 — 不被表面合理骗过去

当你觉得 AI 回答"说得对极了"准备直接用时，帮你：

1. **扫描四个信号** — 笼统词、结论跳疏、隐含前提、反常现象
2. **生成追问清单** — 问机制、问前提、问反例
3. **越一致越质疑** — 越让你满意的回答越值得再审一遍

### 反复修 Bug 修不掉

拦住执行层循环，回到诊断层找根因。

## 触发方式

**自动触发** — 命中以下条件时自动介入：
- 说"帮我写/帮我做/帮我出/帮我看/我要做/我想做"但缺事实或成功标准
- 问题锁定了方案层却没先诊断（"用微服务重构""进东南亚市场"）
- AI 回答了但你没追问，直接采纳
- 同一 bug 修了多次还在

**手动调用** — `/prompt-optimizer`

**与其他 skill 共存** — 即使消息以其他斜杠命令开头（`/speckit-xxx`等），只要问题本身模糊，也会同时触发。

## 触发测试

43 条触发评估用例，100% 准确率。

## 文件结构

```
~/.codex/skills/prompt-optimizer/
├── SKILL.md              # Skill 主文件（含完整工作流、输出模板、Gotchas）
└── references/
    └── examples.md       # Phase 1 + Phase 2 完整 Input/Output 示例
```

## 核心原则

> **与你自己的判断越一致的 AI 分析，越值得质疑。**

不是因为它一定错了，而是因为你越满意越容易跳过审查。当你对 AI 的回答感到"说得对极了"，正是该停一下的信号。

## 理论基础

基于 rulebook 中的认知镜像理论与追问方法论。详见 `与AI高效交流规则手册.md`。
