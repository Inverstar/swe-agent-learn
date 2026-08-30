# Phase S1: 需求-功能-代码方法追踪矩阵说明书 (Requirements Traceability Matrix)

本文档建立 Phase S1 (`S1_minimal_core`) 从**用户需求**到**系统功能**，再到**具体代码落地实现**的全链路映射关系。

---

## 1. 追踪矩阵表 (Traceability Matrix)

| 需求 ID | 用户需求描述 | 对应功能模块 (Feature) | 物理代码落地文件 | 核心类 / 函数 / 方法 | 验收测试用例 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **REQ-S1-01** | 能够接收用户任务描述并初始化交互上下文 | 上下文与 Prompt 初始化 | `S1_minimal_core/swe_agent/agent.py` | `Agent.__init__`, `Agent.run(task)` | `tests/test_agent.py::test_agent_initialization` |
| **REQ-S1-02** | 能够驱动单步「思考-行动-观察」循环 | 核心 Agent 控制回路 | `S1_minimal_core/swe_agent/agent.py` | `Agent.step()`, `Agent.query()`, `Agent.execute_actions()` | `tests/test_agent.py::test_agent_single_step_loop` |
| **REQ-S1-03** | 能够从模型文本输出中精准提取 Bash 动作 | 动作与代码块解析器 | `S1_minimal_core/swe_agent/agent.py` | `parse_bash_action(content)` | `tests/test_agent.py::test_action_parser` |
| **REQ-S1-04** | 能够在无状态子进程中执行命令并捕获标准输出与错误 | 本地无状态执行器 | `S1_minimal_core/swe_agent/environment.py` | `LocalEnvironment.execute(action)` | `tests/test_environment.py::test_local_command_execution` |
| **REQ-S1-05** | 能够识别提交信号并优雅终止任务输出 Patch | 任务完成与提交机制 | `S1_minimal_core/swe_agent/environment.py` | `LocalEnvironment._check_finished(output)` | `tests/test_agent.py::test_agent_task_submission` |
| **REQ-S1-06** | 具备模型抽象，支持模拟调用与真实 LLM 调用 | 模型通信适配器 | `S1_minimal_core/swe_agent/model.py` | `BaseModel`, `MockModel`, `LiteLLMModel` | `tests/test_agent.py::test_mock_model_interaction` |
| **REQ-S1-07** | 能够通过 CLI 命令行单命令运行 Agent | CLI 端到端执行入口 | `S1_minimal_core/swe_agent/runner.py` | `main(task, model_name)` | `tests/test_agent.py::test_runner_e2e` |

---

## 2. 需求覆盖度评估
* **总需求项**：7 项
* **覆盖率**：100% 映射到 `S1_minimal_core/` 源码与 `tests/` 测试用例
* **依赖关系**：REQ-S1-01 ~ REQ-S1-05 为 S1 最小闭环依赖，REQ-S1-06~07 为交互与测试支撑。
