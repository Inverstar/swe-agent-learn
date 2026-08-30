# Phase S1: 4+1 架构视图说明书 (Minimal Core Agent)

本文档针对 Phase S1 (`S1_minimal_core`) 提供专属的 **4+1 架构视图说明**，清晰刻画本阶段最简可运行系统的架构设计。

---

## 1. 场景与用例视图 (Scenarios / Use Case View)

```mermaid
flowchart LR
    User["开发者 / CLI 用户"] --> UC1["执行单任务代码修复与探索"]
    User --> UC2["运行自动化测试与模拟测试"]
    
    subgraph S1 ["S1 Minimal System"]
        UC1 --> AgentLoop["极简 Agent 循环"]
        UC2 --> AgentLoop
    end
```

### 核心场景
* **场景一：极简终端交互**：用户在 CLI 传入任务，Agent 通过 LLM 产生 Bash 命令并在本地环境中单步执行，直至输出提交标志；
* **场景二：单元与集成测试**：通过 `MockModel` 预设动作序列，验证 Agent 循环与命令执行的确定性。

---

## 2. 逻辑视图 (Logical View)

```mermaid
classDiagram
    class Agent {
        +Model model
        +Environment env
        +list messages
        +run(task) dict
        +step() list
        +query() dict
        +execute_actions(message) list
    }

    class Environment {
        <<interface>>
        +execute(action, cwd, timeout) dict
    }

    class LocalEnvironment {
        +execute(action, cwd, timeout) dict
        -_check_finished(output)
    }

    class Model {
        <<interface>>
        +query(messages) dict
    }

    class MockModel {
        +list responses
        +query(messages) dict
    }

    class LiteLLMModel {
        +str model_name
        +query(messages) dict
    }

    Agent o--> Model
    Agent o--> Environment
    Environment <|-- LocalEnvironment
    Model <|-- MockModel
    Model <|-- LiteLLMModel
```

---

## 3. 过程视图 (Process View)

```mermaid
flowchart TD
    Start(["Agent.run(task)"]) --> Init["初始化 System + User Prompt"]
    Init --> Loop{"循环未完成"}
    Loop --> Step["Agent.step()"]
    Step --> Query["Agent.query() -> Model.query(messages)"]
    Query --> Parse["parse_bash_action(model_output)"]
    Parse --> Execute["Env.execute(action) -> subprocess.run"]
    Execute --> CheckSubmit{"是否包含 SUBMIT 标志?"}
    CheckSubmit -- 是 --> ThrowSubmit["抛出 Submitted 异常 -> 提取 Patch -> 结束"]
    CheckSubmit -- 否 --> AppendObs["格式化 Observation 并追加至 messages"]
    AppendObs --> Loop
```

---

## 4. 开发视图 (Development View)

```text
S1_minimal_core/
├── pyproject.toml              # S1 独立打包配置 (基于 uv/pip)
├── README.md                   # S1 使用说明
├── swe_agent/
│   ├── __init__.py             # 导出核心组件
│   ├── exceptions.py           # Submitted, FormatError 等异常定义
│   ├── model.py                # BaseModel, MockModel 与 LiteLLM 接入
│   ├── environment.py          # LocalEnvironment (无状态 subprocess.run)
│   ├── agent.py                # Agent 核心循环 (~100 lines)
│   └── runner.py               # CLI 运行入口
└── tests/
    ├── __init__.py
    ├── test_agent.py           # Agent 核心逻辑与 Mock 闭环测试
    └── test_environment.py     # 本地进程执行与超时测试
```

---

## 5. 物理视图 (Physical View)

```text
+-----------------------------------------------------------------+
|                        Host Workstation                         |
|                                                                 |
|  +-----------------------------------------------------------+  |
|  | Python 3.10+ Runtime                                      |  |
|  | - S1_minimal_core.swe_agent.agent                         |  |
|  | - S1_minimal_core.swe_agent.model (Mock or LiteLLM / API)  |  |
|  +-----------------------------------------------------------+  |
|                            │                                    |
|                            ▼ (Subprocess Pipe)                  |
|  +-----------------------------------------------------------+  |
|  | OS Shell Subprocess (PowerShell / cmd / bash)             |  |
|  | - Stateless Command Runner (cwd, timeout)                 |  |
|  +-----------------------------------------------------------+  |
+-----------------------------------------------------------------+
```
