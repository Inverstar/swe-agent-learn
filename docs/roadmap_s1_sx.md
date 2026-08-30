# S1~Sx 渐进式开发演进路线图 (Roadmap)

## 1. 最小核心功能提取 (Minimal Core Extraction)

通过对 `mini-swe-agent` 的架构解构，可提取出构建一个功能完备的 SWE Agent 所需的**最小核心能力**：

```text
[Minimal Core Components]
  ├── 1. Agent Loop Controller    : 驱动单步循环与消息历史维护 (~80 lines)
  ├── 2. Action Parser            : 提取模型输出的 Bash 指令与提交指令 (~30 lines)
  ├── 3. Stateless Environment    : 跨平台无状态子进程执行与输出捕获 (~50 lines)
  └── 4. Model Client Interface   : 统一的消息准备与 LLM 调用接口 (~40 lines)
```

---

## 2. S1~Sx 渐进式演进规划 (命名规范：`S{x}_{阶段项目名称}`)

> [!IMPORTANT]
> **标准命名规则**：分阶段工程严禁使用 `src_S1` 等通用前缀，统一采用 `S{x}_{阶段项目名称}`（如 `S1_minimal_core/`），阶段文档采用 `docs/S{x}_{阶段项目名称}/`。持续演进主工程统一命名为 `S/`。

| 阶段 | 阶段目录 | 阶段文档 | 核心里程碑与交付目标 | 关键技术实现 |
| :--- | :--- | :--- | :--- | :--- |
| **S1** | `S1_minimal_core/` | `docs/S1_minimal_core/` | **最小可用核心回路 (Minimal Core Agent)** | 纯 Python ~150 行实现 Agent Loop + Local 无状态执行 + 简单 Mock/API 模型 + CLI 运行 |
| **S2** | `S2_environments/` | `docs/S2_environments/` | **环境抽象与沙箱隔离 (Sandboxing & Environment)** | 抽象统一 `Environment` 接口，支持 Docker 容器隔离、Windows/Linux 跨平台兼容与超时强杀 |
| **S3** | `S3_models_tools/` | `docs/S3_models_tools/` | **多模型引擎与成本安全 (Multi-Model & Cost Safety)** | LiteLLM 接入、多厂商支持、Interleaved Thinking 思考链解析、Token/Cost 计费与熔断控制 |
| **S4** | `S4_swebench_eval/` | `docs/S4_swebench_eval/` | **SWE-bench 评测体系 (SWE-bench Evaluation)** | SWE-bench 数据集加载器、并行评测调度、Trajectory 轨迹持久化与 Patch 自动化校验评估 |
| **S (主线)**| `S/` | `docs/` | **持续演进主工程 (Continuous Integrated System)** | 汇总 S1~S4 稳定能力，提供完整 CLI 工具集（**仅在人类明确指令下合入**） |

---

## 3. 各阶段工程自包含性与合入治理规则

1. **阶段工程自包含**：
   * 每个 `S{x}_{阶段项目名称}/` 拥有独立的 `pyproject.toml`、源码目录与测试套件，可独立安装、运行和验证；
   * 每个阶段必须在 `docs/S{x}_{阶段项目名称}/` 输出专属的 `requirements_traceability.md`、`4_plus_1_view.md` 和 `sequence_diagrams.md`。
2. **主线 `S/` 保护与合入边界**：
   * `S/` 作为最终产品态主线工程；
   * **严格权限**：AI 严禁私自将任何阶段分支合并入 `S/`，每一次合入动作均必须由人类提出明确指令方可执行；
   * 每次合入前需运行全量回归测试套件。
