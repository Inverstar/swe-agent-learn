# mini-swe-agent 详细设计说明书 (Detailed Design Document)

**项目名称**：`mini-swe-agent` (v2.0)  
**设计方**：Princeton NLP & Stanford SWE-bench Team  
**文档定位**：上游基准参考项目的完整系统级底层技术规格与详细设计说明书（只读分析归档）  

---

## 1. 系统定位与设计哲学

`mini-swe-agent` 是由普林斯顿与斯坦福大学团队针对软件工程基准评测（SWE-bench）与生产排障场景打造的**超轻量级自主软件工程智能体**。

```text
+-----------------------------------------------------------------------------------+
|                           mini-swe-agent Core Philosophy                          |
+-----------------------------------------------------------------------------------+
|  1. Minimal Scaffold   : Agent 核心逻辑浓缩在约 100 行 Python 代码，去除多层中介   |
|  2. Bash-First         : 不设计专有文件/搜索工具，全权依赖大模型操作 Shell/Linux   |
|  3. Stateless Execution: 每次操作由独立 subprocess/docker exec 执行，杜绝死锁与漂移|
|  4. Linear Messages    : 运行时消息流即为最终 Trajectory 轨迹，零转换调试与回放   |
|  5. Dual-Mode Actions  : 原生支持 LLM Tool Calling 与 Text-Based 正则抽取双解析器  |
+-----------------------------------------------------------------------------------+
```

---

## 2. 模块结构与包拓扑设计

```text
minisweagent/
├── __init__.py                 # 核心接口导出与版本声明
├── exceptions.py               # 控制流异常体系 (Submitted, FormatError, LimitsExceeded, etc.)
├── agents/                     # Agent 调度中枢
│   ├── default.py              # DefaultAgent (核心控制循环) 与 AgentConfig
│   ├── interactive.py          # InteractiveAgent (人机协同交互模式)
│   └── utils/prompt_user.py    # 终端人工输入提示
├── environments/               # 环境适配器层
│   ├── __init__.py             # get_environment() 工厂函数
│   ├── local.py                # LocalEnvironment (本地无状态 subprocess.run)
│   ├── docker.py               # DockerEnvironment (Docker 容器隔离与生命周期管理)
│   ├── singularity.py          # Singularity/Apptainer HPC 沙箱环境
│   └── extra/                  # 扩展沙箱 (Bubblewrap, Contree, SwerexModal, SwerexDocker)
├── models/                     # 模型接入与通信网关
│   ├── __init__.py             # get_model() 工厂与 GLOBAL_MODEL_STATS
│   ├── litellm_model.py        # LiteLLMModel (OpenAI, Anthropic, Gemini, 本地模型)
│   ├── openrouter_model.py     # OpenrouterModel (OpenRouter 专属路由)
│   ├── portkey_model.py        # PortkeyModel (企业级网关)
│   ├── requesty_model.py       # RequestyModel 适配
│   └── utils/                  # 动作解析与协议工具
│       ├── actions_toolcall.py # 基于 Tool Calling (Function Calling) 的动作解析与观测包装
│       ├── actions_text.py     # 基于 Markdown 反引号正则的动作解析与观测包装
│       ├── anthropic_utils.py  # Anthropic Thinking 思考块重排与缓存标记
│       ├── cache_control.py    # Prompt Caching 缓存控制
│       ├── openai_multimodal.py# 多模态图文输入展开
│       └── retry.py            # API 异常指数退避重试装饰器
├── config/                     # 配置体系与 YAML 模板
│   ├── default.yaml            # 默认 Tool Calling 配置 (system, instance, observation)
│   ├── mini.yaml               # 极简 CLI 配置
│   ├── mini_textbased.yaml     # 纯文本正则解析配置 (适用于弱 Tool Call 模型)
│   └── benchmarks/             # SWE-bench, ProgramBench 专用评测配置
├── run/                        # 执行中枢与 CLI 入口
│   ├── hello_world.py          # 最简 30 行 Python 入口
│   ├── mini.py                 # 生产级交互与单任务 CLI
│   ├── benchmarks/             # 批量评测套件
│   │   ├── swebench.py         # SWE-bench 批量并发运行器
│   │   ├── swebench_single.py  # SWE-bench 单实例运行器
│   │   ├── programbench.py     # ProgramBench 运行器
│   │   └── utils/              # 进度条与多线程进度管理器
│   └── utilities/              # 辅助排障工具
│       └── inspector.py        # 轨迹图形化审查工具 (Textual TUI)
└── utils/                      # 基础底层工具
    ├── log.py                  # 结构化日志工具
    └── serialize.py            # recursive_merge 与纯 JSON 序列化协议
```

---

## 3. 核心类与数据结构精细设计

