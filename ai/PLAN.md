# 高阶路线图与里程碑规划 (PLAN.md)

## 1. 当前阶段概览
* **当前活跃阶段**：Phase S1 ➔ Phase S2
* **当前里程碑目标**：Phase S1 (`S1_minimal_core`) 已经完成规范化命名与全量测试验证，准备开展 Phase S2 (`S2_environments`) 阶段。

---

## 2. 里程碑规划 (Milestones)

```text
Phase S0 (Done)          Phase S1 (Done)            Phase S2                 Phase S3                 Phase S4                 Continuous (S)
[PCMP & Baseline] ──> [S1_minimal_core] ──> [S2_environments] ──> [S3_models_tools] ──> [S4_swebench_eval] ──> [Mainline S Integration]
```

### Phase S0: Context & Governance Baseline (上下文与治理基线) - [DONE]
* [x] 确立 `PROJECT_CONTEXT_ZH.md` / `PROJECT_CONTEXT.md` 规范与主线合入红线
* [x] 隔离 `mini-swe-agent` 上游参考库 (只读)
* [x] 初始化 `ai/` 完整上下文体系
* [x] 沉淀初始化架构决策 (DEC-001 ~ DEC-004)

### Phase S1: Minimal Core Agent (`S1_minimal_core/`) - [DONE]
* [x] 输出上游架构深度剖析文档：`docs/mini-swe-agent/4_plus_1_view.md`, `sequence_diagrams.md`, `architecture_analysis.md`
* [x] 制定演进路线图：`docs/roadmap_s1_sx.md`
* [x] 编写 S1 阶段设计文档：`docs/S1_minimal_core/requirements_traceability.md`, `4_plus_1_view.md`, `sequence_diagrams.md`
* [x] 构建 `S1_minimal_core/` 极简核心工程并实现 Agent Loop、LocalEnvironment、Model 与 Runner
* [x] 建立 `S/` 主线工程占位与合入治理规则 (`S/README.md`)
* [x] 编写并 100% 通过 S1 单元测试套件 (`pytest S1_minimal_core/tests`)

### Phase S2: Environment Abstraction & Sandboxing (`S2_environments/`) - [UPCOMING]
* [ ] 编写 `docs/S2_environments/requirements_traceability.md`、`4_plus_1_view.md` 与 `sequence_diagrams.md`
* [ ] 搭建 `S2_environments/` 独立工程
* [ ] 抽象统一环境接口 `Environment` (execute, upload, download, close)
* [ ] 实现 `LocalEnvironment` (支持超时控制、工作目录管理与跨平台信号捕获)
* [ ] 实现 `DockerEnvironment` (容器生命周期管理、`docker exec` 隔离执行)
* [ ] 编写跨环境隔离一致性测试

### Phase S3: Multi-Model Adapters & Advanced Tooling (`S3_models_tools/`)
* [ ] 编写 `docs/S3_models_tools/` 追踪矩阵与架构图
* [ ] 搭建 `S3_models_tools/` 独立工程
* [ ] 接入统一模型调用网关 (LiteLLM / 多厂商 API 适配：Claude, GPT, Gemini, DeepSeek, Ollama)
* [ ] 实现 Token 统计、成本计算与上下文窗口自动截断防护
* [ ] 支持结构化输出与思考链 (Interleaved Thinking) 提取

### Phase S4: SWE-bench Evaluation Harness (`S4_swebench_eval/`)
* [ ] 编写 `docs/S4_swebench_eval/` 追踪矩阵与架构图
* [ ] 搭建 `S4_swebench_eval/` 独立工程
* [ ] 接入 SWE-bench / ProgramBench 数据集解析
* [ ] 实现批量评测执行调度器与 Trajectory (轨迹) 录制保存
* [ ] 实现 Patch 生成器与自动化打分统计

### Mainline S: Integrated Product (持续演进主工程集成 - `S/`)
* [ ] **仅在人类发出显式合入指令时**，将 S1~Sx 稳定成熟能力合入 `S/`
* [ ] 提供完整的统一 CLI 与 Python Library API
