# 架构决策记录 (DECISIONS.md - ADR)

本文档记录本项目中涉及架构设计、核心依赖、执行模型与规范约定的关键技术决策。

---

## DEC-001 — 采纳 PCMP 上下文协议与双轨阶段演进工程架构
* **日期**: 2026-08-30
* **状态**: Accepted
* **背景 (Context)**:
  本项目既是一个从零复刻、深度学习 SWE-agent 体系的学习工程，也是一个需要由多轮 AI 与人类协同开发的系统。传统 AI 协作往往面临上下文膨胀、跨会话遗忘、需求与代码脱节等痛点；同时，单体演进模式难以直观回溯各阶段架构演进历史。
* **决策 (Decision)**:
  1. 全面采纳 `PROJECT_CONTEXT_ZH.md` 定义的 PCMP (项目上下文管理协议)；
  2. 采用双轨工程架构：分阶段工程 `phases/S{N}-{short_name}/` (独立自包含) + 持续演进主工程 `continuous/` (综合集成)；
  3. 各阶段强制建立专属追踪文档 `docs/S{N}-{short_name}/requirements_traceability.md`、`4_plus_1_view.md` 和 `sequence_diagrams.md`。
* **理由 (Reason)**:
  PCMP 提供了明确的状态快照与任务驱动机制，双轨架构使得各个演进阶段（最小核心 ➔ 环境隔离 ➔ 模型层 ➔ 评测套件）边界清晰、代码独立可测且教学回溯价值极高。
* **备选方案 (Alternatives)**:
  * *单一主干演进*：所有代码直接写在根目录或单个包中，导致阶段性演进细节被后续提交覆盖，难以对比阶段差异。
  * *仅依赖 Git Commit 历史*：AI 难以高效结构化提取各阶段的设计思路与追踪关系。
* **影响 (Consequences)**:
  * **正面收益**：每次 AI 接管无需通读全量源码或历史；阶段代码独立可测试；全链路需求追踪清晰。
  * **代价与约束**：每个阶段需额外维护对应的 `docs/S{N}/` 追踪矩阵文档与独立的阶段目录。

---

## DEC-002 — 基于独立无状态 Subprocess/Docker 执行的极简 Agent 控制流选型
* **日期**: 2026-08-30
* **状态**: Accepted
* **背景 (Context)**:
  初代 SWE-agent 及部分传统 Agent 架构通常维护一个常驻交互式 Shell 会话 (如 pexpect/pty)，并通过自定义复杂工具集（文件查看、搜索、替换等专用 Tool Calling 接口）与环境交互。在实际运行中，交互式 Shell 极易发生进程挂起、管道阻塞、缓冲区死锁与状态漂移，且强依赖模型对特定 Tool Schema 的适配。
* **决策 (Decision)**:
  1. 采用 `mini-swe-agent` 所验证的**无状态独立子进程执行 (Stateless Subprocess)** 范式，每次命令独立由 `subprocess.run` 或 `docker exec` 执行；
  2. 采用 **Bash-First** 纯终端策略，不设计冗余自定义工具接口，直接利用现代 LLM 本身的 Linux Shell 操作与脚本编写能力；
  3. 采用**线性消息流**，消息历史即为 Agent Trajectory。
* **理由 (Reason)**:
  * 独立无状态执行具有天然的健壮性与并发安全性，极易无缝迁移到 Docker/Podman 等沙箱；
  * Bash-First 使得 Agent 能够适配任意 LLM（无需依赖 Function Calling 支持），大幅降低系统复杂度。
* **备选方案 (Alternatives)**:
  * *Pty/交互式常驻 Shell*：状态保持能力强，但异常恢复极其复杂，易造成死锁。
  * *大型 Tool 插件框架 (LangChain/AutoGPT 风格)*：抽象层过厚，失去轻量化与透明可控性。
* **影响 (Consequences)**:
  * **正面收益**：核心 Agent 循环精简至约 100 行代码，鲁棒性与可移植性极强，支持所有模型与环境。
  * **代价与约束**：命令之间不保留 Shell 内存环境变量（如 `export FOO=bar` 需要在单行复合执行或显式写入配置文件）。