```mermaid
classDiagram
    class DefaultAgent {
        +AgentConfig config
        +Model model
        +Environment env
        +list[dict] messages
        +float cost
        +int n_calls
        +int n_consecutive_format_errors
        +dict extra_template_vars
        +run(task: str, **kwargs) dict
        +step() list[dict]
        +query() dict
        +execute_actions(message: dict) list[dict]
        +get_template_vars(**kwargs) dict
        +serialize(*extra_dicts) dict
        +save(path: Path, *extra_dicts) dict
    }

    class AgentConfig {
        +str system_template
        +str instance_template
        +int step_limit
        +float cost_limit
        +int wall_time_limit_seconds
        +int max_consecutive_format_errors
        +Path output_path
    }

    class Environment {
        <<interface>>
        +execute(action: dict, cwd: str, timeout: int) dict
        +get_template_vars(**kwargs) dict
        +serialize() dict
    }

    class LocalEnvironment {
        +LocalEnvironmentConfig config
        +execute(action: dict, cwd: str, timeout: int) dict
        -_check_finished(output: dict) void
    }

    class DockerEnvironment {
        +DockerEnvironmentConfig config
        +str container_id
        +execute(action: dict, cwd: str, timeout: int) dict
        -_start_container() void
        -_check_finished(output: dict) void
        +cleanup() void
    }

    class Model {
        <<interface>>
        +query(messages: list, **kwargs) dict
        +format_message(**kwargs) dict
        +format_observation_messages(message: dict, outputs: list, template_vars: dict) list[dict]
        +get_template_vars(**kwargs) dict
        +serialize() dict
    }

    class LitellmModel {
        +LitellmModelConfig config
        +list[type] abort_exceptions
        +query(messages: list, **kwargs) dict
        -_query(messages: list, **kwargs) dict
        -_prepare_messages_for_api(messages: list) list
        -_calculate_cost(response) dict
        -_parse_actions(response) list
    }

    DefaultAgent o--> AgentConfig
    DefaultAgent o--> Model
    DefaultAgent o--> Environment
    Environment <|-- LocalEnvironment
    Environment <|-- DockerEnvironment
    Model <|-- LitellmModel
```

---

## 4. 关键控制算法与底层逻辑

### 4.1 双模动作提取算法 (Dual-Mode Action Parsing)

`mini-swe-agent` 提供两套互补的动作提取器，确保在任意模型上均能稳定运作：

#### 1. Tool Calling 模式 (`actions_toolcall.py` - 推荐默认)
* **Tool Schema 定义**：声明名为 `bash` 的函数，仅包含单一参数 `command: str`；
* **解析逻辑**：遍历 `response.choices[0].message.tool_calls`，校验函数名是否为 `bash` 并使用 `json.loads` 解析参数；
* **容错机制**：若 `tool_calls` 为空或参数解析失败，渲染 `format_error_template` 触发 `FormatError`。

#### 2. Text-Based 正则模式 (`actions_text.py`)
* **正则表达式**：`r"```(?:mswea_bash_command|bash)?\s*\n(.*?)\n```"`；
* **校验规则**：严格要求一轮回复中**仅且仅有 1 个匹配动作**（`len(actions) == 1`），防止模型一次性输出多段不可控命令。

---

### 4.2 异常驱动的控制循环状态机 (`Agent.run`)

```mermaid
flowchart TD
    Start(["Agent.run(task)"]) --> Init["初始化 messages: system + instance prompt"]
    Init --> StepStart{"检查步数 / 成本 / 时钟限制"}
    
    StepStart -- 超限 --> ThrowLimit["抛出 LimitsExceeded / TimeExceeded -> 记录 exit 消息 -> 退出"]
    StepStart -- 正常 --> Step["Agent.step() -> Agent.query()"]
    
    Step --> Exec["Agent.execute_actions() -> Env.execute(action)"]
    
    Exec --> CatchCheck{"捕获异常?"}
    CatchCheck -- FormatError --> FmtHandler["累加 n_consecutive_format_errors -> 注入错误提示消息 -> 继续下一轮"]
    CatchCheck -- Submitted --> SubmitHandler["提取 Submission Patch -> 注入 exit 消息 -> 优雅退出"]
    CatchCheck -- 无异常 --> ObsAppend["格式化 Observation 并追加回 messages -> 重置错误计数 -> 继续循环"]
    
    ObsAppend --> SaveAuto["每次循环触发 Agent.save(output_path) 自动落盘"]
    SaveAuto --> StepStart
```

#### 核心代码实现：
```python
def run(self, task: str = "", **kwargs) -> dict:
    self.extra_template_vars |= {"task": task, **kwargs}
    self.messages = []
    self.add_messages(
        self.model.format_message(role="system", content=self._render_template(self.config.system_template)),
        self.model.format_message(role="user", content=self._render_template(self.config.instance_template)),
    )
    while True:
        try:
            self.step()
            self.n_consecutive_format_errors = 0  # 正常步重置计数
        except FormatError as e:
            self.cost += e.messages[0].get("extra", {}).get("cost", 0.0)
            self.n_consecutive_format_errors += 1
            if 0 < self.config.max_consecutive_format_errors <= self.n_consecutive_format_errors:
                self.add_messages(*e.messages, {"role": "exit", "content": "RepeatedFormatError", "extra": {"exit_status": "RepeatedFormatError", "submission": ""}})
            else:
                self.add_messages(*e.messages)
        except InterruptAgentFlow as e:
            self.add_messages(*e.messages)
        except Exception as e:
            self.handle_uncaught_exception(e)
            raise
        finally:
            self.save(self.config.output_path)
        if self.messages[-1].get("role") == "exit":
            break
    return self.messages[-1].get("extra", {})
```

