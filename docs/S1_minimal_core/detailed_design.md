# Phase S1: 详细设计说明书 (Detailed Design Document)

**阶段名称**：Phase S1 - 极简核心智能体 (`S1_minimal_core`)  
**版本**：v1.0  
**定位**：S1 阶段源码实现的底层技术规格书与设计基线  

---

## 1. 系统架构总览与设计目标

### 1.1 设计背景
Phase S1 旨在从第一性原理出发，剔除传统 Agent 系统中繁琐冗余的工具调度框架（如多层 Tool Schema 序列化、反射式函数分发网关等），构建一套**纯 Python ~100 行代码实现的高内聚、自包含极简自主软件工程智能体 (Minimal Core SWE Agent)**。

### 1.2 核心设计目标
1. **极简单向回路 (Minimal Control Flow)**：以单向线性循环驱动「LLM 推理 ➔ 动作提取 ➔ 无状态执行 ➔ 结果追加」，去除中间代理层；
2. **纯终端驱动 (Bash-First Execution)**：以 Linux/Windows Shell 指令为唯一环境操作接口；
3. **独立无状态子进程 (Stateless Subprocess)**：每次动作执行均由独立的 `subprocess.run` 启动，彻底消除常驻 Shell 状态漂移与死锁问题；
4. **线性历史即轨迹 (Linear Trajectory Alignment)**：运行时上下文列表直接作为 Trajectory 结构化持久化存储；
5. **异常驱动的控制转移 (Exception-Driven Flow)**：利用异常机制处理任务提交、格式错误与步数熔断，保持主循环代码极度纯净。

---

## 2. 模块拓扑与源码组织结构

```text
S1_minimal_core/
├── pyproject.toml              # 现代标准打包构建配置 (Hatchling/uv)
├── README.md                   # 阶段运行说明与自测指南
├── swe_agent/                  # 核心源码包
│   ├── __init__.py             # 核心组件导出与 sys.path 自解析
│   ├── exceptions.py           # 控制流异常体系 (InterruptAgentFlow, Submitted, etc.)
│   ├── model.py                # BaseModel 接口, MockModel 与 LiteLLMModel
│   ├── environment.py          # LocalEnvironment (无状态命令执行与提交检测)
│   ├── agent.py                # Agent 控制中枢与 parse_bash_action 解析器
│   └── runner.py               # CLI 命令行执行器入口
└── tests/                      # 单元测试套件
    ├── __init__.py
    ├── conftest.py             # Pytest 全局环境配置
    ├── test_agent.py           # Agent 控制流与动作解析测试 (6 项)
    └── test_environment.py     # LocalEnvironment 执行与超时测试 (4 项)
```

---

## 3. 核心类与数据模型详细设计

```mermaid
classDiagram
    class BaseModel {
        <<abstract>>
        +query(messages: list) dict*
    }

    class MockModel {
        +list responses
        +int call_count
        +query(messages: list) dict
    }

    class LiteLLMModel {
        +str model_name
        +dict kwargs
        +query(messages: list) dict
    }

    class EnvironmentConfig {
        +str cwd
        +int timeout
        +dict env
    }

    class LocalEnvironment {
        +EnvironmentConfig config
        +str SUBMISSION_TOKEN$
        +execute(action: dict, cwd: str, timeout: int) dict
        -_check_finished(output: dict) void
    }

    class AgentConfig {
        +str system_template
        +str instance_template
        +int step_limit
        +Path output_path
    }

    class Agent {
        +Model model
        +LocalEnvironment env
        +AgentConfig config
        +list messages
        +int step_count
        +float total_cost
        +run(task: str) dict
        +step() list
        +query() dict
        +execute_actions(message: dict) list
        +save(path: Path) void
    }

    BaseModel <|-- MockModel
    BaseModel <|-- LiteLLMModel
    LocalEnvironment o--> EnvironmentConfig
    Agent o--> AgentConfig
    Agent o--> BaseModel
    Agent o--> LocalEnvironment
```

### 3.1 `swe_agent.exceptions` 异常分类模型
所有影响智能体控制流的状态变更均派生自 `InterruptAgentFlow`：

```python
class AgentException(Exception):
    """Base exception for agent execution."""

class InterruptAgentFlow(AgentException):
    """Base exception indicating an interruption in the agent loop."""
    def __init__(self, message: dict[str, Any]):
        self.message = message

class Submitted(InterruptAgentFlow):
    """Raised when the agent outputs the completion signal."""

class FormatError(InterruptAgentFlow):
    """Raised when the agent's output cannot be parsed into an action."""

class LimitsExceeded(InterruptAgentFlow):
    """Raised when step limit or cost limit is reached."""
```

