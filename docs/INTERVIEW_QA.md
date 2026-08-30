# SWE-Agent 核心架构与技术面试通关宝典 (INTERVIEW_QA.md)

本文档专为 **AI Agent 架构师、大模型应用研发专家、Python 后端及全栈工程师** 面试深度定制。内容涵盖**架构亮点、难点攻关、Python 核心底层、操作系统通信机制及工业级工程实践**，按核心板块分类精编。

## 专项题库分层导航 (Specific QA Hub)

根据项目与演进阶段的独立性，面试题库已建立与 4+1 架构视图同等级别的分层矩阵：

| 题库文档 | 所属层级与定位 | 核心覆盖内容 |
| :--- | :--- | :--- |
| **[docs/INTERVIEW_QA.md](file:///c:/Night/github.com/Inverstar/swe-agent-learn/docs/INTERVIEW_QA.md)** | **全局与通用共性题库** | 核心架构哲学、Python 核心底层 (GIL/闭包/异常/死锁)、OS 信号、通用工程实践 |
| **[docs/mini-swe-agent/interview_qa.md](file:///c:/Night/github.com/Inverstar/swe-agent-learn/docs/mini-swe-agent/interview_qa.md)** | **上游基准原项目专项** | Docker/Singularity 多沙箱架构、双模动作解析、`recursive_merge`、SWE-bench 评测体系 |
| **[docs/S1_minimal_core/interview_qa.md](file:///c:/Night/github.com/Inverstar/swe-agent-learn/docs/S1_minimal_core/interview_qa.md)** | **Phase S1 最小核心专项** | ~100 行控制流、确定性 Mock 单元测试、`sys.path` 根治、原生交互对话终端 |

---

## 目录索引

```text
docs/INTERVIEW_QA.md
├── 一、项目背景与核心架构亮点 (Elevator Pitch)
├── 二、板块一：Agent 架构设计与技术选型 (Agent Architecture & Decisions)
│   ├── Q1. 为什么设计 100 行极简 Agent 而非 LangChain/AutoGPT 重型框架？
│   ├── Q2. 为什么坚持 Bash-First 纯终端范式而非专有工具集？
│   ├── Q3. 为什么选择独立无状态子进程而非常驻长连接 PTY Shell？
│   ├── Q4. 无状态执行下如何解决 cd 与 export 状态丢失问题？
│   └── Q5. Trajectory 轨迹数据与实时记忆的关系？为什么不需要 Git 提交？
├── 三、板块二：Python 核心底层与高级特性深度考察 (Python Core Fundamentals)
│   ├── Q6. subprocess.run 与 Popen 的底层区别？管道死锁 (Deadlock) 成因？
│   ├── Q7. 异常作为控制流 (Exception as Control Flow) 的设计哲学与优劣？
│   ├── Q8. Python GIL 原理？为什么 ThreadPoolExecutor 在多任务评测中仍能大幅加速？
│   ├── Q9. Pydantic v2 底层原理、model_dump(mode="json") 序列化避坑与校验机制？
│   ├── Q10. Python 模块导入机制 (sys.path / sys.modules) 与 ModuleNotFoundError 根治方案？
│   ├── Q11. 什么是闭包函数 (Closure)？Python 装饰器原理及其在 API 重试中如何实现？
│   ├── Q12. 上下文管理器 (Context Manager) 原理与沙箱容器生命周期安全回收？
│   └── Q13. 浅拷贝 vs 深拷贝？字典递归深度合并 (recursive_merge) 算法实现？
├── 四、板块三：操作系统、网络与大模型通信机制 (OS & LLM Mechanics)
│   ├── Q14. POSIX 进程组与会话 (Session Leader)？为什么普通的 kill 杀不死孙子进程？
│   ├── Q15. 大模型 Prompt Caching 底层原理？如何编排 Prompt 降低 90% 成本？
│   ├── Q16. 大模型 Tool Calling (Function Calling) 协议全流程与结构化校验？
│   └── Q17. 思考大模型 (Thinking LLM / Interleaved CoT) 的提取、分离与缓存适配？
├── 五、板块四：工程实践、稳定性与质量保障 (Engineering Practices & Reliability)
│   ├── Q18. 面对死循环与上万行超长输出，如何设计超时熔断与上下文截断 (Elision)？
│   ├── Q19. 模型输出不符合格式 (Format Error) 时如何实现自动容错自纠与熔断？
│   ├── Q20. 单元测试中如何设计确定性 MockModel 实现 100% 测试覆盖与回放？
│   ├── Q21. SWE-bench 批量并发评测时，如何设计线程安全锁与断点续跑机制？
│   └── Q22. 谈谈双轨工程演进 (S1~Sx 与 S/) 与 PCMP 协议在多 AI 协同中的治理价值？
└── 六、知识图谱速查清单 (Cheatsheet)
```

---

## 一、项目背景与核心架构亮点 (Elevator Pitch)

> **面试一句话介绍**：  
> “本项目是一个专注于自主软件工程智能体（SWE Agent）架构深度剖析、最小化复刻与渐进式演进的高性能开源工程。借鉴斯坦福/普林斯顿在 SWE-bench 榜单取得 >74% 解决率的极简范式，以约 100 行 Python 核心控制回路取代了传统的重型 Agent 框架，实现了高可靠、无状态、多环境沙箱隔离的端到端代码自动修复系统。”

```text
+-----------------------------------------------------------------------------------------------+
|                                  SWE-Agent 核心架构四大亮点                                   |
+-----------------------------------------------------------------------------------------------+
|  1. 极简主义控制回路 (Minimal Loop)    : 抛弃重型 Graph/Agent 编排框架，~100 行代码单向线性闭环  |
|  2. 纯终端驱动范式 (Bash-First)        : 去除繁琐专有 Tool Schema，完全释放大模型 Linux 终端能力  |
|  3. 独立无状态执行 (Stateless Process) : 彻底规避常驻 Shell 会话的挂起、死锁与状态漂移痛点      |
|  4. 消息流即轨迹 (Linear Trajectory)   : 内存上下文与存盘轨迹 100% 镜像，无缝对接 SFT/RL 数据闭环|
+-----------------------------------------------------------------------------------------------+
```

---

## 二、板块一：Agent 架构设计与技术选型 (Agent Architecture & Decisions)

### Q1. 为什么设计 100 行极简 Agent 而非 LangChain / AutoGPT 重型框架？
* **答题要点**：第一性原理、架构透明度、降低故障面。
* **标准回答**：
  > “重型 Agent 框架通常封装了多层复杂抽象（如复杂的 Graph 状态机、多层 Agent 代理路由、反射式 Tool 网关等）。但在自主软件工程这类长链路（10~30 步交互）场景下，抽象层次越多，非受控故障点就越多（如序列化异常、状态漂移、死锁）。
  > 斯坦福和普林斯顿的研究证明：**大模型本身的代码推理能力是决定性因素，Scaffold（脚手架）越薄，系统越透明可控、越容易精确定位 Bug、越利于高并发评测与批量数据清洗**。100 行代码的纯线性循环没有任何黑盒魔法，具备极高的工程可信度与执行效率。”

---

### Q2. 为什么坚持 Bash-First 纯终端范式而非定义专有工具集（Read/Write/Edit Tool）？
* **答题要点**：表达力上限、Token 损耗对比、模型原生训练分布。
* **标准回答**：
  > “1. **模型能力对齐**：现代代码大模型（Claude 3.5 Sonnet, DeepSeek V3/R1, GPT-4o）在 GitHub 海量数据上训练过，原生精通 `grep -rn`, `find`, `sed`, `git diff`, `pytest`。专有 Tool 反而限制了模型的表达自由；
  > 2. **Token 与成本效益**：专有工具集每次 API 调用都需携带大量 JSON Schema 定义，大幅消耗上下文；而 Bash-First 只需单条命令，显著降低首字延迟与 Token 成本；
  > 3. **沙箱迁移通用性**：Bash 命令是跨平台（Linux/macOS/WSL/Docker/微虚机）事实上的工业标准接口，无需在上层为不同环境重复适配文件或代码修改 API。”

---

### Q3. 为什么选择独立无状态子进程执行而非维护常驻长连接 PTY Shell（如 pexpect）？
* **答题要点**：并发稳定性、死锁规避、资源彻底回收。
* **标准回答**：
  > “长连接 PTY（伪终端）在实际工程与批量评测中存在三大致命问题：
  > 1. **死锁风险**：遇到分页器（如 `git log` / `less`）或交互输入（如 `sudo` 密码提示、确认 `[y/N]`）时，由于缺乏 EOF，终端缓冲区阻塞导致整个 Agent 永久卡死；
  > 2. **状态污染**：前序步骤中未关闭的管道、后台进程或未完成的子 shell 会污染后续命令；
  > 3. **无状态的优势**：每次动作由独立的 `subprocess.run` 或 `docker exec` 执行，天然具备**幂等性与隔离性**，超时能通过进程组强杀，极大保障了大规模并发评测的稳定性。”

---

### Q4. 无状态执行下如何解决 `cd` 和 `export` 状态丢失的问题？
* **答题要点**：Prompt 指引复合命令 + 环境适配器基准注入。
* **标准回答**：
  > “通过**提示词引导**与**环境层注入**双重机制解决：
  > 1. **Prompt 复合命令规范**：在系统提示词中声明无状态特性，引导模型使用复合操作（例如 `cd /path && python main.py`，或 `ENV_VAR=1 pytest`）；
  > 2. **环境适配器显式维护**：`LocalEnvironment` / `DockerEnvironment` 显式维护持久化的 `config.cwd` 工作目录和 `config.env` 环境变量字典，在每次派生子进程时作为基准参数显式传入。”

---

### Q5. Trajectory 轨迹数据与实时记忆的关系？为什么不需要 Git 提交？
* **答题要点**：运行时内存状态 vs 静态日志快照、Git 仓库整洁度。
* **标准回答**：
  > “1. **记忆来源**：大模型的单任务记忆依靠 Python 运行时内存变量 `self.messages: list[dict]`，每轮交互都会将历史全量消息传给模型，模型拥有完整时序记忆；
  > 2. **轨迹本质**：`trajectory.json` 只是内存 `self.messages` 在每步结束后的本地磁盘快照，供人复盘或评测系统提取 Patch；
  > 3. **为何不进 Git**：`trajectory.json` 是高频变动的运行时衍生日志（单次任务可能产生几万字符的 stdout），若提交 Git 会导致仓库体积急剧膨胀且破坏工作区整洁。我们将其置于 `.gitignore` 中，仅将高阶架构决策沉淀在 `ai/sessions/` 中提交 Git。”

---

## 三、板块二：Python 核心底层与高级特性深度考察 (Python Core Fundamentals)

### Q6. `subprocess.run` 与 `Popen` 的底层区别？管道死锁 (Deadlock) 成因与防范？
* **考点深度**：Python 进程管理底层机制、操作系统管道缓冲区（Pipe Buffer）。
* **标准回答**：
>  “1. **底层区别**：`subprocess.Popen` 是非阻塞的底层进程创建类；而 `subprocess.run`（Python 3.5+）是对 `Popen` 的高层封装，内部自动调用 `Popen.communicate()` 阻塞等待进程结束并回收资源；
  > 2. **管道死锁成因**：若使用 `Popen(..., stdout=PIPE, stderr=PIPE)`，且通过 `process.stdout.read()` 依次读取，当子进程输出量超过 OS 管道缓冲区容量（Linux 默认 64KB）时，子进程会阻塞等待写入管道，而父进程又在阻塞等待子进程结束，从而导致**双向死锁 (Deadlock)**；
  > 3. **防范机制**：绝不直接调用 `stdout.read()`，必须使用 `communicate(timeout=...)`，它在内部使用线程或 `selectors/poll` 异步消费输出，从根本上杜绝死锁。”

---

### Q7. 解释 Python 异常体系与“异常作为控制流 (Exception as Control Flow)”的设计哲学？
* **考点深度**：Pythonic 编程范式 (EAFP vs LBYL)、调用栈穿透。
* **标准回答**：
 > “1. **EAFP 哲学**：Python 崇尚 *‘Easier to Ask for Forgiveness than Permission (EAFP)’*，内置的 `StopIteration`（驱动迭代器）、`GeneratorExit` 均是典型的异常控制流；
  > 2. **本项目落地**：我们定义了 `InterruptAgentFlow` 异常基类及其子类 `Submitted`、`FormatError`、`LimitsExceeded`。当环境检测到任务提交令牌或步数超限时，直接 `raise Submitted(...)`；
  > 3. **优势**：无论当前处于多深的函数调用栈，异常都能瞬间穿透返回到顶层 `Agent.run` 的 `while True` 主循环中统一处理，避免了层层传递布尔标志位（Flag Passing）造成的代码污染。”

---

### Q8. Python GIL (全局解释器锁) 原理？为什么 `ThreadPoolExecutor` 在多任务评测中仍能大幅加速？
* **考点深度**：CPython 内存管理机制、I/O 密集型 vs 计算密集型。
* **标准回答**：
  > “1. **GIL 原理**：CPython 的内存管理不是线程安全的，因此通过 GIL 保证同一时刻只有一个原生线程在执行 Python 字节码；
  > 2. **为什么多线程评测依然大幅提速**：SWE-bench 批量并发评测是典型的 **I/O 密集型场景**。Agent 大部分时间处于等待大模型网络请求返回（HTTP I/O）或等待 Docker 容器执行 Shell 命令（OS 进程 I/O）的状态。在执行这些阻塞 I/O 操作时，Python 解释器会自动释放 GIL，因此多线程可以实现真正的并发调度与吞吐量翻倍。”

---

### Q9. Pydantic v2 底层原理、`model_dump(mode="json")` 踩坑点及类型校验机制？
* **考点深度**：Pydantic v2 Rust 内核 (pydantic-core)、JSON 兼容序列化。
* **标准回答**：
  > “1. **v2 原理**：Pydantic v2 将核心验证与序列化逻辑重构为基于 Rust 的 `pydantic-core`，性能相比 v1 提升 5~50 倍；
  > 2. **`mode="json"` 踩坑点**：默认调用 `model.model_dump()` 时，特殊对象（如 `pathlib.Path`、`datetime`、`UUID`）依然保持为 Python 原生对象类型。如果直接将返回的 dict 传给 `json.dumps()`，会抛出 `TypeError: Object of type WindowsPath is not JSON serializable`。必须显式指定 `model.model_dump(mode="json")`，将其强制转换为 JSON 原生兼容类型（如 `Path` 自动转为 `str`）。”

---

### Q10. Python 模块导入机制 (`sys.path` / `sys.modules`) 与 `ModuleNotFoundError` 根治方案？
* **考点深度**：Python 解释器查找模块拓扑、直接脚本运行 vs 包导入。
* **标准回答**：
  > “1. **导入查找流程**：Python 导入模块时，先检查缓存 `sys.modules`，若未命中则按顺序遍历 `sys.path` 中的目录；
  > 2. **问题根源**：当直接运行 `python path/to/agent.py` 时，Python 默认将脚本所在目录（`path/to/`）置入 `sys.path[0]`，其父级包路径并未包含在内，导致 `from swe_agent.xxx import` 抛出 `ModuleNotFoundError`；
  > 3. **通用根治方案**：在模块和测试入口处加入自适应路径挂载：
  >    ```python
  >    _pkg_root = str(Path(__file__).resolve().parent.parent)
  >    if _pkg_root not in sys.path:
  >        sys.path.insert(0, _pkg_root)
  >    ```
  >    确保无论用户是从仓库根目录、子目录还是直接右键执行脚本，均能无缝解析顶层包。”

---

### Q11. 什么是闭包函数 (Closure)？Python 装饰器原理及其在 API 重试 (`retry.py`) 中如何实现？
* **考点深度**：闭包三要素、`__closure__` 与 `cell` 对象、自由变量 (Free Variable)、`functools.wraps` 元数据保留、带参装饰器的三层闭包。
* **标准回答**：
  > “1. **闭包函数 (Closure) 的核心概念与构成三要素**：
  >    * **定义**：闭包是指**延伸了作用域的函数**，它能够记住并访问定义该函数时的词法作用域（Lexical Scope），即使外部函数已经执行完毕并退出了调用栈。
  >    * **构成三要素**：
  >      1. 必须存在**嵌套函数**（内部函数定义在外部函数体内）；
  >      2. 内部函数必须**引用了外部函数作用域中的变量**（该变量被称为自由变量 Free Variable / Non-local Variable）；
  >      3. 外部函数的**返回值必须是内部函数对象**。
  >    * **底层原理**：Python 解释器会将外部函数的局部变量打包存放在内部函数的 `func.__closure__` 属性中（由若干 `cell` 对象构成，如 `wrapper.__closure__[0].cell_contents`），从而实现跨生命周期的变量状态持久化。
  >
  > 2. **装饰器 (Decorator) 与闭包的关系**：
  >    * 装饰器本质上是闭包机制的语法糖（`@decorator` 等价于 `func = decorator(func)`）。
  >    * 带有参数的装饰器（如 `@retry_with_backoff(max_retries=5)`）构成了**三层闭包嵌套**：
  >      * 第一层 `retry_with_backoff(...)`：负责接收装饰器配置参数，返回真正的装饰器；
  >      * 第二层 `decorator(func)`：负责接收被修饰的目标函数 `func`，返回包装函数；
  >      * 第三层 `wrapper(*args, **kwargs)`：闭包的最内层，捕获并持有外层参数与 `func` 引用，负责拦截执行与重试控制。
  >
  > 3. **API 指数退避重试落地代码解析**：
  >    ```python
  >    import functools
  >    import time
  >    from typing import Callable, Any
  >
  >    def retry_with_backoff(max_retries: int = 5, initial_delay: float = 1.0, backoff_factor: float = 2.0):
  >        """带参装饰器：第一层闭包外壳，捕获重试超参"""
  >        def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
  >            """第二层闭包：捕获被修饰的原函数 func"""
  >            @functools.wraps(func)  # 保持原函数的 __name__, __doc__, __annotations__ 元数据
  >            def wrapper(*args: Any, **kwargs: Any) -> Any:
  >                """第三层闭包：真正执行并闭包持有 max_retries, initial_delay, func"""
  >                delay = initial_delay
  >                for attempt in range(max_retries):
  >                    try:
  >                        return func(*args, **kwargs)
  >                    except Exception as e:
  >                        if attempt == max_retries - 1:
  >                            raise  # 达到最大重试次数抛出异常
  >                        time.sleep(delay)
  >                        delay *= backoff_factor  # 指数退避平滑应对大模型服务端限流
  >            return wrapper
  >        return decorator
  >    ```”

---

### Q12. 上下文管理器 (Context Manager) 原理与沙箱容器生命周期安全回收？
* **考点深度**：`__enter__` 与 `__exit__` 协议、异常安全清理。
* **标准回答**：
  > “1. **协议原理**：上下文管理器通过实现 `__enter__` 和 `__exit__` 协议，在代码块执行前后自动管理资源的申请与释放，即使代码块内部抛出未捕获异常，`__exit__` 也必定会被执行；
  > 2. **容器沙箱应用**：在评测中，启动 Docker 容器后若 Agent 中途崩溃，必须确保容器被销毁而非长期占用内存与端口：
  >    ```python
  >    @contextlib.contextmanager
  >    def run_sandbox_container(image: str):
  >        container_id = docker_start(image)
  >        try:
  >            yield container_id
  >        finally:
  >            docker_stop_and_rm(container_id)  # 无论是否异常必定安全回收
  >    ```”

---

### Q13. 浅拷贝 vs 深拷贝？字典递归深度合并 (`recursive_merge`) 算法实现？
* **考点深度**：引用传递与值拷贝、递归算法与配置覆盖。
* **标准回答**：
  > “1. **浅拷贝 vs 深拷贝**：`copy.copy()` 仅复制对象本身，其嵌套的子对象依然是指向同一内存地址的引用；`copy.deepcopy()` 递归复制所有层级的嵌套对象；
  > 2. **`recursive_merge` 算法**：用于合并多层级 YAML 配置（后覆盖前）：
  >    ```python
  >    def recursive_merge(*dicts: dict) -> dict:
  >        result = {}
  >        for d in dicts:
  >            for k, v in d.items():
  >                if k in result and isinstance(result[k], dict) and isinstance(v, dict):
  >                    result[k] = recursive_merge(result[k], v)
  >                else:
  >                    result[k] = copy.deepcopy(v)
  >        return result
  >    ```”

---

## 四、板块三：操作系统、网络与大模型通信机制 (OS & LLM Mechanics)

### Q14. POSIX 进程组与会话 (Session Leader)？为什么普通的 `kill` 杀不死孙子进程？
* **考点深度**：Linux 进程树拓扑、孤儿进程、信号传播机制。
* **标准回答**：
  > “1. **普通 kill 缺陷**：当通过 Shell 执行一段包含管道或后台脚本的复合命令时（如 `sh -c 'python worker.py & wait'`），`process.kill()` 仅向 `sh` 进程发送 `SIGKILL`，其派生的子进程和孙子进程（`worker.py`）脱离父进程，被系统的 `init/systemd (pid 1)` 收养成为孤儿进程，继续在后台占用 CPU/端口；
  > 2. **解决方案**：在派生子进程时传入 `start_new_session=True`（底层调用 `setsid()`），使子进程成为新会话组长和新进程组长。超时强杀时，调用 `os.killpg(process.pid, signal.SIGKILL)`，向整个进程组所有成员广播强杀信号，彻底斩草除根。”

---

### Q15. 大模型 Prompt Caching 底层原理？如何编排 Prompt 降低 90% 成本？
* **考点深度**：KV Cache 预计算复用、Prompt 静态/动态前缀隔离。
* **标准回答**：
  > “1. **Prompt Caching 原理**：主流大模型（Anthropic Claude, OpenAI, DeepSeek）在服务端会对输入 Prompt 的前缀进行 KV Cache 缓存。若后续请求的前缀与历史完全一致，直接复用显存中的 KV Cache，无需重新进行自注意力计算，不仅大幅降低首字延迟，而且命中部分的 Token 计费降低 75%~90%；
  > 2. **Prompt 编排最佳实践**：
  >    * **静态内容绝对置前**：系统规则（System Prompt）、环境元数据（OS/Python 版本）必须放在消息最前部，保持严格不变；
  >    * **动态内容置于尾部**：单步产生的 Observation、时间戳、动态步数等易变内容只能追加在最末尾，严禁在头部插入动态变量导致整个 Cache 前缀失效。”

---

### Q16. 大模型 Tool Calling (Function Calling) 协议全流程与结构化校验？
* **考点深度**：JSON Schema 规范、结构化采样约束 (Constrained Decoding)。
* **标准回答**：
  > “1. **请求阶段**：客户端在 API 请求体中携带 `tools` 列表，使用 JSON Schema 严格定义函数名（如 `bash`）、描述与参数字段（`command: {type: 'string'}`）；
  > 2. **推理阶段**：模型根据上下文决定调用工具，输出 `finish_reason: 'tool_calls'`，并在 `tool_calls` 中携带独一无二的 `tool_call_id` 和 JSON 序列化字符串参数；
  > 3. **响应与校验**：客户端用 `json.loads` 解析参数并执行环境，构造 `role: 'tool'`（带对应 `tool_call_id`）的 Observation 消息回传给模型完成闭环。”

---

### Q17. 思考大模型 (Thinking LLM / Interleaved CoT) 的提取、分离与缓存适配？
* **考点深度**：DeepSeek R1、Claude 3.7 Thinking 思考流处理。
* **标准回答**：
  > “1. **思考块提取**：适配各模型特有的思考字段（如 Anthropic 的 `thinking` 块或 DeepSeek 的 `<think>...</think>` 标签），将模型深思熟虑的 CoT 推理过程单独归档；
  > 2. **思考与动作解耦**：提取动作指令时，仅从最终生成的文本或 Tool Call 中解析命令，防止将思考草稿中的示例命令误当做执行指令；
  > 3. **多轮上下文回传策略**：在回传历史消息时，保留必要的 Thinking 摘要以维持模型的长期推理逻辑一致性。”

---

## 五、板块四：工程实践、稳定性与质量保障 (Engineering Practices & Reliability)

### Q18. 面对死循环与上万行超长输出，如何设计超时熔断与上下文截断 (Elision)？
* **考点深度**：上下文窗口溢出防护 (Context Window Protection)、日志采样。
* **标准回答**：
  > “1. **双重超时熔断**：单命令级别设置进程超时（默认 30s），整任务级别设置时钟超时（`wall_time_limit`）与最大步数限制（`step_limit`），一旦超时抛出 `LimitsExceeded`；
  > 2. **智能折叠截断 (Elision)**：当命令输出超过阈值（如 10,000 字符）时，采用‘掐头去尾’算法：保留前 5,000 字符（查看初期启动与关键参数）和后 5,000 字符（查看致命报错与 Traceback 尾部），中间插入 `... [N characters elided] ...` 并提示模型利用 `grep` 或定向重定向精确过滤。”

---

### Q19. 模型输出不符合格式 (Format Error) 时如何实现自动容错自纠与熔断？
* **考点深度**：鲁棒性设计、自愈闭环与状态机容灾。
* **标准回答**：
  > “1. **捕获与注入**：当 `parse_bash_action` 无法解析命令时抛出 `FormatError`。顶层捕获后，生成一条包含错误原因及标准 Markdown 代码块示例的 `user` 角色提示消息，注入到 `self.messages`；
  > 2. **自愈重试**：大模型接收到格式报错后，能够在下一轮对话中自动修正格式输出合法命令；
  > 3. **连续错误熔断**：维护 `n_consecutive_format_errors` 计数器，一旦连续 3 轮无法输出合法格式，触发 `RepeatedFormatError` 熔断，防止消耗巨额 API 费用陷入死循环。”

---

### Q20. 自动化测试中如何设计确定性 `MockModel` 实现 100% 测试覆盖与回放？
* **考点深度**：测试金字塔、确定性模拟、隔离外部网络。
* **标准回答**：
  > “1. **MockModel 设计**：实现统一的 `BaseModel` 抽象接口，内部维护一个预置的字符串响应队列 `responses: list[str]` 和调用计数器 `call_count`；
  > 2. **行为确定性**：每次 `query()` 依次弹出预定响应，无需连接外网与消耗 API Key，毫秒级模拟探索、修改、测试、提交全流程；
  > 3. **测试覆盖**：覆盖单步推进、步数熔断、提交触发、轨迹落盘等所有边界路径，使得 CI/CD 流水线可以在无网络无 Token 环境下稳定 100% 通过。”

---

### Q21. SWE-bench 批量并发评测时，如何设计线程安全锁与断点续跑机制？
* **考点深度**：并发一致性、原子写文件、断点续跑 (Resumption)。
* **标准回答**：
  > “1. **线程池调度**：利用 `ThreadPoolExecutor(max_workers=N)` 并发运行数百个独立 Issue 实例；
  > 2. **线程安全落盘**：引入 `threading.Lock()` 全局锁。当某个线程解决完一个 Issue 得到 Patch 后，进入锁临界区，以原子追加方式将预测结果写入 `predictions.json` 并调用 `flush()`；
  > 3. **断点续跑**：程序启动时先扫描 `predictions.json` 中已有的 `instance_id` 集合，自动对评测数据集做差集过滤（`uncompleted_instances`），即使评测中途断网或崩溃，重启后无需重复运行已完成的任务。”

---

### Q22. 谈谈双轨工程演进 (S1~Sx 与 S/) 与 PCMP 协议在多 AI 协同中的治理价值？
* **考点深度**：工程化治理、防上下文腐化、渐进式重构。
* **标准回答**：
  > “1. **分阶段工程 (`S{x}_{阶段项目名称}/`)**：每个阶段代码自包含，专一实现单一里程碑（如 S1 核心、S2 沙箱、S3 多模型、S4 评测），配合各自的 4+1 架构图与追踪矩阵，实现了极高的隔离度与可回溯性；
  > 2. **主线受控演进 (`S/`)**：作为产品最终形态，严格遵循红线：仅在人工显式指令下方可合入稳定阶段成果，杜绝半成品污染主干；
  > 3. **PCMP 上下文协议**：将动态信息高度浓缩在 `STATE.md` 与 `TASK.md`，使任何新的 AI 智能体或开发者在跨会话接管时，均能在毫秒级建立精确认知，从机制上根除了上下文膨胀与幻觉遗忘。”

---

## 六、知识图谱速查清单 (Cheatsheet)

```text
                               SWE-Agent 核心技术栈速查
┌───────────────────────────┬────────────────────────────────────────────────────────┐
│ 领域                      │ 核心概念 / 关键字                                      │
├───────────────────────────┼────────────────────────────────────────────────────────┤
│ Python 高级               │ subprocess.Popen, communicate, pydantic-core,          │
│                           │ contextmanager, recursive_merge, functools.wraps       │
├───────────────────────────┼────────────────────────────────────────────────────────┤
│ 操作系统 / Linux          │ setsid, start_new_session, os.killpg, SIGKILL,         │
│                           │ Pipe Buffer (64KB), Session Leader, Process Group      │
├───────────────────────────┼────────────────────────────────────────────────────────┤
│ 大模型 / Agent 机制       │ Prompt Caching, Tool Calling, Interleaved CoT,         │
│                           │ Context Window Elision, Linear Trajectory, Token Cost  │
├───────────────────────────┼────────────────────────────────────────────────────────┤
│ 软件工程 / 评测           │ SWE-bench (Verified/Lite), Pass@1, Unified Patch Diff,  │
│                           │ MockModel, Pytest Fixture, ThreadPoolExecutor Lock     │
└───────────────────────────┴────────────────────────────────────────────────────────┘
```
