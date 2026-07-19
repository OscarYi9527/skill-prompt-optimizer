# AI Conversation Skills

原来的 `prompt-optimizer` 同时承担需求澄清、AI 回答审查和重复 Bug
诊断，触发范围过宽。现在拆分为三个单一职责的 Codex Skill：

| Skill | 只处理 |
|---|---|
| `request-refiner` | 用户明确要求改写提示词/任务说明，或要求先澄清再执行 |
| `ai-answer-critic` | 用户明确要求审查一段 AI 回答 |
| `debug-diagnosis-reset` | 已有修复尝试但相同 Bug 仍存在，需要重置诊断 |

## 安装

分别安装需要的 Skill，不要再安装仓库根目录：

```powershell
$dest = Join-Path $HOME ".codex\skills"
Copy-Item -Recurse -Force ".\skills\request-refiner" $dest
Copy-Item -Recurse -Force ".\skills\ai-answer-critic" $dest
Copy-Item -Recurse -Force ".\skills\debug-diagnosis-reset" $dest
```

旧版有两个可能的安装位置。安装新版前应人工确认并清理同名旧副本：

```text
~/.agents/skills/prompt-optimizer
~/.codex/skills/prompt-optimizer
```

## 公司级质量门禁

本仓库将“示例必须写入”从建议提升为可校验标准。每个 Skill 必须包含：

1. `SKILL.md` 内一个正例和一个边界负例。
2. `references/examples.md` 内至少两个完整输入/输出示例。
3. `references/trigger-evals.json` 内至少 20 个真实触发测试，正负例平衡。
4. 负例必须是容易误触发的近邻任务，而不是无关问题。
5. 明确的输出契约、Gotchas 和相邻 Skill 排除规则。

完整标准见 [`standards/skill-authoring-standard.md`](standards/skill-authoring-standard.md)。

运行仓库门禁：

```powershell
python .\scripts\validate_skills.py
python .\scripts\check_install_conflicts.py
```

第二个命令用于发现仍会参与触发的旧 `prompt-optimizer` 或重复安装。旧 Skill
仍存在时，新的 Debug Skill 可能被旧的“生成调试提示词”行为污染，因此不能把该环境的
行为测试视为纯新版结果。

## 设计依据

- Codex 官方 `skill-creator`：目录、frontmatter、progressive disclosure。
- Anthropic Skill Creator：正负触发集、近邻负例、保留集思路。
- 本仓库公司级补充：示例和触发评测文件为必需品，不允许只写说明文档。

原始方法论仍保留在 [`与AI高效交流规则手册.md`](与AI高效交流规则手册.md)，但不直接作为
Skill 的触发规则。

完整质量审查、开源对照和量化结果见：

[`reports/skill-quality-audit-2026-07-20.md`](reports/skill-quality-audit-2026-07-20.md)
