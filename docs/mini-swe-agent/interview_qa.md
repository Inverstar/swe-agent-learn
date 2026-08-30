# mini-swe-agent 专项技术面试题库与深度解析 (interview_qa.md)

**文档定位**：针对上游基准项目 `mini-swe-agent` (v2.0) 的专属技术面试题库，深度覆盖原项目的核心架构、多环境沙箱、双模解析、SWE-bench 评测体系与工业级实现细节。  
**层级归属**：与 `docs/mini-swe-agent/4_plus_1_view.md`、`detailed_design.md` 同级专属技术文档。

---

## 目录索引
* [一、项目架构与设计哲学题](#一项目架构与设计哲学题)
* [二、环境沙箱与多运行时适配题](#二环境沙箱与多运行时适配题)
* [三、模型网关与双模动作解析题](#三模型网关与双模动作解析题)
* [四、SWE-bench 批量并发评测与数据流题](#四swe-bench-批量并发评测与数据流题)
* [五、高级工具链与工程实践题](#五高级工具链与工程实践题)

---

## 一、项目架构与设计哲学题

### Q1. `mini-swe-agent` 作为 Princeton/Stanford 团队的成果，其核心设计哲学是什么？
* **考点**：极简脚手架 (Minimal Scaffold)、Bash-First、线性消息流、端到端可追溯。
* **参考回答**：
  > “`mini-swe-agent` 的核心哲学是**把控制脚手架做薄，把大模型原生能力释放到极致**：
  > 1. **核心极简**：核心 Agent 控制回路仅约 100 行 Python 代码，摒弃繁杂的多层代理与复杂 Graph 状态机；
  > 2. **Bash-First**：不定义专有的文件读写/搜索 API，完全依赖大模型在 Linux 终端中运行原生命令；
  > 3. **无状态执行**：每次命令由独立子进程或容器 exec 隔离执行，消除常驻 Shell 死锁与状态污染；
  > 4. **消息即轨迹**：大模型看到的提示词历史，即为最终存盘的 `mini-swe-agent-1.1` 标准 Trajectory 轨迹，零转换成本。”

### Q2. 为什么 `mini-swe-agent` 默认将 Trajectory 输出到用户全局目录（`~/.config/`）并在 `.gitignore` 中全量忽略？
* **考点**：运行时衍生数据 (Runtime Artifact) 治理、代码仓库整洁性。
* **参考回答**：
  > “在 `run/mini.py` 中，默认输出为 `global_config_dir / 'last_mini_run.traj.json'`。
  > 因为单次任务产生的 Trajectory 包含大量终端 stdout 输出，体积可达数万字符，属于高频变动的本地执行日志。如果保存在项目工作区并提交 Git，会导致代码仓库体积急剧膨胀且破坏工作区整洁。因此原项目在 `.gitignore` 中明确忽略了 `*.traj.json`, `traj.json`, `preds.json`, `patch.txt`。”

---

## 二、环境沙箱与多运行时适配题

### Q3. `mini-swe-agent` 的多环境抽象架构是如何设计的？支持哪些沙箱环境？
* **考点**：环境多态抽象、工厂模式 (`get_environment`)、沙箱隔离级别。
* **参考回答**：
  > “1. **统一接口契约**：所有环境均实现统一接口（`execute`, `get_template_vars`, `serialize`）；
  > 2. **支持的沙箱形态**：
  >    * `LocalEnvironment`：本地无状态子进程执行，支持 POSIX 进程组超时强杀；
  >    * `DockerEnvironment`：动态创建 Docker 容器（`sleep 2h` 守护），通过 `docker exec` 下发指令；
  >    * `SingularityEnvironment`：适配超算/HPC 场景下的无 root 权限容器；
  >    * `Bubblewrap` / `Contree`：Linux 轻量级 namespace 隔离沙箱；
  >    * `SwerexModal` / `SwerexDocker`：对接 SWE-bench 官方远程执行微服务；
  > 3. **动态工厂分发**：通过 `get_environment(config)` 依据配置动态实例化对应环境类。”

### Q4. 在 `DockerEnvironment` 中，容器的生命周期与命令执行是如何管理的？
* **考点**：Docker 容器启动参数、`docker exec` 隔离执行、容器自动销毁。
* **参考回答**：
  > “1. **容器启动**：调用 `docker run -d --name minisweagent-<uuid> -w / --rm <image> sleep 2h`，后台维持一个带超时的容器；
  > 2. **命令执行**：调用 `docker exec -w <cwd> -e <env> <container_id> bash -lc '<command>'`；
  > 3. **安全清理**：Agent 执行结束或超时后，调用 `docker stop <container_id>`，由于启动时带 `--rm` 参数，容器被自动销毁，不残留僵尸容器。”

---

## 三、模型网关与双模动作解析题

### Q5. 剖析 `mini-swe-agent` 的双模动作解析机制（Tool Call vs Text Based）及适用场景？
* **考点**：Function Calling 协议、Markdown 正则匹配、格式容错自纠。
* **参考回答**：
  > “1. **Tool Calling 模式 (`actions_toolcall.py` - 推荐默认)**：
  >    * 声明名为 `bash` 的单参数函数（`command: str`）；
  >    * 严格校验 `response.choices[0].message.tool_calls`，解析 JSON 参数；
  >    * 适用于 GPT-4o、Claude 3.5 Sonnet、DeepSeek V3 等支持原生 Tool Calling 的顶尖模型；
  > 2. **Text-Based 正则模式 (`actions_text.py`)**：
  >    * 匹配正则 `r'```(?:mswea_bash_command|bash)?\s*\n(.*?)\n```'`；
  >    * 严格要求一轮回复中匹配到的动作数量必须且只能为 1；
  >    * 适用于开源轻量模型或不支持 Function Calling 的推理模型；
  > 3. **格式容错**：解析失败均抛出 `FormatError`，将错误提示注入上下文给予模型连续重试自纠机会。”

### Q6. `mini-swe-agent` 中的多源上下文递归深层合并算法 (`recursive_merge`) 是如何工作的？
* **考点**：Jinja2 模板变量聚合、配置优先级层级。
* **参考回答**：
  > “在渲染 `system_template` 和 `instance_template` 时，上下文变量由 5 个数据源通过 `recursive_merge` 递归深层合并（后覆盖前）：
  > 1. `config.agent`（系统步数与超参配置）；
  > 2. `env.get_template_vars()`（操作系统平台、工作目录、Python 版本等）；
  > 3. `model.get_template_vars()`（模型元数据）；
  > 4. 运行时动态指标（`n_model_calls`, `model_cost`, `elapsed_seconds`）；
  > 5. 任务专属变量（`task`, `instance`）。  
  > 算法递归遍历所有字典键，遇到子字典则递归合并，非字典则采用后序值覆盖，确保模板具备完整的运行时全局感知能力。”

---

## 四、SWE-bench 批量并发评测与数据流题

### Q7. 在 `run/benchmarks/swebench.py` 中，SWE-bench 实例与 Docker 镜像名是如何动态映射的？
* **考点**：SWE-bench 数据集结构、Docker Tag 下划线转义规则。
* **参考回答**：
  > “SWE-bench 官方为每个 Issue 实例构建了预装依赖的 Docker 镜像。
  > 映射规则：
  > 1. 由于 Docker Tag 规范禁止出现连续双下划线 `__`，而 SWE-bench 的 `instance_id`（如 `django__django-11099`）包含双下划线；
  > 2. 系统使用魔法转义：`iid = instance['instance_id'].replace('__', '_1776_')`；
  > 3. 动态拼接出镜像名：`docker.io/swebench/sweb.eval.x86_64.{iid}:latest` 并动态拉取启动。”

### Q8. SWE-bench 批量并发评测时，如何确保数据一致性与断点续跑？
* **考点**：多线程线程安全锁 (`threading.Lock`)、增量写入、差集去重。
* **参考回答**：
  > “1. **并发调度**：使用 `concurrent.futures.ThreadPoolExecutor(max_workers=N)` 并发运行多个测试实例；
  > 2. **临界区保护**：全局维护 `_OUTPUT_FILE_LOCK = threading.Lock()`，单任务完成后在锁保护下将 Patch 原子追加到 `predictions.json` 并调用 `flush()`；
  > 3. **断点续跑**：启动时先读取已存在的 `predictions.json` 获取已完成的 `instance_id` 集合，通过集合差集过滤待执行列表，支持任意时刻中断并无缝恢复评测。”

---

## 五、高级工具链与工程实践题

### Q9. 原版中的 `inspector.py` TUI 工具是如何设计的？
* **考点**：Textual TUI 架构、Trajectory 逐帧回放与审查。
* **参考回答**：
  > “`inspector.py` 是基于 Python `Textual` 库构建的终端图形界面工具。
  > 核心能力：
  > 1. 读取任何符合 `mini-swe-agent-1.1` 规范的 Trajectory JSON 文件；
  > 2. 左侧侧边栏渲染步数列表（Step 1 ~ Step N）；
  > 3. 右侧主视窗高亮展示当前步骤的模型 Thought、执行的 Bash 命令以及终端返回的 Observation；
  > 4. 底部状态栏展示每步的耗时、Token 消耗与当前花费，极大方便了工程师排查 Agent 的决策失误。”
