# mini-swe-agent 4+1 架构视图分析说明书

本文档针对上游参考项目 `mini-swe-agent`（v2.0）进行系统级架构解构，采用业界经典的 **Kruchten 4+1 架构视图模型**（用例场景视图、逻辑视图、开发视图、过程视图、物理部署视图），全面刻画其核心机理与架构哲学。

---

## 1. 架构总览与设计哲学

`mini-swe-agent` 是由普林斯顿大学与斯坦福大学 SWE-bench 团队打造的**轻量级自主软件工程智能体**。其核心哲学为：
1. **100 行 Python 极简控制流**：抛弃过度抽象与庞大框架，聚焦大语言模型 (LLM) 本身的编码与推理能力；
2. **纯终端驱动 (Bash-First)**：以标准 Shell 命令作为唯一的交互载体，无需定制工具；
3. **无状态独立执行 (Stateless Subprocess)**：每次动作通过 `subprocess.run` 或 `docker exec` 独立执行，杜绝交互式 Shell 的挂起与状态漂移；
4. **线性历史 (Linear History)**：消息流即执行轨迹 (Trajectory)，模型看到的消息与历史记录严格 1:1 对齐。

```text
               +-----------------------------------+
               |    4+1 Architectural View Model   |
               +-----------------------------------+
                                 │
         ┌───────────────────────┼───────────────────────┐
         ▼                       ▼                       ▼
  [ 逻辑视图 Logical ]    [ 过程视图 Process ]    [ 开发视图 Development ]
  (类与组件、控制循环)      (独立进程、异常恢复)      (包结构、序列化规范)
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
               ┌─────────────────┴─────────────────┐
               ▼                                   ▼
      [ 物理视图 Physical ]              [ 场景/用例视图 Scenarios ]
     (本地宿主 / Docker 沙箱)              (Issue 解决 / 基准评测)
```

---

## 2. 用例与场景视图 (Scenarios / Use Case View)

用例视图从最终用户和自动化评测系统的视角描述系统的核心功能与交互场景。

```mermaid
flowchart TD
    User["软件工程师 / 研究员"] --> UC1["本地交互排障与代码修复"]
    User --> UC2["CLI 单任务自动化执行"]
    Bench["SWE-bench / ProgramBench 评测系统"] --> UC3["批量基准评测与打分"]
    Bench --> UC4["Trajectory 轨迹生成与微调数据集收集"]
    
    subgraph Core ["mini-swe-agent Core"]
        UC1 -.-> Exec["Agent 循环调度"]
        UC2 -.-> Exec
        UC3 -.-> Exec
        UC4 -.-> Exec
    end
```

### 核心用例描述
1. **UC-01: 单任务软件缺陷修复 (Single Task Resolution)**：
   * **输入**：Issue 描述文本、目标代码仓库路径、指定的模型名称；
   * **执行过程**：Agent 自主浏览仓库、复现缺陷、编写测试、修改源码、运行验证并提交最终结果；
   * **输出**：Git Patch 补丁、执行轨迹 JSON。
2. **UC-02: 批量 SWE-bench 评测 (Batch Benchmark Evaluation)**：
   * **输入**：包含上千个真实开源 GitHub Issue 的基准数据集；
   * **执行过程**：并行启动多个容器沙箱实例，调度 Agent 在各自独立环境中求解并捕获输出；
   * **输出**：SWE-bench 标准 Predictions 预测文件与通过率统计。

---

## 3. 逻辑视图 (Logical View)

逻辑视图展示系统的功能分解、核心模块划分以及类与接口之间的协作关系。

```mermaid
classDiagram
    class DefaultAgent {
        +AgentConfig config
        +Model model
        +Environment env
        +list[dict] messages
        +float cost
        +int n_calls
        +run(task) dict
        +step() list[dict]
        +query() dict
        +execute_actions(message) list[dict]
        +serialize() dict
        +save(path) dict
    }

    class Environment {
        <<interface>>
        +execute(action, cwd, timeout) dict
        +get_template_vars() dict
        +serialize() dict
    }

    class LocalEnvironment {
        +LocalEnvironmentConfig config
        +execute(action, cwd, timeout) dict
        -_check_finished(output)
    }

    class DockerEnvironment {
        +DockerEnvironmentConfig config
        +execute(action, cwd, timeout) dict
    }

    class Model {
        <<interface>>
        +query(messages) dict
        +format_message() dict
        +format_observation_messages(message, outputs) list[dict]
        +serialize() dict
    }

    class LitellmModel {
        +LitellmModelConfig config
        +query(messages) dict
        -_query(messages)
        -_calculate_cost(response)
        -_parse_actions(response)
    }

    DefaultAgent o--> Model : 委派模型调用
    DefaultAgent o--> Environment : 委派命令执行
    Environment <|-- LocalEnvironment
    Environment <|-- DockerEnvironment
    Model <|-- LitellmModel
```

### 核心组件职责
* **`DefaultAgent`**：核心调度中枢。维护消息历史列表，管理单步循环 (`step()`)，负责模板渲染、成本与步数熔断及异常捕获；
* **`Model` (模型层)**：屏蔽底层 API 差异（LiteLLM, OpenRouter, Portkey 等），统一格式化消息与解析终端动作 (`actions`)，并精确核算单次 Token/美元成本；
* **`Environment` (环境层)**：屏蔽宿主与沙箱差异，接收抽象 Action 字典（`{"command": "..."}`），执行命令并返回标准化的 `{"output": str, "returncode": int, "exception_info": str}` 结果；
* **`Template Engine` (Jinja2)**：渲染系统提示词（`system_template`）、任务描述（`instance_template`）与执行反馈（`observation_template`）。

---

## 4. 过程视图 (Process View)

