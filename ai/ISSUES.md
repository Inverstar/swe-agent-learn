# 已知问题与技术风险追踪 (ISSUES.md)

本文档跟踪项目开发过程中发现的技术缺陷、平台兼容性问题与潜在架构风险。

| Issue ID | 状态 | 标题 / 描述 | 严重度 | 影响范围 | 规避措施 / 解决建议 | 关联组件 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **ISSUE-001** | Open | **Windows 平台原生 Subprocess 执行差异**：部分 Linux 常用 Bash 工具 (如 `sed`, `awk`, `grep`) 在 Windows 宿主下无法原生支持。 | Medium | LocalEnvironment (Windows) | 在 Windows 宿主上建议通过 WSL2、Git Bash、Docker 或 PowerShell 进行环境适配，后续在 `LocalEnvironment` 中实现平台适配层。 | `environments/local` |
| **ISSUE-002** | Open | **多阶段独立包的共享依赖版本漂移风险**：各个 `phases/S{N}` 拥有独立 `pyproject.toml`，可能存在核心依赖版本不一致。 | Low | Phases 目录规范 | 制定统一的推荐依赖版本范围，并在 Phase S1 及主工程中明确锁定标准依赖。 | `phases/*` |

---

## 登记与处理规范
1. 发现新缺陷或技术阻碍时，立即在本表追加一行登记；
2. 修复后将状态更新为 `Resolved` 并注明对应的 Session 或 Commit；
3. 严重度分为 `Critical`（阻塞核心流程）、`High`（功能严重受损）、`Medium`（有规避手段）、`Low`（轻微或样式/文档问题）。
