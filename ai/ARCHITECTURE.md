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

4. **双轨演进与严格解耦 (Dual-Track & Decoupling)**：
   * **分阶段工程 (`phases/S{N}-{short_name}/`)**：每个阶段代码独立自包含，实现特定里程碑目标，便于教学解构与回归对比。
   * **持续演进主工程 (`continuous/`)**：集成稳定成果的最终完整产品态。
   * **PCMP 上下文协议解耦**：管理协议仅位于 `ai/` 与 `PROJECT_CONTEXT*.md`，产品代码纯粹通用，无协议侵入。

5. **阶段追踪矩阵与 4+1 视图规范 (`docs/S{N}-{short_name}/`)**：
   * 每个阶段必须配备 `requirements_traceability.md`、`4_plus_1_view.md` 和 `sequence_diagrams.md`，实现从用户需求到函数级代码的全链路追踪。

---

## 2. 技术栈选型

| 层次 / 组件 | 选型 | 说明 |
| :--- | :--- | :--- |
| **开发语言** | Python 3.10+ (建议 3.11+) | 兼具现代类型标注 (Type Annotations) 与生态兼容性 |
| **包与依赖管理** | `pyproject.toml` (支持 Hatchling / Flit / uv / pip) | 现代化标准打包规范 |
| **LLM 接入层** | LiteLLM / 原生 API SDK | 统一适配 OpenAI, Anthropic, Gemini, DeepSeek 及本地 Ollama |
| **执行环境** | Subprocess (Local) / Docker / Podman (Sandbox) | 支持无隔离快速调试与强隔离安全运行 |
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
                      ├── Model Client (LiteLLM / Multi-vendor)
                      └── Environment Adapter (Local / Docker)
                             │
                             ▼
                     [Stateless Execution]
                      └── stdout / stderr / exit_code
```

### 3.1 核心组件定义
1. **`models/` (模型通信层)**：
   * 负责与各大模型 Provider 通信；
   * 提供统一的 `query(messages, system_prompt)` 接口；
   * 内置 Token 消耗与成本计量（Cost Tracker）。

2. **`environments/` (环境执行层)**：
   * 抽象环境基类 `Environment`，提供统一的 `execute(command, timeout)` 接口；
   * `LocalEnvironment`：利用 Python `subprocess.run` 执行本地系统命令；
   * `DockerEnvironment`：利用 Docker SDK 或 CLI 在隔离容器内执行 `docker exec`。

3. **`agents/` (智能体控制回路)**：
   * 维护会话历史 `messages`；
   * 驱动 `step()` 循环：构造 Prompt ➔ 调用 Model ➔ 提取 Action ➔ 调用 Environment ➔ 追加 Observation ➔ 检查终止条件（如 `SUBMIT` / 达到最大步数）。

4. **`run/` (入口与批量任务运行器)**：
   * 提供交互式 CLI (CLI Runner) 与自动化脚本入口；
   * 支持加载单任务或批量 SWE-bench 任务集。

5. **`eval/` (评测与轨迹分析)**：
   * 评估 Agent 生成的 git diff patch；
   * 输出 SWE-bench 格式的 predictions 与评估报告。

---

## 4. 核心工作流与数据流 (Data Flow)

```text
+-------------------------------------------------------------+
|                      Agent Step Loop                        |
|                                                             |
|  1. Messages State                                          |
|     [System Prompt, User Task, Step 1... Step N]            |
|          │                                                  |
|          ▼                                                  |
|  2. Model Generation (Model.query)                          |
|     Output: Thought + Command (````bash ... ````)           |
|          │                                                  |
|          ▼                                                  |
|  3. Action Parsing & Execution (Env.execute)                |
|     Executes command via stateless subprocess               |
|          │                                                  |
|          ▼                                                  |
|  4. Observation & History Append                            |
|     Append stdout/stderr to Messages                        |
|          │                                                  |
|          ▼                                                  |
|  5. Termination Check                                       |
|     If `COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT` -> Break     |
+-------------------------------------------------------------+
```

---

## 5. 项目代码目录规划 (Dual-Track Layout)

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
│   ├── S1-minimal-core/
│   │   ├── requirements_traceability.md
│   │   ├── 4_plus_1_view.md
│   │   └── sequence_diagrams.md
│   └── S2-environments/...
├── phases/                     # 分阶段自包含工程
│   ├── S1-minimal-core/
│   ├── S2-environments/
│   ├── S3-models-tools/
│   └── S4-swebench-eval/
├── continuous/                 # 持续演进主工程 (S)
│   ├── pyproject.toml
│   ├── src/
│   └── tests/
└── mini-swe-agent/             # 上游参考源码库 (只读隔离, .gitignore)
```
