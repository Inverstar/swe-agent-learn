# 项目概况与边界范围 (PROJECT.md)

## 1. 项目基本信息
* **项目名称**：`swe-agent-learn`
* **项目定位**：自主软件工程智能体 (SWE Agent) 架构深度解构、最小化复刻与渐进式演进学习项目
* **所有者/组织**：Inverstar
* **当前版本**：v0.1.0-dev (Phase S1 Ready)
* **基准参考**：`mini-swe-agent` (v2, Princeton/Stanford SWE-bench Team - 纯只读隔离)

---

## 2. 项目宗旨与愿景
随着大语言模型 (LLM) 编程与推理能力的飞跃，传统重型、多层复杂工具绑定的 Agent 架构正在向**更极简、更透明、更可控**的端到端范式转变。

本项目旨在：
1. **深度剖析**：从第一性原理出发解构现代 Coding Agent 的核心控制回路 (Agent Loop)、无状态执行沙箱 (Subprocess/Docker Sandboxing) 与线性消息流机制，在 `docs/mini-swe-agent/` 中沉淀完整的 4+1 架构五大视图与时序图；
2. **渐进复刻**：通过严谨的双轨工程模式（分阶段工程 `S{x}_{阶段项目名称}/` 与持续演进主工程 `S/`），自底向上独立实现一套轻量、高效且可扩展的 SWE Agent；
3. **规范治理**：全流程遵循 **PCMP (项目上下文管理协议)**，各阶段建立专属追踪矩阵与架构设计图档 (`docs/S{x}_{阶段项目名称}/`)。

---

## 3. 目标用户与使用场景
* **AI Agent 开发者**：希望理解并亲手构建轻量级自主软件工程 Agent 的工程师；
* **LLM 研发与评测人员**：从事 SWE-bench、ProgramBench 基准评测与微调 (FT/RL) 轨迹收集的研究人员；
* **极简工具主义者**：需要无侵入、极速启动、支持任意模型的轻量级本地与沙箱编码助手用户。

---

## 4. 核心目标 (Core Goals)
1. **轻量核心控制流**：实现 100 行级 Python 极简 Agent Loop，无需复杂工具绑定，以 Bash/Shell 为核心执行载体；
2. **多环境执行与沙箱隔离**：提供原生 Local 进程与 Docker/Podman 沙箱容器的无缝执行环境；
3. **全模型兼容与成本感知**：对接主流模型 API（OpenAI, Anthropic, Gemini, DeepSeek, 本地模型），内置 Token 与成本计算；
4. **端到端 SWE-bench 评测体系**：支持自动化加载真实开源仓库 Issue、运行 Agent 修复并输出标准 Patch 补丁与评估报告；
5. **严谨的工程与上下文追踪**：每个演进阶段均建立完整的需求-功能-代码方法映射与架构视图。

---

## 5. 范围界定与治理红线 (Scope & Non-Goals)

### In-Scope (包含范围)
* `docs/mini-swe-agent/`：上游基准参考项目的架构分析、4+1 五大视图与业务时序图；
* `S1_minimal_core/`：Phase S1 最小可用 Agent Loop 核心（单模型 + 本地终端执行 + 线性历史）；
* `S2_environments/`：Phase S2 环境适配器层（Local、Docker 容器隔离、超时与中断处理）；
* `S3_models_tools/`：Phase S3 模型适配层（LiteLLM 接入、Interleaved Thinking、成本统计与输出解析）；
* `S4_swebench_eval/`：Phase S4 SWE-bench 评测套件与 Trajectory 轨迹收集器；
* `S/`：持续演进主工程（汇聚各阶段稳定能力，**仅在人工明确指令下合入**）；
* `docs/INTERVIEW_QA.md`：核心技术面试问答指南（涵盖架构亮点、难点拆解、基础知识与 15 道高频真题）；
* `docs/S{x}_{阶段项目名称}/`：各阶段专属追踪矩阵与架构设计图档；
* `ai/`：PCMP 规范下的完整上下文维护。

### Non-Goals (明确不包含/禁止)
* **严禁使用 `src_S1` 形式命名**：所有阶段必须使用 `S{x}_{阶段项目名称}` 命名；
* **绝对禁止修改 `mini-swe-agent/`**：上游代码库保持 100% 只读，已在 `.gitignore` 隔离，严禁直接在其中修改文件；
* **绝对禁止 AI 自行合入 `S/`**：各阶段向主线 `S/` 的合并必须由人类给出显式指令；
* **禁止硬编码协议**：PCMP 仅为开发协作与上下文管理协议，严禁将 PCMP 规则硬编码入产品业务逻辑代码中；
* **不过度封装非必要抽象**：坚决避免设计复杂的 Tool Parser 或多层代理总线，保持极简与纯粹。