### 3.2 `swe_agent.agent.AgentConfig` 配置模型
采用 Pydantic `BaseModel` 实现类型安全与默认值校验：
* `system_template: str`：系统提示词模板，指导模型扮演自主软件工程师并以 Markdown 代码块输出单条 Bash 指令；
* `instance_template: str`：用户任务提示词模板，包含 `{{task}}` 占位符；
* `step_limit: int = 30`：单次运行最大步数限制（熔断阈值）；
* `output_path: Path | None = None`：执行轨迹文件持久化输出路径。

---

## 4. 关键算法与控制逻辑实现

### 4.1 Markdown 代码块动作抽取算法 (`parse_bash_action`)

```mermaid
flowchart TD
    Start(["输入模型输出 content"]) --> MatchStrict["匹配正则: ```(?:bash|sh|mswea_bash_command)?\s*\n(.*?)\n```"]
    MatchStrict --> CheckMatches{"匹配数量"}
    CheckMatches -- 0 个 --> MatchFallback["匹配通用代码块: ```\s*(.*?)\s*```"]
    CheckMatches -- 1 个 --> Success["提取匹配内容, strip() 后返回 action command"]
    CheckMatches -- >1 个 --> ErrMulti["抛出 FormatError: Expected exactly 1 bash action"]
    
    MatchFallback --> CheckFallback{"是否存在代码块?"}
    CheckFallback -- 是 --> Success
    CheckFallback -- 否 --> ErrNone["抛出 FormatError: Please provide exactly ONE bash command"]
```

#### 核心代码实现细节：
```python
def parse_bash_action(content: str) -> str:
    pattern = r"```(?:bash|sh|mswea_bash_command)?\s*\n(.*?)\n```"
    matches = re.findall(pattern, content, re.DOTALL)
    if not matches:
        fallback_pattern = r"```\s*(.*?)\s*```"
        fallback_matches = re.findall(fallback_pattern, content, re.DOTALL)
        if fallback_matches:
            return fallback_matches[0].strip()
        raise FormatError({
            "role": "user",
            "content": "Format Error: Please provide exactly ONE bash command enclosed in triple backticks (```bash ... ```).",
            "extra": {"raw_content": content},
        })
    if len(matches) > 1:
        raise FormatError({
            "role": "user",
            "content": f"Format Error: Expected exactly 1 bash action, but found {len(matches)}. Please send only one action per turn.",
            "extra": {"raw_content": content, "matches_count": len(matches)},
        })
    return matches[0].strip()
```

### 4.2 极简单向线性 Agent Loop (`Agent.run` / `Agent.step`)

#### 循环不变式 (Loop Invariants)：
1. 消息列表 `self.messages` 严格保持单向追加，不发生消息重排序；
2. 每次 `step()` 必定成对产生 `assistant` 消息（由 `query()` 产生）与 `user` 观察消息（由 `execute_actions()` 产生）；
3. 一旦捕获 `InterruptAgentFlow`，其附带的 `message`（如 `role="exit"`）被追加至 `messages` 尾部并立即中断主循环。

```python
def run(self, task: str = "") -> dict[str, Any]:
    self.messages = [
        {"role": "system", "content": self.config.system_template},
        {"role": "user", "content": self.config.instance_template.replace("{{task}}", task)},
    ]
    self.step_count = 0

    while True:
        try:
            self.step()
        except InterruptAgentFlow as e:
            self.messages.append(e.message)
        except Exception as e:
            self.messages.append({
                "role": "exit",
                "content": str(e),
                "extra": {"exit_status": "UnhandledException", "error": str(e)},
            })
            raise
        finally:
            if self.config.output_path:
                self.save(self.config.output_path)

        if self.messages and self.messages[-1].get("role") == "exit":
            break

    last_extra = self.messages[-1].get("extra", {})
    return {
        "exit_status": last_extra.get("exit_status", "Finished"),
        "submission": last_extra.get("submission", ""),
        "steps": self.step_count,
        "cost": self.total_cost,
        "messages": self.messages,
    }
```

### 4.3 无状态子进程执行模型 (`LocalEnvironment.execute`)
每次命令执行均采用全新的子进程实例，环境隔离度高、跨平台适配好：
1. **工作目录控制**：显式注入 `cwd`（优先取入参，缺省取 `config.cwd`）；
2. **环境变量隔离**：以 `os.environ.copy()` 为基准，并入 `config.env` 配置；
3. **超时熔断**：设置 `timeout` 参数（默认 30s），捕获 `subprocess.TimeoutExpired` 返回错误信息；
4. **输出合并**：捕获 `stdout` 与 `stderr` 并格式化输出。

### 4.4 任务提交协议规范 (`_check_finished`)
* **提交标志令牌**：`COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT`
* **触发条件**：
  1. 命令执行返回值 `returncode == 0`；
  2. 输出内容经 `.lstrip()` 去除前导空白后，第一行纯文本等于 `COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT`。
