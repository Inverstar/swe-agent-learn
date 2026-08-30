"""CLI Runner for Phase S1."""

import argparse
import sys
from pathlib import Path

# Ensure package root is in sys.path for direct script execution
_pkg_root = str(Path(__file__).resolve().parent.parent)
if _pkg_root not in sys.path:
    sys.path.insert(0, _pkg_root)

from swe_agent.agent import Agent, AgentConfig
from swe_agent.environment import LocalEnvironment
from swe_agent.model import LiteLLMModel, MockModel


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Phase S1 Minimal SWE Agent")
    parser.add_argument("-t", "--task", type=str, required=True, help="Task description / issue statement")
    parser.add_argument("-m", "--model", type=str, default="mock", help="Model name (e.g. 'gpt-4o-mini' or 'mock')")
    parser.add_argument("-o", "--output", type=str, default="trajectory.json", help="Path to save output trajectory")
    parser.add_argument("--step-limit", type=int, default=20, help="Maximum number of steps")

    args = parser.parse_args()

    if args.model == "mock":
        print("[Info] Using MockModel simulation.")
        model = MockModel(
            responses=[
                "THOUGHT: Let me check current directory files.\n```bash\npython --version\n```",
                "THOUGHT: Verified environment. Submitting task.\n```bash\necho COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT\nS1 Minimal Task Verified Successfully.\n```",
            ]
        )
    else:
        print(f"[Info] Using LiteLLM model: {args.model}")
        model = LiteLLMModel(model_name=args.model)

    env = LocalEnvironment()
    config = AgentConfig(step_limit=args.step_limit, output_path=Path(args.output))
    agent = Agent(model=model, env=env, config=config)

    print(f"Starting task: {args.task}")
    result = agent.run(args.task)

    print("\n" + "=" * 50)
    print(f"Execution Status : {result['exit_status']}")
    print(f"Total Steps      : {result['steps']}")
    print(f"Total Cost       : ${result['cost']:.4f}")
    if result["submission"]:
        print(f"Submission:\n{result['submission']}")
    print("=" * 50)


if __name__ == "__main__":
    main()
