# Phase S1: Minimal Core SWE Agent (S1_minimal_core)

`S1_minimal_core/` 是本项目演进路线中的第 1 阶段（Phase S1），实现了一个最简可运行的自主软件工程智能体（Minimal Core Agent）。

---

## 核心特性
* **轻量控制回路**：~100 行 Python 极简单步循环；
* **无状态执行**：利用 `subprocess.run` 独立无状态执行 Bash 指令；
* **双模式模型支持**：提供确定性 `MockModel`（零依赖测试）与通用 `LiteLLMModel`（支持任意大模型）；
* **原生对话交互模式**：支持交互式对话终端，直接输入任务循环交互与执行；
* **轨迹自动持久化**：自动输出符合 `mini-swe-agent-1.1` 规范的 Trajectory JSON。

---

## 运行与测试

### 1. 启动交互式对话模式 (推荐)
直接运行脚本即可进入友好对话交互模式（无需任何命令行参数）：
```bash
python S1_minimal_core/swe_agent/runner.py
```
> 系统将以交互对话方式引导您选择模型（如 `mock`、`gpt-4o-mini`、`deepseek/deepseek-chat` 等）并循环接收任务输入。

### 2. 运行单个 CLI 参数任务
```bash
python S1_minimal_core/swe_agent/runner.py -t "Fix bug in calculation module" -m mock
```

### 3. 运行单元测试
```bash
# 方式一：直接运行测试脚本
python S1_minimal_core/tests/test_agent.py
python S1_minimal_core/tests/test_environment.py

# 方式二：使用 pytest 运行全量测试
python -m pytest S1_minimal_core/tests -v
```
