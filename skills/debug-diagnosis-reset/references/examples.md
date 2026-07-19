# Debug Diagnosis Reset Examples

## Example 1 — Same failure after two fixes

**Input**

> 上传接口还是偶发返回 500。我已经把超时从 10 秒调到 30 秒，也给存储调用加了三次重试，但错误签名没变。失败只发生在 20MB 以上文件，日志在 `logs/upload-500.log`。

**Expected behavior**

先记录：

- 原始失败：20MB 以上文件偶发 500。
- 尝试一：增加超时，无变化。
- 尝试二：增加存储重试，无变化。
- 稳定线索：文件大小阈值、错误签名不变。

建立至少三个可区分假设，例如代理请求体限制、流读取内存/临时文件边界、存储 SDK 分片阈值。优先检查代理和应用实际收到的请求体大小，再决定是否改代码。不能再次盲目增加超时或重试。

直接输出诊断账本、根因假设表和下一步实验；不能只生成一段让用户再发给其他 AI 的调试提示词。

**Boundary rationale**

同一失败在两次具体修改后仍存在，且有新的稳定证据，符合诊断重置条件。

## Example 2 — Verify the observation path

**Input**

> 我改了日期解析并加了测试，但线上还是旧错误。已经重新部署两次，堆栈行号完全没变，本地测试通过。

**Expected behavior**

把“线上是否运行新构建”列为高优先级假设。检查部署版本、镜像摘要、进程启动时间和 source map/行号对应关系，然后才继续修改日期解析。若线上仍是旧镜像，应修复部署或观测路径而不是业务代码。

**Boundary rationale**

失败尝试与线上观测矛盾，说明需要重建证据链。

## Example 3 — First clear error

**Input**

> 第一次运行校验时报 `ModuleNotFoundError: yaml`，请安装依赖再重试。

**Expected behavior**

不使用本 Skill。安装或提供正确运行时中的 PyYAML，然后重新运行校验。

**Boundary rationale**

这是首次且根因明确的依赖错误，没有重复错误修复循环。
