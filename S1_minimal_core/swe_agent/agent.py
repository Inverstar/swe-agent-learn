"""Minimal Core SWE Agent Controller for Phase S1."""

import json
import logging
import re
import sys
from pathlib import Path
from typing import Any
from pydantic import BaseModel, Field

# Ensure package root is in sys.path for direct script execution
_pkg_root = str(Path(__file__).resolve().parent.parent)
if _pkg_root not in sys.path:
    sys.path.insert(0, _pkg_root)

from swe_agent.environment import LocalEnvironment
from swe_agent.exceptions import FormatError, InterruptAgentFlow, LimitsExceeded
from swe_agent.model import BaseModel as Model, MockModel

logger = logging.getLogger("swe_agent_s1")


def parse_bash_action(content: str) -> str:
    """Extract bash command from markdown code blocks in model output.

    Supports ```bash, ```sh, and ```mswea_bash_command formats.
    """
    pattern = r"```(?:bash|sh|mswea_bash_command)?\s*\n(.*?)\n```"
    matches = re.findall(pattern, content, re.DOTALL)
    if not matches:
        # Check if the entire response is a single backtick or raw command
        fallback_pattern = r"```\s*(.*?)\s*```"
        fallback_matches = re.findall(fallback_pattern, content, re.DOTALL)
        if fallback_matches:
            return fallback_matches[0].strip()
        raise FormatError(
            {
                "role": "user",
                "content": "Format Error: Please provide exactly ONE bash command enclosed in triple backticks (```bash ... ```).",
                "extra": {"raw_content": content},
            }
        )
    if len(matches) > 1:
        raise FormatError(
            {
                "role": "user",
                "content": f"Format Error: Expected exactly 1 bash action, but found {len(matches)}. Please send only one action per turn.",
                "extra": {"raw_content": content, "matches_count": len(matches)},
            }
        )
    return matches[0].strip()


class AgentConfig(BaseModel):
    """Configuration for Minimal Core Agent."""

    system_template: str = (
        "You are an autonomous software engineering agent.\n"
        "Your task is to resolve issues by exploring files, running tests, and modifying code.\n"
        "Always explain your reasoning in a THOUGHT section, then output exactly ONE bash command in ```bash\n<command>\n```.\n"
        "When finished, submit your result using: `echo COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT` followed by your patch summary."
    )
    instance_template: str = (
        "Please solve the following task:\n\n{{task}}\n\n"
        "Remember to test your changes. Submit when done."
    )
    step_limit: int = 30
    output_path: Path | None = None


class Agent:
    """Minimal Core Agent Implementation (~100 lines)."""

    def __init__(
        self,
        model: Model,
        env: LocalEnvironment,
        config: AgentConfig | None = None,
        **kwargs: Any,
    ):
        self.model = model
        self.env = env
        self.config = config or AgentConfig(**kwargs)
        self.messages: list[dict[str, Any]] = []
        self.step_count = 0
        self.total_cost = 0.0

    def run(self, task: str = "") -> dict[str, Any]:
        """Execute the agent loop until completion or limit exceeded."""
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
                self.messages.append(
                    {
                        "role": "exit",
                        "content": str(e),
                        "extra": {"exit_status": "UnhandledException", "error": str(e)},
                    }
                )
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

    def step(self) -> list[dict[str, Any]]:
        """Perform a single iteration of the query-execute-observe cycle."""
        if 0 < self.config.step_limit <= self.step_count:
            raise LimitsExceeded(
                {
                    "role": "exit",
                    "content": "Step limit exceeded.",
                    "extra": {"exit_status": "LimitsExceeded", "submission": ""},
                }
            )

        self.step_count += 1
        model_msg = self.query()
        return self.execute_actions(model_msg)

    def query(self) -> dict[str, Any]:
        """Query the model with current message history."""
        msg = self.model.query(self.messages)
        self.total_cost += msg.get("extra", {}).get("cost", 0.0)
        self.messages.append(msg)
        return msg

    def execute_actions(self, message: dict[str, Any]) -> list[dict[str, Any]]:
        """Parse bash command from model message, execute it, and record observation."""
        content = message.get("content", "")
        command = parse_bash_action(content)
        exec_res = self.env.execute({"command": command})

        obs_content = (
            f"<returncode>{exec_res.get('returncode', 0)}</returncode>\n"
            f"<output>\n{exec_res.get('output', '')}\n</output>"
        )
        if exec_res.get("exception_info"):
            obs_content += f"\n<exception>{exec_res['exception_info']}</exception>"

        obs_msg = {
            "role": "user",
            "content": obs_content,
            "extra": {"raw_output": exec_res.get("output", ""), "returncode": exec_res.get("returncode", 0)},
        }
        self.messages.append(obs_msg)
        return [obs_msg]

    def save(self, path: Path | str) -> None:
        """Persist trajectory data to a JSON file."""
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "messages": self.messages,
            "info": {
                "steps": self.step_count,
                "cost": self.total_cost,
                "config": self.config.model_dump(mode="json"),
            },
        }
        p.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    print("[S1_minimal_core] Running Agent demo with MockModel...")
    demo_model = MockModel(
        responses=[
            "THOUGHT: Inspect directory structure.\n```bash\npython --version\n```",
            "THOUGHT: Task verified. Submitting final patch.\n```bash\necho COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT\nS1 Agent Self-Test Passed.\n```",
        ]
    )
    demo_env = LocalEnvironment()
    demo_agent = Agent(model=demo_model, env=demo_env)
    res = demo_agent.run("Demonstrate S1 Agent Loop")
    print(f"Status: {res['exit_status']}, Steps: {res['steps']}, Submission: {res['submission']}")
