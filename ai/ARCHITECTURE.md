# 系统架构与模块设计 (ARCHITECTURE.md)

## 1. 核心架构设计原则

1. **极简控制循环 (Minimal Agent Loop)**：
   * 采用「LLM 提示 ➔ 解析终端指令 ➔ 独立子进程执行 ➔ 结果追加回上下文」的单向线性循环。
   * 去除复杂的多工具调度框架，以通用 Bash/Shell 为唯一操作介面。

2. **独立无状态执行 (Independent Stateless Subprocess)**：
   * 摒弃常驻交互式 Shell 会话，每次命令调用均采用独立的 `subprocess.run` 或 `docker exec` 执行。
   * 彻底避免 Shell 状态漂移、子进程悬挂或挂起死锁等常见痛点，极大提升在沙箱/并发评测时的鲁棒性。

3. **消息流即轨迹 (Linear Messages as Trajectory)**：
   * 运行时消息列表直接反映 Agent 的执行轨迹，调试、回放与模型微调（FT/RL）数据提取零转换损耗。

4. **双轨演进与严格治理 (Dual-Track & Governance)**：
   * **分阶段工程 (`S{x}_{阶段项目名称}/`)**：每个阶段代码独立自包含（`S1_minimal_core/`, `S2_environments/`, ...），实现特定里程碑目标，便于教学解构与回归对比。**严禁使用 `src_S1` 形式**。
   * **持续演进主工程 (`S/`)**：集成稳定成果的最终完整产品态。**严格权限**：仅在人类明确指令下方可合入。
   * **参考库只读性 (`mini-swe-agent/`)**：保持纯只读，分析成果归档于 `docs/mini-swe-agent/`。
   * **PCMP 上下文协议解耦**：管理协议仅位于 `ai/` 与 `PROJECT_CONTEXT*.md`，产品代码纯粹通用。

5. **阶段追踪矩阵与 4+1 视图规范 (`docs/S{x}_{阶段项目名称}/`)**：
   * 每个阶段必须配备 `requirements_traceability.md`、`4_plus_1_view.md` 和 `sequence_diagrams.md`，实现从用户需求到函数级代码的全链路追踪。

---

## 2. 技术栈选型

| 层次 / 组件 | 选型 | 说明 |
| :--- | :--- | :--- |
| **开发语言** | Python 3.10+ (建议 3.11/3.14) | 兼具现代类型标注 (Type Annotations) 与生态兼容性 |
| **包与依赖管理** | `pyproject.toml` (支持 Hatchling / uv / pip) | 现代化标准打包规范 |
| **LLM 接入层** | LiteLLM / 抽象 Model API | 统一适配 OpenAI, Anthropic, Gemini, DeepSeek 及本地 Ollama |
| **执行环境** | Subprocess (Local) / Docker (Sandbox) | 支持无隔离快速调试与强隔离安全运行 |
| **测试框架** | `pytest` + `pytest-cov` | 严密保证单元测试覆盖率与行为一致性 |
| **评测基准** | SWE-bench (Bash Only / Lite / Verified) | 衡量自主代码修复能力的行业标准 |

---

## 3. 核心模块与职责划分

```text
[User / CLI Task] ──> [Runner / Main Entry]
                             │
                             ▼
                     [Agent Core Loop]
                      ├── Prompt Engine (System / Task Prompts)
                      ├── Model Client (Mock / LiteLLM)
                      └── Environment Adapter (Local / Docker)
                             │
                             ▼
                     [Stateless Execution]
                      └── stdout / stderr / returncode
```

### 3.1 核心组件定义
1. **`swe_agent.model` (模型通信层)**：
   * 抽象基类 `BaseModel`，支持 `MockModel` 与 `LiteLLMModel`；
   * 提供统一的 `query(messages)` 接口并核算成本。

2. **`swe_agent.environment` (环境执行层)**：
   * `LocalEnvironment`：利用 Python `subprocess.run` 执行本地系统命令；
   * 内置 `_check_finished` 捕获 `COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT` 提交信号。

3. **`swe_agent.agent` (智能体控制回路)**：
   * 维护会话历史 `messages`；
   * 驱动 `step()` 循环：构造 Prompt ➔ 调用 Model ➔ 提取 Action ➔ 调用 Environment ➔ 追加 Observation ➔ 检查终止条件。

4. **`swe_agent.runner` (CLI 入口)**：
   * 提供交互式 CLI (CLI Runner) 与自动化脚本入口。

---

## 4. 项目代码目录规划 (Dual-Track Layout)

```text
swe-agent-learn/
├── PROJECT_CONTEXT.md          # PCMP 协议规范 (English)
├── PROJECT_CONTEXT_ZH.md       # PCMP 协议规范 (中文)
├── ai/                         # 上下文管理体系
│   ├── PROJECT.md
│   ├── ARCHITECTURE.md
│   ├── STATE.md
│   ├── TASK.md
│   ├── PLAN.md
│   ├── DECISIONS.md
│   ├── ISSUES.md
│   ├── sessions/
│   └── proposals/
├── docs/                       # 阶段追踪矩阵与架构图
│   ├── mini-swe-agent/         # 上游参考库深度剖析 (4+1 视图与时序图)
│   ├── S1_minimal_core/        # Phase S1 专属设计文档
│   ├── S2_environments/...     # 后续阶段专属设计文档
│   └── roadmap_s1_sx.md        # S1~Sx 演进路线图
├── S1_minimal_core/            # Phase S1: 最小可用核心工程 (严禁用 src_S1)
├── S2_environments/            # Phase S2: 沙箱隔离与环境抽象
├── S3_models_tools/            # Phase S3: 多模型引擎与成本安全
├── S4_swebench_eval/           # Phase S4: SWE-bench 评测套件
├── S/                          # 持续演进主工程 (S) - 仅在明确指令下合入
└── mini-swe-agent/             # 上游参考源码库 (纯只读隔离, .gitignore)
```
