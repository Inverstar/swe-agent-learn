# Phase S1: Minimal Core SWE Agent (S1_minimal_core)

`S1_minimal_core/` 是本项目演进路线中的第 1 阶段（Phase S1），实现了一个最简可运行的自主软件工程智能体（Minimal Core Agent）。

## 核心特性
* **轻量控制回路**：~100 行 Python 极简单步循环；
* **无状态执行**：利用 `subprocess.run` 独立无状态执行 Bash 指令；
* **双模式支持**：提供确定性 `MockModel`（零依赖测试）与通用 `LiteLLMModel`；
* **端到端 CLI**：支持直接运行与 Trajectory 轨迹保存。

## 运行与测试
```bash
# 运行单元测试
python -m pytest S1_minimal_core/tests -v

# 运行 Mock 演示
python S1_minimal_core/swe_agent/runner.py -t "Test fix issue in S1" -m mock -o S1_minimal_core/trajectory_demo.json
```
