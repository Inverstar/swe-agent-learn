"""Conversational Interactive Dialog Runner for Phase S1."""

import argparse
import os
import sys
from pathlib import Path

# Safe encoding reconfigure for Windows console
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
if hasattr(sys.stdin, "reconfigure"):
    try:
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# Ensure package root is in sys.path for direct script execution
_pkg_root = str(Path(__file__).resolve().parent.parent)
if _pkg_root not in sys.path:
    sys.path.insert(0, _pkg_root)

from swe_agent.agent import Agent, AgentConfig
from swe_agent.environment import LocalEnvironment
from swe_agent.model import BaseModel, LiteLLMModel, MockModel


def print_banner() -> None:
    print("=" * 60)
    print("   [SWE-Agent Minimal Core (Phase S1) - 交互对话模式]")
    print("   输入任务或 Issue 描述，智能体将自主探索与执行终端命令修复代码。")
    print("=" * 60)


def prompt_for_model(default_model: str = "mock") -> BaseModel:
    """Prompt user to select model interactively."""
    env_default = os.getenv("SWE_MODEL_NAME", default_model)
    print(f"\n[模型配置] 请选择大模型 (直接回车默认使用: {env_default})")
    print("  - mock                    : 本地预设模拟模型 (零依赖测试)")
    print("  - gpt-4o-mini / gpt-4o    : OpenAI 官方模型")
    print("  - deepseek/deepseek-chat  : DeepSeek V3 官方模型")
    print("  - claude-3-5-sonnet       : Anthropic Claude 模型")

    try:
        choice = input(f"选择模型 [{env_default}]: ").strip()
    except (EOFError, KeyboardInterrupt):
        choice = ""

    model_name = choice if choice else env_default

    if model_name.lower() == "mock":
        print("[+] 已激活 MockModel 模拟模式 (支持步骤演示)")
        return MockModel(
            responses=[
                "THOUGHT: 检查当前工作目录与环境信息。\n```bash\npython --version\n```",
                "THOUGHT: 任务验证完成，正在打包提交结果。\n```bash\necho COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT\n[S1-Success] Task resolved and verified.\n```",
            ]
        )
    else:
        print(f"[+] 已配置大模型: {model_name}")
        return LiteLLMModel(model_name=model_name)


def run_single_task(agent: Agent, task: str) -> dict:
    """Execute a task and display interactive results."""
    print(f"\n[Task] 开始执行任务: {task}")
    print("-" * 60)
    result = agent.run(task)
    print("-" * 60)
    print("[Result] 任务执行完毕:")
    print(f"  * 退出状态 : {result['exit_status']}")
    print(f"  * 执行步数 : {result['steps']}")
    print(f"  * 模型耗资 : ${result['cost']:.4f}")
    if result.get("submission"):
        print(f"  * 最终提交 :\n{result['submission']}")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Phase S1 Minimal SWE Agent in Dialog or CLI Mode")
    parser.add_argument("-t", "--task", type=str, default=None, help="Task description (if omitted, enters conversational dialog mode)")
    parser.add_argument("-m", "--model", type=str, default=None, help="Model name (e.g. 'mock', 'gpt-4o-mini')")
    parser.add_argument("-o", "--output", type=str, default="trajectory.json", help="Output path for trajectory")
    parser.add_argument("--step-limit", type=int, default=30, help="Maximum number of steps per task")

    args = parser.parse_args()

    # If task is provided via CLI argument, execute directly
    if args.task:
        model_name = args.model or "mock"
        if model_name == "mock":
            model = MockModel(
                responses=[
                    "THOUGHT: Check system environment.\n```bash\npython --version\n```",
                    "THOUGHT: Task finished.\n```bash\necho COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT\nCLI Task Patch\n```",
                ]
            )
        else:
            model = LiteLLMModel(model_name=model_name)

        env = LocalEnvironment()
        config = AgentConfig(step_limit=args.step_limit, output_path=Path(args.output))
        agent = Agent(model=model, env=env, config=config)
        run_single_task(agent, args.task)
        return

    # Otherwise enter Conversational Dialog Mode
    print_banner()
    model = prompt_for_model(default_model=args.model or "mock")
    env = LocalEnvironment()
    config = AgentConfig(step_limit=args.step_limit, output_path=Path(args.output))
    agent = Agent(model=model, env=env, config=config)

    while True:
        print("\n" + "=" * 60)
        try:
            task_input = input("\n[输入] 请输入任务描述 (输入 'q' 或 'exit' 退出): ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n[!] 会话已终止。")
            break

        if not task_input:
            continue
        if task_input.lower() in ["q", "exit", "quit"]:
            print("[*] 已退出对话交互模式。")
            break

        run_single_task(agent, task_input)
        if config.output_path:
            print(f"[+] 完整轨迹已保存至: {config.output_path.resolve()}")


if __name__ == "__main__":
    main()
