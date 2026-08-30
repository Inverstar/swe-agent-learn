# mini-swe-agent 核心业务时序图说明书

本文档使用 Mermaid 绘制 `mini-swe-agent` 在运行过程中的关键控制流与时序交互图。

---

## 1. Agent 全生命周期时序图 (`Agent.run`)

展示从调用入口传入 `task` 到智能体初始化、多轮循环迭代直至最终退出的完整时序。

```mermaid
sequenceDiagram
    autonumber
    actor User as 用户 / Runner
    participant Agent as DefaultAgent
    participant Templ as Template Engine (Jinja2)
    participant Model as Model (LiteLLM)
    participant Env as Environment (Local/Docker)
    participant Storage as File Storage (JSON)

    User->>Agent: run(task, **kwargs)
    activate Agent
    
    Agent->>Templ: 渲染 System Prompt (config.system_template)
    Templ-->>Agent: system_message
    Agent->>Templ: 渲染 User Task Prompt (config.instance_template)
    Templ-->>Agent: user_message
    Agent->>Agent: add_messages(system_message, user_message)

    loop 直到消息列表包含 exit 消息
        Agent->>Agent: step()
        activate Agent
        
        Agent->>Agent: query()
        activate Agent
        Agent->>Model: query(messages)
        activate Model
        Model-->>Agent: model_message (包含 action)
        deactivate Model
        Agent->>Agent: 计费与步数累加 (cost, n_calls)
        Agent->>Agent: add_messages(model_message)
        deactivate Agent
        
        Agent->>Agent: execute_actions(model_message)
        activate Agent
        Agent->>Env: execute(action)
        activate Env
        Env-->>Agent: execution_output (stdout, returncode)
        deactivate Env
        Agent->>Model: format_observation_messages(output)
        Model-->>Agent: obs_messages
        Agent->>Agent: add_messages(obs_messages)
        deactivate Agent
        
        deactivate Agent
        
        opt 配置了 output_path
            Agent->>Storage: save(output_path, trajectory)
        end
    end

    Agent-->>User: 返回 exit_status 与 submission (Patch)
    deactivate Agent
```

---

## 2. 核心单步执行回路时序图 (`Agent.step`)

细化单步中 LLM 交互、命令提取、子进程执行与结果反馈的精密时序。

```mermaid
sequenceDiagram
    autonumber
    participant Agent as DefaultAgent
    participant Model as LitellmModel
    participant LLM_API as 大模型 API 端点
    participant Parser as Action Parser
    participant Env as LocalEnvironment
    participant Subproc as OS Subprocess (Bash)

    Agent->>Model: query(messages)
    activate Model
    Model->>Model: _prepare_messages_for_api(messages)
    Model->>LLM_API: litellm.completion(model, messages, tools=[BASH_TOOL])
    activate LLM_API
    LLM_API-->>Model: API Response (Choices & Tool Calls)
    deactivate LLM_API
    
    Model->>Model: _calculate_cost(response)
    Model->>Parser: parse_toolcall_actions(tool_calls)
    activate Parser
    Parser-->>Model: actions: [{"command": "grep -rn 'foo' ."}]
    deactivate Parser
    Model-->>Agent: model_message with extra.actions
    deactivate Model

    Agent->>Env: execute(action={"command": "grep -rn 'foo' ."})
    activate Env
    Env->>Subproc: subprocess.Popen(command, shell=True, start_new_session=True)
    activate Subproc
    Subproc-->>Env: stdout, returncode
    deactivate Subproc
    Env->>Env: _check_finished(output)
    Env-->>Agent: output: {"output": "...", "returncode": 0}
    deactivate Env

    Agent->>Model: format_observation_messages(output)
    Model-->>Agent: observation_message (returncode=0, output=...)
    Agent->>Agent: append observation_message
```

---

## 3. 任务完成与结果提交时序图 (`Submitted`)

展示模型解决问题后，执行约定提交指令 `echo COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT` 并完成提交的异常驱动控制流。

```mermaid
sequenceDiagram
    autonumber
    participant Agent as DefaultAgent
    participant Env as LocalEnvironment
    participant Subproc as OS Subprocess
    
    Note over Agent,Env: Agent 决定提交成果并发出最终指令
    Agent->>Env: execute(action with SUBMIT token and patch)
    activate Env
    Env->>Subproc: 运行提交指令
    activate Subproc
    Subproc-->>Env: 返回包含 COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT 的标准输出
    deactivate Subproc
    
    Env->>Env: _check_finished(output)
    Note over Env: 识别到首行为提交标记且 returncode==0
    
    Env-->>Agent: 抛出异常 Submitted (role=exit, submission=patch)
    deactivate Env
    
    activate Agent
    Agent->>Agent: 捕获 InterruptAgentFlow (Submitted)
    Agent->>Agent: add_messages(exit_message)
    Agent->>Agent: 结束 run() 循环，返回 final submission
    deactivate Agent
```

---

## 4. 格式错误与自动修复时序图 (`FormatError`)

展示模型输出格式损坏时，系统如何拦截并在不中断整体流程的前提下给模型反馈错误提示。

```mermaid
sequenceDiagram
    autonumber
    participant Agent as DefaultAgent
    participant Model as LitellmModel
    participant Parser as Action Parser

    Agent->>Model: query(messages)
    activate Model
    Model->>Parser: parse_actions(response)
    activate Parser
    Parser-->>Model: 抛出 FormatError("Expected exactly 1 action, found 0")
    deactivate Parser
    Model->>Model: 附加已产生费用到 FormatError.messages
    Model-->>Agent: 抛出 FormatError(e.messages)
    deactivate Model

    activate Agent
    Agent->>Agent: 捕获 FormatError
    Agent->>Agent: n_consecutive_format_errors += 1
    alt 错误次数未超限 (< 3)
        Agent->>Agent: add_messages(e.messages) (注入错误修正提示)
        Agent->>Agent: 保持在 run() 循环中，进入下一轮 step()
    else 连续错误超限 (>= 3)
        Agent->>Agent: add_messages(exit_message: RepeatedFormatError)
        Agent->>Agent: 熔断退出 run() 循环
    end
    deactivate Agent
```