---

### 4.3 无状态环境执行与进程治理

#### 1. Local 环境进程组强杀 (`local.py`)
为了防止子进程衍生孤儿进程（如后台后台编译或挂起循环），在 POSIX 平台使用 `start_new_session=True` 创建新会话进程组，超时发生时通过 `os.killpg(process.pid, signal.SIGKILL)` 连根强杀。

#### 2. Docker 环境动态执行 (`docker.py`)
* **容器启动**：`docker run -d --name minisweagent-<uuid> -w / <image> sleep 2h`；
* **命令执行**：`docker exec -w <cwd> -e <env> <container_id> bash -lc "<command>"`；
* **安全回收**：容器在执行结束后或超时后自动 `docker stop` / `docker rm` 销毁。

---

### 4.4 模板变量多源递归合并算法 (`recursive_merge`)

Jinja2 模板渲染时，上下文变量由 5 个来源递归深层合并（后覆盖前）：
```python
def get_template_vars(self, **kwargs) -> dict:
    return recursive_merge(
        self.config.model_dump(),             # 1. Agent 配置
        self.env.get_template_vars(),         # 2. 环境元数据 (OS, platform, cwd)
        self.model.get_template_vars(),       # 3. 模型配置
        {                                     # 4. 运行时动态统计
            "n_model_calls": self.n_calls,
            "model_cost": self.cost,
            "elapsed_seconds": int(time.time() - self._start_time),
        },
        self.extra_template_vars,             # 5. 额外任务变量 (task, instance)
        kwargs,
    )
```

---

## 5. SWE-bench 批量并发评测系统设计 (`run/benchmarks/swebench.py`)

### 5.1 数据集与容器镜像动态映射
```python
DATASET_MAPPING = {
    "verified": "princeton-nlp/SWE-Bench_Verified",
    "lite": "princeton-nlp/SWE-Bench_Lite",
    "full": "princeton-nlp/SWE-Bench",
}

def get_swebench_docker_image_name(instance: dict) -> str:
    iid = instance["instance_id"].replace("__", "_1776_")  # Docker 镜像名下划线转义
    return f"docker.io/swebench/sweb.eval.x86_64.{iid}:latest".lower()
```

### 5.2 并发执行与增量安全落盘
* **并发控制**：基于 `concurrent.futures.ThreadPoolExecutor(max_workers=N)` 并发拉起多个独立的 Docker 容器；
* **线程安全锁**：使用 `threading.Lock()` 控制单条 Task 评测完成后的 JSON 预测文件追加，确保并发无竞态。

---

## 6. 标准轨迹文件 Schema (`mini-swe-agent-1.1`)

```json
{
  "info": {
    "model_stats": {
      "instance_cost": 0.0452,
      "api_calls": 5
    },
    "config": {
      "agent": {
        "step_limit": 30,
        "cost_limit": 3.0
      },
      "agent_type": "minisweagent.agents.default.DefaultAgent"
    },
    "mini_version": "2.0.0",
    "exit_status": "Submitted",
    "submission": "diff --git a/file.py b/file.py\n..."
  },
  "messages": [
    { "role": "system", "content": "..." },
    { "role": "user", "content": "..." },
    {
      "role": "assistant",
      "content": "...",
      "tool_calls": [
        {
          "id": "call_123",
          "type": "function",
          "function": { "name": "bash", "arguments": "{\"command\":\"pytest\"}" }
        }
      ],
      "extra": {
        "cost": 0.005,
        "timestamp": 1725000000.0
      }
    },
    {
      "role": "tool",
      "tool_call_id": "call_123",
      "content": "<returncode>0</returncode><output>10 passed</output>"
    }
  ],
  "trajectory_format": "mini-swe-agent-1.1"
}
```

---

## 7. 与自研工程 S1~Sx 的解构与演进对照

| 架构维度 | mini-swe-agent (参考基准) | 本项目自研演进落地阶段 |
| :--- | :--- | :--- |
| **核心 Agent 回路** | `DefaultAgent` (190 lines) | **Phase S1 (`S1_minimal_core`)**：进一步精炼至 ~100 行自包含实现，支持确定性 MockModel |
| **环境沙箱隔离** | `DockerEnvironment` / `LocalEnvironment` | **Phase S2 (`S2_environments`)**：规范化环境接口抽象，支持跨平台 Windows/Linux 与 Docker 容器 |
| **多模型网关** | `LitellmModel` + `actions_toolcall` / `actions_text` | **Phase S3 (`S3_models_tools`)**：集成 Token 预算防护、Interleaved Thinking 提取与成本管控 |
| **基准评测体系** | `swebench.py` 批量调度器 | **Phase S4 (`S4_swebench_eval`)**：自动化 Patch 校验、ProgramBench / SWE-bench 评测与打分 |
| **主线综合集成** | 生产包 `minisweagent` | **Mainline S (`S/`)**：在人类显式指令下集成 S1~S4 稳定能力 |