过程视图描述系统的动态并发、控制流、执行生命周期及异常处理机制。

```mermaid
flowchart TD
    Start(["开始 run(task)"]) --> Init["初始化 messages: System Prompt + Task Prompt"]
    Init --> StepStart{"检查限制: 步数 / 成本 / 时间"}
    
    StepStart -- 超限 --> LimitExit["抛出 LimitsExceeded -> 写入 exit 消息 -> 结束"]
    StepStart -- 正常 --> Query["Model.query: 请求 LLM 推理"]
    
    Query --> ParseAction["解析终端命令 Action"]
    ParseAction -- 格式错误 --> FmtError["捕获 FormatError -> 追加错误反馈 -> 继续循环"]
    
    ParseAction -- 成功 --> ExecuteEnv["Env.execute: 独立 Subprocess 执行命令"]
    ExecuteEnv --> CheckSubmitted{"命令是否输出 SUBMIT 指令?"}
    
    CheckSubmitted -- 是 --> SubmittedExit["抛出 Submitted 异常 -> 提取 Submission Patch -> 结束"]
    CheckSubmitted -- 否 --> AppendObs["追加 Observation 到 messages"]
    
    AppendObs --> SaveCheck["自动持久化 Trajectory"]
    SaveCheck --> StepStart
```

### 关键过程机制
1. **单向无回溯执行环**：
   * `query()` ➔ 增加模型调用计数与计费 ➔ 获得包含 `command` 的消息；
   * `execute_actions()` ➔ 在无状态进程中执行命令 ➔ 渲染 `observation` 并追加回 `messages`。
2. **异常与中断流驱动**：
   * 采用 Python 异常机制作为控制流转移工具：
     * `Submitted`：当命令输出 `COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT` 时触发，优雅结束任务并打包结果；
     * `FormatError`：模型输出未包含有效代码块或格式损坏时触发，将错误作为观察反馈给模型供其自纠；
     * `LimitsExceeded` / `TimeExceeded`：步数、耗资或墙上时钟超时熔断退出。
3. **进程组强杀 (Process Group Killing)**：
   * 在 POSIX 系统上，本地执行使用 `start_new_session=True`，超时时使用 `os.killpg` 强杀整个进程组，确保无孤儿进程残留。

---

## 5. 开发与实现视图 (Development View)

开发视图描述源码组织结构、模块分层与依赖依赖约束。

```text
minisweagent/
├── agents/             # Agent 控制回路实现
│   ├── default.py      # 默认核心 Agent 类 (DefaultAgent, AgentConfig)
│   └── interactive.py  # 支持人工介入的交互式 Agent
├── environments/       # 环境适配器
│   ├── local.py        # 本地 Subprocess 执行环境
│   ├── docker.py       # Docker 容器隔离环境
│   └── singularity.py  # Singularity/Apptainer HPC 环境
├── models/             # 模型接入层
│   ├── litellm_model.py# LiteLLM 统一网关适配器
│   ├── openrouter_model.py # OpenRouter API 适配器
│   └── utils/          # 动作解析 (actions_text / actions_toolcall)
├── config/             # YAML 配置文件与 Prompt 模板
│   ├── default.yaml    # 默认 System / Task / Observation 模板
│   └── benchmarks/     # 针对 SWE-bench / ProgramBench 的专用配置
├── run/                # 入口与 CLI 驱动
│   ├── hello_world.py  # 最简 Python 入口
│   ├── mini.py         # 主 CLI 入口
│   └── benchmarks/     # 批量评测套件
└── utils/              # 辅助工具 (log, serialize)
```

### 模块依赖分层规则
1. **无循环依赖**：`agents` 依赖 `models` 与 `environments` 接口；`run` 依赖全部子模块；
2. **纯数据序列化**：所有核心类均实现统一的 `serialize()` 方法，输出纯 JSON 兼容字典；
3. **轻量强约束**：通过 Pydantic `BaseModel` 校验配置类型。

---

## 6. 物理与部署视图 (Physical View)

物理视图描述软硬件基础设施分配、网络拓扑与容器沙箱部署方式。

```text
+-------------------------------------------------------------------------+
|                              Host Machine                               |
|                                                                         |
|  +-------------------------------------+    HTTPS API Calls             |
|  | Python Runtime (mini-swe-agent)     | ─────────────────────> [LLM]   |
|  | - DefaultAgent Loop                 |                        (Cloud) |
|  | - LiteLLM Client                    |                                |
|  +-------------------------------------+                                |
|                     │                                                   |
|        ┌────────────┴────────────┐                                      |
|        │ (Local Execution)       │ (Sandbox Execution)                  |
|        ▼                         ▼                                      |
|  +────────────────---+     +─────────────────────────────────────────+  |
|  | Local Subprocess  |     | Docker Daemon                           |  |
|  | - Shell: /bin/bash|     |   +----------------------------------+  |  |
|  | - CWD: Repo Path  |     |   | Target Container (e.g. Ubuntu)   |  |  |
|  +────────────────---+     |   | - Isolated Filesystem & Network  |  |  |
|                            |   | - Pre-installed Dependencies     |  |  |
|                            |   | - docker exec Command Runner     |  |  |
|                            |   +----------------------------------+  |  |
|                            +─────────────────────────────────────────+  |
+-------------------------------------------------------------------------+
```

### 部署模式特性
1. **Local Mode (本地调试模式)**：
   * **适用**：轻量级排障、演示与无破坏性代码分析；
   * **通信**：操作系统级进程通信管道 (`PIPE`)。
2. **Container Sandbox Mode (容器隔离模式)**：
   * **适用**：大规模 SWE-bench 评测、不受信任的任意命令执行；
   * **通信**：Docker Engine REST API 或 `docker exec` CLI 子进程。
