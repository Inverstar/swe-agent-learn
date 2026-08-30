# 主线演进主工程 (Mainline Continuous Integration - S)

本项目根目录 `S/` 对应 PCMP 协议中双轨工程架构的**持续演进主工程 (S)**。

---

## 1. 定位与职责
* `S/` 是系统的最终产品形态仓库，汇聚各演进阶段（`S1_minimal_core/`, `S2_environments/`, ...）验证通过的稳定核心能力。
* 包含完整的模块化 CLI、Python 库 API 以及端到端运行套件。

---

## 2. 严格合入权限与治理规则 (Governance Boundary)

> [!IMPORTANT]
> **合入禁令**：
> 1. **严禁 AI 私自合入**：AI 严禁在未经人类开发者明确指示的情况下，自行将各阶段（`S1_minimal_core/` ~ `Sx_*`）的任何代码或文档合入 `S/`；
> 2. **人工指令触发**：每一次从阶段工程向 `S/` 的合并与集成，必须由人类给出明确的合入指令；
> 3. **质量准入基线**：合入前必须保证目标阶段工程单元测试 100% 通过且对应的 `docs/S{x}_{阶段项目名称}/` 追踪矩阵文档完备。

---

## 3. 当前主线状态
* **状态**：Awaiting S1~Sx completion & explicit human merge command
* **最后同步**：初始化占位 (Phase S0/S1 Baseline)
