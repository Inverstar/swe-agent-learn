# 高阶路线图与里程碑规划 (PLAN.md)

## 1. 当前阶段概览
* **当前活跃阶段**：Phase S0 ➔ Phase S1
* **当前里程碑目标**：建立上下文基础设施，启动 Phase S1 (极简 SWE Agent 核心回路) 的架构设计与自包含实现。

---

## 2. 里程碑规划 (Milestones)

```text
Phase S0 (Done)          Phase S1                 Phase S2                 Phase S3                 Phase S4                 Continuous (S)
[PCMP & Baseline] ──> [Minimal Core Agent] ──> [Environment Sandbox] ──> [Models & Tools] ──> [SWE-bench Eval] ──> [Integrated Framework]
```

### Phase S0: Context & Governance Baseline (上下文与治理基线) - [DONE]
* [x] 确立 `PROJECT_CONTEXT_ZH.md` / `PROJECT_CONTEXT.md` 规范
* [x] 隔离 `mini-swe-agent` 上游参考库
* [x] 初始化 `ai/` 完整上下文体系并评估当前状态
* [x] 沉淀初始化架构决策 (ADR)

### Phase S1: Minimal Core Agent (极简核心回路) - [UPCOMING]
* [ ] 编写阶段规范文档：`docs/S1-minimal-core/requirements_traceability.md`、`4_plus_1_view.md`、`sequence_diagrams.md`
* [ ] 搭建 `phases/S1-minimal-core/` 独立工程结构 (`pyproject.toml`, `src/`, `tests/`)
* [ ] 实现极简 Agent Loop (单 Prompt + 终端命令解析 + 单步循环 + 终止判断)
* [ ] 实现本地 Subprocess 运行器与 Hello World 端到端运行示例
* [ ] 编写核心单元测试并验证可运行性

### Phase S2: Environment Abstraction & Sandboxing (环境抽象与沙箱隔离)
* [ ] 编写 `docs/S2-environments/` 追踪矩阵与架构图
* [ ] 抽象统一环境接口 `Environment` (execute, upload, download, close)
* [ ] 实现 `LocalEnvironment` (支持超时控制、工作目录管理与信号捕获)
* [ ] 实现 `DockerEnvironment` (容器生命周期管理、`docker exec` 隔离执行)
* [ ] 编写跨环境隔离一致性测试

### Phase S3: Multi-Model Adapters & Advanced Tooling (多模型适配与扩展)
* [ ] 编写 `docs/S3-models-tools/` 追踪矩阵与架构图
* [ ] 接入统一模型调用网关 (LiteLLM / 多厂商 API 适配：Claude, GPT, Gemini, DeepSeek, Ollama)
* [ ] 实现 Token 统计、成本计算与上下文窗口自动截断防护
* [ ] 支持结构化输出与思考链 (Interleaved Thinking) 提取

### Phase S4: SWE-bench Evaluation Harness (SWE-bench 评测与轨迹分析)
* [ ] 编写 `docs/S4-swebench-eval/` 追踪矩阵与架构图
* [ ] 接入 SWE-bench / ProgramBench 数据集解析
* [ ] 实现批量评测执行调度器与 Trajectory (轨迹) 录制保存
* [ ] 实现 Patch 生成器与自动化打分统计

### Continuous S: Integrated Product (持续演进主工程集成)
* [ ] 将 S1~S4 验证通过的稳定模块合入 `continuous/`
* [ ] 提供完整的 CLI 命令行工具 (如 `swe-agent-learn run`, `eval`)
* [ ] 输出最终学习总结与架构解构报告

---

## 3. 近期即时计划 (Next Steps)
1. 创建 `docs/S1-minimal-core/requirements_traceability.md`；
2. 完成 S1 阶段的 4+1 架构视图与核心时序图；
3. 初始化 `phases/S1-minimal-core/` 源码骨架与测试框架。
