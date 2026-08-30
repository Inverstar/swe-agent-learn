# Phase S1: 核心时序图说明书 (Sequence Diagrams)

本文档绘制 Phase S1 阶段极简核心 Agent 的控制流与组件交互时序图。

---

## 1. S1 端到端单步执行时序图

```mermaid
sequenceDiagram
    autonumber
    actor Runner as CLI Runner / User
    participant Agent as Agent (agent.py)
    participant Model as Model (Mock / LiteLLM)
    participant Env as LocalEnvironment (environment.py)
    participant Subproc as Subprocess (OS Shell)

    Runner->>Agent: run(task)
    activate Agent
    Agent->>Agent: 初始化 messages: [System, User(task)]

    loop 循环直到触发提交或达到步数限制
        Agent->>Agent: step()
        activate Agent
        
        Agent->>Model: query(messages)
        activate Model
        Model-->>Agent: {"role": "assistant", "content": "THOUGHT...\n```bash\nls -la\n```"}
        deactivate Model
        
        Agent->>Agent: parse_bash_action(content) ➔ action: {"command": "ls -la"}
        Agent->>Agent: messages.append(assistant_message)
        
        Agent->>Env: execute(action)
        activate Env
        Env->>Subproc: subprocess.run(command, shell=True, capture_output=True)
        activate Subproc
        Subproc-->>Env: CompletedProcess(returncode=0, stdout="...")
        deactivate Subproc
        Env->>Env: _check_finished(output)
        Env-->>Agent: {"output": "...", "returncode": 0}
        deactivate Env
        
        Agent->>Agent: messages.append(user_observation_message)
        deactivate Agent
    end

    Agent-->>Runner: 返回结果字典 {"exit_status": "Submitted", "submission": "..."}
    deactivate Agent
```

---

## 2. S1 任务提交与退出时序图

```mermaid
sequenceDiagram
    autonumber
    participant Agent as Agent
    participant Env as LocalEnvironment

    Agent->>Env: execute(action={"command": "echo COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT\n<patch>"})
    activate Env
    Env->>Env: 执行命令并检查输出首行
    Env-->>Agent: 抛出 Submitted 异常 (含 submission 内容)
    deactivate Env
    
    activate Agent
    Agent->>Agent: 捕获 Submitted 异常
    Agent->>Agent: messages.append({"role": "exit", ...})
    Agent->>Agent: 退出 run() 循环
    deactivate Agent
```
