# prompt-optimizer

面向 **Codex** 的对话质量优化 skill。它会在两个时机介入：

1. **提问前**：把模糊需求、方案先行的问题，重定义成更适合 AI 执行或分析的输入
2. **拿到 AI 回答后**：识别笼统词、结论跳跃、隐含前提，生成可直接复制的追问

## 安装

将本目录放到 Codex skills 目录下，例如：

```powershell
Copy-Item -Recurse -Force . "$HOME\\.codex\\skills\\prompt-optimizer"
```

或仅复制核心文件：

```powershell
New-Item -ItemType Directory -Force "$HOME\\.codex\\skills\\prompt-optimizer\\references" | Out-Null
New-Item -ItemType Directory -Force "$HOME\\.codex\\skills\\prompt-optimizer\\agents" | Out-Null
Copy-Item .\\SKILL.md "$HOME\\.codex\\skills\\prompt-optimizer\\SKILL.md" -Force
Copy-Item .\\references\\examples.md "$HOME\\.codex\\skills\\prompt-optimizer\\references\\examples.md" -Force
Copy-Item .\\agents\\openai.yaml "$HOME\\.codex\\skills\\prompt-optimizer\\agents\\openai.yaml" -Force
```

## 它做什么

### 提问前：从执行层提升到诊断层

当用户直接跳到方案层、缺少事实描述或成功标准时，skill 会帮助：

1. 识别隐藏前提
2. 补全三要素：现象 / 成功标准 / 原因判断
3. 判断更适合“一次给出”还是“分步执行”
4. 推荐合适的追问方式
5. 组装成可直接使用的优化提示词

### 拿到回答后：把“看起来对”拆开检查

当用户准备直接采纳 AI 回答时，skill 会帮助：

1. 扫描笼统词、结论跳跃、隐含前提、反常现象
2. 生成可复制的追问清单
3. 提醒用户审查 AI 回答依赖的假设

### 反复修 bug 仍未解决

当用户连续多轮修同一个 bug 仍失败时，skill 会把问题从“继续改代码”拉回“重新诊断根因”。

## Codex 适配点

- 在 **Plan mode** 且工具可用时，优先使用 `request_user_input`
- 在 **Default mode** 或工具不可用时，改用简短文字问题，不阻塞执行
- 说明文案与安装路径使用 Codex 环境约定

## 文件结构

```text
prompt-optimizer/
├── SKILL.md
├── agents/
│   └── openai.yaml
└── references/
    └── examples.md
```

## 参考

- 主说明：`./SKILL.md`
- 示例：`./references/examples.md`