* **Patch 提取**：第一行之后的所有内容被提取为 `submission` 文本，并通过 `Submitted` 异常向上抛出。

---

## 5. 接口契约与 API 规范

### 5.1 `Agent` 核心接口

| 方法名 | 入参 | 返回值 | 异常抛出 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `__init__` | `model: Model, env: LocalEnvironment, config: AgentConfig = None` | None | 无 | 初始化智能体实例 |
| `run` | `task: str = ""` | `dict[str, Any]` (包含 exit_status, submission, steps, cost, messages) | `UnhandledException` | 启动并执行智能体循环直至终止 |
| `step` | 无 | `list[dict[str, Any]]` (本次迭代产生的观测消息) | `LimitsExceeded`, `FormatError`, `Submitted` | 单步循环迭代 |
| `query` | 无 | `dict[str, Any]` (模型响应字典) | `LimitsExceeded` | 校验步数限制并请求模型 |
| `execute_actions` | `message: dict[str, Any]` | `list[dict[str, Any]]` | `FormatError`, `Submitted` | 抽取动作、调用环境、生成观测 |
| `save` | `path: Path \| str` | None | `IOError` | 将完整轨迹持久化为 JSON |

### 5.2 `LocalEnvironment` 接口

| 方法名 | 入参 | 返回值 | 异常抛出 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `execute` | `action: dict, cwd: str = "", timeout: int = None` | `{"output": str, "returncode": int, "exception_info": str}` | `Submitted` | 独立无状态执行 Shell 命令 |
| `_check_finished` | `output: dict[str, Any]` | None | `Submitted` | 校验提交标记 |

### 5.3 `BaseModel` 接口

| 方法名 | 入参 | 返回值 | 说明 |
| :--- | :--- | :--- | :--- |
| `query` | `messages: list[dict[str, Any]]` | `{"role": "assistant", "content": str, "extra": dict}` | 发送消息列表并返回大模型推理响应 |

---

## 6. 轨迹数据持久化 Schema (`trajectory.json`)

`Agent.save(path)` 输出的 JSON 文件符合标准的结构化 Trajectory 格式：

```json
{
  "messages": [
    {
      "role": "system",
      "content": "You are an autonomous software engineering agent..."
    },
    {
      "role": "user",
      "content": "Please solve the following task: ..."
    },
    {
      "role": "assistant",
      "content": "THOUGHT: ...\n```bash\nls -la\n```",
      "extra": {
        "cost": 0.0,
        "call_index": 1
      }
    },
    {
      "role": "user",
      "content": "<returncode>0</returncode>\n<output>\n...\n</output>",
      "extra": {
        "raw_output": "...",
        "returncode": 0
      }
    },
    {
      "role": "exit",
      "content": "...",
      "extra": {
        "exit_status": "Submitted",
        "submission": "..."
      }
    }
  ],
  "info": {
    "steps": 2,
    "cost": 0.0,
    "config": {
      "system_template": "...",
      "instance_template": "...",
      "step_limit": 30,
      "output_path": "path/to/trajectory.json"
    }
  }
}
```

---

## 7. 测试与质量验证矩阵

S1 阶段共实现了 10 项严密测试用例，覆盖率 100%：

| 测试模块 | 测试函数 | 验证目标 | 验证方式 |
| :--- | :--- | :--- | :--- |
| `test_agent.py` | `test_action_parser` | 验证标准 ```bash、```mswea_bash_command、多代码块及无代码块的解析与异常 | 单元断言 & `pytest.raises(FormatError)` |
| `test_agent.py` | `test_agent_initialization` | 验证 Agent 初始化状态与空消息 | 状态断言 |
| `test_agent.py` | `test_agent_single_step_loop` | 验证多步推进、消息追加与完整闭环 | Mock 响应推进与计数断言 |
| `test_agent.py` | `test_agent_task_submission` | 验证任务正常提交与 Patch 提取 | `result["exit_status"] == "Submitted"` |
| `test_agent.py` | `test_agent_limits_exceeded` | 验证步数达到 `step_limit` 时触发熔断 | `result["exit_status"] == "LimitsExceeded"` |
| `test_agent.py` | `test_agent_save_trajectory` | 验证轨迹数据落盘为标准 JSON 格式 | 文件读取与 JSON 解析断言 |
| `test_environment.py` | `test_local_command_execution` | 验证本地命令无状态执行与输出捕获 | Python 内联 print 执行校验 |
| `test_environment.py` | `test_empty_command` | 验证空指令静默返回 | 返回码与输出断言 |
| `test_environment.py` | `test_submission_trigger` | 验证提交标记捕获与 `Submitted` 异常抛出 | `pytest.raises(Submitted)` |
| `test_environment.py` | `test_environment_timeout` | 验证超时命令熔断与异常信息记录 | `time.sleep(3)` 超时截断测试 |
